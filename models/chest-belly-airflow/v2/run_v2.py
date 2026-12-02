#!/usr/bin/env python3
"""Stages of protocol version 2 of the chest-belly-airflow study (PROTOCOL-V2.md sections 14 and 15).

Usage (isolated mode; CPUs 8 to 15 and 8 threads for every stage that reads a recording):

    python3 -I -B run_v2.py weights --s2 S2DIR
    taskset -c 8-15 python3 -I -B run_v2.py P --data D1DIR --subject-table PATH --s2 S2DIR \
        --extra-scores EXTRA-SCORES.json --out OUT
    python3 -I -B run_v2.py reset-P --p-record OUT/P-RECORD.json
    python3 -I -B run_v2.py freeze --p-record OUT/P-RECORD.json --lead-decisions FILE
    taskset -c 8-15 python3 -I -B run_v2.py S3 --data D2DIR --subject-table PATH --out OUT3
    taskset -c 8-15 python3 -I -B run_v2.py S4 --s3 OUT3 --subject-table PATH --out OUT4

weights  copies version 1's frozen final weights and fold A3 weights from S2DIR/run into this
         folder (weights/, fold-weights/), each checked against run/FINAL.json and run/FOLDS.json,
         writes the fold R1 gains from run/FOLDS.json, and lists every file's SHA-256 in
         WEIGHTS-SHA256.json. Fitting people only; no recording is read.
P        stage P on the fitting people (P1 to P7). The closed-form descriptive fits and
         PLANNING-VALUES.json are written first into OUT/stage-P-files; only if every check
         passes are they copied into this folder (weights/descriptive/, PLANNING-VALUES.json, and
         the fits added to WEIGHTS-SHA256.json). P-RECORD.json goes into OUT either way. Exit
         status 0 only if every check passes; otherwise there is no seal, nothing in this folder
         has changed, and stage P is run again from the start with a new OUT after the fix.
reset-P  removes what a passed stage P copied into this folder, so that stage P can be run again
         from the start after a later fix; it restores WEIGHTS-SHA256.json to the bytes recorded
         at the start of that stage P. Refused once FREEZE.json exists.
freeze   writes FREEZE.json (schema interoceptomics-freeze/2) in this folder for seal C0v2,
         after checking it, only if stage P passed with this code, these three protocol files,
         these weights and these planning values, and recorded the pinned versions of Python,
         NumPy and PyTorch (section 18); FREEZE.json copies those versions.
S3       after D2, on the test people: checks FREEZE.json against this folder (protocol, code,
         weights, planning values), pre-use checks and reading, the quality report (written and
         hashed before any estimate), the causality test, and the estimates of every arm. Writes
         QUALITY-REPORT.json and SCORE-LOCK.json in this folder and the estimates in OUT3. No error
         is computed.
S4       only once QUALITY-REPORT.json, SCORE-LOCK.json and FREEZE.json are on the public main
         branch (seal C3v2), asked of the public repository with one git ls-remote: checks
         FREEZE.json against this folder and every estimate file against the score lock, computes
         every error, both verdicts, version 1's statistic under version 1's rule and the rows of
         sections 10 to 12, and writes results.json once, with the label that FREEZE.json records.

S2DIR is version 1's private S2 folder (FOLD-TABLES.json and run/). OUT, OUT3 and OUT4 must lie
outside this repository. Nothing here fits a network.
"""

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_name, "8")

import numpy as np  # noqa: E402

import fetch  # noqa: E402  (the gate helpers of this folder's downloader)
from v2lib import arms  # noqa: E402
from v2lib import constants as k  # noqa: E402
from v2lib import results  # noqa: E402
from v2lib import statistics as st  # noqa: E402
from v2lib import v1code  # noqa: E402
from v2lib.v1code import fe, ft, gates1, k1, rd, run_s2, sc1, sj  # noqa: E402

if Path(fetch.__file__).resolve() != HERE / "fetch.py":
    raise SystemExit(f"fetch was imported from {fetch.__file__}, not from this folder; stop.")

FAILED = 6
TESTS_FOLDER = "tests_v2"
P_RECORD = "P-RECORD.json"
PLANNING_VALUES = "PLANNING-VALUES.json"
QUALITY_REPORT = "QUALITY-REPORT.json"
SCORE_LOCK = "SCORE-LOCK.json"
RESULTS = "results.json"
STAGING = "stage-P-files"
DESCRIPTIVE_PREFIX = "weights/descriptive/"
DESCRIPTIVE_NOTE = "Closed-form descriptive fits of stage P6 on the 41 fitting people with at least 15,000 common rows."


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def write_json(path, value, overwrite=False):
    path = Path(path)
    if path.exists() and not overwrite:
        raise SystemExit(f"Refused: {path} exists; it is written once.")
    data = (json.dumps(value, indent=1, default=run_s2._plain) + "\n").encode("utf-8")
    path.write_bytes(data)
    return sha256_bytes(data)


def save_npy(root, relative, arrays):
    """One .npy file per array, dtype kept (no object arrays; np.save writes no time stamp)."""
    directory = Path(root) / relative
    directory.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for name, value in arrays.items():
        value = np.ascontiguousarray(np.asarray(value))
        if value.dtype == object:
            raise ValueError(f"{name}: object arrays are not written")
        path = directory / f"{name}.npy"
        np.save(path, value, allow_pickle=False)
        hashes[f"{relative}/{name}.npy"] = sha256_file(path)
    return hashes


