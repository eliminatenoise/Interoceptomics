"""Stages S2, S3 and S4 end to end on invented people, in a throwaway copy of this folder with an
invented PROTOCOL.json, FETCH-PLAN.json and ALLOCATION.json (so no key of this protocol is used).
Budgets, durations and floors are made small for the test; the public-branch check of S4, the
comparison of S2 with the seal C0 commit and the test gate of S2 are replaced; everything else runs as
at a real stage. Then S4 is run again: it refuses after a change to a code file or to the quality
report, and a causality failure at S3 stops it until DEVIATIONS.md names CAUSALITY.json's SHA-256, after
which results.json and the labelling carry the failure. Revision 1: the S2 record holds every fit's time
beside its family's probe time (R4), and plausible ranges for the pupil and the head only (R5)."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent

SCRIPT = r'''
import hashlib, json, shutil, sys
from pathlib import Path
from unittest import mock
box, work = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(box))
from pipeline import constants as k
from tests.invented import recording, write_recording
import run
videos = {4: [(1, 4), (1, 5), (1, 6), (2, 1), (2, 2), (2, 3)], 2: [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3)]}
groups = {4: {**{s: "development" for s in range(1, 11)}, **{s: "test" for s in range(11, 17)}, 17: "reserve"},
          2: {1: "transfer_test", 2: "transfer_test", 3: "transfer_test", 4: "transfer_test", 5: "reserve"}}
SECONDS = 70.0
patches = dict(DURATION={(e, stim): SECONDS for e in (2, 4) for ses, stim in videos[e]},
               PERSON_ROWS=60, PERSON_RECORDINGS=2, RECORDING_ROWS=10, TEMPLATE_MIN_PEOPLE=2,
               MLP_UPDATES=40, SEQ_UPDATES=15, OPCHAR_REPLICATES=200, CAUSALITY_ROWS=4,
               VERDICT_FLOOR=3, TRANSFER_FLOOR=2, MASK_SHARE_MIN=0.0)
plan, allocation = {"people": {}}, {"people": {}, "stages": {}}
for e, g in groups.items():
    plan["people"][f"experiment{e}"], rows = {}, []
    for rank, (s, grp) in enumerate(g.items(), start=1):
        plan["people"][f"experiment{e}"][f"sub-{s:02d}"] = {"eligible": True,
            "complete_recordings": [[f"{ses:02d}", f"{stim:02d}"] for ses, stim in videos[e]]}
        row = {"subject": f"sub-{s:02d}", "rank": rank, "group": grp}
        if grp == "development":
            row["fold"] = (rank - 1) % 5 + 1
        rows.append(row)
    allocation["people"][f"experiment{e}"] = rows
(box / "FETCH-PLAN.json").write_text(json.dumps(plan))
(box / "ALLOCATION.json").write_text(json.dumps(allocation))
(box / "PROTOCOL.md").write_text("invented\n")
(box / "PROTOCOL-SIMPLE.md").write_text("invented\n")
(box / "PROTOCOL.json").write_text(json.dumps({"lead_answers": {d: {"answer": a, "date": "invented"} for d, a in k.LEAD_ANSWERS.items()},
                                               "simple_sentences": {"invented": "invented"}}))
def write_stage(stage, wanted):
    root = work / stage
    for e, g in groups.items():
        for s, grp in g.items():
            if grp in wanted:
                for ses, stim in videos[e]:
                    write_recording(root, recording(e, s, ses, stim, SECONDS, with_belt=(e == 4)))
        (root / f"experiment{e}").mkdir(parents=True, exist_ok=True)
        (root / f"experiment{e}" / "participants.tsv").write_text(
            "participant_id\tSex\tAge\n" + "".join(f"sub-{s:02d}\tF\t2{s % 10}\n" for s in g))
    members = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file()}
    (root / f"MEMBERS-{stage}.json").write_text(json.dumps({"members": members, "dropped_recordings": [], "transfer_part": "fetched"}))
write_stage("D1", {"development"})
write_stage("D2", {"test", "transfer_test"})
out = {}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
with mock.patch.multiple(k, **patches), mock.patch.object(run, "run_tests", lambda: {"passed": True, "summary": []}), \
        mock.patch.object(run, "changed_since_c0", lambda allocation: {}):
    out["s2"] = run.main(["s2", "--data", str(work / "D1"), "--out", str(work / "S2"), "--processes", "2"])
    shutil.copyfile(work / "S2" / "FREEZE.json", box / "FREEZE.json")
    out["s3"] = run.main(["s3", "--data", str(work / "D2"), "--s2", str(work / "S2"), "--out", str(work / "S3"),
                          "--processes", "2"])
    for n in ("QUALITY-REPORT.json", "SCORE-LOCK.json"):
        shutil.copyfile(work / "S3" / n, box / n)
    shutil.copyfile(work / "D2" / "MEMBERS-D2.json", box / "MEMBERS-D2.json")
    with mock.patch.object(run, "public_has", lambda names, here=None: (True, "invented")):
        out["s4"] = run.main(["s4", "--data", str(work / "D2"), "--s3", str(work / "S3"), "--out", str(work / "S4")])
        # a scoring file changed after S3: S4 refuses before computing any error
        stats = box / "pipeline" / "statistics.py"
        original = stats.read_bytes()
        stats.write_bytes(original + b"\n# changed after the freeze\n")
        out["s4_code_changed"] = run.main(["s4", "--data", str(work / "D2"), "--s3", str(work / "S3"), "--out", str(work / "S4b")])
        stats.write_bytes(original)
        # the quality report changed after the lock
        q = box / "QUALITY-REPORT.json"
        original = q.read_bytes()
        q.write_bytes(original + b"\n")
        out["s4_quality_changed"] = run.main(["s4", "--data", str(work / "D2"), "--s3", str(work / "S3"), "--out", str(work / "S4c")])
        q.write_bytes(original)
        # a causality failure at S3
        shutil.copytree(work / "S3", work / "S3f")
        caus = json.loads((work / "S3f" / "CAUSALITY.json").read_text())
        caus["passed"] = False
        caus["people"][0]["passed"] = False
        caus["people"][0]["failures"] = [{"row": [4, 11, 1, 4, 7], "how": "noise", "input": "B.now", "difference": 1.0}]
        (work / "S3f" / "CAUSALITY.json").unlink()
        (work / "S3f" / "CAUSALITY.json").write_text(json.dumps(caus))
        lock = json.loads((work / "S3f" / "SCORE-LOCK.json").read_text())
        lock.update(causality_sha256=sha(work / "S3f" / "CAUSALITY.json"), causality_passed=False)
        (box / "SCORE-LOCK.json").write_text(json.dumps(lock))
        out["s4_causality_no_deviation"] = run.main(["s4", "--data", str(work / "D2"), "--s3", str(work / "S3f"),
                                                     "--out", str(work / "S4d")])
        (box / "DEVIATIONS.md").write_text("1. The causality test failed at S3; CAUSALITY.json SHA-256 " +
                                           lock["causality_sha256"] + ".\n")
        out["s4_causality_with_deviation"] = run.main(["s4", "--data", str(work / "D2"), "--s3", str(work / "S3f"),
                                                       "--out", str(work / "S4e")])
print(json.dumps(out))
'''


class StagesEndToEnd(unittest.TestCase):
    def test_s2_s3_s4_on_invented_people(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            box = tmp / "box"
            shutil.copytree(HERE, box, ignore=shutil.ignore_patterns("__pycache__", "draft-*", "*.md", "PROTOCOL.json",
                                                                     "FETCH-PLAN.json", "ALLOCATION.json", "FREEZE.json"))
            done = subprocess.run([sys.executable, "-I", "-B", "-c", SCRIPT, str(box), str(tmp / "work")],
                                  capture_output=True, text=True, check=False)
            self.assertEqual(done.returncode, 0, done.stderr[-2000:])
            codes = json.loads(done.stdout.strip().splitlines()[-1])
            self.assertEqual(codes, {"s2": 0, "s3": 0, "s4": 0, "s4_code_changed": 3, "s4_quality_changed": 3,
                                     "s4_causality_no_deviation": 3, "s4_causality_with_deviation": 0},
                             done.stderr[-2000:])
            self.assertFalse((tmp / "work" / "S4b").exists())
            self.assertFalse((tmp / "work" / "S4c").exists())
            failed = json.loads((tmp / "work" / "S4e" / "results.json").read_text())
            self.assertFalse(failed["causality"]["passed"])
            self.assertEqual(len(failed["causality"]["failing_people"]), 1)
            self.assertEqual(len(failed["causality"]["failures"]), 1)
            self.assertIn("failed causality test", failed["labelling"])
            freeze = json.loads((tmp / "work" / "S2" / "FREEZE.json").read_text())
            self.assertEqual(freeze["schema"], "interoceptomics-freeze/1")
            self.assertEqual(len(freeze["lead_answers"]), 11)
            s2 = json.loads((tmp / "work" / "S2" / "S2-RECORD.json").read_text())
            self.assertTrue(all(g["passed"] for g in s2["gates"].values()))
            # revision 1, R4: every fit's time beside its family's probe time
            times = s2["fit_times"]
            probe = json.loads((HERE / "TIMING-PROBE.json").read_text())["seconds"]
            self.assertEqual(times["probe_seconds"], probe)
            per_fit = times["per_fit"]
            self.assertEqual(times["fits"], len(per_fit))
            family = freeze["family"]
            # the family choice: 5 folds x (5 ridge penalties + 2 network penalties x 3 seeds + 3 sequence seeds);
            # with a network chosen, ridge's descriptive fold fits of arm 3 on M2 run again
            self.assertEqual(sum(1 for f in per_fit if (f["mask"], f["arm"]) == ("M2", "3") and f["fit"] != "final"),
                             5 * (5 + 2 * 3 + 3) + (0 if family == "ridge" else 5 * 5))
            finals = [f for f in per_fit if f["fit"] == "final" and f["family"] == family]
            self.assertEqual(len(finals), sum(len(arms) for arms in freeze["fits"].values()) *
                             (1 if family == "ridge" else 3))
            for f in per_fit:
                self.assertGreater(f["seconds"], 0.0)
                self.assertGreater(f["rows"], 0)
                key = f"mlp_l2_{f['penalty']}" if f["family"] == "mlp" else f["family"]
                self.assertEqual(f["probe_seconds"], probe[key])
                self.assertEqual(f["over_twice_the_probe"], f["seconds"] > 2 * probe[key])
            self.assertEqual(times["over_twice_the_probe"], sum(f["over_twice_the_probe"] for f in per_fit))
            # revision 1, R5: plausible ranges only for the pupil and the head axes
            self.assertEqual(sorted(s2["C-code"]["ranges"]), ["head_x", "head_y", "head_z", "pupil"])
            self.assertEqual(sorted(freeze["numbers"]["ranges"]), ["head_x", "head_y", "head_z", "pupil"])
            lock = json.loads((tmp / "work" / "S3" / "SCORE-LOCK.json").read_text())
            self.assertTrue(lock["causality_passed"])
            res = json.loads((tmp / "work" / "S4" / "results.json").read_text())
            self.assertTrue(res["causality"]["passed"])
            self.assertEqual(res["labelling"], "held-out test under protocol version 1")
            self.assertTrue(freeze["labelling_if_causality_failed"].startswith("held-out test under protocol version 1, with"))
            self.assertEqual(set(res["verdicts"]), {"P1", "P2"})
            self.assertEqual(set(res["S1"]), {"attentive", "distracted"})
            self.assertTrue(res["sentences"]["lead"].startswith("The chest-belt question (P1) reads"))
            self.assertNotIn("reserve", res["groups"])
            with self.assertRaises(FileExistsError):
                with open(tmp / "work" / "S4" / "results.json", "x"):
                    pass
        finally:
            shutil.rmtree(tmp)

    def test_s2_refuses_without_the_leads_answers(self):
        sys.path.insert(0, str(HERE))
        import run
        from pipeline import constants as k
        with self.assertRaises(run.Stop):
            run.check_lead_answers({"lead_answers": {"L1": {"answer": "yes", "date": "2026-12-05"}}})
        answers = {d: {"answer": a, "date": "2026-12-05"} for d, a in k.LEAD_ANSWERS.items()}
        run.check_lead_answers({"lead_answers": answers})
        for d, other in (("L2", "no"), ("L9", "read"), ("L10", "no")):
            changed = json.loads(json.dumps(answers))
            changed[d]["answer"] = other
            with self.assertRaises(run.Stop):
                run.check_lead_answers({"lead_answers": changed})

    def test_protocol_records_the_answers_the_code_implements(self):
        sys.path.insert(0, str(HERE))
        import run
        protocol = json.loads((HERE / "PROTOCOL.json").read_bytes())
        run.check_lead_answers(protocol)

    def test_s2_compares_the_folder_with_the_seal(self):
        """Every protocol, plan and code file must be as in the seal C0 commit, or named with its SHA-256 in
        DEVIATIONS.md (a throwaway repository)."""
        sys.path.insert(0, str(HERE))
        import run
        import fetch
        from tests.test_fetch import git
        top = Path(tempfile.mkdtemp())
        try:
            git(top, "init", "-q")
            folder = top / "models" / "heartbeat-ahead"
            (folder / "pipeline").mkdir(parents=True)
            (folder / "tests").mkdir()
            for name in ("PROTOCOL.md", "PROTOCOL-SIMPLE.md", "PROTOCOL.json", "FETCH-PLAN.json", "run.py"):
                (folder / name).write_text(f"invented {name}\n")
            (folder / "pipeline" / "statistics.py").write_text("x = 1\n")
            (folder / "DEVIATIONS.md").write_text("No deviation has been recorded.\n")
            git(top, "add", "-A")
            git(top, "commit", "-q", "-m", "c0")
            seal = git(top, "rev-parse", "HEAD")
            allocation = {"seal_C0_commit": seal}
            g = fetch.Git(folder)
            self.assertEqual(run.changed_since_c0(allocation, folder, g), {})
            (folder / "pipeline" / "statistics.py").write_text("x = 2\n")
            with self.assertRaises(run.Stop):
                run.changed_since_c0(allocation, folder, g)
            digest = hashlib.sha256(b"x = 2\n").hexdigest()
            (folder / "DEVIATIONS.md").write_text(f"1. statistics.py repaired; SHA-256 {digest}.\n")
            self.assertEqual(run.changed_since_c0(allocation, folder, g), {"pipeline/statistics.py": digest})
            with self.assertRaises(run.Stop):
                run.changed_since_c0({"seal_C0_commit": "0" * 40}, folder, g)
        finally:
            shutil.rmtree(top)

    def test_participants_tables_are_read_only_at_s4(self):
        """L8: participants.tsv is named only in group_counts, which only stage S4 calls."""
        import ast
        names = {}
        for path in [HERE / "run.py", *sorted((HERE / "pipeline").glob("*.py"))]:
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and "participants" in sub.value:
                            names.setdefault(f"{path.name}:{node.name}", True)
                        if isinstance(sub, ast.Call) and getattr(sub.func, "id", None) == "group_counts":
                            names.setdefault(f"calls:{node.name}", True)
        self.assertEqual(sorted(names), ["calls:stage_s4", "run.py:group_counts"])


if __name__ == "__main__":
    unittest.main()
