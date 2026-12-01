"""Model choice inside the fitting people (PROTOCOL.md section 13; PROTOCOL.json model_selection).

Fit on five folds, estimate the sixth, and take each held-out person's mean absolute error on
their common rows. The fold error of an arm is the mean of these per-person errors. Only people
with at least 15,000 common rows are fitted or scored.
"""

import numpy as np

from . import constants as k


def eligible(people):
    return [p for p in people if p.n_common >= k.MIN_COMMON_ROWS]


def mean_absolute_error(prediction, target):
    return float(np.mean(np.abs(np.asarray(prediction) - np.asarray(target))))


def fold_errors(people, folds, fit, predict):
    """Per-person held-out errors. folds: {fold number: [subjects]} from ALLOCATION.json.
    fit(train_people) returns a model; predict(model, person) returns estimates at the person's
    common rows."""
    by_subject = {p.subject: p for p in eligible(people)}
    errors = {}
    for fold in sorted(folds, key=int):
        held = [by_subject[s] for s in folds[fold] if s in by_subject]
        train = [p for s, p in by_subject.items() if s not in set(folds[fold])]
        if not held:
            continue
        model = fit(train)
        for p in held:
            errors[p.subject] = mean_absolute_error(predict(model, p), p.y[p.common])
    return errors


def fold_error(errors):
    return float(np.mean(list(errors.values())))


def choose_lowest(errors, tie_preference):
    """The setting with the lowest fold error. A tie means errors equal as computed in 64-bit
    floating point; tie_preference lists the settings in the order that wins a tie (larger k,
    25 tape steps, smaller D)."""
    best = min(errors.values())
    tied = [s for s in errors if errors[s] == best]
    return min(tied, key=tie_preference.index)


def choose_k(errors):
    return choose_lowest(errors, sorted(errors, reverse=True))


def choose_history(errors):
    return choose_lowest(errors, sorted(errors))


def choose_delay(errors):
    return choose_lowest(errors, sorted(errors))


def choose_mstar(candidate_errors):
    """M* is the simplest candidate, in the order A1, A2, A3, whose fold error is at most 1.01
    times the lowest fold error among the three. A candidate that left the candidates under the
    slow-fit rule is absent from candidate_errors."""
    lowest = min(candidate_errors.values())
    for name in k.CANDIDATE_ORDER:
        if name in candidate_errors and candidate_errors[name] <= k.MSTAR_TOLERANCE * lowest:
            return name
    raise RuntimeError("no candidate")
