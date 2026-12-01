"""Tests of the inputs and the target (section 9) on invented data only."""

import unittest

import numpy as np

from pipeline import features as fe
from pipeline import reading as rd
from tests.invented import invented_counts

TEST_S1 = {
    "G_seconds": 0.1,
    "tape_steps_divided_by_row_period": False,
    "band_counts": {"gauge": 3, "inspiratory": 3, "expiratory": 3},
    "E": 19_000,
    "smallest_tape_range_mm": 1.0,
}
TABLE = {"height_cm": 170.0, "weight_kg": 70.0, "sex": 1.0, "chest_depth_cm": 20.0, "chest_width_cm": 30.0}


def invented_person(seed=1, rows=20_000, subject=900):
    rec = rd.recording_from_columns(invented_counts(rows=rows, seed=seed))
    return fe.build_person(subject, rec, TABLE, TEST_S1)


class StepTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(11)
        self.C = np.cumsum(rng.normal(size=12_000))
        self.B = np.cumsum(rng.normal(size=12_000))
        self.steps = fe.grid_steps(self.C, self.B)
        self.level = fe.grid_level(self.C, self.B)

    def test_grid_step_definition(self):
        i = 9000
        j = fe.grid_index([i])[0]
        for k_back in range(5):
            expected = self.C[i - 4 * k_back - 1] - self.C[i - 4 * k_back - 5]
            self.assertAlmostEqual(self.steps[0, j - k_back], expected)

    def test_gather_order_and_delay(self):
        spec = fe.InputSpec(steps=50, level=False, size=False)
        tape, blocks = fe.gather(self.steps, self.level, np.zeros(7), fe.grid_index([9000]), spec)
        self.assertEqual(tape.shape, (1, 2, 50))
        self.assertEqual(blocks.shape, (1, 0))
        self.assertAlmostEqual(tape[0, 0, -1], self.C[8999] - self.C[8995])       # newest last
        self.assertAlmostEqual(tape[0, 1, 0], self.B[9000 - 196 - 1] - self.B[9000 - 200 - 1])
        stale = fe.InputSpec(steps=50, delay=fe.STALE_GRID, level=False, size=False)
        tape2, _ = fe.gather(self.steps, self.level, np.zeros(7), fe.grid_index([9000]), stale)
        self.assertAlmostEqual(tape2[0, 0, -1], self.C[8599] - self.C[8595])      # 400 rows older

    def test_gather_refuses_missing_history(self):
        with self.assertRaises(ValueError):
            fe.gather(self.steps, self.level, np.zeros(7), fe.grid_index([400]), fe.InputSpec(steps=125))

    def test_level_block(self):
        i = 9000
        j = fe.grid_index([i])[0]
        window = self.C[i - 3000:i]
        self.assertAlmostEqual(self.level[0, j], self.C[i - 1] - window.mean())
        self.assertAlmostEqual(self.level[1, j], window.max() - window.min())
        self.assertTrue(np.isnan(fe.grid_level(self.C, self.B)[0, fe.grid_index([2996])[0]]))

    def test_input_counts(self):
        self.assertEqual(fe.InputSpec(steps=50).n_inputs(), 111)
        self.assertEqual(fe.InputSpec(steps=25).n_inputs(), 61)
        self.assertEqual(fe.InputSpec(steps=50, size=False).n_inputs(), 104)
        self.assertEqual(fe.InputSpec(steps=50, tapes="chest").n_inputs(), 50 + 2 + 6)
        self.assertEqual(fe.InputSpec(steps=50, level=False, size=False).n_inputs(), 100)

    def test_inputs_do_not_look_ahead(self):
        C2, B2 = self.C.copy(), self.B.copy()
        C2[9000:] += 50.0
        B2[9000:] = 0.0
        spec = fe.InputSpec(steps=125)
        a = fe.gather(self.steps, self.level, np.ones(7), fe.grid_index([9000]), spec)
        b = fe.gather(fe.grid_steps(C2, B2), fe.grid_level(C2, B2), np.ones(7), fe.grid_index([9000]), spec)
        np.testing.assert_array_equal(a[0], b[0])
        np.testing.assert_array_equal(a[1], b[1])


class TargetTests(unittest.TestCase):
    def test_primary_target_brute_force(self):
        rng = np.random.default_rng(12)
        F = rng.normal(size=10_000)
        valid = rng.random(10_000) > 0.1
        rows = np.array([6000, 8000, 9996])
        y = fe.primary_target(F, valid, rows)
        for r, value in zip(rows, y):
            window = slice(r - 6000, r)
            expected = F[r - 20:r].mean() - F[window][valid[window]].mean()
            self.assertAlmostEqual(value, expected)
        np.testing.assert_allclose(fe.raw_target(F, rows), [F[r - 20:r].mean() for r in rows])

    def test_later_window(self):
        F = np.arange(10_000, dtype=float)
        valid = np.ones(10_000, dtype=bool)
        y = fe.later_window_target(F, valid, np.array([7000]), 50)
        self.assertAlmostEqual(y[0], F[7030:7050].mean() - F[1050:7050].mean())


class PersonTests(unittest.TestCase):
    def test_build_person(self):
        p = invented_person()
        self.assertEqual(p.rows[0], 9000)
        self.assertEqual(p.rows[-1], 19_000)
        self.assertGreater(p.n_common, 0)
        self.assertEqual(p.size.shape, (7,))
        self.assertTrue(np.isfinite(p.y[p.common]).all())

    def test_build_refuses_unset_numbers(self):
        rec = rd.recording_from_columns(invented_counts(rows=12_000))
        unset = dict(TEST_S1, E=None)
        with self.assertRaises(RuntimeError):
            fe.build_person(1, rec, TABLE, unset)

    def test_s1_numbers_are_set(self):
        from pipeline import constants as k
        self.assertEqual(k.s1_value("E"), 100_000)
        self.assertEqual(k.s1_value("band_counts"), {"gauge": 60, "inspiratory": 12, "expiratory": 15})


if __name__ == "__main__":
    unittest.main()
