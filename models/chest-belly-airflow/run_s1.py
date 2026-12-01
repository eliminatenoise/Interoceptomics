#!/usr/bin/env python3
"""Stage S1 of the chest-belly-airflow study: facts on the 48 fitting people (PROTOCOL.md
section 17) and the time of one fit of each arm (item 12).

Usage (isolated mode, CPUs 8 to 15, 8 threads):

    taskset -c 8-15 python3 -I -B run_s1.py facts --data DIR --subject-table PATH --output FILE
    taskset -c 8-15 python3 -I -B run_s1.py fit-times --data DIR --subject-table PATH --facts FILE --output FILE

DIR holds the fitting people's count and unit files as fetch.py stores them (each file in its
own directory). PATH is a local copy of the pinned subject table. FILE must lie outside this
repository: the output holds per-person values and is published only as far as section 17
says. Only fitting people's files are opened; the list comes from ALLOCATION.json.
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

from pipeline import constants as k  # noqa: E402
from pipeline import quality as q  # noqa: E402
from pipeline import reading as rd  # noqa: E402
from pipeline import s1  # noqa: E402
from pipeline import subjects  # noqa: E402


def repository_top():
    try:
        out = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
        return Path(out.stdout.strip()).resolve()
    except (OSError, subprocess.CalledProcessError):
        return HERE.parent.parent.resolve()


def refuse_inside_repository(path):
    top = repository_top()
    path = Path(path).resolve()
    if path == top or top in path.parents:
        raise SystemExit(f"Refused: {path} is inside the repository.")
    return path


def find_file(data_dir, name, sha256):
    """The one file with this base name under data_dir; its SHA-256 must equal ALLOCATION.json."""
    base = name.rsplit("/", 1)[-1]
    found = [p for p in Path(data_dir).rglob(base) if p.is_file()]
    if len(found) != 1:
        raise SystemExit(f"{base}: expected one file under the data folder, found {len(found)}.")
    if rd.sha256_file(found[0]) != sha256:
        raise SystemExit(f"{base}: SHA-256 differs from ALLOCATION.json; stop.")
    return found[0]


def fitting_people(allocation):
    people = [p for p in allocation["people"] if p["role"] == "fitting"]
    assert len(people) == 48 and sorted(p["subject"] for p in people) == allocation["fitting"]
    return people


def load_person(data_dir, person):
    """Read both files of a fitting person and derive the series S1 needs."""
    files = person["files"]
    counts_path = find_file(data_dir, files["counts"]["name"], files["counts"]["sha256"])
    units_path = find_file(data_dir, files["units"]["name"], files["units"]["sha256"])
    out = {"subject": person["subject"], "fold": person["fold"]}
    try:
        counts = rd.read_file(counts_path, files["counts"]["sha256"])
        units = rd.read_file(units_path, files["units"]["sha256"])
    except rd.UnreadableFile as error:
        out["unreadable"] = str(error)
        return out, None
    out["unit_check"] = rd.unit_check(counts, units)
    out["header"] = {"counts": counts.header, "units": units.header}
    out["rows_in_file"] = counts.rows_in_file
    out["row1_chest_depth_width"] = [counts.chest_depth, counts.chest_width]
    a, b = rd.limb_drops(counts.inspiratory, counts.expiratory)
    series = {
        "time": counts.time,
        "gauge": counts.gauge,
        "inspiratory": counts.inspiratory,
        "expiratory": counts.expiratory,
        "C": rd.tape_mm(counts.chest),
        "B": rd.tape_mm(counts.belly),
        "P": rd.pressure_cmh2o(counts.gauge),
        "a": a,
        "b": b,
        "F": rd.flow_from_drops(a, b),
    }
    return out, series


def facts(args):
    output = refuse_inside_repository(args.output)
    allocation = subjects.load_allocation()
    people = fitting_people(allocation)
    table = subjects.read_subject_table(args.subject_table, [p["subject"] for p in people])
    started = time.time()
    per, data = {}, {}
    for person in people:
        info, series = load_person(args.data, person)
        n = person["subject"]
        per[n] = info
        if series is None:
            continue
        data[n] = series
        info.update(s1.rate_facts(series["time"]))
        info["noise_counts"] = {name: s1.noise(series[name]) for name in ("gauge", "inspiratory", "expiratory")}
        info["noise_counts_ddof1"] = {name: s1.noise(series[name], ddof=1) for name in ("gauge", "inspiratory", "expiratory")}
        info["most_frequent_count"] = {}
        info["most_frequent_count_ties"] = {}
        for name in ("inspiratory", "expiratory"):
            top, ties = s1.most_frequent_count(series[name])
            info["most_frequent_count"][name] = top
            info["most_frequent_count_ties"][name] = ties
        series["gap"] = q.gaps(series["time"], k.S1["G_seconds"])
        series["rail"] = q.at_rail(series["gauge"], series["inspiratory"], series["expiratory"])
        info["gaps_over_G"] = int(series["gap"].sum())
        info["rail_rows"] = int(series["rail"].sum())
    usable = [n for n in per if "unreadable" not in per[n] and per[n]["unit_check"]["passed"]]
    mismatch = [n for n in per if "unreadable" not in per[n] and not per[n]["unit_check"]["passed"]]
    unreadable = [n for n in per if "unreadable" in per[n]]

    # item 1
    readable = [n for n in per if "unreadable" not in per[n]]
    decision = s1.rate_decision([per[n]["rate"] for n in readable])
    item1 = {
        "fitting_median_rate_rows_per_second": decision["median"],
        "every_rate_within_2_percent_of_the_median": decision["every_rate_within_2_percent"],
        "tape_steps_divided_by_row_period": decision["tape_steps_divided_by_row_period"],
        "people_whose_rate_changes_inside_the_recording": sorted(n for n in readable if per[n]["changes_inside"]),
        "measured_seconds_of_rows": s1.measured_seconds(decision["median"]),
        "people_outside_2_percent_of_the_median": sorted(n for n in readable if abs(per[n]["rate"] / decision["median"] - 1) > k.RATE_TOLERANCE),
    }
    item1["guard_tripped"] = len(item1["people_whose_rate_changes_inside_the_recording"]) > k.RATE_GUARD_PEOPLE

    # item 3 (noise and bands)
    noise_n = {name: float(np.median([per[n]["noise_counts"][name] for n in readable])) for name in ("gauge", "inspiratory", "expiratory")}
    noise_n1 = {name: float(np.median([per[n]["noise_counts_ddof1"][name] for n in readable])) for name in ("gauge", "inspiratory", "expiratory")}
    bands = {name: s1.band(noise_n[name]) for name in noise_n}
    bands_ddof1 = {name: s1.band(noise_n1[name]) for name in noise_n1}
    band_tuple = (bands["gauge"], bands["inspiratory"], bands["expiratory"])

    # item 4 (needs the marks)
    left_out, z_values = [], {}
    for n in readable:
        s = data[n]
        s["marked"] = q.not_breathed_through(s["gauge"], s["inspiratory"], s["expiratory"], band_tuple, s["gap"])
        L, med = s1.last_mask_pressure_row(s["gauge"])
        s["median_gauge"] = med
        per[n]["L"] = L
        per[n]["marked_rows_whole_recording"] = int(s["marked"].sum())
        per[n]["marked_runs"] = len(q.runs(s["marked"]))
        if L is None:
            left_out.append(n)
            per[n]["Z"] = None
            continue
        z = s1.end_row_z(s["marked"], L, per[n]["T"])
        per[n]["Z"] = z
        z_values[n] = z
    E = s1.end_row_e(list(z_values.values()))
    item4 = {"E": E, "people_left_out_of_this_rule": sorted(left_out), "guard_tripped": E < k.E_GUARD_BELOW,
             "person_with_smallest_Z": min(z_values, key=lambda n: (z_values[n], n))}

    # items 2, 3 (guard), 6, 7, 8, 9, 10 (candidates), 11
    rows_all = q.issue_rows(E)
    rises = {}
    for n in readable:
        s, info = data[n], per[n]
        T = info["T"]
        rows = rows_all[rows_all <= T]
        s["rows"] = rows
        valid = ~s["rail"] & ~s["marked"]
        s["valid"] = valid
        fault = q.tape_faults(s["C"], s["B"])
        zone = q.fault_zone(fault)
        rules = q.common_rows(T, rows, valid, s["gap"], zone, s["C"], s["B"], k.S1["smallest_tape_range_mm"])
        s["common"] = rules["common"]
        info["issue_rows_existing"] = int(rows.size)
        info["share_removed_by_splits"] = s1.share_of_issue_rows(~rules["split"], E)
        lo, hi = k.FIRST_ISSUE_ROW - 1, min(E, T)
        info["share_of_rows_9000_to_E_marked"] = float(np.count_nonzero(s["marked"][lo:hi])) / (E - k.FIRST_ISSUE_ROW + 1)
        info["share_removed_by_tape_range_rule"] = s1.share_of_issue_rows(~rules["rule4"], E)
        info["share_removed_by_rule"] = {name: s1.share_of_issue_rows(~rules[name], E) for name in ("rule1", "rule2", "rule3", "rule4")}
        info["tape_fault_rows"] = int(fault.sum())
        info["common_rows"] = int(rules["common"].sum())
        sd, count = s1.target_noise(s["F"], s["marked"])
        sd1, _ = s1.target_noise(s["F"], s["marked"], ddof=1)
        info["target_noise_L_per_s"] = sd
        info["target_noise_L_per_s_ddof1"] = sd1
        info["marked_rows"] = count
        info["steady_flow_by_step"] = s1.steady_flow_by_step(s["F"], s["a"], s["b"], s["median_gauge"])
        info["steady_flow_by_step_target_valid_rows"] = s1.steady_flow_by_step(s["F"], s["a"], s["b"], s["median_gauge"], keep=valid)
        steps = [float(x) for x in info["steady_flow_by_step"] if x != "no mask pressure"]
        info["highest_step_cmH2O"] = max(steps) if steps else None
        cand, rise = q.shutter_candidates(s["F"], s["P"])
        s["shutter_candidates"], s["shutter_rises"] = cand, rise
        rises[n] = rise
        info["shutter_candidates"] = int(cand.size)
        info["movement_p99_mm_per_100_rows"] = {
            "chest": s1.movement_percentile(s["C"], rows),
            "belly": s1.movement_percentile(s["B"], rows),
        }
        info["row1_chest_depth_width_vs_table_cm"] = {
            "count_file": info["row1_chest_depth_width"],
            "table": [table[n]["chest_depth_cm"], table[n]["chest_width_cm"]],
        }

    def median_over(key, people=readable):
        return float(np.median([per[n][key] for n in people]))

    item2 = {"G_seconds": k.S1["G_seconds"], "share_of_issue_rows_removed_in_the_median_person": median_over("share_removed_by_splits")}
    item2["confirmed"] = item2["share_of_issue_rows_removed_in_the_median_person"] <= k.SPLIT_GUARD_SHARE
    item3 = {"noise_counts": noise_n, "band_counts": bands, "noise_counts_ddof1": noise_n1, "band_counts_ddof1": bands_ddof1,
             "share_of_rows_marked_in_the_median_person": median_over("share_of_rows_9000_to_E_marked")}
    item3["guard_tripped"] = item3["share_of_rows_marked_in_the_median_person"] > k.DNBT_GUARD_SHARE
    item5 = {"share_more_than_one_count_away": {}}
    for name, idle in (("inspiratory", k.IDLE_COUNT_INSPIRATORY), ("expiratory", k.IDLE_COUNT_EXPIRATORY)):
        away = [n for n in readable if abs(per[n]["most_frequent_count"][name] - idle) > 1]
        item5["share_more_than_one_count_away"][name] = len(away) / len(readable)
        item5.setdefault("people_more_than_one_count_away", {})[name] = sorted(away)
    item5["people_with_tied_most_frequent_count"] = sorted(
        n for n in readable if any(len(t) > 1 for t in per[n]["most_frequent_count_ties"].values()))
    item6 = {"range_mm": k.S1["smallest_tape_range_mm"], "share_of_issue_rows_removed_in_the_median_person": median_over("share_removed_by_tape_range_rule")}
    item6["confirmed"] = item6["share_of_issue_rows_removed_in_the_median_person"] <= k.TAPE_RANGE_GUARD_SHARE
    enough = sorted(n for n in usable if per[n]["common_rows"] >= k.MIN_COMMON_ROWS)
    item7 = {"fitting_people_with_15000_common_rows": len(enough),
             "fitting_people_below_15000_common_rows": sorted(n for n in per if n not in enough),
             "median_tape_faults_per_person": median_over("tape_fault_rows")}
    item7["guard_tripped"] = item7["fitting_people_with_15000_common_rows"] < k.COMMON_GUARD_PEOPLE
    with_rows = [n for n in readable if per[n]["marked_rows"] >= k.TARGET_NOISE_MIN_ROWS and per[n]["target_noise_L_per_s"] is not None]
    item8 = {"people_with_1500_such_rows": len(with_rows)}
    if len(with_rows) >= k.TARGET_NOISE_MIN_PEOPLE:
        item8["noise_L_per_s"] = float(np.median([per[n]["target_noise_L_per_s"] for n in with_rows]))
        item8["noise_L_per_s_ddof1"] = float(np.median([per[n]["target_noise_L_per_s_ddof1"] for n in with_rows]))
        item8["guard_tripped"] = item8["noise_L_per_s"] > k.TARGET_NOISE_GUARD_L_PER_S
    else:
        item8["noise_L_per_s"] = "not measurable"
        item8["guard_tripped"] = True
    item9 = {"by_pressure_step": s1.median_by_step({n: per[n]["steady_flow_by_step"] for n in readable}),
             "by_pressure_step_target_valid_rows": s1.median_by_step({n: per[n]["steady_flow_by_step_target_valid_rows"] for n in readable}),
             "highest_step_by_person": {str(n): per[n]["highest_step_cmH2O"] for n in readable}}
    highs = [per[n]["highest_step_cmH2O"] for n in readable if per[n]["highest_step_cmH2O"] is not None]
    item9["highest_pressure_step_cmH2O_any_person"] = max(highs)
    item9["highest_pressure_step_cmH2O_median_person"] = float(np.median(highs))
    edges, weights, histogram_people = s1.shutter_histogram(rises)
    R, uncertain, run, qualifying = s1.shutter_threshold(edges, weights)
    for n in readable:
        s = data[n]
        flag = q.shutter_flag(s["F"].size, s["shutter_candidates"], s["shutter_rises"], R)
        scored = s["rows"][s["common"]]
        per[n]["shutter_closures"] = int(np.count_nonzero(s["shutter_rises"] >= R))
        per[n]["share_of_scored_rows_shutter_flagged"] = float(flag[scored - 1].mean()) if scored.size else None
    shares = [per[n]["share_of_scored_rows_shutter_flagged"] for n in readable if per[n]["share_of_scored_rows_shutter_flagged"] is not None]
    item10 = {"R_cmH2O": R, "uncertain": uncertain, "share_of_scored_rows_flagged_in_the_median_person": float(np.median(shares)),
              "empty_bin_run": run, "qualifying_runs": qualifying, "histogram_edges_cmH2O": edges.tolist(),
              "histogram_person_weighted": weights.tolist(), "histogram_people": histogram_people}
    item10["dropped"] = item10["share_of_scored_rows_flagged_in_the_median_person"] > k.SHUTTER_DROP_SHARE
    item11 = {"chest_mm_per_100_rows": float(np.median([per[n]["movement_p99_mm_per_100_rows"]["chest"] for n in readable])),
              "belly_mm_per_100_rows": float(np.median([per[n]["movement_p99_mm_per_100_rows"]["belly"] for n in readable]))}
    for n in readable:
        s = data[n]
        flag = q.movement_flag(s["C"], s["B"], s["rows"], (item11["chest_mm_per_100_rows"], item11["belly_mm_per_100_rows"]))
        scored = s["common"]
        per[n]["share_of_scored_rows_movement_flagged"] = float(flag[scored].mean()) if scored.any() else None

    size_missing = {str(n): [name for name in subjects.SIZE_FROM_TABLE if table[n][name] is None] for n in table}
    size_missing = {n: v for n, v in size_missing.items() if v}
    result = {
        "schema": "chest-belly-airflow-s1-facts/1",
        "people": "the 48 fitting people only",
        "seconds": round(time.time() - started, 1),
        "source_check": {"source_mismatch": sorted(mismatch), "unreadable": sorted(unreadable),
                         "stop_before_C1": len(mismatch) + len(unreadable) >= k.SOURCE_MISMATCH_STOP},
        "items": {"1": item1, "2": item2, "3": item3, "4": item4, "5": item5, "6": item6, "7": item7,
                  "8": item8, "9": item9, "10": item10, "11": item11},
        "size_values_missing": size_missing,
        "per_person": {str(n): per[n] for n in sorted(per)},
    }
    output.write_text(json.dumps(result, indent=1, default=_plain) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result["items"].items() if key != "9"}, indent=1, default=_plain)[:6000])
    print("source check:", result["source_check"], "seconds:", result["seconds"])


def _plain(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    raise TypeError(type(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("facts")
    f.add_argument("--data", required=True)
    f.add_argument("--subject-table", required=True)
    f.add_argument("--output", required=True)
    t = sub.add_parser("fit-times")
    t.add_argument("--data", required=True)
    t.add_argument("--subject-table", required=True)
    t.add_argument("--facts", required=True)
    t.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.command == "facts":
        facts(args)
    else:
        from pipeline import timing  # noqa: E402
        timing.fit_times(args, refuse_inside_repository, load_person, fitting_people)


if __name__ == "__main__":
    main()
