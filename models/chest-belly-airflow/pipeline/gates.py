"""Gates before the freeze (PROTOCOL.md section 14; PROTOCOL.json gates_before_the_freeze)."""

import math

import numpy as np

from . import constants as k
from . import features as fe
from . import reading as rd

# ------------------------------------------------------------------ causality test


def causality_rows(subject, common_rows):
    """200 issue rows drawn without replacement from the person's common rows (S1 completion,
    2 December 2026): numpy.random.default_rng([20261128, subject number]).choice(common rows
    in ascending order, size=200, replace=False); a person with fewer than 200 common rows has
    every common row tested. The rows are put in ascending order before the draw, so the order
    in which a caller lists them cannot change the draw. Returned in row order."""
    rng = np.random.default_rng([k.CAUSALITY_SEED, int(subject)])
    common_rows = np.unique(np.asarray(common_rows, dtype=np.int64))
    size = min(k.CAUSALITY_ROWS, common_rows.size)
    return np.sort(rng.choice(common_rows, size=size, replace=False))


def changed_columns(columns, row, subject, mode):
    """The recording (time stamp and five counts, shape (T, 6)) changed after issue row `row`.

    mode 'cut': every later row is cut off. mode 'noise': every later row is replaced by noise;
    the time stamps are kept. As written out at the S1 completion of 2 December 2026: the
    protocol draws a number "for each of the six count columns", and a count file has a time
    stamp and five count columns. numpy.random.default_rng([20261128, subject number, issue row])
    draws six whole numbers per later row in one call, integers(0, 16384, size=(number of later
    rows, 6)); the first number of each row, in the time stamp's column, is not used, and the
    other five replace the gauge, inspiratory, expiratory, chest and belly counts in that order.
    """
    columns = np.asarray(columns, dtype=np.float64)
    if columns.ndim != 2 or columns.shape[1] != k.COUNT_COLUMNS:
        raise ValueError("expected the time stamp and the five counts, shape (T, 6)")
    if mode not in ("cut", "noise"):
        raise ValueError("mode is 'cut' or 'noise'")
    if mode == "cut":
        return columns[:row].copy()
    later = columns.shape[0] - row
    out = columns.copy()
    if later > 0:
        rng = np.random.default_rng([k.CAUSALITY_SEED, int(subject), int(row)])
        noise = rng.integers(0, k.CAUSALITY_NOISE_END, size=(later, k.CAUSALITY_NOISE_DRAWS_PER_ROW))
        out[row:, 1:6] = noise[:, 1:6]
    return out


def inputs_person(subject, columns, table_values):
    """The inputs of section 9 from a (changed) recording: tape lengths, grid steps, grid level
    and size block. Quality marks are not inputs and are not built. Whether tape steps are
    divided by the time they span follows the S1 numbers (constants.S1), not the caller."""
    rec = rd.recording_from_columns(columns)
    C, B = rd.tape_mm(rec.chest), rd.tape_mm(rec.belly)
    factor = fe.step_factor(rec.time)
    return fe.Person(subject=subject, T=rec.T, C=C, B=B, F=np.zeros(0), valid=np.zeros(0, dtype=bool),
                     rows=np.zeros(0, dtype=np.int64), common=np.zeros(0, dtype=bool), y=np.zeros(0),
                     raw=np.zeros(0), steps=fe.grid_steps(C, B, factor), level=fe.grid_level(C, B),
                     size=fe.size_block(C, B, table_values))


def input_vector(person, row, specs):
    """Every input any arm receives at the issue row, unscaled, as one vector: the 20-row tape
    changes at delays 0 to 25 (R1, R1d, U1) and the gathered inputs of each network spec."""
    rows = np.array([row])
    parts = [fe.change(person.C, rows, delay=d) for d in k.R1D_DELAYS] + [fe.change(person.B, rows, delay=d) for d in k.R1D_DELAYS]
    for spec in specs:
        tape, blocks = fe.gather(person.steps, person.level, person.size, fe.grid_index(rows), spec)
        parts += [tape.ravel(), blocks.ravel()]
    return np.concatenate([np.ravel(p) for p in parts])


