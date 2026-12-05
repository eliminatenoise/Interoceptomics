"""Scoring (PROTOCOL.md sections 15 to 19): per-person errors, the verdicts P1 and P2, the secondary
S1, the mandatory rows, flags, descriptive rows and the fixed sentences. NumPy and the standard
library only; no random number except the fixed bootstrap of the design's statistic."""

import math

import numpy as np

from . import constants as k
from . import statistics as st

VERDICTS = {"P1": {"mask": "M1", "arm": "2", "ref": "1", "d": "2d", "s": "2s", "r": "2r", "signal": "the chest belt"},
            "P2": {"mask": "M2", "arm": "3", "ref": "2", "d": "3d", "s": "3s", "r": "3r", "signal": "the eye tracker"}}
S1 = {"mask": "M6", "arm": "6", "ref": "1", "d": "6d", "s": "6s", "r": "6r"}


def rmse_table(forecasts, people_rows=None):
    """forecasts: {fit: {'person': [...], 'hp': array, 'forecast': array, 'session': array}} ->
    {fit: {person: RMSE}}; people_rows optionally restricts to (person, session) sets."""
    out = {}
    for fit, f in forecasts.items():
        persons = [tuple(p) for p in f["person"]]
        err = np.asarray(f["forecast"]) - np.asarray(f["hp"])
        by = {}
        for i, p in enumerate(persons):
            by.setdefault(p, []).append(i)
        out[fit] = {p: float(np.sqrt(np.mean(err[idx] ** 2))) for p, idx in by.items()}
    return out


def logratio(errors, a, c, people):
    """L(p) = ln(RMSE(c, p) / RMSE(a, p)) for the people in order."""
    return np.array([math.log(errors[c][p] / errors[a][p]) for p in people])


def assessable(errors, fits, eligible):
    return [p for p in eligible if all(f in errors and p in errors[f] and np.isfinite(errors[f][p])
                                       and errors[f][p] > 0 for f in fits)]


def verdict_block(errors, spec, mask_prefix, eligible, tail, twins_stand):
    fits = [f"{mask_prefix}:{spec[x]}" for x in ("arm", "ref", "d")] + \
           ([f"{mask_prefix}:{spec['s']}"] if twins_stand else [])
    people = assessable(errors, fits, eligible)
    a, r, d = (f"{mask_prefix}:{spec[x]}" for x in ("arm", "ref", "d"))
    out = {"people": [list(p) for p in people], "n": len(people)}
    if not people:
        return out
    out["reference"] = st.comparison(logratio(errors, a, r, people), tail)
    out["delayed_twin"] = st.comparison(logratio(errors, a, d, people), tail)
    if twins_stand:
        out["swapped_twin"] = st.comparison(logratio(errors, a, f"{mask_prefix}:{spec['s']}", people), tail)
    ps = [out[c]["p"] for c in ("reference", "delayed_twin", "swapped_twin") if c in out]
    out["p"] = max(ps)
    return out


def mandatory_rows(errors, spec, mask_prefix, people, tail):
    a, r = f"{mask_prefix}:{spec['arm']}", f"{mask_prefix}:{spec['ref']}"
    zero = f"{mask_prefix}:0"
    L = logratio(errors, a, r, people)
    rows = {"helped": st.count_row(L > 0), "at_least_2_percent_worse": st.count_row(L <= -k.T_REF),
            "worse_than_persistence": st.count_row(np.array([errors[a][p] > errors[zero][p] for p in people]))}
    ms = {}
    for name in ("0", "0t", spec["ref"], spec["arm"], spec["d"], spec["s"]):
        f = f"{mask_prefix}:{name}"
        if f in errors:
            v = np.array([errors[f][p] for p in people if p in errors[f]])
            ms[name] = {"mean_ms": float(v.mean()), "median_ms": float(np.median(v))} if v.size else None
    rows["errors_ms"] = ms
    diff = np.array([errors[r][p] - errors[a][p] for p in people])
    lo, hi, kk = st.walsh_interval(diff, tail)
    rows["size_ms"] = {"HL": st.hodges_lehmann(diff), "lower": lo, "upper": hi}
    return rows


def label_of(block, floor, adjusted, level, sensitivity_ok, twins_stand):
    if block["n"] < floor or "reference" not in block:
        return "Not assessable", []
    s = block.get("swapped_twin") if twins_stand else block["delayed_twin"]
    return st.verdict_label(block["n"], floor, block["reference"], block["delayed_twin"], s, adjusted, level,
                            sensitivity_ok)


