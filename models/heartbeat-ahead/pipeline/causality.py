"""The causality test (PROTOCOL.md section 14, gate 2; repeated at S3 before any error).

For up to 200 drawn issue rows per person, every sample after t - g of every stream of the person's
recording and of the partner's recording is (a) replaced by noise and (b) cut off. Every input of
every block (present, delayed, shuffled, partner's) must stay within 1e-9 in its own units, and every
forecast of every arm within 1e-6 ms. People are tested side by side in up to eight processes (fork),
each single-threaded; a person's record does not depend on the number of processes."""

import copy
import multiprocessing as mp

import numpy as np

from . import constants as k
from .blocks import block_B, block_E, block_H, read_end, sequence
from .rows import Prepared


def perturbed(rec, end, how, seed_key):
    """A copy of the recording with samples after index `end` replaced by noise ('noise') or removed ('cut')."""
    out = copy.copy(rec)
    if how == "cut":
        n = end + 1
        out.n = n
        out.ecg, out.pupil, out.head = rec.ecg[:n].copy(), rec.pupil[:n].copy(), rec.head[:n].copy()
        out.belt = rec.belt[:n].copy() if rec.belt is not None else None
        return out
    rng = np.random.default_rng([k.CAUSALITY_SEED, *seed_key])
    after = slice(end + 1, rec.n)
    m = rec.n - end - 1

    def noise(x):
        head = x[:k.SCALING_SAMPLES]
        head = head[np.isfinite(head)]
        mu, sd = (float(head.mean()), float(head.std())) if head.size else (0.0, 1.0)
        return rng.normal(mu, sd if sd > 0 else 1.0, m)

    out.ecg = rec.ecg.copy()
    out.ecg[after] = noise(rec.ecg)
    if rec.belt is not None:
        out.belt = rec.belt.copy()
        out.belt[after] = noise(rec.belt)
    out.pupil = rec.pupil.copy()
    out.pupil[after] = noise(rec.pupil)
    out.head = rec.head.copy()
    for a in range(3):
        out.head[after, a] = noise(rec.head[:, a])
    return out


def inputs_at(prep, partner_prep, t, V, g, eye_parts, with_series):
    """Every block of one row computed directly from the streams (no stored rows)."""
    st = prep.streams
    H, _, last = block_H(st, np.array([t]), g)
    ends = {"now": read_end(np.array([t]), g), "del": read_end(np.array([t - k.DELAY]), g),
            "shuf": read_end(np.array([t - k.DELAY - V]), g)}
    out = {"H": H[0]}
    for variant, end in ends.items():
        if st.belt is not None:
            out[f"B.{variant}"] = block_B(prep.cu, end)[0][0]
        if eye_parts:
            out[f"E.{variant}"] = block_E(prep.cu, end, eye_parts)[0][0]
        if with_series:
            if st.belt is not None:
                out[f"SB.{variant}"] = sequence(prep.cu, end, True, ())[0]
            if eye_parts:
                out[f"SE.{variant}"] = sequence(prep.cu, end, False, eye_parts)[0]
    if partner_prep is not None:
        end = np.minimum(ends["now"], partner_prep.rec.n - 1)
        if partner_prep.streams.belt is not None and st.belt is not None:
            out["B.part"] = block_B(partner_prep.cu, end)[0][0]
        if eye_parts:
            out["E.part"] = block_E(partner_prep.cu, end, eye_parts)[0][0]
        if with_series:
            if partner_prep.streams.belt is not None and st.belt is not None:
                out["SB.part"] = sequence(partner_prep.cu, end, True, ())[0]
            if eye_parts:
                out["SE.part"] = sequence(partner_prep.cu, end, False, eye_parts)[0]
    return out


def draw_rows(person, rows_in_order):
    """Up to 200 rows: default_rng([20261206, experiment, subject]).choice(len, size, replace=False)."""
    rng = np.random.default_rng([k.CAUSALITY_SEED, person[0], person[1]])
    size = min(k.CAUSALITY_ROWS, len(rows_in_order))
    if size == 0:
        return []
    pick = rng.choice(len(rows_in_order), size=size, replace=False)
    return [rows_in_order[i] for i in pick]


