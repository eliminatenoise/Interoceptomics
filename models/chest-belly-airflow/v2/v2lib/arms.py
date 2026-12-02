"""The arms of protocol version 2 (PROTOCOL-V2.md sections 4, 11 and 14).

Every arm that carries or sits beside a verdict is frozen: version 1's final fits on its 41
fitting people with at least 15,000 common rows, read from their NumPy files, each file checked
against its SHA-256. The only fits made under version 2 are the closed-form descriptive fits of
stage P (raw form, own sensor zero, horizon ladder) and U1, which is fitted on each scored
person's own rows 1 to 6,000 as in version 1. No network is fitted.
"""

import hashlib
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

from . import constants as k
from .v1code import fe, ft, q1, rd, run_s2, s1rules, sc1

WEIGHTS_LIST = "WEIGHTS-SHA256.json"
SPEC_A1 = dict(steps=50, delay=0, tapes="both", level=False, size=False, sequence=False)
SPEC_A2 = dict(steps=50, delay=0, tapes="both", level=True, size=True, sequence=False)
SPEC_A3 = dict(steps=125, delay=0, tapes="both", level=True, size=True, sequence=True)
SEEDS = list(k.MSTAR_SEEDS)
A1_K = 0.1

# Version 1's final arms exactly as run/FINAL.json describes them (P1 checks the equality).
ARMS = {
    "R1": {"kind": "two gains", "delay_rows": 0},
    "R1d": {"kind": "two gains", "delay_rows": 0},
    "A1": {"kind": "A1", "spec": SPEC_A1, "penalty_k": A1_K},
    "A2": {"kind": "A2", "spec": SPEC_A2, "seeds": SEEDS, "updates": 20000, "batch": 1024},
    "A3": {"kind": "A3", "spec": SPEC_A3, "seeds": SEEDS, "updates": 10000, "batch": 256},
    "C-stale": {"kind": "A3", "spec": dict(SPEC_A3, delay=100), "seeds": SEEDS, "updates": 10000, "batch": 256},
    "C-nosize": {"kind": "A3", "spec": dict(SPEC_A3, size=False), "seeds": SEEDS, "updates": 10000, "batch": 256},
    "chest-only": {"kind": "A3", "spec": dict(SPEC_A3, tapes="chest"), "seeds": SEEDS, "updates": 10000, "batch": 256},
    "belly-only": {"kind": "A3", "spec": dict(SPEC_A3, tapes="belly"), "seeds": SEEDS, "updates": 10000, "batch": 256},
}
FOLDS = (1, 2, 3, 4, 5, 6)
FOLD_SEED = 20261128
DESCRIPTIVE_FORMS = ("raw", "own-zero", "ladder-20", "ladder-50", "ladder-100")


def arms_with_files(prefix="weights"):
    return {name: dict(arm, files=f"{prefix}/{name}") for name, arm in ARMS.items()}


def same_as_final(final_arms):
    """Whether run/FINAL.json describes the arms exactly as ARMS does (files aside)."""
    differences = []
    for name, arm in ARMS.items():
        theirs = {key: v for key, v in final_arms.get(name, {}).items() if key not in ("files", "gains_L_per_s_per_mm")}
        if theirs != arm:
            differences.append(name)
    if set(final_arms) != set(ARMS):
        differences.append("set of arms")
    return differences


# ------------------------------------------------------------------ files and hashes


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_hash_list(root):
    data = json.loads((Path(root) / WEIGHTS_LIST).read_text(encoding="utf-8"))
    return data["files"]


def check_files(root, hashes, under=("weights", "fold-weights")):
    """Every listed file equals its SHA-256, and no unlisted .npy file lies under the weight
    folders. Returns the list of problems (empty when all is well)."""
    root = Path(root)
    problems = [rel for rel, digest in sorted(hashes.items())
                if not (root / rel).is_file() or sha256_file(root / rel) != digest]
    for folder in under:
        for path in sorted((root / folder).rglob("*.npy")) if (root / folder).is_dir() else []:
            rel = path.relative_to(root).as_posix()
            if rel not in hashes:
                problems.append(f"unlisted {rel}")
    return problems


