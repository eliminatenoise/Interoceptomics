"""Scoring, statistics and verdicts (PROTOCOL.md sections 15 and 16; PROTOCOL.json scoring, labels).

All arithmetic is in 64-bit floating point.
"""

import math

import numpy as np

from . import constants as k


def person_error(prediction, target):
    """E(a, p): mean absolute error over the person's common rows, in L/s."""
    return float(np.mean(np.abs(np.asarray(prediction, dtype=np.float64) - np.asarray(target, dtype=np.float64))))


def effect(error_a, error_b):
    """d(p) = 1 - E(a, p) / E(b, p)."""
    return 1.0 - error_a / error_b


def order_people(allocation, cell_of, subjects):
    """Cells in the order ALLOCATION.json lists them; inside a cell, ascending subject number.
    Returns a list of (cell, [subjects])."""
    wanted = set(subjects)
    order = []
    for entry in allocation["cells"]:
        members = sorted(s for s in wanted if cell_of[s] == entry["cell"])
        order.append((entry["cell"], members))
    if sum(len(m) for _, m in order) != len(wanted):
        raise ValueError("a person's cell is not among the cells of ALLOCATION.json")
    return order


def bootstrap_matrix():
    return np.random.default_rng(k.BOOTSTRAP_SEED).random(k.BOOTSTRAP_SHAPE)


def bootstrap_interval(d_by_cell, U=None):
    """Paired bootstrap inside the eight cells. d_by_cell: list of 8 arrays (assessable people
    of each cell, in the order of order_people). In resample b, cell c with m assessable people
    draws positions floor(U[b, c, j] * m) for j = 0 .. m-1; the statistic is the mean over all
    people drawn. Returns (2.5th percentile, 97.5th percentile, the 10,000 values)."""
    U = bootstrap_matrix() if U is None else U
    if len(d_by_cell) != U.shape[1]:
        raise ValueError("expected one array per cell")
    total = np.zeros(U.shape[0])
    drawn = 0
    for c, d in enumerate(d_by_cell):
        d = np.asarray(d, dtype=np.float64)
        m = d.size
        if m == 0:
            continue                      # a cell with no assessable person adds nothing
        if m > U.shape[2]:
            raise ValueError("more people in a cell than the bootstrap matrix holds")
        positions = np.floor(U[:, c, :m] * m).astype(np.int64)
        total += d[positions].sum(axis=1)
        drawn += m
    values = total / drawn
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5)), values


def sign_flip_matrix():
    return np.random.default_rng(k.SIGN_FLIP_SEED).integers(0, 2, size=(k.SIGN_FLIPS, k.TEST_PEOPLE)) * 2 - 1


def sign_flip_p(d_in_order, S=None):
    """Two-sided sign-flip test. d_in_order: one value per test person in the order of
    order_people, None for a person who is not assessable (that column of S is dropped).
    p = (1 + number of rows of S with |mean(S d)| >= |mean(d)|) / 100,001."""
    S = sign_flip_matrix() if S is None else S
    keep = [i for i, d in enumerate(d_in_order) if d is not None]
    d = np.array([d_in_order[i] for i in keep], dtype=np.float64)
    flipped = np.abs((S[:, keep] * d[None, :]).mean(axis=1))
    observed = abs(d.mean())
    return (1 + int(np.count_nonzero(flipped >= observed))) / (S.shape[0] + 1)


def holm(p_v1, p_v2):
    """The smaller p is doubled; the larger becomes the larger of itself and the doubled smaller;
    both are capped at 1."""
    small, large = sorted([p_v1, p_v2])
    small_adj = min(1.0, 2 * small)
    large_adj = min(1.0, max(large, small_adj))
    return (small_adj, large_adj) if p_v1 <= p_v2 else (large_adj, small_adj)


def positive_needed(n):
    """22 of 32; with fewer assessable people, two thirds of them, rounded up."""
    return math.ceil(2 * n / 3)


def label(mean_d, p_adjusted, n_positive, n_assessable, lower, upper, threshold):
    """The labels of section 15, tried in order."""
    if n_assessable < k.VERDICT_NEEDS_TEST_PEOPLE:
        return "not assessable"
    if mean_d >= threshold and p_adjusted < k.FAMILY_LEVEL and n_positive >= positive_needed(n_assessable):
        return "Supported"
    if mean_d <= -threshold and p_adjusted < k.FAMILY_LEVEL:
        return "Harmed"
    if lower > -threshold and upper < threshold:
        return "Practically no change"
    return "Inconclusive"


def gap_share(error_r1, error_mstar, error_u1):
    """(E(R1) - E(M*)) / (E(R1) - E(U1)) from the mean errors over people; None ('not defined')
    if U1 is not better than R1."""
    if not error_u1 < error_r1:
        return None
    return (error_r1 - error_mstar) / (error_r1 - error_u1)


def step_of_issue_rows(person, rows=None):
    """The step of each issue row: median gauge pressure over the 500 rows ending at it; NaN for
    'no mask pressure' (below 2.0 cmH2O), otherwise the nearest 0.5 cmH2O."""
    from . import quality as q
    rows = person.common_rows if rows is None else rows
    median = q.rolling_median(person.extra["P"], k.STEP_MEDIAN_ROWS, np.asarray(rows) - 1)
    return q.pressure_step(median)


def errors_inside_outside(prediction, target, flag):
    prediction, target, flag = map(np.asarray, (prediction, target, flag))
    out = {}
    for name, rows in (("inside", flag), ("outside", ~flag)):
        out[name] = person_error(prediction[rows], target[rows]) if rows.any() else None
    return out
