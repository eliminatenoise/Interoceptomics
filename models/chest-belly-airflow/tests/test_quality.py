"""Tests of the quality rules (section 10) on invented arrays only."""

import unittest

import numpy as np

from pipeline import constants as k
from pipeline import quality as q


class SlidingTests(unittest.TestCase):
    def test_sliding_max_min_equal_brute_force(self):
        rng = np.random.default_rng(3)
        for n, w in ((50, 7), (1000, 1501 // 10), (37, 37), (12, 1)):
            x = rng.normal(size=n)
            brute_max = np.array([x[s:s + w].max() for s in range(n - w + 1)])
            brute_min = np.array([x[s:s + w].min() for s in range(n - w + 1)])
            np.testing.assert_array_equal(q.sliding_max(x, w), brute_max)
            np.testing.assert_array_equal(q.sliding_min(x, w), brute_min)

    def test_sliding_does_not_look_ahead(self):
        rng = np.random.default_rng(4)
        x = rng.normal(size=500)
        y = x.copy()
        y[300:] = 99.0
        np.testing.assert_array_equal(q.sliding_max(x, 40)[:261], q.sliding_max(y, 40)[:261])

    def test_window_counts(self):
        flags = np.array([1, 0, 1, 1, 0, 1], dtype=bool)
        np.testing.assert_array_equal(q.window_counts(flags, 3), [-1, -1, 2, 2, 2, 2])


class MarkTests(unittest.TestCase):
    def test_gaps_and_splits(self):
        t = np.array([0.0, 0.01, 0.02, 0.20, 0.21, 0.19, 0.22])
        gap = q.gaps(t, 0.1)
        np.testing.assert_array_equal(gap, [False, False, False, True, False, True, False])
        self.assertEqual(q.splits_in_window(gap, 2, 3), 0)       # rows 1-3
        self.assertEqual(q.splits_in_window(gap, 3, 2), 1)       # rows 3-4 hold the split
        self.assertEqual(q.splits_in_window(gap, 4, 1), 0)

    def test_rail(self):
        g = np.array([8000, 1638, 8000, 8000])
        i = np.array([8000, 8000, 14746, 8000])
        e = np.array([8000, 8000, 8000, 1639])
        np.testing.assert_array_equal(q.at_rail(g, i, e), [False, True, True, False])

    def test_not_breathed_through(self):
        n = 5000
        rng = np.random.default_rng(5)
        g = 8192 + rng.integers(-1, 2, n)
        i = 8178 + rng.integers(-1, 2, n)
        e = 8186 + rng.integers(-1, 2, n)
        g[:2000] += (50 * np.sin(np.arange(2000) / 40)).astype(int)   # breathing
        gap = np.zeros(n, dtype=bool)
        marked = q.not_breathed_through(g, i, e, (2, 2, 2), gap)
        self.assertFalse(marked[:1900].any())
        self.assertTrue(marked[2100:].all())
        # a window of exactly 1,501 quiet rows is marked; 1,500 is not
        g2 = 8192 + (50 * np.sin(np.arange(n) / 40)).astype(int)
        g2[1000:2501] = 8192
        m2 = q.not_breathed_through(g2, np.full(n, 8178), np.full(n, 8186), (2, 2, 2), gap)
        self.assertEqual(m2.sum(), 1501)
        g2[2500] = 8300
        m3 = q.not_breathed_through(g2, np.full(n, 8178), np.full(n, 8186), (2, 2, 2), gap)
        self.assertEqual(m3.sum(), 0)
        # no window spans a split
        gap2 = np.zeros(n, dtype=bool)
        gap2[1700] = True
        g2[2500] = 8192
        self.assertEqual(q.not_breathed_through(g2, np.full(n, 8178), np.full(n, 8186), (2, 2, 2), gap2).sum(), 0)

    def test_runs(self):
        self.assertEqual(q.runs(np.array([0, 1, 1, 0, 1], dtype=bool)), [(1, 2), (4, 4)])
        self.assertEqual(q.runs(np.zeros(3, dtype=bool)), [])

    def test_faults_and_zone(self):
        c = np.zeros(300)
        b = np.zeros(300)
        c[50:] += 1.5
        fault = q.tape_faults(c, b)
        self.assertEqual(np.flatnonzero(fault).tolist(), [50])
        zone = q.fault_zone(fault)
        self.assertEqual(np.flatnonzero(zone).tolist(), list(range(50, 151)))
        b[80] = 1.0   # exactly 1 mm is not a fault
        self.assertEqual(np.flatnonzero(q.tape_faults(np.zeros(300), b)).tolist(), [])


class CommonRowTests(unittest.TestCase):
    def setUp(self):
        self.T = 20_000
        t = np.arange(self.T)
        self.C = 900 + 5 * np.sin(2 * np.pi * t / 400)
        self.B = 800 + 4 * np.sin(2 * np.pi * t / 400)
        self.valid = np.ones(self.T, dtype=bool)
        self.gap = np.zeros(self.T, dtype=bool)
        self.zone = np.zeros(self.T, dtype=bool)
        self.rows = q.issue_rows(19_996)

    def rules(self):
        return q.common_rows(self.T, self.rows, self.valid, self.gap, self.zone, self.C, self.B, 1.0)

    def test_all_common(self):
        self.assertTrue(self.rules()["common"].all())
        self.assertEqual(self.rows[0], 9000)
        self.assertEqual(self.rows[1] - self.rows[0], 4)

    def test_rule1_target_window(self):
        self.valid[12_000 - 1] = False                       # row 12,000
        common = dict(zip(self.rows.tolist(), self.rules()["rule1"].tolist()))
        self.assertFalse(common[12_000])
        self.assertFalse(common[12_016])                       # rows 11,997..12,016 include it
        self.assertTrue(common[12_020])                        # rows 12,001..12,020 do not

    def test_rule2_split_and_count(self):
        self.gap[10_000] = True                              # split between rows 10,000 and 10,001
        r = self.rules()
        d = dict(zip(self.rows.tolist(), r["split"].tolist()))
        self.assertFalse(d[10_004])
        self.assertFalse(d[15_996])                            # rows 9,997..15,996 hold the split
        self.assertTrue(d[16_000])                             # rows 10,001..16,000 do not
        self.valid[:] = True
        self.valid[9000:12_100] = False
        d2 = dict(zip(self.rows.tolist(), self.rules()["valid3000"].tolist()))
        self.assertFalse(d2[15_000])

    def test_rule3_fault_zone(self):
        self.zone[11_000 - 1] = True                         # row 11,000
        d = dict(zip(self.rows.tolist(), self.rules()["rule3"].tolist()))
        self.assertFalse(d[11_000])
        self.assertFalse(d[14_396])                            # rows 10,997..14,396
        self.assertTrue(d[14_400])                             # rows 11,001..14,400

    def test_rule4_tape_range(self):
        self.C[12_000:] = 900.0                              # chest still from row 12,001
        d = dict(zip(self.rows.tolist(), self.rules()["rule4"].tolist()))
        self.assertTrue(d[14_000])
        self.assertFalse(d[16_000])                            # rows 13,001..16,000 still
        self.assertFalse(d[15_400])                            # rows 12,401..15,400 still

    def test_rule4_older_window_alone(self):
        self.C[10_000:13_600] = 900.0                        # chest still on rows 10,001..13,600
        d = dict(zip(self.rows.tolist(), self.rules()["rule4"].tolist()))
        self.assertFalse(d[14_000])                            # rows 10,601..13,600 still; 11,001..14,000 move
        self.assertTrue(d[17_200])


class StepAndFlagTests(unittest.TestCase):
    def test_pressure_step(self):
        steps = q.pressure_step(np.array([1.99, 2.0, 4.2, 4.3, 11.8]))
        self.assertTrue(np.isnan(steps[0]))
        np.testing.assert_array_equal(steps[1:], [2.0, 4.0, 4.5, 12.0])

    def test_rolling_median(self):
        x = np.arange(1000, dtype=float)
        med = q.rolling_median(x, 500, np.array([499, 999]))
        np.testing.assert_array_equal(med, [249.5, 749.5])

    def test_shutter(self):
        F = np.zeros(300)
        P = np.zeros(300)
        F[90:100] = -0.5
        F[100] = 0.05
        P[100] = 3.0
        cand, rise = q.shutter_candidates(F, P)
        self.assertIn(100, cand.tolist())
        self.assertAlmostEqual(rise[cand.tolist().index(100)], 3.0)
        flag = q.shutter_flag(300, cand, rise, 2.0)
        self.assertEqual(np.flatnonzero(flag).tolist(), list(range(100, 201)))

    def test_movement_flag(self):
        C = np.zeros(12_000)
        B = np.zeros(12_000)
        C[9500:] = 10.0
        rows = q.issue_rows(11_000)
        flag = q.movement_flag(C, B, rows, (5.0, 5.0))
        d = dict(zip(rows.tolist(), flag.tolist()))
        self.assertFalse(d[9496])
        self.assertTrue(d[9504])          # change over 100 rows exceeds 5 mm
        self.assertTrue(d[10_096])        # still within 500 rows of row 9,600
        self.assertFalse(d[10_200])


if __name__ == "__main__":
    unittest.main()
