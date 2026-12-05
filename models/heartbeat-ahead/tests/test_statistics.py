"""Statistics on hand-built cases: the exact null against brute force (n <= 14, with ties), the k
tables, Hodges-Lehmann, labels, Holm, Clopper-Pearson and the operating characteristics' machinery."""

import itertools
import math
import unittest

import numpy as np

from pipeline import constants as k
from pipeline import statistics as st
from pipeline.opchar import _batch_stats


def brute_p(x):
    x = np.asarray(x, dtype=float)
    nz = x[x != 0]
    ranks = st.midranks(np.abs(nz))
    w = ranks[nz > 0].sum()
    sums = [sum(r for r, s in zip(ranks, signs) if s) for signs in itertools.product((0, 1), repeat=nz.size)]
    below = sum(1 for s in sums if s <= w + 1e-9)
    above = sum(1 for s in sums if s >= w - 1e-9)
    return min(1.0, 2 * min(below, above) / 2 ** nz.size)


class TestNull(unittest.TestCase):
    def test_exact_null_against_brute_force(self):
        rng = np.random.default_rng(1)
        for n in range(1, 15):
            for trial in range(3):
                x = np.round(rng.normal(0.01, 0.03, n), 2 if trial == 2 else 6)   # trial 2 has ties
                if trial == 1 and n > 2:
                    x[0] = 0.0
                self.assertAlmostEqual(st.signed_rank_test(x)["p"], brute_p(x), places=12)

    def test_k_tables(self):
        self.assertEqual([st.k_value(n) for n in range(24, 31)], [82, 90, 99, 108, 117, 127, 138])
        self.assertEqual([st.k_value(n, k.TRANSFER_TAIL) for n in range(20, 25)], [46, 52, 58, 65, 73])

    def test_k_by_definition(self):
        for n in (8, 12, 20):
            counts = st.untied_counts(n)
            kk = st.k_value(n)
            self.assertLessEqual(counts[:kk].sum() / 2 ** n, 0.025)
            self.assertGreater(counts[:kk + 1].sum() / 2 ** n, 0.025)

    def test_interval_and_p_agree_without_ties(self):
        rng = np.random.default_rng(2)
        for _ in range(200):
            x = rng.normal(0.01, 0.03, 24)
            lo, hi, _ = st.walsh_interval(x)
            self.assertEqual(not (lo <= 0 <= hi), st.signed_rank_test(x)["p"] < 0.05)

    def test_hodges_lehmann(self):
        self.assertEqual(st.hodges_lehmann([1.0, 2.0, 9.0]), 3.5)   # Walsh averages 1, 1.5, 2, 5, 5.5, 9
        self.assertEqual(st.hodges_lehmann([0.0]), 0.0)


class TestLabels(unittest.TestCase):
    def comp(self, hl, p, pos, n=30, lo=0.01, hi=0.05):
        return {"n": n, "HL": hl, "p": p, "positive": pos, "lower": lo, "upper": hi}

    def test_positive_needed(self):
        self.assertEqual([st.positive_needed(n) for n in (24, 30, 20)], [16, 20, 14])

    def test_supported_and_reasons(self):
        good_r = self.comp(0.03, 0.001, 25)
        good_t = self.comp(0.02, 0.001, 25)
        self.assertEqual(st.verdict_label(30, 24, good_r, good_t, good_t, 0.002, 0.05, None)[0], "Supported")
        lab, failed = st.verdict_label(30, 24, good_r, self.comp(0.005, 0.2, 18), good_t, 0.2, 0.05, None)
        self.assertEqual((lab, failed), ("Not supported", ["delayed twin"]))
        lab, failed = st.verdict_label(30, 24, good_r, good_t, good_t, 0.06, 0.05, None)
        self.assertEqual((lab, failed), ("Not supported", ["correction"]))
        self.assertEqual(st.verdict_label(23, 24, good_r, good_t, good_t, 0.0, 0.05, None)[0], "Not assessable")

    def test_bounded_no_and_sensitivity(self):
        low = self.comp(0.001, 0.5, 15, lo=-0.01, hi=0.015)
        t = self.comp(0.0, 0.9, 15, lo=-0.01, hi=0.01)
        self.assertEqual(st.verdict_label(30, 24, low, t, t, 0.9, 0.05, True)[0], "Bounded no")
        lab, failed = st.verdict_label(30, 24, low, t, t, 0.9, 0.05, False)
        self.assertEqual(lab, "Not supported")
        self.assertIn("sensitivity", failed)

    def test_holm(self):
        self.assertEqual(st.holm(0.01, 0.04), (0.02, 0.04))
        self.assertEqual(st.holm(0.04, 0.01), (0.04, 0.02))
        self.assertEqual(st.holm(0.03, 0.02), (0.04, 0.04))
        self.assertEqual(st.holm(1.0, 0.6), (1.0, 1.0))

    def test_clopper_pearson(self):
        lo, hi = st.clopper_pearson(0, 10)
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 1 - 0.025 ** 0.1, places=9)
        lo, hi = st.clopper_pearson(5, 10)
        self.assertAlmostEqual(lo, 0.18708602, places=6)
        self.assertAlmostEqual(hi, 0.81291398, places=6)

    def test_thresholds_and_tails(self):
        self.assertAlmostEqual(k.T_REF, 0.0202027, places=7)
        self.assertAlmostEqual(k.T_TWIN, 0.0100503, places=7)
        self.assertAlmostEqual(st.binomial_tail_below(24, 30, 0.9), 0.026, places=3)
        self.assertAlmostEqual(st.binomial_tail_below(24, 30, 0.875), 0.073, places=3)


