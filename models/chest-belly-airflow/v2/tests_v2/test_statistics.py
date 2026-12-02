"""Stage P3: the statistics of protocol version 2 tested on invented numbers only."""

import itertools
import math
import unittest

import numpy as np

from v2lib import constants as k
from v2lib import statistics as st


def brute_force_counts(scores):
    """Counts of every sum of the scores carried by positive signs, over all 2^m sign patterns."""
    total = int(sum(scores))
    counts = np.zeros(total + 1, dtype=np.int64)
    for signs in itertools.product((0, 1), repeat=len(scores)):
        counts[sum(s for s, on in zip(scores, signs) if on)] += 1
    return counts


def brute_force_p(x):
    """Two-sided p by enumerating every sign pattern of the non-zero values (mid-ranks)."""
    x = np.asarray(x, dtype=float)
    nz = x[x != 0]
    ranks = st.midranks(np.abs(nz))
    observed = ranks[nz > 0].sum()
    sums = [sum(r for r, on in zip(ranks, signs) if on) for signs in itertools.product((0, 1), repeat=nz.size)]
    sums = np.array(sums)
    below = np.count_nonzero(sums <= observed + 1e-12) / sums.size
    above = np.count_nonzero(sums >= observed - 1e-12) / sums.size
    return min(1.0, 2 * min(below, above))


class WalshAndEstimateTests(unittest.TestCase):
    def test_walsh_averages(self):
        w = st.walsh_averages([1.0, 3.0, 4.0])
        self.assertEqual(w.tolist(), [1.0, 2.0, 2.5, 3.0, 3.5, 4.0])

    def test_hodges_lehmann_odd_and_even(self):
        self.assertEqual(st.hodges_lehmann([1.0, 3.0, 4.0]), 2.75)           # N = 6: mean of 2.5 and 3.0
        self.assertEqual(st.hodges_lehmann([1.0, 2.0]), 1.5)                 # N = 3: middle value
        rng = np.random.default_rng(1)
        for n in range(1, 20):
            x = rng.normal(size=n)
            pairs = [(x[i] + x[j]) / 2 for i in range(n) for j in range(i, n)]
            self.assertAlmostEqual(st.hodges_lehmann(x), float(np.median(pairs)), places=14)

    def test_estimate_is_shift_equivariant(self):
        x = np.random.default_rng(2).normal(size=27)
        self.assertAlmostEqual(st.hodges_lehmann(x + 0.3), st.hodges_lehmann(x) + 0.3, places=12)

    def test_ratio_and_percent(self):
        ratio, lower = st.ratio_and_percent(k.T1)
        self.assertAlmostEqual(ratio, 0.9)
        self.assertAlmostEqual(lower, 0.1)


class ExactNullTests(unittest.TestCase):
    def test_untied_null_equals_brute_force_up_to_14(self):
        for n in range(1, 15):
            self.assertTrue(np.array_equal(st.untied_counts(n), brute_force_counts(list(range(1, n + 1)))), n)

    def test_null_with_doubled_mid_ranks_equals_brute_force(self):
        for scores in ([2, 5, 5, 8], [3, 3, 3, 8, 10, 12], [2, 4, 7, 7, 10, 13, 13, 16]):
            self.assertTrue(np.array_equal(st.null_counts(scores), brute_force_counts(scores)))

    def test_known_tail(self):
        cdf = np.cumsum(st.untied_counts(10)) / 2 ** 10
        self.assertAlmostEqual(cdf[8], 0.0244140625)

    def test_k_table(self):
        for n, kk in k.K_TABLE.items():
            self.assertEqual(st.k_value(n), kk, n)
            cumulative = np.cumsum(st.untied_counts(n)) / 2 ** n
            self.assertLessEqual(cumulative[kk - 1], 0.025)
            self.assertGreater(cumulative[kk], 0.025)
        self.assertEqual(st.k_value(5), 0)        # 1/32 > 0.025: no interval for five people
        self.assertEqual(st.k_value(6), 1)

    def test_p_equals_brute_force_with_ties_and_zeros(self):
        rng = np.random.default_rng(3)
        for _ in range(40):
            n = int(rng.integers(4, 12))
            x = np.round(rng.normal(0.2, 1.0, size=n), 1)       # rounding makes ties and zeros
            self.assertAlmostEqual(st.signed_rank_test(x)["p"], brute_force_p(x), places=12)

    def test_zero_is_dropped_and_not_positive(self):
        x = np.array([0.0, 0.5, -0.2, 0.9, 1.1, 0.0, 0.3])
        test = st.signed_rank_test(x)
        self.assertEqual(test["zeros"], 2)
        self.assertEqual(test["ranked"], 5)
        self.assertEqual(st.person_level(x)["positive"], 4)
        self.assertEqual(st.signed_rank_test([0.0, 0.0])["p"], 1.0)

    def test_ties_use_mid_ranks(self):
        self.assertEqual(st.midranks([3.0, 1.0, 3.0, 2.0]).tolist(), [3.5, 1.0, 3.5, 2.0])
        test = st.signed_rank_test([1.0, -1.0, 2.0, 3.0])
        self.assertEqual(test["w_plus"], 1.5 + 3 + 4)
        self.assertTrue(test["ties"])

    def test_no_random_numbers(self):
        x = np.random.default_rng(4).normal(size=29)
        self.assertEqual(st.person_level(x), st.person_level(x.copy()))


