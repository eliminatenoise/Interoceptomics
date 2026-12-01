"""S1 item 12: the time of one fit of each arm with the real pipeline and the measured E.

Wall-clock seconds on CPUs 8 to 15 with 8 threads. Each arm is fitted once on the fitting
people who have at least 15,000 common rows (the people of a final fit). The fits are timed
and thrown away: no error, loss or estimate against a target is computed or reported. The
slow-fit rule of section 19 stops a fit above 120 s (A2) or 240 s (A3); the arm's updates are
then halved once and the fit is timed again; if it is still over, the arm leaves the candidates.
"""

import json
import os
import time

from . import constants as k
from . import features as fe
from . import fitting as ft
from . import selection as sel
from . import subjects


def _timed(fn, *args):
    start = time.perf_counter()
    out = fn(*args)
    return out, time.perf_counter() - start


def network_time(kind, people, spec, batch, updates):
    """Apply the slow-fit rule to one fit; returns a record of what happened."""
    limit = k.FIT_STOP_ABOVE_SECONDS[kind]
    record = {"updates": updates, "batch": batch, "limit_seconds": limit}
    try:
        weights, seconds, scaler, model = ft.train_network(kind, people, spec, k.FOLD_SEED, updates, batch, limit)
        record.update(seconds=seconds, stopped=False, weights=ft.n_weights(weights))
        return record, (weights, scaler, model)
    except ft.FitTooSlow:
        record.update(seconds=None, stopped=True)
    halved = k.UPDATES_AFTER_THE_CUT[kind]
    record["after_halving"] = {"updates": halved}
    try:
        weights, seconds, scaler, model = ft.train_network(kind, people, spec, k.FOLD_SEED, halved, batch, limit)
        record["after_halving"].update(seconds=seconds, stopped=False)
        return record, (weights, scaler, model)
    except ft.FitTooSlow:
        record["after_halving"].update(seconds=None, stopped=True, leaves_candidates=True)
        return record, None


def fit_times(args, refuse_inside_repository, load_person, fitting_people):
    output = refuse_inside_repository(args.output)
    facts = json.loads(open(args.facts, encoding="utf-8").read())
    items = facts["items"]
    s1 = dict(k.S1)
    s1.update(
        tape_steps_divided_by_row_period=items["1"]["tape_steps_divided_by_row_period"],
        band_counts=items["3"]["band_counts"],
        E=items["4"]["E"],
    )
    allocation = subjects.load_allocation()
    people_info = fitting_people(allocation)
    table = subjects.read_subject_table(args.subject_table, [p["subject"] for p in people_info])
    from . import reading as rd
    start = time.perf_counter()
    people = []
    for info in people_info:
        files = info["files"]["counts"]
        from pathlib import Path
        path = next(Path(args.data).rglob(files["name"].rsplit("/", 1)[-1]))
        rec = rd.read_file(path, files["sha256"])
        people.append(fe.build_person(info["subject"], rec, table[info["subject"]], s1))
    build_seconds = time.perf_counter() - start
    fit_people = sel.eligible(people)
    result = {
        "schema": "chest-belly-airflow-s1-fit-times/1",
        "what": "Wall-clock seconds of one fit of each arm; fits thrown away, no error or loss computed.",
        "cpu_affinity": sorted(os.sched_getaffinity(0)),
        "people_in_the_fit": len(fit_people),
        "common_rows_in_the_fit": int(sum(p.n_common for p in fit_people)),
        "E": s1["E"],
        "seconds": {"build_inputs_and_target_48_people": build_seconds},
    }
    torch = ft.set_threads()
    result["torch_threads"] = torch.get_num_threads()
    _, result["seconds"]["R1"] = _timed(ft.fit_two_gains, fit_people, 0)
    _, result["seconds"]["R1d"] = _timed(lambda: [ft.fit_two_gains(fit_people, d) for d in k.R1D_DELAYS])
    u1, result["seconds"]["U1"] = _timed(lambda: [ft.fit_person_rule(p) for p in people])
    result["U1_available"] = int(sum(1 for r in u1 if r is not None))
    _, result["seconds"]["A1"] = _timed(ft.fit_ridge, fit_people, fe.InputSpec(steps=k.A1_STEPS, level=False, size=False))
    a2_spec = fe.InputSpec(steps=max(k.A2_STEPS))
    a2, a2_fit = network_time("A2", fit_people, a2_spec, k.A2_BATCH, k.A2_UPDATES)
    result["A2"] = a2
    result["seconds"]["A2"] = a2["seconds"] if a2["seconds"] is not None else a2.get("after_halving", {}).get("seconds")
    a3_spec = fe.InputSpec(steps=k.A3_STEPS, sequence=True)
    a3, a3_fit = network_time("A3", fit_people, a3_spec, k.A3_BATCH, k.A3_UPDATES)
    result["A3"] = a3
    result["seconds"]["A3"] = a3["seconds"] if a3["seconds"] is not None else a3.get("after_halving", {}).get("seconds")
    # Export check on the timing fits: NumPy forward pass against the library on 2,000 inputs
    # of the fit (outputs compared with each other only, never with a target).
    checks = {}
    for kind, spec, fit in (("A2", a2_spec, a2_fit), ("A3", a3_spec, a3_fit)):
        if fit is None:
            continue
        weights, scaler, model = fit
        p = fit_people[0]
        tape, blocks = ft.scaled_inputs(p, spec, scaler, p.common_rows[:2000])
        checks[kind] = ft.check_export(model, kind, weights, tape, blocks)
    result["export_check_largest_difference_L_per_s"] = checks
    result["updates_set_by_the_rule"] = {
        "A2": a2["updates"] if not a2["stopped"] else (a2["after_halving"]["updates"] if not a2["after_halving"]["stopped"] else None),
        "A3": a3["updates"] if not a3["stopped"] else (a3["after_halving"]["updates"] if not a3["after_halving"]["stopped"] else None),
    }
    output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))
