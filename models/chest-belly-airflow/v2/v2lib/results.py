"""From per-person errors to verdicts, version 1's statistic under version 1's rule, mandatory rows,
descriptive rows and flags (PROTOCOL-V2.md sections 6 to 12). Pure arithmetic on per-person
summaries: no recording is read here.

A person record (one per test person, all 32, in version 1's order: cells in the order
ALLOCATION.json lists them, ascending subject number inside a cell) is a dict:

    subject, cell, sex (0 woman, 1 man, None), excluded (None or the reason), n_common,
    E        {arm: mean absolute error over the common rows, L/s, or None}; arms R0, R1, R1d, A1,
             A2, M*, C-stale, C-nosize, chest-only, belly-only, U1
    swap     None or {"rows", "E_C-swap", "E_R0"}: C-swap and R0 on the rows common to the person
             and the partner
    by_step  {arm: {step: [sum of absolute errors, rows]}}; step is "no mask pressure" or "4.5" etc.
    flags    {"shutter" | "movement": {arm: {"inside": E or None, "outside": E or None}}}
    raw, own_zero  {arm: E} of the raw form and of the person's own sensor zero
    ladder   {"20" | "50" | "100": {arm: E}}
"""

import math

import numpy as np

from . import constants as k
from . import statistics as st

PRIMARY_ARMS = ("R0", "R1", "M*", "C-stale", "U1")
ALL_ARMS = ("R0", "R1", "R1d", "A1", "A2", "M*", "C-stale", "C-nosize", "chest-only", "belly-only", "U1")
J1_LABEL = ("version 1 statistic on version 2's assessable people, no verdict (version 1's own rule is reported "
            "beside V1); its test rejects about 10% of the time at a true mean d of zero on the fitting shape")
V1_RULE_TEXT = ("version 1's rule as sealed (version 1, sections 10 and 15): mean d = 1 - E(M*)/E(ref) over the people "
                "with at least 15,000 common rows, version 1's cell bootstrap interval and sign-flip p, Holm over V1 "
                "and V2, and version 1's labels (Supported: mean d at or above T, adjusted p below 0.05 and d above 0 "
                "in two thirds of the people, rounded up)")


def _finite_positive(value):
    return value is not None and math.isfinite(value) and value > 0


def assessable(record):
    """At least 3,000 common rows, not excluded, and E(R1), E(M*) and E(C-stale) finite and above
    zero. One set of people serves V1 and V2."""
    if record.get("excluded"):
        return False
    if record["n_common"] < k.MIN_COMMON_ROWS_SCORING:
        return False
    return all(_finite_positive(record["E"].get(arm)) for arm in ("R1", "M*", "C-stale"))


def assessable_v1(record):
    """The people version 1's rule scores (version 1, section 10): not excluded and at least 15,000
    common rows; E(R1), E(M*) and E(C-stale) finite and above zero, so that d is defined."""
    from .v1code import k1
    if record.get("excluded") or record["n_common"] < k1.MIN_COMMON_ROWS:
        return False
    return all(_finite_positive(record["E"].get(arm)) for arm in ("R1", "M*", "C-stale"))


def log_ratio(record, reference, arm="M*"):
    return math.log(record["E"][reference] / record["E"][arm])


def comparison(values, threshold, p_adjusted=None, floor=k.VERDICT_FLOOR):
    out = st.person_level(values)
    out["threshold"] = threshold
    ratio, lower_error = st.ratio_and_percent(out["HL"])
    out["typical_ratio"] = ratio
    out["lower_error"] = lower_error
    if out["lower"] is not None:
        out["interval_as_lower_error"] = [1 - math.exp(-out["lower"]), 1 - math.exp(-out["upper"])]
        out["interval_wholly_above_threshold"] = bool(out["lower"] > threshold)
    if p_adjusted is not None:
        out["p_adjusted"] = p_adjusted
        out["label"] = st.label(out["n"], out["HL"], p_adjusted, out["positive"], out["lower"], out["upper"],
                                threshold, floor=floor)
    return out