class AgreementTests(unittest.TestCase):
    def test_test_and_interval_agree_on_10000_tie_free_samples(self):
        """Without ties or zeros, 0 lies outside [w_(k), w_(N+1-k)] exactly when p < 0.05."""
        rng = np.random.default_rng(5)
        disagreements = 0
        for i in range(10_000):
            n = int(rng.integers(6, 33))
            x = rng.normal(rng.uniform(-0.6, 0.6), 1.0, size=n)
            if np.unique(np.abs(x)).size < n or np.any(x == 0):
                continue
            res = st.person_level(x)
            outside = res["lower"] > 0 or res["upper"] < 0
            disagreements += outside != (res["p"] < 0.05)
        self.assertEqual(disagreements, 0)

    def test_interval_coverage_on_invented_symmetric_data(self):
        rng = np.random.default_rng(6)
        covered = sum(1 for _ in range(2000) if (lambda r: r["lower"] <= 0.25 <= r["upper"])(
            st.person_level(rng.laplace(0.25, 0.4, size=30))))
        self.assertGreater(covered / 2000, 0.93)
        self.assertLess(covered / 2000, 0.97)

    def test_no_interval_for_fewer_than_six(self):
        self.assertEqual(st.walsh_interval([0.1, 0.2, 0.3, 0.4, 0.5]), (None, None, 0))


class HolmAndLabelTests(unittest.TestCase):
    def test_holm(self):
        self.assertEqual(st.holm(0.01, 0.04), (0.02, 0.04))
        self.assertEqual(st.holm(0.04, 0.01), (0.04, 0.02))
        self.assertEqual(st.holm(0.03, 0.04), (0.06, 0.06))
        self.assertEqual(st.holm(0.7, 0.9), (1.0, 1.0))

    def test_two_thirds_rounded_up_as_version_1(self):
        from v2lib.v1code import sc1
        for n in range(1, 41):
            self.assertEqual(st.positive_needed(n), math.ceil(2 * n / 3), n)
            self.assertEqual(st.positive_needed(n), sc1.positive_needed(n), n)
        self.assertEqual(st.positive_needed(32), 22)

    def test_labels_in_order(self):
        T = k.T1
        # Supported needs the estimate, the adjusted p and two thirds positive, rounded up
        self.assertEqual(st.label(30, 0.2, 0.01, 20, 0.12, 0.3, T), "Supported")
        self.assertEqual(st.label(30, 0.2, 0.01, 19, 0.12, 0.3, T), "Inconclusive")     # one short of two thirds
        self.assertEqual(st.label(32, 0.2, 0.01, 22, 0.12, 0.3, T), "Supported")         # 22 of 32
        self.assertEqual(st.label(32, 0.2, 0.01, 21, 0.12, 0.3, T), "Inconclusive")
        self.assertEqual(st.label(26, 0.2, 0.01, 18, 0.12, 0.3, T), "Supported")         # 18 of 26
        self.assertEqual(st.label(26, 0.2, 0.01, 17, 0.12, 0.3, T), "Inconclusive")
        self.assertEqual(st.label(30, 0.2, 0.05, 20, 0.12, 0.3, T), "Inconclusive")     # p must be below 0.05
        self.assertEqual(st.label(30, T, 0.01, 20, 0.01, 0.3, T), "Supported")           # HL at T counts
        self.assertEqual(st.label(30, 0.09, 0.01, 20, 0.01, 0.2, T), "Inconclusive")    # difference below T
        self.assertEqual(st.label(30, -0.2, 0.01, 5, -0.3, -0.12, T), "Harmed")
        self.assertEqual(st.label(30, 0.0, 0.5, 15, -0.09, 0.09, T), "Practically no change")
        self.assertEqual(st.label(30, 0.0, 0.5, 15, -T, 0.09, T), "Inconclusive")       # strictly inside
        self.assertEqual(st.label(25, 0.5, 0.0001, 25, 0.3, 0.7, T), "Not assessable")
        self.assertEqual(st.label(25, 0.5, 0.0001, 25, 0.3, 0.7, T, floor=None), "Supported")
        self.assertEqual(st.label(30, 0.0, 0.5, 15, None, None, T), "Inconclusive")


