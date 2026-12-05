"""Development checks of stage S2 (PROTOCOL.md section 14): C-code, C-interp, C-reach, C-detect,
C-length and C-mask. They run on development people's files only and read no forecast or error."""

import numpy as np
from scipy import signal

from . import constants as k
from .reading import head_missing, pupil_missing, runs

STREAMS = ("ecg", "belt", "pupil", "head_x", "head_y", "head_z")


def stream_values(rec, name):
    if name in ("ecg", "belt", "pupil"):
        return getattr(rec, name)
    return rec.head[:, {"head_x": 0, "head_y": 1, "head_z": 2}[name]]


def stream_decimals(rec, name):
    if name in ("ecg", "belt", "pupil"):
        return rec.decimals[name][0]
    return rec.decimals["head"][{"head_x": 0, "head_y": 1, "head_z": 2}[name]]


# ---------------------------------------------------------------------- C-code


def c_code(people_recordings):
    """Further missing codes, plausible ranges and the pupil's missing share and blink rate.
    people_recordings: {person: [Recording, ...]} of development people. Plausible ranges are set for the
    pupil and each head axis only; the ECG and the belt have none (revision 1: none is listed for them)."""
    out = {"codes": {}, "ranges": {}, "shares": {}, "pupil": {}}
    for name in STREAMS:
        found = {}
        lows, highs = [], []
        for person, recs in people_recordings.items():
            values = [stream_values(r, name) for r in recs if stream_values(r, name) is not None]
            if not values:
                continue
            x = np.concatenate(values)
            ok = np.isfinite(x)
            if name == "pupil":
                ok &= x >= k.PUPIL_MIN                         # below 1 pixel is missing (revision 1)
            if name.startswith("head"):
                for code in k.HEAD_CODES:
                    ok &= x != code
            if ok.sum() == 0:
                continue
            if name in k.RANGE_STREAMS:
                lows.append(np.percentile(x[ok], k.RANGE_PERCENTILES[0]))
                highs.append(np.percentile(x[ok], k.RANGE_PERCENTILES[1]))
            # a value repeated in runs of at least 0.1 s, outside the 0.1 to 99.9 percentile range of the
            # same person's other values of the stream (the candidate itself left out, so that a frequent code
            # cannot widen the range that should exclude it)
            xs = x[ok]
            person_codes, judged = set(), {}
            for r in recs:
                v = stream_values(r, name)
                if v is None:
                    continue
                change = np.flatnonzero(np.diff(v) != 0)
                bounds = np.concatenate(([0], change + 1, [v.size]))
                starts = bounds[:-1][np.diff(bounds) >= round(k.CODE_RUN_SECONDS * k.FS)]
                values = v[starts]
                for c in np.unique(values[np.isfinite(values)]):
                    c = float(c)
                    if c not in judged:
                        others = xs[xs != c]
                        if others.size == 0:
                            judged[c] = False
                        else:
                            p_lo, p_hi = np.percentile(others, k.CODE_PERCENTILES)
                            judged[c] = bool(c < p_lo or c > p_hi)
                    if judged[c]:
                        person_codes.add(c)
            for c in person_codes:
                found[c] = found.get(c, 0) + 1
        people = len(people_recordings)
        out["codes"][name] = sorted(c for c, m in found.items() if m > k.CODE_PEOPLE_SHARE * people)
        if lows:
            A, B = float(np.median(lows)), float(np.median(highs))
            W = B - A
            out["ranges"][name] = [A - W, B + W]
    numbers = {"codes": out["codes"], "ranges": out["ranges"]}
    rates, shares = [], []
    for person, recs in people_recordings.items():
        miss = blinks = samples = 0
        for r in recs:
            m = pupil_missing(r.pupil, numbers)
            a, b = runs(m)
            length = b - a
            blinks += int(np.count_nonzero((length >= k.BLINK_MIN) & (length <= k.BLINK_MAX) & (b < r.n)))
            miss += int(m.sum())
            samples += r.n
        rates.append(blinks / (samples / k.FS / 60.0))
        shares.append(miss / samples)
    out["pupil"] = {"median_blink_rate_per_minute": float(np.median(rates)),
                    "median_missing_share": float(np.median(shares)),
                    "filled_suspected": bool(np.median(rates) < k.PUPIL_BLINK_RATE_MIN or
                                             np.median(shares) < k.PUPIL_MISSING_MIN)}
    for name in ("ecg", "belt"):
        out["shares"][name] = None
    return out


# ---------------------------------------------------------------------- C-interp