def score(errors, eligible, twins_stand, transfer_eligible=None):
    """errors: {fit: {person: RMSE}} with fits named 'mask:arm' ('S1-1:6' for S1 in session 1).
    eligible: {verdict: [people meeting the person rule on its mask]}."""
    res = {"verdicts": {}}
    blocks = {v: verdict_block(errors, spec, spec["mask"], eligible.get(v, []), k.INTERVAL_TAIL, twins_stand)
              for v, spec in VERDICTS.items()}
    p = {v: (b["p"] if b["n"] >= k.VERDICT_FLOOR and "p" in b else 1.0) for v, b in blocks.items()}
    adj = dict(zip(("P1", "P2"), st.holm(p["P1"], p["P2"])))
    p1_ref_pass = blocks["P1"]["n"] >= k.VERDICT_FLOOR and "reference" in blocks["P1"] and \
        st.passes(blocks["P1"]["reference"], k.T_REF, 0.05)
    for v, b in blocks.items():
        label, failed = label_of(b, k.VERDICT_FLOOR, adj[v], k.FAMILY_LEVEL,
                                 None if v == "P1" else p1_ref_pass, twins_stand)
        b.update(label=label, failed=failed, p_holm=adj[v])
        if b["n"]:
            b["rows"] = mandatory_rows(errors, VERDICTS[v], VERDICTS[v]["mask"], [tuple(x) for x in b["people"]],
                                       k.INTERVAL_TAIL)
            r = f"{VERDICTS[v]['mask']}:{VERDICTS[v]['ref']}"
            shuf = f"{VERDICTS[v]['mask']}:{VERDICTS[v]['r']}"
            people = [tuple(x) for x in b["people"] if tuple(x) in errors.get(shuf, {})]
            if people:
                lo, _, _ = st.walsh_interval(logratio(errors, shuf, r, people))
                b["flag_gain_without_timing"] = lo is not None and lo > 0
        res["verdicts"][v] = b
    res["flag_sensitivity_not_shown"] = not p1_ref_pass
    if transfer_eligible is not None:
        res["S1"] = {}
        conds = {}
        for session in (1, 2):
            prefix = f"S1-{session}"
            b = verdict_block(errors, S1, prefix, transfer_eligible.get(session, []), k.TRANSFER_TAIL, twins_stand)
            conds[session] = b
        for session, b in conds.items():
            pc = b.get("p", 1.0) if b["n"] >= k.TRANSFER_FLOOR else 1.0
            label, failed = label_of(b, k.TRANSFER_FLOOR, pc, k.TRANSFER_LEVEL, p1_ref_pass, twins_stand)
            b.update(label=label, failed=failed, p_bonferroni=min(1.0, 2 * pc))
            res["S1"]["attentive" if session == 1 else "distracted"] = b
    return res


def descriptive(errors, eligible, chosen_family):
    """Section 18, items 2 to 8 (those that need only per-person errors)."""
    out = {}
    curve = {}
    for h in (1, 2, 4, 8):
        m = "M2" if h == 2 else f"M2_{h}"
        people = assessable(errors, [f"{m}:{a}" for a in ("0", "1", "2", "3")], eligible.get(m, []))
        if not people:
            continue
        curve[h] = {f"{a} vs {c}": st.comparison(logratio(errors, f"{m}:{a}", f"{m}:{c}", people))
                    for a, c in (("2", "1"), ("3", "2"), ("1", "0"), ("2", "0"), ("3", "0"))}
        curve[h]["n"] = len(people)
    out["horizon_curve"] = curve
    by = {}
    for v, spec in VERDICTS.items():
        m = spec["mask"]
        base = assessable(errors, [f"{m}:{spec['arm']}", f"{m}:{spec['ref']}"], eligible.get(v, []))
        for name, sel in (("experiment 4", lambda p: p[0] == 4), ("experiment 5", lambda p: p[0] == 5)):
            people = [p for p in base if sel(p)]
            if people:
                by[f"{v} {name}"] = st.comparison(logratio(errors, f"{m}:{spec['arm']}", f"{m}:{spec['ref']}", people))
    out["by_experiment"] = by
    extra = {}
    for label, a, c, m in (("arm 7 vs arm 1", "7", "1t", "M1"), ("arm 6 vs arm 1 (test people)", "6", "1", "M6"),
                           ("arm 3p vs arm 2", "3p", "2", "M2"), ("arm 3h vs arm 2", "3h", "2", "M2"),
                           ("arm 2 vs 2r", "2", "2r", "M1"), ("arm 2r vs 1", "2r", "1", "M1"),
                           ("arm 3 vs 3r", "3", "3r", "M2"), ("arm 3r vs 2", "3r", "2", "M2")):
        fa, fc = f"{m}:{a}", f"{m}:{c}"
        if fa in errors and fc in errors:
            people = assessable(errors, [fa, fc], eligible.get(m, []))
            if people:
                extra[label] = st.comparison(logratio(errors, fa, fc, people))
    out["comparisons"] = extra
    if chosen_family != "ridge":
        rid = {}
        for label, a, c, m in (("ridge arm 2 vs 1 (M1)", "2", "1", "M1"), ("ridge arm 3 vs 2 (M2)", "3", "2", "M2")):
            fa, fc = f"ridge-{m}:{a}", f"ridge-{m}:{c}"
            if fa in errors and fc in errors:
                people = assessable(errors, [fa, fc], eligible.get(m, []))
                if people:
                    rid[label] = st.comparison(logratio(errors, fa, fc, people))
        out["ridge_descriptive"] = rid
    design = {}
    for v, spec in VERDICTS.items():
        m = spec["mask"]
        for cname, c in (("reference", spec["ref"]), ("delayed twin", spec["d"]), ("swapped twin", spec["s"])):
            fa, fc = f"{m}:{spec['arm']}", f"{m}:{c}"
            if fa not in errors or fc not in errors:
                continue
            people = sorted(assessable(errors, [fa, fc], eligible.get(v, [])))
            d = {e: [100.0 * (1 - errors[fa][p] / errors[fc][p]) for p in people if p[0] == e] for e in (4, 5)}
            mean, lo, hi = st.design_bootstrap([d[4], d[5]])
            design[f"{v} {cname}"] = {"mean_d_percent": mean, "lower": lo, "upper": hi,
                                      "d_positive": int(sum(x > 0 for x in d[4] + d[5])), "n": len(people)}
    out["design_statistic"] = design
    return out


