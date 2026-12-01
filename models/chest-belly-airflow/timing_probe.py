#!/usr/bin/env python3
"""Timing probe for the chest-belly-airflow study, on invented arrays only.

The probe reads no recording and no file of the dataset. It invents tape and
flow series with the shape the protocol expects (48 fitting people, 100,000
rows each, one estimate every 4 rows from row 9,000), builds the inputs the
protocol defines, and times one fit of each arm with the budgets the protocol
fixes. The numbers it produces say how long the fits take; they say nothing
about how well any arm estimates airflow.

Usage (8 threads on CPUs 8 to 15, no graphics processor):

    taskset -c 8-15 python timing_probe.py --output TIMING-PROBE.json
    taskset -c 8-15 python timing_probe.py --quick      # short check, no file

Needs NumPy and PyTorch (CPU build) at the versions pinned in PROTOCOL.json.
"""

import os

THREADS = 8
for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_name] = str(THREADS)
os.environ["CUDA_VISIBLE_DEVICES"] = ""

import argparse
import json
import platform
import sys
import time

import numpy as np
import torch

SEED = 20261128
ROWS = 100_000          # rows per invented person (the protocol's upper bound for the end row)
STEP = 4                # rows between estimates
FIRST_ROW = 9_000       # first scored row
TARGET_ROWS = 20        # target window
MEAN_ROWS = 6_000       # running mean of the target
LEVEL_ROWS = 3_000      # 30 s level block
A1_STEPS = 50           # 2.0 s of tape differences per tape
A3_STEPS = 125          # 5.0 s of tape differences per tape
CALIBRATION_ROWS = 6_000
DELAYS = range(0, 26)   # rows, for the two-gain rule with one shared delay
PENALTIES = (0.1, 1.0, 10.0, 100.0, 1000.0)
A2_UPDATES, A2_BATCH = 20_000, 1_024
A3_UPDATES, A3_BATCH = 10_000, 256
LEARNING_RATE, WEIGHT_DECAY = 1e-3, 1e-4


def invent(people, rng):
    """Invented tapes (mm) and flow (L/s) at row resolution; not physiology."""
    t = np.arange(ROWS, dtype=np.float64) / 100.0
    tapes = np.empty((people, 2, ROWS), dtype=np.float32)
    flow = np.empty((people, ROWS), dtype=np.float32)
    for p in range(people):
        rate = rng.uniform(0.2, 0.35)
        phase = rng.uniform(0, 2 * np.pi)
        depth = rng.uniform(0.3, 0.8)
        volume = depth * np.sin(2 * np.pi * rate * t + phase)
        q = depth * 2 * np.pi * rate * np.cos(2 * np.pi * rate * t + phase)
        flow[p] = q + rng.normal(0, 0.05, ROWS)
        for c, (base, gain) in enumerate(((900.0, 12.0), (850.0, 9.0))):
            drift = np.cumsum(rng.normal(0, 0.002, ROWS))
            tapes[p, c] = np.round((base + gain * volume + drift) / 0.034) * 0.034
    size = rng.normal(0, 1, (people, 7)).astype(np.float32)
    return tapes, flow, size


def running_mean(x, width):
    """Mean of the `width` values ending at each index (shorter at the start)."""
    total = np.cumsum(x, axis=-1, dtype=np.float64)
    out = total.copy()
    out[..., width:] = total[..., width:] - total[..., :-width]
    count = np.minimum(np.arange(1, x.shape[-1] + 1), width)
    return out / count


def features(tapes, flow):
    people = tapes.shape[0]
    rows = np.arange(0, ROWS, STEP)
    first = FIRST_ROW // STEP
    steps = rows.size
    diffs = np.zeros((people, 2, steps), dtype=np.float32)
    diffs[:, :, 1:] = tapes[:, :, rows[1:]] - tapes[:, :, rows[:-1]]
    target = (running_mean(flow, TARGET_ROWS) - running_mean(flow, MEAN_ROWS))[:, rows].astype(np.float32)
    level = np.empty((people, 4, steps), dtype=np.float32)
    level[:, 0:2] = (tapes - running_mean(tapes, LEVEL_ROWS))[:, :, rows]
    windows = np.lib.stride_tricks.sliding_window_view(tapes, LEVEL_ROWS, axis=-1)
    at = rows[rows >= LEVEL_ROWS - 1] - (LEVEL_ROWS - 1)
    span = np.zeros((people, 2, steps), dtype=np.float32)
    for p in range(people):
        chosen = windows[p][:, at]
        span[p, :, steps - at.size:] = chosen.max(axis=-1) - chosen.min(axis=-1)
    level[:, 2:4] = span
    return diffs, level, target, first