def _roughness(x, valid, window):
    """Per window of `window` consecutive samples: all valid, first differences not all 0, and s = RMS of
    its second differences."""
    xv = np.where(valid, x, 0.0)
    d1 = np.diff(xv)
    d2 = np.diff(xv, 2)
    allvalid = np.lib.stride_tricks.sliding_window_view(valid, window).all(axis=1)
    c2 = np.concatenate(([0.0], np.cumsum(d2 * d2)))
    nd2 = window - 2
    s = np.sqrt(np.maximum(c2[nd2:] - c2[:-nd2], 0.0) / nd2)[:allvalid.size]
    c1 = np.concatenate(([0], np.cumsum(d1 != 0)))
    nonconst = (c1[window - 1:] - c1[:-(window - 1)])[:allvalid.size] > 0
    return allvalid, nonconst, s


def fill_level(x, valid, q, centred=False):
    """eps = max(1.5e-5 x L, 2 q), with L the median absolute value of the valid samples, or for a centred
    stream (the ECG, the belt and, by revision 1, the head coordinates) the median absolute difference from
    their median."""
    if not valid.any():
        return k.INTERP_PRINT_STEPS * q
    v = x[valid]
    level = float(np.median(np.abs(v - np.median(v)))) if centred else float(np.median(np.abs(v)))
    return max(k.INTERP_RIPPLE_SHARE * level, k.INTERP_PRINT_STEPS * q)


def smooth_stretches(x, missing, q, window=k.INTERP_WINDOW, fraction=k.INTERP_FRACTION,
                     run=k.INTERP_RUN, stream_floor=None, centred=False):
    """Stretches of at least `run` samples that are too smooth for the stream's noise floor; each counts as
    filled, sloped or flat (a flat run cannot be told from a backward fill by its values).

    For every window of `window` consecutive valid samples, s = RMS of its second differences. eps =
    fill_level (max(1.5e-5 x L, 2 q), q = 10^-d the print step, d the most decimals printed, for e-notation
    those of the mantissa): a straight line after a common resampler
    (ripple up to about 1.1e-5 of the level) and after printing (about 0.7 q) stays below eps. A window is
    clean if its first differences are not all 0, s >= eps, and it shares no sample with a window below eps
    or with a window of equal values; fills whose roughness is below eps, and their edges, are thus kept
    out of the next step. The recording's floor nu is the 25th percentile of s over the clean windows. The
    reference is nu, or max(nu, stream_floor) when the stream's floor nu_S is given (the median nu of the
    same stream over the development recordings), so that heavy fills rougher than eps cannot lower the
    reference below the stream's floor. The noise test is decidable if nu >= 10 eps (and, with nu_S, nu >=
    0.2 nu_S). A window is too smooth if its first differences are all 0, or (when decidable) if s <
    fraction x reference. A stretch is a maximal run of samples covered by too-smooth windows. Returns
    (stretches [(start, end, kind)], nu, decidable)."""
    x = np.asarray(x, dtype=np.float64)
    valid = ~np.asarray(missing, dtype=bool) & np.isfinite(x)
    n = x.size
    smooth = np.zeros(n, dtype=bool)
    nu, decidable = None, False
    if n >= window:
        allvalid, nonconst, s = _roughness(x, valid, window)
        use = allvalid & nonconst
        eps = fill_level(x, valid, q, centred)
        low = (use & (s < eps)) | (allvalid & ~nonconst)
        near_low = np.convolve(low.astype(np.int64), np.ones(2 * window - 1, dtype=np.int64), "same") > 0
        clean = use & ~near_low
        if clean.any():
            nu = float(np.percentile(s[clean], k.INTERP_REFERENCE_PERCENTILE))
            decidable = nu >= k.INTERP_DECIDABLE * eps
            if stream_floor is not None:
                decidable = decidable and nu >= k.INTERP_STREAM_FLOOR_SHARE * stream_floor
        flag = allvalid & ~nonconst
        if decidable:
            reference = max(nu, stream_floor) if stream_floor is not None else nu
            flag |= use & (s < fraction * reference)
        smooth |= np.convolve(flag.astype(np.int64), np.ones(window, dtype=np.int64))[:n] > 0
    sigma = max(nu / np.sqrt(6.0), q) if nu is not None else q
    out = []
    a, b = runs(smooth & valid)
    for s0, s1 in zip(a, b):
        if s1 - s0 < run:
            continue
        seg = x[s0:s1]
        tt = np.arange(seg.size, dtype=np.float64)
        slope = np.polyfit(tt, seg, 1)[0] if seg.size > 1 else 0.0
        change = abs(slope) * (seg.size - 1)
        if change > max(2 * sigma, 2 * q):
            out.append((int(s0), int(s1), "filled: sloped"))
        else:
            # A flat stretch holds its source sample at one end: a forward hold (the value before the gap)
            # and a backward fill (the value after it) give the same run of values, so both count.
            out.append((int(s0), int(s1), "filled: flat"))
    return out, nu, decidable


