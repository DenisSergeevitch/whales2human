"""Marked returns after a repeat. See repeat-emphasis-plan.md for the frozen rule."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal as D
from hashlib import sha256
from math import log
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from continuation import DEV, LATER, check

LAG = D('0.1')
MARK = D('1.25')
EXTRA = {'103a': '20160412'}


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: str
    t: D
    gaps: tuple
    duration: D
    count: int

    @property
    def end(self):
        return self.t + self.duration

    def q(self, first=False):
        g = self.gaps[0 if first else -1]
        return g * (len(self.gaps) - 1) / (self.duration - g)


def load(root, alt=False):
    if alt:
        path = root / 'S19A/roles.csv'
        digest = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Check S19A release')
    else:
        path = check(root, 'S01/sperm-whale-dialogues.csv')
    with path.open(newline='') as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            n = int(r['nClicks'])
            gaps = tuple(D(r[f'ICI{i}']) for i in range(1, n)) if n <= 41 else ()
            valid = gaps and min(gaps) > 0
            yield Call(row, r['REC'], r['Whale'], D(r['TsTo']), gaps if valid else (),
                       sum(gaps) if valid else D(r['Duration']), n)


@dataclass(frozen=True)
class Trial:
    day: str
    b: Call
    x: Call
    y: Call
    z: Call
    history: tuple
    e: float
    first: float

    @property
    def hit(self):
        return int(self.z.role == self.b.role)

    def ids(self):
        return tuple(c.row for c in (self.b, self.x, self.y, self.z))

    def key(self):
        return (self.y.rec[:6], *(c.t for c in (self.b, self.x, self.y, self.z)))

    def features(self, mode):
        if mode == 'neither':
            return self.history
        if mode in ('Y', 'XY', 'Ye'):
            y = log(self.y.q())
            return self.history + {'Y': (y,), 'XY': (log(self.x.q()), y), 'Ye': (y, self.e)}[mode]
        h = self.history + (log(self.x.q(mode.startswith('first'))),)
        if mode.endswith('history'):
            return h
        return h + (self.first if mode == 'first' else self.e,)


def select(calls, dates, offset=False, details=False):
    recs = defaultdict(list)
    for c in calls:
        if c.rec[2:6] in dates:
            recs[c.rec].append(c)
    cases, losses, early = [], Counter(), Counter()
    timeline = defaultdict(lambda: [0]*5)
    for rec, seq in sorted(recs.items()):
        day = dates[rec[2:6]]
        seq.sort(key=lambda c: (c.t, c.row))
        ties = Counter(c.t for c in seq)
        for i, y in enumerate(seq[1:], 1):
            x = seq[i-1]
            if x.role != y.role:
                continue
            if ties[x.t] > 1 or ties[y.t] > 1:
                losses['tieXY'] += 1
                continue
            if len(x.gaps) != len(y.gaps) or len(x.gaps) < 2:
                losses['shape'] += 1
                continue
            if y.t-x.t > 8 or y.t < x.end+LAG:
                losses['spacing'] += 1
                continue
            prior = seq[:i-1]
            b = next((c for c in reversed(prior) if c.role != y.role), None)
            if b is None or y.t-b.t > 30 or ties[b.t] > 1:
                losses['no recent B or tie'] += 1
                continue
            if any(c.end > y.t for c in prior):
                losses['active'] += 1
                continue
            cutoff = y.end+LAG if offset else y.t+MARK
            if cutoff < y.end+LAG:
                losses['unfinished'] += 1
                continue
            if i+1 >= len(seq) or seq[i+1].t-y.t > 8:
                losses['missing or late'] += 1
                continue
            z = seq[i+1]
            if ties[z.t] > 1 or z.role not in {y.role, b.role}:
                losses['tieZ or third'] += 1
                continue
            if z.role == b.role:
                penult = y.end-y.gaps[-1]
                timeline[day][0] += int(z.t <= penult-LAG)
                phase = 1 if z.t <= penult else 2 if z.t <= y.end else 3 if z.t <= cutoff else 4
                timeline[day][phase] += 1
            if z.t <= cutoff:
                losses['early'] += 1
                if z.role == b.role:
                    early['by landmark'] += 1
                    early['by final'] += int(z.t <= y.end)
                    early['by penultimate'] += int(z.t <= y.end-y.gaps[-1])
                    if details and phase == 2:
                        elapsed = z.t-penult
                        expected = x.q()*(y.duration-y.gaps[-1])/(len(y.gaps)-1)
                        print('inside', x.row, y.row, z.row, 'elapsed vs expected ms',
                              fmt(elapsed*1000), fmt(expected*1000), 'vs +10% margin ms',
                              fmt((elapsed-D('1.1')*expected)*1000))
                    if details:
                        print('earlyB', day, b.row, x.row, y.row, z.row,
                              'ms before penultimate, last', float((penult-z.t)*1000),
                              float((y.end-z.t)*1000))
                continue
            counts = Counter(c.role for c in seq[:i] if y.t-c.t <= 30)
            h = tuple(map(log, (y.t-b.t, y.t-x.t, x.duration, y.duration,
                                len(x.gaps)+1, 1+counts[y.role], 1+counts[b.role])))
            cases.append(Trial(day, b, x, y, z, h, log(y.q()/x.q()), log(y.q(True)/x.q(True))))
    print('same-role pairs', sum(losses.values())+len(cases), 'loss', dict(losses), 'earlyB', dict(early))
    if details:
        print('early100 subset, by penultimate, by last only, by decision only, after', dict(timeline))
    return cases


def fit(train, test, mode, carry=False):
    a = np.array([r.features(mode) for r in train])
    y = np.array([r.hit for r in train])
    mu, sd = a.mean(0), a.std(0)

    def scale(data):
        scaled = np.zeros_like(data)
        np.divide(data-mu, sd, where=np.ptp(a, axis=0) > 0, out=scaled)
        return np.column_stack((np.ones(len(data)), scaled))

    x = scale(a)
    w = np.zeros(x.shape[1])
    ridge = np.eye(len(w))
    ridge[0, 0] = 0
    if carry:
        # [standardized X, standardized e] = [standardized X, standardized Y] @ T
        # so coefficients in the latter design are T times the former.
        assert mode == 'XY'
        se = np.std([r.e for r in train])
        t = np.eye(len(w))
        t[-2:, -1] = [-sd[-2]/se, sd[-1]/se]
        inv = np.linalg.inv(t)
        ridge = inv.T @ ridge @ inv
    for _ in range(80):
        p = 1/(1+np.exp(-(x @ w)))
        grad = x.T @ (p-y) + ridge @ w
        if np.max(abs(grad)) < 1e-9:
            break
        hess = (x.T * (p*(1-p))) @ x + ridge
        w -= np.linalg.solve(hess, grad)
    else:
        raise ArithmeticError('ridge did not converge')
    tx = scale(np.array([r.features(mode) for r in test]))
    return 1/(1+np.exp(-(tx @ w))), w[-1]


def score(rows, train=None, details=False, first=False):
    days = sorted({r.day for r in rows})
    stats, large = [], []
    for d in days:
        tr = [r for r in rows if r.day != d] if train is None else train
        test = [r for r in rows if r.day == d]
        if len({r.hit for r in tr}) < 2:
            print('unscorable', d, len(test))
            continue
        base, _ = fit(tr, test, 'first-history' if first else 'history')
        alt, beta = fit(tr, test, 'first' if first else 'last')
        aug = base if beta <= 0 else alt
        y = np.array([r.hit for r in test])
        err = [np.mean((pred-y)**2) for pred in (base, aug, alt)]
        stats.append(err)
        if len(test) >= 10:
            large.append(err[0]-err[2])
        if details:
            print('date', d, 'B/N', sum(y), len(y), 'slope', fmt(beta), 'errors',
                  *map(fmt, err), 'gain', fmt(err[0]-err[1]), 'free', fmt(err[0]-err[2]))
            for r, p, q, u in zip(test, base, aug, alt):
                print('case', d, *r.ids(), r.hit, fmt(r.e), fmt(p), fmt(q), fmt(u),
                      fmt(r.x.gaps[-1]*1000), fmt(r.y.gaps[-1]*1000))
    if not stats:
        print('no scores')
        return
    if details and large:
        print('free gain on dates with >=10 trials', len(large), fmt(np.mean(large)))
    a, b, free = np.array(stats).T
    g = a-b
    omit = (g.sum()-g)/(len(g)-1) if len(g)>1 else None
    print('scored', len(rows), 'dates', len(stats), 'wins', int((g>0).sum()),
          'errors', fmt(a.mean()), fmt(b.mean()), 'gain', fmt(g.mean()),
          'free gain', fmt((a-free).mean()), 'drop range',
          (fmt(omit.min()), fmt(omit.max())) if omit is not None else 'NA')


def fmt(v):
    return f'{v:.8f}'


def rotate(rows):
    blocks = defaultdict(list)
    for r in rows:
        blocks[r.day, r.y.rec, r.y.role, r.b.role].append(r)
    out = [replace(r, e=g[i-1].e) for g in blocks.values() for i, r in enumerate(g)]
    print('rotated values', sum(r.e != g[i-1].e for g in blocks.values() for i, r in enumerate(g)))
    return out


def disjoint(rows):
    used = set()
    for r in rows:
        if used.isdisjoint(r.ids()[1:]):
            used.update(r.ids()[1:])
            yield r


def describe(rows):
    calls = set(c for r in rows for c in (r.b, r.x, r.y, r.z))
    print('cases', len(rows), 'B', sum(r.hit for r in rows), 'mixed dates',
          len({r.day for r in rows if r.hit} & {r.day for r in rows if not r.hit}),
          'REC', len({r.y.rec for r in rows}), 'unique calls', len(calls),
          'clicks', sum(c.count for c in calls), 'shared B',
          len(rows)-len({r.b.row for r in rows}))
    for label, group in [('rise', [r for r in rows if r.e > 0]),
                         ('flat/down', [r for r in rows if r.e <= 0]),
                         ('10%+', [r for r in rows if r.e >= log(1.1)]),
                         ('stable', [r for r in rows if -log(1.1) <= r.e < log(1.1)]),
                         ('absolute rise too', [r for r in rows if r.e > 0 and
                                                r.y.gaps[-1] > r.x.gaps[-1]])]:
        print(label, sum(r.hit for r in group), '/', len(group))


def prefix(rows):
    def band(x, y):
        return 1 if 10*y >= 11*x else 0 if 11*y >= 10*x else -1

    kept = [r for r in rows if all(band(x, y) == 0 for x, y in
                                   zip(r.x.gaps[:-1], r.y.gaps[:-1]))]
    relative = [band(r.x.q(), r.y.q()) for r in kept]
    absolute = [band(r.x.gaps[-1], r.y.gaps[-1]) for r in kept]
    print('stable prefix', len(kept), 'B', sum(r.hit for r in kept))
    for name, groups in [('relative', relative), ('absolute', absolute),
                         ('both', [a if a == b else None for a, b in zip(relative, absolute)])]:
        for k in (1, 0):
            subset = [r for r, v in zip(kept, groups) if v == k]
            print(name, 'rise' if k else 'stable', sum(r.hit for r in subset), '/', len(subset))
    return kept


def compare(rows, alt, calls, details):
    grouped = defaultdict(list)
    for c in calls:
        grouped[c.rec[:6], c.t].append(c)

    def reason(r):
        matches = [grouped[c.rec[:6], c.t] for c in (r.b, r.x, r.y, r.z)]
        if any(len(m) != 1 for m in matches):
            return 'missing or ambiguous onset'
        b, x, y, z = (v[0] for v in matches)
        if len({c.rec for c in (b, x, y, z)}) > 1:
            return 'sections'
        if x.role != y.role or x.role == b.role or z.role not in (x.role, b.role):
            return 'roles'
        if len(x.gaps) != len(y.gaps) or len(x.gaps) < 2:
            return 'count or invalid gaps'
        return 'other context'

    def unique(items):
        counts = Counter(r.key() for r in items)
        return {r.key(): r for r in items if counts[r.key()] == 1}

    a, b = unique(rows), unique(alt)
    shared = a.keys() & b.keys()
    print('unmatched S01', dict(Counter(reason(a[k]) for k in sorted(a.keys()-shared))))
    changed = Counter()
    for k in shared:
        for i, (x, y) in enumerate(zip(a[k].features('last'), b[k].features('last'))):
            if x != y:
                changed[i+1] += 1
    print('feature changes by column', dict(sorted(changed.items())))
    if details:
        for k in sorted(a.keys()-shared):
            print('unmatched', *a[k].ids(), reason(a[k]))
    print('common', len(shared), 'of', len(rows), len(alt), 'label changes',
          sum(a[k].hit != b[k].hit for k in shared), 'cue changes',
          sum(a[k].e != b[k].e for k in shared), 'any features changed',
          sum(a[k].features('last') != b[k].features('last') for k in shared))


def shape_check(rows, train):
    modes = ('neither', 'history', 'Y', 'XY', 'Ye', 'last')
    stats = []
    print('shape comparison', *modes)
    for day in sorted({r.day for r in rows}):
        tr = [r for r in rows if r.day != day] if train is None else train
        test = [r for r in rows if r.day == day]
        y = np.array([r.hit for r in test])
        fits = [fit(tr, test, mode) for mode in modes]
        carried, _ = fit(tr, test, 'XY', carry=True)
        gap = np.max(abs(carried-fits[-1][0]))
        if gap > 1e-8:
            raise ArithmeticError('coordinate check failed')
        errors = [np.mean((p-y)**2) for p, _ in fits]
        stats.append(errors)
        print('shapes', day, *map(fmt, errors), 'Ye slope', fmt(fits[-2][1]),
              'max difference < 1e-8')
    print('shapes mean', *map(fmt, np.mean(stats, axis=0)))


def benchmark(rows, train):
    gains, slopes = [], []
    for day in sorted({r.day for r in rows}):
        tr = [r for r in rows if r.day != day] if train is None else train
        test = [r for r in rows if r.day == day]
        y = np.array([r.hit for r in test])
        base, _ = fit(tr, test, 'neither')
        pred, beta = fit(tr, test, 'Y')
        slopes.append(beta)
        gains.append(np.mean((base-y)**2-(pred-y)**2))
    omit = [(sum(gains)-v)/(len(gains)-1) for v in gains] if len(gains)>1 else []
    print('Y vs neither', fmt(np.mean(gains)), 'slope range', fmt(min(slopes)), fmt(max(slopes)),
          'wins', sum(v > 0 for v in gains), 'drop one', *map(fmt, omit))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    parser.add_argument('--later', action='store_true')
    args = parser.parse_args()
    a, b = list(load(args.root)), list(load(args.root, True))
    dev_fits = {}
    splits = [('development', DEV)]
    if args.later:
        splits.append(('spent', LATER))
    for split, dates in splits:
        print(split)
        rows = select(a, dates, details=args.details)
        describe(rows)
        print('alternate table')
        other = select(b, dates)
        describe(other)
        compare(rows, other, b, args.details)
        separate = list(disjoint(rows))
        print('disjoint')
        describe(separate)
        shifted = rotate(rows)
        print('offset timing')
        timed = select(a, dates, offset=True)
        describe(timed)
        groups = {'primary': rows, 'first': rows, 'rotate': shifted,
                  'disjoint': separate, 'no March 2': [r for r in rows if r.day != '20150302'],
                  'offset': timed, 'S19A': other, 'prefix': prefix(rows)}
        for label, group in groups.items():
            print(label)
            score(group, dev_fits.get(label), args.details and label == 'primary', label == 'first')
            if label not in ('first', 'rotate'):
                benchmark(group, dev_fits.get(label))
        shape_check(rows, dev_fits.get('primary'))
        if split == 'development':
            dev_fits = groups
    if args.later:
        print('extra S19A')
        extra = select(b, EXTRA, details=args.details)
        describe(extra)
        prefix(extra)
        score(extra, dev_fits['primary'], args.details)


if __name__ == '__main__':
    main()
