"""Known binary insertions on external stereo clips. No saved waveforms or clip scores."""
from hashlib import sha256
from pathlib import Path
import wave

import numpy as np


DIGEST = '6fe865ff380017cb0ac26f2708d40deb67cfebbde7217ce2f760c54540f6417e'
K = (0,) + tuple(2**j for j in range(15))
WEAK, LOUD = K.index(1), K.index(8192)
GAPS = np.array([0, 73, 109, 91, 117]) * 120
T = np.outer([1, 3, 5, 3, 1], [0, 5, 9, 10, 9, 5, 0, -5, -9, -10, -9, -5])
T = T.astype(np.int64).ravel()
ADDS = np.array(K, dtype=np.int64)[:, None] * T
ADDS = np.sign(ADDS) * ((np.abs(ADDS)+25)//50)
SLOTS = 18000 + 1536*np.arange(32)[:, None] + np.cumsum(GAPS)[None, :]
SLOTS = SLOTS[:, :, None] + np.arange(60)


def inputs(directory):
    files = sorted(Path(directory).glob('*.wav'), key=lambda p: int(p.stem))
    h = sha256()
    for path in files:
        h.update(path.read_bytes())
    if h.hexdigest() != DIGEST or len(files) != 219:
        raise ValueError('Check the S07 subset and release version in plan.md')
    return files


def read(path):
    with wave.open(str(path), 'rb') as f:
        assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (120000, 2, 2)
        assert f.getnframes() >= 120000
        return np.frombuffer(f.readframes(120000), '<i2').reshape(120000, 2).astype(np.int64)


def stats(x):
    return [np.sum(x*x, axis=-1), np.abs(x @ T)]


def score(y):
    # Axes are saturation, channel, statistic, amplitude and phase.
    result = np.empty((2, 2, 2, len(K), 32), dtype=np.int8)
    for channel in range(2):
        background = y[:, channel]
        ref = stats(background[:12000].reshape(200, 60))
        cut = [np.partition(r, 197)[197] for r in ref]
        slots = background[SLOTS + 3*channel]
        x = slots[None, :, :, :] + ADDS[:, None, None, :]
        for sat in range(2):
            values = np.clip(x, -32768, 32767) if sat else x
            for method, v in enumerate(stats(values)):
                result[sat, channel, method] = (v > cut[method]).sum(axis=-1)
    return result


def collect(directory, scorer=score):
    # Rows are the energy count, columns the template count on the other channel.
    # Retain only joint histograms. Keep the two cross-level tables for redrawing.
    mats = np.zeros((2, 2, len(K), 6, 6), dtype=np.int64)
    cross = np.zeros((2, 2, 6, 6), dtype=np.int64)

    def update(table, x, y, weight=1):
        table += weight * np.bincount(6*x+y, minlength=36).reshape(6, 6)

    for path in inputs(directory):
        scores = scorer(read(path))
        for sat in range(2):
            for channel in range(2):
                x = scores[sat, channel, 0]
                y = scores[sat, 1-channel, 1]
                for i in range(len(K)):
                    update(mats[sat, channel, i], x[i], y[i])
                for i, wi in ((WEAK, 1), (LOUD, 9)):
                    for j, wj in ((WEAK, 1), (LOUD, 9)):
                        update(cross[sat, channel], x[i], y[j], wi*wj)
    assert np.all(mats.sum(axis=(-2, -1)) == 219*32)
    assert np.all(cross.sum(axis=(-2, -1)) == 100*219*32)
    return mats, cross
