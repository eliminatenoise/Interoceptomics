"""Streams, the causal beat detector and the input blocks H, B and E (PROTOCOL.md section 9).

Everything here is causal: filters run forward only, scales come from the first 16 s, and every
block at read end E (the last sample stamped at or before the read time minus g) uses samples
0..E only. The causality test of section 14 checks this on whole pipelines."""

from dataclasses import dataclass

import numpy as np
from scipy import signal

from . import constants as k
from .reading import amplifier_missing, causal_hold, head_missing, pupil_missing, runs


def forward_filter(x, low=None, high=None):
    """Second-order Butterworth high-pass (at low) then low-pass (at high), run forward only, each
    section's state set to the steady state for the first sample."""
    y = np.asarray(x, dtype=np.float64)
    for cutoff, kind in ((low, "highpass"), (high, "lowpass")):
        if cutoff is None:
            continue
        sos = signal.butter(2, cutoff / (k.FS / 2.0), btype=kind, output="sos")
        zi = signal.sosfilt_zi(sos) * y[0]
        y, _ = signal.sosfilt(sos, y, zi=zi)
    return y


@dataclass
class Streams:
    n: int
    beat_time: np.ndarray        # s
    beat_confirm: np.ndarray     # sample index at which each beat is confirmed
    beat_valid_interval: np.ndarray  # interval ending at beat i spans no missing ECG run > 0.1 s
    belt: object                 # scaled filtered belt, or None
    belt_missing: object
    belt_scale_ok: bool
    pupil: np.ndarray            # (pupil - scaling mean) / scaling SD; nan where missing
    pupil_missing: np.ndarray
    head: np.ndarray             # (n, 3) minus scaling means; nan where missing
    head_missing: np.ndarray
    eye_scale_ok: dict           # {"pupil": bool, "head": bool}
    blink_end: np.ndarray        # index of the first valid sample after each blink run
    polarity: int


def detect_beats(ecg_held):
    """The causal detector (section 9, block H, steps 1 to 6). Polarity and beat times come from the ECG
    high-passed at 0.5 Hz; the energy from the ECG band-passed 5 to 20 Hz. Returns (times s, confirm
    index, energy maximum index, polarity)."""
    hp = forward_filter(ecg_held, k.ECG_POLARITY_HIGHPASS, None)
    hi, lo = np.percentile(hp[:k.SCALING_SAMPLES], k.POLARITY_PERCENTILES)
    s = 1 if hi > abs(lo) else -1
    x = s * hp
    bp = forward_filter(ecg_held, *k.ECG_BAND)
    d = np.diff(s * bp, prepend=s * bp[0])
    c = np.concatenate(([0.0], np.cumsum(d * d)))
    i = np.arange(x.size)
    energy = (c[i + 1] - c[np.maximum(i + 1 - k.ENERGY_SAMPLES, 0)]) / k.ENERGY_SAMPLES
    start_threshold = k.THRESHOLD_SHARE * np.percentile(energy[:k.SCALING_SAMPLES], k.START_PERCENTILE)
    n, w = energy.size, k.CONFIRM_SAMPLES
    if n <= w + 1:
        return np.zeros(0), np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64), s
    ahead = np.full(n, np.inf)
    win = np.lib.stride_tricks.sliding_window_view(energy[1:], w)      # energy[m+1 .. m+w]
    ahead[:win.shape[0]] = win.max(axis=1)
    cand = np.flatnonzero((energy[1:] > energy[:-1]) & (energy[1:] > ahead[1:])) + 1
    cand = cand[cand + w < n]
    times, confirm, maxima, heights = [], [], [], []
    for m in cand:
        threshold = (k.THRESHOLD_SHARE * float(np.median(heights[-k.THRESHOLD_BEATS:]))
                     if len(heights) >= k.THRESHOLD_BEATS else start_threshold)
        if energy[m] <= threshold or (maxima and m - maxima[-1] < k.REFRACTORY_SAMPLES):
            continue
        a, b = max(m - k.PEAK_BEFORE_SAMPLES, 1), min(m + k.PEAK_AFTER_SAMPLES, n - 2)
        j = a + int(np.argmax(x[a:b + 1]))
        den = x[j - 1] - 2 * x[j] + x[j + 1]
        delta = 0.5 * (x[j - 1] - x[j + 1]) / den if den < 0 else 0.0
        times.append((j + delta) / k.FS)
        confirm.append(m + w)
        maxima.append(int(m))
        heights.append(float(energy[m]))
    return np.asarray(times), np.asarray(confirm, dtype=np.int64), np.asarray(maxima, dtype=np.int64), s


