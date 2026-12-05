"""C-reach, C-code, C-detect and C-length on invented data; and the changes of revision 1 to reading and
C-code: the eye-tracker files a little longer than the amplifier's (R1), pupil values below 1 counted as
missing (R2), plausible ranges for the pupil and the head only, and the header, line-end and decimals rules
as worded (R5)."""

import dataclasses
import gzip
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
from scipy import signal

from pipeline import checks
from pipeline import constants as k
from pipeline import reading
from pipeline.blocks import build_streams
from pipeline.reading import Recording, Unreadable, parse_number, pupil_missing, read_recording, read_rpeaks
from tests.invented import recording, write_recording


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


def pupil_with_ringing_blinks(rng, seconds):
    """An invented 128 Hz pupil (camera pixels) whose blinks are runs of 13 to 45 samples mixing exact zeros
    with values of either sign below 1, as a resampling filter's ringing leaves them and a file prints them
    (in e-notation): the pattern stage S2 found in the development files (revision 1, R2)."""
    n = int(seconds * k.FS)
    t = np.arange(n) / k.FS
    x = 350 + 20 * np.sin(2 * np.pi * 0.05 * t + rng.uniform(0, 6)) + rng.normal(0, 1.0, n)
    i = k.FS
    while True:
        i += int((1.5 + rng.exponential(1.5)) * k.FS)
        length = int(rng.integers(13, 46))
        if i + length >= n - k.FS:
            break
        kind = rng.random(length)
        tiny = 10.0 ** rng.uniform(-7, np.log10(0.9), length)
        x[i:i + length] = np.where(kind < 0.15, 0.0, np.where(kind < 0.65, tiny, -tiny))
    return np.array([float("%.12g" % v) for v in x])