def _interp_inputs(people_recordings, numbers, name):
    """(person, x, missing, q) for every development recording of a stream."""
    for person, recs in people_recordings.items():
        for r in recs:
            x = stream_values(r, name)
            if x is None:
                continue
            if name == "pupil":
                miss = pupil_missing(x, numbers)
            elif name.startswith("head"):
                miss = head_missing(r.head, numbers)
            else:
                miss = ~np.isfinite(x)
            yield person, x, miss, 10.0 ** (-stream_decimals(r, name))


def c_interp(people_recordings, numbers):
    """Share of each stream's valid samples in filled stretches, per development person; the rule of
    section 14 decides which streams are treated as interpolated or cannot be checked. For the belt, the
    pupil and the head, two passes: the first gives each recording's floor nu and the stream's floor nu_S
    (their median); the second tests every recording against max(nu, nu_S). The ECG keeps its own nu."""
    per_stream = {}
    for name in STREAMS:
        centred = name in k.INTERP_CENTRED
        stream_floor = None
        if name in k.INTERP_STREAM_FLOOR:
            floors = [smooth_stretches(x, miss, q, centred=centred)[1]
                      for _, x, miss, q in _interp_inputs(people_recordings, numbers, name)]
            floors = [f for f in floors if f is not None]
            stream_floor = float(np.median(floors)) if floors else None
        filled, valid_total, undecided, counted = {}, {}, {}, {}
        for person, x, miss, q in _interp_inputs(people_recordings, numbers, name):
            stretches, nu, decidable = smooth_stretches(x, miss, q, stream_floor=stream_floor, centred=centred)
            counted[person] = counted.get(person, 0) + 1
            undecided[person] = undecided.get(person, 0) + (0 if decidable else 1)
            filled[person] = filled.get(person, 0) + sum(b - a for a, b, kind in stretches
                                                         if kind.startswith("filled"))
            valid_total[person] = valid_total.get(person, 0) + int((~miss).sum())
        undecidable_people = sum(1 for p in counted if undecided[p] > counted[p] / 2)
        shares = [filled[p] / valid_total[p] for p in counted if valid_total[p]]
        flagged = sum(1 for s in shares if s > k.INTERP_COVER)
        people = len(shares)
        per_stream[name] = {"people": people, "people_over_1_percent": flagged,
                            "median_share": float(np.median(shares)) if shares else None,
                            "stream_floor": stream_floor, "level_about_the_median": centred,
                            "people_noise_test_undecidable": undecidable_people,
                            "interpolated": bool(people) and flagged > k.INTERP_PEOPLE_SHARE * people,
                            "cannot_be_checked": bool(people) and undecidable_people > k.INTERP_PEOPLE_SHARE * people}
    return per_stream


def interp_decision(per_stream, pupil_filled_suspected):
    """Streams kept in block E and whether to return to the lead (section 14, C-interp). The belt
    interpolated or not checkable returns to the lead; the ECG, interpolated or not checkable, is reported
    only (a straight ECG stretch carries no beat for the detector of block H)."""
    pupil_bad = per_stream["pupil"]["interpolated"] or per_stream["pupil"]["cannot_be_checked"] or \
        pupil_filled_suspected
    head_bad = any(per_stream[h]["interpolated"] or per_stream[h]["cannot_be_checked"]
                   for h in ("head_x", "head_y", "head_z"))
    belt_bad = per_stream["belt"]["interpolated"] or per_stream["belt"]["cannot_be_checked"]
    parts = tuple(p for p, bad in (("pupil", pupil_bad), ("head", head_bad)) if not bad)
    return {"eye_parts": parts, "return_to_lead": bool(belt_bad or not parts),
            "belt": {"interpolated": bool(per_stream["belt"]["interpolated"]),
                     "not_checkable": bool(per_stream["belt"]["cannot_be_checked"])},
            "reported_only": {"ecg_interpolated": bool(per_stream["ecg"]["interpolated"]),
                              "ecg_not_checkable": bool(per_stream["ecg"]["cannot_be_checked"])}}


# ---------------------------------------------------------------------- C-reach