def build_streams(rec, numbers):
    """numbers: the frozen S2 numbers (codes, ranges, streams kept) or None for the earliest checks."""
    n = rec.n
    ecg_missing = amplifier_missing(rec.ecg, "ecg", numbers)
    ecg = causal_hold(rec.ecg, ecg_missing)
    times, confirm, _, polarity = detect_beats(ecg)
    starts, ends = runs(ecg_missing)
    long_runs = [(a, b) for a, b in zip(starts, ends) if (b - a) / k.FS > k.ECG_GAP_INVALID]
    valid_interval = np.ones(times.size, dtype=bool)
    valid_interval[:1] = False
    for a, b in long_runs:
        ta, tb = a / k.FS, b / k.FS
        hit = (times[1:] > ta) & (times[:-1] < tb)
        valid_interval[1:][hit] = False
    belt = belt_missing = None
    belt_ok = False
    if rec.belt is not None:
        belt_missing = amplifier_missing(rec.belt, "belt", numbers)
        filtered = forward_filter(causal_hold(rec.belt, belt_missing), *k.BELT_BAND)
        sd = float(np.std(filtered[:k.SCALING_SAMPLES]))
        belt_ok = np.count_nonzero(~belt_missing[:k.SCALING_SAMPLES]) >= k.SCALING_SAMPLES / 2 and sd > 0
        belt = filtered / sd if belt_ok else np.zeros(n)
    p_missing = pupil_missing(rec.pupil, numbers)
    h_missing = head_missing(rec.head, numbers)
    head_scale = ~h_missing[:k.SCALING_SAMPLES]
    pupil_scale = ~p_missing[:k.SCALING_SAMPLES]
    ok = {"pupil": pupil_scale.sum() >= k.SCALING_SAMPLES / 2, "head": head_scale.sum() >= k.SCALING_SAMPLES / 2}
    if ok["pupil"]:
        mu = float(np.mean(rec.pupil[:k.SCALING_SAMPLES][pupil_scale]))
        sd = float(np.std(rec.pupil[:k.SCALING_SAMPLES][pupil_scale]))
        ok["pupil"] = sd > 0
        pupil = np.where(p_missing, np.nan, (rec.pupil - mu) / (sd if sd > 0 else 1.0))
    else:
        pupil = np.full(n, np.nan)
    if ok["head"]:
        means = rec.head[:k.SCALING_SAMPLES][head_scale].mean(axis=0)
        head = np.where(h_missing[:, None], np.nan, rec.head - means)
    else:
        head = np.full((n, 3), np.nan)
    a, b = runs(p_missing)
    length = b - a
    blink = (length >= k.BLINK_MIN) & (length <= k.BLINK_MAX) & (b < n)
    return Streams(n, times, confirm, valid_interval, belt, belt_missing, belt_ok, pupil, p_missing, head,
                   h_missing, ok, b[blink], polarity)


# ---------------------------------------------------------------------- windows


def read_end(read_time, g):
    """Index of the last sample stamped at or before read_time - g (vectorised)."""
    return np.floor((np.asarray(read_time, dtype=np.float64) - g) * k.FS + 1e-9).astype(np.int64)


def _csum(x):
    return np.concatenate(([0.0], np.cumsum(x, dtype=np.float64)))


