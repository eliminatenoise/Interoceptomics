"""C-interp on invented data (PROTOCOL.md section 14): 500 Hz signals with gaps filled by straight
lines (with 100 ms on each side, as the descriptor says for the derived pupil), resampled to 128 Hz by
two common methods and printed as a released file would be, must be found; the same signals with
their gaps left as zeros must not. Flat runs of at least 33 samples count as filled. Unfilled streams
that are not stationary (an ECG with P, QRS and T waves at low noise; a pupil with saccade-like
transients; a head-like stream near the level bound) give no false alarm, while their filled versions
are found or the stream is reported as not checkable. A recording with heavy fills left by a resampler
whose ripple is above the fill level is tested against the stream's floor over development recordings;
a belt with a DC offset stays checkable (its level is taken about the median); a belt that cannot be
checked returns to the lead. Revision 1 (R3): head coordinates with large fixed offsets stay checkable,
their level being taken about the median too."""

import unittest

import numpy as np
from scipy import signal

from pipeline import checks
from pipeline.reading import Recording, runs


def invented_500(seed, seconds=120, level=1500.0, noise=3.0, fill=True, gap_every=6.0):
    rng = np.random.default_rng(seed)
    n = seconds * 500
    t = np.arange(n) / 500
    x = level + sum(rng.normal(0, level * 0.03) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.3))
                    for f in (0.05, 0.13, 0.4, 1.1)) + rng.normal(0, noise, n)
    gaps = np.zeros(n, dtype=bool)
    i = 500
    while i < n - 500:
        i += int(rng.exponential(gap_every) * 500) + 50
        length = int(rng.uniform(0.08, 0.4) * 500)
        if i + length < n - 200:
            gaps[i:i + length] = True
    if fill:
        pad = np.convolve(gaps, np.ones(101), "same") > 0
        a, b = runs(pad)
        for s0, s1 in zip(a, b):
            x[s0:s1] = np.linspace(x[s0 - 1], x[s1], s1 - s0 + 2)[1:-1]
    else:
        x[gaps] = 0.0
    return x


def fill_gaps(x, gaps):
    """Fill each gap and 100 ms on each side with a straight line (as the descriptor says of the derived pupil)."""
    x = x.copy()
    pad = np.convolve(gaps, np.ones(101), "same") > 0
    a, b = runs(pad)
    for s0, s1 in zip(a, b):
        x[s0:s1] = np.linspace(x[s0 - 1], x[s1], s1 - s0 + 2)[1:-1]
    return x


def ecg_2048(seconds, noise_uv, hum_uv, offset_mv, seed):
    """An invented ECG at 2,048 Hz (mV): P, Q, R, S and T waves, a slow wander, white noise and mains hum."""
    rng = np.random.default_rng(seed)
    n = seconds * 2048
    t = np.arange(n) / 2048
    x = np.full(n, offset_mv) + 0.05 * np.sin(2 * np.pi * 0.2 * t)
    beat = 0.5
    while beat < seconds:
        for centre, width, amp in ((-0.16, 0.025, 0.12), (-0.02, 0.008, -0.1), (0.0, 0.010, 1.2),
                                   (0.025, 0.010, -0.25), (0.28, 0.06, 0.3)):
            x += amp * np.exp(-0.5 * ((t - beat - centre) / width) ** 2)
        beat += 0.85 + rng.normal(0, 0.04)
    return x + rng.normal(0, noise_uv * 1e-3, n) + hum_uv * 1e-3 * np.sin(2 * np.pi * 60 * t)


def pupil_transients_500(seconds, seed, amp, noise, width):
    """An invented pupil at 500 Hz with saccade-like transients and blinks written as zeros."""
    rng = np.random.default_rng(seed)
    n = seconds * 500
    t = np.arange(n) / 500
    x = 1500 + 40 * np.sin(2 * np.pi * 0.05 * t) + rng.normal(0, noise, n)
    i = 0
    while i < n - 100:
        i += int(rng.uniform(0.15, 0.5) * 500)
        w = int(width * 500)
        if i + w < n:
            x[i:i + w] += amp * np.sin(np.linspace(0, np.pi, w))
    gaps = np.zeros(n, dtype=bool)
    i = 500
    while i < n - 500:
        i += int(rng.exponential(5.0) * 500) + 50
        gaps[i:i + int(rng.uniform(0.1, 0.35) * 500)] = True
    x[gaps] = 0.0
    return x, gaps