def load_frozen(root, hashes=None):
    """The frozen arms from root/weights, every file checked first. 'M*' is A3."""
    root = Path(root)
    hashes = read_hash_list(root) if hashes is None else hashes
    problems = check_files(root, {rel: d for rel, d in hashes.items() if rel.startswith("weights/")}, under=("weights",))
    if problems:
        raise SystemExit(f"Weight files differ from {WEIGHTS_LIST}: {problems[:5]}; stop.")
    table = {"arms": arms_with_files()}
    models = {name: run_s2.load_arm(root, table, name) for name in ARMS}
    gains = tuple(float(g) for g in models["R1"].gains)
    if gains != k.R1_GAINS:
        raise SystemExit(f"R1's gains {gains} are not the frozen gains {k.R1_GAINS}; stop.")
    models["M*"] = models[k.MSTAR]
    return models


def load_fold_arms(root, fold):
    """Fold `fold`'s saved R1 gains and A3 weights (seed 20261128), as version 1's folds fitted
    them on the other five folds."""
    root = Path(root)
    a3 = ft.Network("A3", fe.InputSpec(**SPEC_A3), run_s2.scaler_from(run_s2.load_arrays(root, f"fold-weights/fold-{fold}/A3/scaler")),
                    [run_s2.load_arrays(root, f"fold-weights/fold-{fold}/A3/seed-{FOLD_SEED}")], (FOLD_SEED,), 10000, [])
    r1 = ft.TwoGains(run_s2.load_arrays(root, f"fold-weights/fold-{fold}/R1")["gains"], 0)
    return {"R1": r1, "A3": a3}


# ------------------------------------------------------------------ people and targets


def eligible_for_scoring(person):
    return person.n_common >= k.MIN_COMMON_ROWS_SCORING


def eligible_for_fitting(person):
    return person.n_common >= k.MIN_COMMON_ROWS_FITTING


def raw_person(person):
    """The person with the raw form as the target (section 11, J6)."""
    return replace(person, y=person.raw)


def own_zero_person(person):
    """The person with each differential sensor's zero at the person's most frequent count in
    rows 1 to 6,000 (the smallest of tied counts), the target formed as in section 9."""
    zi = s1rules.most_frequent_count(person.extra["inspiratory"])[0]
    ze = s1rules.most_frequent_count(person.extra["expiratory"])[0]
    F = rd.flow_own_zero(person.extra["inspiratory"], person.extra["expiratory"], zi, ze)
    return replace(person, F=F, y=fe.primary_target(F, person.valid, person.rows), raw=fe.raw_target(F, person.rows),
                   extra=dict(person.extra, own_zero_counts=(zi, ze)))


def form_person(person, form):
    if form == "raw":
        return raw_person(person)
    if form == "own-zero":
        return own_zero_person(person)
    if form.startswith("ladder-"):
        return fe.later_window_person(person, int(form.split("-")[1]))
    raise ValueError(form)


# ------------------------------------------------------------------ closed-form descriptive fits


def fit_descriptive(people):
    """Stage P6: R1 and A1 (k = 0.1) refitted in closed form, on the given people (version 1's 41
    fitting people with at least 15,000 common rows), for each descriptive form. Returns
    {form: {"R1": TwoGains, "A1": Ridge}}."""
    if any(not eligible_for_fitting(p) for p in people):
        raise ValueError("descriptive fits use people with at least 15,000 common rows only")
    spec = fe.InputSpec(**SPEC_A1)
    out = {}
    for form in DESCRIPTIVE_FORMS:
        changed = [form_person(p, form) for p in people]
        out[form] = {"R1": ft.fit_two_gains(changed, 0), "A1": ft.fit_ridge(changed, spec, penalties=(A1_K,))[A1_K]}
    return out