def test_person(group, person, numbers, forecast_fn, with_series):
    """Run the test for one person of a group. forecast_fn(inputs dict, key, j) -> {fit: forecast ms} for
    one row (it may use H, B.*, E.*, SB.*, SE.*). Returns a record with the largest differences."""
    rows = []
    for key in sorted(kk for kk in group.rows if kk[:2] == person):
        union = np.zeros(group.rows[key].t.size, dtype=bool)
        for m in group.masks[key].values():
            union |= m
        rows += [(key, int(j)) for j in np.flatnonzero(union)]
    drawn = draw_rows(person, rows)
    worst_input, worst_forecast, failures = 0.0, 0.0, []
    for key, j in drawn:
        rr, prep = group.rows[key], group.preps[key]
        partner = group.preps.get(rr.partner) if rr.partner else None
        t, V = float(rr.t[j]), float(rr.V[j])
        base = inputs_at(prep, partner, t, V, group.g, group.eye_parts, with_series)
        stored = {"H": rr.H[j]}
        for variant in ("now", "del", "shuf", "part"):
            if variant in rr.B:
                stored[f"B.{variant}"] = rr.B[variant][0][j]
            if variant in rr.E:
                stored[f"E.{variant}"] = rr.E[variant][0][j]
        for name, value in stored.items():
            if name in base and not np.allclose(value, base[name], rtol=0, atol=k.CAUSALITY_INPUT_TOLERANCE,
                                                 equal_nan=True):
                failures.append({"row": [*key, j], "how": "stored", "input": name})
        f0 = forecast_fn(base, key, j)
        end = int(np.floor((t - group.g) * k.FS + 1e-9))     # the last sample stamped at or before t - g
        for how in ("noise", "cut"):
            rec2 = perturbed(prep.rec, end, how, (*key, j))
            try:
                p2 = Prepared(rec2, numbers, group.g)
                q2 = Prepared(perturbed(partner.rec, end, how, (*rr.partner, j)), numbers, group.g) if partner else None
                changed = inputs_at(p2, q2, t, V, group.g, group.eye_parts, with_series)
            except (IndexError, ValueError) as error:          # a computation that needs the removed samples
                failures.append({"row": [*key, j], "how": how, "input": "all", "reason": error.__class__.__name__})
                worst_input = np.inf
                continue
            for name, value in base.items():
                other = changed.get(name)
                if other is None:
                    failures.append({"row": [*key, j], "how": how, "input": name, "reason": "missing"})
                    continue
                diff = np.abs(np.asarray(value, dtype=np.float64) - np.asarray(other, dtype=np.float64))
                both_nan = np.isnan(value) & np.isnan(other)
                d = float(np.nanmax(np.where(both_nan, 0.0, diff))) if diff.size else 0.0
                if np.any(np.isnan(value) != np.isnan(other)):
                    d = np.inf
                worst_input = max(worst_input, d)
                if d > k.CAUSALITY_INPUT_TOLERANCE:
                    failures.append({"row": [*key, j], "how": how, "input": name, "difference": d})
            f1 = forecast_fn(changed, key, j)
            for arm, value in f0.items():
                d = abs(value - f1[arm]) if np.isfinite(value) or np.isfinite(f1[arm]) else 0.0
                if np.isnan(d):
                    d = np.inf
                worst_forecast = max(worst_forecast, d)
                if d > k.CAUSALITY_FORECAST_TOLERANCE_MS:
                    failures.append({"row": [*key, j], "how": how, "arm": arm, "difference_ms": d})
    return {"person": list(person), "rows": len(drawn), "largest_input_difference": worst_input,
            "largest_forecast_difference_ms": worst_forecast, "failures": failures[:50],
            "passed": not failures}


_CTX = {}


def _one(person):
    c = _CTX
    return test_person(c["group"], person, c["numbers"], c["forecast_fn"], c["with_series"])


def test_people(group, people, numbers, forecast_fn, with_series, processes=8):
    """test_person for each person in order, in up to `processes` processes (fork); records in order."""
    people = list(people)
    if processes <= 1 or len(people) <= 1:
        return [test_person(group, p, numbers, forecast_fn, with_series) for p in people]
    _CTX.clear()
    _CTX.update(group=group, numbers=numbers, forecast_fn=forecast_fn, with_series=with_series)
    try:
        with mp.get_context("fork").Pool(processes) as pool:
            return pool.map(_one, people, chunksize=1)
    finally:
        _CTX.clear()
