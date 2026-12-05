#!/usr/bin/env python3
"""Stages S2, S3 and S4 of the heartbeat-ahead study (PROTOCOL.md sections 14 to 20).

Usage (the track's virtual environment; isolated mode; CPUs 8 to 15):

    taskset -c 8-15 python -I run.py s2 --data D1_DIR --out S2_DIR
    taskset -c 8-15 python -I run.py s3 --data D2_DIR --s2 S2_DIR --out S3_DIR
    taskset -c 8-15 python -I run.py s4 --data D2_DIR --s3 S3_DIR --out S4_DIR

S2 first checks the lead's answers in PROTOCOL.json and compares this folder with the seal C0 commit
(a changed file must be named, with its SHA-256, in DEVIATIONS.md); it reads only development people's
members, runs the development checks in the order of section 14, chooses the family and penalties
inside the folds, fits the final models, runs the gates and the operating characteristics, and writes
FREEZE.json (or a record that returns to the lead); its record holds every fit's own time beside its
family's time in TIMING-PROBE.json (revision 1), for the rule of section 22. S3 checks this folder
(protocol files, allocation, fetch plan, code, lead's answers) and the weights against FREEZE.json,
reads the test and transfer-test members, writes the quality report before any forecast, runs the
causality test, writes every forecast and SCORE-LOCK.json; it computes no error. S4 refuses until seal
C3 is on the public main branch, makes the same folder check against FREEZE.json and checks the quality
report, the member list, the causality record and every forecast file against SCORE-LOCK.json before
it computes any error; a failed causality test needs a deviation in DEVIATIONS.md that names CAUSALITY.json's
SHA-256, and then reaches results.json and the labelling. S4 scores once and writes results.json,
never re-issued. Every output directory must be new.
"""

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_name] = "1"                      # one thread per process (section 12), before NumPy loads

import argparse
import csv
import hashlib
import io
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import fetch                                                             # noqa: E402  (standard library only)
from pipeline import constants as k                                     # noqa: E402
from pipeline import checks, fitting, opchar, results                    # noqa: E402
from pipeline.causality import test_people as causality_test             # noqa: E402
from pipeline.dataset import ARMS, Group, fits, template_on               # noqa: E402
from pipeline.models import arrays_of, predict_mlp, predict_ridge, predict_seq  # noqa: E402
from pipeline.reading import Unreadable, read_recording                  # noqa: E402

PROTOCOL_FILES = ("PROTOCOL.md", "PROTOCOL-SIMPLE.md", "PROTOCOL.json")
CODE_FILES = ("make_fetch_plan.py", "allocate.py", "fetch.py", "run.py", "timing_probe.py")
LABELLING = k.LABELLING
PUBLIC_REPOSITORY = "https://github.com/eliminatenoise/Interoceptomics.git"
FOLDER_IN_REPOSITORY = "models/heartbeat-ahead"


class Stop(Exception):
    """Stop the stage; for S2 with a record that returns to the lead."""


def utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def code_hashes(here=HERE):
    out = {name: sha256_file(here / name) for name in CODE_FILES if (here / name).is_file()}
    for folder in ("pipeline", "tests"):
        for p in sorted((here / folder).glob("*.py")):
            out[f"{folder}/{p.name}"] = sha256_file(p)
    return out


def write_json(path, document):
    with open(path, "x", encoding="utf-8") as f:
        f.write(json.dumps(document, indent=1, sort_keys=True, default=_jsonable) + "\n")
    return sha256_file(path)


def _jsonable(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (set, tuple)):
        return list(x)
    raise TypeError(type(x))


def new_dir(path):
    path = Path(path)
    if path.exists():
        raise Stop(f"{path} exists; every output directory must be new")
    path.mkdir(parents=True)
    return path


def load(name, here=HERE):
    return json.loads((here / name).read_bytes())


def environment():
    from importlib import metadata
    packages = sorted(f"{d.metadata['Name']}=={d.version}" for d in metadata.distributions())
    return {"python": platform.python_version(), "packages": packages,
            "packages_sha256": hashlib.sha256(("\n".join(packages) + "\n").encode()).hexdigest()}


def group_people(allocation, groups):
    """[(experiment, subject)] in key order (rank) for the given groups."""
    out = []
    for e in ("experiment4", "experiment5", "experiment2", "experiment3"):
        for row in sorted(allocation["people"].get(e, []), key=lambda r: r["rank"]):
            if row["group"] in groups:
                out.append((int(e[len("experiment"):]), int(row["subject"][4:])))
    return out


def check_members(data, stage, members_doc):
    bad = []
    for key, digest in members_doc["members"].items():
        p = Path(data) / key
        if not p.is_file() or sha256_file(p) != digest:
            bad.append(key)
    if bad:
        raise Stop(f"{len(bad)} members of {stage} differ from MEMBERS-{stage}.json (first: {bad[0]})")


def read_group(data, plan, people, members_doc):
    dropped_by_fetch = {(d["experiment"], d["recording"]) for d in members_doc.get("dropped_recordings", [])}
    recordings, dropped = {}, []
    for e, s in people:
        person = plan["people"][f"experiment{e}"][f"sub-{s:02d}"]
        for ses, stim in person["complete_recordings"]:
            key = (e, s, int(ses), int(stim))
            label = f"sub-{s:02d}_ses-{ses}_task-stim{stim}"
            if (f"experiment{e}", label) in dropped_by_fetch:
                dropped.append({"recording": list(key), "reason": "dropped at the download"})
                continue
            try:
                recordings[key] = read_recording(data, *key)
            except Unreadable as reason:
                dropped.append({"recording": list(key), "reason": str(reason)})
    return recordings, dropped


