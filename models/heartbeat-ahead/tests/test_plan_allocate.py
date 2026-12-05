"""FETCH-PLAN.json against its pinned digest, the plan's rules on invented entries, and the
allocation's self-test on invented tags (the SHA-256 of PROTOCOL.json is never used here)."""

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import allocate  # noqa: E402
import make_fetch_plan as mfp  # noqa: E402


class PlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((HERE / "FETCH-PLAN.json").read_bytes())

    def test_digest_and_totals(self):
        self.assertEqual(allocate.plan_digest(self.plan), mfp.PLAN_DIGEST)
        self.assertEqual(self.plan["digest"], mfp.PLAN_DIGEST)
        t = self.plan["totals"]
        self.assertEqual([t[f"experiment{n}"]["eligible"] for n in (2, 3, 4, 5)], [28, 26, 42, 48])
        self.assertEqual([t[f"experiment{n}"]["ranges"] for n in (2, 3, 4, 5)], [739, 814, 798, 912])
        self.assertEqual([t[f"experiment{n}"]["bytes"] for n in (2, 3, 4, 5)],
                         [331814244, 455383480, 401118094, 535654922])

    def test_root_ranges(self):
        a = self.plan["archives"]
        self.assertEqual(a["experiment4"]["root_D1"]["range"], [0, 919])
        self.assertEqual(a["experiment5"]["root_D1"]["range"], [0, 919])
        self.assertEqual([m[0] for m in a["experiment4"]["root_D1"]["members"]], [".bidsignore", "dataset_description.json"])
        self.assertEqual(a["experiment4"]["root_D2"]["range"], [0, 17345])
        self.assertEqual(a["experiment2"]["root_D2"]["range"], [4019202716, 4019204687])
        self.assertEqual(a["experiment3"]["root_D2"]["range"], [5797431049, 5797432990])

    def test_nineteen_ranges_per_person_with_belt(self):
        for e in ("experiment4", "experiment5"):
            for s, p in self.plan["people"][e].items():
                if p["eligible"]:
                    self.assertEqual(len(p["ranges"]), 19)
                    self.assertEqual(len(p["members"]), 54)

    def test_joined_members_are_the_same_persons_sidecars(self):
        for e in ("experiment2", "experiment3"):
            for s, p in self.plan["people"][e].items():
                for name in p.get("joined_members_never_decoded", []):
                    self.assertTrue(name.endswith(".json") or name.endswith("/"))
                    self.assertIn(s + "/", name)

    def entries(self, names):
        out, offset = [], 0
        for name in names:
            out.append({"name": name, "method": 0, "crc32": "00000000", "csize": 10, "size": 10, "offset": offset,
                        "last": offset + 39})
            offset += 40
        return out

    def recording_names(self, sub, ses, stim, belt=True, eog=False):
        p = f"{sub}/ses-0{ses}"
        base = f"{sub}_ses-0{ses}_task-stim0{stim}"
        names = [f"{p}/beh/{base}_recording-ecg_physio.json", f"{p}/beh/{base}_recording-ecg_physio.tsv.gz"]
        if eog:
            names += [f"{p}/beh/{base}_recording-eog_physio.json"]
        if belt:
            names += [f"{p}/beh/{base}_recording-respiration_physio.json",
                      f"{p}/beh/{base}_recording-respiration_physio.tsv.gz"]
        names += [f"{p}/eyetrack/{base}_head_eyetrack.json", f"{p}/eyetrack/{base}_head_eyetrack.tsv.gz",
                  f"{p}/eyetrack/{base}_pupil_eyetrack.json", f"{p}/eyetrack/{base}_pupil_eyetrack.tsv.gz",
                  f"derivatives/{p}/beh/{base}_desc-rpeak_timestamps.tsv.gz"]
        return names

    def test_eligibility_and_joining(self):
        names = []
        for ses, stims in ((1, (1, 2, 3)), (2, (4, 5, 6))):
            for stim in stims:
                names += self.recording_names("sub-01", ses, stim, belt=False, eog=True)
        people = mfp.plan_experiment(2, self.entries(sorted(names, key=names.index)))
        self.assertTrue(people["sub-01"]["eligible"])
        self.assertEqual(len(people["sub-01"]["joined_members_never_decoded"]), 6)
        names4 = [n for n in names]
        people4 = mfp.plan_experiment(4, self.entries(names4))
        self.assertFalse(people4["sub-01"]["eligible"])          # no belt in experiment 4: not complete


class AllocationTests(unittest.TestCase):
    def test_self_test_on_invented_tags(self):
        plan = json.loads((HERE / "FETCH-PLAN.json").read_bytes())
        result = allocate.self_test(plan)
        self.assertEqual(result["tags"], 20)
        self.assertGreaterEqual(result["transfer_ranges_min"], 600)

    def test_refuses_bad_tag(self):
        plan = json.loads((HERE / "FETCH-PLAN.json").read_bytes())
        with self.assertRaises(allocate.Refused):
            allocate.allocate("0" * 63, plan)


if __name__ == "__main__":
    unittest.main()