class Cumulative:
    """Prefix sums of one recording's streams, so that window statistics at any read end are O(1)."""

    def __init__(self, st):
        self.st = st
        n = st.n
        if st.belt is not None:
            self.belt = _csum(st.belt)
            self.belt2 = _csum(st.belt * st.belt)
            self.belt_abs = _csum(np.abs(np.diff(st.belt, prepend=st.belt[0])))
            self.belt_miss = _csum(st.belt_missing.astype(np.float64))
        pv = ~st.pupil_missing
        self.pupil_valid = _csum(pv.astype(np.float64))
        self.pupil_sum = _csum(np.where(pv, st.pupil, 0.0))
        self.pupil_miss = _csum(st.pupil_missing.astype(np.float64))
        hv = ~st.head_missing
        self.head_valid = _csum(hv.astype(np.float64))
        self.head_sum = [_csum(np.where(hv, st.head[:, a], 0.0)) for a in range(3)]
        pair = np.zeros(n, dtype=bool)
        pair[1:] = hv[1:] & hv[:-1]
        speed = np.zeros(n)
        dx = np.diff(np.nan_to_num(st.head[:, 0]))
        dy = np.diff(np.nan_to_num(st.head[:, 1]))
        speed[1:] = np.where(pair[1:], np.sqrt(dx * dx + dy * dy) * k.FS, 0.0)
        self.speed_sum = _csum(speed)
        self.speed_pairs = _csum(pair.astype(np.float64))
        ends = np.zeros(n)
        np.add.at(ends, st.blink_end, 1.0)
        self.blinks = _csum(ends)

    @staticmethod
    def window(c, end, length):
        """Sum over samples end-length+1 .. end of the prefix sum c (end vectorised)."""
        return c[end + 1] - c[end + 1 - length]


