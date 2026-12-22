"""Second calculation using data-frame shifts and raw-scale augmented least squares."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd


def blocks(path):
    if sha256(path.read_bytes()).hexdigest() != '48c17b4e8dc413f1158f98934f13f17986e67b4586e1002bf1a426cf0bfbbd54':
        raise ValueError('Input version')
    df = pd.read_csv(path, sep='\t', skiprows=46,
                     usecols=[0, 1, 9, 11, 12, 13, 14, 15])
    df.columns = ['event', 'time', 'dive', 'length', 'calls', 'depth', 'dv', 'vv']
    df['line'] = df.index + 48
    df = df.loc[df.length == 60].sort_values(['event', 'time'])
    df.time = pd.to_datetime(df.time)
    grouped = df.groupby(['event', 'dive'])
    a, b, c, d = grouped.shift(2), grouped.shift(1), df, grouped.shift(-1)
    valid = (d.time - a.time).dt.total_seconds() == 180
    valid &= (b.calls > 0) != (c.calls > 0)
    for f in (a, b, c, d):
        valid &= np.isfinite(f[['depth', 'dv', 'vv']]).all(axis=1) & (f.dv >= 0) & (f.vv >= 0)
    for f in (b, c):
        valid &= (f.calls >= 0) & (f.calls % 1 == 0)
    return [f[valid] for f in (a, b, c, d)]


def check(frames, reverse):
    a, b, c, d = frames
    later = a.time.dt.year.to_numpy() == 2019
    train = ~later
    # The row locator stays at C even for the mirrored prediction.
    ids = c.line.to_numpy()[later]
    tags = c.event.to_numpy()
    if reverse:
        a, b, c, d = d, c, b, a
    motion = c.depth - b.depth
    columns = [motion.abs(), motion, c.depth, np.log1p(c.vv), np.log1p(b.vv),
               np.log1p(c.dv), np.log1p(b.dv), np.log1p(c.calls + b.calls)]
    x = np.column_stack([np.ones(len(b)), *columns, c.calls > 0])
    y = np.log1p(d.vv.to_numpy())
    w = 1 / pd.Series(tags[train]).groupby(tags[train]).transform('size').to_numpy()
    w /= w.sum()

    def fit(z):
        obs = z[train]
        sd = np.sqrt(np.average((obs - np.average(obs, axis=0, weights=w))**2, axis=0, weights=w))
        sd[0] = 0
        penalty = np.diag(.1 * sd)
        joint = np.vstack((obs * np.sqrt(w[:, None]), penalty))
        target = np.concatenate((y[train] * np.sqrt(w), np.zeros(len(sd))))
        return np.linalg.lstsq(joint, target, rcond=None)[0]

    exchanged = x[later].copy()
    exchanged[:, -1] = 1 - exchanged[:, -1]
    beta = fit(x)
    prediction = np.maximum(0, np.column_stack((x[later, 4], x[later, :-1] @ fit(x[:, :-1]),
                                               x[later] @ beta, exchanged @ beta)))
    scores = pd.DataFrame((prediction - y[later, None])**2).groupby(tags[later]).mean()
    print('backward' if reverse else 'forward', sum(train), sum(later), *scores.mean())
    if '--cases' in sys.argv:
        for index, truth, row in zip(ids, y[later], prediction):
            print('check', index, truth, *row)


if __name__ == '__main__':
    frames = blocks(Path(sys.argv[1]))
    for flag in (False, True):
        check(frames, flag)
