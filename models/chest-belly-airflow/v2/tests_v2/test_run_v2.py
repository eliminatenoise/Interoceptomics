"""The stages of run_v2.py that can run without a recording, on invented files in temporary folders
(weights, freeze, the C3v2 gate of S4). Nothing is written into this repository."""

import argparse
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import run_v2
from run_v2 import fetch
from tests_v2.gitrepo import Repo
from tests_v2.invented_v2 import CELLS, record, write_weights
from v2lib import arms
from v2lib import constants as k
from v2lib.v1code import run_s2


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def invented_s2(root):
    """An invented private S2 folder: run/FINAL.json, run/FOLDS.json, run/GATES.json, FOLD-TABLES.json."""
    root = Path(root)
    run = root / "run"
    run.mkdir(parents=True)
    hashes = write_weights(run, list_them=False)
    final_arms = {name: dict(arm, files=f"weights/{name}") for name, arm in arms.ARMS.items()}
    final_arms["R1"]["gains_L_per_s_per_mm"] = list(k.R1_GAINS)
    final_arms["R1d"]["gains_L_per_s_per_mm"] = list(k.R1_GAINS)
    final = {"arms": final_arms, "weight_files": {rel: d for rel, d in hashes.items() if rel.startswith("weights/")}}
    folds = {"fold_weight_files": {rel: d for rel, d in hashes.items() if "/A3/" in rel},
             "closed_form_fold_fits": {str(f): {"R1_gains": [0.7, 0.25 + f / 100]} for f in arms.FOLDS}}
    for rel in [r for r in hashes if r.startswith("fold-weights/") and "/R1/" in r]:
        (run / rel).unlink()                     # version 1 kept the fold gains in FOLDS.json only
    (run / "FINAL.json").write_text(json.dumps(final), encoding="utf-8")
    (run / "FOLDS.json").write_text(json.dumps(folds), encoding="utf-8")
    (run / "GATES.json").write_text("{}", encoding="utf-8")
    (root / "FOLD-TABLES.json").write_text("{}", encoding="utf-8")
    pins = {rel: sha(root / rel) for rel in k.V1_RUN_SHA256}
    return pins