def by_person(recordings):
    out = {}
    for key, rec in recordings.items():
        out.setdefault(key[:2], []).append(rec)
    return out


# ---------------------------------------------------------------------- forecasts with a fitted model


def model_forecast(model, d, idx):
    if model["family"] == "ridge":
        return predict_ridge(model, d["X"][idx])
    if model["family"] == "mlp":
        return predict_mlp(model, d["X"][idx])
    S = d["S"][idx] if d["S"] is not None else None
    return predict_seq(model, S, d["Hh"][idx])


def mean_forecast(models, d, idx):
    return np.mean([model_forecast(m, d, idx) for m in models], axis=0)


def baseline_forecasts(table, h):
    """Arms 0 and 0t (no weight): I1, and I1 + slope x m (section 11)."""
    I1 = table.I1
    m = np.maximum(1, np.round((table.t + h - table.last_beat) / (I1 / 1000.0)))
    return {"0": I1.copy(), "0t": I1 + table.H[:, 10] * m}


# ---------------------------------------------------------------------- S2


LEAD_DECISIONS = tuple(f"L{i}" for i in range(1, 12))
FIT_TIME_RULE = ("section 22: a fit at S2 that takes more than twice its probe time (TIMING-PROBE.json) halves that "
                 "family's updates once, as a numbered deviation; if still over, the family leaves the choice")


def note_fit_times(record, log, results, probe):
    """Revision 1 (R4): each fit's own time, beside its family's time per fit in the timing probe, written into
    the S2 record so that section 22's rule can be judged from it. results: outputs of fitting.run or
    fitting.task; probe: TIMING-PROBE.json's 'seconds' (ridge, mlp_l2_<penalty>, seq)."""
    for (mask, arm, family, penalty, seed, train, predict, tk), *_, timing in results:
        p = probe.get(f"mlp_l2_{penalty}" if family == "mlp" else family)
        log.append({"mask": mask, "arm": arm, "family": family, "penalty": penalty, "seed": seed,
                    "fit": f"fold {tk[2]}" if predict else "final", "rows": timing["rows"],
                    "seconds": timing["seconds"], "probe_seconds": p,
                    "over_twice_the_probe": p is not None and timing["seconds"] > 2 * p})
    over = [f for f in log if f["over_twice_the_probe"]]
    ratios = [f["seconds"] / f["probe_seconds"] for f in log if f["probe_seconds"]]
    record["fit_times"] = {"rule": FIT_TIME_RULE, "probe_seconds": probe, "fits": len(log),
                           "over_twice_the_probe": len(over), "families_over": sorted({f["family"] for f in over}),
                           "largest_ratio_to_the_probe": max(ratios) if ratios else None, "per_fit": log}


def check_lead_answers(protocol):
    """S2 refuses unless PROTOCOL.json records the lead's answer and its date for each of L1 to L11, and
    each answer is the one this code implements (constants.LEAD_ANSWERS)."""
    answers = protocol.get("lead_answers")
    if not isinstance(answers, dict) or any(
            not isinstance(answers.get(d), dict) or not answers[d].get("answer") or not answers[d].get("date")
            for d in LEAD_DECISIONS):
        raise Stop("PROTOCOL.json does not record the lead's answers to L1 to L11 with their dates")
    differ = [d for d in LEAD_DECISIONS if answers[d]["answer"] != k.LEAD_ANSWERS[d]]
    if differ:
        raise Stop(f"PROTOCOL.json records answers that this code does not implement: {', '.join(differ)}")


def changed_since_c0(allocation, here=HERE, git=None):
    """{file: SHA-256} of every protocol, plan and code file of this folder that is not byte for byte as in
    the seal C0 commit named in ALLOCATION.json; stops unless DEVIATIONS.md names each such SHA-256."""
    git = git or fetch.Git(here)
    seal = allocation.get("seal_C0_commit") or ""
    if not git.rev(f"{seal}^{{commit}}"):
        raise Stop("the seal C0 commit named in ALLOCATION.json is not in the local repository")
    names = list(PROTOCOL_FILES) + ["FETCH-PLAN.json"] + sorted(code_hashes(here))
    changed = fetch.changed_since_seal(here, git, seal, names)
    unnamed = [n for n, d in changed.items() if d is None or not fetch.deviations_name(here, d)]
    if unnamed:
        raise Stop(f"changed since seal C0 without a deviation that names the SHA-256: {', '.join(unnamed)}")
    return changed