def verdicts(records):
    people = [r for r in records if assessable(r)]
    n = len(people)
    L1 = np.array([log_ratio(r, "R1") for r in people])
    L2 = np.array([log_ratio(r, "C-stale") for r in people])
    if n == 0:
        return {"n": 0, "V1": {"label": "Not assessable"}, "V2": {"label": "Not assessable"}, "people": []}
    t1, t2 = st.signed_rank_test(L1), st.signed_rank_test(L2)
    a1, a2 = st.holm(t1["p"], t2["p"])
    v1 = comparison(L1, k.T1, a1)
    v2 = comparison(L2, k.T2, a2)
    if n < k.VERDICT_FLOOR:
        v1["label"] = v2["label"] = "Not assessable"
    v1["coupling_statement"] = None
    v2["coupling_statement"] = ("made" if v2["label"] == "Supported" else
                                "none: V2 is not Supported, so no statement about coupling to the present breath is made")
    return {"n": n, "people": [r["subject"] for r in people], "V1": v1, "V2": v2,
            "L1": {str(r["subject"]): float(x) for r, x in zip(people, L1)},
            "L2": {str(r["subject"]): float(x) for r, x in zip(people, L2)}}


def _mean_median(values):
    values = [v for v in values if v is not None]
    if not values:
        return {"n": 0, "mean": None, "median": None, "interval_of_mean": None}
    lo, hi = st.bootstrap_interval(values, st.mean_rows)
    return {"n": len(values), "mean": float(np.mean(values)), "median": float(np.median(values)),
            "interval_of_mean": [lo, hi]}


def mandatory_rows(records):
    """Section I: beside V1, with equal prominence and no label."""
    people = [r for r in records if assessable(r)]
    if not people:
        return {}
    L1 = np.array([log_ratio(r, "R1") for r in people])
    worse_than_zero = np.array([r["E"]["M*"] > r["E"]["R0"] for r in people])
    rows = {
        "helped_L_above_0": st.count_row(L1 > 0),
        "at_least_11_percent_worse_L_at_or_below_minus_T1": st.count_row(L1 <= -k.T1),
        "worse_than_answering_zero_E_Mstar_above_E_R0": st.count_row(worse_than_zero),
        "errors_L_per_s": {arm: _mean_median([r["E"].get(arm) for r in people]) for arm in PRIMARY_ARMS},
    }
    rows["errors_L_per_s"]["U1"]["not_available"] = sum(1 for r in people if r["E"].get("U1") is None)
    diff = np.array([r["E"]["R1"] - r["E"]["M*"] for r in people])
    lo, hi, kk = st.walsh_interval(diff)
    rows["HL_of_E_R1_minus_E_Mstar_L_per_s"] = {"HL": st.hodges_lehmann(diff), "interval": [lo, hi], "k": kk}
    return rows


def _v1_statistic(records, cell_order):
    """J1: version 1's statistic exactly as sealed (mean d, the cell bootstrap of section 15 and
    the sign-flip p), on the assessable people."""
    from .v1code import sc1
    d_in_order, by_cell = [], {c: [] for c in cell_order}
    for r in records:
        if assessable(r):
            d = 1.0 - r["E"]["M*"] / r["E"]["R1"]
            d_in_order.append(d)
            by_cell[r["cell"]].append(d)
        else:
            d_in_order.append(None)
    values = [d for d in d_in_order if d is not None]
    if not values:
        return {"label": J1_LABEL, "n": 0}
    lo, hi, _ = sc1.bootstrap_interval([np.array(by_cell[c]) for c in cell_order])
    p = sc1.sign_flip_p(d_in_order) if len(d_in_order) == k.TEST_PEOPLE else None
    return {"label": J1_LABEL, "n": len(values), "mean_d": float(np.mean(values)), "interval": [lo, hi],
            "sign_flip_p": p, "d_above_0": int(sum(1 for d in values if d > 0)),
            "empty_cells": [c for c in cell_order if not by_cell[c]]}


