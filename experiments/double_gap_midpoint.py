"""Retrospective marked-midpoint audit. Run with ROOT outside the repo."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import numpy as np

TAGS = "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b".split()
PINS = {
    'S19A/retag.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S01/sperm-whale-dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
}


def records(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def key(r):
    return r['REC'], Decimal(r['TsTo']), int(r['Whale'])


@dataclass
class Gap:
    row: int
    index: int
    start: float
    duration: float
    pace: float
    double: bool
    exact: bool

    def positions(self):
        return [self.start + self.duration * p for p in (.35, .5, .65)]


def inputs(root):
    exact = Counter(map(key, records(root, 'S01/sperm-whale-dialogues.csv')))
    calls = list(records(root, 'S19A/retag.csv'))
    gaps = [tuple(Decimal(r[f'ICI{i}'] or 0) for i in range(1, min(int(r['nClicks']), 41))) for r in calls]
    credits = defaultdict(list)
    for r, g in zip(calls, gaps):
        if r['Focal'] == '1.0':
            credits[r['Tag'][2:5], len(g)].append((r['Tag'], g))
    candidates, marks, flow = defaultdict(list), defaultdict(list), Counter()
    for i, (r, g) in enumerate(zip(calls, gaps), 1):
        t = r['Tag'][2:]
        if t not in TAGS:
            continue
        focus = r['Focal'] == '1.0'
        if r['Focal'] not in ('0.0', '1.0') or focus != (int(r['Whale']) == 1):
            flow['role'] += 1
            continue
        time = Decimal(r['TsTo'])
        if not focus:
            marks[t].append(float(time))
            for duration in g:
                if duration <= 0:
                    break
                time += duration
                marks[t].append(float(time))
            continue
        flow['wearer'] += 1
        if not 4 <= len(g) == int(r['nClicks']) - 1 or min(g) <= 0:
            flow['short/incomplete'] += 1
            continue
        for j in range(1, len(g)-1):
            a, b = sorted([g[j-1], g[j+1]])
            if a >= Decimal('.035') and b <= Decimal('.300') and b <= Decimal('1.2')*a:
                break
        else:
            flow['no_flanks'] += 1
            continue
        flow['candidate'] += 1
        if any(tag != r['Tag'] and all(abs(x-y) <= Decimal('.002') for x, y in zip(g, alt))
               for tag, alt in credits[r['Tag'][2:5], len(g)]):
            flow['disputed'] += 1
            continue
        pace = (a+b)/2
        ratio = g[j]/pace
        double = 18 <= 10*ratio <= 22
        if not (double or 9 <= 10*ratio <= 11):
            flow['other'] += 1
            continue
        flow['double' if double else 'ordinary'] += 1
        candidates[t].append(Gap(i, j+1, float(time+sum(g[:j])), float(g[j]),
                                 float(pace), double, exact[key(r)] == 1))
    print('flow', dict(flow), 'A marks', sum(map(len, marks.values())))
    return {t: (sorted(v, key=lambda c: c.start), np.sort(marks[t])) for t, v in candidates.items()}


def hits(marks, positions):
    before = np.searchsorted(marks, positions - .00200000001)
    after = np.searchsorted(marks, positions + .00200000001, side='right')
    return (after > before).astype(int)


def excess(x):
    return x[..., 1] - .5*(x[..., 0] + x[..., 2])


def contrast(values, double):
    return values[..., double].mean(axis=-1) - values[..., ~double].mean(axis=-1)


def audit(data):
    rng = np.random.default_rng(3214)
    scores = defaultdict(list)
    print('tag ordinary double exact ordinary_hits double_hits primary matched')
    for t, (g, marks) in sorted(data.items()):
        d = np.array([c.double for c in g])
        pos = np.array([c.positions() for c in g])
        counts = hits(marks, pos)
        s = excess(counts)
        mask = np.array([c.exact for c in g])
        for c, cells in zip(g, counts):
            if c.double or cells.any():
                print('case', t, c.row, c.index, 'D' if c.double else 'O',
                      round(c.duration*1000, 4), *cells, int(c.exact))
        print(t, sum(~d), sum(d), sum(mask), counts[~d].sum(0), counts[d].sum(0), end=' ')
        if d.all() or not d.any():
            print('-')
            continue
        local = [np.sum(abs(marks-x) <= 1) for x in pos[:, 1]]
        matches = [min(np.flatnonzero(~d), key=lambda j:
                       abs(np.log(g[i].pace/g[j].pace)) + .1*abs(local[i]-local[j]))
                   for i in np.flatnonzero(d)]
        scores['primary'].append(contrast(s, d))
        scores['matched'].append((s[d] - s[matches]).mean())
        scores['shift2'].append(contrast(excess(hits(marks, pos-2)), d))
        print(f'{scores["primary"][-1]:+.6f} {scores["matched"][-1]:+.6f}')
        keep = np.zeros(len(g), bool)
        last = -np.inf
        for i, c in enumerate(g):
            if c.start >= last + 5:
                last, keep[i] = c.start, True
        for name, m in [('exact', mask), ('thin', keep)]:
            if d[m].any() and (~d[m]).any():
                scores[name].append(contrast(s[m], d[m]))
        shifted = pos - rng.uniform(-1, 1, (9999, 1, 1))
        scores['null'].append(contrast(excess(hits(marks, shifted)), d))
    if not scores['primary']:
        print('No date has both groups. Contrast and shifts undefined.')
        return
    for name in ['primary', 'matched', 'shift2', 'exact', 'thin']:
        values = scores[name]
        print(name, len(values), f'{np.mean(values):+.6f}' if values else '-')
    a = np.array(scores['primary'])
    if len(a) > 1:
        omit = (a.sum()-a)/(len(a)-1)
        print('omitting one date', omit.min(), omit.max())
    null = np.mean(scores['null'], axis=0)
    print('shift quantiles', np.quantile(null, [.025, .975]),
          'rank', (1+np.sum(null >= a.mean()))/10000)


if __name__ == '__main__':
    audit(inputs(Path(sys.argv[1])))