def stage_s2(args):
    out = new_dir(args.out)
    record = {"stage": "S2", "started": utc(), "return_to_lead": None}
    allocation, plan = load("ALLOCATION.json"), load("FETCH-PLAN.json")
    probe, fit_log = load("TIMING-PROBE.json")["seconds"], []
    protocol = load("PROTOCOL.json")
    check_lead_answers(protocol)
    record["changed_since_C0"] = changed_since_c0(allocation)
    members_doc = json.loads((Path(args.data) / "MEMBERS-D1.json").read_bytes())
    check_members(args.data, "D1", members_doc)
    people = group_people(allocation, {"development"})
    recordings, dropped = read_group(args.data, plan, people, members_doc)
    record["dropped_recordings"] = dropped
    header_drops = [d for d in dropped if "timestamp" in d["reason"]]

    def stop(reason):
        record["return_to_lead"] = reason
        record["ended"] = utc()
        write_json(out / "S2-RECORD.json", record)
        raise Stop(f"return to the lead: {reason}")

    if len(header_drops) > 0.05 * max(1, len(recordings) + len(dropped)):
        stop("more than 5% of development recordings have an R-peak table whose first line is not 'timestamp'")
    per_person = by_person(recordings)
    code = checks.c_code(per_person)
    numbers = {"codes": code["codes"], "ranges": code["ranges"]}
    record["C-code"] = code
    interp = checks.c_interp(per_person, numbers)
    decision = checks.interp_decision(interp, code["pupil"]["filled_suspected"])
    record["C-interp"] = {"streams": interp, **decision}
    if decision["return_to_lead"]:
        stop("C-interp: the belt is interpolated or cannot be checked, or neither pupil nor head can stay in block E")
    eye_parts = decision["eye_parts"]
    reach = checks.c_reach(per_person, numbers)
    record["C-reach"] = reach
    if reach["return_to_lead"]:
        stop(f"C-reach: g = {reach['g']} s is above 1.0 s")
    g = reach["g"]
    group = Group(people, recordings, numbers, g, eye_parts)
    detect = {}
    for person in people:
        stats = [checks.c_detect(group.preps[key].rec, group.preps[key].streams) for key in group.preps if key[:2] == person]
        stats = [s for s in stats if s]
        if stats:
            detect[person] = {"missed": float(np.mean([s["missed"] for s in stats])),
                              "extra": float(np.mean([s["extra"] for s in stats])),
                              "median_offset_ms": float(np.median([s["median_ms"] for s in stats if s["median_ms"] is not None] or [np.nan])),
                              "drift_ms_per_min": [s["drift_ms_per_min"] for s in stats]}
    rule = checks.c_detect_rule(detect)
    record["C-detect"] = {"per_person": {f"{p[0]}/{p[1]}": v for p, v in detect.items()}, **rule}
    if rule["repair_needed"]:
        stop("C-detect: the detector needs a repair (a numbered deviation), development data only")
    length = checks.c_length(list(recordings.values()))
    record["C-length"] = length
    twins = length["twins_and_template_stand"]
    plan_fits = fits(twins, eye_parts)
    tables = {mask: group.table(mask) for mask in plan_fits}
    mask_share = {mask: len(set(t.person)) / len(people) for mask, t in tables.items()}
    record["C-mask"] = {mask: checks.c_mask(share) for mask, share in mask_share.items()}
    for mask in ("M1", "M2"):
        if record["C-mask"][mask]["return_to_lead"]:
            stop(f"C-mask: the share of development people meeting the person rule on {mask} is below 0.8")
    record["development_facts"] = development_facts(group, tables)
    folds = fitting.fold_people(allocation["people"])
    fit_people = {mask: sorted(set(t.person)) for mask, t in tables.items()}
    templates, template_final = fitting.templates(group, folds, fit_people.get("M1", []), tables)
    fitting.set_context(tables=tables, templates=templates)

    # family, decided once from arm 3 on M2 at h = 2 s
    choice = {}
    fold_results = {}
    for family in ("ridge", "mlp", "seq"):
        if family == "seq" and not k.SEQUENCE_KEPT:
            continue
        res = fitting.run(fitting.fold_specs("M2", "3", family, folds, fit_people["M2"]), args.processes)
        note_fit_times(record, fit_log, res, probe)
        fold_results[("M2", "3", family)] = res
        errors, _ = fitting.fold_errors(tables["M2"], res)
        choice[family] = {"errors": {str(p): e for p, e in errors.items()}, "best": min(errors.values())}
    family = "ridge"
    if "mlp" in choice and choice["mlp"]["best"] <= k.FAMILY_MARGIN * choice["ridge"]["best"]:
        family = "mlp"
    if "seq" in choice and choice["seq"]["best"] <= k.FAMILY_MARGIN * choice[family]["best"]:
        family = "seq"
    record["family"] = {"chosen": family, "fold_errors": choice, "sequence_model_in_choice": k.SEQUENCE_KEPT}

    # penalties for every arm and mask, fold tables
    penalties, fold_tables, fold_values = {}, {}, {}
    for mask, arms in plan_fits.items():
        for arm in arms:
            key = (mask, arm, family)
            if key not in fold_results:
                fold_results[key] = fitting.run(fitting.fold_specs(mask, arm, family, folds, fit_people[mask]),
                                                args.processes)
                note_fit_times(record, fit_log, fold_results[key], probe)
            errors, per = fitting.fold_errors(tables[mask], fold_results[key])
            best = fitting.choose_penalty(errors)
            penalties[f"{mask}:{arm}"] = best
            fold_tables[f"{mask}:{arm}"] = {"errors": {str(p): e for p, e in errors.items()},
                                           "per_person_at_chosen": {f"{p[0]}/{p[1]}": v for p, v in per[best].items()}}
            fold_values[f"{mask}:{arm}"] = per[best]

    # final fits on all development people meeting the person rule on each mask
    final_specs = []
    for mask, arms in plan_fits.items():
        for arm in arms:
            for seed in fitting.seeds_for(family):
                tk = ("final", "M1") if arm == "7" else None
                final_specs.append((mask, arm, family, penalties[f"{mask}:{arm}"], seed,
                                    tuple(fit_people[mask]), tuple(), tk))
    finals = fitting.run(final_specs, args.processes)
    note_fit_times(record, fit_log, finals, probe)
    models, export_diff = {}, 0.0
    for (mask, arm, fam, pen, seed, train, _, tk), _, _, model, check, _ in finals:
        models.setdefault(f"{mask}:{arm}", []).append(model)
        export_diff = max(export_diff, check)
    ridge_desc = {}
    if family != "ridge":
        for mask, arm in (("M1", "1"), ("M1", "2"), ("M2", "2"), ("M2", "3")):
            res = fitting.run(fitting.fold_specs(mask, arm, "ridge", folds, fit_people[mask]), 1)
            note_fit_times(record, fit_log, res, probe)
            errors, _ = fitting.fold_errors(tables[mask], res)
            pen = fitting.choose_penalty(errors)
            spec = (mask, arm, "ridge", pen, None, tuple(fit_people[mask]), tuple(), None)
            final = fitting.task(spec)
            note_fit_times(record, fit_log, [final], probe)
            ridge_desc[f"ridge-{mask}:{arm}"] = [final[3]]
        models.update(ridge_desc)

    record["export_check_ms"] = export_diff

    # gates
    gates = {}
    m1 = fold_values.get("M1:1"), fold_values.get("M1:2")
    common = sorted(set(m1[0]) & set(m1[1])) if all(m1) else []
    L = np.array([np.log(m1[0][p] / m1[1][p]) for p in common])
    from pipeline.statistics import hodges_lehmann
    gates["sensitivity"] = {"HL": hodges_lehmann(L) if L.size else None, "n": int(L.size),
                            "passed": bool(L.size and hodges_lehmann(L) >= k.T_REF)}
    caus = causality_test(group, sorted({p for p in people if any(key[:2] == p for key in group.rows)}), numbers,
                          forecaster(models, group, template_final), family == "seq", args.processes)
    gates["causality"] = {"passed": all(c["passed"] for c in caus), "people": caus}
    gates["export"] = {"largest_ms": export_diff, "passed": export_diff <= k.EXPORT_TOLERANCE_MS}
    gates["tests"] = run_tests()
    record["gates"] = gates
    if not gates["sensitivity"]["passed"]:
        stop("sensitivity gate failed: look for a fault with development data only")
    if not gates["causality"]["passed"] or not gates["export"]["passed"] or not gates["tests"]["passed"]:
        stop("a gate failed (causality, export or tests): correct the code and run S2 again")

    # operating characteristics: reference, delayed twin and, if they stand, swapped twin
    oc = {}
    for i, (v, spec) in enumerate(results.VERDICTS.items(), start=1):
        mask = spec["mask"]
        names = [f"{mask}:{spec[x]}" for x in (("arm", "ref", "d", "s") if twins else ("arm", "ref", "d"))]
        if not all(n in fold_values for n in names):
            record.setdefault("operating_characteristics_missing", []).append(v)
            continue
        common = sorted(set.intersection(*[set(fold_values[n]) for n in names]))
        vec = [[np.log(fold_values[c][p] / fold_values[names[0]][p]) for c in names[1:]] for p in common]
        oc[v] = opchar.operating_characteristics(np.array(vec), mask_share[mask], i)
    record["operating_characteristics"] = oc

    # weights and freeze
    weights_dir = out / "weights"
    weight_hashes = {}
    for fit_name, ms in sorted(models.items()):
        for i, model in enumerate(ms):
            for name, arr in arrays_of(model).items():
                p = weights_dir / fit_name.replace(":", "__") / f"model-{i}" / f"{name}.npy"
                p.parent.mkdir(parents=True, exist_ok=True)
                np.save(p, np.asarray(arr), allow_pickle=False)
                weight_hashes[str(p.relative_to(out))] = sha256_file(p)
    fold_sha = write_json(out / "FOLD-TABLES.json", fold_tables)
    template_sha = write_json(out / "TEMPLATE.json", {f"{e}/{ses}/{stim}": {str(j): v for j, v in sorted(c.items())}
                                                      for (e, ses, stim), c in sorted(template_final.items())})
    freeze = {
        "schema": "interoceptomics-freeze/1", "study": k.STUDY, "protocol_version": k.PROTOCOL_VERSION,
        "written": utc(), "labelling": LABELLING, "labelling_if_causality_failed": k.LABELLING_IF_CAUSALITY_FAILED,
        "changed_since_C0": record["changed_since_C0"],
        "protocol_sha256": {n: sha256_file(HERE / n) for n in PROTOCOL_FILES},
        "allocation_sha256": sha256_file(HERE / "ALLOCATION.json"),
        "fetch_plan_sha256": sha256_file(HERE / "FETCH-PLAN.json"),
        "members_d1_sha256": sha256_file(Path(args.data) / "MEMBERS-D1.json"),
        "code_sha256": code_hashes(),
        "lead_answers": protocol.get("lead_answers"),
        "numbers": {"g": g, "t0": float(np.ceil((k.HISTORY + g) / k.ISSUE_STEP - 1e-9) * k.ISSUE_STEP),
                    "codes": numbers["codes"], "ranges": numbers["ranges"], "eye_parts": list(eye_parts),
                    "swapped_twins_and_arm_7_stand": twins},
        "detector": "version 1 (section 9)", "family": family,
        "penalties": {name: (None if p is None else float(p)) for name, p in penalties.items()},
        "fits": plan_fits, "weights_sha256": weight_hashes, "fold_tables_sha256": fold_sha,
        "template_sha256": template_sha, "environment": environment(),
        "operating_characteristics": oc, "simple_sentences": protocol.get("simple_sentences"),
        "development_people": [list(p) for p in people], "mask_share": mask_share,
    }
    record["freeze_sha256"] = write_json(out / "FREEZE.json", freeze)
    record["ended"] = utc()
    write_json(out / "S2-RECORD.json", record)
    print(f"S2 complete: FREEZE.json {record['freeze_sha256']}")


