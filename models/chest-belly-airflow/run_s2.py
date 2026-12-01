#!/usr/bin/env python3
"""Stage S2 of the chest-belly-airflow study: the folds, the choice of M*, the final fits, the
twin fits and the gates before the freeze (PROTOCOL.md sections 12, 13, 14, 18 and 19).

Usage (isolated mode, CPUs 8 to 15, 8 threads), in this order:

    taskset -c 8-15 python3 -I -B run_s2.py folds --data DIR --subject-table PATH --out OUT
    taskset -c 8-15 python3 -I -B run_s2.py final --data DIR --subject-table PATH --out OUT
    taskset -c 8-15 python3 -I -B run_s2.py gates --data DIR --subject-table PATH --out OUT

DIR holds the fitting people's count files as fetch.py stores them. PATH is a local copy of the
pinned subject table. OUT must lie outside this repository: it receives the fold tables, the
weights as NumPy arrays and the records of each stage, which are published only as section 22
says. Only the fitting people's count files are opened; the list comes from ALLOCATION.json.
No test person's file is named, opened or scored here.

folds  fits every arm in the six folds of ALLOCATION.json, writes the fold tables (per-person
       errors of the held-out people) and chooses A1's k, A2's history, R1d's delay D and M*
       (section 13).
final  fits every arm on the fitting people with at least 15,000 common rows, fits the twins of
       M* (C-stale, C-nosize, chest-only, belly-only), writes the weights and checks the NumPy
       forward pass against the library (section 12).
gates  runs the gates of section 14 on the fitting people from the written weights: the
       causality test, the sensitivity gate, the expected half-widths and the detectable effect.

A network fit above 120 s (A2) or 240 s (A3) is stopped (section 19). The stage then writes
what it has, names the fit and exits with status 5; the halving of updates is a numbered
deviation and is applied by running the stage again with --updates-A2 or --updates-A3.
"""

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

from pipeline import constants as k  # noqa: E402
from pipeline import features as fe  # noqa: E402
from pipeline import fitting as ft  # noqa: E402
from pipeline import gates  # noqa: E402
from pipeline import reading as rd  # noqa: E402
from pipeline import scoring  # noqa: E402
from pipeline import selection as sel  # noqa: E402
from pipeline import subjects  # noqa: E402

SLOW_FIT_EXIT = 5
FOLD_LABEL = "Fold errors on fitting people (section 13). They are not test results."
SPEC_A1 = fe.InputSpec(steps=k.A1_STEPS, level=False, size=False)
SPEC_A3 = fe.InputSpec(steps=k.A3_STEPS, sequence=True)
TWINS = ("C-stale", "C-nosize", "chest-only", "belly-only")


def spec_a2(steps):
    return fe.InputSpec(steps=int(steps))


def twin_spec(spec, twin):
    """The inputs of a twin of M* (section 11): C-stale takes every tape input 400 rows older
    (tape steps and level block at row i-400; size block unchanged); C-nosize drops the size
    block; chest-only and belly-only drop the other tape's steps, level values and mean length."""
    if twin == "C-stale":
        return replace(spec, delay=fe.STALE_GRID)
    if twin == "C-nosize":
        return replace(spec, size=False)
    if twin == "chest-only":
        return replace(spec, tapes="chest")
    if twin == "belly-only":
        return replace(spec, tapes="belly")
    raise ValueError(twin)


# ------------------------------------------------------------------ files and records

def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    data = (json.dumps(value, indent=1, sort_keys=False, default=_plain) + "\n").encode("utf-8")
    path.write_bytes(data)
    return sha256_bytes(data)


def _plain(value):
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(type(value))


def save_arrays(root, relative, arrays):
    """Write each array as one .npy file (np.save writes no time stamp, so equal arrays give equal
    bytes). Returns {relative file name: SHA-256}."""
    directory = root / relative
    directory.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for name, value in arrays.items():
        path = directory / f"{name}.npy"
        np.save(path, np.ascontiguousarray(np.asarray(value, dtype=np.float64)), allow_pickle=False)
        hashes[f"{relative}/{name}.npy"] = sha256_bytes(path.read_bytes())
    return hashes


def load_arrays(root, relative):
    directory = root / relative
    return {p.stem: np.load(p, allow_pickle=False) for p in sorted(directory.glob("*.npy"))}


