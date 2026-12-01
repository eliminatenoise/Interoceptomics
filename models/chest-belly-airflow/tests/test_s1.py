"""Tests of the rules of the S1 items (section 17) on invented arrays only."""

import math
import unittest

import numpy as np

from pipeline import constants as k
from pipeline import s1


class RateTests(unittest.TestCase):
    def test_rate_and_blocks(self):
        t = np.arange(30_001) * 0.01
        facts = s1.rate_facts(t)
        self.assertAlmostEqual(facts["rate"], 100.0)
        self.assertEqual(facts["full_blocks"], 5)
        self.assertFalse(facts["changes_inside"])
        t2 = t.copy()
        t2[12_000:18_000] = t2[12_000] + np.arange(6000) * 0.0105   # one block about 5% slower
        t2[18_000:] = t2[17_999] + 0.01 + np.arange(t2.size - 18_000) * 0.01
        self.assertTrue(s1.rate_facts(t2)["changes_inside"])

    def test_rate_decision(self):
        self.assertFalse(s1.rate_decision([100.0, 101.0, 99.0])["tape_steps_divided_by_row_period"])
        self.assertTrue(s1.rate_decision([100.0, 103.0, 99.0])["tape_steps_divided_by_row_period"])
        self.assertAlmostEqual(s1.measured_seconds(125.0)["500"], 4.0)


class NoiseTests(unittest.TestCase):
    def test_noise_and_band(self):
        rng = np.random.default_rng(7)
        x = 8192 + rng.normal(0, 3.0, 6000)
        self.assertAlmostEqual(s1.noise(x), 3.0, delta=0.15)
        self.assertEqual(s1.band(0.1), 2)
        self.assertEqual(s1.band(0.26), 3)       # 8 x 0.26 = 2.08, rounded up
        self.assertEqual(s1.band(1.0), 8)

    def test_most_frequent_count(self):
        top, ties = s1.most_frequent_count(np.array([5, 5, 6, 6, 7]))
        self.assertEqual(top, 5)
        self.assertEqual(ties, [5, 6])


class EndRowTests(unittest.TestCase):
    def test_last_mask_pressure_row(self):
        p = np.zeros(5000)
        p[1000:3000] = 6.0
        counts = p / k.CMH2O_PER_COUNT + k.PRESSURE_MID_COUNT
        L, med = s1.last_mask_pressure_row(counts)
        # the median of 500 rows (mean of the 250th and 251st values) is 3 cmH2O while 250 of
        # them are at 6 cmH2O, which holds up to row 3,250
        self.assertEqual(L, 3250)
        self.assertTrue(np.isnan(med[498]))
        none, _ = s1.last_mask_pressure_row(np.full(2000, 8192.0))
        self.assertIsNone(none)

    def test_end_row_z_and_e(self):
        marked = np.zeros(10_000, dtype=bool)
        marked[2000:4000] = True
        marked[8000:9500] = True
        self.assertEqual(s1.end_row_z(marked, 7000, 10_000), 8001)
        self.assertEqual(s1.end_row_z(marked, 8500, 10_000), 10_000)
        self.assertEqual(s1.end_row_z(np.zeros(10, dtype=bool), 5, 10), 10)
        self.assertEqual(s1.end_row_e([95_700, 99_999]), 95_000)
        self.assertEqual(s1.end_row_e([119_000, 120_000]), 100_000)


class OtherItemTests(unittest.TestCase):
    def test_share_of_issue_rows(self):
        removed = np.zeros(10, dtype=bool)
        removed[:3] = True
        self.assertAlmostEqual(s1.share_of_issue_rows(removed, 9036), 0.3)

    def test_target_noise(self):
        rng = np.random.default_rng(8)
        F = rng.normal(0, 0.1, 50_000)
        marked = np.zeros(50_000, dtype=bool)
        marked[10_000:20_000] = True
        sd, count = s1.target_noise(F, marked)
        self.assertEqual(count, 10_000)
        self.assertAlmostEqual(sd, 0.1 / math.sqrt(20), delta=0.003)

    def test_steady_flow(self):
        n = 3000
        med = np.full(n, np.nan)
        med[499:1500] = 0.5
        med[1500:] = 4.1
        F = np.ones(n)
        a = np.full(n, 0.2)
        b = np.full(n, 0.1)
        out = s1.steady_flow_by_step(F, a, b, med)
        self.assertEqual(set(out), {"no mask pressure", "4.0"})
        self.assertEqual(out["4.0"]["rows"], 1500)
        table = s1.median_by_step({1: out, 2: out})
        self.assertEqual(list(table), ["no mask pressure", "4.0"])
        self.assertEqual(table["4.0"]["people"], 2)

    def test_shutter_threshold(self):
        edges = np.arange(0, 10.125, 0.25)
        weights = np.ones(40)
        weights[8:20] = 0          # empty from 2.0 to 5.0
        weights[24:28] = 0         # empty from 6.0 to 7.0
        R, uncertain, run, runs = s1.shutter_threshold(edges, weights)
        self.assertFalse(uncertain)
        self.assertEqual(run, (2.0, 5.0))
        self.assertAlmostEqual(R, 3.5)
        weights2 = np.ones(40)
        weights2[1:5] = 0          # starts at 0.25, not above 0.5
        weights2[10:13] = 0        # only 0.75 wide
        R2, uncertain2, _, _ = s1.shutter_threshold(edges, weights2)
        self.assertTrue(uncertain2)
        self.assertEqual(R2, 1.0)

    def test_shutter_histogram_weights_people_equally(self):
        edges, weights, people = s1.shutter_histogram({1: np.array([0.1, 0.1, 0.1, 3.0]), 2: np.array([5.0, -1.0, 12.0])})
        self.assertEqual(people, 2)
        self.assertAlmostEqual(weights.sum(), 2.0)
        self.assertAlmostEqual(weights[0], 0.75)
        self.assertAlmostEqual(weights[20], 1.0)

    def test_movement_percentile(self):
        x = np.zeros(20_000)
        x[10_000:] = np.arange(10_000) * 0.01
        rows = np.arange(9000, 19_997, 4)
        value = s1.movement_percentile(x, rows)
        self.assertAlmostEqual(value, 1.0, places=6)


if __name__ == "__main__":
    unittest.main()