def development_facts(group, tables):
    belt_ac = []
    for key, prep in group.preps.items():
        b = prep.streams.belt
        if b is not None and b.size > 4096:
            lag = int(k.DELAY * k.FS)
            x = b - b.mean()
            belt_ac.append(float(np.dot(x[:-lag], x[lag:]) / np.dot(x, x)))
    return {"belt_autocorrelation_16s_median": float(np.median(belt_ac)) if belt_ac else None,
            "rows_per_mask": {m: len(t) for m, t in tables.items()},
            "people_per_mask": {m: len(set(t.person)) for m, t in tables.items()}}


def run_tests():
    done = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."],
                          cwd=HERE, capture_output=True, text=True, check=False)
    return {"passed": done.returncode == 0, "summary": done.stderr.strip().splitlines()[-1:] if done.stderr else []}


def forecaster(models, group, template):
    """forecast_fn for the causality test: every fit's forecast at one row from its inputs dict.
    template: {(experiment, session, stim): {j: value}} of arm 7 (from all development people)."""
    eye = group.eye_parts
    pupil_cols = k.BLOCK_SIZES["E_pupil"] if "pupil" in eye else 0

    def comp(inputs, kind, variant, series):
        if kind == "B":
            return inputs.get(("SB." if series else "B.") + variant)
        e = inputs.get(("SE." if series else "E.") + variant)
        if e is None:
            return None
        if kind == "Ep":
            return e[..., :3] if series else e[:pupil_cols]
        if kind == "Eh":
            return e[..., 3:] if series else e[pupil_cols:]
        return e

    def fn(inputs, key, j):
        out = {}
        H = inputs["H"]
        tval = template.get((key[0], key[2], key[3]), {}).get(int(j), np.nan)
        for fit_name, ms in models.items():
            mask, arm = fit_name.replace("ridge-", "").split(":")
            if arm == "7" and not np.isfinite(tval):
                continue
            if ms[0]["family"] in ("ridge", "mlp"):
                cols = [H]
                for c in ARMS[arm]:
                    cols.append(np.array([tval]) if c[0] == "T" else comp(inputs, c[0], c[1], False))
                if any(c is None for c in cols):
                    continue
                X = np.concatenate(cols)[None, :]
                pred = np.mean([(predict_ridge if m["family"] == "ridge" else predict_mlp)(m, X)[0] for m in ms])
            else:
                series = [comp(inputs, c[0], c[1], True) for c in ARMS[arm] if c[0] != "T"]
                if any(s is None for s in series):
                    continue
                S = np.concatenate(series, axis=1)[None].astype(np.float32) if series else None
                Hh = np.concatenate([H, [tval]]) if arm == "7" else H
                pred = np.mean([predict_seq(m, S, Hh[None, :])[0] for m in ms])
            out[fit_name] = float(H[0] + pred)
        return out
    return fn