def version_1_rule(records, cell_order):
    """Version 1's own statistic with its own labels under version 1's rule, on the test people
    (section 9): reported beside version 2's verdicts with equal prominence. Version 1's
    code computes the interval, the p-values, Holm and the labels; nothing here is version 2's."""
    from .v1code import k1, sc1
    people = [r for r in records if assessable_v1(r)]
    n = len(people)
    out = {"rule": V1_RULE_TEXT, "minimum_common_rows": k1.MIN_COMMON_ROWS, "n": n,
           "people": [r["subject"] for r in people],
           "assessable_under_version_2_but_under_15000_common_rows": sum(1 for r in records if assessable(r) and not assessable_v1(r))}
    if n == 0:
        out["V1"], out["V2"] = {"label": "not assessable"}, {"label": "not assessable"}
        return out
    for name, reference in (("V1", "R1"), ("V2", "C-stale")):
        d_in_order = [1.0 - r["E"]["M*"] / r["E"][reference] if assessable_v1(r) else None for r in records]
        by_cell = [np.array([1.0 - r["E"]["M*"] / r["E"][reference] for r in people if r["cell"] == c]) for c in cell_order]
        lower, upper, _ = sc1.bootstrap_interval(by_cell)
        values = [d for d in d_in_order if d is not None]
        out[name] = {"reference": reference, "threshold": k1.THRESHOLDS[name], "mean_d": float(np.mean(values)),
                     "interval": [lower, upper], "sign_flip_p": sc1.sign_flip_p(d_in_order),
                     "d_above_0": int(sum(1 for d in values if d > 0)), "needed": sc1.positive_needed(n)}
        out["empty_cells_" + name] = [c for c, values_c in zip(cell_order, by_cell) if values_c.size == 0]
    out["V1"]["p_adjusted"], out["V2"]["p_adjusted"] = sc1.holm(out["V1"]["sign_flip_p"], out["V2"]["sign_flip_p"])
    for name in ("V1", "V2"):
        v = out[name]
        v["label"] = sc1.label(v["mean_d"], v["p_adjusted"], v["d_above_0"], n, v["interval"][0], v["interval"][1],
                               v["threshold"])
    out["V2"]["coupling_statement"] = ("made" if out["V2"]["label"] == "Supported" else
                                       "none: V2 is not Supported under version 1's rule")
    return out


def agreement(ver, v1_rule):
    """Whether version 2's rule and version 1's own rule give the same labels (case aside)."""
    out = {}
    for name in ("V1", "V2"):
        a, b = ver[name].get("label", "Not assessable"), v1_rule[name].get("label", "not assessable")
        out[name] = {"version_2_rule": a, "version_1_rule": b, "agree": a.lower() == b.lower()}
    out["both_agree"] = out["V1"]["agree"] and out["V2"]["agree"]
    return out


def _without_two(L1, L2_p, which):
    x = st.without_extremes(L1, which)
    t = st.signed_rank_test(x)
    a1, _ = st.holm(t["p"], L2_p)
    out = comparison(x, k.T1, a1, floor=None)
    out["p_unadjusted"] = t["p"]
    return out


def _step_means(people, arm):
    table = {}
    for r in people:
        for step, (total, rows) in (r.get("by_step", {}).get(arm) or {}).items():
            if rows:
                table.setdefault(step, []).append(total / rows)
    return {step: {"people": len(v), "mean_of_person_errors": float(np.mean(v))} for step, v in sorted(table.items())}


def _flag_means(people, flag, arm):
    out = {}
    for side in ("inside", "outside"):
        values = [r["flags"][flag][arm][side] for r in people
                  if r.get("flags", {}).get(flag, {}).get(arm, {}).get(side) is not None]
        out[side] = {"people": len(values), "mean_of_person_errors": float(np.mean(values)) if values else None}
    return out


GROUP_NAMES = {"sex": {0.0: "women", 1.0: "men", None: "not given"}}


def _group_means(people, key, arms):
    groups = {}
    for r in people:
        value = r.get(key)
        groups.setdefault(GROUP_NAMES.get(key, {}).get(value, value), []).append(r)
    return {str(g): {"people": len(rs), **{arm: float(np.mean([x["E"][arm] for x in rs if x["E"].get(arm) is not None]))
                                           for arm in arms if any(x["E"].get(arm) is not None for x in rs)}}
            for g, rs in sorted(groups.items(), key=lambda item: str(item[0]))}