def robustness(res, errors):
    """Section 18, item 8: trimmed mean of the reference comparison and labels without the two largest
    or two smallest values (Holm against the other verdict's unadjusted p; no floor)."""
    out = {}
    for v, spec in VERDICTS.items():
        b = res["verdicts"][v]
        if not b.get("n"):
            continue
        people = [tuple(p) for p in b["people"]]
        m = spec["mask"]
        Lr = logratio(errors, f"{m}:{spec['arm']}", f"{m}:{spec['ref']}", people)
        entry = {"trimmed_mean": st.trimmed_mean(Lr)}
        other = res["verdicts"]["P2" if v == "P1" else "P1"].get("p", 1.0)
        for which in ("largest", "smallest"):
            keep = np.ones(len(people), dtype=bool)
            order = np.argsort(Lr, kind="mergesort")
            keep[order[-2:] if which == "largest" else order[:2]] = False
            sub = [p for p, kp in zip(people, keep) if kp]
            if len(sub) < 3:
                continue
            blk = verdict_block(errors, spec, m, sub, k.INTERVAL_TAIL, "swapped_twin" in b)
            adj = st.holm(blk["p"], other)[0]
            label, failed = label_of(blk, 0, adj, k.FAMILY_LEVEL,
                                     None if v == "P1" else not res["flag_sensitivity_not_shown"], "swapped_twin" in b)
            entry[f"without two {which}"] = {"label": label, "failed": failed}
        out[v] = entry
    return out


def lead_sentence(res):
    return (f"The chest-belt question (P1) reads {res['verdicts']['P1']['label']} and the eye-tracker question "
            f"(P2) reads {res['verdicts']['P2']['label']}.")


def percent(L):
    return 100.0 * (1.0 - math.exp(-L))


def filled_sentence(v, b):
    """The template of section 16 filled for one verdict."""
    if not b.get("n") or "reference" not in b:
        return None
    spec = VERDICTS[v]

    def size(c):
        x = percent(c["HL"])
        return f"{abs(x):.1f}% {'lower' if x >= 0 else 'higher'}"

    lo, hi = b["reference"]["lower"], b["reference"]["upper"]
    rows = b["rows"]
    text = (f"For the typical seated adult like these, the 2-second heart-period forecast with {spec['signal']} had an "
            f"estimated {size(b['reference'])} error than {'the heart’s own beats alone' if v == 'P1' else 'the heart’s own beats and the belt'} "
            f"(95% interval {percent(lo):.1f}% to {percent(hi):.1f}% lower); {spec['signal']} helped "
            f"{rows['helped']['count']} of {b['n']} people, made the error at least 2% worse for "
            f"{rows['at_least_2_percent_worse']['count']}, and the forecast was worse than repeating the last "
            f"beat-to-beat interval for {rows['worse_than_persistence']['count']}. Against the same model fed "
            f"{spec['signal']} from 16 seconds earlier the error was {size(b['delayed_twin'])}")
    if "swapped_twin" in b:
        text += f", and against {spec['signal']} of another person watching the same video it was {size(b['swapped_twin'])}"
    return text + "."