def scaler_arrays(scaler):
    return {"tape_mean": scaler.tape_mean, "tape_sd": scaler.tape_sd, "block_mean": scaler.block_mean,
            "block_sd": scaler.block_sd, "size_fill": scaler.size_fill}


def scaler_from(arrays):
    return ft.Scaler(arrays["tape_mean"], arrays["tape_sd"], arrays["block_mean"], arrays["block_sd"], arrays["size_fill"])


# ------------------------------------------------------------------ people

def find_file(data_dir, name, sha256):
    base = name.rsplit("/", 1)[-1]
    found = [p for p in Path(data_dir).rglob(base) if p.is_file()]
    if len(found) != 1:
        raise SystemExit(f"{base}: expected one file under the data folder, found {len(found)}.")
    return found[0]


def fitting_infos(allocation):
    infos = [p for p in allocation["people"] if p["role"] == "fitting"]
    if len(infos) != 48 or sorted(p["subject"] for p in infos) != allocation["fitting"]:
        raise SystemExit("ALLOCATION.json does not list the 48 fitting people; stop.")
    return infos


def load_people(args, keep_columns=False):
    """Build every fitting person from their count file with the C1 numbers (constants.S1)."""
    allocation = subjects.load_allocation()
    infos = fitting_infos(allocation)
    table = subjects.read_subject_table(args.subject_table, [p["subject"] for p in infos])
    people, columns = [], {}
    for info in infos:
        files = info["files"]["counts"]
        path = find_file(args.data, files["name"], files["sha256"])
        rec = rd.read_file(path, files["sha256"])
        people.append(fe.build_person(info["subject"], rec, table[info["subject"]]))
        if keep_columns:
            columns[info["subject"]] = rec.columns()
    return allocation, table, people, columns


def folds_of(allocation):
    return {int(f): list(members) for f, members in allocation["folds"].items()}


# ------------------------------------------------------------------ fitting helpers

class SlowFit(Exception):
    pass


def network_fit(kind, people, spec, seed, updates, batch, records, label, scaler):
    """One network fit under the slow-fit rule; appends its record."""
    limit = k.FIT_STOP_ABOVE_SECONDS[kind]
    record = {"label": label, "kind": kind, "spec": asdict(spec), "seed": seed, "updates": updates, "batch": batch,
              "limit_seconds": limit, "people": len(people), "started_utc": utc()}
    try:
        weights, seconds, scaler, model = ft.train_network(kind, people, spec, seed, updates, batch, limit, scaler)
    except ft.FitTooSlow:
        record.update(stopped=True, seconds=None, ended_utc=utc())
        records.append(record)
        raise SlowFit(label) from None
    record.update(stopped=False, seconds=seconds, ended_utc=utc(), weights=ft.n_weights(weights))
    records.append(record)
    return weights, model


def updates_and_batch(kind, args):
    if kind == "A2":
        return (args.updates_A2 or k.S1["updates"]["A2"]), k.A2_BATCH
    return (args.updates_A3 or k.S1["updates"]["A3"]), k.A3_BATCH


def person_errors(model_predict, people):
    return {p.subject: sel.mean_absolute_error(model_predict(p), p.y[p.common]) for p in people}


def environment():
    import torch
    return {"python": sys.version.split()[0], "numpy": np.__version__, "torch": torch.__version__,
            "torch_threads": torch.get_num_threads(), "cpu_affinity": sorted(os.sched_getaffinity(0)),
            "threads_environment": {name: os.environ.get(name) for name in
                                    ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "CUDA_VISIBLE_DEVICES")}}


# ------------------------------------------------------------------ stage: folds