def _form_rows(people, field):
    arms = sorted({arm for r in people for arm in (r.get(field) or {})})
    return {arm: _mean_median([(r.get(field) or {}).get(arm) for r in people]) for arm in arms}


def descriptive_rows(records, cell_order, ver):
    people = [r for r in records if assessable(r)]
    if not people:
        return {}
    L1 = np.array([log_ratio(r, "R1") for r in people])
    p2 = ver["V2"]["p"]
    out = {"J1_version_1_statistic": _v1_statistic(records, cell_order)}
    lo, hi = st.bootstrap_interval(L1, st.trimmed_mean)
    out["J2_trimmed_mean_of_L"] = {"trim_each_end": int(math.floor(k.TRIM_SHARE * len(L1))),
                                   "value": float(st.trimmed_mean(L1)), "interval": [lo, hi]}
    long = [r for r in people if r["n_common"] >= k.J3_MIN_COMMON_ROWS]
    short = [r for r in people if r["n_common"] < k.J3_MIN_COMMON_ROWS]
    j3 = comparison(np.array([log_ratio(r, "R1") for r in long]), k.T1) if long else {"n": 0}
    j3["people_with_3000_to_14999_common_rows"] = {str(r["subject"]): {"common_rows": r["n_common"], "L": log_ratio(r, "R1")}
                                                   for r in short}
    out["J3_primary_on_people_with_15000_common_rows"] = j3
    out["J4_two_person_stability"] = ({"without_two_largest_L": _without_two(L1, p2, "largest"),
                                       "without_two_smallest_L": _without_two(L1, p2, "smallest"),
                                       "floor": "not applied (descriptive)"} if len(L1) > 2 else None)
    r0 = np.array([r["E"]["R0"] for r in people])
    below, above = L1[r0 < k.SWING_SPLIT_L_PER_S], L1[r0 >= k.SWING_SPLIT_L_PER_S]
    out["J5_airflow_swing"] = {
        "spearman_rho_L_vs_E_R0": st.spearman(L1, r0),
        "E_R0_below_0.30": {"people": int(below.size), "HL_of_L": st.hodges_lehmann(below) if below.size else None,
                            "L_above_0": int(np.count_nonzero(below > 0))},
        "E_R0_at_or_above_0.30": {"people": int(above.size), "HL_of_L": st.hodges_lehmann(above) if above.size else None,
                                  "L_above_0": int(np.count_nonzero(above > 0))},
    }
    from .v1code import sc1
    errors = {arm: _mean_median([r["E"].get(arm) for r in people]) for arm in ALL_ARMS}
    means = {arm: errors[arm]["mean"] for arm in ALL_ARMS}
    gap = None
    if means["U1"] is not None:
        gap = sc1.gap_share(means["R1"], means["M*"], means["U1"])
    out["J6_version_1_section_16"] = {
        "errors_L_per_s": errors,
        "share_of_R1_to_U1_gap_closed_by_Mstar": "not defined" if gap is None else gap,
        "errors_by_pressure_step": {arm: _step_means(people, arm) for arm in ("R0", "R1", "M*", "C-stale", "U1")},
        "errors_inside_outside_flags": {flag: {arm: _flag_means(people, flag, arm) for arm in ("R0", "R1", "M*")}
                                        for flag in ("shutter", "movement")},
        "errors_by_sex": _group_means(people, "sex", ("R0", "R1", "M*", "C-stale", "U1")),
        "errors_by_group": _group_means(people, "cell", ("R0", "R1", "M*", "C-stale", "U1")),
        "raw_target_form": _form_rows(people, "raw"),
        "own_sensor_zero": _form_rows(people, "own_zero"),
        "horizon_ladder_forecasts": {h: {arm: _mean_median([((r.get("ladder") or {}).get(h) or {}).get(arm) for r in people])
                                         for arm in ("R0", "R1", "A1")} for h in ("20", "50", "100")},
    }
    return out


