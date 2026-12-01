"""The rules of the twelve S1 items (PROTOCOL.md section 17; PROTOCOL.json s1_numbers).

Every number is set on the 48 fitting people only. The functions here take arrays of one
person, or per-person results, and apply the written rule; they read no file. Item 12 (fit
times) is measured by run_s1.py with the fitting code.
"""

import math

import numpy as np

from . import constants as k
from . import quality as q
from . import reading as rd


# ---------------------------------------------------------------- item 1: rows and rates

def rate_facts(time):
    """Rate = (T - 1) / (last time stamp - first time stamp). A rate 'changes inside a
    recording' if any full block of 6,000 consecutive rows (rows 1-6,000, 6,001-12,000, ...)
    has a rate more than 2% from the recording's overall rate."""
    overall = rd.rate(time)
    blocks = []
    for start in range(0, time.size - k.RATE_BLOCK_ROWS + 1, k.RATE_BLOCK_ROWS):
        blocks.append(rd.rate(time[start:start + k.RATE_BLOCK_ROWS]))
    deviation = [abs(b / overall - 1) for b in blocks]
    # the same test over every window of 6,000 consecutive rows, reported beside the rule
    span = time[k.RATE_BLOCK_ROWS - 1:] - time[: time.size - k.RATE_BLOCK_ROWS + 1]
    sliding = (k.RATE_BLOCK_ROWS - 1) / span if span.size else np.empty(0)
    return {
        "T": int(time.size),
        "rate": overall,
        "full_blocks": len(blocks),
        "largest_block_deviation": max(deviation) if deviation else None,
        "changes_inside": bool(any(d > k.RATE_TOLERANCE for d in deviation)),
        "largest_sliding_deviation": float(np.max(np.abs(sliding / overall - 1))) if sliding.size else None,
        "row_period_rows_1_to_6000": rd.row_period(time),
    }


def rate_decision(rates):
    """If every fitting person's rate is within 2% of the fitting median, rows are used as
    they are; otherwise tape steps are divided by the person's own row period."""
    median = float(np.median(rates))
    within = bool(all(abs(r / median - 1) <= k.RATE_TOLERANCE for r in rates))
    return {"median": median, "every_rate_within_2_percent": within, "tape_steps_divided_by_row_period": not within}


def measured_seconds(median_rate):
    """The measured duration of N rows is N divided by the fitting median rate (the protocol's
    nominal durations are N / 100 s)."""
    return {str(n): n / median_rate for n in k.MEASURED_WINDOWS_ROWS}


# ---------------------------------------------------------------- item 3: noise and bands

def noise(series, ddof=0):
    """Standard deviation of row-to-row count differences over rows 1 to 6,000, divided by
    the square root of 2."""
    head = np.asarray(series[: k.NOISE_ROWS], dtype=np.float64)
    return float(np.std(np.diff(head), ddof=ddof) / math.sqrt(2))


def band(noise_median):
    """The band is the larger of 2 counts and 8 x n rounded up to a whole count."""
    return max(k.NOISE_BAND_FLOOR_COUNTS, math.ceil(k.NOISE_BAND_MULTIPLE * noise_median))


# ---------------------------------------------------------------- item 4: end row E

def last_mask_pressure_row(gauge_counts, chunk=4096):
    """L = the last row at which the median gauge pressure over the 500 rows ending there is
    above 2.0 cmH2O; None if there is no such row. Also returns the median at every row."""
    p = rd.pressure_cmh2o(gauge_counts)
    ends = np.arange(k.STEP_MEDIAN_ROWS - 1, p.size)
    med = np.full(p.size, np.nan)
    med[ends] = q.rolling_median(p, k.STEP_MEDIAN_ROWS, ends, chunk)
    above = np.flatnonzero(med > k.NO_MASK_PRESSURE_BELOW_CMH2O)
    return (int(above[-1]) + 1 if above.size else None), med


def end_row_z(marked, L, T):
    """Z = the first row of the last 'device not breathed through' run of the cut recording,
    if that run starts after L, otherwise T."""
    found = q.runs(marked)
    if found:
        first_row = found[-1][0] + 1
        if first_row > L:
            return first_row
    return T


