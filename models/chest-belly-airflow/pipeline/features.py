"""Estimates, inputs and target (PROTOCOL.md section 9; PROTOCOL.json task), and the person
record that fitting and scoring use.

Every input at issue row i uses rows up to and including i and nothing later. Issue rows are
multiples of 4, so the tape steps of a person are kept on a grid of every fourth row:
grid element j holds row 4(j + 1), and the step at that row is C(4j + 4) - C(4j).
"""

from dataclasses import dataclass, field, replace

import numpy as np

from . import constants as k
from . import quality as q
from . import reading as rd

GRID = k.STEP_ROWS
STALE_GRID = k.STALE_ROWS // GRID          # 400 rows = 100 grid elements


def grid_index(rows):
    """Grid element of each issue row (rows are multiples of 4)."""
    rows = np.asarray(rows)
    if np.any(rows % GRID):
        raise ValueError("issue rows must be multiples of 4")
    return rows // GRID - 1


def grid_steps(C, B, factor=1.0):
    """Tape steps on the grid, shape (2, J): element j is the change over the 4 rows ending at
    row 4(j + 1). Element 0 has no step (NaN). factor divides by the time a step spans when
    the rates differ (section 9); otherwise it is 1."""
    J = C.size // GRID
    rows = (np.arange(J) + 1) * GRID                     # row numbers
    out = np.full((2, J), np.nan)
    for t, series in enumerate((C, B)):
        out[t, 1:] = (series[rows[1:] - 1] - series[rows[1:] - 1 - GRID]) * factor
    return out


def grid_level(C, B):
    """Level block on the grid, shape (4, J): for each tape its length at the row minus its mean
    over the 3,000 rows ending there, and its highest minus its lowest length over those rows.
    NaN where fewer than 3,000 rows exist."""
    J = C.size // GRID
    rows = (np.arange(J) + 1) * GRID
    out = np.full((4, J), np.nan)
    ok = rows >= k.LEVEL_ROWS
    end = rows[ok] - 1
    for t, series in enumerate((C, B)):
        total = np.concatenate([[0.0], np.cumsum(series)])
        mean = (total[end + 1] - total[end + 1 - k.LEVEL_ROWS]) / k.LEVEL_ROWS
        span = q.sliding_max(series, k.LEVEL_ROWS) - q.sliding_min(series, k.LEVEL_ROWS)
        out[2 * t, ok] = series[end] - mean
        out[2 * t + 1, ok] = span[end - k.LEVEL_ROWS + 1]
    return out


def size_block(C, B, table_values):
    """Seven values: chest and belly tape mean length over rows 1 to 500, height (cm), weight (kg),
    sex (0 woman, 1 man), chest depth (cm), chest width (cm). Missing values are NaN and are
    replaced at fitting time by the mean over the people of the fit (section 9)."""
    v = table_values
    values = [C[: k.SIZE_ROWS].mean(), B[: k.SIZE_ROWS].mean(), v.get("height_cm"), v.get("weight_kg"),
              v.get("sex"), v.get("chest_depth_cm"), v.get("chest_width_cm")]
    return np.array([np.nan if x is None else float(x) for x in values])


def change(series, rows, rows_back=k.R1_CHANGE_ROWS, delay=0):
    """series(i - delay) - series(i - delay - rows_back) at each issue row i."""
    rows = np.asarray(rows)
    return series[rows - 1 - delay] - series[rows - 1 - delay - rows_back]


def window_mean(F, rows, width=k.TARGET_ROWS, end_offset=0):
    """Mean of F over the `width` rows ending at row i + end_offset."""
    total = np.concatenate([[0.0], np.cumsum(F)])
    end = np.asarray(rows) - 1 + end_offset
    out = np.full(end.size, np.nan)
    ok = (end - width + 1 >= 0) & (end < F.size)
    out[ok] = (total[end[ok] + 1] - total[end[ok] + 1 - width]) / width
    return out


def running_mean_valid(F, valid, rows, end_offset=0):
    """Mean of F over the target-valid rows among the 6,000 rows ending at row i + end_offset."""
    total = np.concatenate([[0.0], np.cumsum(np.where(valid, F, 0.0))])
    count = np.concatenate([[0], np.cumsum(valid.astype(np.int64))])
    end = np.asarray(rows) - 1 + end_offset
    out = np.full(end.size, np.nan)
    ok = (end - k.RUNNING_MEAN_ROWS + 1 >= 0) & (end < F.size)
    n = count[end[ok] + 1] - count[end[ok] + 1 - k.RUNNING_MEAN_ROWS]
    s = total[end[ok] + 1] - total[end[ok] + 1 - k.RUNNING_MEAN_ROWS]
    out[ok] = np.where(n > 0, s / np.maximum(n, 1), np.nan)
    return out