def flags(records):
    """Section K. Flags never change a label."""
    people = [r for r in records if assessable(r)]
    n = len(people)
    beats = sum(1 for r in people if r["E"].get("U1") is not None and r["E"]["U1"] < r["E"]["R0"])
    needed = math.ceil(k.PIPELINE_DOUBT_SHARE * n)
    swap = [r["swap"] for r in people if r.get("swap") and r["swap"]["rows"] >= k.MIN_COMMON_ROWS_SCORING
            and _finite_positive(r["swap"]["E_C-swap"]) and _finite_positive(r["swap"]["E_R0"])]
    leak = {"people": len(swap)}
    if swap:
        x = np.array([math.log(s["E_R0"] / s["E_C-swap"]) for s in swap])
        lo, hi, kk = st.walsh_interval(x)
        leak.update(HL=st.hodges_lehmann(x), interval=[lo, hi], k=kk)
        leak["flag"] = "not computable" if lo is None else bool(lo > 0)
    else:
        leak["flag"] = "not computable"
    return {"pipeline_doubt": {"U1_beats_R0": beats, "needed": needed, "people": n, "flag": bool(beats < needed)},
            "schedule_leak": leak}


SIMPLE_LEADS = {
    "V1": {
        "Supported": "The model fitted on other people beat two fixed gains by at least the 10% that counts, and the test "
                     "found a difference.",
        "Harmed": "Two fixed gains beat the model fitted on other people by at least 10%, and the test found a difference.",
        "Practically no change": "The model and two fixed gains did about equally well: the whole 95% interval lies "
                                 "within 10% either way.",
        "Inconclusive": "These test people do not settle whether the model beats two fixed gains by the 10% that counts.",
        "Not assessable": "Too few test people could be scored (fewer than 26), so there is no verdict.",
    },
    "V2": {
        "Supported": "The model's skill comes from the present breath: it had at least 30% lower error than the same "
                     "model fed tape readings 4 seconds old.",
        "Harmed": "The model fed tape readings 4 seconds old did better than the model fed the present readings. No "
                  "statement is made about the present breath.",
        "Practically no change": "Present and 4-second-old tape readings did about equally well. No statement is made "
                                 "about the present breath.",
        "Inconclusive": "These test people do not settle whether the model's skill comes from the present breath, so no "
                        "statement is made about it.",
        "Not assessable": "Too few test people could be scored (fewer than 26), so there is no verdict.",
    },
}
VERSION_1_RULE_LEADS = {
    "Supported": "Under version 1's own rule, the model beat two fixed gains: the average improvement was at least "
                 "10%, the test found a difference, and the model helped at least two thirds of the people.",
    "Harmed": "Under version 1's own rule, two fixed gains beat the model: the average improvement was 10% or more "
              "in their favour, and the test found a difference.",
    "Practically no change": "Under version 1's own rule, the model and two fixed gains did about equally well: the "
                             "whole 95% interval of the average improvement lies within 10% either way.",
    "Inconclusive": "Under version 1's own rule, these test people do not settle whether the model beats two fixed "
                    "gains by the 10% that counts.",
    "not assessable": "Under version 1's own rule, fewer than 26 test people had at least 15,000 usable rows, so that "
                      "rule gives no verdict.",
}
TEMPLATE_VERSION_1_RULE = ("Averaged over {n} people with at least 15,000 usable rows, the model's error was {size} "
                           "{word} than that of two fixed gains (95% interval {interval}); it helped {a} of them, and "
                           "version 1's rule needs {needed}.")
FIRST_SENTENCE_AGREE = ("Version 2's rule and version 1's own rule agree: the main question reads {v1} under both, "
                        "and the question about the present breath reads {v2} under both.")
FIRST_SENTENCE_DISAGREE = ("Version 2's rule and version 1's own rule disagree: under version 2's rule the main "
                           "question reads {a1} and the question about the present breath {a2}; under version 1's "
                           "rule they read {b1} and {b2}.")
CHANGE_OF_QUESTION = ("This result answers a different question from version 1's. Version 1 asked whether the model's "
                      "error was at least 10% lower on average over people; version 2 asks whether it is at least 10% "
                      "lower for the typical person, a question chosen after version 1's results on the fitting people "
                      "had been seen. On those people's results the average improvement was about 12% over the people "
                      "version 1 would score, and the typical person's improvement was about 26% over the people version "
                      "2 scores. Imagining many sets of 32 test people drawn from those results, version 1's rule gives "
                      "\"Supported\" about 27 times in 100 and version 2's rule about 86 times in 100: most of that "
                      "difference comes from the new design, not from new evidence.")