def weighted_least_squares(x, y, w, penalty=None):
    gram = (x * w[:, None]).T @ x
    if penalty is not None:
        gram = gram + penalty * np.eye(x.shape[1])
    return np.linalg.solve(gram, (x * w[:, None]).T @ y)


def fit_two_gains(tapes, target, first, delay):
    rows = np.arange(0, ROWS, STEP)[first:]
    change = tapes[:, :, rows - delay] - tapes[:, :, rows - delay - TARGET_ROWS]
    x = change.transpose(0, 2, 1).reshape(-1, 2).astype(np.float64)
    y = target[:, first:].reshape(-1).astype(np.float64)
    w = np.full(y.size, 1.0 / rows.size)
    gains = weighted_least_squares(x, y, w)
    return gains, float(np.mean(np.abs(x @ gains - y)))


def fit_person_calibrated(tapes, flow):
    rows = np.arange(TARGET_ROWS, CALIBRATION_ROWS, STEP)
    mean_flow = running_mean(flow, TARGET_ROWS)[:, rows]
    out = []
    for p in range(tapes.shape[0]):
        change = (tapes[p][:, rows] - tapes[p][:, rows - TARGET_ROWS]).T.astype(np.float64)
        x = np.column_stack([change, np.ones(rows.size)])
        out.append(np.linalg.lstsq(x, mean_flow[p].astype(np.float64), rcond=None)[0])
    return np.array(out)


def fit_ridge(diffs, target, first):
    windows = np.lib.stride_tricks.sliding_window_view(diffs, A1_STEPS, axis=-1)
    x = windows[:, :, first - A1_STEPS + 1:, :].transpose(0, 2, 1, 3).reshape(-1, 2 * A1_STEPS)
    y = target[:, first:].reshape(-1).astype(np.float64)
    per_person = target.shape[1] - first
    mean = x.mean(axis=0, dtype=np.float64)
    sd = x.std(axis=0, dtype=np.float64)
    gram = np.zeros((x.shape[1], x.shape[1]))
    moment = np.zeros(x.shape[1])
    for start in range(0, x.shape[0], 200_000):
        block = (x[start:start + 200_000].astype(np.float64) - mean) / sd
        gram += block.T @ block
        moment += block.T @ (y[start:start + 200_000] - y.mean())
    gram /= per_person
    moment /= per_person
    scale = float(np.mean(np.diag(gram)))
    return [np.linalg.solve(gram + k * scale * np.eye(gram.shape[0]), moment) for k in PENALTIES]


class SmallNetwork(torch.nn.Module):
    def __init__(self, inputs):
        super().__init__()
        self.body = torch.nn.Sequential(
            torch.nn.Linear(inputs, 64), torch.nn.ReLU(),
            torch.nn.Linear(64, 64), torch.nn.ReLU(),
            torch.nn.Linear(64, 1),
        )

    def forward(self, x):
        return self.body(x).squeeze(-1)


class SequenceNetwork(torch.nn.Module):
    """Five causal convolutions (kernel 5, dilations 1 to 16); 125 steps in, one value out."""

    def __init__(self, extra):
        super().__init__()
        layers, channels = [], 2
        for dilation in (1, 2, 4, 8, 16):
            layers += [torch.nn.Conv1d(channels, 16, kernel_size=5, dilation=dilation), torch.nn.ReLU()]
            channels = 16
        self.body = torch.nn.Sequential(*layers)
        self.head = torch.nn.Sequential(torch.nn.Linear(16 + extra, 16), torch.nn.ReLU(), torch.nn.Linear(16, 1))

    def forward(self, sequence, extra):
        last = self.body(sequence)[:, :, -1]
        return self.head(torch.cat([last, extra], dim=1)).squeeze(-1)


def train(model, batch_fn, updates, generator):
    """Absolute-error loss. A batch draws a person uniformly, then one of that
    person's rows uniformly, so each row weighs 1 / (the person's rows)."""
    optimiser = torch.optim.AdamW(model.parameters(), lr=LEARNING_RATE, weight_decay=WEIGHT_DECAY)
    schedule = torch.optim.lr_scheduler.OneCycleLR(optimiser, max_lr=LEARNING_RATE, total_steps=updates)
    last = 0.0
    for _ in range(updates):
        inputs, y = batch_fn(generator)
        loss = (model(*inputs) - y).abs().mean()
        optimiser.zero_grad(set_to_none=True)
        loss.backward()
        optimiser.step()
        schedule.step()
        last = float(loss.detach())
    return last