def primary_target(F, valid, rows):
    """y(i): mean of F over rows i-19 to i minus the mean of F over the target-valid rows among
    rows i-5,999 to i (L/s, breathing in positive)."""
    return window_mean(F, rows) - running_mean_valid(F, valid, rows)


def raw_target(F, rows):
    """Mean of F over rows i-19 to i."""
    return window_mean(F, rows)


def later_target_rules(person, rows_after):
    """Common-row rules 1 and 2 (section 10) applied at row i + rows_after for each of the
    person's issue rows i, and whether that row exists (is not after T). Returns a dict of
    boolean arrays over person.rows: 'exists', 'rule1', 'rule2' and 'later_rows' (i + rows_after).
    With rows_after = 0 these are rules 1 and 2 of the common rows themselves."""
    rows = np.asarray(person.rows)
    later = rows + rows_after
    exists = later <= person.T
    rule1 = np.zeros(rows.size, dtype=bool)
    rule2 = np.zeros(rows.size, dtype=bool)
    end = later[exists] - 1
    rule1[exists] = q.window_counts(person.valid, k.TARGET_ROWS)[end] == k.TARGET_ROWS
    enough = q.window_counts(person.valid, k.RUNNING_MEAN_ROWS)[end] >= k.MIN_TARGET_VALID_IN_RUNNING_MEAN
    no_split = q.splits_in_window(person.extra["gap"], end, k.RUNNING_MEAN_ROWS) == 0
    rule2[exists] = enough & no_split
    return {"exists": exists, "rule1": rule1, "rule2": rule2, "later_rows": later}


def later_window_person(person, rows_after):
    """The person as the horizon ladder (section 16) uses them for the target window that ends
    rows_after rows after the issue row (rows_after is 20, 50 or 100). Rule written out at the
    S1 completion of 2 December 2026 (PROTOCOL.md section 9):

    - the target of issue row i is y(i + rows_after), the primary target taken at that row;
    - row i is fitted and scored if it is a common row, row i + rows_after is not after T, and
      common-row rules 1 and 2 also hold at row i + rows_after. Rules 3 and 4 concern the
      inputs, which stay at row i, and hold because i is a common row.

    The returned Person has the same issue rows and inputs; `common` marks these rows and `y`
    holds the later target, so the closed-form fits weight each row by 1 over its person's
    number of these rows and errors are taken over them. The ladder has no raw form (NaN).
    """
    if rows_after not in k.LATER_WINDOWS_ROWS:
        raise ValueError("the later target windows end 20, 50 or 100 rows after the issue row")
    rules = later_target_rules(person, rows_after)
    ok = rules["exists"]
    y = np.full(person.rows.size, np.nan)
    y[ok] = primary_target(person.F, person.valid, rules["later_rows"][ok])
    common = person.common & ok & rules["rule1"] & rules["rule2"]
    extra = dict(person.extra, later_window_rows_after=rows_after, primary_common=person.common)
    return replace(person, common=common, y=y, raw=np.full(person.rows.size, np.nan), extra=extra)


def later_window_people(people, rows_after):
    """The people of the horizon ladder for one window: those with at least 15,000 common rows
    (section 10), each as later_window_person gives them."""
    return [later_window_person(p, rows_after) for p in people if p.n_common >= k.MIN_COMMON_ROWS]


def step_factor(time, s1=None):
    """What tape steps are multiplied by (section 9): 1, or 1 / (row period x 4 rows) when the S1
    numbers say that tape steps are divided by the time they span. The row period is measured
    on rows 1 to 6,000."""
    s1 = k.S1 if s1 is None else s1
    if s1["tape_steps_divided_by_row_period"]:
        return 1.0 / (rd.row_period(time) * GRID)
    return 1.0


@dataclass
class Person:
    """Everything fitting and scoring need for one person, built from the count file alone."""

    subject: int
    T: int
    C: np.ndarray
    B: np.ndarray
    F: np.ndarray
    valid: np.ndarray
    rows: np.ndarray                 # issue rows 9,000 .. E that exist (at most T)
    common: np.ndarray               # bool over rows
    y: np.ndarray                    # primary target at rows
    raw: np.ndarray                  # raw form at rows
    steps: np.ndarray                # grid steps (2, J)
    level: np.ndarray                # grid level (4, J)
    size: np.ndarray                 # (7,)
    extra: dict = field(default_factory=dict)

    @property
    def common_rows(self):
        return self.rows[self.common]

    @property
    def n_common(self):
        return int(self.common.sum())