TEMPLATE_V1 = ("For the typical seated adult like these, on this device, the model had an estimated {size} {word} error "
               "than two fixed gains (95% interval {interval}); it helped {a} of {n} people, was at least 11% worse for "
               "{b}, and was worse than answering zero for {c}.")


def _pct(x):
    return f"{100 * x:.0f}%"


def _interval_text(lo, hi):
    if lo is None:
        return "not defined"
    def one(x):
        return f"{_pct(abs(x))} {'lower' if x >= 0 else 'higher'}"
    return f"{one(lo)} to {one(hi)}"


def simple_sentences(ver, rows, v1_rule=None):
    """The Simple sentences of the outcome (section 9): the lead sentence of each label; for V1 the
    template filled in with the estimate, its interval and the three counts; for version 1's
    statistic under version 1's rule its own lead and template; the first sentence of the
    outcome, which says whether the two rules agree; and the fixed sentence that restates the
    change of question and its effect (sections 1 and 9), whatever the labels."""
    out = {}
    for name in ("V1", "V2"):
        out[name] = SIMPLE_LEADS[name][ver[name].get("label", "Not assessable")]
    v1 = ver["V1"]
    if ver.get("n", 0) and rows and v1.get("HL") is not None:
        lower_error = v1["lower_error"]
        lo, hi = v1.get("interval_as_lower_error", [None, None])
        out["V1"] += " " + TEMPLATE_V1.format(
            size=_pct(abs(lower_error)), word="lower" if lower_error >= 0 else "higher",
            interval=_interval_text(lo, hi), a=rows["helped_L_above_0"]["count"], n=ver["n"],
            b=rows["at_least_11_percent_worse_L_at_or_below_minus_T1"]["count"],
            c=rows["worse_than_answering_zero_E_Mstar_above_E_R0"]["count"])
    if v1_rule is not None:
        v = v1_rule["V1"]
        sentence = VERSION_1_RULE_LEADS[v.get("label", "not assessable")]
        if v.get("mean_d") is not None:
            lo, hi = v["interval"]
            sentence += " " + TEMPLATE_VERSION_1_RULE.format(
                n=v1_rule["n"], size=_pct(abs(v["mean_d"])), word="lower" if v["mean_d"] >= 0 else "higher",
                interval=_interval_text(lo, hi), a=v["d_above_0"], needed=v["needed"])
        out["version_1_rule"] = sentence
        same = agreement(ver, v1_rule)
        if same["both_agree"]:
            out["first"] = FIRST_SENTENCE_AGREE.format(v1=same["V1"]["version_2_rule"], v2=same["V2"]["version_2_rule"])
        else:
            out["first"] = FIRST_SENTENCE_DISAGREE.format(a1=same["V1"]["version_2_rule"], a2=same["V2"]["version_2_rule"],
                                                          b1=same["V1"]["version_1_rule"], b2=same["V2"]["version_1_rule"])
    out["change_of_question"] = CHANGE_OF_QUESTION
    return out


def compute(records, cell_order):
    """Everything stage S4 writes, from the 32 person records in version 1's order."""
    if len(records) != k.TEST_PEOPLE:
        raise ValueError("expected one record per test person")
    ver = verdicts(records)
    rows = mandatory_rows(records)
    v1_rule = version_1_rule(records, cell_order)
    out = {"assessable": ver["n"], "not_assessable": [r["subject"] for r in records if not assessable(r)],
           "verdicts": ver, "version_1_rule": v1_rule, "agreement_of_the_two_rules": agreement(ver, v1_rule),
           "mandatory_rows_beside_V1": rows,
           "descriptive_rows": descriptive_rows(records, cell_order, ver) if ver["n"] else {},
           "flags": flags(records)}
    out["simple_sentences"] = simple_sentences(ver, rows, v1_rule)
    return out