def edge_lengths(x, gap):
    """For every run of at least 0.1 s of gap samples that follows at least 1.0 s of non-gap samples:
    the distance in samples from the onset back to the furthest of the 64 samples before it whose second
    difference d2(i) = x(i) - 2 x(i-1) + x(i-2) lies more than 4 r from m (m, r: median and 1.4826 MAD of
    d2 over the samples 128 to 65 before the onset); 0 if none. Second differences ignore slow drift and
    show the ringing of a resampling filter. Also the mean normalised profiles |d2 - m| / r over the 64
    samples before onsets and after offsets."""
    x = np.asarray(x, dtype=np.float64)
    d2 = np.full(x.size, np.nan)
    d2[2:] = x[2:] - 2 * x[1:-1] + x[:-2]
    a, b = runs(gap)
    lengths, before, after = [], [], []
    prev_end = 0
    for s0, s1 in zip(a, b):
        clean_from = prev_end
        prev_end = s1
        if s1 - s0 < k.REACH_RUN or s0 - clean_from < k.REACH_CLEAN or s0 < k.REACH_CLEAN:
            continue
        base = d2[s0 - k.REACH_BASE[0]:s0 - k.REACH_BASE[1]]
        m = float(np.median(base))
        r = 1.4826 * float(np.median(np.abs(base - m)))
        if not np.isfinite(r) or r <= 0:
            continue
        look = d2[s0 - k.REACH_LOOK:s0]
        far = np.flatnonzero(np.abs(look - m) > k.REACH_K * r)
        lengths.append(int(k.REACH_LOOK - far[0]) if far.size else 0)
        before.append(np.abs(look[::-1] - m) / r)
        tail = d2[s1 + 2:s1 + 2 + k.REACH_LOOK]
        if tail.size == k.REACH_LOOK and not gap[s1:s1 + 2 + k.REACH_LOOK].any():
            after.append(np.abs(tail - m) / r)
    return lengths, before, after


def transition(x):
    """Anti-alias transition of an amplifier stream near 64 Hz from its Welch spectrum (dB): the lowest
    frequency above 50 Hz (58 to 62 Hz left out) where the spectrum falls 3 dB below its median over
    30 to 50 Hz, and the lowest where it falls 20 dB below. Returns (f3, f20), None where not reached."""
    f, p = signal.welch(np.asarray(x, dtype=np.float64), fs=k.FS, nperseg=k.TRANSITION_SEGMENT)
    db = 10 * np.log10(np.maximum(p, 1e-300))
    lo, hi = k.TRANSITION_REFERENCE_HZ
    ref = float(np.median(db[(f >= lo) & (f <= hi)]))
    band = (f > k.TRANSITION_FROM_HZ) & ~((f >= k.TRANSITION_MAINS_HZ[0]) & (f <= k.TRANSITION_MAINS_HZ[1]))
    f3 = f[band & (db <= ref - k.TRANSITION_LEVELS_DB[0])]
    f20 = f[band & (db <= ref - k.TRANSITION_LEVELS_DB[1])]
    return (float(f3[0]) if f3.size else None, float(f20[0]) if f20.size else None)


def implied_reach(f3, f20):
    """Reach (s) of a windowed-sinc filter with the transition f3 to f20: 3 / max(f20 - f3, 0.125 Hz)."""
    return k.TRANSITION_REACH_FACTOR / max(f20 - f3, k.TRANSITION_MIN_WIDTH_HZ)


def c_reach(people_recordings, numbers):
    """Reach R of the resampling and the guard gap g (section 14, C-reach)."""
    report, reaches = {}, []
    for name in STREAMS:
        person_reach, profiles_b, profiles_a = [], [], []
        trans = []
        for person, recs in people_recordings.items():
            lengths = []
            for r in recs:
                x = stream_values(r, name)
                if x is None:
                    continue
                if name == "pupil":
                    gap = pupil_missing(x, numbers)
                elif name.startswith("head"):
                    gap = head_missing(r.head, numbers)
                else:
                    gap = ~np.isfinite(x) | (x == 0)
                    if name in ("ecg", "belt") and np.isfinite(x).all():
                        trans.append(transition(x))
                xx = np.where(gap, np.nan, x)
                ln, pb, pa = edge_lengths(np.nan_to_num(xx), gap)
                lengths += ln
                profiles_b += pb
                profiles_a += pa
            if len(lengths) >= k.REACH_MIN_RUNS:
                person_reach.append(np.percentile(lengths, k.REACH_PERSON_PERCENTILE) / k.FS)
        entry = {"people_measured": len(person_reach),
                 "reach_s": float(np.median(person_reach)) if person_reach else None,
                 "mean_profile_before_onset": np.mean(profiles_b, axis=0).tolist() if profiles_b else None,
                 "mean_profile_after_offset": np.mean(profiles_a, axis=0).tolist() if profiles_a else None}
        if entry["reach_s"] is not None:
            reaches.append(entry["reach_s"])
        if name in ("ecg", "belt") and trans:
            f3 = [t[0] for t in trans if t[0] is not None and t[1] is not None]
            f20 = [t[1] for t in trans if t[0] is not None and t[1] is not None]
            entry["transition"] = {"recordings": len(trans), "both_edges_seen": len(f3)}
            if len(f3) > len(trans) / 2:
                implied = implied_reach(float(np.median(f3)), float(np.median(f20)))
                entry["transition"].update(f3_hz=float(np.median(f3)), f20_hz=float(np.median(f20)),
                                           implied_reach_s=implied)
                reaches.append(implied)
        report[name] = entry
    R = max(reaches) if reaches else None
    if R is None:
        g = k.G_DEFAULT
    else:
        g = max(k.G_DEFAULT, R + k.REACH_MARGIN)
        g = float(np.ceil(g / k.G_STEP - 1e-9) * k.G_STEP)
    return {"streams": report, "R": R, "g": round(g, 2), "measurable": R is not None,
            "return_to_lead": g > k.G_LIMIT}


