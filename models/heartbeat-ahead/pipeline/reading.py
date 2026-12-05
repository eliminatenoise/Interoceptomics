"""Reading a recording (PROTOCOL.md section 8): decoding, integrity, missing samples.

A stage's members live under DATA/experimentN/<member name as in the archive>. Nothing here
looks ahead: missing-sample rules are per sample; the plausible ranges and extra missing codes
are fixed numbers set on development people at S2 and frozen."""

import gzip
import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import constants as k

SUFFIX = {
    "ecg": "beh/{p}_recording-ecg_physio",
    "belt": "beh/{p}_recording-respiration_physio",
    "pupil": "eyetrack/{p}_pupil_eyetrack",
    "head": "eyetrack/{p}_head_eyetrack",
}
TARGET = "derivatives/{s}/{ses}/beh/{p}_desc-rpeak_timestamps.tsv.gz"


class Unreadable(Exception):
    pass


@dataclass
class Recording:
    experiment: int
    subject: int
    session: int
    stim: int
    n: int
    ecg: np.ndarray
    belt: object            # np.ndarray or None (experiments 2 and 3)
    pupil: np.ndarray
    head: np.ndarray        # (n, 3): x, y, z
    rpeaks: np.ndarray      # seconds
    decimals: dict = field(default_factory=dict)
    head_columns: tuple = ()
    lengths: dict = field(default_factory=dict)

    @property
    def key(self):
        return (self.experiment, self.subject, self.session, self.stim)

    @property
    def label(self):
        return f"experiment{self.experiment}/sub-{self.subject:02d}/ses-{self.session:02d}/stim{self.stim:02d}"


def member_names(experiment, subject, session, stim):
    s, ses = f"sub-{subject:02d}", f"ses-{session:02d}"
    p = f"{s}_{ses}_task-stim{stim:02d}"
    names = {}
    for stream, pattern in SUFFIX.items():
        if stream == "belt" and experiment not in (4, 5):
            continue
        base = f"{s}/{ses}/" + pattern.format(p=p)
        names[stream] = (base + ".tsv.gz", base + ".json")
    names["target"] = (TARGET.format(s=s, ses=ses, p=p), None)
    return names


def parse_number(token):
    if token in k.MISSING_TOKENS:
        return math.nan, 0
    try:
        value = float(token)
    except ValueError as error:
        raise Unreadable(f"token {token!r} is not a number") from error
    if not math.isfinite(value) and token not in ("inf", "-inf", "Infinity", "-Infinity"):
        return value, 0
    decimals = len(token.split(".", 1)[1].split("e")[0].split("E")[0]) if "." in token else 0
    return value, decimals


def read_table(data, columns):
    """Rows of a headerless signal file; returns (array (n, columns), largest decimals per column)."""
    text = gzip.decompress(data).decode("utf-8")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    out = np.empty((len(lines), columns), dtype=np.float64)
    decimals = [0] * columns
    for i, line in enumerate(lines):
        fields = line.rstrip("\r").split("\t")
        if len(fields) != columns:
            raise Unreadable(f"line {i + 1} has {len(fields)} fields, expected {columns}")
        for j, token in enumerate(fields):
            value, d = parse_number(token.strip())
            out[i, j] = value
            if d > decimals[j]:
                decimals[j] = d
    return out, decimals


def read_rpeaks(data):
    """The R-peak table: first line exactly 'timestamp' (section 8, item 2), then one time per line."""
    text = gzip.decompress(data).decode("utf-8")
    lines = [line.rstrip("\r") for line in text.split("\n")]
    if lines and lines[-1] == "":
        lines.pop()
    if not lines or lines[0].strip() != "timestamp":
        raise Unreadable("the R-peak table's first line is not exactly 'timestamp'")
    values = []
    for line in lines[1:]:
        value, _ = parse_number(line.strip())
        if not math.isfinite(value):
            raise Unreadable("an R-peak time is missing")
        values.append(value)
    return np.asarray(values, dtype=np.float64)


