"""C-reach, C-code, C-detect and C-length on invented data."""

import unittest

import numpy as np
from scipy import signal

from pipeline import checks
from pipeline import constants as k
from pipeline.blocks import build_streams
from tests.invented import recording


def blinks_500(seed, seconds=200, drift=30.0, noise=2.0):
    rng = np.random.default_rng(seed)
    n = seconds * 500
    t = np.arange(n) / 500
    x = 1500 + drift * np.sin(2 * np.pi * 0.05 * t) + drift * np.sin(2 * np.pi * 0.4 * t) + rng.normal(0, noise, n)
    i = 1000
    while i < n - 1000:
        i += int(rng.exponential(4.0) * 500) + 600
        x[i:i + int(rng.uniform(0.12, 0.35) * 500)] = 0.0
    return x


class ReachTests(unittest.TestCase):
    def reach(self, y):
        gap = y < 300
        lengths, before, after = checks.edge_lengths(np.where(gap, 0.0, y), gap)
        return np.percentile(lengths, 90) / k.FS, len(lengths)

    def test_abrupt_gaps_have_no_reach(self):
        x = blinks_500(1)
        t = np.arange(x.size) / 500
        y = x[np.round(np.arange(int(x.size / 500 * 128)) / 128 * 500).astype(int)]    # no filter
        r, runs = self.reach(y)
        self.assertGreaterEqual(runs, 20)
        self.assertLessEqual(r, 0.02)

    def test_polyphase_reach_is_measured_and_drift_is_ignored(self):
        y = signal.resample_poly(blinks_500(2), 32, 125)
        r, runs = self.reach(y)
        self.assertGreater(r, 0.02)
        self.assertLess(r, 0.25)

    def test_guard_gap_rule(self):
        out = {"streams": {}}
        R = 0.31
        g = max(k.G_DEFAULT, R + k.REACH_MARGIN)
        self.assertAlmostEqual(float(np.ceil(g / k.G_STEP - 1e-9) * k.G_STEP), 0.45)

    def test_transition_of_a_long_filter(self):
        rng = np.random.default_rng(3)
        x = rng.normal(0, 1, 2048 * 200)
        short = signal.resample_poly(x, 1, 16)
        f3, f20 = checks.transition(short)
        self.assertTrue(f20 is None or f20 - f3 > 4)
        taps = signal.firwin(4001, 60.0, width=2.0, fs=2048)
        long = signal.lfilter(taps, 1, x)[::16]
        f3, f20 = checks.transition(long)
        self.assertIsNotNone(f20)
        self.assertGreater(checks.implied_reach(f3, f20), 0.5)


    def test_transition_uses_the_constants(self):
        """The 3 dB and 20 dB edges and the 0.125 Hz floor of section 14 are the constants' values (n5)."""
        from unittest import mock
        self.assertEqual(k.TRANSITION_LEVELS_DB, (3.0, 20.0))
        self.assertEqual(k.TRANSITION_MIN_WIDTH_HZ, 0.125)
        self.assertAlmostEqual(checks.implied_reach(60.0, 60.0), 24.0)
        self.assertAlmostEqual(checks.implied_reach(55.0, 61.0), 0.5)
        rng = np.random.default_rng(5)
        x = signal.lfilter(signal.firwin(4001, 60.0, width=2.0, fs=2048), 1, rng.normal(0, 1, 2048 * 100))[::16]
        f3, f20 = checks.transition(x)
        with mock.patch.object(k, "TRANSITION_LEVELS_DB", (3.0, 6.0)):
            g3, g6 = checks.transition(x)
        self.assertEqual(f3, g3)
        self.assertLessEqual(g6, f20)


class OtherChecks(unittest.TestCase):
    def test_c_detect_on_invented(self):
        rec = recording(4, 1, 1, 1, 90.0)
        st = build_streams(rec, None)
        r = checks.c_detect(rec, st)
        self.assertLess(r["missed"], 0.02)
        self.assertLess(r["extra"], 0.02)
        self.assertLess(abs(r["median_ms"]), 10.0)

    def test_c_length(self):
        class R:
            def __init__(self, e, ses, stim, n):
                self.experiment, self.session, self.stim, self.n = e, ses, stim, n
        recs = [R(4, 1, 1, 1000)] * 9 + [R(4, 1, 1, 1300)]
        self.assertTrue(checks.c_length(recs)["twins_and_template_stand"])
        recs = [R(4, 1, 1, 1000)] * 3 + [R(4, 1, 1, 1300)] * 3 + [R(4, 1, 1, 2000)] * 3
        self.assertFalse(checks.c_length(recs)["twins_and_template_stand"])

    def test_c_code_finds_a_repeated_code_and_ranges(self):
        people = {}
        for s in range(1, 5):
            rec = recording(4, s, 1, 1, 60.0)
            rec.pupil[2000:2100] = -1.0                    # a run of a code outside the range
            people[(4, s)] = [rec]
        out = checks.c_code(people)
        self.assertIn(-1.0, out["codes"]["pupil"])
        lo, hi = out["ranges"]["pupil"]
        self.assertLess(lo, 1450)
        self.assertGreater(hi, 1550)
        self.assertGreater(lo, 0.0)                          # blink zeros fall outside the range
        self.assertFalse(out["pupil"]["filled_suspected"])

    def test_c_code_finds_a_frequent_code(self):
        """A code that fills 3% of a stream lies inside the percentile range of all values; it is judged against
        the person's other values and found."""
        people = {}
        for s in range(1, 5):
            rec = recording(4, s, 1, 1, 60.0)
            for start in range(500, rec.n - 200, 1000):
                rec.belt[start:start + 30] = 99.0                # 3% of the belt samples
            people[(4, s)] = [rec]
        self.assertIn(99.0, checks.c_code(people)["codes"]["belt"])

    def test_c_mask(self):
        self.assertTrue(checks.c_mask(0.75)["return_to_lead"])
        self.assertAlmostEqual(checks.c_mask(0.9)["p_not_assessable"], 0.026, places=3)


if __name__ == "__main__":
    unittest.main()
