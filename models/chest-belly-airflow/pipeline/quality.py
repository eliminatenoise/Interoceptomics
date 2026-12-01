"""Quality rules (PROTOCOL.md section 10; PROTOCOL.json quality_rules).

The rules read counts and time stamps only. None reads a model output, and no rule that makes
the target invalid reads a tape. Common-row rules 3 and 4 read the tapes alone.
"""

import numpy as np

from . import constants as k


def sliding_max(x, width):
    """out[s] = max(x[s : s + width]) for s = 0 .. n - width (exact; van Herk / Gil-Werman).

    Each output uses only the elements inside its own window, so the result at a window does
    not depend on any element after it.
    """
    return _sliding(np.asarray(x), width, np.maximum, -np.inf)


def sliding_min(x, width):
    """out[s] = min(x[s : s + width]) for s = 0 .. n - width."""
    return _sliding(np.asarray(x), width, np.minimum, np.inf)


def _sliding(x, width, op, fill):
    n = x.size
    if width < 1 or n < width:
        return np.empty(0, dtype=np.float64)
    blocks = -(-n // width)
    padded = np.full(blocks * width, fill, dtype=np.float64)
    padded[:n] = x
    grid = padded.reshape(blocks, width)
    prefix = op.accumulate(grid, axis=1).reshape(-1)
    suffix = op.accumulate(grid[:, ::-1], axis=1)[:, ::-1].reshape(-1)
    starts = np.arange(n - width + 1)
    return op(suffix[starts], prefix[starts + width - 1])


def window_counts(flags, width):
    """Number of True flags in each window of `width` consecutive elements (window ending at
    each element; NaN-free integer array, -1 where the window would start before element 0)."""
    flags = np.asarray(flags, dtype=np.int64)
    total = np.concatenate([[0], np.cumsum(flags)])
    out = np.full(flags.size, -1, dtype=np.int64)
    end = np.arange(width - 1, flags.size)
    out[end] = total[end + 1] - total[end + 1 - width]
    return out


def gaps(time, g_seconds):
    """gap[j] is True if a split lies between rows j and j + 1 (elements j - 1 and j): the time
    stamps differ by more than G or go backwards. gap[0] is False."""
    time = np.asarray(time, dtype=np.float64)
    gap = np.zeros(time.size, dtype=bool)
    step = np.diff(time)
    gap[1:] = (step > g_seconds) | (step < 0)
    return gap


def splits_in_window(gap, end_index, rows):
    """Number of splits inside the window of `rows` rows ending at element end_index (the splits
    between consecutive rows of the window)."""
    total = np.concatenate([[0], np.cumsum(gap.astype(np.int64))])
    end_index = np.asarray(end_index)
    start = end_index - rows + 1
    return total[end_index + 1] - total[start + 1]


def at_rail(gauge, inspiratory, expiratory):
    """A row is at a rail if any of its three pressure counts is at or below 1,638 or at or
    above 14,746."""
    out = np.zeros(np.asarray(gauge).size, dtype=bool)
    for series in (gauge, inspiratory, expiratory):
        series = np.asarray(series)
        out |= (series <= k.RAIL_LOW_COUNT) | (series >= k.RAIL_HIGH_COUNT)
    return out


def not_breathed_through(gauge, inspiratory, expiratory, bands, gap):
    """'Device not breathed through' (section 10; S1 item 3).

    A row is marked if it lies in a window of 1,501 consecutive rows in which each series'
    highest minus lowest count is within its band (at most the band). No window may span a
    split. bands = (gauge, inspiratory, expiratory) in counts.
    """
    n = np.asarray(gauge).size
    w = k.DNBT_WINDOW_ROWS
    if n < w:
        return np.zeros(n, dtype=bool)
    ok = np.ones(n - w + 1, dtype=bool)
    for series, band in zip((gauge, inspiratory, expiratory), bands):
        series = np.asarray(series, dtype=np.float64)
        ok &= (sliding_max(series, w) - sliding_min(series, w)) <= band
    start = np.arange(n - w + 1)
    ok &= splits_in_window(gap, start + w - 1, w) == 0
    cover = np.zeros(n + 1, dtype=np.int64)
    np.add.at(cover, start[ok], 1)
    np.add.at(cover, start[ok] + w, -1)
    return np.cumsum(cover[:n]) > 0


def runs(mask):
    """(first element, last element) of each run of consecutive True values."""
    mask = np.asarray(mask, dtype=bool)
    edges = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.flatnonzero(edges == 1).tolist(), (np.flatnonzero(edges == -1) - 1).tolist()))


def tape_faults(chest_mm, belly_mm):
    """A row at which either tape changes by more than 1 mm from the row before."""
    fault = np.zeros(np.asarray(chest_mm).size, dtype=bool)
    fault[1:] = (np.abs(np.diff(chest_mm)) > k.TAPE_JUMP_MM) | (np.abs(np.diff(belly_mm)) > k.TAPE_JUMP_MM)
    return fault


def fault_zone(fault):
    """Each fault row and the next 100 rows."""
    n = fault.size
    cover = np.zeros(n + 1, dtype=np.int64)
    rows = np.flatnonzero(fault)
    np.add.at(cover, rows, 1)
    np.add.at(cover, np.minimum(rows + k.FAULT_ZONE_ROWS_AFTER + 1, n), -1)
    return np.cumsum(cover[:n]) > 0


