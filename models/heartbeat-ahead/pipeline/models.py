"""The three families (PROTOCOL.md section 12): ridge, a small network and a sequence model.

Every model is a dict of NumPy arrays (standardisation and weights), so that forecasts at stages
S3 and S4 use a NumPy forward pass. People weigh equally: ridge rows weigh 1 / (people x the
person's rows); network batches draw a person with equal chance, then one of that person's rows."""

import numpy as np

from . import constants as k


def person_weights(person):
    """Row weights 1 / (P n_p), summing to 1."""
    person = np.asarray(person)
    _, inverse, counts = np.unique(person, return_inverse=True, return_counts=True)
    return 1.0 / (counts.size * counts[inverse]), counts


def weighted_standardiser(X, w):
    mu = w @ X
    sd = np.sqrt(w @ (X - mu) ** 2)
    sd = np.where(sd > 0, sd, 1.0)
    return mu, sd


def series_standardiser(S, w, chunk=8192):
    """Person-weighted mean and SD of each channel over all bins of all rows (rows weigh w, bins equally),
    accumulated in float64 by chunks of rows."""
    c = S.shape[2]
    s1, s2 = np.zeros(c), np.zeros(c)
    for a in range(0, S.shape[0], chunk):
        block = S[a:a + chunk].astype(np.float64)
        wb = w[a:a + chunk][:, None] / S.shape[1]
        s1 += np.einsum("r,rbc->c", wb[:, 0], block)
        s2 += np.einsum("r,rbc->c", wb[:, 0], block * block)
    mu = s1
    sd = np.sqrt(np.maximum(s2 - mu * mu, 0.0))
    return mu, np.where(sd > 0, sd, 1.0)


# ---------------------------------------------------------------------- ridge


def fit_ridge(X, y, person, penalty):
    """Minimises sum_i w_i (ys_i - xs_i b)^2 + (penalty / Nbar) |b|^2 on person-weighted standardised
    inputs and target; the offset is not penalised (it is 0 after weighted centring)."""
    w, counts = person_weights(person)
    mu, sd = weighted_standardiser(X, w)
    my = float(w @ y)
    sy = float(np.sqrt(w @ (y - my) ** 2)) or 1.0
    Xs = (X - mu) / sd
    ys = (y - my) / sy
    nbar = counts.mean()
    A = (Xs * w[:, None]).T @ Xs + (penalty / nbar) * np.eye(X.shape[1])
    beta = np.linalg.solve(A, (Xs * w[:, None]).T @ ys)
    return {"family": "ridge", "mu": mu, "sd": sd, "my": np.array(my), "sy": np.array(sy), "beta": beta}


def predict_ridge(model, X):
    return model["my"] + model["sy"] * (((X - model["mu"]) / model["sd"]) @ model["beta"])


# ---------------------------------------------------------------------- networks (PyTorch for fitting)


def _torch():
    import torch
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    return torch


def _batches(person, size, updates, seed):
    """Row indices of every batch: a person with equal chance, then one of their rows (with replacement)."""
    person = np.asarray(person)
    order = np.argsort(person, kind="mergesort")
    _, starts, counts = np.unique(person[order], return_index=True, return_counts=True)
    rng = np.random.default_rng(seed)
    for _ in range(updates):
        who = rng.integers(0, counts.size, size=size)
        pick = starts[who] + np.floor(rng.random(size) * counts[who]).astype(np.int64)
        yield order[pick]


def fit_mlp(X, y, person, l2, seed, updates=None):
    torch = _torch()
    updates = k.MLP_UPDATES if updates is None else updates
    w, _ = person_weights(person)
    mu, sd = weighted_standardiser(X, w)
    my = float(w @ y)
    sy = float(np.sqrt(w @ (y - my) ** 2)) or 1.0
    Xs = torch.from_numpy(((X - mu) / sd).astype(np.float32))
    ys = torch.from_numpy(((y - my) / sy).astype(np.float32))
    torch.manual_seed(seed)
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], k.MLP_HIDDEN), torch.nn.ReLU(),
                              torch.nn.Linear(k.MLP_HIDDEN, k.MLP_HIDDEN), torch.nn.ReLU(),
                              torch.nn.Linear(k.MLP_HIDDEN, 1))
    weights = [p for n, p in net.named_parameters() if n.endswith("weight")]
    biases = [p for n, p in net.named_parameters() if n.endswith("bias")]
    opt = torch.optim.Adam([{"params": weights, "weight_decay": l2}, {"params": biases, "weight_decay": 0.0}],
                           lr=k.MLP_RATE)
    for idx in _batches(person, k.MLP_BATCH, updates, seed):
        ix = torch.from_numpy(idx)
        opt.zero_grad()
        loss = torch.mean((net(Xs[ix]).squeeze(1) - ys[ix]) ** 2)
        loss.backward()
        opt.step()
    layers = [m for m in net if isinstance(m, torch.nn.Linear)]
    return {"family": "mlp", "mu": mu, "sd": sd, "my": np.array(my), "sy": np.array(sy),
            "W": [m.weight.detach().numpy().astype(np.float32).copy() for m in layers],
            "b": [m.bias.detach().numpy().astype(np.float32).copy() for m in layers],
            "torch": net}


def predict_mlp(model, X):
    h = ((X - model["mu"]) / model["sd"]).astype(np.float32)
    for i, (W, b) in enumerate(zip(model["W"], model["b"])):
        h = h @ W.T + b
        if i < len(model["W"]) - 1:
            h = np.maximum(h, 0)
    return model["my"] + model["sy"] * h[:, 0].astype(np.float64)


