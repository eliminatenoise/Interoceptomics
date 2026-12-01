"""Arms and fitting (PROTOCOL.md sections 11 and 12; PROTOCOL.json arms, fitting).

People weigh equally: in the closed-form fits each row has weight 1 over its person's number
of common rows; in the network fits a batch draws a person with equal chance, then one of that
person's common rows with equal chance, with replacement.
"""

import os
import time
from dataclasses import dataclass

import numpy as np

from . import constants as k
from . import features as fe


class FitTooSlow(Exception):
    """A network fit ran past the slow-fit limit and was stopped (section 19)."""


# ------------------------------------------------------------------ person-weighted statistics

def person_weighted_mean_var(per_person_values):
    """Person-weighted mean and variance of a list of arrays (one per person, rows first):
    mean = (1/N) sum_p mean_p(x); var = (1/N) sum_p mean_p((x - mean)^2)."""
    means = np.array([np.mean(v, axis=0) for v in per_person_values])
    mean = means.mean(axis=0)
    var = np.array([np.mean(np.square(v - mean), axis=0) for v in per_person_values]).mean(axis=0)
    return mean, var


@dataclass
class Scaler:
    """Scaling of inputs (section 12): tape steps by one mean and one standard deviation per
    tape, the same pair for every step back (pooled over the steps the arm receives); each
    level and size value by its own mean and standard deviation. All person-weighted, from the
    people of the fit. size_fill holds the person-weighted mean that replaces a missing size
    value."""

    tape_mean: np.ndarray
    tape_sd: np.ndarray
    block_mean: np.ndarray
    block_sd: np.ndarray
    size_fill: np.ndarray

    def apply(self, tape, blocks):
        tape = (tape - self.tape_mean[None, :, None]) / self.tape_sd[None, :, None]
        blocks = (blocks - self.block_mean[None, :]) / self.block_sd[None, :] if blocks.shape[1] else blocks
        return tape, blocks


def size_fill_values(people):
    """Mean over the people of the fit of each size value, over people who have it."""
    sizes = np.array([p.size for p in people])
    with np.errstate(invalid="ignore"):
        return np.nanmean(sizes, axis=0)


def filled_size(person, fill):
    s = person.size.copy()
    missing = np.isnan(s)
    s[missing] = fill[missing]
    return s


def fit_scaler(people, spec):
    fill = size_fill_values(people)
    tapes, blocks = [], []
    for p in people:
        j = fe.grid_index(p.common_rows)
        tape, block = fe.gather(p.steps, p.level, filled_size(p, fill), j, spec)
        tapes.append(tape.transpose(0, 2, 1).reshape(-1, tape.shape[1]))   # pooled over steps
        blocks.append(block)
    tape_mean, tape_var = person_weighted_mean_var(tapes)
    if blocks[0].shape[1]:
        block_mean, block_var = person_weighted_mean_var(blocks)
    else:
        block_mean, block_var = np.zeros(0), np.ones(0)
    return Scaler(tape_mean, np.sqrt(tape_var), block_mean, np.sqrt(np.where(block_var > 0, block_var, 1.0)), fill)


def scaled_inputs(person, spec, scaler, rows=None):
    """Scaled inputs of the person at the person's common rows (or the given rows)."""
    rows = person.common_rows if rows is None else rows
    tape, blocks = fe.gather(person.steps, person.level, filled_size(person, scaler.size_fill), fe.grid_index(rows), spec)
    return scaler.apply(tape, blocks)


def flat(tape, blocks):
    return np.concatenate([tape.reshape(tape.shape[0], -1), blocks], axis=1)


# ------------------------------------------------------------------ closed-form arms

def solve_weighted(blocks, penalty=0.0, offset=False):
    """Minimise (1/N) sum_p (1/n_p) sum_rows (y - b - w.x)^2 + penalty * sum(w^2), with an
    unpenalised offset b if offset is True. blocks: list of (X_p, y_p)."""
    N = len(blocks)
    d = blocks[0][0].shape[1] + (1 if offset else 0)
    gram = np.zeros((d, d))
    moment = np.zeros(d)
    for X, y in blocks:
        if offset:
            X = np.column_stack([X, np.ones(X.shape[0])])
        w = 1.0 / (N * X.shape[0])
        gram += w * (X.T @ X)
        moment += w * (X.T @ y)
    reg = np.full(d, penalty)
    if offset:
        reg[-1] = 0.0
    return np.linalg.solve(gram + np.diag(reg), moment), gram


