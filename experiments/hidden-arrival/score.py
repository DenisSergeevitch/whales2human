"""Observed and conditional shift replays for masked arrival times."""
from pathlib import Path
from random import Random
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history import build, fetch

DRAWS = 20000
VARIANTS = ('main', 'flat', 'complete', 'collision', 'no_first', 'unique', 'no090')
FOCUS = {2092, 2093, 2094, 2095, 2173, 2174, 2175, 2176, 2184, 2193}


def fmt(values):
    return ' '.join(f'{v:.9f}' for v in values)


def costs(batch, h):
    """One row per shift, summed over targets in the block."""
    n = len(batch)
    errors = np.array([[float(y-x.target) for y in x.forecasts] for x in batch])
    picks = np.array([x.pick for x in batch])
    c = np.stack([errors[np.arange(n), np.roll(picks, -s)] for s in range(n)])
    jump = h*(c-errors[:, 4])
    own = abs(c-jump)
    # At target j each recency k occurs counts[k] times across all shifts.
    counts = np.bincount(picks, minlength=4)
    rival = np.abs(errors[None, :, :]-jump[:, :, None])
    other = ((rival[:, :, :4] @ counts)-own)/(n-1) if n > 1 else own*np.nan
    return np.column_stack((own.sum(axis=1), rival.sum(axis=1), other.sum(axis=1)))


def reduce(blocks, h=0, shifts=None):
    dates = sorted({k[0] for k in blocks})
    n = np.zeros(len(dates), dtype=int)
    total = np.zeros((1 if shifts is None else len(shifts), len(dates), 8))
    for j, (key, batch) in enumerate(blocks.items()):
        d = dates.index(key[0])
        n[d] += len(batch)
        c = costs(batch, h)
        total[:, d] += c[0] if shifts is None else c[shifts[:, j]]
    return dates, n, total/n[None, :, None]


def gate(x):
    delta = x[:, :, 1:]-x[:, :, :1]
    wins = np.round(delta, 9) > 0
    full = (np.round(delta.mean(axis=1), 9) > 0).all(axis=1)
    drops = (np.round((delta.sum(axis=1, keepdims=True)-delta)/(len(x[0])-1), 9) > 0)
    majority = (2*wins[:, :, [0, -1]].sum(axis=1) > len(x[0])).all(axis=1)
    return full, drops.all(axis=(1, 2)), majority


def focus(tests, reverse):
    print('focus i,j primary pastA nearestIPI rhythmRank absErrorIPI recency1 median')
    for block in tests.values():
        for t in block:
            if (t.b if reverse else t.a) in FOCUS:
                print(t.a, t.b, len(block) > 1, *t.sources, t.pick+1, t.rhythm+1,
                      fmt(abs(float(t.forecasts[k]-t.target)) for k in (t.pick, 0, 4)))


def panel(raw, name):
    result = []
    for reverse in [False, True]:
        print(name, 'reverse' if reverse else 'catalogue')
        data, stats = build(raw, reverse, name, name == 'main')
        kept = {k: b for k, b in data.items() if len(b) >= 2}
        dates, n, x = reduce(kept)
        print('date links duplicate short pulse collision history late_B all blocks used')
        for day, s in sorted(stats.items()):
            print(day, *(s[k] for k in 'links duplicate short pulse collision history late_B all blocks used'.split()))
        print('date n IPI last second third fourth median rhythm shifted')
        for day, size, row in zip(dates, n, x[0]):
            print(day, size, fmt(row))
        print('equal', sum(n), fmt(x[0].mean(axis=0)))
        if name == 'main':
            print('omitting date, rival minus IPI (last through shifted)')
            for j, day in enumerate(dates):
                z = np.delete(x[0], j, axis=0).mean(axis=0)
                print(day, fmt(z[1:]-z[0]))
            days, counts, all_x = reduce(data)
            print('incl singleton blocks')
            for day, count, r in zip(days, counts, all_x[0]):
                print(day, count, fmt(r[:-1]))
            print('all equal', sum(counts), fmt(all_x[0].mean(axis=0)[:-1]))
            print('verified hidden lag and affine drift', sum(counts))
            focus(data, reverse)
        flags = [bool(m[0]) for m in gate(x)]
        print('means deletions majority', *flags)
        result.append(({d for d, m in zip(dates, n) if m >= 5}, all(flags), kept))
    good = len(result[0][0] & result[1][0]) >= 3
    print(name, 'coverage pass', good, good and all(t[1] for t in result))
    return good, [entry[-1] for entry in result]


def simulate(raw):
    panels = []
    for reverse in (False, True):
        links = build(raw, reverse)[0]
        blocks = {k: b for k, b in links.items() if len(b) >= 2}
        days, n, _ = reduce(blocks)
        panels.append(({d for d, size in zip(days, n) if size >= 5}, blocks))
    good = len(panels[0][0] & panels[1][0]) >= 3
    print('coverage', good, 'draws', DRAWS)
    for label, (_, blocks) in zip(('catalogue', 'reverse'), panels):
        rng = Random(33271)
        shifts = np.array([[rng.randrange(len(g)) for g in blocks.values()] for _ in range(DRAWS)])
        print(label, 'h means deletions majority all')
        for h in (0, .25, .50, 1):
            _, _, x = reduce(blocks, h, shifts)
            a, b, c = gate(x)
            print(h, a.sum(), b.sum(), c.sum(), (a & b & c & good).sum())


if __name__ == '__main__':
    raw = fetch(sys.argv[1])
    if sys.argv[2] == 'observed':
        for v in VARIANTS:
            panel(raw, v)
    elif sys.argv[2] == 'simulate':
        simulate(raw)
    else:
        raise ValueError('use observed or simulate')
