"""Independent slow fold sequester/replay: raw tables to alert outcomes, no algorithm imports.
The primary replay uses bulk precomputed sufficient statistics and subtracts held groups.
This version removes a held group before constructing any reference pool or threshold.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import accumulate
from pathlib import Path
from statistics import median, mean
D = dict(zip(('106', '114', '119', '061', '078', '085', '090'), ('2014-04-16', '2014-04-24', '2014-04-29', '2015-03-02', '2015-03-19', '2015-03-26', '2015-03-31')))
T = set('106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b'.split())
HASH = {'dominica': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2', 'pacific': '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf', 'galapagos': '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d'}

def eligible(g):
    """Reconstruct the archived opening screen without importing the primary loader."""
    if len(g) < 8 or min(g[:8]) < 0.015 - 1e-08 or max(g[:2]) > 0.23 + 1e-07:
        return False
    start = 1 + (g[1] > g[0]) if max(g[:2]) >= 0.1 - 1e-10 else 0
    return 0.03 <= median(g[start:start + 6]) <= 0.06

def raw(s, f):
    """Verify the dataset hash; parse every eligible call directly from the source CSV."""
    if hashlib.sha256(f.read_bytes()).hexdigest() != HASH[s]:
        raise ValueError('bad pinned data')
    dates = defaultdict(list)
    previous = defaultdict(list)
    with f.open(encoding='utf-8-sig', newline='') as h:
        for i, row in enumerate(csv.DictReader(h)):
            if s == 'dominica':
                tag = row['REC'][2:6]
                if tag not in T or int(row['nClicks']) < 9:
                    continue
                day = D[tag[:3]]
                g = [float(row['ICI%d' % j]) for j in range(1, int(row['nClicks']))]
                t0 = float(row['TsTo'])
                z = [t0 + t for t in accumulate(g, initial=0)]
                g = [b - a for a, b in zip(z, z[1:])]
                if any((ot != tag and all((abs(v - w) < 0.002 for v, w in zip(g, og))) for ot, og in previous[day, len(g)])):
                    continue
                previous[day, len(g)].append((tag, g))
                if not eligible(g) or max(g[:2]) > 0.23 + 1e-10:
                    continue
                g = [round(v, 7) for v in g]
            else:
                day = row['date']
                g = [float(row[k] or 0.0) for k in sorted([k for k in row if k.startswith('ICI')], key=lambda k: int(k[3:]))]
                while g and g[-1] == 0:
                    g.pop()
            if not eligible(g):
                continue
            ns = [round(1000000000.0 * x) for x in g]
            p = sorted(ns[2:7])[2]
            n = len(g) + 1
            cases = [(k, p, sum(ns[:k - 2])) for k in range(9, n + 1)]
            a = next((k for k, _, _ in cases if g[k - 2] >= 0.1), None)
            dates[day].append((n, a, cases))
    return dict(dates)

def outcomes(n, k):
    """Independently classify one alert, including an explicit abstention."""
    return 'abstain' if k is None else 'advance' if k in (n - 1, n - 2) else 'terminal' if k == n else 'early'

class Library:
    """Reference calls by recording date plus number of clicks already heard."""

    def __init__(self, dict_days):
        self.by = {}
        for d, calls in dict_days.items():
            idx = defaultdict(list)
            for n, a, cases in calls:
                for k, pp, ee in cases:
                    idx[k].append((pp, ee, int(n - k in (1, 2))))
            self.by[d] = idx

    @lru_cache(maxsize=None)
    def one(self, d, k, p, e):
        """Build the count-only reference and a fractional, ties-aware three-neighbour mean on one training date."""
        rows = self.by[d].get(k, [])
        if not rows:
            return (None, None)
        c = mean([F(v) for pp, ee, v in rows])
        candidates = {}
        for pp, ee, v in rows:
            if abs(pp - p) > 10000000 or abs(ee - e) > 100000000:
                continue
            dist = 4 * abs(pp - p) + abs(ee - e)
            candidates.setdefault(dist, []).append(v)
        if not candidates:
            return (c, None)
        ranked = []
        for dist in sorted(candidates):
            all_at_distance = candidates[dist]
            ranked += [mean(map(F, all_at_distance))] * len(all_at_distance)
            if len(ranked) >= 3:
                break
        return (c, mean(ranked[:3]))

    def predictions(self, days, states):
        """Enumerate the explicitly retained training dates; use equal date weights at each supported click."""
        vals = [[], []]
        for k, p, e in states:
            local = [self.one(d, k, p, e) for d in days]
            cc = [v for v, r in local if v is not None]
            rr = [r for v, r in local if r is not None]
            vals[0].append(mean(cc) if cc else None)
            vals[1].append(mean(rr) if rr else mean(cc) if cc else None)
        return vals

def calibrate(tr, lib):
    """Try every possible score threshold from the inner training passes and enumerate its coverage, rather than adding up a maxima histogram as the primary algorithm does."""
    target = mean((F(sum((a is not None for n, a, s in v)), len(v)) for v in tr.values()))
    if len(tr) < 2:
        return [[(None, F(1))]] * 2
    allscore = [[], []]
    for d, cs in tr.items():
        train = [t for t in tr if t != d]
        for n, a, seq in cs:
            w = F(1, len(tr) * len(cs))
            path = lib.predictions(train, seq)
            for j in (0, 1):
                allscore[j].append((w, path[j]))
    policies = []
    for group in allscore:
        points = sorted({v for w, vs in group for v in vs if v is not None}, reverse=True)
        tops = [(w, max((v for v in s if v is not None), default=None)) for w, s in group]
        exact = {F(0): None}
        for threshold in points:
            cover = sum((w for w, h in tops if h is not None and h >= threshold), F(0))
            if cover not in exact:
                exact[cover] = threshold
        if target in exact:
            policies.append([(exact[target], F(1))])
            continue
        hi = next((a for a in sorted(exact) if a > target), None)
        if hi is None:
            policies.append([(exact[max(exact)], F(1))])
            continue
        lo = max((a for a in exact if a < target))
        q = (target - lo) / (hi - lo)
        policies.append([(exact[lo], 1 - q), (exact[hi], q)])
    return policies

def replay(train, test):
    """Physically remove the holdout before building features, labels or thresholds; then compare all four outcomes of both thresholds in the mixture."""
    lib = Library(train)
    pol = calibrate(train, lib)
    res = {}
    for d, calls in test.items():
        masses = {p: Counter() for p in ('W01', 'count', 'pace')}
        for n, a, seq in calls:
            masses['W01'][outcomes(n, a)] += 1
            path = lib.predictions(list(train), seq)
            for j, label in enumerate(('count', 'pace')):
                for threshold, w in pol[j]:
                    ks = [k + 9 for k, v in enumerate(path[j]) if v is not None and threshold is not None and (v >= threshold)]
                    masses[label][outcomes(n, min(ks) if ks else None)] += w
        res[d] = masses
    lib.one.cache_clear()
    return (pol, res)

def parse(x):
    """Convert the persisted exact threshold string back to a rational; “never” is the always-abstain policy."""
    return None if x == 'never' else F(x)

def main():
    """Default to first, middle and last outer group. Pass --all to check every held date/year."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', choices=HASH)
    p.add_argument('raw', type=Path)
    p.add_argument('json', type=Path)
    p.add_argument('--train-on-pacific', type=Path)
    p.add_argument('--all', action='store_true')
    p.add_argument('--year', action='store_true')
    a = p.parse_args()
    q = raw(a.source, a.raw)
    train = raw('pacific', a.train_on_pacific) if a.train_on_pacific else q
    report = json.loads(a.json.read_text())
    folds = report['folds']
    if not a.all and len(folds) > 3:
        folds = [folds[i] for i in sorted({0, len(folds) // 2, len(folds) - 1})]
    for f in folds:
        hidden = set(f['held'])
        training = {d: c for d, c in train.items() if d not in hidden}
        labels = {d: q[d] for d in f['test_dates']}
        if set(labels) & set(training):
            raise ValueError('held group leaks into references')
        cuts, by = replay(training, labels)
        for j, k in enumerate(('count', 'pace')):
            assert cuts[j] == [(parse(t), F(w)) for t, w in f[k]['mixture']], (f['held'], k, cuts[j], f[k]['mixture'])
        for d, day in by.items():
            for pol, masses in day.items():
                for label in ('advance', 'terminal', 'early', 'abstain'):
                    assert abs(float(masses[label]) - report['by_date'][d]['outcome_masses'][pol][label]) <= 1e-10, (d, pol, label)
        print('held', ','.join(sorted(hidden)) or 'external', 'matched full policies and all outcomes for', len(by), 'date(s)', flush=True)
if __name__ == '__main__':
    main()
