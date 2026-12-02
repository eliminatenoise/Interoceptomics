"""The frozen arms, the descriptive forms and the estimates of one person, on invented data only."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import run_v2
from tests_v2.invented_v2 import FLAG_NUMBERS, TABLE, invented_person, write_weights
from v2lib import arms
from v2lib import constants as k
from v2lib.v1code import fe, ft, k1, run_s2


class FrozenLoadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.hashes = write_weights(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_loads_every_arm_and_mstar_is_a3(self):
        models = arms.load_frozen(self.root)
        self.assertIs(models["M*"], models["A3"])
        self.assertEqual(tuple(models["R1"].gains), k.R1_GAINS)
        self.assertEqual(models["C-stale"].spec.delay, 100)
        self.assertEqual(len(models["A3"].weights), 3)
        self.assertEqual(models["A3"].seeds, k.MSTAR_SEEDS)

    def test_a_changed_byte_stops(self):
        path = self.root / "weights/A3/seed-20261129/head.2.bias.npy"
        data = bytearray(path.read_bytes())
        data[-1] ^= 1
        path.write_bytes(bytes(data))
        with self.assertRaises(SystemExit):
            arms.load_frozen(self.root)

    def test_an_unlisted_file_stops(self):
        np.save(self.root / "weights/A3/scaler/extra.npy", np.zeros(2))
        with self.assertRaises(SystemExit):
            arms.load_frozen(self.root)

    def test_other_gains_stop(self):
        with tempfile.TemporaryDirectory() as other:
            write_weights(other, gains=(0.7, 0.25))
            with self.assertRaises(SystemExit):
                arms.load_frozen(other)

    def test_arms_compared_with_final(self):
        final = {name: dict(arm, files=f"weights/{name}") for name, arm in arms.ARMS.items()}
        final["R1"]["gains_L_per_s_per_mm"] = list(k.R1_GAINS)
        self.assertEqual(arms.same_as_final(final), [])
        final["C-stale"] = dict(final["C-stale"], spec=dict(final["C-stale"]["spec"], delay=0))
        self.assertEqual(arms.same_as_final(final), ["C-stale"])

    def test_fold_arms(self):
        fold = arms.load_fold_arms(self.root, 3)
        self.assertEqual(fold["A3"].seeds, (20261128,))
        self.assertEqual(fold["R1"].delay, 0)


class PersonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        write_weights(cls.root)
        cls.models = arms.load_frozen(cls.root)
        cls.person, cls.columns = invented_person(seed=1)
        cls.partner, _ = invented_person(seed=2, subject=901)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_frozen_estimates(self):
        est, rule = arms.frozen_estimates(self.models, self.person)
        n = self.person.n_common
        self.assertGreater(n, 1000)
        for name in ("R0", "R1", "R1d", "A1", "A2", "M*", "C-stale", "C-nosize", "chest-only", "belly-only", "U1"):
            self.assertEqual(est[name].shape, (n,), name)
        self.assertTrue(np.array_equal(est["M*"], self.models["A3"].predict(self.person)))
        self.assertTrue(np.array_equal(est["R1"], est["R1d"]))
        self.assertIsNotNone(rule)

    def test_scoring_minimum(self):
        self.assertEqual(arms.eligible_for_scoring(self.person), self.person.n_common >= 3000)
        with mock.patch.object(k, "MIN_COMMON_ROWS_SCORING", 1):
            self.assertTrue(arms.eligible_for_scoring(self.person))

    def test_own_zero_person(self):
        p = arms.own_zero_person(self.person)
        zi, ze = p.extra["own_zero_counts"]
        self.assertEqual(int(zi), zi)
        self.assertTrue(np.array_equal(p.common, self.person.common))       # validity reads counts, not the zero
        self.assertFalse(np.array_equal(p.F, self.person.F))

    def test_forms(self):
        with mock.patch.object(k, "MIN_COMMON_ROWS_FITTING", 1), mock.patch.object(k1, "MIN_COMMON_ROWS", 1):
            people = [self.person, self.partner]
            fits = arms.fit_descriptive(people)
            self.assertEqual(set(fits), set(arms.DESCRIPTIVE_FORMS))
            with tempfile.TemporaryDirectory() as d:
                arms.save_descriptive(d, fits)
                loaded = arms.load_descriptive(d)
            for form in arms.DESCRIPTIVE_FORMS:
                self.assertTrue(np.array_equal(loaded[form]["R1"].gains, fits[form]["R1"].gains))
                rows, y, est = arms.form_estimates(self.models, loaded, self.person, form)
                self.assertTrue(np.all(np.isin(rows, self.person.common_rows)))
                self.assertEqual(y.shape, rows.shape)
                self.assertTrue(np.all(np.isfinite(y)))
                if form.startswith("ladder-"):
                    self.assertEqual(set(est), {"R0", "R1", "A1"})
                else:
                    self.assertIn("M* (frozen, not refitted)", est)
                    self.assertIn("U1", est)
            raw_rows, raw_y, _ = arms.form_estimates(self.models, loaded, self.person, "raw")
            self.assertTrue(np.array_equal(raw_y, self.person.raw[self.person.common]))

    def test_descriptive_fits_refuse_short_people(self):
        with self.assertRaises(ValueError):
            arms.fit_descriptive([self.person])

    def test_flags_and_steps(self):
        shutter, movement = arms.flag_rows(self.person, FLAG_NUMBERS)
        self.assertEqual(shutter.shape, (self.person.n_common,))
        self.assertEqual(movement.shape, (self.person.n_common,))
        labels = arms.step_labels(self.person)
        self.assertEqual(set(labels.tolist()), {"no mask pressure"})          # invented gauge stays at zero

    def test_swap(self):
        rows, est, target = arms.swap_estimates(self.models, self.person, self.partner)
        self.assertTrue(np.all(np.isin(rows, self.person.common_rows)))
        self.assertTrue(np.array_equal(est, self.models["M*"].predict(self.partner, rows)))
        self.assertEqual(target.shape, rows.shape)

    def test_person_arrays_and_record(self):
        with mock.patch.object(k, "MIN_COMMON_ROWS_FITTING", 1), mock.patch.object(k1, "MIN_COMMON_ROWS", 1):
            fits = arms.fit_descriptive([self.person, self.partner])
        arrays = run_v2.person_arrays(self.models, fits, self.person, self.partner, FLAG_NUMBERS)
        self.assertIn("estimate_Mstar", arrays)
        self.assertIn("raw_estimate_Mstar-frozen", arrays)
        self.assertNotIn("error", " ".join(arrays))                         # S3 writes no error
        with tempfile.TemporaryDirectory() as d:
            hashes = run_v2.save_npy(d, "estimates/subject-01", arrays)
            self.assertEqual(len(hashes), len(arrays))
            loaded = {p.stem: np.load(p, allow_pickle=False) for p in sorted((Path(d) / "estimates/subject-01").glob("*.npy"))}
        facts = {"excluded": None, "common_rows": self.person.n_common}
        rec = run_v2.person_record(1, {"cell": "Normal Male", "sex": 1.0}, facts, loaded)
        y = self.person.y[self.person.common]
        self.assertAlmostEqual(rec["E"]["M*"], float(np.mean(np.abs(self.models["M*"].predict(self.person) - y))), places=12)
        self.assertAlmostEqual(rec["E"]["R0"], float(np.mean(np.abs(y))), places=12)
        self.assertIn("M* (frozen, not refitted)", rec["raw"])
        self.assertEqual(rec["swap"]["rows"], arrays["swap_rows"].size)


class CausalityTests(unittest.TestCase):
    def test_every_arm_passes_and_a_leaky_arm_fails(self):
        with tempfile.TemporaryDirectory() as d:
            write_weights(d)
            models = arms.load_frozen(d)
        person, columns = invented_person(seed=3)
        with mock.patch.object(k1, "CAUSALITY_ROWS", 4), mock.patch.object(k, "MIN_COMMON_ROWS_FITTING", 1), \
                mock.patch.object(k1, "MIN_COMMON_ROWS", 1):
            fits = arms.fit_descriptive([person])
            res = run_v2.run_causality([person], {person.subject: columns}, {person.subject: TABLE}, models, fits)
            self.assertTrue(res["passed"], res)
            tested = run_v2.causality_arms(models, fits, person)
            for name in ("M*", "C-stale", "R1", "R0", "U1", "U1 raw form", "raw A1", "own-zero R1", "ladder-100 A1"):
                self.assertIn(name, tested)
            leaky = dict(fits)

            class Leak:
                def predict(self, p, rows):
                    return np.array([p.C[min(r + 50, p.C.size - 1)] for r in rows])
            leaky["raw"] = {"R1": Leak(), "A1": fits["raw"]["A1"]}
            res = run_v2.run_causality([person], {person.subject: columns}, {person.subject: TABLE}, models, leaky)
            self.assertFalse(res["passed"])


if __name__ == "__main__":
    unittest.main()
