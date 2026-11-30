"""Extract the two published head-direction replay clips from the Figshare archive."""

import argparse
from base64 import b64encode
from hashlib import file_digest
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import h5py
import numpy as np


SOURCE_SHA256 = '4a8efadd0be3a70ec5927b0fd8550da3044a653627c95e9dc74ef37dab9ee7f9'
SESSIONS = (
    ('050319', '5 March 2019'),
    ('060319', '6 March 2019'),
)
SAMPLE_RATE = 50
LAG = 10
MINIMUM_DISPLACEMENT = 8
START, STOP = 22, 34


def choose_examples(distance, separation):
    moving = np.isfinite(separation)
    near = np.flatnonzero(moving & (separation <= 20))
    different = np.flatnonzero(moving & (separation >= 90))
    little = np.flatnonzero(~moving)
    if not all(len(cases) for cases in (near, different, little)):
        raise ValueError('A replay clip no longer contains all three examples.')
    return {
        'near': int(near[np.argmax(distance[near])]),
        'different': int(different[np.argmax(separation[different])]),
        'littleTravel': int(little[np.argmin(distance[little])]),
    }


def session(archive, session_id, label):
    member = f'DATA r222/R222_{session_id}_T1_sdata.mat'
    with h5py.File(BytesIO(archive.read(member)), 'r') as source:
        data = source['sdata']
        if data['position_srate_hz'][0, 0] != SAMPLE_RATE or data['leds'][0, 0] != 2:
            raise ValueError(f'Unexpected camera metadata in {member}.')
        light = data['light1']
        time, x, y, head = (light[key][0].astype(float) for key in ('pot', 'pox', 'poy', 'poh'))
    if (not all(series.shape == time.shape and np.all(np.isfinite(series)) for series in (time, x, y, head)) or
            not np.allclose(np.diff(time), 1 / SAMPLE_RATE, rtol=0, atol=3.1e-5) or
            np.any((head < 0) | (head >= 360))):
        raise ValueError(f'Unexpected tracking rows in {member}.')

    indexes = np.flatnonzero((time >= START) & (time < STOP))
    if len(indexes) != (STOP - START) * SAMPLE_RATE or indexes[0] < LAG:
        raise ValueError(f'The replay interval is missing camera samples in {member}.')
    previous = indexes - LAG
    dx, dy = x[indexes] - x[previous], y[indexes] - y[previous]
    distance = np.hypot(dx, dy)
    has_travel = distance >= MINIMUM_DISPLACEMENT
    travel = np.where(has_travel, np.degrees(np.arctan2(dy, dx)) % 360, np.nan)
    separation = np.abs((head[indexes] - travel + 180) % 360 - 180)
    first, last = indexes[0], indexes[-1]
    frame_ticks = np.arange(int(round(time[first] * SAMPLE_RATE)), int(round(time[last] * SAMPLE_RATE)) + 1)
    if not np.array_equal((frame_ticks / SAMPLE_RATE).astype(np.float32), time[indexes]):
        raise ValueError(f'The stored timestamps cannot be recreated exactly in {member}.')
    positions = np.column_stack((x[first-LAG:last+1], y[first-LAG:last+1])).astype('<i2')
    steps = np.diff(positions.astype(np.int32), axis=0)
    if np.any((steps < -128) | (steps > 127)):
        raise ValueError(f'A tracking step does not fit into one signed byte in {member}.')
    encoded = positions[0].tobytes() + steps.astype(np.int8).tobytes() + head[indexes].astype('<f4').tobytes()
    return {
        'id': session_id,
        'label': label,
        'firstTick': int(frame_ticks[0]),
        'samples': b64encode(encoded).decode('ascii'),
        'examples': choose_examples(distance, separation),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path, help='DATA r222.zip from Figshare version 1')
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('packet.json'))
    args = parser.parse_args()
    with args.archive.open('rb') as raw:
        if file_digest(raw, 'sha256').hexdigest() != SOURCE_SHA256:
            raise ValueError('Use the pinned Figshare archive listed in NOTICE.md.')
    with ZipFile(args.archive) as archive:
        packet = {
            'schema': 2,
            'sampleRateHz': SAMPLE_RATE,
            'displacementFrames': LAG,
            'minimumDisplacement': MINIMUM_DISPLACEMENT,
            'sessions': [session(archive, session_id, label) for session_id, label in SESSIONS],
        }
    args.output.write_text(json.dumps(packet, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n',
                           encoding='utf-8')


if __name__ == '__main__':
    main()