def to_128(x, method):
    if method == "polyphase":
        return signal.resample_poly(x, 32, 125)
    t = np.arange(x.size) / 500
    fast = np.interp(np.arange(int(x.size / 500 * 2048)) / 2048, t, x)        # a fast virtual clock
    return signal.decimate(fast, 16, ftype="fir", zero_phase=True)


def printed(x, fmt):
    tokens = [fmt % v for v in x]
    decimals = max((len(z.split(".")[1]) if "." in z else 0) for z in tokens)
    return np.array([float(z) for z in tokens]), decimals


def filled_share(y, decimals, missing_below=300.0):
    miss = y < missing_below
    stretches, nu, decidable = checks.smooth_stretches(y, miss, 10.0 ** -decimals)
    filled = sum(b - a for a, b, kind in stretches if kind.startswith("filled"))
    return filled / (~miss).sum(), decidable


def two_stage(x):
    """Polyphase 500 -> 2,048 Hz (512/125), then 1/16: a resampler whose ripple on a straight line (about
    6.6e-5 of the level) is above the fill level eps (1.5e-5 of the level)."""
    return signal.resample_poly(signal.resample_poly(x, 512, 125), 1, 16)


def pupil_filled_share_500(rng, seconds, level, noise, share):
    """An invented pupil at 500 Hz whose gaps (0.1 to 0.4 s, with 100 ms on each side) are filled by straight
    lines until `share` of the samples is filled."""
    n = seconds * 500
    t = np.arange(n) / 500
    x = level + 0.03 * level * np.sin(2 * np.pi * 0.05 * t) + 0.01 * level * np.sin(2 * np.pi * 0.3 * t + 1) + \
        rng.normal(0, noise, n)
    gap = np.zeros(n, dtype=bool)
    while gap.mean() < share:
        a = rng.integers(500, n - 500)
        gap[a:a + int(rng.uniform(0.1, 0.4) * 500) + 100] = True
    idx = np.arange(n)
    x[gap] = np.interp(idx[gap], idx[~gap], x[~gap])
    return x


def belt_2048(seconds, offset_mv, noise_uv, fills, rng):
    """An invented belt at 2,048 Hz (mV): 0.5 mV of breathing at about 0.25 Hz, a DC offset, white noise, and
    `fills` stretches of 1 s filled by straight lines."""
    n = seconds * 2048
    t = np.arange(n) / 2048
    x = offset_mv + 0.5 * np.sin(2 * np.pi * 0.25 * t + 0.3 * np.sin(2 * np.pi * 0.01 * t)) + \
        rng.normal(0, noise_uv * 1e-3, n)
    for a in rng.integers(5 * 2048, n - 5 * 2048, fills):
        x[a:a + 2048] = np.linspace(x[a - 1], x[a + 2048], 2050)[1:-1]
    return x


def development_people(pupils, belts, rng):
    """{person: [Recording]} with the given printed pupil and belt streams (one recording per person) and
    unfilled noise in the other streams."""
    people = {}
    for i, ((pupil, dp), (belt, db)) in enumerate(zip(pupils, belts), start=1):
        n = min(pupil.size, belt.size)
        head = np.round(np.column_stack([600 + rng.normal(0, 0.3, n), 400 + rng.normal(0, 0.3, n),
                                         650 + rng.normal(0, 0.3, n)]), 4)
        ecg = np.round(rng.normal(0, 0.05, n), 6)
        people[(4, i)] = [Recording(4, i, 1, 4, n, ecg, belt[:n], pupil[:n], head, np.array([]),
                                    decimals={"ecg": [6], "belt": [db], "pupil": [dp], "head": [4, 4, 4]})]
    return people


NUMBERS = {"codes": {}, "ranges": {"pupil": [1.0, 1e9], "head_x": [-1e9, 1e9], "head_y": [-1e9, 1e9],
                                   "head_z": [-1e9, 1e9]}}

HEAD_OFFSETS = (5000.0, 2630.0, 650.0)      # about the development files' median |x|, |y| (px) and |z| (mm)


