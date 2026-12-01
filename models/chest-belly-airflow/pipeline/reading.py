"""Reading a recording (PROTOCOL.md section 8; PROTOCOL.json reading_a_recording).

A count file and a unit file both have eight columns, read by position: time stamp (s),
gauge pressure, inspiratory-limb differential pressure, expiratory-limb differential
pressure, chest tape, belly tape, chest depth, chest width. Columns 7 and 8 hold a value in
the first row only.
"""

import hashlib
import math
from dataclasses import dataclass

import numpy as np

from . import constants as k


class UnreadableFile(Exception):
    """The file breaks a reading rule; the person is excluded and listed."""


@dataclass
class Recording:
    """One file after the cut. Arrays hold rows 1 to T (element r - 1 is row r)."""

    time: np.ndarray            # s, float64
    gauge: np.ndarray           # counts (count file) or cmH2O (unit file), float64
    inspiratory: np.ndarray
    expiratory: np.ndarray
    chest: np.ndarray           # counts (count file) or mm (unit file)
    belly: np.ndarray
    chest_depth: float | None   # row 1, column 7
    chest_width: float | None   # row 1, column 8
    rows_in_file: int           # data rows before the cut
    header: bool

    @property
    def T(self):
        return int(self.time.size)

    def columns(self):
        """The six columns read by position, as an array of shape (T, 6)."""
        return np.column_stack([self.time, self.gauge, self.inspiratory, self.expiratory, self.chest, self.belly])


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _number(text):
    """A field is a number if float() reads it and the value is finite."""
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def parse_text(text):
    """Parse the text of a count or unit file and apply the cut.

    Rules (section 8, items 1 and 2): a first line that does not parse as numbers is the
    header and is skipped; any later line whose first six fields are not numbers makes the
    file unreadable; the recording is cut before the first row with a negative time stamp,
    before any other rule.
    """
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    lines = [line[:-1] if line.endswith("\r") else line for line in lines]
    if not lines:
        raise UnreadableFile("the file is empty")
    first = lines[0].split(",")
    header = len(first) < k.COUNT_COLUMNS or any(_number(f) is None for f in first[: k.COUNT_COLUMNS])
    data = lines[1:] if header else lines
    if not data:
        raise UnreadableFile("the file has no data rows")
    if any(not line.strip() for line in data):
        raise UnreadableFile("a later line is empty, so its first six fields are not numbers")
    try:
        values = np.loadtxt(data, delimiter=",", usecols=range(k.COUNT_COLUMNS), dtype=np.float64, ndmin=2)
    except ValueError as error:
        raise UnreadableFile(f"a later line's first six fields are not numbers ({error})") from None
    if values.shape[0] != len(data) or not np.isfinite(values).all():
        raise UnreadableFile("a later line's first six fields are not all finite numbers")
    row1 = data[0].split(",")
    depth = _number(row1[6]) if len(row1) > 6 else None
    width = _number(row1[7]) if len(row1) > 7 else None
    negative = np.flatnonzero(values[:, 0] < 0)
    cut = int(negative[0]) if negative.size else values.shape[0]
    if cut == 0:
        raise UnreadableFile("the first row has a negative time stamp")
    kept = values[:cut]
    return Recording(
        time=kept[:, 0].copy(),
        gauge=kept[:, 1].copy(),
        inspiratory=kept[:, 2].copy(),
        expiratory=kept[:, 3].copy(),
        chest=kept[:, 4].copy(),
        belly=kept[:, 5].copy(),
        chest_depth=depth,
        chest_width=width,
        rows_in_file=int(values.shape[0]),
        header=bool(header),
    )


def read_file(path, sha256=None):
    """Read one file; if sha256 is given the file must equal it (section 10)."""
    data = open(path, "rb").read()
    if sha256 is not None and hashlib.sha256(data).hexdigest() != sha256:
        raise UnreadableFile("the file's SHA-256 differs from ALLOCATION.json")
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError:
        raise UnreadableFile("the file is not plain text") from None
    return parse_text(text)


def recording_from_columns(columns, chest_depth=None, chest_width=None):
    """Build a Recording from an array of shape (rows, 6), applying the cut (used for tests and
    for the changed recordings of the causality test)."""
    columns = np.asarray(columns, dtype=np.float64)
    negative = np.flatnonzero(columns[:, 0] < 0)
    cut = int(negative[0]) if negative.size else columns.shape[0]
    if cut == 0:
        raise UnreadableFile("the first row has a negative time stamp")
    kept = columns[:cut]
    return Recording(kept[:, 0].copy(), kept[:, 1].copy(), kept[:, 2].copy(), kept[:, 3].copy(),
                     kept[:, 4].copy(), kept[:, 5].copy(), chest_depth, chest_width, int(columns.shape[0]), False)


def rate(time):
    """Rows per second: (T - 1) / (last time stamp - first time stamp) (section 8, item 3)."""
    span = float(time[-1] - time[0])
    if time.size < 2 or span <= 0:
        return float("nan")
    return (time.size - 1) / span


def row_period(time, last_row=k.NOISE_ROWS):
    """Seconds per row measured on rows 1 to last_row (section 9, if the rates differ)."""
    last = min(last_row, time.size)
    return float(time[last - 1] - time[0]) / (last - 1)