def read_recording(root, experiment, subject, session, stim):
    """Decode and check one recording (section 8, items 2 and 3). Raises Unreadable with the reason."""
    root = Path(root) / f"experiment{experiment}"
    names = member_names(experiment, subject, session, stim)
    arrays, decimals, head_columns, lengths = {}, {}, (), {}
    for stream, (data_name, sidecar_name) in names.items():
        if stream == "target":
            continue
        try:
            sidecar = json.loads((root / sidecar_name).read_bytes())
            raw = (root / data_name).read_bytes()
        except (OSError, ValueError) as error:
            raise Unreadable(f"{stream}: {error.__class__.__name__}") from error
        if sidecar.get("SamplingFrequency") != k.FS:
            raise Unreadable(f"{stream}: SamplingFrequency is {sidecar.get('SamplingFrequency')!r}")
        columns = sidecar.get("Columns")
        if not isinstance(columns, list) or len(columns) != k.COLUMNS[stream]:
            raise Unreadable(f"{stream}: sidecar Columns {columns!r}")
        try:
            table, d = read_table(raw, len(columns))
        except (OSError, EOFError, UnicodeDecodeError) as error:
            raise Unreadable(f"{stream}: does not decode") from error
        if stream == "head":
            order = head_order(columns)
            table, d = table[:, order], [d[i] for i in order]
            head_columns = tuple(columns[i] for i in order)
        arrays[stream] = table if stream == "head" else table[:, 0]
        decimals[stream] = d
        lengths[stream] = table.shape[0]
    n = min(lengths.values())
    if max(lengths.values()) - n > k.LENGTH_CUT_SAMPLES:
        raise Unreadable(f"signal files differ in length: {lengths}")
    duration = k.DURATION.get((experiment, stim))
    if duration is None or abs(n / k.FS - duration) > k.DURATION_TOLERANCE:
        raise Unreadable(f"{n} samples against a video of {duration} s")
    try:
        rpeaks = read_rpeaks((root / names["target"][0]).read_bytes())
    except (OSError, EOFError, UnicodeDecodeError) as error:
        raise Unreadable(f"target: {error.__class__.__name__}") from error
    if rpeaks.size < 2 or np.any(np.diff(rpeaks) <= 0) or rpeaks[0] < 0 or rpeaks[-1] > (n + 1) / k.FS:
        raise Unreadable("R-peak times are not strictly increasing within the recording")
    return Recording(experiment, subject, session, stim, n, arrays["ecg"][:n],
                     arrays["belt"][:n] if "belt" in arrays else None, arrays["pupil"][:n], arrays["head"][:n],
                     rpeaks, decimals, head_columns, lengths)


def head_order(columns):
    """Column order x, y, z: by the last character of each name, else as listed (section 8)."""
    ends = [str(c).strip().lower()[-1:] for c in columns]
    if sorted(ends) == ["x", "y", "z"]:
        return [ends.index("x"), ends.index("y"), ends.index("z")]
    return [0, 1, 2]


# ---------------------------------------------------------------------- missing samples


def pupil_missing(pupil, numbers):
    """numbers: the frozen S2 numbers (codes, plausible range); None before they exist."""
    bad = ~np.isfinite(pupil) | (pupil <= 0)
    if numbers:
        for code in numbers["codes"].get("pupil", []):
            bad |= pupil == code
        lo, hi = numbers["ranges"]["pupil"]
        bad |= (pupil < lo) | (pupil > hi)
    return bad


def head_missing(head, numbers):
    bad = ~np.all(np.isfinite(head), axis=1) | np.all(head == 0, axis=1)
    for code in k.HEAD_CODES:
        bad |= np.any(head == code, axis=1)
    if numbers:
        for axis, name in enumerate(("head_x", "head_y", "head_z")):
            for code in numbers["codes"].get(name, []):
                bad |= head[:, axis] == code
            lo, hi = numbers["ranges"][name]
            bad |= (head[:, axis] < lo) | (head[:, axis] > hi)
    return bad


def amplifier_missing(x, name, numbers):
    bad = ~np.isfinite(x)
    if numbers:
        for code in numbers["codes"].get(name, []):
            bad |= x == code
    return bad


def causal_hold(x, missing):
    """Replace each missing sample by the last valid sample before it (0 before the first valid)."""
    x = np.where(missing, np.nan, x)
    index = np.where(~missing, np.arange(x.size), -1)
    np.maximum.accumulate(index, out=index)
    out = np.where(index >= 0, x[np.maximum(index, 0)], 0.0)
    return out


def runs(mask):
    """Start and end (exclusive) of each run of True values."""
    m = np.concatenate(([False], np.asarray(mask, dtype=bool), [False]))
    d = np.diff(m.astype(np.int8))
    return np.flatnonzero(d == 1), np.flatnonzero(d == -1)
