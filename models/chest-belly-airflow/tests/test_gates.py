"""Tests of the gates before the freeze (section 14) on invented data only."""

import unittest

import numpy as np

from pipeline import constants as k
from pipeline import features as fe
from pipeline import fitting as ft
from pipeline import gates
from tests.invented import invented_counts
from tests.test_features import TABLE, invented_person


class CausalityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.columns = invented_counts(rows=20_000, seed=4)
        cls.people = [invented_person(seed=4, subject=904), invented_person(seed=5, subject=905)]

    def test_rows_are_drawn_from_common_rows(self):
        common = self.people[0].common_rows
        rows = gates.causality_rows(904, common)
        self.assertEqual(rows.size, min(200, common.size))
        self.assertTrue(set(rows.tolist()) <= set(common.tolist()))
        np.testing.assert_array_equal(rows, gates.causality_rows(904, common))

    def test_rows_without_replacement_and_independent_of_the_callers_order(self):
        common = self.people[0].common_rows
        self.assertGreater(common.size, 200)
        rows = gates.causality_rows(904, common)
        self.assertEqual(len(set(rows.tolist())), 200)                       # no row drawn twice
        expected = np.sort(np.random.default_rng([20261128, 904]).choice(np.sort(common), size=200, replace=False))
        np.testing.assert_array_equal(rows, expected)
        shuffled = np.random.default_rng(3).permutation(common)
        np.testing.assert_array_equal(gates.causality_rows(904, shuffled), rows)
        np.testing.assert_array_equal(gates.causality_rows(904, np.concatenate([shuffled, common])), rows)
        few = common[:50]
        np.testing.assert_array_equal(gates.causality_rows(904, few[::-1]), few)   # fewer than 200: all

    def test_changed_columns(self):
        cut = gates.changed_columns(self.columns, 12_000, 904, "cut")
        self.assertEqual(cut.shape[0], 12_000)
        noisy = gates.changed_columns(self.columns, 12_000, 904, "noise")
        np.testing.assert_array_equal(noisy[:12_000], self.columns[:12_000])
        np.testing.assert_array_equal(noisy[:, 0], self.columns[:, 0])          # time stamps kept
        self.assertTrue(((noisy[12_000:, 1:] >= 0) & (noisy[12_000:, 1:] <= 16_383)).all())

    def test_noise_is_six_draws_per_row_with_the_first_unused(self):
        noisy = gates.changed_columns(self.columns, 12_000, 904, "noise")
        draw = np.random.default_rng([20261128, 904, 12_000]).integers(0, 16384, size=(8_000, 6))
        np.testing.assert_array_equal(noisy[12_000:, 1:], draw[:, 1:])    # gauge, insp, exp, chest, belly
        np.testing.assert_array_equal(noisy[12_000:, 0], self.columns[12_000:, 0])
        with self.assertRaises(ValueError):
            gates.changed_columns(self.columns[:, :5], 12_000, 904, "noise")

    def test_pipeline_arms_pass_and_a_leaky_arm_fails(self):
        p = self.people[0]
        r1 = ft.fit_two_gains(self.people)
        a1 = ft.fit_ridge(self.people, fe.InputSpec(steps=50, level=False, size=False))[1.0]
        spec2 = fe.InputSpec(steps=25)
        a2 = ft.fit_network("A2", self.people, spec2, (k.FOLD_SEED,), 3, 32)
        arms = {"R0": lambda person, rows: np.zeros(len(rows)), "R1": r1.predict, "A1": a1.predict, "A2": a2.predict}
        result = gates.causality_test(p, self.columns, TABLE, [a1.spec, spec2], arms)
        self.assertTrue(result["passed"], result["failures"][:3])
        self.assertEqual(result["rows"], 200)

        def leaky(person, rows):
            r = np.asarray(rows)
            return person.C[np.minimum(r + 5, person.C.size - 1)]          # reads a later row
        bad = gates.causality_test(p, self.columns, TABLE, [], {"leaky": leaky})
        self.assertFalse(bad["passed"])

    def test_refuses_another_persons_recording(self):
        with self.assertRaises(ValueError):
            gates.causality_test(self.people[1], self.columns, TABLE, [], {})


class OtherGateTests(unittest.TestCase):
    def test_sensitivity_gate_counts_excluded_as_failures(self):
        fitting = list(range(1, 49))
        r0 = {s: 1.0 for s in fitting}
        r1 = {s: 0.5 for s in fitting[:41]}               # 7 people excluded
        u1 = {s: 0.5 for s in fitting}
        out = gates.sensitivity_gate(r1, u1, r0, fitting)
        self.assertEqual(out["R1_beats_R0"], 41)
        self.assertTrue(out["passed"])
        r1[1] = 2.0
        r1[2] = 2.0
        self.assertFalse(gates.sensitivity_gate(r1, u1, r0, fitting)["passed"])

    def test_half_width_and_detectable_effect(self):
        d = np.array([0.0, 0.2, 0.4])
        hw, s = gates.expected_half_width(d)
        self.assertAlmostEqual(s, 0.2)                                   # divides by n - 1
        self.assertAlmostEqual(hw, 1.96 * 0.2 / np.sqrt(32))
        out = gates.detectable_effect(d)
        self.assertAlmostEqual(out["s"], 0.2)
        self.assertAlmostEqual(out["detectable_effect"], 0.545 * 0.2)
        self.assertFalse(out["return_to_the_lead"])

    def test_spread_is_the_sample_standard_deviation(self):
        d = np.array([0.1, -0.3, 0.25, 0.4, 0.0])
        n = d.size
        by_hand = np.sqrt(((d - d.mean()) ** 2).sum() / (n - 1))
        self.assertAlmostEqual(gates.spread(d), by_hand)
        self.assertNotAlmostEqual(gates.spread(d), float(np.std(d)))


if __name__ == "__main__":
    unittest.main()