def issue_rows(E):
    """Issue rows 9,000, 9,004, ... up to E (row numbers, from 1)."""
    return np.arange(k.FIRST_ISSUE_ROW, E + 1, k.STEP_ROWS)


def tape_range_ok(chest_mm, belly_mm, rows, smallest_mm):
    """Common-row rule 4: each tape's highest minus lowest length is at least smallest_mm over
    rows i-2,999 to i and over rows i-3,399 to i-400."""
    rows = np.asarray(rows)
    ok = np.ones(rows.size, dtype=bool)
    w = k.LEVEL_ROWS
    for series in (chest_mm, belly_mm):
        span = sliding_max(series, w) - sliding_min(series, w)   # span[s] covers elements s .. s+w-1
        for end_row in (rows, rows - k.STALE_ROWS):
            start = end_row - w                                  # element index of row end_row - w + 1
            ok &= span[start] >= smallest_mm
    return ok


def common_rows(T, rows, target_valid, gap, zone, chest_mm, belly_mm, smallest_mm):
    """The four common-row rules (section 10) at the given issue rows (all at most T).

    Returns a dict of boolean arrays: 'rule1' .. 'rule4', 'split' (the split part of rule 2),
    'valid3000' (the count part of rule 2) and 'common'.
    """
    rows = np.asarray(rows)
    if rows.size and rows.max() > T:
        raise ValueError("issue rows beyond the last row")
    end = rows - 1
    valid20 = window_counts(target_valid, k.TARGET_ROWS)[end] == k.TARGET_ROWS
    valid6000 = window_counts(target_valid, k.RUNNING_MEAN_ROWS)[end]
    no_split = splits_in_window(gap, end, k.RUNNING_MEAN_ROWS) == 0
    rule2_count = valid6000 >= k.MIN_TARGET_VALID_IN_RUNNING_MEAN
    rule3 = window_counts(zone, k.LOOKBACK_ROWS)[end] == 0
    rule4 = tape_range_ok(chest_mm, belly_mm, rows, smallest_mm)
    rule2 = no_split & rule2_count
    return {
        "rule1": valid20,
        "rule2": rule2,
        "split": no_split,
        "valid3000": rule2_count,
        "rule3": rule3,
        "rule4": rule4,
        "common": valid20 & rule2 & rule3 & rule4,
    }


def rolling_median(x, width, end_index, chunk=4096):
    """Median of the `width` elements ending at each element in end_index (each at least
    width - 1), computed exactly in chunks."""
    x = np.asarray(x, dtype=np.float64)
    end_index = np.asarray(end_index)
    out = np.empty(end_index.size, dtype=np.float64)
    view = np.lib.stride_tricks.sliding_window_view(x, width)
    for start in range(0, end_index.size, chunk):
        part = end_index[start:start + chunk]
        out[start:start + chunk] = np.median(view[part - width + 1], axis=1)
    return out


def pressure_step(median_cmh2o):
    """Step of a row from the median gauge pressure over the 500 rows ending at it: below
    2.0 cmH2O is 'no mask pressure' (returned as NaN), otherwise the nearest 0.5 cmH2O."""
    median_cmh2o = np.asarray(median_cmh2o, dtype=np.float64)
    step = np.round(median_cmh2o / k.STEP_ROUNDING_CMH2O) * k.STEP_ROUNDING_CMH2O
    return np.where(median_cmh2o < k.NO_MASK_PRESSURE_BELOW_CMH2O, np.nan, step)


def shutter_candidates(F, P):
    """Rows r (elements) with F(r-10) at or below -0.3 L/s and F(r) within 0.1115 L/s of zero;
    returns (elements, rise P(r) - P(r-10))."""
    lag = k.SHUTTER_LOOKBACK_ROWS
    r = np.arange(lag, F.size)
    hit = (F[r - lag] <= k.SHUTTER_FLOW_BEFORE_L_PER_S) & (np.abs(F[r]) <= k.SHUTTER_FLOW_NEAR_ZERO_L_PER_S)
    r = r[hit]
    return r, P[r] - P[r - lag]


def shutter_flag(n, candidate_elements, rises, R):
    """A closure starts at a candidate row whose rise is at or above R; the flag covers that
    row and the next 100 rows."""
    start = candidate_elements[rises >= R]
    cover = np.zeros(n + 1, dtype=np.int64)
    np.add.at(cover, start, 1)
    np.add.at(cover, np.minimum(start + k.SHUTTER_FLAG_ROWS_AFTER + 1, n), -1)
    return np.cumsum(cover[:n]) > 0


def movement_flag(chest_mm, belly_mm, rows, thresholds):
    """At each issue row: flagged if either tape's absolute change over 100 rows exceeded its
    threshold at any issue row in the last 500 rows (issue rows i-496 .. i, every 4 rows)."""
    rows = np.asarray(rows)
    exceeded = np.zeros(rows.size, dtype=bool)
    for series, limit in zip((chest_mm, belly_mm), thresholds):
        change = np.abs(series[rows - 1] - series[rows - 1 - k.MOVEMENT_CHANGE_ROWS])
        exceeded |= change > limit
    # issue rows are 4 apart; the last 500 rows hold the issue row and the 124 before it
    width = k.MOVEMENT_FLAG_ROWS // k.STEP_ROWS
    counts = np.concatenate([[0], np.cumsum(exceeded.astype(np.int64))])
    idx = np.arange(rows.size)
    lo = np.maximum(idx - width + 1, 0)
    return (counts[idx + 1] - counts[lo]) > 0