@dataclass
class TwoGains:
    """R1 (delay 0) and R1d (delay D): gC (C(i-D) - C(i-D-20)) + gB (B(i-D) - B(i-D-20))."""

    gains: np.ndarray
    delay: int = 0

    def inputs(self, person, rows):
        return np.column_stack([fe.change(person.C, rows, delay=self.delay), fe.change(person.B, rows, delay=self.delay)])

    def predict(self, person, rows=None):
        rows = person.common_rows if rows is None else rows
        return self.inputs(person, rows) @ self.gains


def fit_two_gains(people, delay=0):
    """Least squares on the common rows, each row weighted by 1 over its person's common rows,
    against the primary target; no offset."""
    blocks = []
    for p in people:
        rows = p.common_rows
        X = np.column_stack([fe.change(p.C, rows, delay=delay), fe.change(p.B, rows, delay=delay)])
        blocks.append((X, p.y[p.common]))
    gains, _ = solve_weighted(blocks)
    return TwoGains(gains, delay)


@dataclass
class PersonRule:
    """U1: two gains and an offset fitted on the person's own rows 24, 28, ..., 6,000 against
    the raw 20-row mean flow. None if fewer than 500 rows qualify."""

    gains: np.ndarray
    offset: float
    rows_used: int

    def predict(self, person, rows=None, raw=False):
        rows = person.common_rows if rows is None else rows
        X = np.column_stack([fe.change(person.C, rows), fe.change(person.B, rows)])
        return X @ self.gains + (self.offset if raw else 0.0)


def u1_rows(person):
    """Issue rows 24, 28, ..., 6,000 whose last 20 rows (i-19 to i) are all target-valid, hold no
    fault-zone row and no split between them."""
    from . import quality as q
    rows = np.arange(k.U1_FIRST_ROW, k.U1_LAST_ROW + 1, k.STEP_ROWS)
    rows = rows[rows <= person.T]
    end = rows - 1
    valid = q.window_counts(person.valid, k.TARGET_ROWS)[end] == k.TARGET_ROWS
    zone = q.window_counts(person.extra["zone"], k.TARGET_ROWS)[end] == 0
    split = q.splits_in_window(person.extra["gap"], end, k.TARGET_ROWS) == 0
    return rows[valid & zone & split]


def fit_person_rule(person):
    rows = u1_rows(person)
    if rows.size < k.U1_MIN_ROWS:
        return None
    X = np.column_stack([fe.change(person.C, rows), fe.change(person.B, rows), np.ones(rows.size)])
    theta, *_ = np.linalg.lstsq(X, fe.raw_target(person.F, rows), rcond=None)
    return PersonRule(theta[:2], float(theta[2]), int(rows.size))


@dataclass
class Ridge:
    """A1: offset plus weights on the scaled tape steps."""

    spec: fe.InputSpec
    scaler: Scaler
    weights: np.ndarray
    offset: float
    penalty_k: float

    def predict(self, person, rows=None):
        tape, blocks = scaled_inputs(person, self.spec, self.scaler, rows)
        return flat(tape, blocks) @ self.weights + self.offset


def fit_ridge(people, spec, penalties=k.A1_PENALTIES):
    """A1 for each k: minimise the person-weighted mean squared error plus k v (sum of squared
    weights), v = mean person-weighted variance of the scaled inputs; offset not penalised."""
    scaler = fit_scaler(people, spec)
    blocks = []
    for p in people:
        tape, blk = scaled_inputs(p, spec, scaler)
        blocks.append((flat(tape, blk), p.y[p.common]))
    _, gram = solve_weighted(blocks, 0.0, offset=True)
    mean = gram[:-1, -1]
    v = float(np.mean(np.diag(gram)[:-1] - mean ** 2))
    out = {}
    for pk in penalties:
        theta, _ = solve_weighted(blocks, pk * v, offset=True)
        out[pk] = Ridge(spec, scaler, theta[:-1], float(theta[-1]), pk)
    return out


# ------------------------------------------------------------------ networks

def set_threads():
    """8 threads, no graphics processor (section 21)."""
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[name] = str(k.THREADS)
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    import torch
    torch.set_num_threads(k.THREADS)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    return torch


def small_network(torch, inputs):
    return torch.nn.Sequential(
        torch.nn.Linear(inputs, 64), torch.nn.ReLU(),
        torch.nn.Linear(64, 64), torch.nn.ReLU(),
        torch.nn.Linear(64, 1),
    )


def sequence_network(torch, channels, extra):
    class Sequence(torch.nn.Module):
        def __init__(self):
            super().__init__()
            layers, c = [], channels
            for dilation in (1, 2, 4, 8, 16):
                layers += [torch.nn.Conv1d(c, 16, kernel_size=5, dilation=dilation), torch.nn.ReLU()]
                c = 16
            self.body = torch.nn.Sequential(*layers)
            self.head = torch.nn.Sequential(torch.nn.Linear(16 + extra, 16), torch.nn.ReLU(), torch.nn.Linear(16, 1))

        def forward(self, sequence, blocks):
            last = self.body(sequence)[:, :, -1]
            return self.head(torch.cat([last, blocks], dim=1))

    return Sequence()


