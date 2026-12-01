"""Tests of the stage S2 runner (run_s2.py) on invented data only."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

import run_s2
from pipeline import constants as k
from pipeline import features as fe
from pipeline import fitting as ft
from tests.test_features import invented_person


class TwinSpecTests(unittest.TestCase):
    def test_twins_change_one_thing(self):
        spec = fe.InputSpec(steps=125, sequence=True)
        stale = run_s2.twin_spec(spec, "C-stale")
        self.assertEqual(stale.delay, 100)                      # 400 rows = 100 grid elements
        self.assertEqual((stale.steps, stale.level, stale.size, stale.tapes), (125, True, True, "both"))
        self.assertFalse(run_s2.twin_spec(spec, "C-nosize").size)
        self.assertEqual(run_s2.twin_spec(spec, "chest-only").tapes, "chest")
        self.assertEqual(run_s2.twin_spec(spec, "belly-only").tapes, "belly")
        with self.assertRaises(ValueError):
            run_s2.twin_spec(spec, "other")

    def test_the_a1_twins_keep_tape_steps_only(self):
        stale = run_s2.twin_spec(run_s2.SPEC_A1, "C-stale")
        self.assertEqual((stale.steps, stale.delay, stale.level, stale.size), (50, 100, False, False))
        self.assertEqual(run_s2.twin_spec(run_s2.SPEC_A1, "chest-only").n_inputs(), 50)


class WeightFileTests(unittest.TestCase):
    def test_equal_arrays_give_equal_bytes(self):
        arrays = {"a": np.arange(6.0).reshape(2, 3), "b": np.array([0.5])}
        with tempfile.TemporaryDirectory() as one, tempfile.TemporaryDirectory() as two:
            first = run_s2.save_arrays(Path(one), "x", arrays)
            second = run_s2.save_arrays(Path(two), "x", arrays)
            self.assertEqual(first, second)
            back = run_s2.load_arrays(Path(one), "x")
            np.testing.assert_array_equal(back["a"], arrays["a"])
            with self.assertRaises(FileExistsError):
                run_s2.save_arrays(Path(one), "x", arrays)        # never overwrites

    def test_a_network_read_back_from_its_files_gives_the_same_estimates(self):
        people = [invented_person(seed=s, subject=930 + s) for s in (1, 2)]
        spec = fe.InputSpec(steps=25)
        scaler = ft.fit_scaler(people, spec)
        weights, _, _, _ = ft.train_network("A2", people, spec, k.FOLD_SEED, 20, 64, None, scaler)
        net = ft.Network("A2", spec, scaler, [weights], (k.FOLD_SEED,), 20, [])
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            hashes = run_s2.save_arrays(root, "weights/A2/scaler", run_s2.scaler_arrays(scaler))
            hashes.update(run_s2.save_arrays(root, f"weights/A2/seed-{k.FOLD_SEED}", weights))
            final = {"arms": {"A2": {"kind": "A2", "spec": {"steps": 25, "delay": 0, "tapes": "both", "level": True,
                                                            "size": True, "sequence": False},
                                     "seeds": [k.FOLD_SEED], "updates": 20, "files": "weights/A2"}}}
            back = run_s2.load_arm(root, final, "A2")
            run_s2.check_weight_files(root, hashes)
            np.testing.assert_array_equal(back.predict(people[0]), net.predict(people[0]))
            (root / next(iter(hashes))).write_bytes(b"changed")
            with self.assertRaises(SystemExit):
                run_s2.check_weight_files(root, hashes)


class GuardTests(unittest.TestCase):
    def test_output_inside_the_repository_is_refused(self):
        with self.assertRaises(SystemExit):
            run_s2.refuse_inside_repository(run_s2.HERE / "s2-output")

    def test_updates_may_only_be_halved_as_the_slow_fit_rule_says(self):
        script = str(run_s2.HERE / "run_s2.py")
        done = subprocess.run([sys.executable, "-I", "-B", script, "folds", "--data", "x", "--subject-table", "y",
                               "--out", "z", "--updates-A2", "15000"], capture_output=True, text=True)
        self.assertEqual(done.returncode, 2)
        self.assertIn("may only be 10000", done.stderr)


if __name__ == "__main__":
    unittest.main()
