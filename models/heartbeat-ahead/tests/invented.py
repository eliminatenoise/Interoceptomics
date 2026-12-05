"""Invented recordings in the archive's member layout, for the tests only. No dataset byte is used.

An invented person has a heart period that follows their own breathing (so the belt step can work),
an ECG made of QRS-like spikes at known beat times, a breathing belt, a pupil with blinks written as
zeros, and a head position that moves a little with breathing."""

import gzip
import json
from pathlib import Path

import numpy as np

from pipeline import constants as k
from pipeline.reading import Recording


def beats_and_signals(seed, seconds, breath_hz=0.25, hp_ms=850.0, rsa_ms=60.0):
    rng = np.random.default_rng(seed)
    n = int(round(seconds * k.FS))
    t = np.arange(n) / k.FS
    phase0 = rng.uniform(0, 2 * np.pi)
    breath = np.sin(2 * np.pi * breath_hz * t + phase0)
    times, now = [], 0.3
    while now < seconds:
        times.append(now)
        b = np.sin(2 * np.pi * breath_hz * now + phase0)
        now += (hp_ms + rsa_ms * b + rng.normal(0, 8.0)) / 1000.0
    times = np.array(times)
    ecg = rng.normal(0, 0.01, n)
    for bt in times:
        ecg += 1.0 * np.exp(-0.5 * ((t - bt) / 0.012) ** 2) - 0.15 * np.exp(-0.5 * ((t - bt - 0.25) / 0.05) ** 2)
    belt = 0.8 * breath + rng.normal(0, 0.01, n) + 0.3
    pupil = 1500 + 30 * np.sin(2 * np.pi * 0.05 * t + rng.uniform(0, 6)) + rng.normal(0, 2.0, n)
    i = 300
    while i < n - 100:
        i += int(rng.exponential(5.0) * k.FS) + 30
        length = int(rng.uniform(0.1, 0.35) * k.FS)
        pupil[i:i + length] = 0.0
    head = np.stack([600 + 3 * breath + rng.normal(0, 0.3, n), 400 + rng.normal(0, 0.3, n),
                     620 + rng.normal(0, 0.2, n)], axis=1)
    return times, ecg, belt, pupil, head


def recording(experiment, subject, session, stim, seconds, seed=None, with_belt=True):
    seed = seed if seed is not None else experiment * 100000 + subject * 100 + session * 10 + stim
    times, ecg, belt, pupil, head = beats_and_signals(seed, seconds)
    n = ecg.size
    return Recording(experiment, subject, session, stim, n, ecg, belt if with_belt else None, pupil, head,
                     times[(times > 0) & (times < n / k.FS)], {"ecg": [12], "belt": [12], "pupil": [9],
                                                             "head": [6, 6, 6]}, ("x", "y", "z"), {})


def _gz_lines(rows):
    return gzip.compress(("\n".join(rows) + "\n").encode("utf-8"), mtime=0)


def write_recording(root, rec):
    """Write one invented recording as members under root/experimentN/."""
    base = Path(root) / f"experiment{rec.experiment}"
    s, ses = f"sub-{rec.subject:02d}", f"ses-{rec.session:02d}"
    p = f"{s}_{ses}_task-stim{rec.stim:02d}"
    streams = {"beh/{p}_recording-ecg_physio": (rec.ecg[:, None], ["rawECG"]),
               "eyetrack/{p}_pupil_eyetrack": (rec.pupil[:, None], ["pupil_size"]),
               "eyetrack/{p}_head_eyetrack": (rec.head, ["x", "y", "z"])}
    if rec.belt is not None:
        streams["beh/{p}_recording-respiration_physio"] = (rec.belt[:, None], ["rawRespiration"])
    for pattern, (arr, cols) in streams.items():
        stem = base / s / ses / pattern.format(p=p)
        stem.parent.mkdir(parents=True, exist_ok=True)
        stem.with_name(stem.name + ".tsv.gz").write_bytes(_gz_lines(["\t".join(f"{v:.12g}" for v in row) for row in arr]))
        stem.with_name(stem.name + ".json").write_text(json.dumps({"SamplingFrequency": 128, "Columns": cols}))
    target = base / "derivatives" / s / ses / "beh" / f"{p}_desc-rpeak_timestamps.tsv.gz"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(_gz_lines(["timestamp"] + [f"{v:.6f}" for v in rec.rpeaks]))
