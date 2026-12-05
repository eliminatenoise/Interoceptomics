"""Issue times, targets, shuffled times, partners, blocks at every read time, and masks
(PROTOCOL.md sections 9 to 11)."""

from dataclasses import dataclass, field

import numpy as np

from . import constants as k
from .blocks import Cumulative, block_B, block_E, block_H, build_streams, read_end


def t0_for(g):
    """Smallest multiple of 0.5 s at least HISTORY + g."""
    return float(np.ceil((k.HISTORY + g) / k.ISSUE_STEP - 1e-9) * k.ISSUE_STEP)


def issue_times(n, g):
    """All candidate issue times t0 + 0.5 j with t <= (n - 1)/128, in order."""
    t0 = t0_for(g)
    last = (n - 1) / k.FS
    count = int(np.floor((last - t0) / k.ISSUE_STEP + 1e-9)) + 1 if last >= t0 else 0
    return t0 + k.ISSUE_STEP * np.arange(count)


def shuffle_offsets(rec_key, count):
    """V for each candidate issue time, drawn in order (section 11, shuffled twin):
    V_j = 0.25 * rng.integers(0, 2 j + 1), rng = default_rng([20261207, experiment, subject, session, stim])."""
    experiment, subject, session, stim = rec_key
    rng = np.random.default_rng([k.SHUFFLE_SEED, experiment, subject, session, stim])
    return np.array([k.SHUFFLE_STEP * int(rng.integers(0, 2 * j + 1)) for j in range(count)], dtype=np.float64)


def target_intervals(rpeaks):
    """HP of every reference interval (ms) and its validity (section 10, rule 2)."""
    hp = np.diff(rpeaks) * 1000.0
    valid = (hp >= k.HP_MIN) & (hp <= k.HP_MAX)
    out = valid.copy()
    for i in range(hp.size):
        if not valid[i]:
            continue
        nb = np.concatenate((hp[max(0, i - k.TARGET_NEIGHBOURS):i], hp[i + 1:i + 1 + k.TARGET_NEIGHBOURS]))
        if nb.size < k.TARGET_NEIGHBOURS_MIN:
            out[i] = False
            continue
        med = float(np.median(nb))
        out[i] = abs(hp[i] - med) <= k.TARGET_TOLERANCE * med
    return hp, out


def targets_at(rpeaks, n, t, h):
    """HP(t + h) in ms, whether the row exists (t + h in the recording and a peak follows), whether valid."""
    hp, ok = target_intervals(rpeaks)
    when = t + h
    kk = np.searchsorted(rpeaks, when, side="right") - 1
    exists = (when <= (n - 1) / k.FS) & (kk >= 0) & (kk + 1 < rpeaks.size)
    idx = np.clip(kk, 0, hp.size - 1)
    return np.where(exists, hp[idx], np.nan), exists, exists & ok[idx]


@dataclass
class RecordingRows:
    key: tuple
    n: int
    t: np.ndarray
    V: np.ndarray
    H: np.ndarray
    H_valid: np.ndarray
    last_beat: np.ndarray
    target: dict                 # h -> (hp, exists, valid)
    ends: dict                   # 'now', 'del', 'shuf' -> read ends
    B: dict = field(default_factory=dict)      # variant -> (values, valid)
    E: dict = field(default_factory=dict)
    partner: object = None       # key of the partner's recording, or None


class Prepared:
    """One recording read and turned into streams and prefix sums, ready for any read time."""

    def __init__(self, rec, numbers, g):
        self.rec, self.g = rec, g
        self.streams = build_streams(rec, numbers)
        self.cu = Cumulative(self.streams)