def pressure_cmh2o(counts):
    """cmH2O = (count - 8192) * 0.010727990391484985 (section 8, item 4)."""
    return (np.asarray(counts, dtype=np.float64) - k.PRESSURE_MID_COUNT) * k.CMH2O_PER_COUNT


def limb_drops(inspiratory_counts, expiratory_counts):
    """a = inspiratory-limb pressure + 0.150; b = expiratory-limb pressure + 0.064 (item 5)."""
    a = pressure_cmh2o(inspiratory_counts) + k.OFFSET_INSPIRATORY_CMH2O
    b = pressure_cmh2o(expiratory_counts) + k.OFFSET_EXPIRATORY_CMH2O
    return a, b


def flow_from_drops(a, b):
    """D = b - a; F = +K sqrt(-D) if D < 0, otherwise -K sqrt(D). L/s, breathing in positive."""
    d = np.asarray(b, dtype=np.float64) - np.asarray(a, dtype=np.float64)
    return np.where(d < 0, k.K_FLOW * np.sqrt(np.abs(d)), -k.K_FLOW * np.sqrt(np.abs(d)))


def flow(inspiratory_counts, expiratory_counts):
    a, b = limb_drops(inspiratory_counts, expiratory_counts)
    return flow_from_drops(a, b)


def flow_own_zero(inspiratory_counts, expiratory_counts, zero_inspiratory, zero_expiratory):
    """Flow with each differential sensor's zero at the given count (section 16, the person's
    own zero: the most frequent count in rows 1 to 6,000) instead of the authors' offsets."""
    a = (np.asarray(inspiratory_counts, dtype=np.float64) - zero_inspiratory) * k.CMH2O_PER_COUNT
    b = (np.asarray(expiratory_counts, dtype=np.float64) - zero_expiratory) * k.CMH2O_PER_COUNT
    return flow_from_drops(a, b)


def tape_mm(counts):
    """Spiral formula: t = counts / 4096; L = 108 + 2 pi (22 t - 0.075 t^2) mm (item 7)."""
    t = np.asarray(counts, dtype=np.float64) / k.TAPE_COUNTS_PER_TURN
    return k.TAPE_WOUND_MM + 2 * np.pi * (k.TAPE_RADIUS_MM * t - 0.5 * k.TAPE_RADIUS_LOSS_PER_TURN_MM * t * t)


def tape_mm_authors(counts):
    """The authors' formula: r = 22 - 0.15 floor(t); L = 108 + 2 pi r t (jumps at each turn)."""
    t = np.asarray(counts, dtype=np.float64) / k.TAPE_COUNTS_PER_TURN
    r = k.TAPE_RADIUS_MM - k.TAPE_RADIUS_LOSS_PER_TURN_MM * np.floor(t)
    return k.TAPE_WOUND_MM + 2 * np.pi * r * t


def unit_check(counts, units):
    """Counts agree with the unit file (section 10). Both are Recordings after the cut.

    Pressures rebuilt from the count file must equal the unit file's within 0.0001 cmH2O on
    at least 99.9% of rows (a row agrees when all three pressures agree). For consecutive rows
    in the same turn of the barrel, the unit file's tape step must equal
    2 pi (22 - 0.15 floor(t)) (change in counts) / 4096 within 0.001 mm on at least 99.9% of
    such rows, for each tape. Rows 1 to T of the count file are compared.
    """
    T = counts.T
    result = {"rows_compared": T, "unit_rows": units.T}
    if units.T < T:
        result.update(passed=False, reason="the unit file has fewer rows than the count file")
        return result
    agree = np.ones(T, dtype=bool)
    per_series = {}
    for name in ("gauge", "inspiratory", "expiratory"):
        ok = np.abs(pressure_cmh2o(getattr(counts, name)) - getattr(units, name)[:T]) <= k.UNIT_TOLERANCE_CMH2O
        per_series[name] = float(ok.mean())
        agree &= ok
    result["pressure_share"] = float(agree.mean())
    result["pressure_share_by_series"] = per_series
    tapes = {}
    for name in ("chest", "belly"):
        c = getattr(counts, name)
        u = getattr(units, name)[:T]
        turns = np.floor(c / k.TAPE_COUNTS_PER_TURN)
        same = turns[1:] == turns[:-1]
        expected = 2 * np.pi * (k.TAPE_RADIUS_MM - k.TAPE_RADIUS_LOSS_PER_TURN_MM * turns[1:]) * np.diff(c) / k.TAPE_COUNTS_PER_TURN
        ok = np.abs(np.diff(u) - expected) <= k.UNIT_TOLERANCE_MM
        tapes[name] = {"pairs": int(same.sum()), "share": float(ok[same].mean()) if same.any() else float("nan")}
    result["tape"] = tapes
    result["time_stamps_equal"] = bool(np.array_equal(counts.time, units.time[:T]))
    result["passed"] = bool(
        result["pressure_share"] >= k.UNIT_SHARE and all(t["share"] >= k.UNIT_SHARE for t in tapes.values())
    )
    return result
