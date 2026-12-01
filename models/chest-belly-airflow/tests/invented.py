"""Invented recordings for the tests. No value here comes from the dataset.

The invented breathing is a sine wave in the tapes and the matching flow written as counts.
It has the layout of a count file and nothing else in common with a recording.
"""

import numpy as np

from pipeline import constants as k


def invented_counts(rows=20_000, rate=100.0, seed=1, breathing_from=0, breathing_to=None, mask_pressure=None):
    """Columns (time, gauge, inspiratory, expiratory, chest, belly) of an invented count file.

    breathing_from / breathing_to (elements) bound the invented breathing; outside them the
    pressures stay at their idle counts with one count of noise. mask_pressure, if given, is a
    function of the element index giving gauge cmH2O.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(rows) / rate
    breathing_to = rows if breathing_to is None else breathing_to
    on = np.zeros(rows)
    on[breathing_from:breathing_to] = 1.0
    phase = 2 * np.pi * 0.25 * t
    flow = 0.5 * np.cos(phase) * on                      # L/s, invented
    volume = 0.5 / (2 * np.pi * 0.25) * np.sin(phase) * on
    drop = (flow / k.K_FLOW) ** 2                        # cmH2O on the limb that carries the flow
    insp = np.where(flow > 0, drop, 0.0)
    expi = np.where(flow < 0, drop, 0.0)
    # a = insp_pressure + 0.150 must equal the inspiratory drop, so pressure = drop - 0.150
    insp_counts = np.round((insp - k.OFFSET_INSPIRATORY_CMH2O) / k.CMH2O_PER_COUNT + k.PRESSURE_MID_COUNT)
    exp_counts = np.round((expi - k.OFFSET_EXPIRATORY_CMH2O) / k.CMH2O_PER_COUNT + k.PRESSURE_MID_COUNT)
    gauge_cmh2o = np.zeros(rows) if mask_pressure is None else np.array([mask_pressure(i) for i in range(rows)])
    gauge_counts = np.round(gauge_cmh2o / k.CMH2O_PER_COUNT + k.PRESSURE_MID_COUNT)
    noise = rng.integers(-1, 2, size=(rows, 3)) * (on[:, None] > 0)
    chest_counts = np.round(4096 * 5.4 + 300 * volume + rng.integers(-1, 2, rows))
    belly_counts = np.round(4096 * 4.7 + 200 * volume + rng.integers(-1, 2, rows))
    return np.column_stack([t, gauge_counts + noise[:, 0], insp_counts + noise[:, 1], exp_counts + noise[:, 2], chest_counts, belly_counts])


def to_text(columns, header=True, unfilled=0, depth=20, width=28):
    """Write invented columns as the text of a count file, with optional unfilled rows."""
    lines = ["Time [s],Gauge,Insp,Exp,Chest,Belly,Depth,Width"] if header else []
    for i, row in enumerate(columns):
        extra = (depth, width) if i == 0 else (0, 0)
        lines.append(",".join([repr(float(row[0]))] + [str(int(v)) for v in row[1:]] + [str(e) for e in extra]))
    for _ in range(unfilled):
        lines.append("-1.487,0,0,0,0,0,0,0")
    return "\n".join(lines) + "\n"
