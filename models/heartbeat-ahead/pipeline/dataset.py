"""Groups of people, row tables per mask, arm inputs and the video template (PROTOCOL.md
sections 10 to 12)."""

import numpy as np

from . import constants as k
from .blocks import sequence
from .rows import MASK_HORIZON, Prepared, add_partner, masks, partners, person_rule, recording_rows

ARMS = {
    "1": [], "2": [("B", "now")], "2d": [("B", "del")], "2s": [("B", "part")], "2r": [("B", "shuf")],
    "3": [("B", "now"), ("E", "now")], "3d": [("B", "now"), ("E", "del")], "3s": [("B", "now"), ("E", "part")],
    "3r": [("B", "now"), ("E", "shuf")], "3p": [("B", "now"), ("Ep", "now")], "3h": [("B", "now"), ("Eh", "now")],
    "6": [("E", "now")], "6d": [("E", "del")], "6s": [("E", "part")], "6r": [("E", "shuf")], "7": [("T",)],
}
FITS = {"M1": ["1", "2", "2d", "2s", "2r", "7"], "M2": ["1", "2", "3", "3d", "3s", "3r", "3p", "3h"],
        "M6": ["1", "6", "6d", "6s", "6r"], "M2_1": ["1", "2", "3"], "M2_4": ["1", "2", "3"], "M2_8": ["1", "2", "3"]}
SWAPPED = {"2s", "3s", "6s", "7"}


def fits(twins_stand, eye_parts):
    """Arm-and-mask fits after the S2 decisions (C-length, C-interp)."""
    out = {}
    for mask, arms in FITS.items():
        keep = [a for a in arms if (twins_stand or a not in SWAPPED) and (len(eye_parts) == 2 or a not in ("3p", "3h"))]
        out[mask] = keep
    return out


class Group:
    """The recordings of one group of people (development, test or transfer test).

    people: list of (experiment, subject) in key order; recordings: {key: Recording} that passed integrity."""

    def __init__(self, people, recordings, numbers, g, eye_parts, has_belt=True):
        self.people, self.g, self.eye_parts, self.has_belt = people, g, tuple(eye_parts), has_belt
        self.preps = {key: Prepared(rec, numbers, g) for key, rec in recordings.items()}
        self.partner_of = {}
        for e in sorted({p[0] for p in people}):
            order = [p for p in people if p[0] == e]
            self.partner_of.update(partners(order, set(self.preps)))
        self.rows = {}
        for key, prep in self.preps.items():
            rr = recording_rows(prep, self.eye_parts)
            partner = self.partner_of.get(key)
            add_partner(rr, self.preps[partner] if partner else None, self.eye_parts)
            self.rows[key] = rr
        self.masks = {key: masks(rr, has_belt) for key, rr in self.rows.items()}

    def kept(self, mask, sessions=None):
        """{person: set of recording keys} meeting the person rule on a mask (optionally within sessions)."""
        out = {}
        for person in self.people:
            counts = {key: int(m[mask].sum()) for key, m in self.masks.items()
                      if key[:2] == person and (sessions is None or key[2] in sessions)}
            rec = person_rule(counts)
            if rec:
                out[person] = rec
        return out

    def table(self, mask, people=None, sessions=None):
        """Rows of a mask for the people meeting the person rule (optionally a subset of people)."""
        kept = self.kept(mask, sessions)
        h = MASK_HORIZON[mask]
        parts = []
        for person in self.people:
            if person not in kept or (people is not None and person not in people):
                continue
            for key in sorted(kept[person]):
                rr, m = self.rows[key], self.masks[key][mask]
                idx = np.flatnonzero(m)
                parts.append((person, key, rr, idx, h))
        return Table(self, mask, parts)