# ---------------------------------------------------------------------- C-detect, C-length, C-mask


def c_detect(rec, streams):
    """Our beats against the reference peaks from 16 s on (section 14, C-detect)."""
    ref = rec.rpeaks[rec.rpeaks >= k.DETECT_FROM]
    ours = streams.beat_time[streams.beat_time >= k.DETECT_FROM - k.DETECT_MATCH]
    if ref.size == 0:
        return None
    j = np.clip(np.searchsorted(ours, ref), 1, max(ours.size - 1, 1))
    if ours.size == 0:
        return {"missed": 1.0, "extra": 0.0, "median_ms": None, "iqr_ms": None, "drift_ms_per_min": None}
    cand = np.stack([ours[np.maximum(j - 1, 0)], ours[np.minimum(j, ours.size - 1)]], axis=1)
    near = cand[np.arange(ref.size), np.argmin(np.abs(cand - ref[:, None]), axis=1)]
    diff = near - ref
    matched = np.abs(diff) <= k.DETECT_MATCH
    used = np.unique(near[matched])
    ours_tail = ours[ours >= k.DETECT_FROM]
    extra = 1.0 - used.size / ours_tail.size if ours_tail.size else 0.0
    d = diff[matched] * 1000.0
    drift = float(np.polyfit(ref[matched] / 60.0, d, 1)[0]) if d.size > 2 else None
    return {"missed": float(1.0 - matched.mean()), "extra": float(max(extra, 0.0)),
            "median_ms": float(np.median(d)) if d.size else None,
            "iqr_ms": float(np.subtract(*np.percentile(d, [75, 25]))) if d.size else None,
            "drift_ms_per_min": drift}


def c_detect_rule(per_person):
    """Repair needed if more than 2% missed or extra in more than a fifth of development people."""
    bad = sum(1 for v in per_person.values() if v["missed"] > k.DETECT_BAD_SHARE or v["extra"] > k.DETECT_BAD_SHARE)
    return {"people_over_2_percent": bad, "people": len(per_person),
            "repair_needed": bad > k.DETECT_PEOPLE_SHARE * len(per_person)}


def c_length(recordings):
    """n against the median n of the same experiment, session and video (section 14, C-length)."""
    groups = {}
    for r in recordings:
        groups.setdefault((r.experiment, r.session, r.stim), []).append(r.n)
    off = total = 0
    detail = {}
    for key, ns in groups.items():
        med = float(np.median(ns))
        far = sum(1 for n in ns if abs(n - med) > k.LENGTH_TOLERANCE_SAMPLES)
        off += far
        total += len(ns)
        detail["/".join(map(str, key))] = {"median_n": med, "recordings": len(ns), "off_by_more_than_1_s": far}
    return {"detail": detail, "share_off": off / total if total else 0.0,
            "twins_and_template_stand": not (total and off / total > k.LENGTH_PEOPLE_SHARE)}


def c_mask(share):
    """P(fewer than 24 of 30 assessable test people) at the development share (section 14, C-mask)."""
    from .statistics import binomial_tail_below
    tail = binomial_tail_below(k.VERDICT_FLOOR, k.OPCHAR_TEST_PEOPLE, share)
    return {"share": share, "p_not_assessable": tail, "may_read_not_assessable": tail > k.MASK_TAIL_WARN,
            "return_to_lead": share < k.MASK_SHARE_MIN}