class TestOpcharMachinery(unittest.TestCase):
    def test_batch_stats_match_single(self):
        rng = np.random.default_rng(3)
        L = rng.normal(0.02, 0.03, (5, 24))
        hl, p, pos, lo, hi = _batch_stats(L)
        for i in range(5):
            c = st.comparison(L[i])
            self.assertAlmostEqual(hl[i], c["HL"], places=12)
            self.assertAlmostEqual(p[i], c["p"], places=12)
            self.assertEqual(pos[i], c["positive"])
            self.assertAlmostEqual(lo[i], c["lower"], places=12)
            self.assertAlmostEqual(hi[i], c["upper"], places=12)


    def test_operating_characteristics_without_swapped_twins(self):
        """When C-length drops the swapped twins, the simulation runs on the reference and the delayed twin
        alone and still records every figure, the half-width included (n6)."""
        from unittest import mock
        from pipeline import opchar
        rng = np.random.default_rng(4)
        V3 = np.column_stack([rng.normal(0.04, 0.03, 40), rng.normal(0.02, 0.02, 40), rng.normal(0.02, 0.02, 40)])
        with mock.patch.object(k, "OPCHAR_REPLICATES", 100):
            two = opchar.operating_characteristics(V3[:, :2], 0.95, 1)
            three = opchar.operating_characteristics(V3, 0.95, 1)
        self.assertEqual(two["components"], ["reference", "delayed twin"])
        self.assertEqual(len(two["pseudo_medians"]), 2)
        for key in ("at_fold_values", "at_T_ref", "at_zero"):
            self.assertIsNotNone(two[key]["median_half_width"])
        self.assertIn("delta_80", two)
        self.assertGreaterEqual(two["at_fold_values"]["P_supported"], three["at_fold_values"]["P_supported"])
        with self.assertRaises(ValueError):
            opchar.simulate(V3[:, :1], 0.95, None, (1, 0), replicates=10)


class TestDesignStatistic(unittest.TestCase):
    def test_bootstrap_indices(self):
        mean, lo, hi = st.design_bootstrap([[1.0, 2.0, 3.0], [4.0, 5.0]])
        self.assertAlmostEqual(mean, 3.0)
        U = np.random.default_rng(k.BOOTSTRAP_SEED).random((k.BOOTSTRAP_RESAMPLES, 30))
        a = np.array([1.0, 2.0, 3.0])[np.floor(U[:, 0:3] * 3).astype(int)]
        b = np.array([4.0, 5.0])[np.floor(U[:, 3:5] * 2).astype(int)]
        v = np.concatenate([a, b], axis=1).mean(axis=1)
        self.assertAlmostEqual(lo, float(np.percentile(v, 2.5)))
        self.assertAlmostEqual(hi, float(np.percentile(v, 97.5)))


if __name__ == "__main__":
    unittest.main()