def stage_folds(args):
    out = refuse_inside_repository(args.out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "FOLDS.json"
    if target.exists():
        raise SystemExit(f"Refused: {target} exists; the folds are fitted once.")
    started = time.perf_counter()
    allocation, _, people, _ = load_people(args)
    torch = ft.set_threads()
    eligible = sel.eligible(people)
    by_subject = {p.subject: p for p in eligible}
    folds = folds_of(allocation)
    errors = {}            # setting -> {subject: error}
    fold_models = {}       # fold -> description of the closed-form fits
    records = []           # network fit records
    weight_hashes = {}
    fold_people = {}
    result = {"schema": "chest-belly-airflow-s2-folds/1", "label": FOLD_LABEL, "started_utc": utc(),
              "environment": environment(), "people_built": len(people),
              "common_rows": {str(p.subject): p.n_common for p in people},
              "eligible": sorted(by_subject), "not_eligible": sorted(p.subject for p in people if p.subject not in by_subject)}

    def put(setting, errs):
        errors.setdefault(setting, {}).update(errs)

    put("R0", {p.subject: sel.mean_absolute_error(np.zeros(p.n_common), p.y[p.common]) for p in eligible})
    status = "complete"
    try:
        for fold in sorted(folds):
            held = [by_subject[s] for s in folds[fold] if s in by_subject]
            train = [p for p in eligible if p.subject not in set(folds[fold])]
            fold_people[str(fold)] = {"held_out": [p.subject for p in held], "fitted_on": [p.subject for p in train]}
            if not held:
                continue
            desc = {}
            for d in k.R1D_DELAYS:
                model = ft.fit_two_gains(train, d)
                put(f"R1d D={d}", person_errors(model.predict, held))
                if d == 0:
                    put("R1", person_errors(model.predict, held))
                    desc["R1_gains"] = model.gains.tolist()
            ridge = ft.fit_ridge(train, SPEC_A1)
            for pk, model in ridge.items():
                put(f"A1 k={pk:g}", person_errors(model.predict, held))
            desc["A1_offsets"] = {f"{pk:g}": m.offset for pk, m in ridge.items()}
            fold_models[str(fold)] = desc
            for kind, spec, setting in [("A2", spec_a2(s), f"A2 steps={s}") for s in k.A2_STEPS] + [("A3", SPEC_A3, "A3")]:
                updates, batch = updates_and_batch(kind, args)
                scaler = ft.fit_scaler(train, spec)
                label = f"fold {fold} {setting}"
                weights, _ = network_fit(kind, train, spec, k.FOLD_SEED, updates, batch, records, label, scaler)
                net = ft.Network(kind, spec, scaler, [weights], (k.FOLD_SEED,), updates, [records[-1]["seconds"]])
                put(setting, person_errors(net.predict, held))
                rel = f"fold-weights/fold-{fold}/{setting.replace(' ', '-').replace('=', '')}"
                weight_hashes.update(save_arrays(out, rel + "/scaler", scaler_arrays(scaler)))
                weight_hashes.update(save_arrays(out, rel + f"/seed-{k.FOLD_SEED}", weights))
                print(f"{utc()} {label}: {records[-1]['seconds']:.1f} s", flush=True)
    except SlowFit as slow:
        status = f"stopped by the slow-fit rule at {slow.args[0]}"

    result["fold_people"] = fold_people
    result["closed_form_fold_fits"] = fold_models
    result["network_fit_records"] = records
    result["fold_weight_files"] = weight_hashes
    result["status"] = status
    if status == "complete":
        fold_error = {setting: float(np.mean([errs[s] for s in sorted(errs)])) for setting, errs in errors.items()}
        for setting, errs in errors.items():
            if sorted(errs) != sorted(by_subject):
                raise SystemExit(f"{setting}: fold errors do not cover every eligible person; stop.")
        k_choice = sel.choose_k({pk: fold_error[f"A1 k={pk:g}"] for pk in k.A1_PENALTIES})
        h_choice = sel.choose_history({s: fold_error[f"A2 steps={s}"] for s in k.A2_STEPS})
        d_choice = sel.choose_delay({d: fold_error[f"R1d D={d}"] for d in k.R1D_DELAYS})
        candidates = {"A1": fold_error[f"A1 k={k_choice:g}"], "A2": fold_error[f"A2 steps={h_choice}"], "A3": fold_error["A3"]}
        mstar = sel.choose_mstar(candidates)
        lowest = min(candidates.values())
        result["fold_error"] = fold_error
        result["fold_table"] = {setting: {str(s): errs[s] for s in sorted(errs)} for setting, errs in errors.items()}
        result["choices"] = {
            "A1_k": k_choice, "A2_steps": h_choice, "R1d_D": d_choice,
            "candidate_fold_errors": candidates, "lowest_candidate_fold_error": lowest,
            "within_1_01_of_lowest": {c: bool(e <= k.MSTAR_TOLERANCE * lowest) for c, e in candidates.items()},
            "M*": mstar,
            "M*_setting": {"A1": f"A1 k={k_choice:g}", "A2": f"A2 steps={h_choice}", "A3": "A3"}[mstar],
        }
    result["seconds"] = time.perf_counter() - started
    result["ended_utc"] = utc()
    digest = write_json(target, result)
    print(json.dumps({key: result.get(key) for key in ("status", "choices", "fold_error")}, indent=1, default=_plain))
    print("FOLDS.json sha256", digest)
    return 0 if status == "complete" else SLOW_FIT_EXIT


# ------------------------------------------------------------------ stage: final

def stage_final(args):
    out = refuse_inside_repository(args.out)
    target = out / "FINAL.json"
    if target.exists():
        raise SystemExit(f"Refused: {target} exists; the final fits are made once.")
    folds = json.loads((out / "FOLDS.json").read_text(encoding="utf-8"))
    if folds.get("status") != "complete":
        raise SystemExit("The folds are not complete; stop.")
    choices = folds["choices"]
    started = time.perf_counter()
    _, _, people, _ = load_people(args)
    torch = ft.set_threads()
    eligible = sel.eligible(people)
    if sorted(p.subject for p in eligible) != folds["eligible"]:
        raise SystemExit("The eligible people differ from the folds; stop.")
    records, hashes, arms = [], {}, {}
    result = {"schema": "chest-belly-airflow-s2-final/1", "started_utc": utc(), "environment": environment(),
              "people_in_the_final_fits": [p.subject for p in eligible], "choices": choices}
    status = "complete"

    r1 = ft.fit_two_gains(eligible, 0)
    r1d = ft.fit_two_gains(eligible, choices["R1d_D"])
    hashes.update(save_arrays(out, "weights/R1", {"gains": r1.gains}))
    hashes.update(save_arrays(out, "weights/R1d", {"gains": r1d.gains}))
    arms["R1"] = {"kind": "two gains", "delay_rows": 0, "gains_L_per_s_per_mm": r1.gains.tolist(), "files": "weights/R1"}
    arms["R1d"] = {"kind": "two gains", "delay_rows": choices["R1d_D"], "gains_L_per_s_per_mm": r1d.gains.tolist(), "files": "weights/R1d"}

    def ridge_arm(name, spec):
        model = ft.fit_ridge(eligible, spec, penalties=(choices["A1_k"],))[choices["A1_k"]]
        hashes.update(save_arrays(out, f"weights/{name}/scaler", scaler_arrays(model.scaler)))
        hashes.update(save_arrays(out, f"weights/{name}/linear", {"weights": model.weights, "offset": np.array([model.offset])}))
        arms[name] = {"kind": "A1", "spec": asdict(spec), "penalty_k": choices["A1_k"], "files": f"weights/{name}"}

    export = {}

    def network_arm(name, kind, spec):
        updates, batch = updates_and_batch(kind, args)
        scaler = ft.fit_scaler(eligible, spec)
        hashes.update(save_arrays(out, f"weights/{name}/scaler", scaler_arrays(scaler)))
        export[name] = {}
        for seed in k.SEEDS:
            weights, model = network_fit(kind, eligible, spec, seed, updates, batch, records, f"final {name} seed {seed}", scaler)
            hashes.update(save_arrays(out, f"weights/{name}/seed-{seed}", weights))
            export[name][str(seed)] = export_check(kind, model, weights, spec, scaler, eligible)
            print(f"{utc()} final {name} seed {seed}: {records[-1]['seconds']:.1f} s; export {export[name][str(seed)]}", flush=True)
        arms[name] = {"kind": kind, "spec": asdict(spec), "seeds": list(k.SEEDS), "updates": updates, "batch": batch, "files": f"weights/{name}"}

    try:
        ridge_arm("A1", SPEC_A1)
        network_arm("A2", "A2", spec_a2(choices["A2_steps"]))
        network_arm("A3", "A3", SPEC_A3)
        mstar = choices["M*"]
        mstar_spec = {"A1": SPEC_A1, "A2": spec_a2(choices["A2_steps"]), "A3": SPEC_A3}[mstar]
        twins = {}
        for twin in TWINS:
            if twin == "C-nosize" and mstar == "A1":
                twins[twin] = "does not apply: M* is A1, which has no size block (section 11)"
                continue
            spec = twin_spec(mstar_spec, twin)
            if mstar == "A1":
                ridge_arm(twin, spec)
            else:
                network_arm(twin, mstar, spec)
            twins[twin] = arms[twin]
        result["twins_of_M*"] = {"M*": mstar, "twins": twins}
    except SlowFit as slow:
        status = f"stopped by the slow-fit rule at {slow.args[0]}"

    u1 = {}
    for p in people:
        rule = ft.fit_person_rule(p)
        u1[str(p.subject)] = None if rule is None else {"gains": rule.gains.tolist(), "offset": rule.offset, "rows_used": rule.rows_used}
    result["U1_fitting_people"] = u1
    result["U1_not_available"] = sorted(int(s) for s, v in u1.items() if v is None)
    result["arms"] = arms
    result["network_fit_records"] = records
    result["export_check"] = export
    result["weight_files"] = hashes
    result["status"] = status
    result["seconds"] = time.perf_counter() - started
    result["ended_utc"] = utc()
    digest = write_json(target, result)
    print(json.dumps({"status": status, "arms": list(arms), "export_check": export}, indent=1, default=_plain))
    print("FINAL.json sha256", digest)
    return 0 if status == "complete" else SLOW_FIT_EXIT


def export_check(kind, model_forward, weights, spec, scaler, people, every=25):
    """NumPy forward pass against the library (section 12) on every 25th common row of each person
    of the fit: in 64-bit (the check, limit 0.00001 L/s) and, for the record, against the library's
    32-bit model as fitted. Outputs are compared with each other only, never with a target."""
    import torch
    model, _ = model_forward
    tapes, blocks = [], []
    for p in people:
        t, b = ft.scaled_inputs(p, spec, scaler, p.common_rows[::every])
        tapes.append(t)
        blocks.append(b)
    tape, block = np.concatenate(tapes), np.concatenate(blocks)
    with torch.no_grad():
        t32 = torch.from_numpy(np.ascontiguousarray(tape, dtype=np.float32))
        b32 = torch.from_numpy(np.ascontiguousarray(block, dtype=np.float32))
        if kind == "A2":
            ref32 = model(torch.cat([t32.reshape(t32.shape[0], -1), b32], dim=1))[:, 0].double().numpy()
        else:
            ref32 = model(t32, b32)[:, 0].double().numpy()
    largest64 = ft.check_export(model_forward, kind, weights, tape, block)
    numpy_out = ft.numpy_forward(kind, weights, tape, block)
    return {"rows": int(tape.shape[0]), "largest_difference_64_bit_L_per_s": largest64,
            "largest_difference_32_bit_model_L_per_s": float(np.max(np.abs(ref32 - numpy_out))),
            "passed": bool(largest64 <= k.EXPORT_TOLERANCE)}


# ------------------------------------------------------------------ stage: gates

def load_arm(out, final, name):
    arm = final["arms"][name]
    files = arm["files"]
    if arm["kind"] == "two gains":
        return ft.TwoGains(load_arrays(out, files)["gains"], arm["delay_rows"])
    spec = fe.InputSpec(**arm["spec"])
    scaler = scaler_from(load_arrays(out, files + "/scaler"))
    if arm["kind"] == "A1":
        linear = load_arrays(out, files + "/linear")
        return ft.Ridge(spec, scaler, linear["weights"], float(linear["offset"][0]), arm["penalty_k"])
    weights = [load_arrays(out, files + f"/seed-{seed}") for seed in arm["seeds"]]
    return ft.Network(arm["kind"], spec, scaler, weights, tuple(arm["seeds"]), arm["updates"], [])


def check_weight_files(out, hashes):
    bad = [rel for rel, digest in hashes.items() if sha256_bytes((out / rel).read_bytes()) != digest]
    if bad:
        raise SystemExit(f"Weight files differ from their record: {bad[:5]}; stop.")


def stage_gates(args):
    out = refuse_inside_repository(args.out)
    target = out / "GATES.json"
    if target.exists():
        raise SystemExit(f"Refused: {target} exists; the gates are run once.")
    folds = json.loads((out / "FOLDS.json").read_text(encoding="utf-8"))
    final = json.loads((out / "FINAL.json").read_text(encoding="utf-8"))
    if folds.get("status") != "complete" or final.get("status") != "complete":
        raise SystemExit("The folds or the final fits are not complete; stop.")
    check_weight_files(out, final["weight_files"])
    started = time.perf_counter()
    _, table, people, columns = load_people(args, keep_columns=True)
    ft.set_threads()
    eligible = sel.eligible(people)
    fitting = [p.subject for p in people]
    choices = folds["choices"]
    mstar = choices["M*"]
    models = {name: load_arm(out, final, name) for name in final["arms"]}
    result = {"schema": "chest-belly-airflow-s2-gates/1", "started_utc": utc(), "environment": environment(),
              "M*": mstar, "folds_json_sha256": sha256_bytes((out / "FOLDS.json").read_bytes()),
              "final_json_sha256": sha256_bytes((out / "FINAL.json").read_bytes())}

    # Sensitivity gate (graft 3): R1 by the folds and U1 against R0, on the primary target.
    table_r0 = {int(s): v for s, v in folds["fold_table"]["R0"].items()}
    table_r1 = {int(s): v for s, v in folds["fold_table"]["R1"].items()}
    u1_errors = {}
    for p in eligible:
        rule = ft.fit_person_rule(p)
        if rule is not None:
            u1_errors[p.subject] = sel.mean_absolute_error(rule.predict(p), p.y[p.common])
    sensitivity = gates.sensitivity_gate(table_r1, u1_errors, table_r0, fitting)
    sensitivity.update(
        people_scored=len(eligible), fitting_people=len(fitting),
        R1_not_beating_R0=sorted(s for s in fitting if not (s in table_r1 and table_r1[s] < table_r0.get(s, -1))),
        U1_not_beating_R0=sorted(s for s in fitting if not (s in u1_errors and u1_errors[s] < table_r0.get(s, -1))),
        U1_errors={str(s): v for s, v in sorted(u1_errors.items())},
    )
    result["sensitivity_gate"] = sensitivity

    # Expected half-width and detectable effect (graft 4, correction 10), s with n - 1.
    setting = choices["M*_setting"]
    fold_m = {int(s): v for s, v in folds["fold_table"][setting].items()}
    d_v1 = {s: scoring.effect(fold_m[s], table_r1[s]) for s in sorted(table_r1)}
    half_v1, s_v1 = gates.expected_half_width(list(d_v1.values()))
    detect = gates.detectable_effect(list(d_v1.values()))
    in_sample_m = {p.subject: sel.mean_absolute_error(models[mstar].predict(p), p.y[p.common]) for p in eligible}
    in_sample_stale = {p.subject: sel.mean_absolute_error(models["C-stale"].predict(p), p.y[p.common]) for p in eligible}
    d_v2 = {s: scoring.effect(in_sample_m[s], in_sample_stale[s]) for s in sorted(in_sample_m)}
    half_v2, s_v2 = gates.expected_half_width(list(d_v2.values()))
    result["expected_half_width"] = {
        "V1": {"d_from": f"fold estimates of M* ({setting}) and R1", "n": len(d_v1), "mean_d": float(np.mean(list(d_v1.values()))),
               "s": s_v1, "half_width": half_v1, "threshold": k.THRESHOLDS["V1"], "above_threshold": bool(half_v1 > k.THRESHOLDS["V1"]),
               "d": {str(s): v for s, v in d_v1.items()}},
        "V2": {"d_from": "final M* and final C-stale on the fitting people", "label": "in-sample", "n": len(d_v2),
               "mean_d": float(np.mean(list(d_v2.values()))), "s": s_v2, "half_width": half_v2, "threshold": k.THRESHOLDS["V2"],
               "above_threshold": bool(half_v2 > k.THRESHOLDS["V2"]), "d": {str(s): v for s, v in d_v2.items()},
               "errors_M*_in_sample": {str(s): v for s, v in in_sample_m.items()},
               "errors_C-stale_in_sample": {str(s): v for s, v in in_sample_stale.items()}},
    }
    result["detectable_effect_V1"] = dict(detect, factor=k.DETECTABLE_FACTOR, limit=k.DETECTABLE_LIMIT)

    # Causality test on every fitting person who has common rows, for every arm.
    specs = [SPEC_A1] + [spec_a2(s) for s in k.A2_STEPS] + [SPEC_A3]
    specs += [fe.InputSpec(**final["arms"][t]["spec"]) for t in TWINS if t in final["arms"]]
    causality = {}
    worst_in, worst_out, failed = 0.0, 0.0, []
    for p in people:
        arms = {name: (lambda m: (lambda person, rows: m.predict(person, rows)))(m) for name, m in models.items()}
        arms["R0"] = lambda person, rows: np.zeros(len(rows))
        rule = ft.fit_person_rule(p)
        if rule is not None:
            arms["U1"] = lambda person, rows, rule=rule: rule.predict(person, rows)
            arms["U1 raw form"] = lambda person, rows, rule=rule: rule.predict(person, rows, raw=True)
        t0 = time.perf_counter()
        res = gates.causality_test(p, columns[p.subject], table[p.subject], specs, arms)
        res["arms"] = sorted(arms)
        res["seconds"] = time.perf_counter() - t0
        causality[str(p.subject)] = res
        worst_in = max(worst_in, res["largest_input_change"])
        worst_out = max(worst_out, res["largest_output_change_L_per_s"])
        if not res["passed"]:
            failed.append(p.subject)
        print(f"{utc()} causality person {p.subject}: {res['rows']} rows, passed {res['passed']}, {res['seconds']:.1f} s", flush=True)
    result["causality_test"] = {
        "people": len(people), "people_with_common_rows_tested": sum(1 for r in causality.values() if r["rows"]),
        "people_without_common_rows": sorted(int(s) for s, r in causality.items() if r["rows"] == 0),
        "rows_tested": int(sum(r["rows"] for r in causality.values())),
        "tolerance_inputs": k.CAUSALITY_TOLERANCE_INPUTS, "tolerance_outputs_L_per_s": k.CAUSALITY_TOLERANCE_OUTPUTS,
        "largest_input_change": worst_in, "largest_output_change_L_per_s": worst_out,
        "people_failed": failed, "passed": not failed, "per_person": causality,
    }

    # Fit times under the slow-fit rule (section 19).
    fits = folds["network_fit_records"] + final["network_fit_records"]
    result["fit_times"] = {
        "network_fits": len(fits), "stopped": [f["label"] for f in fits if f["stopped"]],
        "largest_seconds": {kind: max([f["seconds"] for f in fits if f["kind"] == kind] or [0.0]) for kind in ("A2", "A3")},
        "limits_seconds": k.FIT_STOP_ABOVE_SECONDS, "budget": 36,
    }
    export_ok = all(v["passed"] for arm in final["export_check"].values() for v in arm.values())
    result["export_check_passed"] = export_ok
    result["outcome"] = {
        "causality_test_passed": result["causality_test"]["passed"],
        "sensitivity_gate_passed": sensitivity["passed"],
        "detectable_effect_return_to_the_lead": detect["return_to_the_lead"],
        "no_fit_stopped": not result["fit_times"]["stopped"],
        "export_check_passed": export_ok,
    }
    result["outcome"]["all_gates_passed"] = bool(
        result["outcome"]["causality_test_passed"] and sensitivity["passed"] and not detect["return_to_the_lead"]
        and result["outcome"]["no_fit_stopped"] and export_ok)
    result["seconds"] = time.perf_counter() - started
    result["ended_utc"] = utc()
    digest = write_json(target, result)
    summary = {key: result[key] for key in ("outcome", "sensitivity_gate", "detectable_effect_V1", "fit_times")}
    summary["sensitivity_gate"] = {key: v for key, v in sensitivity.items() if key != "U1_errors"}
    summary["expected_half_width"] = {v: {key: x for key, x in result["expected_half_width"][v].items() if key not in ("d", "errors_M*_in_sample", "errors_C-stale_in_sample")} for v in ("V1", "V2")}
    summary["causality_test"] = {key: v for key, v in result["causality_test"].items() if key != "per_person"}
    print(json.dumps(summary, indent=1, default=_plain))
    print("GATES.json sha256", digest)
    return 0 if result["outcome"]["all_gates_passed"] else 6


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("folds", "final", "gates"):
        p = sub.add_parser(name)
        p.add_argument("--data", required=True)
        p.add_argument("--subject-table", required=True)
        p.add_argument("--out", required=True)
        p.add_argument("--updates-A2", dest="updates_A2", type=int, default=None,
                       help="only after the slow-fit rule has halved A2 (a numbered deviation)")
        p.add_argument("--updates-A3", dest="updates_A3", type=int, default=None,
                       help="only after the slow-fit rule has halved A3 (a numbered deviation)")
    args = parser.parse_args()
    for kind, value in (("A2", args.updates_A2), ("A3", args.updates_A3)):
        if value is not None and value != k.UPDATES_AFTER_THE_CUT[kind]:
            parser.error(f"--updates-{kind} may only be {k.UPDATES_AFTER_THE_CUT[kind]} (section 19)")
    return {"folds": stage_folds, "final": stage_final, "gates": stage_gates}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
