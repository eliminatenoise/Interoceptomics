"""Tests of model choice, scoring and labels (sections 13 and 15) on invented numbers only."""

import math
import unittest

import numpy as np

from pipeline import constants as k
from pipeline import scoring as sc
from pipeline import selection as sel


class SelectionTests(unittest.TestCase):
    def test_ties(self):
        self.assertEqual(sel.choose_k({0.1: 0.2, 1.0: 0.1, 10.0: 0.1, 100.0: 0.3, 1000.0: 0.4}), 10.0)
        self.assertEqual(sel.choose_history({25: 0.1, 50: 0.1}), 25)
        self.assertEqual(sel.choose_history({25: 0.1000001, 50: 0.1}), 50)
        self.assertEqual(sel.choose_delay({0: 0.2, 3: 0.1, 7: 0.1}), 3)

    def test_mstar(self):
        self.assertEqual(sel.choose_mstar({"A1": 0.101, "A2": 0.100, "A3": 0.120}), "A1")
        self.assertEqual(sel.choose_mstar({"A1": 0.102, "A2": 0.100, "A3": 0.0995}), "A2")
        self.assertEqual(sel.choose_mstar({"A1": 0.102, "A2": 0.100, "A3": 0.099}), "A3")
        self.assertEqual(sel.choose_mstar({"A1": 0.2, "A2": 0.2, "A3": 0.1}), "A3")
        self.assertEqual(sel.choose_mstar({"A1": 0.2, "A3": 0.1}), "A3")      # A2 left the candidates

    def test_fold_errors(self):
        class P:
            def __init__(self, s, offset):
                self.subject = s
                self.n_common = 20_000
                self.common = np.ones(3, dtype=bool)
                self.y = np.array([offset, offset, offset])
        people = [P(1, 1.0), P(2, 2.0), P(3, 3.0)]
        folds = {"1": [1], "2": [2], "3": [3]}
        fit = lambda train: np.mean([p.y[0] for p in train])  # noqa: E731
        errors = sel.fold_errors(people, folds, fit, lambda m, p: np.full(3, m))
        self.assertEqual(errors, {1: 1.5, 2: 0.0, 3: 1.5})
        self.assertAlmostEqual(sel.fold_error(errors), 1.0)


class StatisticsTests(unittest.TestCase):
    def test_effect(self):
        self.assertAlmostEqual(sc.effect(0.09, 0.10), 0.10)

    def test_bootstrap_matches_loop(self):
        U = sc.bootstrap_matrix()
        self.assertEqual(U.shape, (10_000, 8, 4))
        rng = np.random.default_rng(99)
        d = [rng.normal(size=m) for m in (4, 4, 3, 4, 0, 4, 2, 4)]
        lo, hi, values = sc.bootstrap_interval(d, U)
        for b in (0, 17, 9999):
            drawn = []
            for c, dc in enumerate(d):
                m = dc.size
                drawn += [dc[int(math.floor(U[b, c, j] * m))] for j in range(m)]
            self.assertAlmostEqual(values[b], np.mean(drawn))
        self.assertAlmostEqual(lo, np.percentile(values, 2.5))
        self.assertLess(lo, hi)

    def test_sign_flip(self):
        S = sc.sign_flip_matrix()
        self.assertEqual(S.shape, (100_000, 32))
        self.assertTrue(set(np.unique(S)) <= {-1, 1})
        d = [0.5] * 32
        self.assertAlmostEqual(sc.sign_flip_p(d, S), (1 + int(np.count_nonzero(np.abs((S * 0.5).mean(axis=1)) >= 0.5))) / 100_001)
        d2 = [0.1, -0.1] * 16
        d2[3] = None
        p = sc.sign_flip_p(d2, S)
        self.assertGreater(p, 0.5)

    def test_holm_example(self):
        self.assertEqual(sc.holm(0.01, 0.04), (0.02, 0.04))
        self.assertEqual(sc.holm(0.04, 0.01), (0.04, 0.02))
        self.assertEqual(sc.holm(0.03, 0.02), (0.04, 0.04))
        self.assertEqual(sc.holm(0.7, 0.6), (1.0, 1.0))

    def test_positive_needed(self):
        self.assertEqual([sc.positive_needed(n) for n in range(26, 33)], [18, 18, 19, 20, 20, 21, 22])

    def test_labels_from_the_simple_edition_examples(self):
        self.assertEqual(sc.label(0.14, 0.01, 25, 32, 0.05, 0.22, 0.10), "Supported")
        self.assertEqual(sc.label(0.01, 0.6, 15, 32, -0.03, 0.06, 0.10), "Practically no change")
        self.assertEqual(sc.label(0.09, 0.04, 20, 32, 0.02, 0.16, 0.10), "Inconclusive")
        self.assertEqual(sc.label(-0.2, 0.01, 5, 32, -0.3, -0.1, 0.10), "Harmed")
        self.assertEqual(sc.label(0.5, 0.0001, 30, 25, 0.4, 0.6, 0.10), "not assessable")
        self.assertEqual(sc.label(0.14, 0.01, 21, 32, 0.05, 0.22, 0.10), "Inconclusive")   # 21 < 22

    def test_order_people(self):
        allocation = {"cells": [{"cell": "X"}, {"cell": "Y"}]}
        order = sc.order_people(allocation, {5: "Y", 2: "X", 9: "X"}, [9, 5, 2])
        self.assertEqual(order, [("X", [2, 9]), ("Y", [5])])

    def test_gap_share(self):
        self.assertAlmostEqual(sc.gap_share(0.2, 0.15, 0.1), 0.5)
        self.assertIsNone(sc.gap_share(0.2, 0.15, 0.25))


if __name__ == "__main__":
    unittest.main()
