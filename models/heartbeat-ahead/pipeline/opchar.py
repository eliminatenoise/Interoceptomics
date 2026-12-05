"""Operating characteristics recorded at the freeze (PROTOCOL.md section 14). Not gates.

From the development people's fold values of a verdict's comparisons, one vector per person (reference,
delayed twin, swapped twin; reference and delayed twin only when C-length drops the swapped twins):
n ~ Binomial(30, the verdict's C-mask share), a draw below 24 counting as Not assessable; n people
drawn with replacement; a normal jitter of SD 1e-9 that only breaks ties; the reference component
moved so that its pseudo-median is delta, the twin components left as they are; the labels of
section 15 with the verdict alone at level 0.05, and Holm's worst case (level 0.025) reported apart;
20,000 replicates per point, default_rng([20261205, verdict, point])."""

import numpy as np

from . import constants as k
from .statistics import hodges_lehmann, k_value, positive_needed, untied_counts


def _batch_stats(L, tail=k.INTERVAL_TAIL):
    """HL, exact two-sided p (untied null), positives and Walsh interval for each row of L (r, n)."""
    r, n = L.shape
    i, j = np.triu_indices(n)
    walsh = np.sort((L[:, i] + L[:, j]) / 2.0, axis=1)
    N = walsh.shape[1]
    hl = walsh[:, N // 2] if N % 2 else (walsh[:, N // 2 - 1] + walsh[:, N // 2]) / 2.0
    ranks = np.argsort(np.argsort(np.abs(L), axis=1), axis=1) + 1
    w = np.where(L > 0, ranks, 0).sum(axis=1)
    cum = np.cumsum(untied_counts(n)).astype(np.float64)
    total = 2.0 ** n
    below = cum[w] / total
    above = 1.0 - np.where(w > 0, cum[np.maximum(w - 1, 0)], 0.0) / total
    p = np.minimum(1.0, 2 * np.minimum(below, above))
    kk = k_value(n, tail)
    lo = walsh[:, kk - 1] if kk else np.full(r, -np.inf)
    hi = walsh[:, N - kk] if kk else np.full(r, np.inf)
    return hl, p, (L > 0).sum(axis=1), lo, hi


def simulate(vectors, share, delta, seed_key, replicates=k.OPCHAR_REPLICATES):
    """vectors: (people, c) fold values: reference, delayed twin and, when it stands, swapped twin (c = 3 or 2).
    delta None = unshifted."""
    rng = np.random.default_rng([k.OPCHAR_SEED, *seed_key])
    V = np.asarray(vectors, dtype=np.float64).copy()
    c_n = V.shape[1]
    if c_n not in (2, 3):
        raise ValueError("a verdict has a reference and one or two twin comparisons")
    if delta is not None:
        V[:, 0] += delta - hodges_lehmann(V[:, 0])
    ns = rng.binomial(k.OPCHAR_TEST_PEOPLE, share, size=replicates)
    supported = supported_holm = bounded = 0
    half_widths = []
    for n in np.unique(ns):
        reps = int(np.sum(ns == n))
        if n < k.VERDICT_FLOOR:
            continue
        pick = rng.integers(0, V.shape[0], size=(reps, n))
        draw = V[pick] + rng.normal(0.0, 1e-9, size=(reps, n, c_n))
        stats = [_batch_stats(draw[:, :, c]) for c in range(c_n)]
        need = positive_needed(int(n))
        ok = []
        for c, threshold in zip(range(c_n), (k.T_REF, k.T_TWIN, k.T_TWIN)):
            hl, p, pos, lo, hi = stats[c]
            ok.append((hl >= threshold) & (p < 0.05) & (pos >= need))
        allpass = np.logical_and.reduce(ok)
        pmax = np.max([st[1] for st in stats], axis=0)
        supported += int(np.sum(allpass & (pmax < 0.05)))
        supported_holm += int(np.sum(allpass & (pmax < 0.025)))
        bounded += int(np.sum(~(allpass & (pmax < 0.05)) & (stats[0][4] < k.T_REF)))
        half_widths += list((stats[0][4] - stats[0][3]) / 2.0)
    return {"P_supported": supported / replicates, "P_supported_holm_worst": supported_holm / replicates,
            "P_bounded_no": bounded / replicates,
            "median_half_width": float(np.median(half_widths)) if half_widths else None}


def operating_characteristics(vectors, share, verdict_index):
    V = np.asarray(vectors, dtype=np.float64)
    out = {"pseudo_medians": [hodges_lehmann(V[:, c]) for c in range(V.shape[1])], "share": share,
           "components": ["reference", "delayed twin", "swapped twin"][:V.shape[1]]}
    out["at_fold_values"] = simulate(V, share, None, (verdict_index, 0))
    out["at_T_ref"] = simulate(V, share, k.T_REF, (verdict_index, 1))
    out["at_zero"] = simulate(V, share, 0.0, (verdict_index, 2))
    lo, hi = 0.0, 0.3
    top = simulate(V, share, hi, (verdict_index, 3))
    if top["P_supported"] < 0.8:
        out["delta_80"] = None
    else:
        for step in range(12):
            mid = (lo + hi) / 2.0
            if simulate(V, share, mid, (verdict_index, 4 + step))["P_supported"] >= 0.8:
                hi = mid
            else:
                lo = mid
        out["delta_80"] = hi
    hw = out["at_fold_values"]["median_half_width"]
    out["cannot_separate_threshold"] = hw is not None and hw > k.T_REF
    return out