def recording_rows(prep, eye_parts, horizons=k.HORIZONS):
    """Every block at the arm's, delayed and shuffled read times of one recording (partner added later)."""
    rec, st, g = prep.rec, prep.streams, prep.g
    t = issue_times(rec.n, g)
    V = shuffle_offsets(rec.key, t.size)
    H, H_valid, last_beat = block_H(st, t, g)
    ends = {"now": read_end(t, g), "del": read_end(t - k.DELAY, g), "shuf": read_end(t - k.DELAY - V, g)}
    target = {h: targets_at(rec.rpeaks, rec.n, t, h) for h in horizons}
    rr = RecordingRows(rec.key, rec.n, t, V, H, H_valid, last_beat, target, ends)
    for variant, end in ends.items():
        if st.belt is not None:
            rr.B[variant] = block_B(prep.cu, end)
        if eye_parts:
            rr.E[variant] = block_E(prep.cu, end, eye_parts)
    return rr


def add_partner(rr, partner_prep, eye_parts):
    """The partner's blocks at the same issue times (swapped twin), or invalid if there is no partner."""
    rows = rr.t.size
    if partner_prep is None:
        if "now" in rr.B:
            rr.B["part"] = (np.zeros((rows, 34)), np.zeros(rows, dtype=bool))
        if eye_parts:
            width = rr.E["now"][0].shape[1]
            rr.E["part"] = (np.zeros((rows, width)), np.zeros(rows, dtype=bool))
        rr.partner = None
        return rr
    end = rr.ends["now"]
    inside = end < partner_prep.rec.n
    safe = np.minimum(end, partner_prep.rec.n - 1)
    if "now" in rr.B:
        if partner_prep.streams.belt is not None:
            v, ok = block_B(partner_prep.cu, safe)
            rr.B["part"] = (v, ok & inside)
        else:
            rr.B["part"] = (np.zeros((rows, 34)), np.zeros(rows, dtype=bool))
    if eye_parts:
        v, ok = block_E(partner_prep.cu, safe, eye_parts)
        rr.E["part"] = (v, ok & inside)
    rr.partner = partner_prep.rec.key
    return rr


def partners(people_in_key_order, recordings_ok):
    """Partner of each (person, session, stim): the next person in key order within the group, wrapping
    round, whose same recording was fetched and passed the integrity checks (section 7).
    people_in_key_order: list of (experiment, subject); recordings_ok: set of recording keys."""
    out = {}
    m = len(people_in_key_order)
    for i, (e, s) in enumerate(people_in_key_order):
        for key in [r for r in recordings_ok if r[0] == e and r[1] == s]:
            out[key] = None
            for step in range(1, m):
                pe, ps = people_in_key_order[(i + step) % m]
                cand = (pe, ps, key[2], key[3])
                if pe == e and cand in recordings_ok:
                    out[key] = cand
                    break
    return out


MASKS = ("M1", "M2", "M6", "M2_1", "M2_4", "M2_8")
MASK_HORIZON = {"M1": 2.0, "M2": 2.0, "M6": 2.0, "M2_1": 1.0, "M2_4": 4.0, "M2_8": 8.0}


def masks(rr, has_belt):
    """Rows of each mask (section 10): rules 1 to 3 and the block conditions."""
    out = {}

    def block_ok(blocks):
        return blocks["now"][1] & blocks["del"][1] & blocks["shuf"][1] & blocks["part"][1]

    for name, h in MASK_HORIZON.items():
        base = rr.target[h][2] & rr.H_valid
        if name == "M1":
            out[name] = base & block_ok(rr.B) if has_belt else np.zeros_like(base)
        elif name == "M6":
            out[name] = base & block_ok(rr.E) if rr.E else np.zeros_like(base)
        else:
            out[name] = (base & rr.B["now"][1] & block_ok(rr.E)) if (has_belt and rr.E) else np.zeros_like(base)
    return out


def person_rule(rows_per_recording):
    """Rows kept for one person and mask: recordings with at least 50 rows count; the person needs at least
    600 rows in total from at least 3 such recordings (section 10). Returns the set of recordings kept, or
    an empty set if the person does not meet the rule."""
    kept = {r: c for r, c in rows_per_recording.items() if c >= k.RECORDING_ROWS}
    if len(kept) >= k.PERSON_RECORDINGS and sum(kept.values()) >= k.PERSON_ROWS:
        return set(kept)
    return set()