# ---------------------------------------------------------------------- S3


def folder_problems(freeze, here=HERE):
    """Differences between this folder and FREEZE.json: the three protocol files, ALLOCATION.json,
    FETCH-PLAN.json, every code file and the lead's answers (S3 and S4, before any recording is read or
    any error is computed)."""
    problems = []
    if freeze.get("schema") != "interoceptomics-freeze/1" or freeze.get("study") != k.STUDY or \
            freeze.get("protocol_version") != k.PROTOCOL_VERSION:
        problems.append("FREEZE.json does not name this study and protocol version")
    for n in PROTOCOL_FILES:
        if not (here / n).is_file() or freeze.get("protocol_sha256", {}).get(n) != sha256_file(here / n):
            problems.append(f"{n} differs from the freeze")
    for n, field in (("ALLOCATION.json", "allocation_sha256"), ("FETCH-PLAN.json", "fetch_plan_sha256")):
        if not (here / n).is_file() or freeze.get(field) != sha256_file(here / n):
            problems.append(f"{n} differs from the freeze")
    if freeze.get("code_sha256") != code_hashes(here):
        problems.append("the code differs from the freeze")
    if not (here / "PROTOCOL.json").is_file() or \
            freeze.get("lead_answers") != load("PROTOCOL.json", here).get("lead_answers"):
        problems.append("the lead's answers in FREEZE.json differ from PROTOCOL.json")
    return problems


def check_freeze(s2, here=HERE):
    """S3: this folder and the weights of stage S2 against FREEZE.json."""
    freeze_path = here / "FREEZE.json"
    if not freeze_path.is_file():
        raise Stop("FREEZE.json is not in this folder")
    freeze = json.loads(freeze_path.read_bytes())
    problems = folder_problems(freeze, here)
    for rel, digest in freeze["weights_sha256"].items():
        p = Path(s2) / rel
        if not p.is_file() or sha256_file(p) != digest:
            problems.append(f"weight file {rel} differs from the freeze")
            break
    if problems:
        raise Stop("; ".join(problems))
    return freeze