def fit_small_network(diffs, level, size, target, first, updates):
    people, _, steps = diffs.shape
    d, lv, sz, y = (torch.from_numpy(a) for a in (diffs, level, size, target))
    offsets = torch.arange(-A1_STEPS + 1, 1)
    torch.manual_seed(SEED)
    model = SmallNetwork(2 * A1_STEPS + 4 + 7)

    def batch(generator):
        p = torch.randint(0, people, (A2_BATCH,), generator=generator)
        s = torch.randint(first, steps, (A2_BATCH,), generator=generator)
        history = d[p[:, None], :, s[:, None] + offsets].reshape(A2_BATCH, -1)
        return (torch.cat([history, lv[p, :, s], sz[p]], dim=1),), y[p, s]

    loss = train(model, batch, updates, torch.Generator().manual_seed(SEED))
    return sum(v.numel() for v in model.parameters()), loss


def fit_sequence_network(diffs, level, size, target, first, updates):
    people, _, steps = diffs.shape
    d, lv, sz, y = (torch.from_numpy(a) for a in (diffs, level, size, target))
    offsets = torch.arange(-A3_STEPS + 1, 1)
    torch.manual_seed(SEED)
    model = SequenceNetwork(4 + 7)

    def batch(generator):
        p = torch.randint(0, people, (A3_BATCH,), generator=generator)
        s = torch.randint(first, steps, (A3_BATCH,), generator=generator)
        sequence = d[p[:, None], :, s[:, None] + offsets].transpose(1, 2)
        return (sequence, torch.cat([lv[p, :, s], sz[p]], dim=1)), y[p, s]

    loss = train(model, batch, updates, torch.Generator().manual_seed(SEED))
    return sum(v.numel() for v in model.parameters()), loss


def timed(function, *args):
    start = time.perf_counter()
    result = function(*args)
    return result, round(time.perf_counter() - start, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output")
    parser.add_argument("--quick", action="store_true", help="6 people and one fortieth of the updates")
    args = parser.parse_args()

    torch.set_num_threads(THREADS)
    torch.set_num_interop_threads(1)
    affinity = sorted(os.sched_getaffinity(0))
    if len(affinity) > THREADS:
        raise SystemExit("Run under taskset with at most 8 CPUs (the protocol uses CPUs 8 to 15).")
    people = 6 if args.quick else 48
    divide = 40 if args.quick else 1
    rng = np.random.default_rng(SEED)

    (tapes, flow, size), t_invent = timed(invent, people, rng)
    (diffs, level, target, first), t_features = timed(features, tapes, flow)
    (_, r1_error), t_r1 = timed(fit_two_gains, tapes, target, first, 0)
    _, t_r1d = timed(lambda: [fit_two_gains(tapes, target, first, delay) for delay in DELAYS])
    _, t_u1 = timed(fit_person_calibrated, tapes, flow)
    _, t_a1 = timed(fit_ridge, diffs, target, first)
    (a2_weights, _), t_a2 = timed(fit_small_network, diffs, level, size, target, first, A2_UPDATES // divide)
    (a3_weights, _), t_a3 = timed(fit_sequence_network, diffs, level, size, target, first, A3_UPDATES // divide)

    result = {
        "schema": "interoceptomics-timing-probe/1",
        "study": "chest-belly-airflow",
        "data": "invented arrays only; no recording and no dataset file was read",
        "quick_run": args.quick,
        "environment": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "numpy": np.__version__,
            "torch": torch.__version__,
            "system": platform.system(),
            "machine": platform.machine(),
            "cpu_affinity": affinity,
            "threads": torch.get_num_threads(),
            "graphics_processor_used": False,
        },
        "shape": {
            "people": people,
            "rows_per_person": ROWS,
            "estimates_per_person": diffs.shape[2] - first,
            "estimates_in_all": people * (diffs.shape[2] - first),
            "small_network_inputs": 2 * A1_STEPS + 4 + 7,
            "small_network_weights": a2_weights,
            "sequence_network_steps": A3_STEPS,
            "sequence_network_weights": a3_weights,
        },
        "seconds": {
            "invent_arrays": t_invent,
            "build_inputs_and_target": t_features,
            "R1_two_gains_one_fit": t_r1,
            "R1d_two_gains_26_delays": t_r1d,
            "U1_person_calibrated_all_people": t_u1,
            "A1_ridge_five_penalties_one_fit": t_a1,
            "A2_small_network_one_fit": t_a2,
            "A3_sequence_network_one_fit": t_a3,
        },
        "updates": {"A2": A2_UPDATES // divide, "A2_batch": A2_BATCH, "A3": A3_UPDATES // divide, "A3_batch": A3_BATCH},
        "rule": "A fit that runs more than twice its estimate (above 120 s for A2, above 240 s for A3) is stopped; the arm's updates are halved once, and if a fit is still over, the arm leaves the candidates.",
        "A3_within_limit": t_a3 <= 240,
        "note": "Times are wall-clock seconds for one run on a shared machine; errors on invented arrays are not reported.",
    }
    text = json.dumps(result, indent=2) + "\n"
    if args.output and not args.quick:
        with open(args.output, "w", encoding="ascii") as handle:
            handle.write(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
