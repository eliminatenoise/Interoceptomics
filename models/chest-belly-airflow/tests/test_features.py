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


class LaterWindowTests(unittest.TestCase):
    """The rows of the horizon ladder (S1 completion of 2 December 2026, PROTOCOL.md section 9),
    on invented recordings: a common row i is used for the window ending h rows later if row
    i + h is not after T and common-row rules 1 and 2 hold at row i + h."""

    RAIL_ROWS = (15_031, 15_040)          # rows at a rail (target-invalid), numbered from 1
    SPLIT_AFTER_ROW = 17_009              # a split lies between rows 17,009 and 17,010

    @classmethod
    def setUpClass(cls):
        columns = invented_counts(rows=20_000, seed=7)
        first, last = cls.RAIL_ROWS
        columns[first - 1:last, 2] = 14_800                              # inspiratory count at a rail
        columns[cls.SPLIT_AFTER_ROW:, 0] += 1.0                          # time stamps jump by 1 s
        cls.person = fe.build_person(907, rd.recording_from_columns(columns), TABLE, TEST_S1)
        short = invented_counts(rows=19_060, seed=8)                     # T = 19,060, E = 19,000
        cls.short = fe.build_person(908, rd.recording_from_columns(short), TABLE, TEST_S1)

    def used(self, person, h, row):
        ladder = fe.later_window_person(person, h)
        return bool(ladder.common[np.searchsorted(ladder.rows, row)])

    def common(self, person, row):
        return bool(person.common[np.searchsorted(person.rows, row)])

    def test_preconditions_of_the_invented_recordings(self):
        p = self.person
        for row in (15_000, 15_012, 15_060, 16_988, 17_000):
            self.assertTrue(self.common(p, row), row)
        self.assertFalse(self.common(p, 15_040))                         # rule 1 at the issue row fails
        self.assertFalse(p.valid[15_030] or p.valid[15_039])
        self.assertTrue(self.common(self.short, 19_000))
        self.assertEqual(self.short.T, 19_060)

    def test_rule_1_at_the_later_row(self):
        p = self.person
        self.assertEqual([self.used(p, h, 15_000) for h in (20, 50, 100)], [True, False, True])
        self.assertEqual([self.used(p, h, 15_012) for h in (20, 50, 100)], [False, True, True])

    def test_rule_2_at_the_later_row(self):
        p = self.person
        self.assertEqual([self.used(p, h, 16_988) for h in (20, 50, 100)], [True, False, False])
        self.assertEqual([self.used(p, h, 17_000) for h in (20, 50, 100)], [False, False, False])

    def test_only_common_rows_are_used(self):
        p = self.person
        rules = fe.later_target_rules(p, 100)
        at = np.searchsorted(p.rows, 15_040)
        self.assertTrue(rules["rule1"][at] and rules["rule2"][at])       # the later target is valid
        self.assertFalse(self.used(p, 100, 15_040))                      # but the issue row is not common
        for h in (20, 50, 100):
            ladder = fe.later_window_person(p, h)
            self.assertFalse((ladder.common & ~p.common).any())

    def test_the_later_row_must_not_be_after_T(self):
        s = self.short
        self.assertEqual([self.used(s, h, 19_000) for h in (20, 50, 100)], [True, True, False])
        ladder = fe.later_window_person(s, 100)
        self.assertTrue(np.isnan(ladder.y[np.searchsorted(ladder.rows, 19_000)]))

    def test_target_is_the_primary_target_at_the_later_row(self):
        p = self.person
        for h in (20, 50, 100):
            ladder = fe.later_window_person(p, h)
            for row in ladder.common_rows[::97]:
                end = row + h                                           # row number; elements end-1 back
                window = slice(end - 6000, end)
                expected = p.F[end - 20:end].mean() - p.F[window][p.valid[window]].mean()
                self.assertAlmostEqual(ladder.y[np.searchsorted(ladder.rows, row)], expected)
            self.assertTrue(np.isfinite(ladder.y[ladder.common]).all())
            self.assertTrue(np.isnan(ladder.raw).all())

    def test_with_no_shift_the_rules_are_the_common_row_rules(self):
        for p in (self.person, self.short):
            rules = fe.later_target_rules(p, 0)
            np.testing.assert_array_equal(rules["rule1"], p.extra["rules"]["rule1"])
            np.testing.assert_array_equal(rules["rule2"], p.extra["rules"]["rule2"])

    def test_only_the_three_windows(self):
        for h in (0, 30, 101):
            with self.assertRaises(ValueError):
                fe.later_window_person(self.person, h)

    def test_people_and_weights(self):
        from unittest import mock
        from pipeline import constants as k
        from pipeline import fitting as ft
        self.assertEqual(fe.later_window_people([self.person, self.short], 50), [])   # under 15,000 common rows
        with mock.patch.object(k, "MIN_COMMON_ROWS", 1):
            ladder = fe.later_window_people([self.person, self.short], 50)
        self.assertEqual([p.subject for p in ladder], [907, 908])
        r1 = ft.fit_two_gains(ladder)                                    # fitted on the ladder rows
        self.assertEqual(r1.predict(ladder[0]).shape, (ladder[0].n_common,))
        self.assertLess(ladder[0].n_common, self.person.n_common)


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
