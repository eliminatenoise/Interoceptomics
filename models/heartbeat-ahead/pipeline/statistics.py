"""Person-level statistics (PROTOCOL.md sections 15 to 18). NumPy and the standard library only.

Every test and interval is exact and deterministic: the Hodges-Lehmann estimate, the exact
signed-rank test with mid-ranks enumerated by dynamic programming, and Walsh intervals."""

import math

import numpy as np

from . import constants as k


def walsh_averages(x):
    x = np.asarray(x, dtype=np.float64)
    i, j = np.triu_indices(x.size)
    return np.sort((x[i] + x[j]) / 2.0)


def hodges_lehmann(x):
    w = walsh_averages(x)
    if w.size == 0:
        raise ValueError("no value")
    n = w.size
    return float(w[n // 2]) if n % 2 else float((w[n // 2 - 1] + w[n // 2]) / 2.0)


def midranks(values):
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
    """counts[s] = number of the 2^m sign patterns whose positive scores sum to s (int64)."""
    scores = [int(s) for s in scores]
    if any(s < 1 for s in scores):
        raise ValueError("scores must be positive whole numbers")
    total = sum(scores)
    counts = np.zeros(total + 1, dtype=np.int64)
    counts[0] = 1
    for s in scores:
        counts[s:] = counts[s:] + counts[:total + 1 - s]
    return counts


_UNTIED = {}


def untied_counts(n):
    if n not in _UNTIED:
        _UNTIED[n] = null_counts(range(1, n + 1))
    return _UNTIED[n]


def k_value(n, tail=k.INTERVAL_TAIL):
    """k - 1 is the largest c with P(W+ <= c) <= tail under the untied null for n people."""
    if n < 1:
        return 0
    cumulative = np.cumsum(untied_counts(n))
    denominator = round(1 / tail)
    if abs(denominator * tail - 1) > 1e-12:
        raise ValueError("tail must be 1 / a whole number")
    ok = [c for c in range(cumulative.size) if int(cumulative[c]) * denominator <= 2 ** n]
    return (ok[-1] + 1) if ok else 0


def signed_rank_test(x):
    """Two-sided exact signed-rank test; zeros dropped and counted as not positive; mid-ranks."""
    x = np.asarray(x, dtype=np.float64)
    nonzero = x[x != 0]
    m = int(nonzero.size)
    if m == 0:
        return {"p": 1.0, "w_plus": 0.0, "ranked": 0, "zeros": int(x.size)}
    doubled = np.rint(2 * midranks(np.abs(nonzero))).astype(np.int64)
    w2 = int(doubled[nonzero > 0].sum())
    counts = null_counts(doubled)
    below, above = int(counts[:w2 + 1].sum()), int(counts[w2:].sum())
    return {"p": float(min(1.0, 2 * min(below, above) / 2 ** m)), "w_plus": w2 / 2.0, "ranked": m,
            "zeros": int(x.size - m)}


def walsh_interval(x, tail=k.INTERVAL_TAIL):
    w = walsh_averages(x)
    kk = k_value(int(np.asarray(x).size), tail)
    if kk < 1:
        return None, None, 0
    return float(w[kk - 1]), float(w[w.size - kk]), kk


def comparison(x, tail=k.INTERVAL_TAIL):
    """HL, exact p, Walsh interval and the count of positive values of one comparison."""
    x = np.asarray(x, dtype=np.float64)
    if x.size == 0:
        return {"n": 0, "HL": None, "p": None, "lower": None, "upper": None, "k": 0, "positive": 0}
    t = signed_rank_test(x)
    lo, hi, kk = walsh_interval(x, tail)
    return {"n": int(x.size), "HL": hodges_lehmann(x), "p": t["p"], "w_plus": t["w_plus"], "zeros": t["zeros"],
            "lower": lo, "upper": hi, "k": kk, "positive": int(np.count_nonzero(x > 0))}


def positive_needed(n):
    """Two thirds of n, rounded up (L3)."""
    return (2 * n + 2) // 3


def passes(c, threshold, level):
    return (c["n"] > 0 and c["HL"] >= threshold and c["p"] < level and c["positive"] >= positive_needed(c["n"]))


def holm(p1, p2):
    small, large = sorted([p1, p2])
    small_adj = min(1.0, 2 * small)
    large_adj = min(1.0, max(large, small_adj))
    return (small_adj, large_adj) if p1 <= p2 else (large_adj, small_adj)


def verdict_label(n, floor, ref, twin_d, twin_s, adjusted_p, level, sensitivity_ok, comparison_level=0.05):
    """Labels of section 15 in order. ref, twin_d, twin_s are comparison() results on the same people.
    adjusted_p is the verdict's p after the correction across verdicts (Holm, or Bonferroni for S1).
    sensitivity_ok is None for P1 and a bool for P2 and S1. Returns (label, failed conditions)."""
    if n < floor:
        return "Not assessable", []
    ok_ref = passes(ref, k.T_REF, comparison_level)
    ok_d = passes(twin_d, k.T_TWIN, comparison_level)
    ok_s = passes(twin_s, k.T_TWIN, comparison_level)
    if ok_ref and ok_d and ok_s and adjusted_p < level:
        return "Supported", []
    if ref["upper"] is not None and ref["upper"] < k.T_REF and sensitivity_ok is not False:
        return "Bounded no", []
    failed = []
    if not ok_ref:
        failed.append("reference")
    if not ok_d:
        failed.append("delayed twin")
    if not ok_s:
        failed.append("swapped twin")
    if ok_ref and ok_d and ok_s:
        failed.append("correction")
    if ref["upper"] is not None and ref["upper"] < k.T_REF and sensitivity_ok is False:
        failed.append("sensitivity")
    return "Not supported", failed


def binomial_cdf(x, n, p):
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
        if (f(mid) < target) == increasing:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def clopper_pearson(x, n, level=k.CLOPPER_PEARSON_LEVEL):
    if not (0 <= x <= n) or n < 1:
        raise ValueError("need 0 <= x <= n and n >= 1")
    a = (1.0 - level) / 2.0
    lower = 0.0 if x == 0 else _bisect(lambda p: 1.0 - binomial_cdf(x - 1, n, p), a, increasing=True)
    upper = 1.0 if x == n else _bisect(lambda p: binomial_cdf(x, n, p), a, increasing=False)
    return lower, upper


def count_row(flags):
    flags = np.asarray(flags, dtype=bool)
    n, x = int(flags.size), int(flags.sum())
    if n == 0:
        return {"count": 0, "n": 0, "share": None, "interval": None}
    return {"count": x, "n": n, "share": x / n, "interval": list(clopper_pearson(x, n))}


def binomial_tail_below(floor, n, share):
    """P(X < floor) for X ~ Binomial(n, share)."""
    return binomial_cdf(floor - 1, n, share)


def design_bootstrap(d_by_experiment, seed=k.BOOTSTRAP_SEED, resamples=k.BOOTSTRAP_RESAMPLES):
    """The design's statistic (section 18, item 7): the mean of d over people, with a paired bootstrap
    that resamples people within experiment. d_by_experiment: [values of experiment 4 in subject order,
    values of experiment 5 in subject order]. U = default_rng(20261205).random((10000, 30))."""
    parts = [np.asarray(v, dtype=np.float64) for v in d_by_experiment]
    total = sum(p.size for p in parts)
    if total == 0:
        return None, None, None
    U = np.random.default_rng(seed).random((resamples, max(30, total)))
    draws, col = [], 0
    for p in parts:
        if p.size:
            idx = np.floor(U[:, col:col + p.size] * p.size).astype(np.int64)
            draws.append(p[idx])
        col += p.size
    values = np.concatenate(draws, axis=1).mean(axis=1)
    mean = float(np.concatenate(parts).mean())
    return mean, float(np.percentile(values, 2.5)), float(np.percentile(values, 97.5))


def trimmed_mean(x, share=k.TRIM_SHARE):
    x = np.sort(np.asarray(x, dtype=np.float64))
    g = int(math.floor(share * x.size))
    return float(np.mean(x[g:x.size - g]))


def without_extremes(x, which):
    x = np.asarray(x, dtype=np.float64)
    order = np.argsort(x, kind="mergesort")
    drop = order[-2:] if which == "largest" else order[:2]
    keep = np.ones(x.size, dtype=bool)
    keep[drop] = False
    return x[keep]