class CountTests(unittest.TestCase):
    def test_clopper_pearson_known_values(self):
        lo, hi = st.clopper_pearson(5, 10)
        self.assertAlmostEqual(lo, 0.18708602844739858, places=9)
        self.assertAlmostEqual(hi, 0.8129139715526015, places=9)
        self.assertEqual(st.clopper_pearson(0, 10)[0], 0.0)
        self.assertAlmostEqual(st.clopper_pearson(0, 10)[1], 1 - 0.025 ** 0.1, places=9)
        self.assertAlmostEqual(st.clopper_pearson(10, 10)[0], 0.025 ** 0.1, places=9)

    def test_clopper_pearson_mirror_and_tails(self):
        for n in (26, 32):
            for x in range(0, n + 1):
                lo, hi = st.clopper_pearson(x, n)
                lo2, hi2 = st.clopper_pearson(n - x, n)
                self.assertAlmostEqual(lo, 1 - hi2, places=9)
                if x > 0:
                    self.assertAlmostEqual(1 - st.binomial_cdf(x - 1, n, lo), 0.025, places=9)
                if x < n:
                    self.assertAlmostEqual(st.binomial_cdf(x, n, hi), 0.025, places=9)

    def test_count_row(self):
        row = st.count_row([True, False, True, True])
        self.assertEqual((row["count"], row["n"]), (3, 4))
        self.assertAlmostEqual(row["share"], 0.75)


class DescriptiveTests(unittest.TestCase):
    def test_bootstrap_matches_a_loop(self):
        x = np.random.default_rng(7).normal(size=12)
        U = st.bootstrap_matrix(12)
        self.assertEqual(U.shape, (10_000, 12))
        self.assertTrue(np.array_equal(U, np.random.default_rng(20261128).random((10_000, 12))))
        values = [x[[int(math.floor(u * 12)) for u in row]].mean() for row in U]
        lo, hi = st.bootstrap_interval(x, st.mean_rows)
        self.assertAlmostEqual(lo, float(np.percentile(values, 2.5)), places=12)
        self.assertAlmostEqual(hi, float(np.percentile(values, 97.5)), places=12)

    def test_trimmed_mean(self):
        x = np.arange(32.0)
        self.assertEqual(float(st.trimmed_mean(x)), float(np.mean(np.arange(6.0, 26.0))))     # floor(6.4) = 6 each end
        self.assertEqual(float(st.trimmed_mean(np.arange(26.0))), float(np.mean(np.arange(5.0, 21.0))))

    def test_spearman(self):
        self.assertAlmostEqual(st.spearman([1, 2, 3, 4], [10, 20, 25, 100]), 1.0)
        self.assertAlmostEqual(st.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        a, b = [1, 2, 2, 3], [1, 3, 2, 4]
        ra, rb = st.midranks(a), st.midranks(b)
        self.assertAlmostEqual(st.spearman(a, b), float(np.corrcoef(ra, rb)[0, 1]))

    def test_without_extremes(self):
        x = np.array([0.3, -1.0, 2.0, 0.1, 1.5])
        self.assertEqual(sorted(st.without_extremes(x, "largest").tolist()), [-1.0, 0.1, 0.3])
        self.assertEqual(sorted(st.without_extremes(x, "smallest").tolist()), [0.3, 1.5, 2.0])


if __name__ == "__main__":
    unittest.main()