def series_from_recording(rec):
    a, b = rd.limb_drops(rec.inspiratory, rec.expiratory)
    return rd.tape_mm(rec.chest), rd.tape_mm(rec.belly), rd.flow_from_drops(a, b), rd.pressure_cmh2o(rec.gauge)


def build_person(subject, rec, table_values, s1=None):
    """Apply the reading rules, the quality rules and the inputs of section 9 to one count file.
    s1 holds the numbers set at S1 (constants.S1 by default)."""
    s1 = k.S1 if s1 is None else s1
    bands = s1["band_counts"]
    if s1["E"] is None or any(v is None for v in bands.values()) or s1["tape_steps_divided_by_row_period"] is None:
        raise RuntimeError("the S1 numbers have not been set")
    C, B, F, P = series_from_recording(rec)
    gap = q.gaps(rec.time, s1["G_seconds"])
    rail = q.at_rail(rec.gauge, rec.inspiratory, rec.expiratory)
    marked = q.not_breathed_through(rec.gauge, rec.inspiratory, rec.expiratory,
                                    (bands["gauge"], bands["inspiratory"], bands["expiratory"]), gap)
    valid = ~rail & ~marked
    zone = q.fault_zone(q.tape_faults(C, B))
    rows = q.issue_rows(s1["E"])
    rows = rows[rows <= rec.T]
    rules = q.common_rows(rec.T, rows, valid, gap, zone, C, B, s1["smallest_tape_range_mm"])
    factor = step_factor(rec.time, s1)
    person = Person(
        subject=subject, T=rec.T, C=C, B=B, F=F, valid=valid, rows=rows, common=rules["common"],
        y=primary_target(F, valid, rows), raw=raw_target(F, rows), steps=grid_steps(C, B, factor),
        level=grid_level(C, B), size=size_block(C, B, table_values),
    )
    person.extra.update(P=P, gap=gap, rail=rail, marked=marked, zone=zone, rules=rules, time=rec.time,
                        inspiratory=rec.inspiratory, expiratory=rec.expiratory, gauge=rec.gauge)
    return person


# ------------------------------------------------------------------ model inputs

@dataclass(frozen=True)
class InputSpec:
    """Which inputs an arm receives (sections 9 and 11).

    steps: tape steps per tape (25, 50 or 125); delay: grid elements older (100 for C-stale);
    tapes: 'both', 'chest' or 'belly'; level and size: whether the blocks are included;
    sequence: True for A3 (steps as a sequence, blocks joined at the end).
    """

    steps: int
    delay: int = 0
    tapes: str = "both"
    level: bool = True
    size: bool = True
    sequence: bool = False

    def tape_index(self):
        return {"both": [0, 1], "chest": [0], "belly": [1]}[self.tapes]

    def level_index(self):
        return [i for t in self.tape_index() for i in (2 * t, 2 * t + 1)] if self.level else []

    def size_index(self):
        if not self.size:
            return []
        tape_means = {"both": [0, 1], "chest": [0], "belly": [1]}[self.tapes]
        return tape_means + [2, 3, 4, 5, 6]

    def n_inputs(self):
        return len(self.tape_index()) * self.steps + len(self.level_index()) + len(self.size_index())


def gather(steps, level, size, j, spec):
    """Inputs at grid elements j of one person, unscaled.

    Returns (tape, blocks): tape has shape (n, tapes, steps) in time order, oldest first;
    blocks has shape (n, level + size values). Uses grid elements j - delay - steps + 1 to
    j - delay only, so nothing after the issue row.
    """
    j = np.asarray(j)
    at = j - spec.delay
    offsets = np.arange(-spec.steps + 1, 1)
    idx = at[:, None] + offsets[None, :]
    if idx.size and idx.min() < 1:
        raise ValueError("not enough history for these issue rows")
    tape = np.stack([steps[t][idx] for t in spec.tape_index()], axis=1)
    parts = []
    if spec.level:
        parts.append(level[spec.level_index()][:, at].T)
    if spec.size:
        parts.append(np.broadcast_to(size[spec.size_index()], (j.size, len(spec.size_index()))))
    blocks = np.concatenate(parts, axis=1) if parts else np.zeros((j.size, 0))
    return tape, blocks