def _bins(sum_c, count_c, end, nbins, width):
    """Means of valid samples in nbins bins of width samples ending at end; an empty bin takes the
    previous (earlier) bin's value, or 0 if there is none. Returns (rows, nbins), oldest bin first."""
    edges = end[:, None] - width * np.arange(nbins, -1, -1)[None, :]       # (rows, nbins+1), ascending
    sums = np.diff(sum_c[edges + 1], axis=1)
    counts = np.diff(count_c[edges + 1], axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        means = sums / counts
    have = counts > 0
    idx = np.where(have, np.arange(nbins)[None, :], -1)
    np.maximum.accumulate(idx, axis=1, out=idx)
    filled = np.take_along_axis(np.where(have, means, 0.0), np.maximum(idx, 0), axis=1)
    return np.where(idx >= 0, filled, 0.0)


def _plain_bins(sum_c, end, nbins, width):
    edges = end[:, None] - width * np.arange(nbins, -1, -1)[None, :]
    return np.diff(sum_c[edges + 1], axis=1) / width


def block_B(cu, end):
    """34 numbers and the validity of block B at read ends `end` (section 9)."""
    end = np.asarray(end, dtype=np.int64)
    out = np.empty((end.size, 34))
    out[:, :32] = _plain_bins(cu.belt, end, k.B_BINS, k.B_BIN_SAMPLES)
    L = k.LONG_SAMPLES
    s1 = Cumulative.window(cu.belt, end, L)
    s2 = Cumulative.window(cu.belt2, end, L)
    var = np.maximum(s2 / L - (s1 / L) ** 2, 0.0)
    sd = np.sqrt(var)
    out[:, 32] = sd
    # mean absolute change per second over the last 16 s (changes between consecutive samples in it)
    out[:, 33] = (Cumulative.window(cu.belt_abs, end, L - 1)) / (L - 1) * k.FS
    miss = Cumulative.window(cu.belt_miss, end, L) / L
    valid = cu.st.belt_scale_ok & (sd >= k.BELT_SD_RANGE[0]) & (sd <= k.BELT_SD_RANGE[1]) & \
        (miss <= k.BELT_MISSING_MAX)
    return out, valid


def block_E(cu, end, parts=("pupil", "head")):
    """Block E at read ends `end`: 69 numbers (19 pupil and blinks, 50 head) and its validity (rule 5)."""
    end = np.asarray(end, dtype=np.int64)
    cols, valid = [], np.ones(end.size, dtype=bool)
    if "pupil" in parts:
        cols.append(_bins(cu.pupil_sum, cu.pupil_valid, end, k.E_BINS, k.E_BIN_SAMPLES))
        cols.append((Cumulative.window(cu.pupil_miss, end, k.SHORT_SAMPLES) / k.SHORT_SAMPLES)[:, None])
        cols.append((Cumulative.window(cu.pupil_miss, end, k.E_SAMPLES) / k.E_SAMPLES)[:, None])
        cols.append(Cumulative.window(cu.blinks, end, k.E_SAMPLES)[:, None])
        share = Cumulative.window(cu.pupil_valid, end, k.E_SAMPLES) / k.E_SAMPLES
        valid &= cu.st.eye_scale_ok["pupil"] & (share >= k.E_VALID_SHARE)
    if "head" in parts:
        for a in range(3):
            cols.append(_bins(cu.head_sum[a], cu.head_valid, end, k.E_BINS, k.E_BIN_SAMPLES))
        for length in (k.SHORT_SAMPLES, k.E_SAMPLES):
            pairs = Cumulative.window(cu.speed_pairs, end, length)
            sums = Cumulative.window(cu.speed_sum, end, length)
            with np.errstate(invalid="ignore", divide="ignore"):
                cols.append(np.where(pairs > 0, sums / np.maximum(pairs, 1), 0.0)[:, None])
        share = Cumulative.window(cu.head_valid, end, k.E_SAMPLES) / k.E_SAMPLES
        valid &= cu.st.eye_scale_ok["head"] & (share >= k.E_VALID_SHARE)
    return np.concatenate(cols, axis=1), valid


def sequence(cu, end, with_belt, eye_parts):
    """Series of 64 bins of 0.25 s over the last 16 s (section 9, sequence form): (rows, 64, channels).
    Channels: belt (if with_belt); then for the eye tracker: pupil, pupil missing share, blink runs ending
    in the bin (if 'pupil' kept), head x, y, z and head speed (if 'head' kept)."""
    end = np.asarray(end, dtype=np.int64)
    chans = []
    w, nb = k.SEQ_BIN, k.SEQ_STEPS
    edges = end[:, None] - w * np.arange(nb, -1, -1)[None, :]
    if with_belt:
        chans.append(_plain_bins(cu.belt, end, nb, w))
    if eye_parts:
        if "pupil" in eye_parts:
            chans.append(_bins(cu.pupil_sum, cu.pupil_valid, end, nb, w))
            chans.append(np.diff(cu.pupil_miss[edges + 1], axis=1) / w)
            chans.append(np.diff(cu.blinks[edges + 1], axis=1))
        if "head" in eye_parts:
            for a in range(3):
                chans.append(_bins(cu.head_sum[a], cu.head_valid, end, nb, w))
            pairs = np.diff(cu.speed_pairs[edges + 1], axis=1)
            sums = np.diff(cu.speed_sum[edges + 1], axis=1)
            with np.errstate(invalid="ignore", divide="ignore"):
                chans.append(np.where(pairs > 0, sums / np.maximum(pairs, 1), 0.0))
    return np.stack(chans, axis=2)


def block_H(st, t, g):
    """12 numbers and rule-3 validity at issue times t (section 9 and section 10, rule 3), and the
    last available beat time (for arm 0t)."""
    t = np.asarray(t, dtype=np.float64)
    end = read_end(t, g)
    avail = np.searchsorted(st.beat_confirm, end, side="right")          # beats confirmed at or before end
    out = np.full((t.size, 12), np.nan)
    valid = avail >= k.H_INTERVALS + 1
    last_time = np.full(t.size, np.nan)
    rows = np.flatnonzero(valid)
    if rows.size:
        last = avail[rows] - 1
        idx = last[:, None] - np.arange(k.H_INTERVALS, -1, -1)[None, :]  # 9 beats, oldest first
        bt = st.beat_time[idx]
        iv = np.diff(bt, axis=1) * 1000.0                               # 8 intervals, oldest first
        ok = st.beat_valid_interval[idx[:, 1:]].all(axis=1)
        newest_first = iv[:, ::-1]
        out[rows, :8] = newest_first
        out[rows, 8] = iv.mean(axis=1)
        out[rows, 9] = iv.std(axis=1)
        x = np.arange(k.H_INTERVALS, dtype=np.float64)
        xc = x - x.mean()
        out[rows, 10] = (iv - iv.mean(axis=1, keepdims=True)) @ xc / (xc @ xc)
        last_time[rows] = bt[:, -1]
        out[rows, 11] = t[rows] - bt[:, -1]
        in_range = np.all((iv >= k.HP_MIN) & (iv <= k.HP_MAX), axis=1)
        fresh = out[rows, 11] <= k.LAST_BEAT_MAX_AGE
        valid[rows] = ok & in_range & fresh
    return out, valid, last_time