@dataclass
class Network:
    """A fitted network (A2 or A3) as NumPy arrays; estimate = mean over its seeds."""

    kind: str
    spec: fe.InputSpec
    scaler: Scaler
    weights: list          # one dict of NumPy arrays per seed
    seeds: tuple
    updates: int
    seconds: list

    def predict(self, person, rows=None, chunk=8192):
        tape, blocks = scaled_inputs(person, self.spec, self.scaler, rows)
        out = np.zeros(tape.shape[0])
        for w in self.weights:
            for s in range(0, tape.shape[0], chunk):
                out[s:s + chunk] += numpy_forward(self.kind, w, tape[s:s + chunk], blocks[s:s + chunk])
        return out / len(self.weights)


def numpy_forward(kind, w, tape, blocks):
    """Forward pass in NumPy alone (section 12, export)."""
    relu = lambda x: np.maximum(x, 0.0)  # noqa: E731
    if kind == "A2":
        x = np.concatenate([tape.reshape(tape.shape[0], -1), blocks], axis=1)
        x = relu(x @ w["0.weight"].T + w["0.bias"])
        x = relu(x @ w["2.weight"].T + w["2.bias"])
        return (x @ w["4.weight"].T + w["4.bias"])[:, 0]
    x = tape
    for layer, dilation in zip((0, 2, 4, 6, 8), (1, 2, 4, 8, 16)):
        W, b = w[f"body.{layer}.weight"], w[f"body.{layer}.bias"]
        length = x.shape[2] - 4 * dilation
        out = np.zeros((x.shape[0], W.shape[0], length)) + b[None, :, None]
        for tap in range(5):
            out += np.einsum("oc,ncl->nol", W[:, :, tap], x[:, :, tap * dilation: tap * dilation + length])
        x = relu(out)
    h = np.concatenate([x[:, :, -1], blocks], axis=1)
    h = relu(h @ w["head.0.weight"].T + w["head.0.bias"])
    return (h @ w["head.2.weight"].T + w["head.2.bias"])[:, 0]


class BatchSource:
    """Draws batches: a person with equal chance, then one of that person's common rows with
    equal chance, with replacement (section 12)."""

    def __init__(self, torch, people, spec, scaler):
        self.torch = torch
        self.spec = spec
        J = max(p.steps.shape[1] for p in people)
        P = len(people)
        steps = np.full((P, 2, J), np.nan)
        level = np.full((P, 4, J), np.nan)
        target = np.full((P, J), np.nan, dtype=np.float32)
        sizes = np.zeros((P, 7))
        self.common = []
        for i, p in enumerate(people):
            steps[i, :, : p.steps.shape[1]] = p.steps
            level[i, :, : p.level.shape[1]] = p.level
            j = fe.grid_index(p.common_rows)
            target[i, j] = p.y[p.common]
            sizes[i] = filled_size(p, scaler.size_fill)
            self.common.append(j)
        # scale once, in 64-bit: tape steps by the tape pair, blocks by their own pairs
        steps = (steps - scaler.tape_mean[None, :, None]) / scaler.tape_sd[None, :, None]
        li, si = spec.level_index(), spec.size_index()
        nl = len(li)
        if nl:
            level[:, li, :] = (level[:, li, :] - scaler.block_mean[None, :nl, None]) / scaler.block_sd[None, :nl, None]
        if si:
            sizes[:, si] = (sizes[:, si] - scaler.block_mean[None, nl:]) / scaler.block_sd[None, nl:]
        self.steps = torch.from_numpy(steps[:, spec.tape_index(), :].astype(np.float32))
        self.level = torch.from_numpy(level[:, li, :].astype(np.float32)) if nl else None
        self.sizes = torch.from_numpy(sizes[:, si].astype(np.float32)) if si else None
        self.target = torch.from_numpy(target)
        lengths = np.array([c.size for c in self.common])
        self.offsets = torch.from_numpy(np.concatenate([[0], np.cumsum(lengths)[:-1]]))
        self.lengths = torch.from_numpy(lengths.astype(np.float64))
        self.all_common = torch.from_numpy(np.concatenate(self.common))
        self.people = P
        self.window = torch.arange(-spec.steps + 1, 1) - spec.delay

    def draw(self, batch, generator):
        torch = self.torch
        p = torch.randint(0, self.people, (batch,), generator=generator)
        u = torch.rand(batch, generator=generator, dtype=torch.float64)
        pick = torch.minimum((u * self.lengths[p]).floor().long(), (self.lengths[p] - 1).long())
        j = self.all_common[self.offsets[p] + pick]
        tape = self.steps[p[:, None], :, j[:, None] + self.window[None, :]]     # (batch, steps, tapes)
        tape = tape.transpose(1, 2).contiguous()                                 # (batch, tapes, steps)
        parts = []
        if self.level is not None:
            parts.append(self.level[p, :, j - self.spec.delay])
        if self.sizes is not None:
            parts.append(self.sizes[p])
        blocks = torch.cat(parts, dim=1) if parts else torch.zeros((batch, 0))
        return tape, blocks, self.target[p, j]


