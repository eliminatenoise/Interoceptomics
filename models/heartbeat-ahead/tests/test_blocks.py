"""Detector, blocks, issue times, targets, partners and the person rule on invented signals."""

import unittest

import numpy as np

from pipeline import constants as k
from pipeline.blocks import Cumulative, block_B, block_E, block_H, build_streams, detect_beats, read_end
from pipeline.reading import causal_hold, head_order, runs
from pipeline.rows import (issue_times, partners, person_rule, shuffle_offsets, t0_for, target_intervals,
                           targets_at)
from tests.invented import recording


class TestDetector(unittest.TestCase):
    def test_known_beats(self):
        rec = recording(4, 1, 1, 1, 120.0)
        times, confirm, maxima, polarity = detect_beats(rec.ecg)
        true = rec.rpeaks[rec.rpeaks > 2.0]
        found = times[times > 2.0]
        j = np.clip(np.searchsorted(found, true), 1, found.size - 1)
        near = np.minimum(np.abs(found[j] - true), np.abs(found[j - 1] - true))
        self.assertGreater(np.mean(near < 0.02), 0.98)
        self.assertEqual(polarity, 1)
        self.assertTrue(np.all(confirm - maxima == k.CONFIRM_SAMPLES))

    def test_inverted_lead(self):
        rec = recording(4, 2, 1, 1, 60.0)
        _, _, _, polarity = detect_beats(-rec.ecg)
        self.assertEqual(polarity, -1)

    def test_h_block_intervals(self):
        rec = recording(4, 3, 1, 1, 90.0)
        st = build_streams(rec, None)
        t = np.array([40.0, 60.0])
        H, valid, last = block_H(st, t, 0.25)
        self.assertTrue(valid.all())
        for i, ti in enumerate(t):
            avail = st.beat_time[st.beat_confirm <= read_end(ti, 0.25)]
            iv = np.diff(avail[-9:]) * 1000
            np.testing.assert_allclose(H[i, :8], iv[::-1])
            self.assertAlmostEqual(H[i, 11], ti - avail[-1])
            self.assertAlmostEqual(H[i, 9], iv.std())


class TestBlocks(unittest.TestCase):
    def test_read_end(self):
        self.assertEqual(int(read_end(32.5, 0.25)), int(np.floor(32.25 * 128)))
        self.assertEqual(int(read_end(32.5, 0.3)), int(np.floor(32.2 * 128 + 1e-9)))

    def test_belt_bins_and_validity(self):
        rec = recording(4, 4, 1, 1, 80.0)
        st = build_streams(rec, None)
        cu = Cumulative(st)
        end = np.array([6000, 7000])
        B, ok = block_B(cu, end)
        for i, e in enumerate(end):
            seg = st.belt[e - 1023:e + 1].reshape(32, 32)
            np.testing.assert_allclose(B[i, :32], seg.mean(axis=1), atol=1e-9)
            self.assertAlmostEqual(B[i, 32], st.belt[e - 2047:e + 1].std(), places=9)
            self.assertAlmostEqual(B[i, 33], np.abs(np.diff(st.belt[e - 2047:e + 1])).mean() * 128, places=9)
        self.assertTrue(ok.all())

    def test_eye_block_fill_and_blinks(self):
        rec = recording(4, 5, 1, 1, 80.0)
        st = build_streams(rec, None)
        cu = Cumulative(st)
        e = 7000
        E, ok = block_E(cu, np.array([e]))
        self.assertEqual(E.shape[1], 69)
        a, b = runs(st.pupil_missing)
        length = b - a
        blinks = np.sum((length >= 11) & (length <= 64) & (b > e - 1024) & (b <= e))
        self.assertEqual(E[0, 18], blinks)
        self.assertAlmostEqual(E[0, 17], st.pupil_missing[e - 1023:e + 1].mean())
        seg = st.pupil[e - 1023:e + 1].reshape(16, 64)
        expect, prev = [], 0.0
        for row in seg:
            v = row[np.isfinite(row)]
            prev = v.mean() if v.size else prev
            expect.append(prev)
        np.testing.assert_allclose(E[0, :16], expect, atol=1e-9)
        E2, _ = block_E(cu, np.array([e]), ("head",))
        self.assertEqual(E2.shape[1], 50)

    def test_causal_hold(self):
        x = np.array([1.0, np.nan, 3.0, np.nan, np.nan])
        np.testing.assert_array_equal(causal_hold(x, np.isnan(x)), [1, 1, 3, 3, 3])

    def test_head_order(self):
        self.assertEqual(head_order(["z", "x", "y"]), [1, 2, 0])
        self.assertEqual(head_order(["a", "b", "c"]), [0, 1, 2])


class TestRows(unittest.TestCase):
    def test_t0_and_issue_times(self):
        self.assertEqual(t0_for(0.25), 32.5)
        self.assertEqual(t0_for(0.5), 32.5)
        self.assertEqual(t0_for(0.55), 33.0)
        t = issue_times(128 * 40, 0.25)
        self.assertEqual(t[0], 32.5)
        self.assertLessEqual(t[-1], (128 * 40 - 1) / 128)

    def test_shuffle_offsets(self):
        V = shuffle_offsets((4, 7, 1, 2), 50)
        rng = np.random.default_rng([k.SHUFFLE_SEED, 4, 7, 1, 2])
        expect = [0.25 * int(rng.integers(0, 2 * j + 1)) for j in range(50)]
        np.testing.assert_array_equal(V, expect)
        self.assertTrue(np.all(V <= 0.5 * np.arange(50)))

    def test_target_rule(self):
        r = np.cumsum(np.r_[0.0, [0.8] * 20, 1.5, [0.8] * 20])
        hp, ok = target_intervals(r)
        self.assertFalse(ok[20])                         # 1500 ms against neighbours of 800 ms
        self.assertTrue(ok[5])
        hp_t, exists, valid = targets_at(r, int(r[-1] * 128) + 10, np.array([5.0]), 2.0)
        self.assertAlmostEqual(hp_t[0], 800.0)
        self.assertTrue(valid[0])

    def test_partners_wrap(self):
        people = [(4, 3), (4, 1), (4, 2)]
        ok = {(4, 3, 1, 1), (4, 1, 1, 1), (4, 2, 1, 1), (4, 3, 1, 2), (4, 2, 1, 2)}
        p = partners(people, ok)
        self.assertEqual(p[(4, 3, 1, 1)], (4, 1, 1, 1))
        self.assertEqual(p[(4, 2, 1, 1)], (4, 3, 1, 1))
        self.assertEqual(p[(4, 3, 1, 2)], (4, 2, 1, 2))   # sub-01 lacks it, so the next one
        self.assertEqual(p[(4, 2, 1, 2)], (4, 3, 1, 2))   # wraps round

    def test_person_rule(self):
        self.assertEqual(person_rule({"a": 300, "b": 250, "c": 60, "d": 49}), {"a", "b", "c"})
        self.assertEqual(person_rule({"a": 300, "b": 250, "d": 49}), set())
        self.assertEqual(person_rule({"a": 200, "b": 200, "c": 199, "d": 49}), set())   # 599 rows


if __name__ == "__main__":
    unittest.main()