def end_row_e(z_values):
    """E = the smallest Z over fitting people, rounded down to a thousand, and at most 100,000."""
    return min(k.E_CAP, (min(z_values) // k.E_ROUND_TO) * k.E_ROUND_TO)


# ---------------------------------------------------------------- item 5: sensor zero

def most_frequent_count(series):
    """The most frequent count in rows 1 to 6,000, and every count tied with it."""
    head = np.asarray(series[: k.NOISE_ROWS])
    if not np.array_equal(head, np.round(head)) or head.min() < 0:
        raise ValueError("counts are not whole numbers")
    tally = np.bincount(head.astype(np.int64))
    top = np.flatnonzero(tally == tally.max())
    return int(top[0]), [int(t) for t in top]


# ---------------------------------------------------------------- items 2, 6, 7: shares of issue rows

def share_of_issue_rows(removed, E):
    """Share of the issue rows 9,000 to E that a rule removes (removed counts existing rows)."""
    return float(np.count_nonzero(removed)) / q.issue_rows(E).size


# ---------------------------------------------------------------- item 8: target noise

def target_noise(F, marked, ddof=0):
    """Standard deviation of the raw 20-row mean flow over rows marked 'device not breathed
    through' anywhere in the cut recording (rows 20 and later, where the mean exists)."""
    total = np.concatenate([[0.0], np.cumsum(F)])
    rows = np.flatnonzero(marked)
    rows = rows[rows >= k.TARGET_ROWS - 1]
    if rows.size < 2:
        return None, int(np.count_nonzero(marked))
    mean20 = (total[rows + 1] - total[rows + 1 - k.TARGET_ROWS]) / k.TARGET_ROWS
    return float(np.std(mean20, ddof=ddof)), int(np.count_nonzero(marked))


# ---------------------------------------------------------------- item 9: steady flow by step

def steady_flow_by_step(F, a, b, median_gauge, keep=None):
    """For each pressure step (section 16's step of a row: the median gauge pressure over the
    500 rows ending at it, below 2.0 cmH2O 'no mask pressure', otherwise the nearest 0.5):
    the person's mean raw flow and each limb's mean pressure drop over the rows of that step.
    Rows 500 to T; `keep` optionally restricts the rows."""
    defined = ~np.isnan(median_gauge)
    if keep is not None:
        defined &= keep
    step = q.pressure_step(median_gauge)
    out = {}
    none = defined & (median_gauge < k.NO_MASK_PRESSURE_BELOW_CMH2O)
    groups = [("no mask pressure", none)]
    for value in np.unique(step[defined & ~np.isnan(step)]):
        groups.append((f"{value:.1f}", defined & (step == value)))
    for name, rows in groups:
        if rows.any():
            out[name] = {"rows": int(rows.sum()), "flow_L_per_s": float(F[rows].mean()),
                         "a_cmH2O": float(a[rows].mean()), "b_cmH2O": float(b[rows].mean())}
    return out


def median_by_step(per_person):
    """Median over people, for each step, of the person's mean flow and mean drops."""
    names = sorted({s for person in per_person.values() for s in person}, key=_step_key)
    table = {}
    for name in names:
        have = [person[name] for person in per_person.values() if name in person]
        table[name] = {
            "people": len(have),
            "flow_L_per_s": float(np.median([h["flow_L_per_s"] for h in have])),
            "a_cmH2O": float(np.median([h["a_cmH2O"] for h in have])),
            "b_cmH2O": float(np.median([h["b_cmH2O"] for h in have])),
        }
    return table


def _step_key(name):
    return -1.0 if name == "no mask pressure" else float(name)


# ---------------------------------------------------------------- item 10: shutter flag

def shutter_histogram(rises_by_person):
    """Histogram of candidate rises with bins of 0.25 cmH2O from 0 to 10, each person weighing
    equally (each person's candidates inside the range share a weight of one)."""
    edges = np.arange(0, k.SHUTTER_HISTOGRAM_TOP_CMH2O + k.SHUTTER_BIN_CMH2O / 2, k.SHUTTER_BIN_CMH2O)
    total = np.zeros(edges.size - 1)
    people = 0
    for rises in rises_by_person.values():
        inside = rises[(rises >= 0) & (rises <= k.SHUTTER_HISTOGRAM_TOP_CMH2O)]
        if inside.size:
            counts, _ = np.histogram(inside, bins=edges)
            total += counts / inside.size
            people += 1
    return edges, total, people


def shutter_threshold(edges, weights):
    """R is the middle of the widest run of empty bins that starts above 0.5 cmH2O and is at
    least 1 cmH2O wide. Runs are maximal runs of empty bins. Returns (R, uncertain, run, all
    qualifying runs); with no such run R = 1.0 cmH2O and the flag is uncertain."""
    empty = weights == 0
    qualifying = []
    for first, last in q.runs(empty):
        start, end = edges[first], edges[last + 1]
        if start > k.SHUTTER_RUN_STARTS_ABOVE_CMH2O and end - start >= k.SHUTTER_RUN_AT_LEAST_CMH2O - 1e-12:
            qualifying.append((float(start), float(end)))
    if not qualifying:
        return k.SHUTTER_DEFAULT_R_CMH2O, True, None, qualifying
    widest = max(end - start for start, end in qualifying)
    best = [run for run in qualifying if abs((run[1] - run[0]) - widest) < 1e-12]
    run = best[0]
    return (run[0] + run[1]) / 2, False, run, qualifying


# ---------------------------------------------------------------- item 11: movement flag

def movement_percentile(series_mm, rows):
    """The person's 99th percentile of the absolute change over 100 rows at the issue rows."""
    rows = np.asarray(rows)
    change = np.abs(series_mm[rows - 1] - series_mm[rows - 1 - k.MOVEMENT_CHANGE_ROWS])
    return float(np.percentile(change, k.MOVEMENT_PERCENTILE))
