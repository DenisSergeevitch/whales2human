"""Chronological features only. No worksheet, outcomes, recording identifier or length feature."""

from pathlib import Path
import sys
import os

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
from collections import Counter

HTM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HTM))
import clock as clock
import inventory
import stream
import sound as sound
import forecast


WAVES = False


def files(s01, may, remote):
    wanted = inventory.pins()
    inventory.checked(s01, wanted.pop(inventory.S01))
    for name in sorted(wanted):
        if name.endswith((".flac", ".WAV")):
            yield inventory.checked(
                (may if name.endswith(".flac") else remote) / name, wanted[name]
            )


def peaklist(e):
    m = np.lib.stride_tricks.sliding_window_view(e[117:], 9)
    q = np.flatnonzero(m.argmax(axis=1) == 4) + 121
    n = np.concatenate(
        [
            np.maximum(1.0, np.median(e[p[:, None] + np.arange(-120, -20)], axis=1))
            for p in np.array_split(q, 1 + len(q) // 4096)
        ]
    )
    return q[e[q] >= 16 * n]


def pairs(e, q):
    # Every past x 50 to 1000 ms behind z.
    lo, hi = q.searchsorted(q - 1000), q.searchsorted(q - 50, side="right")
    m = hi - lo
    z = np.repeat(q, m)
    x = q[np.arange(len(z)) + np.repeat(lo - (np.cumsum(m) - m), m)]
    y = np.empty_like(x)
    for j in range(0, len(z), 2048):
        u, v = x[j : j + 2048] + 20, z[j : j + 2048] - 20
        idx = u[:, None] + np.arange(max(v - u) + 1)
        y[j : j + 2048] = u + e[np.minimum(idx, v[:, None])].argmax(axis=1)
    ok = (y - x >= 25) & (y - x <= 500) & (z - y >= 25) & (z - y <= 500)
    return np.column_stack((x[ok], y[ok], z[ok]))


def db(a):
    return 10 * np.log10(np.maximum(1.0, a))


def pulse(e, pcm, k, t):
    n = np.maximum(1.0, np.median(e[t[:, None] + np.arange(-120, -20)], axis=1))
    v = db(e[t])
    prev = e[t[:, None] + np.arange(-20, -4)].max(axis=1)
    share = e[t] / np.maximum(1, e[t[:, None] + np.arange(-4, 5)].sum(axis=1))
    bounds = np.array([2, 4, 6, 9, 12, 16, 20, 24]) * 4
    bands = []
    for chunk in np.array_split(t, len(t) // 2048 + 1):
        block = pcm[chunk[:, None] * k + k // 2 + np.arange(-2 * k, 2 * k)].astype(float)
        power = abs(np.fft.rfft((block - block.mean(1, keepdims=True)) * np.hanning(4 * k))) ** 2
        shape = db(np.stack([power[:, a:b].sum(1) for a, b in zip(bounds, bounds[1:])], axis=1))
        bands.append(shape - shape.mean(1, keepdims=True))
    return n, np.column_stack([v - db(n), v - db(prev), share, np.vstack(bands)])


def history(q, e):
    # All prior 500-ms local maxima, no interpolated future candidates.
    last = []
    for j in range(len(q)):
        t = q[j]
        loc = q[q.searchsorted(t - 500) : j]
        strong = loc[4 * e[loc] >= e[t]]
        similar = strong[e[strong] <= 4 * e[t]]
        last.append(
            [t - a[-1] if len(a) else 501 for a in (loc, strong, similar)]
            + [len(loc), len(similar)]
        )
    return np.array(last)


def interior(q, e, a, b, c):
    out = []
    for j in range(0, len(a), 2048):
        x, y, z = [v[j : j + 2048] for v in (a, b, c)]
        ix = q.searchsorted(x) + 1
        size = q.searchsorted(z) - ix
        r = np.arange(max(1, max(size)))
        # Every unused column points to the known z.
        p = q[ix[:, None] + np.minimum(size[:, None], r)]
        values = e[p]
        rel = ((4 * values >= e[x, None]) & (values <= 4 * e[x, None]) & (p < z[:, None])).sum(1)
        other = np.where((p < z[:, None]) & (abs(p - y[:, None]) > 10), values, 1).max(1)
        out.append(np.column_stack((size, rel, db(other) - db(e[x]))))
    return np.vstack(out)


def features(pcm, k, tree):
    e = stream.frames(pcm, k)
    q = peaklist(e)
    tri = pairs(e, q)
    chain = np.array(
        [(o.x // k, o.y // k, o.z // k) for o in stream.triggers(e, k, Counter())], dtype=int
    ).reshape(-1, 3)
    alltri = np.vstack((tri, chain))
    if not len(alltri):
        return None
    t, idx = np.unique(alltri.ravel(), return_inverse=True)
    idx = idx.reshape(-1, 3)
    n, F = pulse(e, pcm, k, t)
    good = e[alltri].min(1) >= 4 * n[idx[:, 0]]
    assert good[len(tri) :].all()
    ischain = (np.arange(len(alltri)) >= len(tri))[good]
    T = alltri[good]
    idx = idx[good]
    x, y, z = T.T
    i, j, l = idx.T
    gaps = np.log(np.column_stack((y - x, z - y)))
    distances = tree.query(gaps, k=[1, 10, 40])[0]
    level = db(e[T])
    relative = level - db(n[i])[:, None]
    pairscores = []
    for a, b in [(0, 1), (1, 2), (0, 2)]:
        dif = F[idx[:, a], 3:] - F[idx[:, b], 3:]
        pairscores += [np.sqrt((dif * dif).mean(1)), abs(level[:, a] - level[:, b])]
    h = history(q, e)
    before, now = h[q.searchsorted(x)], h[q.searchsorted(z)]
    f = np.column_stack(
        (
            y - x,
            z - y,
            z - x,
            gaps[:, 0] - gaps[:, 1],
            distances,
            F[i],
            F[j],
            F[l],
            relative,
            *pairscores,
            relative.min(1),
            np.ptp(level, axis=1),
            before,
            now[:, :3],
            interior(q, e, x, y, z),
        )
    ).astype("float32")
    simple = (
        relative.min(1)
        - np.ptp(level, axis=1)
        - np.mean(pairscores[::2], axis=0)
        - 40 * distances[:, 1]
    )
    core = np.column_stack([T, n[i], e[T].min(1), ischain, relative.min(1), simple])
    if WAVES:
        from waveform import coherence

        f = np.column_stack((f, coherence(pcm, k, q, e, T))).astype("float32")
    return f, core


def runaudio(paths, tree):
    data = []
    for path in paths:
        pcm, k = forecast.read_sound(path)
        X, C = features(pcm, k, tree)
        data.append((path, k, len(pcm), X, C))
        del pcm
    return data