class Table:
    def __init__(self, group, mask, parts):
        self.group, self.mask = group, mask
        self.person = [p for p, key, rr, idx, h in parts for _ in idx]
        self.person_index = np.array([i for i, (p, key, rr, idx, h) in enumerate(parts) for _ in idx], dtype=np.int64)
        people = sorted(set(self.person))
        pid = {p: i for i, p in enumerate(people)}
        self.people = people
        self.pid = np.array([pid[p] for p in self.person], dtype=np.int64)
        self.keys = [key for p, key, rr, idx, h in parts for _ in idx]
        self.parts = parts
        cat = (lambda f: np.concatenate([f(rr, idx, h) for p, key, rr, idx, h in parts])) if parts else None
        if parts:
            self.j = cat(lambda rr, idx, h: idx)
            self.t = cat(lambda rr, idx, h: rr.t[idx])
            self.H = cat(lambda rr, idx, h: rr.H[idx])
            self.hp = cat(lambda rr, idx, h: rr.target[h][0][idx])
            self.last_beat = cat(lambda rr, idx, h: rr.last_beat[idx])
        else:
            self.j = self.t = self.hp = self.last_beat = np.zeros(0)
            self.H = np.zeros((0, 12))
        self.I1 = self.H[:, 0] if len(self.H) else np.zeros(0)
        self.y = self.hp - self.I1

    def __len__(self):
        return int(self.pid.size)

    def block(self, kind, variant):
        if not self.parts:
            return np.zeros((0, 0))
        name = "B" if kind == "B" else "E"
        arr = np.concatenate([(rr.B if name == "B" else rr.E)[variant][0][idx] for p, key, rr, idx, h in self.parts])
        if kind == "Ep":
            return arr[:, :k.BLOCK_SIZES["E_pupil"]]
        if kind == "Eh":
            return arr[:, k.BLOCK_SIZES["E_pupil"]:]
        return arr

    def flat(self, arm, template=None):
        """H followed by the arm's blocks (ridge and small network)."""
        cols = [self.H]
        for comp in ARMS[arm]:
            if comp[0] == "T":
                cols.append(template[:, None])
            else:
                cols.append(self.block(*comp))
        return np.concatenate(cols, axis=1)

    def series(self, arm):
        """(rows, 64, channels) float32 series of the arm's blocks, or None (arms 1 and 7)."""
        comps = [c for c in ARMS[arm] if c[0] != "T"]
        if not comps or not self.parts:
            return None
        chunks = []
        g = self.group
        for p, key, rr, idx, h in self.parts:
            cols = []
            for kind, variant in comps:
                if variant == "part":
                    source = g.preps.get(rr.partner)
                    end = np.minimum(rr.ends["now"][idx], source.rec.n - 1)
                else:
                    source, end = g.preps[key], rr.ends[variant][idx]
                if kind == "B":
                    cols.append(sequence(source.cu, end, True, ()))
                else:
                    parts = {"E": g.eye_parts, "Ep": ("pupil",), "Eh": ("head",)}[kind]
                    cols.append(sequence(source.cu, end, False, parts))
            chunks.append(np.concatenate(cols, axis=2).astype(np.float32))
        return np.concatenate(chunks, axis=0)

    def head_inputs(self, arm, template=None):
        """Flat inputs joined after the recurrent layer: H, and the template for arm 7."""
        if arm == "7":
            return np.concatenate([self.H, template[:, None]], axis=1)
        return self.H

    def row_ids(self):
        """(experiment, subject, session, stim, row index j) of every row."""
        return [(key[0], key[1], key[2], key[3], int(j)) for key, j in zip(self.keys, self.j)]


def template_map(group_fit, fit_people):
    """Arm 7's template from the fit people's valid targets at h = 2 s (section 11): for each
    experiment, session, video and issue-row index j, the mean over people (each once) where at least
    5 contribute, minus its mean over the video. Returns {(experiment, session, stim): {j: value}}."""
    sums = {}
    for key, rr in group_fit.rows.items():
        if key[:2] not in fit_people:
            continue
        hp, _, valid = rr.target[k.MAIN_HORIZON]
        cell = sums.setdefault((key[0], key[2], key[3]), {})
        for j in np.flatnonzero(valid):
            s = cell.setdefault(int(j), [0.0, 0])
            s[0] += hp[j]
            s[1] += 1
    template = {}
    for video, cell in sums.items():
        means = {j: s[0] / s[1] for j, s in cell.items() if s[1] >= k.TEMPLATE_MIN_PEOPLE}
        if means:
            centre = float(np.mean(list(means.values())))
            template[video] = {j: v - centre for j, v in means.items()}
    return template


def template_on(template, table):
    """Template values at the rows of a table (nan where it does not exist)."""
    return np.array([template.get((key[0], key[2], key[3]), {}).get(int(j), np.nan)
                     for key, j in zip(table.keys, table.j)], dtype=np.float64)


def template_for(group_fit, fit_people, table):
    values = template_on(template_map(group_fit, fit_people), table)
    return values, np.isfinite(values)
