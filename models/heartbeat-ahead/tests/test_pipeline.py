"""Groups, tables, arm inputs, the three families, saved weights and scoring, on invented people."""

import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

from pipeline import constants as k  # noqa: E402
from pipeline import fitting, results  # noqa: E402
from pipeline.dataset import Group, fits, template_map, template_on  # noqa: E402
from pipeline.models import (arrays_of, fit_mlp, fit_ridge, fit_seq, predict_mlp, predict_ridge,  # noqa: E402
                             predict_seq, person_weights)
from tests.invented import recording  # noqa: E402
import run  # noqa: E402

SMALL = dict(PERSON_ROWS=40, PERSON_RECORDINGS=1, RECORDING_ROWS=10, TEMPLATE_MIN_PEOPLE=2)


def invented_group(people, seconds=75.0, has_belt=True):
    recs = {}
    for e, s in people:
        for ses, stim in ((1, 4), (2, 1)):
            recs[(e, s, ses, stim)] = recording(e, s, ses, stim, seconds, with_belt=has_belt)
    return Group(people, recs, None, 0.25, ("pupil", "head"), has_belt)


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.patch = mock.patch.multiple(k, **SMALL)
        cls.patch.start()
        cls.people = [(4, s) for s in range(1, 6)]
        cls.group = invented_group(cls.people)

    @classmethod
    def tearDownClass(cls):
        cls.patch.stop()

    def test_tables_and_inputs(self):
        t1, t2 = self.group.table("M1"), self.group.table("M2")
        self.assertGreater(len(t1), 100)
        self.assertGreater(len(t2), 100)
        widths = {"1": 12, "2": 46, "2d": 46, "3": 115, "3p": 65, "3h": 96}
        for arm, w in widths.items():
            table = t1 if arm in ("1", "2", "2d") else t2
            self.assertEqual(table.flat(arm).shape[1], w, arm)
        self.assertEqual(t2.series("3").shape[1:], (64, 8))
        self.assertEqual(t1.series("2").shape[1:], (64, 1))
        self.assertIsNone(t1.series("1"))
        np.testing.assert_allclose(t1.y, t1.hp - t1.H[:, 0])

    def test_fits_after_decisions(self):
        self.assertEqual(sum(len(v) for v in fits(True, ("pupil", "head")).values()), 28)
        f = fits(False, ("head",))
        self.assertNotIn("2s", f["M1"])
        self.assertNotIn("3p", f["M2"])
        self.assertNotIn("7", f["M1"])

    def test_template(self):
        table = self.group.table("M1")
        tmap = template_map(self.group, set(self.people))
        values = template_on(tmap, table)
        self.assertTrue(np.isfinite(values).any())
        for video, cell in tmap.items():
            self.assertAlmostEqual(float(np.mean(list(cell.values()))), 0.0, places=9)

    def test_person_weights(self):
        w, counts = person_weights(np.array([0, 0, 0, 1]))
        np.testing.assert_allclose(w, [1 / 6, 1 / 6, 1 / 6, 1 / 2])

    def test_ridge_fold_fits_and_penalty(self):
        table = self.group.table("M1")
        folds = {p: i % 5 + 1 for i, p in enumerate(self.people)}
        fitting.set_context(tables={"M1": table}, templates={})
        res = fitting.run(fitting.fold_specs("M1", "2", "ridge", folds, sorted(set(table.person))), processes=1)
        errors, per = fitting.fold_errors(table, res)
        self.assertEqual(set(errors), set(k.RIDGE_PENALTIES))
        self.assertTrue(all(np.isfinite(v) for v in errors.values()))
        self.assertEqual(fitting.choose_penalty({1.0: 3.0, 10.0: 3.0, 100.0: 4.0}), 10.0)

    def test_families_and_saved_weights(self):
        table = self.group.table("M2")
        X, y, pid = table.flat("3"), table.y, table.pid
        S = table.series("3")
        ridge = fit_ridge(X, y, pid, 10.0)
        mlp = fit_mlp(X, y, pid, 0.01, 20261201, updates=30)
        seq = fit_seq(S, table.H, y, pid, 20261201, updates=10)
        for model, pred in ((ridge, lambda m: predict_ridge(m, X)), (mlp, lambda m: predict_mlp(m, X)),
                            (seq, lambda m: predict_seq(m, S, table.H))):
            back = run.rebuild(arrays_of(model), model["family"])
            np.testing.assert_allclose(pred(back), pred(model), rtol=0, atol=1e-9)
        d = {"X": X, "S": S, "Hh": table.H}
        rows = np.arange(len(table))
        self.assertLess(fitting.export_check(mlp, d, rows), k.EXPORT_TOLERANCE_MS)
        self.assertLess(fitting.export_check(seq, d, rows), k.EXPORT_TOLERANCE_MS)

    def test_coupled_l2_acts(self):
        table = self.group.table("M2")
        X, y, pid = table.flat("3"), table.y, table.pid
        norms = [np.sqrt(sum((w ** 2).sum() for w in fit_mlp(X, y, pid, l2, 20261201, updates=300)["W"]))
                 for l2 in k.MLP_L2]
        self.assertLess(norms[1], 0.9 * norms[0])


class ScoringTests(unittest.TestCase):
    def errors(self, gains, n=30, seed=0):
        rng = np.random.default_rng(seed)
        people = [(4 if i < 14 else 5, i + 1) for i in range(n)]
        e = {}
        base = rng.uniform(40, 60, n)
        for mask, arms in (("M1", ("0", "0t", "1", "2", "2d", "2s", "2r")),
                           ("M2", ("0", "0t", "2", "3", "3d", "3s", "3r"))):
            for arm in arms:
                g = gains.get(f"{mask}:{arm}", 0.0)
                e[f"{mask}:{arm}"] = {p: float(base[i] * np.exp(-g - rng.normal(0, 0.003)))
                                      for i, p in enumerate(people)}
        return e, people

    def test_supported_and_not_supported(self):
        e, people = self.errors({"M1:2": 0.06, "M2:2": 0.06, "M2:3": 0.062})
        res = results.score(e, {"P1": people, "P2": people}, True)
        self.assertEqual(res["verdicts"]["P1"]["label"], "Supported")
        self.assertEqual(res["verdicts"]["P2"]["label"], "Bounded no")
        self.assertFalse(res["flag_sensitivity_not_shown"])
        self.assertIn("P1", results.lead_sentence(res))
        self.assertTrue(results.filled_sentence("P1", res["verdicts"]["P1"]).startswith("For the typical"))

    def test_not_assessable_enters_holm_with_p_1(self):
        e, people = self.errors({"M1:2": 0.06})
        res = results.score(e, {"P1": people, "P2": people[:20]}, True)
        self.assertEqual(res["verdicts"]["P2"]["label"], "Not assessable")
        self.assertEqual(res["verdicts"]["P1"]["p_holm"], min(1.0, 2 * res["verdicts"]["P1"]["p"]))

    def test_sensitivity_blocks_bounded_no(self):
        e, people = self.errors({})
        res = results.score(e, {"P1": people, "P2": people}, True)
        self.assertTrue(res["flag_sensitivity_not_shown"])
        self.assertNotEqual(res["verdicts"]["P2"]["label"], "Bounded no")


if __name__ == "__main__":
    unittest.main()