def load_models(s2, freeze):
    models = {}
    root = Path(s2) / "weights"
    for fit_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        ms = []
        for mdir in sorted(fit_dir.iterdir()):
            arrays = {p.stem: np.load(p, allow_pickle=False) for p in mdir.glob("*.npy")}
            ms.append(rebuild(arrays, freeze["family"] if not fit_dir.name.startswith("ridge-") else "ridge"))
        models[fit_dir.name.replace("__", ":")] = ms
    return models


def rebuild(arrays, family):
    m = {"family": family}
    lists = {}
    for name, arr in arrays.items():
        if name.startswith("gru."):
            m.setdefault("gru", {})[name[4:]] = arr
        elif name[-1].isdigit() and name.rstrip("0123456789") in ("W", "b"):
            lists.setdefault(name.rstrip("0123456789"), {})[int(name[len(name.rstrip('0123456789')):])] = arr
        else:
            m[name] = arr
    for key, d in lists.items():
        m[key] = [d[i] for i in sorted(d)]
    return m


def stage_s3(args):
    out = new_dir(args.out)
    freeze = check_freeze(args.s2)
    allocation, plan = load("ALLOCATION.json"), load("FETCH-PLAN.json")
    members_doc = json.loads((Path(args.data) / "MEMBERS-D2.json").read_bytes())
    check_members(args.data, "D2", members_doc)
    numbers = {"codes": freeze["numbers"]["codes"], "ranges": freeze["numbers"]["ranges"]}
    g, eye = freeze["numbers"]["g"], tuple(freeze["numbers"]["eye_parts"])
    twins = freeze["numbers"]["swapped_twins_and_arm_7_stand"]
    test_people = group_people(allocation, {"test"})
    transfer_people = group_people(allocation, {"transfer_test"}) if members_doc.get("transfer_part") == "fetched" else []
    test_recs, test_dropped = read_group(args.data, plan, test_people, members_doc)
    test = Group(test_people, test_recs, numbers, g, eye)
    transfer = None
    tr_dropped = []
    if transfer_people:
        tr_recs, tr_dropped = read_group(args.data, plan, transfer_people, members_doc)
        transfer = Group(transfer_people, tr_recs, numbers, g, eye, has_belt=False)
    plan_fits = freeze["fits"]
    quality = {"schema": "interoceptomics-quality/1", "study": k.STUDY, "freeze_sha256": sha256_file(HERE / "FREEZE.json"),
               "dropped_recordings": test_dropped + tr_dropped, "masks": {}, "S1": {}}
    for mask in plan_fits:
        kept = test.kept(mask)
        quality["masks"][mask] = {f"{p[0]}/{p[1]}": {"recordings": len(v), "rows": int(sum(test.masks[r][mask].sum() for r in v))}
                                  for p, v in kept.items()}
    if transfer:
        for session in (1, 2):
            kept = transfer.kept("M6", sessions={session})
            quality["S1"][str(session)] = {f"{p[0]}/{p[1]}": {"recordings": len(v),
                                                              "rows": int(sum(transfer.masks[r]["M6"].sum() for r in v))}
                                           for p, v in kept.items()}
    quality["transfer_part"] = members_doc.get("transfer_part")
    quality_sha = write_json(out / "QUALITY-REPORT.json", quality)
    models = load_models(args.s2, freeze)
    tables = {mask: test.table(mask) for mask in plan_fits}
    templates = json_templates(args.s2, freeze)
    caus = []
    for grp in (test, transfer):
        if grp is None:
            continue
        fn = forecaster(models, grp, templates)
        caus += causality_test(grp, [p for p in grp.people if any(key[:2] == p for key in grp.rows)], numbers, fn,
                               freeze["family"] == "seq", args.processes)
    caus_doc = {"passed": all(c["passed"] for c in caus), "people": caus}
    caus_sha = write_json(out / "CAUSALITY.json", caus_doc)
    forecasts_dir = out / "forecasts"
    forecasts_dir.mkdir()
    hashes = {}

    def save(name, table, rows, values):
        p = forecasts_dir / f"{name.replace(':', '__')}.npz"
        np.savez(p, person=np.array([table.person[i] for i in rows], dtype=np.int64).reshape(-1, 2),
                 session=np.array([table.keys[i][2] for i in rows], dtype=np.int64),
                 hp=table.hp[rows], forecast=values)
        hashes[p.name] = sha256_file(p)

    for mask, arms in plan_fits.items():
        table = tables[mask]
        allrows = np.arange(len(table))
        h = 2.0 if "_" not in mask else float(mask.split("_")[1])
        for name, values in baseline_forecasts(table, h).items():
            save(f"{mask}:{name}", table, allrows, values)
        for arm in arms:
            tmpl = template_on(templates, table) if arm == "7" else None
            d = {"X": table.flat(arm, tmpl), "S": table.series(arm) if freeze["family"] == "seq" else None,
                 "Hh": table.head_inputs(arm, tmpl)}
            rows = allrows[np.isfinite(d["X"][:, -1])] if arm == "7" else allrows
            values = table.I1[rows] + mean_forecast(models[f"{mask}:{arm}"], d, rows)
            save(f"{mask}:{arm}", table, rows, values)
            if arm == "7":
                d1 = {"X": table.flat("1"), "S": None, "Hh": table.H}
                save("M1:1t", table, rows, table.I1[rows] + mean_forecast(models["M1:1"], d1, rows))
        for fit_name in [f for f in models if f.startswith(f"ridge-{mask}:")]:
            arm = fit_name.split(":")[1]
            d = {"X": table.flat(arm), "S": None, "Hh": table.H}
            save(fit_name, table, allrows, table.I1 + mean_forecast(models[fit_name], d, allrows))
    if transfer:
        for session in (1, 2):
            table = transfer.table("M6", sessions={session})
            allrows = np.arange(len(table))
            for name, values in baseline_forecasts(table, 2.0).items():
                save(f"S1-{session}:{name}", table, allrows, values)
            for arm in plan_fits["M6"]:
                d = {"X": table.flat(arm), "S": table.series(arm) if freeze["family"] == "seq" else None, "Hh": table.H}
                save(f"S1-{session}:{arm}", table, allrows, table.I1 + mean_forecast(models[f"M6:{arm}"], d, allrows))
    lock = {"schema": "interoceptomics-score-lock/1", "study": k.STUDY, "written": utc(),
            "freeze_sha256": sha256_file(HERE / "FREEZE.json"), "quality_report_sha256": quality_sha,
            "causality_sha256": caus_sha, "members_d2_sha256": sha256_file(Path(args.data) / "MEMBERS-D2.json"),
            "forecasts_sha256": hashes, "causality_passed": caus_doc["passed"]}
    write_json(out / "SCORE-LOCK.json", lock)
    print("S3 complete: QUALITY-REPORT.json and SCORE-LOCK.json written; no error computed")