def causality_test(person, columns, table_values, specs, arms):
    """For each drawn row and each change, inputs must not change by more than 1e-9 in their own
    units and outputs by not more than 1e-6 L/s, for every arm.

    person: the person as features.build_person gives them from these columns; the rows are
    drawn from all of person.common_rows by causality_rows, so the caller does not choose them.
    columns: the person's recording, time stamp and five counts, shape (T, 6). arms: {name:
    callable(person, rows) -> estimates}. Returns a dict with the largest differences and
    pass/fail."""
    subject = person.subject
    columns = np.asarray(columns, dtype=np.float64)
    original = inputs_person(subject, columns, table_values)
    if original.T != person.T or not (np.array_equal(original.C, person.C) and np.array_equal(original.B, person.B)):
        raise ValueError("the columns are not this person's recording")
    drawn = causality_rows(subject, person.common_rows)
    worst_in, worst_out = 0.0, 0.0
    failures = []
    for row in drawn:
        rows = np.array([row])
        base_in = input_vector(original, row, specs)
        base_out = {name: float(f(original, rows)[0]) for name, f in arms.items()}
        for mode in ("noise", "cut"):
            changed = inputs_person(subject, changed_columns(columns, row, subject, mode), table_values)
            d_in = float(np.max(np.abs(input_vector(changed, row, specs) - base_in)))
            worst_in = max(worst_in, d_in)
            for name, f in arms.items():
                d_out = abs(float(f(changed, rows)[0]) - base_out[name])
                worst_out = max(worst_out, d_out)
                if d_out > k.CAUSALITY_TOLERANCE_OUTPUTS:
                    failures.append((int(row), mode, name, d_out))
            if d_in > k.CAUSALITY_TOLERANCE_INPUTS:
                failures.append((int(row), mode, "inputs", d_in))
    return {"subject": int(subject), "rows": int(drawn.size), "largest_input_change": worst_in,
            "largest_output_change_L_per_s": worst_out, "failures": failures, "passed": not failures}


# ------------------------------------------------------------------ the other gates

def sensitivity_gate(errors_r1, errors_u1, errors_r0, fitting_subjects):
    """R1 (fold estimates) and U1 must each beat R0 in at least 40 of the 48 fitting people. An
    excluded person, or one for whom U1 is not available, counts as not beating R0. Errors are
    dicts {subject: error}; a missing subject is excluded or not available."""
    def beats(errors):
        return sum(1 for s in fitting_subjects if s in errors and s in errors_r0 and errors[s] < errors_r0[s])
    r1, u1 = beats(errors_r1), beats(errors_u1)
    return {"R1_beats_R0": r1, "U1_beats_R0": u1, "needed": k.SENSITIVITY_NEEDED,
            "passed": r1 >= k.SENSITIVITY_NEEDED and u1 >= k.SENSITIVITY_NEEDED}


def spread(d_values):
    """s of section 14: the sample standard deviation of the fitting people's values of d, which
    divides by n - 1 (S1 completion, 2 December 2026)."""
    return float(np.std(np.asarray(d_values, dtype=np.float64), ddof=k.SPREAD_DDOF))


def expected_half_width(d_values):
    """1.96 x s / sqrt(32), s = the sample standard deviation over fitting people of d."""
    s = spread(d_values)
    return k.HALF_WIDTH_Z * s / math.sqrt(k.TEST_PEOPLE), s


def detectable_effect(d_values):
    """0.545 x s for V1 (80% power, two tests); above 0.20 the track returns to the lead. s is
    the sample standard deviation over fitting people of d."""
    s = spread(d_values)
    value = k.DETECTABLE_FACTOR * s
    return {"detectable_effect": value, "s": s, "return_to_the_lead": value > k.DETECTABLE_LIMIT}