class ImportTests(unittest.TestCase):
    def test_this_folders_fetch_wins_whatever_is_imported_first(self):
        import subprocess
        import sys
        here = str(run_v2.HERE)
        code = ("import sys; sys.path.insert(0, %r); import v2lib.v1code; import fetch; import run_v2; "
                "print(fetch.__file__); print(hasattr(fetch, 'freeze_problems'))" % here)
        done = subprocess.run([sys.executable, "-I", "-B", "-c", code], capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.split()
        self.assertEqual(Path(lines[0]).resolve(), run_v2.HERE / "fetch.py")
        self.assertEqual(lines[1], "True")

    def test_version_1_modules_come_from_their_checked_files(self):
        import types
        from v2lib import v1code
        self.assertEqual(Path(v1code.run_s2.__file__).resolve(), v1code.V1_FOLDER / "run_s2.py")
        self.assertEqual(Path(v1code.sc1.__file__).resolve(), v1code.V1_FOLDER / "pipeline" / "scoring.py")
        v1code.check_origins([v1code.run_s2, v1code.sc1])               # passes
        fake = types.ModuleType("fake")
        fake.__file__ = str(run_v2.HERE / "fetch.py")
        with self.assertRaises(SystemExit):
            v1code.check_origins([fake])


class WeightsStageTests(unittest.TestCase):
    def test_copies_checks_and_lists(self):
        with tempfile.TemporaryDirectory() as s2, tempfile.TemporaryDirectory() as here:
            pins = invented_s2(s2)
            with mock.patch.object(run_v2, "HERE", Path(here)), mock.patch.object(k, "V1_RUN_SHA256", pins):
                self.assertEqual(run_v2.stage_weights(argparse.Namespace(s2=s2)), 0)
                listed = arms.read_hash_list(here)
                self.assertEqual(arms.check_files(here, listed), [])
                self.assertEqual(len([r for r in listed if r.startswith("fold-weights/") and r.endswith("R1/gains.npy")]), 6)
                models = arms.load_frozen(here)
                self.assertEqual(tuple(models["R1"].gains), k.R1_GAINS)
                fold = arms.load_fold_arms(here, 4)
                self.assertEqual(fold["R1"].gains.tolist(), [0.7, 0.29])
                with self.assertRaises(SystemExit):          # copied once
                    run_v2.stage_weights(argparse.Namespace(s2=s2))

    def test_refuses_a_changed_record(self):
        with tempfile.TemporaryDirectory() as s2, tempfile.TemporaryDirectory() as here:
            pins = invented_s2(s2)
            pins["run/GATES.json"] = "0" * 64
            with mock.patch.object(run_v2, "HERE", Path(here)), mock.patch.object(k, "V1_RUN_SHA256", pins):
                with self.assertRaises(SystemExit):
                    run_v2.stage_weights(argparse.Namespace(s2=s2))

    def test_refuses_a_weight_that_differs_from_its_record(self):
        with tempfile.TemporaryDirectory() as s2, tempfile.TemporaryDirectory() as here:
            pins = invented_s2(s2)
            path = Path(s2) / "run/weights/A3/seed-20261128/head.2.bias.npy"
            path.write_bytes(path.read_bytes()[:-1] + b"\x00")
            with mock.patch.object(run_v2, "HERE", Path(here)), mock.patch.object(k, "V1_RUN_SHA256", pins):
                with self.assertRaises(SystemExit):
                    run_v2.stage_weights(argparse.Namespace(s2=s2))


PROTOCOL = {
    "lead_decisions": dict({name: {"question": "invented", "recommended": "yes"} for name in ("L1", "L2", "L3", "L4")},
                           answered="invented note", recorded_in="invented note"),
    "labelling": {"confirmatory": "confirmatory label", "exploratory": "exploratory label"},
    "operating_characteristics": {"detectable_delta": 0.25},
    "simple_sentences": {"leads": {}, "template_V1": ""},
}
YES = {"L1": "yes", "L2": "yes", "L3": "yes", "L4": "yes"}


class FrozenFolder(unittest.TestCase):
    """A throwaway version 2 folder as it stands after stage P: invented protocol files, the real
    allocation, an invented weights list with one invented weight file, invented planning values."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.here = Path(self.tmp.name) / "v2"
        self.here.mkdir()
        shutil.copyfile(run_v2.HERE / "ALLOCATION.json", self.here / "ALLOCATION.json")
        for name in ("PROTOCOL-V2.md", "PROTOCOL-V2-SIMPLE.md"):
            (self.here / name).write_text("invented\n", encoding="utf-8")
        (self.here / "PROTOCOL-V2.json").write_text(json.dumps(PROTOCOL), encoding="utf-8")
        listed = run_s2.save_arrays(self.here, "weights/R1", {"gains": __import__("numpy").array(k.R1_GAINS)})
        (self.here / arms.WEIGHTS_LIST).write_text(json.dumps({"files": listed}), encoding="utf-8")
        (self.here / run_v2.PLANNING_VALUES).write_text("{}", encoding="utf-8")
        self.code = {"run_v2.py": "0" * 64}
        self.p_record = Path(self.tmp.name) / "P-RECORD.json"
        self.write_p_record()

    def write_p_record(self, **changes):
        doc = {"all_passed": True, "code_sha256": self.code, "environment": dict(k.ENVIRONMENT_PINS),
               "pinned_files_unchanged_during_the_run": True,
               "weights_list_sha256": sha(self.here / arms.WEIGHTS_LIST),
               "planning_values_sha256": sha(self.here / run_v2.PLANNING_VALUES),
               "protocol_sha256": {name: sha(self.here / name) for name in k.PROTOCOL_FILES}}
        doc.update(changes)
        self.p_record.write_text(json.dumps(doc), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def patched(self):
        stack = __import__("contextlib").ExitStack()
        stack.enter_context(mock.patch.object(run_v2, "HERE", self.here))
        stack.enter_context(mock.patch.object(run_v2, "code_hashes", lambda: self.code))
        return stack

    def freeze(self, answers):
        lead = Path(self.tmp.name) / "LEAD.json"
        lead.write_text(json.dumps({name: {"answer": a} for name, a in answers.items()}), encoding="utf-8")
        with self.patched():
            return run_v2.stage_freeze(argparse.Namespace(p_record=str(self.p_record), lead_decisions=str(lead)))

    def freeze_document(self):
        return json.loads((self.here / "FREEZE.json").read_text(encoding="utf-8"))


class FreezeStageTests(FrozenFolder):

    def test_freeze_opens_the_gate_and_is_confirmatory(self):
        self.assertEqual(self.freeze({"L1": "yes", "L2": "yes", "L3": "yes", "L4": "yes"}), 0)
        doc = json.loads((self.here / "FREEZE.json").read_text(encoding="utf-8"))
        self.assertEqual(fetch.freeze_problems(doc, self.here), [])
        self.assertEqual(doc["schema"], "interoceptomics-freeze/2")
        self.assertEqual(doc["labelling"], "confirmatory label")
        self.assertEqual(doc["k_table"]["32"], 160)
        with self.assertRaises(SystemExit):                   # written once
            self.freeze({"L1": "yes", "L2": "yes", "L3": "yes", "L4": "yes"})

    def test_literal_reading_of_no_reserve_makes_results_exploratory(self):
        self.freeze({"L1": "no", "L2": "yes", "L3": "yes", "L4": "yes"})
        doc = json.loads((self.here / "FREEZE.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["labelling"], "exploratory label")

    def test_another_answer_to_l2_to_l4_needs_a_new_protocol(self):
        with self.assertRaises(SystemExit):
            self.freeze({"L1": "yes", "L2": "no", "L3": "yes", "L4": "yes"})
        self.assertFalse((self.here / "FREEZE.json").exists())

    def test_no_freeze_after_a_failed_stage_p(self):
        self.p_record.write_text(json.dumps({"all_passed": False, "code_sha256": self.code}), encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.freeze({"L1": "yes", "L2": "yes", "L3": "yes", "L4": "yes"})

    def test_no_freeze_unless_stage_p_records_that_its_pinned_files_stayed_the_same(self):
        for changes in ({"pinned_files_unchanged_during_the_run": False}, {"pinned_files_unchanged_during_the_run": None}):
            self.write_p_record(**changes)
            with self.assertRaises(SystemExit) as stop:
                self.freeze(YES)
            self.assertIn("stayed the same", str(stop.exception))
            self.assertFalse((self.here / "FREEZE.json").exists())
        self.write_p_record()
        self.assertEqual(self.freeze(YES), 0)

    def test_stage_p_compares_its_pinned_files_at_its_start_and_at_its_end(self):
        with self.patched():
            at_start = run_v2.pinned_files()
            self.assertEqual(set(at_start), {"code_sha256", "protocol_sha256"})
            self.assertEqual(set(at_start["protocol_sha256"]), set(k.PROTOCOL_FILES))
            same = run_v2.pins_of_the_run(at_start)
            self.assertIs(same["pinned_files_unchanged_during_the_run"], True)
            self.assertEqual({name: same[name] for name in at_start}, at_start)
            for name in k.PROTOCOL_FILES:                     # a protocol file changed while the checks ran
                before = (self.here / name).read_bytes()
                (self.here / name).write_bytes(before + b" ")
                changed = run_v2.pins_of_the_run(at_start)
                self.assertIs(changed["pinned_files_unchanged_during_the_run"], False)
                self.assertEqual(changed["protocol_sha256"][name], sha(self.here / name))   # the end's files are recorded
                (self.here / name).write_bytes(before)
            self.code = {"run_v2.py": "1" * 64}               # a code file changed while the checks ran
            self.assertIs(run_v2.pins_of_the_run(at_start)["pinned_files_unchanged_during_the_run"], False)

    def test_no_freeze_if_the_code_changed_since_stage_p(self):
        self.code = {"run_v2.py": "1" * 64}
        with self.assertRaises(SystemExit):
            self.freeze({"L1": "yes", "L2": "yes", "L3": "yes", "L4": "yes"})

    def test_no_freeze_if_the_planning_values_or_weights_list_are_not_stage_ps(self):
        (self.here / run_v2.PLANNING_VALUES).write_text('{"changed": 1}', encoding="utf-8")
        with self.assertRaises(SystemExit):
            self.freeze(YES)
        self.assertFalse((self.here / "FREEZE.json").exists())
        self.write_p_record()
        self.write_p_record(weights_list_sha256="0" * 64)
        with self.assertRaises(SystemExit):
            self.freeze(YES)
        self.assertFalse((self.here / "FREEZE.json").exists())

    def test_no_freeze_if_a_weight_file_differs_from_the_list_or_is_unlisted(self):
        path = self.here / "weights/R1/gains.npy"
        original = path.read_bytes()
        path.write_bytes(original[:-1] + bytes([original[-1] ^ 1]))       # one bit of a listed file
        with self.assertRaises(SystemExit) as stop:
            self.freeze(YES)
        self.assertIn("weights/R1/gains.npy", str(stop.exception))
        self.assertFalse((self.here / "FREEZE.json").exists())
        path.write_bytes(original)
        extra = self.here / "weights/R1/extra.npy"                        # a file the list does not name
        extra.write_bytes(original)
        with self.assertRaises(SystemExit) as stop:
            self.freeze(YES)
        self.assertIn("unlisted weights/R1/extra.npy", str(stop.exception))
        self.assertFalse((self.here / "FREEZE.json").exists())
        extra.unlink()
        path.unlink()                                                     # a listed file is missing
        with self.assertRaises(SystemExit):
            self.freeze(YES)
        self.assertFalse((self.here / "FREEZE.json").exists())
        path.write_bytes(original)
        self.assertEqual(self.freeze(YES), 0)

    def test_freeze_with_this_folders_own_protocol_file(self):
        """The real PROTOCOL-V2.json, whose lead_decisions also holds notes besides L1 to L4."""
        shutil.copyfile(run_v2.HERE / "PROTOCOL-V2.json", self.here / "PROTOCOL-V2.json")
        self.write_p_record()                                 # the protocol files that stage P ran with
        real = json.loads((run_v2.HERE / "PROTOCOL-V2.json").read_text(encoding="utf-8"))
        self.assertGreater(set(real["lead_decisions"]), set(k.LEAD_DECISIONS))
        self.assertEqual(self.freeze(YES), 0)
        doc = self.freeze_document()
        self.assertEqual(doc["labelling"], real["labelling"]["confirmatory"])
        self.assertEqual(doc["operating_characteristics"], real["operating_characteristics"])
        with self.patched():
            self.assertEqual(run_v2.label_from_freeze(doc), real["labelling"]["confirmatory"])

    def test_no_freeze_if_a_protocol_file_changed_since_stage_p(self):
        """Any change to any of the three protocol files after stage P, wording included, needs
        reset-P and a new stage P (section 14)."""
        for name in k.PROTOCOL_FILES:
            with self.subTest(name=name):
                path = self.here / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaises(SystemExit) as stop:
                    self.freeze(YES)
                self.assertIn("protocol files differ from those that stage P ran with", str(stop.exception))
                self.assertFalse((self.here / "FREEZE.json").exists())
                path.write_bytes(original)
        self.assertEqual(self.freeze(YES), 0)
        self.assertEqual(self.freeze_document()["protocol_sha256"], {name: sha(self.here / name) for name in k.PROTOCOL_FILES})

    def test_no_freeze_from_a_stage_p_record_without_protocol_hashes(self):
        self.write_p_record(protocol_sha256=None)
        with self.assertRaises(SystemExit):
            self.freeze(YES)
        self.assertFalse((self.here / "FREEZE.json").exists())

    def test_the_freeze_needs_and_records_the_pinned_versions(self):
        for environment in ({"python": "3.14.8", "numpy": "2.5.5"}, dict(k.ENVIRONMENT_PINS, torch="2.14.0+cpu"), {}):
            with self.subTest(environment=environment):
                self.write_p_record(environment=environment)
                with self.assertRaises(SystemExit) as stop:
                    self.freeze(YES)
                self.assertIn("pinned versions", str(stop.exception))
                self.assertFalse((self.here / "FREEZE.json").exists())
        self.write_p_record(environment=dict(k.ENVIRONMENT_PINS, cpu_affinity=list(k.CPU_SET)))
        self.assertEqual(self.freeze(YES), 0)
        written = self.freeze_document()["environment_at_stage_P"]
        self.assertEqual((written["python"], written["numpy"], written["torch"]), ("3.14.8", "2.5.5", "2.15.0+cpu"))

    def test_the_pinned_versions_and_protocol_files_are_the_protocols(self):
        real = json.loads((run_v2.HERE / "PROTOCOL-V2.json").read_text(encoding="utf-8"))
        self.assertEqual(real["environment"]["versions"], k.ENVIRONMENT_PINS)
        self.assertEqual(k.PROTOCOL_FILES, fetch.PROTOCOL_FILES)
        got = run_v2.protocol_hashes()
        self.assertEqual(list(got), list(k.PROTOCOL_FILES))
        for name, digest in got.items():
            self.assertEqual(digest, sha(run_v2.HERE / name))

    def test_an_answer_missing_for_one_decision_stops(self):
        with self.assertRaises(SystemExit):
            self.freeze({"L1": "yes", "L2": "yes", "L3": "yes"})
        self.assertFalse((self.here / "FREEZE.json").exists())

    def test_the_freeze_is_checked_before_it_is_written(self):
        with mock.patch.object(fetch, "freeze_problems", lambda document, here: ["invented problem"]):
            with self.assertRaises(SystemExit) as stop:
                self.freeze(YES)
        self.assertIn("nothing was written", str(stop.exception))
        self.assertFalse((self.here / "FREEZE.json").exists())


class FreezeCheckOfS3AndS4Tests(FrozenFolder):
    """S3 and S4 stop unless FREEZE.json fixes the code, the weights list, every weight file and
    the planning values that are in the folder."""

    def setUp(self):
        super().setUp()
        self.assertEqual(self.freeze(YES), 0)

    def problems(self):
        with self.patched():
            return run_v2.freeze_here_problems()

    def test_everything_matches(self):
        self.assertEqual(self.problems(), [])

    def test_changed_code(self):
        self.code = {"run_v2.py": "2" * 64}
        self.assertTrue(any("code_sha256" in p for p in self.problems()))

    def test_changed_weights_list(self):
        listed = json.loads((self.here / arms.WEIGHTS_LIST).read_text(encoding="utf-8"))
        listed["note"] = "changed"
        (self.here / arms.WEIGHTS_LIST).write_text(json.dumps(listed), encoding="utf-8")
        self.assertTrue(any("weights_list_sha256" in p for p in self.problems()))

    def test_changed_weight_file(self):
        path = self.here / "weights/R1/gains.npy"
        path.write_bytes(path.read_bytes()[:-1] + b"\x01")
        self.assertTrue(any("weight files differ" in p for p in self.problems()))

    def test_changed_planning_values(self):
        (self.here / run_v2.PLANNING_VALUES).write_text('{"changed": 2}', encoding="utf-8")
        self.assertTrue(any("planning_values_sha256" in p for p in self.problems()))

    def test_s3_stops_before_writing_anything(self):
        (self.here / run_v2.PLANNING_VALUES).write_text('{"changed": 3}', encoding="utf-8")
        args = argparse.Namespace(data=self.tmp.name, subject_table="none", out=str(Path(self.tmp.name) / "out3"))
        with self.patched(), self.assertRaises(SystemExit) as stop:
            run_v2.stage_s3(args)
        self.assertIn("planning_values_sha256", str(stop.exception))
        self.assertFalse((self.here / run_v2.QUALITY_REPORT).exists())

    def test_s4_stops_before_any_error(self):
        self.code = {"run_v2.py": "3" * 64}
        args = argparse.Namespace(s3=self.tmp.name, subject_table="none", out=str(Path(self.tmp.name) / "out4"))
        with self.patched(), mock.patch.object(run_v2, "c3_problems", lambda: []), self.assertRaises(SystemExit) as stop:
            run_v2.stage_s4(args)
        self.assertIn("code_sha256", str(stop.exception))
        self.assertFalse((Path(self.tmp.name) / "out4" / run_v2.RESULTS).exists())


class ResultsLabelTests(FrozenFolder):
    """S4 takes the label of the results from FREEZE.json (lead decision L1)."""

    def label_after(self, answers):
        self.assertEqual(self.freeze(answers), 0)
        with self.patched():
            return run_v2.label_from_freeze(self.freeze_document())

    def test_yes_gives_the_confirmatory_label(self):
        self.assertEqual(self.label_after(YES), "confirmatory label")

    def test_no_gives_the_exploratory_label(self):
        self.assertEqual(self.label_after(dict(YES, L1="no")), "exploratory label")

    def test_a_label_that_does_not_follow_from_l1_stops(self):
        self.freeze(dict(YES, L1="no"))
        doc = self.freeze_document()
        doc["labelling"] = "confirmatory label"
        with self.patched(), self.assertRaises(SystemExit):
            run_v2.label_from_freeze(doc)

    def test_results_document_carries_the_freeze_label(self):
        recs = [record(100 + i, CELLS[i // 4], 0.3 + 0.01 * i) for i in range(32)]
        doc = run_v2.results_document(recs, CELLS, "exploratory label", "a" * 64, "b" * 64)
        self.assertEqual(doc["label"], "exploratory label")
        self.assertIn("FREEZE.json", doc["label_source"])

    def test_s4_writes_the_exploratory_label_after_a_no(self):
        """A whole S4 run on invented records: the gate, the subject table and the reading of the
        estimates are replaced; FREEZE.json, the score lock and the label are real."""
        self.freeze(dict(YES, L1="no"))
        outside = Path(self.tmp.name)
        s3 = outside / "s3"
        s3.mkdir()
        (s3 / "CAUSALITY.json").write_text("{}", encoding="utf-8")
        subjects = [100 + i for i in range(32)]
        (self.here / run_v2.QUALITY_REPORT).write_text(json.dumps({"people": {str(s): {} for s in subjects}}), encoding="utf-8")
        lock = {"quality_report_sha256": sha(self.here / run_v2.QUALITY_REPORT), "causality_sha256": sha(s3 / "CAUSALITY.json"),
                "freeze_sha256": sha(self.here / "FREEZE.json"), "files": {}}
        (self.here / run_v2.SCORE_LOCK).write_text(json.dumps(lock), encoding="utf-8")
        allocation = {"people": [{"subject": s, "role": "test"} for s in subjects], "test": subjects,
                      "cells": [{"cell": c} for c in CELLS]}
        table = {s: {"cell": CELLS[i // 4], "sex": float(i % 2)} for i, s in enumerate(subjects)}
        invented = {s: record(s, CELLS[i // 4], 0.3 + 0.01 * i) for i, s in enumerate(subjects)}
        args = argparse.Namespace(s3=str(s3), subject_table="invented", out=str(outside / "out4"))
        with self.patched(), mock.patch.object(run_v2, "c3_problems", lambda: []), \
                mock.patch.object(run_v2.sj, "load_allocation", lambda: allocation), \
                mock.patch.object(run_v2.sj, "read_subject_table", lambda path, wanted: table), \
                mock.patch.object(run_v2, "person_record", lambda s, values, facts, arrays: invented[s]):
            self.assertEqual(run_v2.stage_s4(args), 0)
        written = json.loads((outside / "out4" / run_v2.RESULTS).read_text(encoding="utf-8"))
        self.assertEqual(written["label"], "exploratory label")
        self.assertEqual(written["freeze_sha256"], sha(self.here / "FREEZE.json"))
        self.assertIn("version_1_rule", written)
        self.assertIn("first", written["simple_sentences"])
        self.assertIn("change_of_question", written["simple_sentences"])
        with self.patched(), mock.patch.object(run_v2, "c3_problems", lambda: []), self.assertRaises(SystemExit):
            run_v2.stage_s4(args)                                       # written once

    def test_s4_stops_when_the_score_lock_names_another_freeze(self):
        self.freeze(YES)
        outside = Path(self.tmp.name)
        (self.here / run_v2.QUALITY_REPORT).write_text("{}", encoding="utf-8")
        lock = {"quality_report_sha256": sha(self.here / run_v2.QUALITY_REPORT), "freeze_sha256": "0" * 64, "files": {}}
        (self.here / run_v2.SCORE_LOCK).write_text(json.dumps(lock), encoding="utf-8")
        args = argparse.Namespace(s3=str(outside), subject_table="invented", out=str(outside / "out4b"))
        with self.patched(), mock.patch.object(run_v2, "c3_problems", lambda: []), self.assertRaises(SystemExit) as stop:
            run_v2.stage_s4(args)
        self.assertIn("FREEZE.json differs from the score lock", str(stop.exception))


class CausalityArmsTests(unittest.TestCase):
    """The arms that stage P5 (and S3) put through the causality test are those the protocol lists."""

    def test_the_protocol_lists_the_arms_of_the_causality_test(self):
        class Arm:
            def predict(self, person, rows=None, raw=False):
                return None
        models = {name: Arm() for name in ("R1", "R1d", "A1", "A2", "M*", "C-stale", "C-nosize", "chest-only", "belly-only")}
        descriptive = {form: {"R1": Arm(), "A1": Arm()} for form in arms.DESCRIPTIVE_FORMS}
        listed = json.loads((run_v2.HERE / "PROTOCOL-V2.json").read_text(encoding="utf-8"))["stage_P"]["P5_arms"]
        forms = listed["closed_form_descriptive"]
        self.assertEqual(forms["forms"], list(arms.DESCRIPTIVE_FORMS))
        wanted = (listed["frozen_and_floor"] + ["U1", "U1 raw form"]
                  + [f"{form} {arm}" for form in forms["forms"] for arm in forms["arms_per_form"]])
        self.assertEqual(listed["person_own_rule"], ["U1 (primary target)", "U1 (raw form)"])
        with mock.patch.object(run_v2.ft, "fit_person_rule", lambda person: Arm()):
            calls = run_v2.causality_arms(models, descriptive, person=None)
        self.assertEqual(sorted(calls), sorted(wanted))
        self.assertEqual(len(calls), 22)
        with mock.patch.object(run_v2.ft, "fit_person_rule", lambda person: None):
            calls = run_v2.causality_arms(models, descriptive, person=None)
        self.assertEqual(sorted(calls), sorted(w for w in wanted if not w.startswith("U1")))
        self.assertEqual(len(calls), 20)


class StagePRerunTests(unittest.TestCase):
    """Stage P writes into this folder only after P1 to P7 have all passed; reset-P removes what a
    passed stage P wrote, so that it can be run again from the start after a later fix."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.here = Path(self.tmp.name) / "v2"
        self.here.mkdir()
        listed = run_s2.save_arrays(self.here, "weights/R1", {"gains": __import__("numpy").array(k.R1_GAINS)})
        with mock.patch.object(run_v2, "HERE", self.here):
            run_v2.write_json(self.here / arms.WEIGHTS_LIST, {"schema": "invented", "what": "invented", "files": listed})
        self.at_start = sha(self.here / arms.WEIGHTS_LIST)
        self.staging = Path(self.tmp.name) / "out" / run_v2.STAGING
        self.added = {}
        for form in ("raw", "own-zero"):
            self.added.update(run_s2.save_arrays(self.staging, f"weights/descriptive/{form}/R1",
                                                 {"gains": __import__("numpy").array([0.5, 0.2])}))
        (self.staging / run_v2.PLANNING_VALUES).write_text('{"invented": true}\n', encoding="utf-8")
        self.p_record = Path(self.tmp.name) / "P-RECORD.json"
        self.p_record.write_text(json.dumps({"weights_list_sha256_at_start": self.at_start}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_install_then_reset_restores_the_folder_byte_for_byte(self):
        with mock.patch.object(run_v2, "HERE", self.here):
            self.assertEqual(run_v2.stage_p_leftovers(), [])
            installed = run_v2.install_stage_p_files(self.staging, self.added)
            self.assertEqual(installed["weights_list_sha256"], sha(self.here / arms.WEIGHTS_LIST))
            self.assertEqual(arms.check_files(self.here, arms.read_hash_list(self.here)), [])
            self.assertEqual(len(run_v2.stage_p_leftovers()), 3)
            self.assertEqual(run_v2.stage_reset_p(argparse.Namespace(p_record=str(self.p_record))), 0)
            self.assertEqual(run_v2.stage_p_leftovers(), [])
        self.assertEqual(sha(self.here / arms.WEIGHTS_LIST), self.at_start)
        self.assertFalse((self.here / "weights/descriptive").exists())
        self.assertTrue((self.here / "weights/R1/gains.npy").is_file())

    def test_a_changed_staged_file_is_not_installed(self):
        path = self.staging / "weights/descriptive/raw/R1/gains.npy"
        path.write_bytes(path.read_bytes()[:-1] + b"\x02")
        with mock.patch.object(run_v2, "HERE", self.here), self.assertRaises(SystemExit):
            run_v2.install_stage_p_files(self.staging, self.added)
        self.assertFalse((self.here / "weights/descriptive").exists())
        self.assertEqual(sha(self.here / arms.WEIGHTS_LIST), self.at_start)

    def test_stage_p_refuses_to_start_over_an_earlier_run(self):
        with mock.patch.object(run_v2, "HERE", self.here):
            run_v2.install_stage_p_files(self.staging, self.added)
            args = argparse.Namespace(out=str(Path(self.tmp.name) / "new-out"), s2="none", data="none",
                                      subject_table="none", extra_scores="none")
            with self.assertRaises(SystemExit) as stop:
                run_v2.stage_p(args)
        self.assertIn("reset-P", str(stop.exception))

    def test_reset_refused_after_the_freeze(self):
        with mock.patch.object(run_v2, "HERE", self.here):
            run_v2.install_stage_p_files(self.staging, self.added)
            (self.here / "FREEZE.json").write_text("{}", encoding="utf-8")
            with self.assertRaises(SystemExit):
                run_v2.stage_reset_p(argparse.Namespace(p_record=str(self.p_record)))
        self.assertTrue((self.here / "weights/descriptive").exists())

    def test_reset_removes_nothing_if_the_list_would_not_come_back(self):
        self.p_record.write_text(json.dumps({"weights_list_sha256_at_start": "0" * 64}), encoding="utf-8")
        with mock.patch.object(run_v2, "HERE", self.here):
            run_v2.install_stage_p_files(self.staging, self.added)
            with self.assertRaises(SystemExit):
                run_v2.stage_reset_p(argparse.Namespace(p_record=str(self.p_record)))
        self.assertTrue((self.here / "weights/descriptive").exists())
        self.assertTrue((self.here / run_v2.PLANNING_VALUES).exists())


DRIVER = """import sys
sys.path.insert(0, sys.argv[1])
import run_v2
from run_v2 import fetch


def tip_of_the_local_copy():
    code, tip = fetch.git("rev-parse", "--verify", "--quiet", "refs/remotes/origin/main^{commit}")
    return tip if code == 0 else None


run_v2.public_main_tip = tip_of_the_local_copy   # tests only: the stage itself asks the public repository
sys.argv = ["run_v2.py"] + sys.argv[2:]
sys.exit(run_v2.main())
"""


class ScoringGateTests(unittest.TestCase):
    """S4 computes no error until seal C3v2 is on the public main branch. The stage asks the public
    repository (git ls-remote) and has no option to use a local copy; here a driver replaces that
    one function by the throwaway repository's refs/remotes/origin/main."""

    def test_no_option_to_use_a_local_copy(self):
        import subprocess
        import sys
        done = subprocess.run([sys.executable, "-I", "-B", str(run_v2.HERE / "run_v2.py"), "S4", "--s3", "x",
                               "--subject-table", "x", "--out", "x", "--local-copy-of-main"],
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 2)
        self.assertIn("unrecognized arguments: --local-copy-of-main", done.stderr)

    def test_s4_refused_then_opened(self):
        with tempfile.TemporaryDirectory() as top, tempfile.TemporaryDirectory() as outside:
            repo = Repo(top)
            repo.copy_v1(code=True)
            repo.copy_v2(["run_v2.py", "fetch.py", "v2lib", "ALLOCATION.json", "pins"])
            repo.commit_and_publish("before C3v2")
            for name in ("QUALITY-REPORT.json", "FREEZE.json"):
                (repo.v2 / name).write_text("{}\n", encoding="utf-8")
            s3 = Path(outside) / "s3"
            s3.mkdir()
            (s3 / "CAUSALITY.json").write_text("{}", encoding="utf-8")
            lock = {"quality_report_sha256": sha(repo.v2 / "QUALITY-REPORT.json"), "causality_sha256": sha(s3 / "CAUSALITY.json"),
                    "files": {}}
            (repo.v2 / "SCORE-LOCK.json").write_text(json.dumps(lock), encoding="utf-8")
            table = Path(outside) / "subject-info.csv"
            table.write_bytes(b"invented")
            driver = Path(outside) / "driver.py"
            driver.write_text(DRIVER, encoding="utf-8")
            args = [driver, repo.v2, "S4", "--s3", s3, "--subject-table", table, "--out", Path(outside) / "out"]
            code, out = repo.run(*args)
            self.assertEqual(code, 3, out)
            self.assertIn("REFUSED: scoring is closed.", out)
            self.assertIn("SCORE-LOCK.json as in this folder is not on the public main branch", out)
            self.assertFalse((Path(outside) / "out" / "results.json").exists())
            repo.commit_and_publish("C3v2")
            code, out = repo.run(*args)
            self.assertNotIn("REFUSED", out)
            self.assertIn("FREEZE.json does not fix what is in this folder", out)   # past the gate; the invented freeze stops it
            self.assertFalse((Path(outside) / "out" / "results.json").exists())


if __name__ == "__main__":
    unittest.main()
