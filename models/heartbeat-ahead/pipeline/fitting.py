"""Model choice inside the development people (PROTOCOL.md sections 12 and 13): fold fits, the
family, the penalties, final fits, forecasts and the export check.

Fits run in up to eight processes (fork), each single-threaded. A task is one fit: (mask, arm,
family, penalty, seed, training people, people to forecast). Each task also returns the fit's own time
in seconds and its training rows (revision 1), so that section 22's rule on fit times can be judged from
the S2 record."""

import multiprocessing as mp
import time

import numpy as np

from . import constants as k
from .dataset import ARMS, template_map, template_on
from .models import (export, fit_mlp, fit_ridge, fit_seq, predict_mlp, predict_ridge, predict_seq,
                     torch_predict)

_CTX = {}


def set_context(**kwargs):
    _CTX.clear()
    _CTX.update(kwargs)
    _CTX["cache"] = {}


def arm_inputs(table, arm, template):
    """{'X': flat inputs, 'S': series or None, 'Hh': inputs joined after the recurrent layer}."""
    return {"X": table.flat(arm, template), "S": None, "Hh": table.head_inputs(arm, template)}


def _inputs(mask, arm, template_key, need_series):
    key = (mask, arm, template_key, need_series)
    cache = _CTX["cache"]
    if key not in cache:
        cache.clear()                                   # one arm's inputs at a time per process
        table = _CTX["tables"][mask]
        template = _CTX["templates"].get(template_key) if arm == "7" else None
        d = arm_inputs(table, arm, template)
        if need_series:
            d["S"] = table.series(arm)
        cache[key] = d
    return cache[key]


def rows_of(table, people):
    people = set(people)
    return np.array([i for i, p in enumerate(table.person) if p in people], dtype=np.int64)


def fit_rows(family, d, y, pid, idx, penalty, seed):
    if family == "ridge":
        return fit_ridge(d["X"][idx], y[idx], pid[idx], penalty)
    if family == "mlp":
        return fit_mlp(d["X"][idx], y[idx], pid[idx], penalty, seed)
    S = d["S"][idx] if d["S"] is not None else None
    return fit_seq(S, d["Hh"][idx], y[idx], pid[idx], seed)


def predict_rows(model, d, idx):
    if model["family"] == "ridge":
        return predict_ridge(model, d["X"][idx])
    if model["family"] == "mlp":
        return predict_mlp(model, d["X"][idx])
    S = d["S"][idx] if d["S"] is not None else None
    return predict_seq(model, S, d["Hh"][idx])


def task(spec):
    """One fit and its forecasts (residuals HP - I1) for the rows of the people to forecast. A final fit
    (no people to forecast) of a network also runs the export check on every 25th training row. Returns
    (spec, forecast rows, forecasts, exported model, export difference, timing), timing = {'seconds': wall
    time of the fit alone, without its inputs, forecasts or export check; 'rows': training rows}."""
    mask, arm, family, penalty, seed, train, predict, template_key = spec
    table = _CTX["tables"][mask]
    d = _inputs(mask, arm, template_key, family == "seq")
    valid = np.ones(len(table), dtype=bool)
    if arm == "7":
        valid = np.isfinite(d["X"][:, -1])
    tr = rows_of(table, train)
    tr = tr[valid[tr]]
    pr = rows_of(table, predict)
    pr = pr[valid[pr]]
    started = time.perf_counter()
    model = fit_rows(family, d, table.y, table.pid, tr, penalty, seed)
    timing = {"seconds": time.perf_counter() - started, "rows": int(tr.size)}
    out = predict_rows(model, d, pr) if pr.size else np.zeros(0)
    check = export_check(model, d, tr) if not predict and family != "ridge" else 0.0
    return spec, pr, out, export(model), check, timing


def run(specs, processes=8):
    if processes <= 1 or len(specs) <= 1:
        return [task(s) for s in specs]
    ctx = mp.get_context("fork")
    with ctx.Pool(processes) as pool:
        return pool.map(task, specs, chunksize=1)


def per_person_rmse(table, rows, forecast_residual):
    """RMSE (ms) of I1 + forecast against HP for each person over the given rows."""
    rows = np.asarray(rows, dtype=np.int64)
    err = (table.I1[rows] + forecast_residual) - table.hp[rows]
    pid = table.pid[rows]
    out = {}
    for i in np.unique(pid):
        out[table.people[i]] = float(np.sqrt(np.mean(err[pid == i] ** 2)))
    return out


def fold_people(allocation_people):
    """{person: fold} of development people."""
    return {(int(e[len("experiment"):]), int(r["subject"][4:])): r["fold"]
            for e, rows in allocation_people.items() for r in rows if r["group"] == "development"}


def penalties_for(family):
    if family == "ridge":
        return list(k.RIDGE_PENALTIES)
    if family == "mlp":
        return list(k.MLP_L2)
    return [None]


def seeds_for(family):
    return [None] if family == "ridge" else list(k.NET_SEEDS)


def fold_specs(mask, arm, family, folds, people):
    specs = []
    for f in sorted(set(folds.values())):
        train = [p for p in people if folds[p] != f]
        test = [p for p in people if folds[p] == f]
        for penalty in penalties_for(family):
            for seed in seeds_for(family):
                specs.append((mask, arm, family, penalty, seed, tuple(train), tuple(test), ("fold", mask, f)))
    return specs


def fold_errors(table, results):
    """Fold error of each penalty: mean over people of their RMSE, the network forecast being the
    mean over seeds. results: outputs of run() for one (mask, arm, family)."""
    by_penalty = {}
    for (mask, arm, family, penalty, seed, train, test, tk), rows, out, *_ in results:
        slot = by_penalty.setdefault(penalty, {})
        for r, v in zip(rows, out):
            slot.setdefault(int(r), []).append(v)
    errors, per_person = {}, {}
    for penalty, slot in by_penalty.items():
        rows = np.array(sorted(slot), dtype=np.int64)
        mean = np.array([np.mean(slot[r]) for r in rows])
        pp = per_person_rmse(table, rows, mean)
        per_person[penalty] = pp
        errors[penalty] = float(np.mean(list(pp.values()))) if pp else np.inf
    return errors, per_person


def choose_penalty(errors):
    """Lowest fold error; a tie (equal as computed) goes to the larger penalty."""
    best = min(errors.values())
    return max(p for p, e in errors.items() if e == best) if None not in errors else None


def templates(group, folds, people, masks_tables):
    """Arm 7's templates on the M1 table: per fold from the people of the other folds, and the final
    one from all; and the final template map (written to TEMPLATE.json for stage S3)."""
    out, final = {}, {}
    if "M1" not in masks_tables:
        return out, final
    table = masks_tables["M1"]
    for f in sorted(set(folds.values())):
        fit_people = {p for p in people if folds[p] != f}
        out[("fold", "M1", f)] = template_on(template_map(group, fit_people), table)
    final = template_map(group, set(people))
    out[("final", "M1")] = template_on(final, table)
    return out, final


def export_check(model, d, rows):
    """NumPy forward pass against the library on every 25th row (within 1e-4 ms)."""
    if model["family"] == "ridge" or "torch" not in model:
        return 0.0
    idx = rows[::k.EXPORT_EVERY]
    if model["family"] == "mlp":
        a, b = predict_mlp(model, d["X"][idx]), torch_predict(model, X=d["X"][idx])
    else:
        S = d["S"][idx] if d["S"] is not None else None
        a, b = predict_seq(model, S, d["Hh"][idx]), torch_predict(model, S=S, H=d["Hh"][idx])
    return float(np.max(np.abs(a - b))) if idx.size else 0.0
