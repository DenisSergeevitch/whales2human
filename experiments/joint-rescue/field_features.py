"""Generate synthetic features in blocks. No observations, file input or network."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import track
import numpy as np
from instrument import synth
from freefield import draw
import steer
import trim
import echo_free


def data(tag, arm, start):
    cases = []
    for i in range(start, start+10):
        if arm in ('old', 'scatter'):
            s = None
            if arm == 'scatter':
                from instrument import STATES
                s = np.random.default_rng([STATES[tag], 92503, 8, i]).integers(-60, 61, 5)
            a, d, p = synth(tag, 8, i, rival_offsets=s)
            cases.append((a, d, p[0]))
        else:
            cases.append(draw(tag, i, arm))
    x, tau, alt = zip(*cases)
    return np.concatenate(x), np.repeat(tau, 2, axis=0), np.repeat(alt, 2)


def features(x, tau):
    return np.column_stack((track.detector(x, tau)[0], track.local(x, tau),
                            track.extra(x, tau), steer.extra(x, tau), echo_free.extra(x, tau),
                            trim.extra(x, tau)))


def block(task):
    x, tau, alt = data(*task)
    a = features(x, tau)
    assert a.shape == (20, 308) and np.isfinite(a).all()
    return a, alt


def compute(pool, tag, arm, start, n):
    assert start % 2 == n % 10 == 0
    tasks = [(tag, arm, i) for i in range(start, start+n, 10)]
    rows, flags = zip(*pool.map(block, tasks, chunksize=1))
    alt = np.concatenate(flags)
    assert np.array_equal(alt[::2], alt[1::2])
    return np.concatenate(rows), alt[::2].astype(bool)
