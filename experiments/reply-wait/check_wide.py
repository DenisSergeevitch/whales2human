"""Post-result checks of retained calls and date selection for wide.py."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import near, rd, read
from score import close, ratios, score, tally
from wide import library, shared


def compare(rows, filtered, per_day=4):
    tags = {i: [] for i in range(10*per_day)}
    for block, t, d, role in rows:
        tags[int(block)].append(dict(s=t, d=d, spk='O' if role else 'W', date=int(block)//per_day))
    if filtered:
        tags = {k: near(r) for k, r in tags.items()}
        rows = rows[~close(rows)]
    assert sum(map(len, tags.values())) == len(rows)
    obs, exp = rd.per_date({k: r for k, r in tags.items() if r})
    orig = np.array([[[sum(obs[i][d]) for d in 'WN'],
                      [obs[i][d][0] for d in 'WN'],
                      [exp[i][d][0] for d in 'WN']] for i in range(10)])
    ours = score(rows, np.arange(10*per_day)//per_day, 10, np.random.default_rng(979), 1000)
    assert np.array_equal(ours[:, :2], orig[:, :2])
    keep = (orig[:, 0] >= 10).all(axis=1)
    print('cut', filtered, 'rows', len(rows), 'identical pairs and turns, 1000 shuffles')
    print(' original', ratios(orig[keep].sum(axis=0)), 'own', ratios(ours[keep].sum(axis=0)))


def check(lib, rng):
    counts = [[], []]
    total = 0
    for batch in range(40):
        x = shared(lib, rng)
        for i in range(200):
            for role in (0, 1):
                a = x[(x[:, 0] == i) & (x[:, 3] == role)]
                ends = np.maximum.accumulate(a[:, 1]+a[:, 2])
                total += np.sum(ends[:-1] > a[1:, 1])
        for j, y in enumerate((x, x[~close(x)])):
            block, t, d, other = y.T
            pairs = tally(t, d, other.astype(int), block, block.astype(int)//4, 50)[0]
            counts[j].extend((pairs >= 10).all(axis=1).reshape(-1, 10).sum(axis=1))
            if batch == 0:
                compare(x[x[:, 0] < 40], bool(j))
    print('overlaps', total)
    for label, vals in zip(['raw', 'cut'], counts):
        print(label, 'panels by number of eligible dates', np.bincount(vals).tolist())


if __name__ == '__main__':
    tags = read(sys.argv[1])[0]
    for margin, seed in zip([.5, 1.6], np.random.SeedSequence(124800).spawn(2)):
        check(library(tags, margin), np.random.default_rng(seed.spawn(3)[0]))