class RevisionOne(unittest.TestCase):
    """Revision 1 of protocol version 1 (DEVIATIONS.md, deviation 1)."""

    def test_eye_tracker_files_longer_by_the_clock_allowance_are_cut(self):
        """R1. Eye-tracker files 3 samples longer than the ECG and belt files of a 70 s recording (n = 8,960,
        allowance 2 + ceil(0.896) = 3) are kept and cut to the amplifier's length, aligned at their first
        sample; 4 samples longer, the recording is dropped. The sealed rule (1 or 2 samples) dropped both."""
        tmp = Path(tempfile.mkdtemp())
        try:
            with mock.patch.dict(k.DURATION, {(4, 4): 70.0, (4, 5): 70.0}):
                for stim, extra, kept in ((4, 3, True), (5, 4, False)):
                    rec = recording(4, 1, 1, stim, 70.0)
                    longer = dataclasses.replace(rec, pupil=np.concatenate([rec.pupil, np.full(extra, 1500.0)]),
                                                 head=np.vstack([rec.head, rec.head[-extra:]]))
                    write_recording(tmp, longer)
                    if not kept:
                        with self.assertRaises(Unreadable):
                            read_recording(tmp, 4, 1, 1, stim)
                        continue
                    back = read_recording(tmp, 4, 1, 1, stim)
                    self.assertEqual(back.n, rec.n)
                    self.assertEqual(back.lengths, {"ecg": rec.n, "belt": rec.n, "pupil": rec.n + extra,
                                                    "head": rec.n + extra})
                    self.assertEqual((back.pupil.size, back.head.shape[0], back.ecg.size), (rec.n,) * 3)
                    np.testing.assert_allclose(back.pupil, rec.pupil, rtol=1e-11)
                    np.testing.assert_allclose(back.head, rec.head, rtol=1e-11)
        finally:
            shutil.rmtree(tmp)

    def test_length_rule(self):
        """R1. At 389 s (n = 49,761) the eye-tracker files may be up to 7 samples longer (2 + ceil(4.98)); every
        other difference keeps the sealed rule of at most 2 samples."""
        rule = reading.kept_length
        def lengths(ecg, belt, pupil, head):
            return {"ecg": ecg, "belt": belt, "pupil": pupil, "head": head}
        n = 49761
        self.assertEqual(rule(lengths(n, n, n + 7, n + 7)), n)
        self.assertIsNone(rule(lengths(n, n, n + 8, n + 8)))
        self.assertEqual(rule(lengths(n, n + 1, n + 4, n + 3)), n)
        self.assertEqual(rule(lengths(n, n, n, n)), n)
        self.assertEqual(rule(lengths(n + 2, n + 2, n, n)), n)          # eye tracker shorter by 2: as sealed
        self.assertIsNone(rule(lengths(n + 3, n + 3, n, n)))           # shorter by 3: dropped, as sealed
        self.assertIsNone(rule(lengths(n, n + 3, n + 3, n + 3)))       # ECG and belt differ by 3
        self.assertIsNone(rule(lengths(n, n, n + 6, n + 3)))           # pupil and head differ by 3
        self.assertEqual(rule({"ecg": 18297, "pupil": 18301, "head": 18301}), 18297)   # no belt: 2 + ceil(1.83)
        self.assertIsNone(rule({"ecg": 18297, "pupil": 18302, "head": 18302}))
        self.assertEqual(rule(lengths(18297, 18297, 18299, 18299)), 18297)

    def test_pupil_below_one_pixel_is_missing(self):
        """R2. A pupil value below 1 camera-sensor pixel is missing, before and after C-code's numbers."""
        x = np.array([np.nan, -2.0, 0.0, 3.2e-05, 0.99, 1.0, 350.0])
        self.assertEqual(pupil_missing(x, None).tolist(), [True, True, True, True, True, False, False])
        numbers = {"codes": {}, "ranges": {"pupil": [-400.0, 800.0]}}
        self.assertEqual(pupil_missing(x, numbers).tolist(), [True, True, True, True, True, False, False])

    def test_ringing_blinks_are_counted(self):
        """R2. Blinks that mix zeros with values below 1 of either sign: under the sealed rule the values below 1
        widen the plausible range below 0 (A, the median 2nd percentile of the positive values, falls below 1),
        count as valid and cut each blink into runs of a few samples, so the median blink rate is 0 and the pupil
        counts as filled. With values below 1 missing, the range is set from values of at least 1, the blinks
        are counted and the pupil is not treated as filled."""
        rng = np.random.default_rng(20261205)
        people = {}
        for s in range(1, 8):
            rec = recording(4, s, 1, 1, 120.0)
            people[(4, s)] = [dataclasses.replace(rec, pupil=pupil_with_ringing_blinks(rng, 120.0))]
        out = checks.c_code(people)
        self.assertGreater(out["ranges"]["pupil"][0], 1.0)
        self.assertGreater(out["pupil"]["median_blink_rate_per_minute"], 10.0)
        self.assertFalse(out["pupil"]["filled_suspected"])

    def test_ranges_only_for_the_pupil_and_the_head(self):
        """R5. The C-code record lists plausible ranges for the pupil and each head axis, none for the ECG and
        the belt, which the protocol does not define."""
        people = {(4, s): [recording(4, s, 1, 1, 60.0)] for s in range(1, 5)}
        out = checks.c_code(people)
        self.assertEqual(sorted(out["ranges"]), ["head_x", "head_y", "head_z", "pupil"])
        self.assertEqual(sorted(out["codes"]), sorted(checks.STREAMS))

    def test_header_line_ends_and_decimals_as_worded(self):
        """R5 (wording; the code is unchanged). CRLF line ends: the carriage return is removed before a line is
        read, and the R-peak header is then 'timestamp'. A number in e-notation prints the decimals of its
        mantissa."""
        table = gzip.compress(b"timestamp\r\n0.5\r\n1.25\r\n", mtime=0)
        np.testing.assert_allclose(read_rpeaks(table), [0.5, 1.25])
        with self.assertRaises(Unreadable):
            read_rpeaks(gzip.compress(b"time\r\n0.5\r\n", mtime=0))
        rows, decimals = reading.read_table(gzip.compress(b"3.2e-05\r\n412.25\r\n", mtime=0), 1)
        np.testing.assert_allclose(rows[:, 0], [3.2e-05, 412.25])
        self.assertEqual(decimals, [2])
        self.assertEqual(parse_number("1.523456e-05"), (1.523456e-05, 6))
        self.assertEqual(parse_number("5e-07"), (5e-07, 0))


if __name__ == "__main__":
    unittest.main()