def fit_seq(S, H, y, person, seed, updates=None):
    """S: (rows, 64, channels) float32 series or None (arms without a series); H: (rows, h) flat inputs
    joined after the recurrent layer (H, or H and the template)."""
    torch = _torch()
    updates = k.SEQ_UPDATES if updates is None else updates
    w, _ = person_weights(person)
    mu_h, sd_h = weighted_standardiser(H, w)
    my = float(w @ y)
    sy = float(np.sqrt(w @ (y - my) ** 2)) or 1.0
    Hs = torch.from_numpy(((H - mu_h) / sd_h).astype(np.float32))
    ys = torch.from_numpy(((y - my) / sy).astype(np.float32))
    model = {"family": "seq", "mu_h": mu_h, "sd_h": sd_h, "my": np.array(my), "sy": np.array(sy)}
    if S is not None:
        mu_s, sd_s = series_standardiser(S, w)
        model["mu_s"], model["sd_s"] = mu_s, sd_s
        Ss = torch.from_numpy(((S - mu_s.astype(np.float32)) / sd_s.astype(np.float32)).astype(np.float32))
    torch.manual_seed(seed)
    gru = torch.nn.GRU(S.shape[2], k.SEQ_HIDDEN, batch_first=True) if S is not None else None
    width = (k.SEQ_HIDDEN if S is not None else 0) + H.shape[1]
    head = torch.nn.Sequential(torch.nn.Linear(width, k.SEQ_HEAD), torch.nn.ReLU(), torch.nn.Linear(k.SEQ_HEAD, 1))
    params = list(head.parameters()) + (list(gru.parameters()) if gru is not None else [])
    opt = torch.optim.Adam(params, lr=k.SEQ_RATE)
    for idx in _batches(person, k.SEQ_BATCH, updates, seed):
        ix = torch.from_numpy(idx)
        opt.zero_grad()
        z = Hs[ix]
        if gru is not None:
            _, last = gru(Ss[ix])
            z = torch.cat([last[0], z], dim=1)
        loss = torch.mean((head(z).squeeze(1) - ys[ix]) ** 2)
        loss.backward()
        opt.step()
    if gru is not None:
        model["gru"] = {n: p.detach().numpy().astype(np.float32).copy() for n, p in gru.named_parameters()}
    lin = [m for m in head if isinstance(m, torch.nn.Linear)]
    model["W"] = [m.weight.detach().numpy().astype(np.float32).copy() for m in lin]
    model["b"] = [m.bias.detach().numpy().astype(np.float32).copy() for m in lin]
    model["torch"] = (gru, head)
    return model


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def predict_seq(model, S, H):
    z = ((H - model["mu_h"]) / model["sd_h"]).astype(np.float32)
    if "gru" in model:
        g = model["gru"]
        x = ((S - model["mu_s"].astype(np.float32)) / model["sd_s"].astype(np.float32)).astype(np.float32)
        Wi, Wh, bi, bh = g["weight_ih_l0"], g["weight_hh_l0"], g["bias_ih_l0"], g["bias_hh_l0"]
        hsz = Wh.shape[1]
        h = np.zeros((x.shape[0], hsz), dtype=np.float32)
        for step in range(x.shape[1]):
            gi = x[:, step, :] @ Wi.T + bi
            gh = h @ Wh.T + bh
            r = _sigmoid(gi[:, :hsz] + gh[:, :hsz])
            u = _sigmoid(gi[:, hsz:2 * hsz] + gh[:, hsz:2 * hsz])
            c = np.tanh(gi[:, 2 * hsz:] + r * gh[:, 2 * hsz:])
            h = (1 - u) * c + u * h
        z = np.concatenate([h, z], axis=1)
    out = np.maximum(z @ model["W"][0].T + model["b"][0], 0) @ model["W"][1].T + model["b"][1]
    return model["my"] + model["sy"] * out[:, 0].astype(np.float64)


def torch_predict(model, X=None, S=None, H=None):
    """The library's own forward pass, for the export check (section 12)."""
    torch = _torch()
    with torch.no_grad():
        if model["family"] == "mlp":
            xs = torch.from_numpy(((X - model["mu"]) / model["sd"]).astype(np.float32))
            out = model["torch"](xs)[:, 0].numpy().astype(np.float64)
        else:
            gru, head = model["torch"]
            z = torch.from_numpy(((H - model["mu_h"]) / model["sd_h"]).astype(np.float32))
            if gru is not None:
                s = torch.from_numpy(((S - model["mu_s"].astype(np.float32)) /
                                      model["sd_s"].astype(np.float32)).astype(np.float32))
                _, last = gru(s)
                z = torch.cat([last[0], z], dim=1)
            out = head(z)[:, 0].numpy().astype(np.float64)
    return model["my"] + model["sy"] * out


def export(model):
    """The NumPy arrays of a model (no library object)."""
    return {key: value for key, value in model.items() if key != "torch"}


def arrays_of(model):
    """Flat name -> array mapping for writing weight files."""
    out = {}
    for key, value in export(model).items():
        if key == "family":
            continue
        if isinstance(value, list):
            for i, v in enumerate(value):
                out[f"{key}{i}"] = np.asarray(v)
        elif isinstance(value, dict):
            for name, v in value.items():
                out[f"{key}.{name}"] = np.asarray(v)
        else:
            out[key] = np.asarray(value)
    return out