def save_descriptive(root, fits):
    hashes = {}
    for form, models in fits.items():
        base = f"weights/descriptive/{form}"
        hashes.update(run_s2.save_arrays(Path(root), f"{base}/R1", {"gains": models["R1"].gains}))
        hashes.update(run_s2.save_arrays(Path(root), f"{base}/A1/scaler", run_s2.scaler_arrays(models["A1"].scaler)))
        hashes.update(run_s2.save_arrays(Path(root), f"{base}/A1/linear",
                                         {"weights": models["A1"].weights, "offset": np.array([models["A1"].offset])}))
    return hashes


def load_descriptive(root):
    table = {"arms": {}}
    for form in DESCRIPTIVE_FORMS:
        table["arms"][f"{form}/R1"] = {"kind": "two gains", "delay_rows": 0, "files": f"weights/descriptive/{form}/R1"}
        table["arms"][f"{form}/A1"] = {"kind": "A1", "spec": SPEC_A1, "penalty_k": A1_K, "files": f"weights/descriptive/{form}/A1"}
    loaded = {name: run_s2.load_arm(Path(root), table, name) for name in table["arms"]}
    return {form: {"R1": loaded[f"{form}/R1"], "A1": loaded[f"{form}/A1"]} for form in DESCRIPTIVE_FORMS}


# ------------------------------------------------------------------ estimates of one person


def frozen_estimates(models, person, rows=None):
    """Estimates of every frozen arm, R0 and U1 at the rows (default: the common rows)."""
    rows = person.common_rows if rows is None else np.asarray(rows)
    out = {"R0": np.zeros(rows.size)}
    for name in ("R1", "R1d", "A1", "A2", "M*", "C-stale", "C-nosize", "chest-only", "belly-only"):
        out[name] = models[name].predict(person, rows)
    rule = ft.fit_person_rule(person)
    out["U1"] = None if rule is None else rule.predict(person, rows)
    return out, rule


def form_estimates(models, descriptive, person, form):
    """Rows, target and estimates of one descriptive form: R0, R1 and A1 refitted for the form;
    for raw and own-zero also U1 (the person's own rule) and the frozen M* without a refit."""
    p = form_person(person, form)
    rows, y = p.common_rows, p.y[p.common]
    est = {"R0": np.zeros(rows.size), "R1": descriptive[form]["R1"].predict(p, rows), "A1": descriptive[form]["A1"].predict(p, rows)}
    if not form.startswith("ladder-"):
        est["M* (frozen, not refitted)"] = models["M*"].predict(p, rows)
        rule = ft.fit_person_rule(p)
        if rule is not None:
            est["U1"] = rule.predict(p, rows, raw=(form == "raw"))
    return rows, y, est


def step_labels(person, rows=None):
    """The pressure step of each row: 'no mask pressure' or the step in cmH2O as text."""
    steps = sc1.step_of_issue_rows(person, rows)
    return np.array(["no mask pressure" if np.isnan(s) else f"{s:.1f}" for s in steps])


def flag_rows(person, s1_numbers, rows=None):
    """Shutter and movement flags at the rows (version 1, section 10 and 17 items 10 and 11)."""
    rows = person.common_rows if rows is None else np.asarray(rows)
    cand, rises = q1.shutter_candidates(person.F, person.extra["P"])
    shutter = q1.shutter_flag(person.F.size, cand, rises, s1_numbers["shutter_R_cmH2O"])[rows - 1]
    thresholds = (s1_numbers["movement_mm_per_100_rows"]["chest"], s1_numbers["movement_mm_per_100_rows"]["belly"])
    movement_all = q1.movement_flag(person.C, person.B, person.rows, thresholds)
    movement = movement_all[np.searchsorted(person.rows, rows)]
    return shutter, movement


def swap_estimates(models, person, partner):
    """C-swap (version 1, section 11): the frozen M* fed the partner's complete input, on the rows
    common to both people, against the person's own target."""
    return ft.swap_estimates(models["M*"], person, partner)