def head_people(method, fill, noise, people=5):
    """{person: [Recording]} whose head x, y and z sit on the offsets above, with noise of SD `noise` at 500 Hz,
    slow movement, and gaps that are left as missing rows (fill=False) or filled by straight lines with 100 ms
    on each side (fill=True), resampled to 128 Hz by `method` and printed with 12 significant digits."""
    rng = np.random.default_rng(11)
    out = {}
    for i in range(1, people + 1):
        cols, decs = [], []
        for j, level in enumerate(HEAD_OFFSETS):
            y, d = printed(to_128(invented_500(100 * i + j, level=level, noise=noise, fill=fill), method), "%.12g")
            cols.append(y)
            decs.append(d)
        n = min(c.size for c in cols)
        head = np.column_stack([c[:n] for c in cols])
        head[np.any(head < 100.0, axis=1)] = np.nan
        out[(4, i)] = [Recording(4, i, 1, 4, n, np.round(rng.normal(0, 0.05, n), 6),
                                 np.round(0.3 + rng.normal(0, 0.05, n), 6), np.round(1500 + rng.normal(0, 3.0, n), 4),
                                 head, np.array([]), decimals={"ecg": [6], "belt": [6], "pupil": [4], "head": decs})]
    return out


class TestCInterp(unittest.TestCase):
    def test_filled_found_after_resampling_and_printing(self):
        for method in ("polyphase", "fast clock"):
            for fmt in ("%.12g", "%.4f", "%.17g"):
                for seed in (1, 2):
                    y, d = printed(to_128(invented_500(seed, fill=True), method), fmt)
                    share, decidable = filled_share(y, d)
                    self.assertTrue(decidable)
                    self.assertGreater(share, 0.03, (method, fmt, seed))

    def test_unfilled_not_flagged(self):
        for method in ("polyphase", "fast clock"):
            for fmt in ("%.12g", "%.4f"):
                for seed in (1, 2):
                    y, d = printed(to_128(invented_500(seed, fill=False), method), fmt)
                    share, decidable = filled_share(y, d)
                    self.assertTrue(decidable)
                    self.assertEqual(share, 0.0, (method, fmt, seed))

    def test_head_like_stream(self):
        y, d = printed(to_128(invented_500(3, level=600.0, noise=0.3, fill=True), "polyphase"), "%.12g")
        self.assertGreater(filled_share(y, d)[0], 0.03)
        y, d = printed(to_128(invented_500(3, level=600.0, noise=0.3, fill=False), "polyphase"), "%.12g")
        self.assertEqual(filled_share(y, d)[0], 0.0)

    def test_old_print_step_rule_was_blind(self):
        """The first draft's rule (second differences within +-2q) misses polyphase-resampled fills."""
        y, d = printed(to_128(invented_500(1, fill=True), "polyphase"), "%.12g")
        q = 10.0 ** -d
        d2 = np.abs(np.diff(y, 2)) <= 2 * q
        a, b = runs(d2)
        self.assertEqual(int(np.sum((b - a) >= 31)), 0)

    def test_flat_runs_count_whichever_end_they_copy(self):
        """A run equal to the sample before it (forward hold) and a run equal to the sample after it
        (backward fill) contain their source sample at one end and cannot be told apart: both count."""
        rng = np.random.default_rng(5)
        base = 100 + rng.normal(0, 1.0, 4000)
        held = base.copy()
        held[1000:1060] = held[999]
        back = base.copy()
        back[2000:2060] = back[2060]
        for x, where in ((held, (999, 1060)), (back, (2000, 2061))):
            stretches, _, _ = checks.smooth_stretches(x, np.zeros(x.size, dtype=bool), 1e-9)
            self.assertEqual([(a, b, kind) for a, b, kind in stretches], [(*where, "filled: flat")])

    def test_undecidable_when_noise_below_print_step(self):
        y, d = printed(to_128(invented_500(4, noise=0.03, fill=False), "polyphase"), "%.0f")
        self.assertFalse(filled_share(y, d)[1])

    def test_ecg_shaped_unfilled_streams(self):
        """An invented ECG (P, QRS and T waves, quiet TP segments) at 0.25 to 2 uV of noise, with and without
        60 Hz hum and a 15 or 50 mV offset, resampled from 2,048 Hz: at most 0.5% of samples flagged (the
        round-2 rule flagged about 2%); a stretch filled with a straight line is found where the test can
        decide. With the level taken about the median (as C-interp takes it for the ECG), the test decides
        in every case."""
        for centred in (False, True):
            for noise in (0.25, 0.5, 2.0):
                for hum in (0.0, 3.0):
                    for offset in (0.0, 15.0, 50.0):
                        case = (centred, noise, hum, offset)
                        y, d = printed(signal.resample_poly(ecg_2048(60, noise, hum, offset, 1), 1, 16), "%.12g")
                        st, nu, dec = checks.smooth_stretches(y, np.zeros(y.size, dtype=bool), 10.0 ** -d,
                                                              centred=centred)
                        share = sum(b - a for a, b, _ in st) / y.size
                        self.assertLessEqual(share, 0.005, case)
                        if centred:
                            self.assertTrue(dec, case)
                        if dec:
                            z = y.copy()
                            z[3000:3060] = np.linspace(z[3000], z[3060], 61)[:-1]
                            st, _, _ = checks.smooth_stretches(z, np.zeros(z.size, dtype=bool), 10.0 ** -d,
                                                               centred=centred)
                            self.assertTrue(any(a <= 3010 and b >= 3050 for a, b, _ in st), case)

    def test_pupil_with_transients(self):
        """Saccade-like transients of 2% to 13% of the level, 20 or 40 ms long, every 0.15 to 0.5 s, on
        noise of 0.5 or 1.5: nothing flagged unfilled (the round-2 rule flagged up to 75%); every filled
        version found (more than 3% flagged)."""
        for amp in (30.0, 60.0, 200.0):
            for noise in (0.5, 1.5):
                for width in (0.02, 0.04):
                    x, gaps = pupil_transients_500(90, 3, amp, noise, width)
                    y, d = printed(signal.resample_poly(x, 32, 125), "%.12g")
                    share, dec = filled_share(y, d)
                    self.assertTrue(dec)
                    self.assertEqual(share, 0.0, (amp, noise, width))
                    y, d = printed(signal.resample_poly(fill_gaps(x, gaps), 32, 125), "%.12g")
                    self.assertGreater(filled_share(y, d)[0], 0.03, (amp, noise, width))

    def test_head_like_stream_near_the_level_bound(self):
        """Level 600 (camera pixels): at noise 0.1 the test decides, finds fills and flags nothing unfilled;
        at noise 0.05 it cannot decide (the stream is then reported as not checkable), and flags nothing."""
        for noise, decides in ((0.3, True), (0.1, True), (0.05, False), (0.02, False)):
            y, d = printed(to_128(invented_500(3, level=600.0, noise=noise, fill=False), "polyphase"), "%.12g")
            share, dec = filled_share(y, d, missing_below=100.0)
            self.assertEqual((share, dec), (0.0, decides), noise)
            y, d = printed(to_128(invented_500(3, level=600.0, noise=noise, fill=True), "polyphase"), "%.12g")
            share, dec = filled_share(y, d, missing_below=100.0)
            self.assertEqual(dec, decides)
            if decides:
                self.assertGreater(share, 0.03, noise)

    def test_heavy_fills_do_not_hide_themselves(self):
        """About 30% of the samples filled: the reference stays the noise floor (fills and their edges are
        kept out of it), and the fills are found."""
        for method in ("polyphase", "fast clock"):
            y, d = printed(to_128(invented_500(1, fill=True, gap_every=1.2), method), "%.12g")
            share, dec = filled_share(y, d)
            self.assertTrue(dec)
            self.assertGreater(share, 0.25, method)
            y, d = printed(to_128(invented_500(1, fill=False, gap_every=1.2), method), "%.12g")
            self.assertEqual(filled_share(y, d)[0], 0.0, method)

    def test_heavy_fills_with_ripple_above_the_fill_level(self):
        """Admission round 3, p1. A resampler whose ripple on a line (6.6e-5 of the level) is above eps lets
        filled windows count as clean; where fills are about 30% of the samples they lower the recording's
        own floor nu, and against nu alone they pass (0% flagged). Against the stream's floor nu_S, the
        median nu over development recordings (here four people with about 7% filled), the 30% recording's
        fills are found, so all five people are over 1%."""
        rng = np.random.default_rng(20261205)
        pupils = [printed(two_stage(pupil_filled_share_500(rng, 300, 3000.0, 3.0, share)), "%.12g")
                  for share in (0.07, 0.07, 0.07, 0.07, 0.30)]
        y, d = pupils[-1]
        own, _ = filled_share(y, d)
        self.assertLess(own, 0.01)                               # the recording's own floor hides its fills
        belts = [printed(signal.resample_poly(belt_2048(300, 0.0, 2.0, 0, rng), 1, 16), "%.12g")] * 5
        streams = checks.c_interp(development_people(pupils, belts, rng), NUMBERS)
        self.assertEqual(streams["pupil"]["people_over_1_percent"], 5)
        self.assertTrue(streams["pupil"]["interpolated"])
        self.assertIsNotNone(streams["pupil"]["stream_floor"])
        self.assertIsNone(streams["ecg"]["stream_floor"])       # the ECG keeps its own floor

    def test_quiet_recordings_against_the_stream_floor(self):
        """Unfilled belt-like, pupil-like and head-like recordings up to 4.9 times quieter than the stream's
        floor are flagged nowhere; below a fifth of it the test cannot decide."""
        rng = np.random.default_rng(3)
        cases = []
        y, d = printed(signal.resample_poly(belt_2048(120, 15.0, 0.5, 0, rng), 1, 16), "%.12g")
        cases.append((y, np.zeros(y.size, dtype=bool), d, True))
        x, gaps = pupil_transients_500(90, 3, 60.0, 0.5, 0.02)
        y, d = printed(signal.resample_poly(x, 32, 125), "%.12g")
        cases.append((y, y < 300, d, False))
        y, d = printed(to_128(invented_500(3, level=600.0, noise=0.1, fill=False), "polyphase"), "%.12g")
        cases.append((y, y < 100, d, False))
        for y, miss, d, centred in cases:
            _, nu, dec = checks.smooth_stretches(y, miss, 10.0 ** -d, centred=centred)
            self.assertTrue(dec)
            for ratio in (1.0, 2.0, 4.9):
                st, _, dec = checks.smooth_stretches(y, miss, 10.0 ** -d, stream_floor=ratio * nu, centred=centred)
                self.assertTrue(dec, ratio)
                self.assertEqual(st, [], ratio)
            st, _, dec = checks.smooth_stretches(y, miss, 10.0 ** -d, stream_floor=5.1 * nu, centred=centred)
            self.assertFalse(dec)

    def test_belt_with_an_offset_stays_checkable(self):
        """Admission round 3, p2. A belt decimated 2,048 -> 128 Hz by an integer factor leaves no ripple on a
        line, so its level is taken about the median: with offsets of 0, 2, 15 and 50 mV and 0.5 uV of noise
        the test decides, flags nothing unfilled and finds 1 s fills. With the level |x| (the fourth draft)
        it could not decide at 2 mV and above, and the belt would have stayed in block B unchecked."""
        rng = np.random.default_rng(7)
        for offset in (0.0, 2.0, 15.0, 50.0):
            clean = [printed(signal.resample_poly(belt_2048(120, offset, 0.5, 0, rng), 1, 16), "%.12g")
                     for _ in range(5)]
            filled = [printed(signal.resample_poly(belt_2048(120, offset, 0.5, 8, rng), 1, 16), "%.12g")
                      for _ in range(5)]
            pupils = [printed(to_128(invented_500(s, fill=False), "polyphase"), "%.12g") for s in range(1, 6)]
            streams = checks.c_interp(development_people(pupils, clean, rng), NUMBERS)
            self.assertFalse(streams["belt"]["cannot_be_checked"], offset)
            self.assertEqual(streams["belt"]["people_over_1_percent"], 0, offset)
            streams = checks.c_interp(development_people(pupils, filled, rng), NUMBERS)
            self.assertFalse(streams["belt"]["cannot_be_checked"], offset)
            self.assertEqual(streams["belt"]["people_over_1_percent"], 5, offset)
            self.assertTrue(checks.interp_decision(streams, False)["return_to_lead"])
        self.assertTrue(streams["belt"]["level_about_the_median"] and streams["ecg"]["level_about_the_median"])
        self.assertFalse(streams["pupil"]["level_about_the_median"])

    def test_head_with_large_offsets_stays_checkable(self):
        """Revision 1 (R3). Head coordinates on offsets of 5,000 px, 2,630 px and 650 mm with noise of SD 0.3 at
        500 Hz. With the level taken as the median absolute value (the sealed rule) eps is about 0.075 and 0.039
        for x and y, so their noise test cannot decide in any of five people (z can); with the level about the
        median the test
        decides for every person, flags nothing unfilled, and finds straight fills after linear interpolation to
        2,048 Hz and decimation in all five people. After a polyphase resampler, whose ripple on a line grows with
        the offset, fills are found in 2, 5 and 5 of the 5 people (x, y, z) at noise 0.3 and in 0, 1 and 5 at
        noise 0.1: the blind spot stated in section 25."""
        heads = ("head_x", "head_y", "head_z")
        for person, (rec,) in head_people("fast clock", False, 0.3).items():
            for axis, sealed_decides in ((0, False), (1, False), (2, True)):
                y = rec.head[:, axis]
                miss, q = ~np.isfinite(y), 10.0 ** -rec.decimals["head"][axis]
                self.assertEqual(checks.smooth_stretches(y, miss, q, centred=False)[2], sealed_decides, (person, axis))
                self.assertTrue(checks.smooth_stretches(y, miss, q, centred=True)[2], (person, axis))
        for fill, over in ((False, (0, 0, 0)), (True, (5, 5, 5))):
            streams = checks.c_interp(head_people("fast clock", fill, 0.3), NUMBERS)
            self.assertEqual(tuple(streams[h]["people_noise_test_undecidable"] for h in heads), (0, 0, 0), fill)
            self.assertEqual(tuple(streams[h]["people_over_1_percent"] for h in heads), over, fill)
            self.assertTrue(all(streams[h]["level_about_the_median"] for h in heads))
            self.assertFalse(any(streams[h]["cannot_be_checked"] for h in heads))
        self.assertFalse(streams["pupil"]["level_about_the_median"])
        for noise, over in ((0.3, (2, 5, 5)), (0.1, (0, 1, 5))):
            streams = checks.c_interp(head_people("polyphase", True, noise), NUMBERS)
            self.assertEqual(tuple(streams[h]["people_noise_test_undecidable"] for h in heads), (0, 0, 0), noise)
            self.assertEqual(tuple(streams[h]["people_over_1_percent"] for h in heads), over, noise)

    def test_belt_not_checkable_returns_to_the_lead(self):
        """Admission round 3, p2: a belt that cannot be checked in more than a fifth of development people
        returns to the lead (the fourth draft only reported it)."""
        base = {"interpolated": False, "cannot_be_checked": False}
        per = {s: dict(base) for s in checks.STREAMS}
        per["belt"]["cannot_be_checked"] = True
        decision = checks.interp_decision(per, False)
        self.assertTrue(decision["return_to_lead"])
        self.assertTrue(decision["belt"]["not_checkable"])

    def test_stream_decision(self):
        base = {"interpolated": False, "cannot_be_checked": False}
        per = {s: dict(base) for s in checks.STREAMS}
        decision = checks.interp_decision(per, False)
        self.assertEqual((decision["eye_parts"], decision["return_to_lead"]), (("pupil", "head"), False))
        per["pupil"]["interpolated"] = True
        self.assertEqual(checks.interp_decision(per, False)["eye_parts"], ("head",))
        per["head_z"]["cannot_be_checked"] = True
        self.assertTrue(checks.interp_decision(per, False)["return_to_lead"])
        per = {s: dict(base) for s in checks.STREAMS}
        self.assertEqual(checks.interp_decision(per, True)["eye_parts"], ("head",))
        per["ecg"]["cannot_be_checked"] = True
        per["ecg"]["interpolated"] = True                # reported only: a straight ECG stretch carries no beat
        decision = checks.interp_decision(per, False)
        self.assertFalse(decision["return_to_lead"])
        self.assertTrue(decision["reported_only"]["ecg_interpolated"])
        per["belt"]["interpolated"] = True
        self.assertTrue(checks.interp_decision(per, False)["return_to_lead"])


if __name__ == "__main__":
    unittest.main()
