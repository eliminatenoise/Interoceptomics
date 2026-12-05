"""The causality test on invented recordings: it passes on the pipeline as written, and it fails when
a future sample is planted into the present, delayed, shuffled or partner's block."""

import unittest
from unittest import mock

import numpy as np

from pipeline import causality
from pipeline import constants as k
from pipeline.dataset import Group
from pipeline.models import predict_ridge
from tests.invented import recording

SECONDS = 75.0


def small_group(eye_parts=("pupil", "head"), has_belt=True):
    people = [(4, 1), (4, 2), (4, 3)]
    recs = {}
    for e, s in people:
        for ses, stim in ((1, 4), (2, 1)):
            recs[(e, s, ses, stim)] = recording(e, s, ses, stim, SECONDS, with_belt=has_belt)
    return Group(people, recs, None, 0.25, eye_parts, has_belt)


def forecaster_ridge(group):
    """A ridge-like forecast of every arm from fixed invented weights (enough to test the plumbing)."""
    rng = np.random.default_rng(0)
    w = {"B": rng.normal(0, 1, 34), "E": rng.normal(0, 1, 69)}

    def fn(inputs, key, j):
        out = {"H": float(inputs["H"][0] + 0.1 * inputs["H"][10])}
        for name in ("B.now", "B.del", "B.shuf", "B.part", "E.now", "E.del", "E.shuf", "E.part"):
            if name in inputs:
                out[name] = float(inputs["H"][0] + inputs[name] @ w[name[0]])
        return out
    return fn


class TestCausality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.group = small_group()

    def run_person(self, person=(4, 1)):
        return causality.test_person(self.group, person, None, forecaster_ridge(self.group), with_series=True)

    def test_passes_as_written(self):
        with mock.patch.object(k, "CAUSALITY_ROWS", 12):
            record = self.run_person()
        self.assertTrue(record["passed"], record["failures"][:3])
        self.assertEqual(record["rows"], 12)

    def planted(self, variant):
        """Make one block variant depend on a sample 3 samples after t - g (a planted future sample)."""
        original_B, original_E, original_inputs = causality.block_B, causality.block_E, causality.inputs_at
        state = {}

        def leaky_block(original, stream):
            def f(cu, end, *a):
                values, valid = original(cu, end, *a)
                is_partner = state.get("partner_cu") is cu
                target = state.get(variant) if variant != "part" else state.get("now")
                if target is not None and int(np.asarray(end).ravel()[0]) == target and (is_partner == (variant == "part")):
                    future = getattr(cu.st, stream)[state["now"] + 3]          # IndexError once cut off
                    values = values + 1e-3 * np.nan_to_num(future)
                return values, valid
            return f

        def inputs(prep, partner_prep, t, V, g, eye_parts, with_series):
            end = lambda x: int(np.floor((x - g) * k.FS + 1e-9))
            state.update(now=end(t), **{"del": end(t - k.DELAY)}, shuf=end(t - k.DELAY - V),
                         partner_cu=partner_prep.cu if partner_prep is not None else None)
            return original_inputs(prep, partner_prep, t, V, g, eye_parts, with_series)

        return mock.patch.multiple(causality, block_B=leaky_block(original_B, "belt"),
                                   block_E=leaky_block(original_E, "pupil"), inputs_at=inputs)

    def test_planted_future_is_found(self):
        for variant in ("now", "del", "shuf", "part"):
            with self.subTest(variant=variant), mock.patch.object(k, "CAUSALITY_ROWS", 6), self.planted(variant):
                record = self.run_person()
                self.assertFalse(record["passed"], variant)
                names = {f.get("input") for f in record["failures"] if f.get("how") == "noise"}
                self.assertTrue(any(n and n.endswith("." + variant) for n in names), (variant, names))

    def test_perturbation_leaves_past_untouched(self):
        rec = self.group.preps[(4, 1, 1, 4)].rec
        end = 5000
        for how in ("noise", "cut"):
            p = causality.perturbed(rec, end, how, (4, 1, 1, 4, 0))
            np.testing.assert_array_equal(p.ecg[:end + 1], rec.ecg[:end + 1])
            np.testing.assert_array_equal(p.pupil[:end + 1], rec.pupil[:end + 1])
            if how == "noise":
                self.assertFalse(np.array_equal(p.ecg[end + 1:], rec.ecg[end + 1:]))
            else:
                self.assertEqual(p.n, end + 1)

    def test_people_side_by_side_equal_one_by_one(self):
        """The test of each person is the same whether people run in one process or side by side (n11)."""
        people = [(4, 1), (4, 2), (4, 3)]
        with mock.patch.object(k, "CAUSALITY_ROWS", 4):
            serial = causality.test_people(self.group, people, None, forecaster_ridge(self.group), True, processes=1)
            side = causality.test_people(self.group, people, None, forecaster_ridge(self.group), True, processes=3)
        self.assertEqual(serial, side)
        self.assertEqual([r["person"] for r in side], [list(p) for p in people])

    def test_draw_rows(self):
        rows = [("r", j) for j in range(500)]
        drawn = causality.draw_rows((4, 9), rows)
        rng = np.random.default_rng([k.CAUSALITY_SEED, 4, 9])
        self.assertEqual(drawn, [rows[i] for i in rng.choice(500, size=200, replace=False)])


if __name__ == "__main__":
    unittest.main()
