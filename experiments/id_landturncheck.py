"""Recompute the later transfers with scalar-first quaternion rotations."""
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np


def purge(rows, held):
    a, b = ({r[key] for r in held} for key in ('a', 'b'))
    return [r for r in rows if r['a'] not in a and r['b'] not in b]


def queries(held):
    first = {}
    for r in sorted(held, key=lambda x: (x['t'], x['i'])):
        if len(r['ys']) >= 2:
            first.setdefault((r['a'], r['b']), r)
    return list(first.values())


def summarize(pred, cutoff):
    top = sum(k == r['j'] for r, k, _, _ in pred)
    expected = sum(1 / len(r['ys']) for r, *_ in pred)
    hits = sum(k == r['j'] and d <= cutoff for r, k, d, _ in pred)
    held = sum(d > cutoff for _, _, d, _ in pred)
    subs = sum(b <= cutoff for *_, b in pred)
    return [len(pred), top, f'{expected:.6f}', hits, len(pred)-hits-held, held, subs]


def check(root, out):
    helper = runpy.run_path(str(Path(__file__).with_name('id_landverify.py')))
    early = json.loads((root / 'roster.json').read_text())
    late = purge(json.loads((root / 'turn.json').read_text()), early)
    angles = sorted(b for *_, b in helper['replay'](early))
    assert len(angles) == 102 and np.isfinite(angles).all()
    limit = max((x for x in angles if x < angles[10]), default=0.)
    print('frozen angle', float(limit))
    ref = helper['rotation'](early)
    dates = sorted({r['day'] for r in late})
    out.writerow('method subset cutoff train pairs supported turn_deg n top expected correct wrong hold subs'.split())
    results = {}
    common = set(dates)
    for day in dates:
        held = [r for r in late if r['day'] == day]
        pools = dict(fixed=early, forward=[r for r in late if r['day'] < day],
                     other=[r for r in late if r['day'] != day])
        for method, pool in pools.items():
            train = purge(pool, held)
            pairs = len({(r['a'], r['b']) for r in train})
            q = helper['rotation'](train)
            pred = [(r, *helper['rank'](q, r)) for r in queries(held)]
            turn = ''
            if q is None or not pred:
                common.discard(day)
            if q is not None:
                delta = 2*np.degrees(np.arccos(np.clip(abs(q @ ref), 0, 1)))
                turn = f'{delta:.6f}'
            results.setdefault(method, {})[day] = pred
            for cut in (limit, 15.):
                out.writerow([method, day, f'{cut:.6f}', len(train), pairs, int(q is not None),
                              turn, *summarize(pred, cut)])
    for method, by_day in results.items():
        active = {day for day in dates if by_day[day]}
        subsets = {'all': active, 'common': common}
        if method == 'other':
            subsets.update({'omit-'+d: active-{d} for d in sorted(active)})
        for cut in (limit, 15.):
            for name, days in subsets.items():
                pred = [p for d in sorted(days) for p in by_day[d]]
                out.writerow([method, name, f'{cut:.6f}', '', '', '', '', *summarize(pred, cut)])
            rates = [np.array(summarize(by_day[d], cut)[3:])/len(by_day[d]) for d in sorted(active)]
            print(method, f'{cut:.6f}', 'macro correct, wrong, hold, substitute', np.mean(rates, axis=0))


if __name__ == '__main__':
    with Path(__file__).with_name('id-landturncheck.csv').open('w', newline='') as f:
        check(Path(sys.argv[1]), csv.writer(f, lineterminator='\n'))
