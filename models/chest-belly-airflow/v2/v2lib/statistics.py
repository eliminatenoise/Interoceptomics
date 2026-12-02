"""The person-level statistics of protocol version 2 (PROTOCOL-V2.md sections 6 to 12).

NumPy and the standard library only. Every test and interval here is exact and deterministic;
no random number is drawn except by the fixed person bootstrap of the descriptive rows.
"""

import math

import numpy as np

from . import constants as k

# ------------------------------------------------------------------ Walsh averages, estimate


def walsh_averages(x):
    """The N = n(n+1)/2 averages (x_i + x_j) / 2 with i <= j, sorted ascending."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError("expected one value per person")
    i, j = np.triu_indices(x.size)
    return np.sort((x[i] + x[j]) / 2.0)


def hodges_lehmann(x):
    """The median of the Walsh averages; when N is even, the mean of the two middle values."""
    w = walsh_averages(x)
    n = w.size
    if n == 0:
        raise ValueError("no value")
    if n % 2:
        return float(w[n // 2])
    return float((w[n // 2 - 1] + w[n // 2]) / 2.0)


# ------------------------------------------------------------------ ranks and the exact null


def midranks(values):
    """Ranks 1..n of the values in ascending order; tied values share the mean of their ranks."""
    values = np.asarray(values, dtype=np.float64)
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(values.size, dtype=np.float64)
    s = values[order]
    start = 0
    while start < s.size:
        end = start
        while end + 1 < s.size and s[end + 1] == s[start]:
            end += 1
        ranks[order[start:end + 1]] = (start + end) / 2.0 + 1.0
        start = end + 1
    return ranks


def null_counts(scores):
    """Exact null distribution of the sum of the scores carried by the positive signs, every
    one of the 2^m sign patterns equally likely: counts[s] = number of patterns with sum s.
    scores are positive whole numbers. Enumerated by dynamic programming in int64."""
    scores = [int(s) for s in scores]
    if any(s < 1 for s in scores):
        raise ValueError("scores must be positive whole numbers")
    total = sum(scores)
    counts = np.zeros(total + 1, dtype=np.int64)
    counts[0] = 1
    for s in scores:
        counts[s:] = counts[s:] + counts[: total + 1 - s]
    return counts


_UNTIED = {}


def untied_counts(n):
    """null_counts(1, 2, ..., n), kept once per n."""
    if n not in _UNTIED:
        _UNTIED[n] = null_counts(range(1, n + 1))
    return _UNTIED[n]


def k_value(n, tail=k.INTERVAL_TAIL):
    """k of the interval: k - 1 is the largest c with P(W+ <= c) <= tail under the null without
    ties for n people. 0 if no c qualifies (the interval is then not defined). The comparison is
    made in whole numbers: cumulative count * 40 <= 2^n for tail = 0.025."""
    if n < 1:
        return 0
    cumulative = np.cumsum(untied_counts(n))
    denominator = round(1 / tail)
    if abs(denominator * tail - 1) > 1e-12:
        raise ValueError("tail must be 1 / a whole number")
    ok = [c for c in range(cumulative.size) if int(cumulative[c]) * denominator <= 2 ** n]
    return (ok[-1] + 1) if ok else 0


def signed_rank_test(x):
    """Two-sided exact signed-rank test of the values x (section 6, items 4 to 6).

    A value exactly 0 is dropped from the ranking and counted as not positive. |x| is ranked
    with mid-ranks; the null is enumerated over the doubled mid-ranks (whole numbers), so ties
    are handled exactly. p = min(1, 2 min(P(W+ <= w), P(W+ >= w))). No random numbers."""
    x = np.asarray(x, dtype=np.float64)
    nonzero = x[x != 0]
    m = int(nonzero.size)
    if m == 0:
        return {"p": 1.0, "w_plus": 0.0, "ranked": 0, "zeros": int(x.size), "ties": False}
    ranks = midranks(np.abs(nonzero))
    doubled = np.rint(2 * ranks).astype(np.int64)
    if not np.array_equal(doubled, 2 * ranks):
        raise AssertionError("mid-ranks are not halves")
    w2 = int(doubled[nonzero > 0].sum())
    counts = null_counts(doubled)
    below = int(counts[: w2 + 1].sum())          # patterns with doubled sum <= observed
    above = int(counts[w2:].sum())               # patterns with doubled sum >= observed
    p = min(1.0, 2 * min(below, above) / 2 ** m)
    return {"p": float(p), "w_plus": w2 / 2.0, "ranked": m, "zeros": int(x.size - m),
            "ties": bool(np.unique(np.abs(nonzero)).size < m)}


def walsh_interval(x, tail=k.INTERVAL_TAIL):
    """[w_(k), w_(N+1-k)] with k from the null without ties for n = len(x) (section 6, item 7).
    Returns (lower, upper, k); (None, None, 0) if k is 0."""
    w = walsh_averages(x)
    kk = k_value(int(np.asarray(x).size), tail)
    if kk < 1:
        return None, None, 0
    return float(w[kk - 1]), float(w[w.size - kk]), kk


def person_level(x):
    """Estimate, test and interval of one comparison, from its per-person values."""
    x = np.asarray(x, dtype=np.float64)
    if x.size == 0:
        return {"n": 0, "HL": None, "p": None, "lower": None, "upper": None, "k": 0, "positive": 0}
    test = signed_rank_test(x)
    lower, upper, kk = walsh_interval(x)
    return {"n": int(x.size), "HL": hodges_lehmann(x), "p": test["p"], "w_plus": test["w_plus"],
            "ranked": test["ranked"], "zeros": test["zeros"], "ties": test["ties"],
            "lower": lower, "upper": upper, "k": kk, "positive": int(np.count_nonzero(x > 0))}


def ratio_and_percent(log_value):
    """A log error ratio L = ln(E(R)/E(M)) as the ratio exp(-L) and the lower error 1 - exp(-L)."""
    if log_value is None:
        return None, None
    ratio = math.exp(-log_value)
    return ratio, 1.0 - ratio


# ------------------------------------------------------------------ Holm and labels


def holm(p_v1, p_v2):
    """The smaller p is doubled; the larger becomes the larger of itself and the doubled smaller;
    both are capped at 1. Returns (adjusted V1, adjusted V2)."""
    small, large = sorted([p_v1, p_v2])
    small_adj = min(1.0, 2 * small)
    large_adj = min(1.0, max(large, small_adj))
    return (small_adj, large_adj) if p_v1 <= p_v2 else (large_adj, small_adj)


def positive_needed(n):
    """People with a positive value that Supported needs: two thirds of the n assessable people,
    rounded up (version 1's count rule, kept by version 2): 22 of 32, 18 of 26."""
    return (2 * n + 2) // 3


def label(n, hl, p_adjusted, positive, lower, upper, threshold, floor=k.VERDICT_FLOOR, level=k.FAMILY_LEVEL):
    """The labels of section 9, tried in order. floor=None leaves the floor out (row J4)."""
    if floor is not None and n < floor:
        return "Not assessable"
    if hl >= threshold and p_adjusted < level and positive >= positive_needed(n):
        return "Supported"
    if hl <= -threshold and p_adjusted < level:
        return "Harmed"
    if lower is not None and upper is not None and lower > -threshold and upper < threshold:
        return "Practically no change"
    return "Inconclusive"


# ------------------------------------------------------------------ counts with exact intervals


def binomial_cdf(x, n, p):
    """P(X <= x) for X ~ Binomial(n, p)."""
    if x < 0:
        return 0.0
    if x >= n:
        return 1.0
    q = 1.0 - p
    return float(sum(math.comb(n, i) * p ** i * q ** (n - i) for i in range(x + 1)))


def _bisect(f, target, increasing, iterations=200):
    lo, hi = 0.0, 1.0
    for _ in range(iterations):
        mid = (lo + hi) / 2.0
        value = f(mid)
        if (value < target) == increasing:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def clopper_pearson(x, n, level=k.CLOPPER_PEARSON_LEVEL):
    """Exact (Clopper-Pearson) interval for x successes of n, by bisection on the binomial
    distribution. lower: P(X >= x | p) = (1 - level) / 2, 0 if x = 0; upper: P(X <= x | p) =
    (1 - level) / 2, 1 if x = n."""
    if not (0 <= x <= n) or n < 1:
        raise ValueError("need 0 <= x <= n and n >= 1")
    a = (1.0 - level) / 2.0
    lower = 0.0 if x == 0 else _bisect(lambda p: 1.0 - binomial_cdf(x - 1, n, p), a, increasing=True)
    upper = 1.0 if x == n else _bisect(lambda p: binomial_cdf(x, n, p), a, increasing=False)
    return lower, upper


def count_row(flags):
    """A count with its share and exact 95% interval."""
    flags = np.asarray(flags, dtype=bool)
    n, x = int(flags.size), int(flags.sum())
    if n == 0:
        return {"count": 0, "n": 0, "share": None, "interval": None}
    return {"count": x, "n": n, "share": x / n, "interval": list(clopper_pearson(x, n))}


# ------------------------------------------------------------------ descriptive statistics


def bootstrap_matrix(n, seed=k.BOOTSTRAP_SEED, resamples=k.BOOTSTRAP_RESAMPLES):
    """U = numpy.random.default_rng(20261128).random((10000, n))."""
    return np.random.default_rng(seed).random((resamples, n))


def bootstrap_interval(values_in_order, statistic, U=None):
    """Unstratified person bootstrap (section 11): resample b draws the people at positions
    floor(U[b, j] * n), j = 0..n-1, the people in version 1's order; the interval runs from the
    2.5th to the 97.5th percentile of the 10,000 values (numpy.percentile, default method).
    statistic maps an array (resamples, n) to (resamples,)."""
    x = np.asarray(values_in_order, dtype=np.float64)
    n = x.size
    if n == 0:
        return None, None
    U = bootstrap_matrix(n) if U is None else U
    if U.shape[1] != n:
        raise ValueError("the bootstrap matrix does not match the number of people")
    idx = np.floor(U * n).astype(np.int64)
    values = statistic(x[idx])
    return float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


def mean_rows(a):
    return np.mean(a, axis=-1)


def trimmed_mean(x, share=k.TRIM_SHARE):
    """Mean after dropping floor(share * n) values at each end."""
    x = np.sort(np.asarray(x, dtype=np.float64), axis=-1)
    n = x.shape[-1]
    g = int(math.floor(share * n))
    return np.mean(x[..., g:n - g], axis=-1)


def spearman(a, b):
    """Spearman's rho: Pearson's correlation of the mid-ranks."""
    ra, rb = midranks(a), midranks(b)
    if ra.size < 2 or np.std(ra) == 0 or np.std(rb) == 0:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


def without_extremes(x, which):
    """x without its two largest ('largest') or two smallest ('smallest') values, in the order
    given. Ties at the cut are broken by position, the later one leaving first for 'largest'."""
    x = np.asarray(x, dtype=np.float64)
    order = np.argsort(x, kind="mergesort")
    drop = order[-2:] if which == "largest" else order[:2]
    keep = np.ones(x.size, dtype=bool)
    keep[drop] = False
    return x[keep]