def environment():
    return {"python": sys.version.split()[0], "numpy": np.__version__,
            "cpu_affinity": sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
            "threads_environment": {name: os.environ.get(name) for name in
                                    ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")}}


def code_hashes():
    """SHA-256 of every code file of version 2 in this folder."""
    files = [HERE / "fetch.py", HERE / "run_v2.py"] + sorted((HERE / "v2lib").glob("*.py")) + sorted((HERE / TESTS_FOLDER).glob("*.py"))
    return {p.relative_to(HERE).as_posix(): sha256_file(p) for p in files}


def protocol_hashes():
    """SHA-256 of the three protocol files in this folder. Stage P records them (its tests read
    PROTOCOL-V2.json), and the freeze is written only if they are still the same (section 14)."""
    return {name: sha256_file(HERE / name) for name in k.PROTOCOL_FILES}


def pinned_files():
    """What stage P pins: every code file and the three protocol files, with their SHA-256."""
    return {"code_sha256": code_hashes(), "protocol_sha256": protocol_hashes()}


def pins_of_the_run(at_start):
    """The pinned files at the end of stage P, and whether they are those of its start. A file that
    changed while the checks ran was not the file every check ran with, so the run does not pass."""
    at_end = pinned_files()
    return dict(at_end, pinned_files_unchanged_during_the_run=at_end == at_start)


# ------------------------------------------------------------------ stage: weights


def check_v1_records(s2dir):
    problems = []
    for rel, digest in k.V1_RUN_SHA256.items():
        path = Path(s2dir) / rel
        if not path.is_file() or sha256_file(path) != digest:
            problems.append(rel)
    return problems


def stage_weights(args):
    s2dir = Path(args.s2)
    problems = check_v1_records(s2dir)
    if problems:
        raise SystemExit(f"Version 1 records differ from their pins: {problems}; stop.")
    final = json.loads((s2dir / "run/FINAL.json").read_text(encoding="utf-8"))
    folds = json.loads((s2dir / "run/FOLDS.json").read_text(encoding="utf-8"))
    differences = arms.same_as_final(final["arms"])
    if differences:
        raise SystemExit(f"run/FINAL.json describes these arms differently: {differences}; stop.")
    if tuple(final["arms"]["R1"]["gains_L_per_s_per_mm"]) != k.R1_GAINS:
        raise SystemExit("R1's gains in run/FINAL.json are not the frozen gains; stop.")
    for name in ("weights", "fold-weights", arms.WEIGHTS_LIST):
        if (HERE / name).exists():
            raise SystemExit(f"Refused: {name} exists in this folder; the weights are copied once.")
    listed = {}
    sources = list(final["weight_files"].items()) + [(rel, d) for rel, d in folds["fold_weight_files"].items() if "/A3/" in rel]
    for rel, digest in sources:
        data = (s2dir / "run" / rel).read_bytes()
        if sha256_bytes(data) != digest:
            raise SystemExit(f"{rel} differs from its record; stop.")
        target = HERE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        listed[rel] = digest
    for fold in arms.FOLDS:
        gains = np.array(folds["closed_form_fold_fits"][str(fold)]["R1_gains"], dtype=np.float64)
        listed.update(run_s2.save_arrays(HERE, f"fold-weights/fold-{fold}/R1", {"gains": gains}))
    document = {"schema": "chest-belly-airflow-v2-weights/1",
                "what": "Version 1's final weights of every frozen arm (run/FINAL.json), the fold A3 weights "
                        "(run/FOLDS.json) and the fold R1 gains written from run/FOLDS.json; fitting people only.",
                "sources_sha256": {rel: k.V1_RUN_SHA256[rel] for rel in ("run/FINAL.json", "run/FOLDS.json")},
                "files": dict(sorted(listed.items()))}
    digest = write_json(HERE / arms.WEIGHTS_LIST, document)
    print(f"{len(listed)} weight files copied and listed; {arms.WEIGHTS_LIST} sha256 {digest}")
    return 0


# ------------------------------------------------------------------ stage P


def torch_model(torch, kind, spec, weights):
    if kind == "A2":
        model = ft.small_network(torch, spec.n_inputs())
    else:
        model = ft.sequence_network(torch, len(spec.tape_index()), len(spec.level_index()) + len(spec.size_index()))
    model = model.double()
    model.load_state_dict({name: torch.from_numpy(np.ascontiguousarray(v, dtype=np.float64)) for name, v in weights.items()})
    return model


def export_check(models, people, every=25):
    """P4: NumPy forward pass against the library (64-bit), every 25th common row of each person."""
    torch = ft.set_threads()
    out = {}
    for name in k.FROZEN_NETWORK_ARMS:
        net = models[name]
        tapes, blocks = [], []
        for p in people:
            t, b = ft.scaled_inputs(p, net.spec, net.scaler, p.common_rows[::every])
            tapes.append(t)
            blocks.append(b)
        tape, block = np.concatenate(tapes), np.concatenate(blocks)
        out[name] = {}
        for seed, w in zip(net.seeds, net.weights):
            model = torch_model(torch, net.kind, net.spec, w)
            out[name][str(seed)] = ft.check_export((model, None), net.kind, w, tape, block)
    largest = max(v for arm in out.values() for v in arm.values())
    return {"torch": str(torch.__version__), "rows_every": every, "largest_difference_L_per_s": largest, "per_arm_seed": out,
            "passed": bool(largest <= k.EXPORT_TOLERANCE_L_PER_S)}


def causality_arms(models, descriptive, person):
    """Every arm of version 2 as a callable(person, rows) for version 1's causality test."""
    calls = {name: (lambda m: (lambda p, rows: m.predict(p, rows)))(models[name])
             for name in ("R1", "R1d", "A1", "A2", "M*", "C-stale", "C-nosize", "chest-only", "belly-only")}
    calls["R0"] = lambda p, rows: np.zeros(len(rows))
    rule = ft.fit_person_rule(person)
    if rule is not None:
        calls["U1"] = lambda p, rows, rule=rule: rule.predict(p, rows)
        calls["U1 raw form"] = lambda p, rows, rule=rule: rule.predict(p, rows, raw=True)
    for form, fitted in descriptive.items():
        for arm, model in fitted.items():
            calls[f"{form} {arm}"] = (lambda m: (lambda p, rows: m.predict(p, rows)))(model)
    return calls


def input_specs(models):
    return [models["A1"].spec] + [models[name].spec for name in k.FROZEN_NETWORK_ARMS]


def run_causality(people, columns, table, models, descriptive):
    per, worst_in, worst_out, failed = {}, 0.0, 0.0, []
    specs = input_specs(models)
    for p in people:
        if p.n_common == 0:
            per[str(p.subject)] = {"rows": 0}
            continue
        t0 = time.perf_counter()
        res = gates1.causality_test(p, columns[p.subject], table[p.subject], specs, causality_arms(models, descriptive, p))
        res["seconds"] = time.perf_counter() - t0
        per[str(p.subject)] = res
        worst_in = max(worst_in, res["largest_input_change"])
        worst_out = max(worst_out, res["largest_output_change_L_per_s"])
        if not res["passed"]:
            failed.append(p.subject)
        print(f"{utc()} causality person {p.subject}: {res['rows']} rows, passed {res['passed']}", flush=True)
    tested = [s for s, r in per.items() if r["rows"]]
    return {"people_tested": len(tested), "rows_tested": int(sum(r["rows"] for r in per.values())),
            "largest_input_change": worst_in, "largest_output_change_L_per_s": worst_out,
            "people_failed": failed, "passed": not failed and bool(tested), "per_person": per}


def mae(prediction, target):
    return float(np.mean(np.abs(np.asarray(prediction) - np.asarray(target))))


def stage_p_leftovers():
    """What an earlier stage P left in this folder (empty when the folder is as stage weights left it)."""
    found = []
    if (HERE / DESCRIPTIVE_PREFIX).exists():
        found.append(DESCRIPTIVE_PREFIX)
    if (HERE / PLANNING_VALUES).exists():
        found.append(PLANNING_VALUES)
    if (HERE / arms.WEIGHTS_LIST).is_file():
        listed = json.loads((HERE / arms.WEIGHTS_LIST).read_text(encoding="utf-8"))
        if "descriptive_fits" in listed or any(rel.startswith(DESCRIPTIVE_PREFIX) for rel in listed.get("files", {})):
            found.append(f"descriptive fits listed in {arms.WEIGHTS_LIST}")
    return found


def install_stage_p_files(staging, added):
    """After P1 to P7 have all passed: copy the descriptive fits and PLANNING-VALUES.json from the
    staging folder into this folder, each checked by its SHA-256, and add the fits to
    WEIGHTS-SHA256.json. Until this point stage P writes nothing into this folder."""
    staging = Path(staging)
    leftovers = stage_p_leftovers()
    if leftovers:
        raise SystemExit(f"Refused: {leftovers} already in this folder; stop.")
    files = {}
    for rel, digest in sorted(added.items()):
        if not rel.startswith(DESCRIPTIVE_PREFIX):
            raise SystemExit(f"{rel} is not a descriptive fit; stop.")
        files[rel] = (staging / rel).read_bytes()
        if sha256_bytes(files[rel]) != digest:
            raise SystemExit(f"{rel} in the staging folder differs from its SHA-256; nothing was copied.")
    if not (staging / PLANNING_VALUES).is_file():
        raise SystemExit(f"{PLANNING_VALUES} is missing from the staging folder; nothing was copied.")
    for rel, data in files.items():
        target = HERE / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    problems = arms.check_files(HERE, added, under=(DESCRIPTIVE_PREFIX.rstrip("/"),))
    if problems:
        raise SystemExit(f"The copied descriptive fits differ: {problems[:5]}; stop.")
    weights_doc = json.loads((HERE / arms.WEIGHTS_LIST).read_text(encoding="utf-8"))
    weights_doc["files"] = dict(sorted(dict(weights_doc["files"], **added).items()))
    weights_doc["descriptive_fits"] = DESCRIPTIVE_NOTE
    list_digest = write_json(HERE / arms.WEIGHTS_LIST, weights_doc, overwrite=True)
    planning = (staging / PLANNING_VALUES).read_bytes()
    (HERE / PLANNING_VALUES).write_bytes(planning)
    return {"weights_list_sha256": list_digest, "planning_values_sha256": sha256_bytes(planning)}


def stage_reset_p(args):
    """Removes what a passed stage P copied into this folder (weights/descriptive/,
    PLANNING-VALUES.json and the fits' entries in WEIGHTS-SHA256.json), so that stage P can run
    again from the start after a later fix. WEIGHTS-SHA256.json must come back to the bytes that
    the P-RECORD.json of that run recorded at its start; otherwise nothing is removed."""
    if (HERE / "FREEZE.json").exists():
        raise SystemExit("Refused: FREEZE.json exists; after the freeze, stage P's files are not removed.")
    p_record = json.loads(Path(args.p_record).read_text(encoding="utf-8"))
    at_start = p_record.get("weights_list_sha256_at_start")
    if not at_start:
        raise SystemExit("That P-RECORD.json does not record WEIGHTS-SHA256.json at its start; nothing removed.")
    weights_doc = json.loads((HERE / arms.WEIGHTS_LIST).read_text(encoding="utf-8"))
    weights_doc["files"] = {rel: d for rel, d in weights_doc["files"].items() if not rel.startswith(DESCRIPTIVE_PREFIX)}
    weights_doc.pop("descriptive_fits", None)
    data = (json.dumps(weights_doc, indent=1, default=run_s2._plain) + "\n").encode("utf-8")
    if sha256_bytes(data) != at_start:
        raise SystemExit("WEIGHTS-SHA256.json would not come back to its bytes at the start of that stage P; "
                         "nothing removed.")
    if (HERE / DESCRIPTIVE_PREFIX).exists():
        shutil.rmtree(HERE / DESCRIPTIVE_PREFIX)
    if (HERE / PLANNING_VALUES).exists():
        (HERE / PLANNING_VALUES).unlink()
    (HERE / arms.WEIGHTS_LIST).write_bytes(data)
    print(f"Stage P's files removed; {arms.WEIGHTS_LIST} sha256 {at_start}, as at the start of that stage P.")
    return 0


def stage_p(args):
    out = run_s2.refuse_inside_repository(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / P_RECORD).exists():
        raise SystemExit(f"Refused: {out / P_RECORD} exists; stage P is run once per attempt, each with a new OUT.")
    staging = out / STAGING
    if staging.exists():
        raise SystemExit(f"Refused: {staging} exists; use a new OUT.")
    leftovers = stage_p_leftovers()
    if leftovers:
        raise SystemExit(f"Refused: an earlier stage P left {leftovers} in this folder; run "
                         "'run_v2.py reset-P --p-record <that run's P-RECORD.json>' first.")
    s2dir = Path(args.s2)
    at_start = pinned_files()
    record = {"schema": "chest-belly-airflow-v2-stage-P/1", "label": "Stage P on fitting people only; no test person.",
              "started_utc": utc(), "environment": environment(),
              "weights_list_sha256_at_start": sha256_file(HERE / arms.WEIGHTS_LIST)}
    checks = {}

    # P1 identity
    p1 = {"v1_records_differing": check_v1_records(s2dir)}
    final = json.loads((s2dir / "run/FINAL.json").read_text(encoding="utf-8"))
    folds = json.loads((s2dir / "run/FOLDS.json").read_text(encoding="utf-8"))
    hashes = arms.read_hash_list(HERE)
    recorded = dict(final["weight_files"], **folds["fold_weight_files"])
    p1["weight_files_differing"] = arms.check_files(HERE, hashes)
    p1["listed_hash_not_the_v1_record"] = sorted(rel for rel, d in hashes.items() if rel in recorded and recorded[rel] != d)
    p1["v1_records_not_listed"] = sorted(rel for rel in final["weight_files"] if rel not in hashes)
    p1["arms_described_differently"] = arms.same_as_final(final["arms"])
    p1["R1_gains_in_FINAL"] = final["arms"]["R1"]["gains_L_per_s_per_mm"]
    p1["allocation_equal_to_v1"] = (HERE / "ALLOCATION.json").read_bytes() == (v1code.V1_FOLDER / "ALLOCATION.json").read_bytes()
    p1["v1_code_differing"] = v1code.changed_files()
    p1["passed"] = (not p1["v1_records_differing"] and not p1["weight_files_differing"] and not p1["listed_hash_not_the_v1_record"]
                    and not p1["v1_records_not_listed"] and not p1["arms_described_differently"]
                    and tuple(p1["R1_gains_in_FINAL"]) == k.R1_GAINS and p1["allocation_equal_to_v1"] and not p1["v1_code_differing"])
    checks["P1"] = p1
    if not p1["passed"]:
        record["checks"] = checks
        record["all_passed"] = False
        write_json(out / P_RECORD, record)
        print(json.dumps(p1, indent=1))
        return FAILED
    models = arms.load_frozen(HERE, {rel: d for rel, d in hashes.items() if rel.startswith("weights/")})

    # Fitting people, read with version 1's rules and S1 numbers.
    allocation, table, people, columns = run_s2.load_people(args, keep_columns=True)
    fold_of = {s: int(f) for f, members in allocation["folds"].items() for s in members}
    fitted41 = [p for p in people if arms.eligible_for_fitting(p)]
    scored46 = [p for p in people if arms.eligible_for_scoring(p)]
    fitted_ids = {p.subject for p in fitted41}
    record["people"] = {"fitting": len(people), "with_15000_common_rows": [p.subject for p in fitted41],
                        "with_3000_common_rows": [p.subject for p in scored46],
                        "common_rows": {str(p.subject): p.n_common for p in people}}

    # P2 reproduction
    gates = json.loads((s2dir / "run/GATES.json").read_text(encoding="utf-8"))
    tables = json.loads((s2dir / "FOLD-TABLES.json").read_text(encoding="utf-8"))["per_person_L_per_s"]
    want_m = gates["expected_half_width"]["V2"]["errors_M*_in_sample"]
    want_s = gates["expected_half_width"]["V2"]["errors_C-stale_in_sample"]
    worst = 0.0
    p2 = {"in_sample": {}, "fold": {}}
    fold_models = {f: arms.load_fold_arms(HERE, f) for f in arms.FOLDS}
    fold_errors = {}
    for p in scored46:
        y = p.y[p.common]
        fm = fold_models[fold_of[p.subject]]
        e = {"R0": mae(np.zeros(y.size), y), "R1": mae(fm["R1"].predict(p), y), "A3": mae(fm["A3"].predict(p), y)}
        fold_errors[p.subject] = e
        if p.subject in fitted_ids:
            got = {"M*": mae(models["M*"].predict(p), y), "C-stale": mae(models["C-stale"].predict(p), y)}
            diff_in = max(abs(got["M*"] - want_m[str(p.subject)]), abs(got["C-stale"] - want_s[str(p.subject)]))
            diff_fold = max(abs(e[a] - tables[a][str(p.subject)]) for a in ("R0", "R1", "A3"))
            p2["in_sample"][str(p.subject)] = diff_in
            p2["fold"][str(p.subject)] = diff_fold
            worst = max(worst, diff_in, diff_fold)
    p2["people"] = len(p2["fold"])
    p2["largest_difference_L_per_s"] = worst
    p2["passed"] = bool(p2["people"] == len(fitted41) == len(want_m) and worst <= k.REPRODUCTION_TOLERANCE_L_PER_S)
    checks["P2"] = p2
    print(f"{utc()} P2 largest difference {worst:.3g} L/s, passed {p2['passed']}", flush=True)

    # P3 statistics code on invented data
    done = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", TESTS_FOLDER, "-t", "."],
                          cwd=HERE, capture_output=True, text=True, check=False)
    checks["P3"] = {"command": f"python3 -I -B -m unittest discover -s {TESTS_FOLDER} -t .", "exit_status": done.returncode,
                    "last_lines": done.stderr.strip().splitlines()[-3:], "passed": done.returncode == 0}
    print(f"{utc()} P3 passed {checks['P3']['passed']}", flush=True)

    # P4 export check, with the version of the library it compares against (section 18)
    checks["P4"] = export_check(models, fitted41)
    record["environment"]["torch"] = checks["P4"]["torch"]
    print(f"{utc()} P4 largest difference {checks['P4']['largest_difference_L_per_s']:.3g} L/s", flush=True)
    if not all(checks[name]["passed"] for name in ("P2", "P3", "P4")):
        # Nothing is written into this folder after a failed identity or code check.
        record.update(checks=checks, all_passed=False, ended_utc=utc(), **pins_of_the_run(at_start))
        write_json(out / P_RECORD, record)
        print(json.dumps({name: c["passed"] for name, c in checks.items()}, indent=1))
        return FAILED

    # P6 closed-form descriptive fits on the 41 (before P5, which tests them too), written into
    # the staging folder in OUT; nothing is written into this folder before every check passed.
    descriptive = arms.fit_descriptive(fitted41)
    staging.mkdir(parents=True)
    added = arms.save_descriptive(staging, descriptive)
    descriptive = arms.load_descriptive(staging)
    checks["P6"] = {"files": added, "people": [p.subject for p in fitted41], "passed": True,
                    "R1_gains": {form: m["R1"].gains.tolist() for form, m in descriptive.items()}}

    # P5 causality test on every fitting person with common rows
    checks["P5"] = run_causality(people, columns, table, models, descriptive)

    # P7 planning values from the fold weights
    extra = json.loads(Path(args.extra_scores).read_text(encoding="utf-8"))
    extra_ok = sha256_file(args.extra_scores) == k.EXTRA_SCORES_SHA256
    diffs = {}
    for p in scored46:
        e = fold_errors[p.subject]
        if p.subject in fitted_ids:
            want = {a: tables[a][str(p.subject)] for a in ("R0", "R1", "A3")}
        else:
            x = extra[str(p.subject)]
            want = {"R0": x["R0"], "R1": x["R1_fold"], "A3": x["A3_fold"]}
        diffs[str(p.subject)] = max(abs(e[a] - want[a]) for a in want)
    L = {p.subject: math.log(fold_errors[p.subject]["R1"] / fold_errors[p.subject]["A3"]) for p in scored46}
    values = np.array([L[p.subject] for p in scored46])
    planning = {
        "schema": "chest-belly-airflow-v2-planning-values/1",
        "label": "Fold values on fitting people, for planning only. They are not test results and do not estimate "
                 "the error for anybody outside the 48.",
        "what": "For each fitting person with at least 3,000 common rows: the mean absolute error (L/s) on the person's "
                "common rows of R0, of R1 and of A3 as fitted in the fold in which the person was held out (seed "
                "20261128), and L = ln(E(R1) / E(A3)). Subject numbers, no groups.",
        "people": {str(p.subject): {"common_rows": p.n_common, "fold": fold_of[p.subject], "E_R0": fold_errors[p.subject]["R0"],
                                    "E_R1_fold": fold_errors[p.subject]["R1"], "E_A3_fold": fold_errors[p.subject]["A3"],
                                    "L": L[p.subject]} for p in scored46},
        "summary": {"n": int(values.size), "HL": st.hodges_lehmann(values),
                    "population_pseudomedian": float(np.median((values[:, None] + values[None, :]) / 2)),
                    "L_above_0": int(np.count_nonzero(values > 0)),
                    "L_at_or_below_minus_T1": sorted(s for s, v in L.items() if v <= -k.T1),
                    "Mstar_fold_worse_than_R0": sorted(p.subject for p in scored46
                                                       if fold_errors[p.subject]["A3"] > fold_errors[p.subject]["R0"])},
    }
    largest = max(diffs.values())
    checks["P7"] = {"extra_scores_pinned": extra_ok, "largest_difference_L_per_s": largest, "people": len(diffs),
                    "passed": bool(extra_ok and len(diffs) == 46 and largest <= k.REPRODUCTION_TOLERANCE_L_PER_S)}
    checks["P7"]["planning_values_sha256"] = write_json(staging / PLANNING_VALUES, planning)

    record["checks"] = checks
    record.update(pins_of_the_run(at_start))
    record["all_passed"] = all(c["passed"] for c in checks.values()) and record["pinned_files_unchanged_during_the_run"]
    if record["all_passed"]:
        record.update(install_stage_p_files(staging, added))
        record["installed_into_this_folder"] = [DESCRIPTIVE_PREFIX, PLANNING_VALUES, arms.WEIGHTS_LIST]
    else:
        record["installed_into_this_folder"] = []
    record["ended_utc"] = utc()
    digest = write_json(out / P_RECORD, record)
    print(json.dumps({name: c["passed"] for name, c in checks.items()}, indent=1))
    print(f"pinned files unchanged during the run: {record['pinned_files_unchanged_during_the_run']}")
    print(f"{P_RECORD} sha256 {digest}")
    return 0 if record["all_passed"] else FAILED


# ------------------------------------------------------------------ stage: freeze


def stage_freeze(args):
    target = HERE / "FREEZE.json"
    if target.exists():
        raise SystemExit("Refused: FREEZE.json exists.")
    if (v1code.V1_FOLDER / "FREEZE.json").exists():
        raise SystemExit("Refused: version 1's folder holds a FREEZE.json.")
    p_record = json.loads(Path(args.p_record).read_text(encoding="utf-8"))
    if not p_record.get("all_passed"):
        raise SystemExit("Stage P did not pass; there is no seal.")
    if p_record.get("pinned_files_unchanged_during_the_run") is not True:
        raise SystemExit("Stage P does not record that the code and protocol files stayed the same while it ran; "
                         "run reset-P and stage P again.")
    for key, name in (("weights_list_sha256", arms.WEIGHTS_LIST), ("planning_values_sha256", PLANNING_VALUES)):
        if not (HERE / name).is_file() or sha256_file(HERE / name) != p_record.get(key):
            raise SystemExit(f"{name} is not the file that stage P wrote; run stage P again.")
    changed_weights = arms.check_files(HERE, arms.read_hash_list(HERE))
    if changed_weights:
        raise SystemExit(f"Weight files differ from {arms.WEIGHTS_LIST}: {changed_weights[:5]}; nothing was written.")
    if protocol_hashes() != p_record.get("protocol_sha256"):
        raise SystemExit("The protocol files differ from those that stage P ran with; run reset-P and stage P again.")
    environment_at_p = p_record.get("environment") or {}
    unpinned = {name: environment_at_p.get(name) for name, pin in k.ENVIRONMENT_PINS.items() if environment_at_p.get(name) != pin}
    if unpinned:
        raise SystemExit(f"Stage P did not record the pinned versions of section 18: {unpinned}; stop.")
    lead = json.loads(Path(args.lead_decisions).read_text(encoding="utf-8"))
    protocol = json.loads((HERE / "PROTOCOL-V2.json").read_text(encoding="utf-8"))
    absent = [d for d in k.LEAD_DECISIONS if d not in protocol["lead_decisions"]]
    if absent:
        raise SystemExit(f"PROTOCOL-V2.json does not hold the decisions {absent}; stop.")
    missing = [d for d in k.LEAD_DECISIONS if not isinstance(lead.get(d), dict) or "answer" not in lead[d]]
    if missing:
        raise SystemExit(f"The lead's answers are missing for {missing}; stop.")
    changed = [d for d in ("L2", "L3", "L4") if lead[d]["answer"] != protocol["lead_decisions"][d]["recommended"]]
    if changed:
        raise SystemExit(f"The lead answered {changed} otherwise than this protocol is written for; re-issue the protocol "
                         "and have it admitted again before the seal.")
    if protocol["lead_decisions"]["L1"]["recommended"] == lead["L1"]["answer"]:
        labelling = protocol["labelling"]["confirmatory"]
    else:
        labelling = protocol["labelling"]["exploratory"]
    code = code_hashes()
    if code != p_record.get("code_sha256"):
        raise SystemExit("The code differs from the code that ran stage P; run stage P again.")
    document = {
        "schema": k.FREEZE_SCHEMA, "study": k.STUDY, "protocol_version": k.PROTOCOL_VERSION,
        "written_utc": utc(),
        "allocation_sha256": sha256_file(HERE / "ALLOCATION.json"),
        "protocol_sha256": protocol_hashes(),
        "v1_run_sha256": k.V1_RUN_SHA256, "v1_code_sha256": v1code.V1_CODE_SHA256, "code_sha256": code,
        "weights_list_sha256": sha256_file(HERE / arms.WEIGHTS_LIST),
        "planning_values_sha256": sha256_file(HERE / PLANNING_VALUES),
        "p_record_sha256": sha256_file(args.p_record),
        "environment_at_stage_P": p_record.get("environment"),
        "frozen_arms": {"M*": k.MSTAR, "seeds": list(k.MSTAR_SEEDS), "R1_gains": list(k.R1_GAINS), "network_fits": k.NETWORK_FITS},
        "thresholds": {"T1": k.T1, "T2": k.T2}, "k_table": {str(n): v for n, v in k.K_TABLE.items()},
        "operating_characteristics": protocol["operating_characteristics"],
        "simple_sentences": protocol["simple_sentences"],
        "lead_decisions": lead, "labelling": labelling,
    }
    problems = fetch.freeze_problems(document, HERE)
    if problems:
        raise SystemExit(f"FREEZE.json would not open stage D2: {problems}; nothing was written.")
    digest = write_json(target, document)
    print(f"FREEZE.json sha256 {digest}")
    return 0


# ------------------------------------------------------------------ stage S3


def test_infos(allocation):
    infos = [p for p in allocation["people"] if p["role"] == "test"]
    if len(infos) != k.TEST_PEOPLE or sorted(p["subject"] for p in infos) != allocation["test"]:
        raise SystemExit("ALLOCATION.json does not list the 32 test people; stop.")
    return infos


def ordered(allocation, cell_of, subjects):
    return [s for _, members in sc1.order_people(allocation, cell_of, subjects) for s in members]


def read_test_person(data_dir, info, table_values):
    """Pre-use checks and reading (version 1, sections 8 and 10). Returns (facts, person, columns)."""
    files = info["files"]
    facts = {"subject": info["subject"]}
    try:
        counts_path = run_s2.find_file(data_dir, files["counts"]["name"], files["counts"]["sha256"])
        units_path = run_s2.find_file(data_dir, files["units"]["name"], files["units"]["sha256"])
        counts = rd.read_file(counts_path, files["counts"]["sha256"])
        units = rd.read_file(units_path, files["units"]["sha256"])
    except rd.UnreadableFile as error:
        facts["excluded"] = f"unreadable: {error}"
        return facts, None, None
    check = rd.unit_check(counts, units)
    facts["unit_check"] = {key: check.get(key) for key in ("passed", "pressure_share", "tape", "time_stamps_equal")}
    if not check["passed"]:
        facts["excluded"] = "source mismatch"
        return facts, None, None
    person = fe.build_person(info["subject"], counts, table_values)
    rules = person.extra["rules"]
    facts.update(
        excluded=None, T=person.T, rate_rows_per_s=rd.rate(counts.time), rows_in_file=counts.rows_in_file,
        issue_rows=int(person.rows.size), common_rows=person.n_common,
        issue_rows_failing={name: int(np.count_nonzero(~rules[name])) for name in ("rule1", "split", "valid3000", "rule3", "rule4")},
        assessable_by_rows=bool(person.n_common >= k.MIN_COMMON_ROWS_SCORING),
        row1_chest_depth_width=[counts.chest_depth, counts.chest_width],
        table_chest_depth_width=[table_values.get("chest_depth_cm"), table_values.get("chest_width_cm")],
    )
    return facts, person, counts.columns()


def freeze_here_problems():
    """Reasons why FREEZE.json does not fix what is in this folder: the protocol and allocation
    (as the downloader checks), the code (code_sha256), the weights list and every weight file
    (weights_list_sha256), the planning values (planning_values_sha256) and version 1's imported
    code (v1_code_sha256). Empty when everything matches; S3 and S4 stop otherwise."""
    path = HERE / "FREEZE.json"
    if not path.is_file():
        return ["there is no FREEZE.json in this folder"]
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return ["FREEZE.json is not JSON"]
    reasons = list(fetch.freeze_problems(doc, HERE))
    if not isinstance(doc, dict):
        return reasons
    if doc.get("code_sha256") != code_hashes():
        reasons.append("the code in this folder differs from code_sha256 in FREEZE.json")
    for key, name in (("weights_list_sha256", arms.WEIGHTS_LIST), ("planning_values_sha256", PLANNING_VALUES)):
        if not (HERE / name).is_file() or doc.get(key) != sha256_file(HERE / name):
            reasons.append(f"{name} differs from {key} in FREEZE.json")
    if (HERE / arms.WEIGHTS_LIST).is_file():
        bad = arms.check_files(HERE, arms.read_hash_list(HERE))
        if bad:
            reasons.append(f"weight files differ from {arms.WEIGHTS_LIST}: {bad[:3]}")
    if doc.get("v1_code_sha256") != v1code.V1_CODE_SHA256:
        reasons.append("version 1's code hashes differ from v1_code_sha256 in FREEZE.json")
    if (v1code.V1_FOLDER / "FREEZE.json").exists():
        reasons.append("version 1's folder holds a FREEZE.json")
    return reasons


def check_freeze_here():
    """Stop unless FREEZE.json fixes what is in this folder; return its content."""
    problems = freeze_here_problems()
    if problems:
        raise SystemExit("FREEZE.json does not fix what is in this folder: " + "; ".join(problems) + "; stop.")
    return json.loads((HERE / "FREEZE.json").read_text(encoding="utf-8"))


def label_from_freeze(freeze):
    """The label of the results, as FREEZE.json records it (section 20): the confirmatory label if
    the lead answered L1 as recommended, the exploratory label otherwise. S4 copies it and never
    writes a label of its own; a FREEZE.json whose label does not follow from its L1 answer stops."""
    protocol = json.loads((HERE / "PROTOCOL-V2.json").read_text(encoding="utf-8"))
    answer = ((freeze.get("lead_decisions") or {}).get("L1") or {}).get("answer")
    if answer is None:
        raise SystemExit("FREEZE.json does not record the lead's answer to L1; stop.")
    wanted = (protocol["labelling"]["confirmatory"] if answer == protocol["lead_decisions"]["L1"]["recommended"]
              else protocol["labelling"]["exploratory"])
    if freeze.get("labelling") != wanted:
        raise SystemExit("FREEZE.json's labelling does not follow from the lead's answer to L1; stop.")
    return freeze["labelling"]


def person_arrays(models, descriptive, person, partner, s1_numbers):
    """Everything S4 needs from one person: rows, target, steps, flags and the estimates of every
    arm and descriptive form. No error is computed."""
    rows = person.common_rows
    arrays = {"rows": rows, "target": person.y[person.common], "step_cmH2O": sc1.step_of_issue_rows(person, rows)}
    shutter, movement = arms.flag_rows(person, s1_numbers, rows)
    arrays["flag_shutter"], arrays["flag_movement"] = shutter, movement
    est, _ = arms.frozen_estimates(models, person, rows)
    for name, value in est.items():
        if value is not None:
            arrays[f"estimate_{safe(name)}"] = value
    for form in arms.DESCRIPTIVE_FORMS:
        f_rows, f_y, f_est = arms.form_estimates(models, descriptive, person, form)
        arrays[f"{form}_rows"], arrays[f"{form}_target"] = f_rows, f_y
        for name, value in f_est.items():
            arrays[f"{form}_estimate_{safe(name)}"] = value
    if partner is not None:
        s_rows, s_est, s_y = arms.swap_estimates(models, person, partner)
        arrays["swap_rows"], arrays["swap_target"], arrays["swap_estimate_C-swap"] = s_rows, s_y, s_est
    return arrays


def swap_partner(allocation, cell_of, subject, readable):
    """The next test person in key order in the same cell, wrapping round, skipping people whose
    files could not be read or failed the check against the unit file."""
    keys = {p["subject"]: p["key"] for p in allocation["people"] if p["role"] == "test"}
    same = sorted((s for s in keys if cell_of[s] == cell_of[subject]), key=lambda s: keys[s])
    start = same.index(subject)
    for step in range(1, len(same)):
        candidate = same[(start + step) % len(same)]
        if candidate in readable:
            return candidate
    return None


def stage_s3(args):
    out = run_s2.refuse_inside_repository(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in ("S3-RECORD.json", "estimates"):
        if (out / name).exists():
            raise SystemExit(f"Refused: {out / name} exists; stage S3 is run once.")
    for name in (QUALITY_REPORT, SCORE_LOCK):
        if (HERE / name).exists():
            raise SystemExit(f"Refused: {name} exists in this folder.")
    check_freeze_here()
    allocation = sj.load_allocation()
    infos = test_infos(allocation)
    table = sj.read_subject_table(args.subject_table, [p["subject"] for p in infos])
    cell_of = {s: v["cell"] for s, v in table.items()}
    order = ordered(allocation, cell_of, [p["subject"] for p in infos])
    by_subject = {p["subject"]: p for p in infos}
    record = {"schema": "chest-belly-airflow-v2-S3/1", "started_utc": utc(), "environment": environment(), "order": order}

    # 1. Pre-use checks, reading and the quality report, hashed before any estimate.
    facts, people, columns = {}, {}, {}
    for s in order:
        f, person, cols = read_test_person(args.data, by_subject[s], table[s])
        facts[str(s)] = f
        if person is not None:
            people[s], columns[s] = person, cols
    report = {"schema": "chest-belly-airflow-v2-quality-report/1",
              "what": "Quality report on the 32 test people from the frozen rules of version 1 (sections 8 to 10), with "
                      "version 2's scoring minimum of 3,000 common rows. Written and hashed before any estimate.",
              "minimum_common_rows": k.MIN_COMMON_ROWS_SCORING, "people": facts,
              "assessable_by_rows": sorted(s for s, p in people.items() if p.n_common >= k.MIN_COMMON_ROWS_SCORING),
              "excluded": {str(s): facts[str(s)]["excluded"] for s in order if facts[str(s)].get("excluded")}}
    report_hash = write_json(HERE / QUALITY_REPORT, report)
    record["quality_report_sha256"] = report_hash
    print(f"{utc()} quality report written, sha256 {report_hash}", flush=True)

    # 2. The causality test on the test people, before any error.
    models = arms.load_frozen(HERE)
    descriptive = arms.load_descriptive(HERE)
    plist = [people[s] for s in order if s in people]
    causality = run_causality(plist, columns, table, models, descriptive)
    causality_hash = write_json(out / "CAUSALITY.json", causality)
    record["causality"] = {key: causality[key] for key in causality if key != "per_person"}

    # 3. Estimates of every arm. No error is computed.
    files = {}
    for s in order:
        person = people.get(s)
        if person is None or not arms.eligible_for_scoring(person):
            continue
        partner_id = swap_partner(allocation, cell_of, s, set(people))
        partner = people.get(partner_id) if partner_id is not None else None
        arrays = person_arrays(models, descriptive, person, partner, k1.S1)
        files.update(save_npy(out, f"estimates/subject-{s:02d}", arrays))
        print(f"{utc()} estimates of person {s}: {len(arrays)} arrays", flush=True)
    lock = {"schema": "chest-belly-airflow-v2-score-lock/1",
            "what": "Hashes of the quality report, the causality test and every estimate, common-row and target file of "
                    "stage S3. Pushed to the public main branch (seal C3v2) before any error is computed.",
            "quality_report_sha256": report_hash, "causality_sha256": causality_hash,
            "freeze_sha256": sha256_file(HERE / "FREEZE.json"), "files": dict(sorted(files.items())),
            "partners": {str(s): swap_partner(allocation, cell_of, s, set(people)) for s in order if s in people}}
    record["score_lock_sha256"] = write_json(HERE / SCORE_LOCK, lock)
    record["ended_utc"] = utc()
    write_json(out / "S3-RECORD.json", record)
    print(f"{SCORE_LOCK} sha256 {record['score_lock_sha256']}; causality passed {causality['passed']}")
    return 0 if causality["passed"] else FAILED


# ------------------------------------------------------------------ stage S4


def public_main_tip():
    """The tip of the public main branch, asked of the public repository (one git ls-remote).
    There is no option to take it from a local copy; the tests replace this one function."""
    done = subprocess.run(["git", "ls-remote", fetch.PUBLIC_REPOSITORY, fetch.PUBLIC_BRANCH], capture_output=True, text=True, check=False)
    tip = done.stdout.split()[0] if done.returncode == 0 and done.stdout.split() else ""
    if len(tip) != 40 or fetch.git("cat-file", "-e", tip + "^{commit}")[0] != 0:
        return None
    return tip


def c3_problems():
    """Reasons why seal C3v2 is not public (empty when QUALITY-REPORT.json, SCORE-LOCK.json and
    FREEZE.json, byte for byte as here, are on the public main branch)."""
    tip = public_main_tip()
    if tip is None:
        return ["the tip of the public main branch is not known in this checkout"]
    _, prefix = fetch.git("rev-parse", "--show-prefix")
    reasons = []
    for name in (QUALITY_REPORT, SCORE_LOCK, "FREEZE.json"):
        if not (HERE / name).is_file() or fetch.blob_on(tip, prefix + name) != fetch.local_blob(HERE / name):
            reasons.append(f"seal C3v2: {name} as in this folder is not on the public main branch")
    return reasons


def load_estimates(s3, subject):
    directory = Path(s3) / f"estimates/subject-{subject:02d}"
    return {p.stem: np.load(p, allow_pickle=False) for p in sorted(directory.glob("*.npy"))}


SAFE_NAMES = {"M*": "Mstar", "M* (frozen, not refitted)": "Mstar-frozen"}


def safe(name):
    """A file-safe name for an arm (no '*', no spaces)."""
    return SAFE_NAMES.get(name, name)


def unsafe(name):
    return {v: key for key, v in SAFE_NAMES.items()}.get(name, name)


def step_text(value):
    return "no mask pressure" if np.isnan(value) else f"{value:.1f}"


def person_record(subject, table_values, facts, arrays):
    """One record of results.py from the arrays of stage S3. Errors are computed here (stage S4)."""
    rec = {"subject": subject, "cell": table_values["cell"], "sex": table_values.get("sex"),
           "excluded": facts.get("excluded"), "n_common": int(facts.get("common_rows") or 0), "E": {}}
    if arrays is None:
        return rec
    y = arrays["target"]
    for name in results.ALL_ARMS:
        key = f"estimate_{safe(name)}"
        rec["E"][name] = mae(arrays[key], y) if key in arrays else None
    steps = np.array([step_text(v) for v in arrays["step_cmH2O"]])
    rec["by_step"] = {}
    for name in ("R0", "R1", "M*", "C-stale", "U1"):
        key = f"estimate_{safe(name)}"
        if key not in arrays:
            continue
        err = np.abs(arrays[key] - y)
        rec["by_step"][name] = {s: [float(err[steps == s].sum()), int(np.count_nonzero(steps == s))] for s in np.unique(steps)}
    rec["flags"] = {}
    for flag in ("shutter", "movement"):
        mask = arrays[f"flag_{flag}"].astype(bool)
        rec["flags"][flag] = {name: sc1.errors_inside_outside(arrays[f"estimate_{safe(name)}"], y, mask) for name in ("R0", "R1", "M*")}
    for form, field in (("raw", "raw"), ("own-zero", "own_zero")):
        fy = arrays[f"{form}_target"]
        rec[field] = {unsafe(key[len(f"{form}_estimate_"):]): mae(v, fy) for key, v in arrays.items() if key.startswith(f"{form}_estimate_")}
    rec["ladder"] = {}
    for h in ("20", "50", "100"):
        fy = arrays[f"ladder-{h}_target"]
        rec["ladder"][h] = {unsafe(key[len(f"ladder-{h}_estimate_"):]): (mae(v, fy) if fy.size else None)
                            for key, v in arrays.items() if key.startswith(f"ladder-{h}_estimate_")}
    if "swap_rows" in arrays:
        sy = arrays["swap_target"]
        rec["swap"] = {"rows": int(sy.size), "E_C-swap": mae(arrays["swap_estimate_C-swap"], sy) if sy.size else None,
                       "E_R0": mae(np.zeros(sy.size), sy) if sy.size else None}
    return rec


def results_document(records, cell_order, label, score_lock_sha256, freeze_sha256):
    """results.json: everything results.compute gives, with the label taken from FREEZE.json."""
    doc = results.compute(records, cell_order)
    doc.update(schema="chest-belly-airflow-v2-results/1", protocol_version=k.PROTOCOL_VERSION, label=label,
               label_source="FREEZE.json, labelling (section 20)", score_lock_sha256=score_lock_sha256,
               freeze_sha256=freeze_sha256, written_utc=utc())
    return doc


def stage_s4(args):
    out = run_s2.refuse_inside_repository(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if (out / RESULTS).exists():
        raise SystemExit(f"Refused: {out / RESULTS} exists; results.json is written once and never re-issued.")
    reasons = c3_problems()
    if reasons:
        print("REFUSED: scoring is closed.")
        for reason in reasons:
            print("  - " + reason)
        return fetch.REFUSED
    freeze = check_freeze_here()
    label = label_from_freeze(freeze)
    lock = json.loads((HERE / SCORE_LOCK).read_text(encoding="utf-8"))
    report = json.loads((HERE / QUALITY_REPORT).read_text(encoding="utf-8"))
    if lock["quality_report_sha256"] != sha256_file(HERE / QUALITY_REPORT):
        raise SystemExit("The quality report differs from the score lock; stop.")
    if lock.get("freeze_sha256") != sha256_file(HERE / "FREEZE.json"):
        raise SystemExit("FREEZE.json differs from the score lock; stop.")
    s3 = Path(args.s3)
    bad = [rel for rel, digest in lock["files"].items() if not (s3 / rel).is_file() or sha256_file(s3 / rel) != digest]
    if bad or sha256_file(s3 / "CAUSALITY.json") != lock["causality_sha256"]:
        raise SystemExit(f"Stage S3 files differ from the score lock: {bad[:5]}; stop.")
    allocation = sj.load_allocation()
    infos = test_infos(allocation)
    table = sj.read_subject_table(args.subject_table, [p["subject"] for p in infos])
    cell_of = {s: v["cell"] for s, v in table.items()}
    order = ordered(allocation, cell_of, [p["subject"] for p in infos])
    cell_order = [c["cell"] for c in allocation["cells"]]
    records = []
    for s in order:
        facts = report["people"][str(s)]
        directory = s3 / f"estimates/subject-{s:02d}"
        arrays = load_estimates(s3, s) if directory.is_dir() else None
        records.append(person_record(s, table[s], facts, arrays))
    out_doc = results_document(records, cell_order, label, sha256_file(HERE / SCORE_LOCK), sha256_file(HERE / "FREEZE.json"))
    digest = write_json(out / RESULTS, out_doc)
    per_person = {str(r["subject"]): {"common_rows": r["n_common"], "excluded": r["excluded"], "E_L_per_s": r["E"]} for r in records}
    write_json(out / "ERRORS-PER-PERSON.json", {"what": "Per-person errors (L/s) under subject numbers, no groups.", "people": per_person})
    print(json.dumps({"label": label, "V1": out_doc["verdicts"]["V1"].get("label"), "V2": out_doc["verdicts"]["V2"].get("label"),
                      "assessable": out_doc["assessable"],
                      "version_1_rule_V1": out_doc["version_1_rule"]["V1"].get("label")}, indent=1))
    print(f"{RESULTS} sha256 {digest}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("weights")
    p.add_argument("--s2", required=True)
    p = sub.add_parser("P")
    for name in ("--data", "--subject-table", "--s2", "--extra-scores", "--out"):
        p.add_argument(name, required=True)
    p = sub.add_parser("reset-P")
    p.add_argument("--p-record", required=True)
    p = sub.add_parser("freeze")
    p.add_argument("--p-record", required=True)
    p.add_argument("--lead-decisions", required=True)
    p = sub.add_parser("S3")
    for name in ("--data", "--subject-table", "--out"):
        p.add_argument(name, required=True)
    p = sub.add_parser("S4")
    for name in ("--s3", "--subject-table", "--out"):
        p.add_argument(name, required=True)
    args = parser.parse_args()
    return {"weights": stage_weights, "P": stage_p, "reset-P": stage_reset_p, "freeze": stage_freeze, "S3": stage_s3,
            "S4": stage_s4}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
