#!/usr/bin/env python3
"""Time one fit of each family on invented arrays of the expected size (PROTOCOL.md section 23).

Usage (the track's virtual environment, one CPU of 8 to 15, isolated mode):

    taskset -c 8 python -I timing_probe.py --out TIMING-PROBE.json

Invented arrays only: 129,000 rows of 42 invented people; arm 3's 115 inputs for ridge and the small
network; 64 bins of 8 channels and the 12 heart-timing inputs for the sequence model. Each family is
fitted once with its full budget, single-threaded. The record gives the measured seconds, the
predicted hours of every fit of S2 on eight processes, the rule's decision on the sequence model
(dropped if its fits are predicted to take more than 3 hours), and, for the small network, the size of
the weights under each of the two L2 penalties (so that the grid can be seen to act).
"""

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_name] = "1"                      # one thread per process (section 12), before NumPy loads

import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pipeline import constants as k  # noqa: E402
from pipeline.models import fit_mlp, fit_ridge, fit_seq  # noqa: E402

ROWS, PEOPLE = 129000, 42
FITS_MLP = 924 + 30          # arm-and-mask fits with the small network chosen, plus the family choice
FITS_SEQ = 504 + 15
PROCESSES = 8
LIMIT_HOURS = 3.0


def invented(seed=20261205):
    rng = np.random.default_rng(seed)
    person = np.sort(rng.integers(0, PEOPLE, ROWS))
    X = rng.normal(0, 1, (ROWS, k.BLOCK_SIZES["H"] + k.BLOCK_SIZES["B"] + k.BLOCK_SIZES["E"]))
    y = X[:, :5].sum(axis=1) * 3 + rng.normal(0, 30, ROWS)
    S = rng.normal(0, 1, (ROWS, k.SEQ_STEPS, 8)).astype(np.float32)
    return person, X, y, S


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        print(f"refused: {out} exists", file=sys.stderr)
        return 3
    import torch
    person, X, y, S = invented()
    record = {"schema": "interoceptomics-timing-probe/1", "study": k.STUDY, "rows": ROWS, "people": PEOPLE,
              "python": platform.python_version(), "numpy": np.__version__, "torch": torch.__version__,
              "threads": 1, "seconds": {}}
    t = time.perf_counter()
    fit_ridge(X, y, person, 10.0)
    record["seconds"]["ridge"] = round(time.perf_counter() - t, 2)
    norms = {}
    for l2 in k.MLP_L2:
        t = time.perf_counter()
        m = fit_mlp(X, y, person, l2, k.NET_SEEDS[0])
        record["seconds"][f"mlp_l2_{l2}"] = round(time.perf_counter() - t, 2)
        norms[str(l2)] = float(np.sqrt(sum(float((w.astype(np.float64) ** 2).sum()) for w in m["W"])))
    t = time.perf_counter()
    fit_seq(S, X[:, :k.BLOCK_SIZES["H"]], y, person, k.NET_SEEDS[0])
    record["seconds"]["seq"] = round(time.perf_counter() - t, 2)
    mlp_s = max(v for n, v in record["seconds"].items() if n.startswith("mlp"))
    record["predicted_hours_on_8_processes"] = {
        "mlp": round(FITS_MLP * mlp_s / PROCESSES / 3600, 2), "seq": round(FITS_SEQ * record["seconds"]["seq"] / PROCESSES / 3600, 2)}
    record["sequence_model_kept"] = record["predicted_hours_on_8_processes"]["seq"] <= LIMIT_HOURS
    record["mlp_weight_norms_by_l2"] = norms
    record["rule"] = "the sequence model is dropped before C0 if its fits are predicted to take more than 3 hours"
    out.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print(json.dumps(record, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