def json_templates(s2, freeze):
    """TEMPLATE.json of stage S2 (checked against the freeze) as {(experiment, session, stim): {j: value}}."""
    p = Path(s2) / "TEMPLATE.json"
    if sha256_file(p) != freeze["template_sha256"]:
        raise Stop("TEMPLATE.json differs from the freeze")
    doc = json.loads(p.read_bytes())
    return {tuple(int(x) for x in key.split("/")): {int(j): v for j, v in c.items()} for key, c in doc.items()}


# ---------------------------------------------------------------------- S4


def public_has(names, here=HERE):
    """True if the public main branch (ls-remote tip, equal to the fetched local copy) holds each file
    byte for byte as in this folder."""
    def git(*a):
        d = subprocess.run(["git", "-C", str(here), *a], capture_output=True, text=True, check=False)
        return d.returncode, d.stdout.strip()
    code, out = git("ls-remote", PUBLIC_REPOSITORY, "refs/heads/main")
    if code != 0 or not out:
        return False, "the public repository did not answer"
    tip = out.split()[0]
    code, local = git("rev-parse", "--verify", "--quiet", "refs/remotes/origin/main")
    if local != tip:
        return False, "the fetched local copy of the public main branch is not the public tip"
    for name in names:
        data = (here / name).read_bytes()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
        code, b = git("rev-parse", "--verify", "--quiet", f"{tip}:{FOLDER_IN_REPOSITORY}/{name}")
        if b != blob:
            return False, f"{name} is not on the public main branch byte for byte"
    return True, tip


def lock_problems(lock, freeze_sha, here, s3, data):
    """Differences between the files S4 reads and SCORE-LOCK.json: FREEZE.json, QUALITY-REPORT.json,
    MEMBERS-D2.json (in this folder and in the stage's data), CAUSALITY.json and every forecast file."""
    problems = []
    if lock.get("freeze_sha256") != freeze_sha:
        problems.append("SCORE-LOCK.json does not name this FREEZE.json")
    if lock.get("quality_report_sha256") != sha256_file(here / "QUALITY-REPORT.json"):
        problems.append("QUALITY-REPORT.json differs from the score lock")
    for where in (here / "MEMBERS-D2.json", Path(data) / "MEMBERS-D2.json"):
        if not where.is_file() or lock.get("members_d2_sha256") != sha256_file(where):
            problems.append(f"{where.name} ({'folder' if where.parent == here else 'data'}) differs from the score lock")
    causality = Path(s3) / "CAUSALITY.json"
    if not causality.is_file() or lock.get("causality_sha256") != sha256_file(causality):
        problems.append("CAUSALITY.json differs from the score lock")
    for name, digest in lock.get("forecasts_sha256", {}).items():
        f = Path(s3) / "forecasts" / name
        if not f.is_file() or sha256_file(f) != digest:
            problems.append(f"{name} differs from the score lock")
            break
    return problems


def causality_outcome(s3, lock, here=HERE):
    """The causality record of S3 for results.json; a failure needs DEVIATIONS.md to name the SHA-256 of
    CAUSALITY.json (a numbered deviation) before S4 scores."""
    doc = json.loads((Path(s3) / "CAUSALITY.json").read_bytes())
    if bool(doc.get("passed")) != bool(lock.get("causality_passed")):
        raise Stop("SCORE-LOCK.json and CAUSALITY.json disagree on the causality test")
    if doc.get("passed"):
        return {"passed": True, "people": len(doc.get("people", []))}
    if not fetch.deviations_name(here, lock["causality_sha256"]):
        raise Stop("the causality test failed at S3: DEVIATIONS.md must record it as a numbered deviation that "
                   "names the SHA-256 of CAUSALITY.json before S4 scores")
    failing = [c for c in doc.get("people", []) if not c.get("passed")]
    return {"passed": False, "people": len(doc.get("people", [])), "causality_sha256": lock["causality_sha256"],
            "failing_people": [c["person"] for c in failing],
            "failures": [dict(f, person=c["person"]) for c in failing for f in c.get("failures", [])]}


