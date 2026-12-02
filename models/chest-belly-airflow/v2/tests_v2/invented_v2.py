"""Invented weights, people and records for the tests of version 2. No value here comes from the
dataset or from a fitted model: every weight is drawn from a seeded generator, except R1's two
gains, which are the frozen numbers the loader requires."""

import json
from pathlib import Path

import numpy as np

from v2lib import arms
from v2lib import constants as k
from v2lib.v1code import fe, rd, run_s2

TEST_S1 = {
    "G_seconds": 0.1,
    "tape_steps_divided_by_row_period": False,
    "band_counts": {"gauge": 3, "inspiratory": 3, "expiratory": 3},
    "E": 19_000,
    "smallest_tape_range_mm": 1.0,
}
FLAG_NUMBERS = {"shutter_R_cmH2O": 6.625, "movement_mm_per_100_rows": {"chest": 4.8, "belly": 4.7}}
TABLE = {"height_cm": 170.0, "weight_kg": 70.0, "sex": 1.0, "chest_depth_cm": 20.0, "chest_width_cm": 30.0}


def invented_person(seed=1, rows=20_000, subject=900):
    from tests.invented import invented_counts          # version 1's invented recordings
    rec = rd.recording_from_columns(invented_counts(rows=rows, seed=seed))
    return fe.build_person(subject, rec, TABLE, TEST_S1), rec.columns()


def _scaler(rng, tapes, blocks):
    return {"tape_mean": rng.normal(0, 0.01, tapes), "tape_sd": rng.uniform(0.5, 1.5, tapes),
            "block_mean": rng.normal(0, 1, blocks), "block_sd": rng.uniform(0.5, 1.5, blocks),
            "size_fill": rng.normal(100, 10, 7)}


def _network(rng, kind, spec):
    if kind == "A2":
        n = spec.n_inputs()
        return {"0.weight": rng.normal(0, 0.1, (64, n)), "0.bias": rng.normal(0, 0.1, 64),
                "2.weight": rng.normal(0, 0.1, (64, 64)), "2.bias": rng.normal(0, 0.1, 64),
                "4.weight": rng.normal(0, 0.1, (1, 64)), "4.bias": rng.normal(0, 0.1, 1)}
    w, c = {}, len(spec.tape_index())
    for layer in (0, 2, 4, 6, 8):
        w[f"body.{layer}.weight"] = rng.normal(0, 0.2, (16, c, 5))
        w[f"body.{layer}.bias"] = rng.normal(0, 0.1, 16)
        c = 16
    extra = len(spec.level_index()) + len(spec.size_index())
    w.update({"head.0.weight": rng.normal(0, 0.2, (16, 16 + extra)), "head.0.bias": rng.normal(0, 0.1, 16),
              "head.2.weight": rng.normal(0, 0.2, (1, 16)), "head.2.bias": rng.normal(0, 0.1, 1)})
    return w


def write_weights(root, seed=0, gains=k.R1_GAINS, list_them=True):
    """Invented weights of every frozen arm and of the fold arms, in the published layout."""
    root = Path(root)
    rng = np.random.default_rng(seed)
    hashes = {}
    for name, arm in arms.ARMS.items():
        base = f"weights/{name}"
        if arm["kind"] == "two gains":
            hashes.update(run_s2.save_arrays(root, base, {"gains": np.array(gains)}))
            continue
        spec = fe.InputSpec(**arm["spec"])
        blocks = len(spec.level_index()) + len(spec.size_index())
        hashes.update(run_s2.save_arrays(root, base + "/scaler", _scaler(rng, len(spec.tape_index()), blocks)))
        if arm["kind"] == "A1":
            hashes.update(run_s2.save_arrays(root, base + "/linear", {"weights": rng.normal(0, 0.01, 100), "offset": np.array([0.01])}))
            continue
        for s in arm["seeds"]:
            hashes.update(run_s2.save_arrays(root, f"{base}/seed-{s}", _network(rng, arm["kind"], spec)))
    spec = fe.InputSpec(**arms.SPEC_A3)
    for fold in arms.FOLDS:
        hashes.update(run_s2.save_arrays(root, f"fold-weights/fold-{fold}/A3/scaler", _scaler(rng, 2, 11)))
        hashes.update(run_s2.save_arrays(root, f"fold-weights/fold-{fold}/A3/seed-{arms.FOLD_SEED}", _network(rng, "A3", spec)))
        hashes.update(run_s2.save_arrays(root, f"fold-weights/fold-{fold}/R1", {"gains": rng.uniform(0.2, 0.8, 2)}))
    if list_them:
        (root / arms.WEIGHTS_LIST).write_text(json.dumps({"files": hashes}, indent=1), encoding="utf-8")
    return hashes


def record(subject, cell, L1, L2=1.0, E_R1=0.4, n_common=20_000, excluded=None, E_R0=0.6, U1=0.35, sex=1.0):
    """An invented person record of results.py with given log ratios."""
    E_M = E_R1 / np.exp(L1)
    E_S = E_M * np.exp(L2)
    E = {"R0": E_R0, "R1": E_R1, "R1d": E_R1, "A1": E_R1 * 0.97, "A2": E_R1 * 0.95, "M*": E_M, "C-stale": E_S,
         "C-nosize": E_M * 1.02, "chest-only": E_M * 1.3, "belly-only": E_M * 1.4, "U1": U1}
    return {"subject": subject, "cell": cell, "sex": sex, "excluded": excluded, "n_common": n_common, "E": E,
            "swap": {"rows": n_common, "E_C-swap": E_R0 * 1.05, "E_R0": E_R0},
            "by_step": {"R0": {"no mask pressure": [10.0, 100], "4.0": [20.0, 100]}, "R1": {"4.0": [8.0, 100]},
                        "M*": {"4.0": [6.0, 100]}},
            "flags": {"shutter": {a: {"inside": None, "outside": E[a]} for a in ("R0", "R1", "M*")},
                      "movement": {a: {"inside": E[a] * 1.2, "outside": E[a]} for a in ("R0", "R1", "M*")}},
            "raw": {"R0": 0.7, "R1": 0.5, "A1": 0.45, "U1": 0.4, "M* (frozen, not refitted)": 0.5},
            "own_zero": {"R0": 0.6, "R1": 0.42, "A1": 0.4, "U1": 0.36, "M* (frozen, not refitted)": 0.33},
            "ladder": {h: {"R0": 0.6, "R1": 0.45 + int(h) / 1000, "A1": 0.44 + int(h) / 1000} for h in ("20", "50", "100")}}


CELLS = ["Normal Female", "Asthmatic Female", "Normal Male", "Smoker Male", "Asthmatic Male", "Vaper Female",
         "Smoker Female", "Vaper Male"]


def records_32(L1_values, L2_values=None, **kwargs):
    L2_values = [1.0] * 32 if L2_values is None else L2_values
    return [record(100 + i, CELLS[i // 4], L1_values[i], L2_values[i], sex=float(i % 2), **kwargs) for i in range(32)]
