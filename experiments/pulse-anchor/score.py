"""Local timing errors, date holdouts and conditional injection calibration."""
from collections import Counter
from pathlib import Path
from random import Random
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from events import load, extract, summary

GRID = np.arange(-20, 21)/20.0
ZERO = 20
PANELS = 2000


def table(case, h):
    # For each injected shift s, compare against actual s and all other shifts.
    # Each residual corresponds to a consecutive valid triple on the original mask.
    ps = np.asarray(case.p)
    lag = np.asarray(case.d)
    pool = []
    for i, delta in enumerate(ps):
        target = lag - h*delta
        losses = np.abs(target[None, :, None] + ps[:, :, None]*GRID).mean(axis=1)
        control = np.delete(losses, i, axis=0).mean(axis=0)
        control[ZERO] = losses[i, ZERO]
        pool.append([losses[i], control])
    return np.array(pool)


def aggregate(cases, h=0, draws=None):
    days = sorted({r.date for r in cases})
    counts = Counter(r.date for r in cases)
    panels = 1 if draws is None else len(draws)
    total = np.zeros((panels, len(days), 2, len(GRID)))
    for j, case in enumerate(cases):
        idx = days.index(case.date)
        errors = table(case, h)
        total[:, idx] += errors[0] if draws is None else errors[draws[:, j]]
    return days, total/np.asarray([counts[d] for d in days])[None, :, None, None]


def dominates(delta):
    # Negative mean difference, also after every single-date deletion.
    return ((delta.mean(axis=1) < 0) &
            ((delta.sum(axis=1, keepdims=True)-delta < 0).all(axis=1)))


def decide(values, covered):
    direct, control = values[:, :, 0], values[:, :, 1]
    base, plus, minus, rotated = direct[:, :, ZERO], direct[:, :, -1], direct[:, :, 0], control[:, :, -1]
    m = direct.shape[1]
    fixed = (covered & dominates(plus-base) & dominates(plus-minus)
             & dominates(plus-rotated) & ((plus < base).sum(axis=1)*2 > m))
    # Each held date receives one coefficient chosen using all the other dates.
    order = sorted(range(len(GRID)), key=lambda j: (abs(GRID[j]), GRID[j]))
    train = np.stack([np.delete(direct, i, axis=1).mean(axis=1)
                      for i in range(m)], axis=1)
    ids = np.asarray(order)[np.round(train[:, :, order], 12).argmin(axis=2)]
    held = np.take_along_axis(direct, ids[:, :, None], axis=2)[:, :, 0]
    decoy = np.take_along_axis(control, ids[:, :, None], axis=2)[:, :, 0]
    c = GRID[ids]
    consistent = (c >= 0).all(axis=1) | (c <= 0).all(axis=1)
    partial = (consistent & ((c != 0).sum(axis=1) >= 3) & dominates(held-base)
               & dominates(held-decoy) & ((held < base).sum(axis=1)*2 > m))
    return fixed, partial, np.stack((base, plus, minus, rotated, c, held, decoy), axis=2)


def coverage(cases):
    return sum(n >= 5 for n in Counter(g.date for g in cases).values()) >= 3


def fmt(row):
    return ' '.join(f'{x:.9f}' for x in row)


def observed(raw):
    for name, options in [('main', {}), ('1ms', {'limit': 1}), ('above2.72', {'low': True}),
                          ('no090', {}), ('global', {'global_unique': True})]:
        cases, stats, detail = extract(raw, **options)
        if name == 'no090':
            cases = [r for r in cases if r.date != '2015-03-31']
            del stats['2015-03-31']
        print(name)
        summary(cases, stats, detail if name == 'main' else None)
        days, values = aggregate(cases)
        fixed, partial, metrics = decide(values, coverage(cases))
        rows = metrics[0]
        print('date 0 +1 -1 rotated(+1) held_c held_error held_rotated')
        for d, r in zip(days, rows):
            print(d, fmt(r))
        print('means excluding c', fmt(np.delete(rows.mean(axis=0), 4)))
        print('omitted date, +1 minus 0/-1/rotated, held minus 0/rotated')
        for i, d in enumerate(days):
            z, a, b, r, _, y, w = np.delete(rows, i, axis=0).mean(axis=0)
            print(d, fmt([a-z, a-b, a-r, y-z, y-w]))
        print('fixed, learned pass', fixed[0], partial[0])


def simulate(cases):
    rng = Random(3321)
    draws = np.array([[rng.randrange(len(link.p)) for link in cases] for _ in range(PANELS)])
    print('panels per injection', PANELS, 'links', len(cases))
    print('h fixed_pass learned_pass min_c median_c max_c')
    for h in (0, .25, .50, 1):
        days, values = aggregate(cases, h, draws)
        fixed, partial, metrics = decide(values, coverage(cases))
        c = metrics[:, :, 4]
        print(h, fixed.sum(), partial.sum(), c.min(), np.median(c), c.max())
        for j, day in enumerate(days):
            v = c[:, j]
            print(' ', day, v.min(), np.median(v), v.max())


if __name__ == '__main__':
    source = load(sys.argv[1])
    if sys.argv[2] == 'observed':
        observed(source)
    elif sys.argv[2] == 'simulate':
        simulate(extract(source)[0])
    else:
        raise ValueError('use observed or simulate')