def stage_s4(args):
    lock = load("SCORE-LOCK.json")
    causality_failed = not lock.get("causality_passed", False)
    public = ("FREEZE.json", "QUALITY-REPORT.json", "SCORE-LOCK.json", "MEMBERS-D2.json") + \
        (("DEVIATIONS.md",) if causality_failed else ())
    ok, tip = public_has(public)
    if not ok:
        raise Stop(f"seal C3 is not public: {tip}")
    freeze = load("FREEZE.json")
    problems = folder_problems(freeze) + lock_problems(lock, sha256_file(HERE / "FREEZE.json"), HERE, args.s3, args.data)
    if problems:
        raise Stop("this folder or the files of S3 differ from FREEZE.json or SCORE-LOCK.json: " + "; ".join(problems))
    causality = causality_outcome(args.s3, lock)
    labelling = freeze["labelling"] if causality["passed"] else freeze["labelling_if_causality_failed"]
    out = new_dir(args.out)
    forecasts = {}
    for name in lock["forecasts_sha256"]:
        z = np.load(Path(args.s3) / "forecasts" / name, allow_pickle=False)
        forecasts[name[:-4].replace("__", ":")] = {"person": [tuple(int(v) for v in x) for x in z["person"]], "hp": z["hp"],
                                                       "forecast": z["forecast"], "session": z["session"]}
    errors = results.rmse_table(forecasts)
    quality = load("QUALITY-REPORT.json")
    eligible = {m: [tuple(map(int, p.split("/"))) for p in v] for m, v in quality["masks"].items()}
    eligible["P1"], eligible["P2"] = eligible.get("M1", []), eligible.get("M2", [])
    transfer = {int(s): [tuple(map(int, p.split("/"))) for p in v] for s, v in quality.get("S1", {}).items()} or None
    twins = freeze["numbers"]["swapped_twins_and_arm_7_stand"]
    res = results.score(errors, eligible, twins, transfer)
    if quality.get("transfer_part") != "fetched":
        res["S1"] = {c: {"label": "Not run", "reason": quality.get("transfer_part")} for c in ("attentive", "distracted")}
    res["descriptive"] = results.descriptive(errors, eligible, freeze["family"])
    res["robustness"] = results.robustness(res, errors)
    res["sentences"] = {"lead": results.lead_sentence(res),
                        **{v: results.filled_sentence(v, res["verdicts"][v]) for v in results.VERDICTS}}
    res["causality"] = causality
    res["labelling"] = labelling
    res["groups"] = group_counts(args.data)
    res.update(schema="interoceptomics-results/1", study=k.STUDY, protocol_version=k.PROTOCOL_VERSION,
               written=utc(), public_tip=tip, score_lock_sha256=sha256_file(HERE / "SCORE-LOCK.json"))
    write_json(out / "results.json", res)
    write_json(out / "ERRORS-PER-PERSON.json",
               {fit: {f"experiment{p[0]}/sub-{p[1]:02d}": v for p, v in sorted(e.items())} for fit, e in errors.items()})
    print("S4 complete: results.json written once")


def group_counts(data):
    """Counts by sex and the median and range of age per group, from each experiment's participants.tsv
    (fetched at D2 with the root metadata, never read before S4), never per person. Each table is read only
    if its SHA-256 equals the one in MEMBERS-D2.json; a table that is missing or differs gives no counts for
    its experiment, and the reason is reported."""
    allocation = load("ALLOCATION.json")
    members = json.loads((Path(data) / "MEMBERS-D2.json").read_bytes()).get("members", {})
    out, notes = {}, {}
    for e in ("experiment2", "experiment3", "experiment4", "experiment5"):
        key = f"{e}/participants.tsv"
        p = Path(data) / key
        if key not in members or not p.is_file():
            notes[e] = "participants.tsv was not fetched"
            continue
        if sha256_file(p) != members[key]:
            notes[e] = "participants.tsv differs from MEMBERS-D2.json; not read"
            continue
        rows = {r["participant_id"]: r for r in csv.DictReader(io.StringIO(p.read_text(encoding="utf-8")), delimiter="\t")}
        for row in allocation["people"][e]:
            r = rows.get(row["subject"])
            if r is None:
                continue
            g = out.setdefault(row["group"], {"sex": {}, "ages": []})
            g["sex"][r.get("Sex", "n/a")] = g["sex"].get(r.get("Sex", "n/a"), 0) + 1
            try:
                g["ages"].append(float(r.get("Age")))
            except (TypeError, ValueError):
                pass
    for g in out.values():
        ages = g.pop("ages")
        g["age_median"] = float(np.median(ages)) if ages else None
        g["age_range"] = [min(ages), max(ages)] if ages else None
    out.pop("reserve", None)
    if notes:
        out["not_counted"] = notes
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="stage", required=True)
    a2 = sub.add_parser("s2")
    a2.add_argument("--data", required=True)
    a2.add_argument("--out", required=True)
    a2.add_argument("--processes", type=int, default=8)
    a3 = sub.add_parser("s3")
    a3.add_argument("--data", required=True)
    a3.add_argument("--s2", required=True)
    a3.add_argument("--out", required=True)
    a3.add_argument("--processes", type=int, default=8)
    a4 = sub.add_parser("s4")
    a4.add_argument("--data", required=True)
    a4.add_argument("--s3", required=True)
    a4.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    try:
        {"s2": stage_s2, "s3": stage_s3, "s4": stage_s4}[args.stage](args)
        return 0
    except Stop as reason:
        print(f"stopped: {reason}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