def train_network(kind, people, spec, seed, updates, batch, time_limit=None, scaler=None):
    """One network fit with the settings of section 12. Raises FitTooSlow past time_limit
    seconds. Returns (weights as NumPy arrays, seconds, scaler)."""
    torch = set_threads()
    scaler = fit_scaler(people, spec) if scaler is None else scaler
    source = BatchSource(torch, people, spec, scaler)
    torch.manual_seed(seed)
    n_blocks = len(spec.level_index()) + len(spec.size_index())
    if kind == "A2":
        model = small_network(torch, spec.n_inputs())
        forward = lambda tape, blocks: model(torch.cat([tape.reshape(tape.shape[0], -1), blocks], dim=1))  # noqa: E731
    else:
        model = sequence_network(torch, len(spec.tape_index()), n_blocks)
        forward = model
    generator = torch.Generator().manual_seed(seed)
    optimiser = torch.optim.AdamW(model.parameters(), lr=k.LEARNING_RATE, weight_decay=k.WEIGHT_DECAY)
    schedule = torch.optim.lr_scheduler.OneCycleLR(optimiser, max_lr=k.LEARNING_RATE, total_steps=updates)
    start = time.perf_counter()
    for _ in range(updates):
        tape, blocks, y = source.draw(batch, generator)
        loss = (forward(tape, blocks)[:, 0] - y).abs().mean()
        optimiser.zero_grad(set_to_none=True)
        loss.backward()
        optimiser.step()
        schedule.step()
        if time_limit is not None and time.perf_counter() - start > time_limit:
            raise FitTooSlow(f"{kind} fit passed {time_limit} s")
    seconds = time.perf_counter() - start
    weights = {name: value.detach().double().numpy().copy() for name, value in model.state_dict().items()}
    return weights, seconds, scaler, (model, forward)


def check_export(torch_model_forward, kind, weights, tape, blocks):
    """Largest difference between the library's output and the NumPy forward pass (float64)."""
    torch = set_threads()
    model, _ = torch_model_forward
    model = model.double()
    with torch.no_grad():
        t = torch.from_numpy(np.ascontiguousarray(tape, dtype=np.float64))
        b = torch.from_numpy(np.ascontiguousarray(blocks, dtype=np.float64))
        if kind == "A2":
            ref = model(torch.cat([t.reshape(t.shape[0], -1), b], dim=1))[:, 0].numpy()
        else:
            ref = model(t, b)[:, 0].numpy()
    model.float()
    return float(np.max(np.abs(ref - numpy_forward(kind, weights, tape, blocks))))


def fit_network(kind, people, spec, seeds, updates, batch, time_limit=None):
    """Fits one network per seed on the same people; returns a Network."""
    scaler = fit_scaler(people, spec)
    weights, seconds = [], []
    for seed in seeds:
        w, s, _, _ = train_network(kind, people, spec, seed, updates, batch, time_limit, scaler)
        weights.append(w)
        seconds.append(s)
    return Network(kind, spec, scaler, weights, tuple(seeds), updates, seconds)


def n_weights(weights):
    return int(sum(v.size for v in weights.values()))


# ------------------------------------------------------------------ C-swap

def swap_partner(allocation, cell_of, subject):
    """The next test person in key order in the same cell, wrapping round (section 11)."""
    keys = {p["subject"]: p["key"] for p in allocation["people"] if p["role"] == "test"}
    same = sorted((s for s in keys if cell_of[s] == cell_of[subject]), key=lambda s: keys[s])
    return same[(same.index(subject) + 1) % len(same)]


def swap_estimates(model, person, partner):
    """C-swap: the frozen model fed the partner's complete input, scored against the person's
    own target on rows that are common rows for both people. Returns (rows, estimates, target)."""
    rows = np.intersect1d(person.common_rows, partner.common_rows)
    target = person.y[np.searchsorted(person.rows, rows)]
    return rows, model.predict(partner, rows), target
