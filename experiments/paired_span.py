"""Do two consecutive codas and the pause between them share a duration?

See paired-span-plan.md. Reuse the input and disputed-credit screen of
#519. Read exact rational milliseconds. Keep event-level output private.
"""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path
from statistics import mean

import numpy as np


S01 = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
DATES = dict(sw106a='2014-04-16', sw114b='2014-04-24', sw119a='2014-04-29',
             sw061b='2015-03-02', sw078a='2015-03-19', sw085a='2015-03-26',
             sw090a='2015-03-31', sw103a='2016-04-12')
# Suspected tag releases in seconds, copied from experiments/dive.py.
FLAGS = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
             sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)


@dataclass(frozen=True)
class Row:
    line: int
    role: int
    marks: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def length(self):
        return self.marks[-1]-self.start


def load(path, digest, margin):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Input checksum mismatch: ' + path.name)
    later = digest == S19A
    tags = {u[:5]: u for u in DATES if (u == 'sw103a') == later}
    groups, other, audit = defaultdict(list), defaultdict(list), defaultdict(Counter)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row['REC']
            tag = rec[:6]
            view = tags.get(tag[:5])
            if not view or (later and tag != view):
                continue
            n, role = int(row['nClicks']), int(row['Whale'])
            if later and (row['Tag'] != tag or row['Date'] != '12-04-2016'
                          or (F(row['Focal']) == 1) != (role == 1)):
                raise ValueError(f'Inconsistent metadata on line {line}')
            gaps = tuple(F(row[f'ICI{i}'])*1000 for i in range(1, n))
            t = F(row['TsTo'])*1000
            if n < 1 or t < 0 or any(g <= 0 for g in gaps):
                raise ValueError(f'Invalid mark on line {line}')
            a = audit[tag]
            a.update(rows=1, clicks=n)
            if tag in FLAGS and t+sum(gaps) >= (FLAGS[tag]-margin)*1000:
                a.update(cut=1, cut_clicks=n)
                continue
            if tag == view:
                groups[rec].append(Row(line, role, tuple(accumulate(gaps, initial=t))))
                a.update(kept=1, kept_clicks=n)
            elif role == 1:
                other[view, n].append(gaps)
    if {rec[:6] for rec in groups} != set(tags.values()):
        raise ValueError('Missing deployment')
    disputed = set()
    for rec, rows in groups.items():
        tag = rec[:6]
        audit[tag]['recs'] += 1
        for r in rows:
            if r.role != 1:
                continue
            gaps = [y-x for x, y in zip(r.marks, r.marks[1:])]
            if any(all(abs(x-y) < 2 for x, y in zip(gaps, match))
                   for match in other[tag, len(r.marks)]):
                disputed.add(r.line)
                audit[tag]['disputed'] += 1
    return groups, disputed, audit


def clip(value):
    return max(-200, min(200, value))


def forecast(da, db, lag, drift):
    """Only A1 and B1 durations and four onsets are available."""
    targets = dict(coda=da, span=da-drift, finish=da-lag, wrong=da+drift)
    return dict(own=db, **{k: max(0, db+F(clip(v-db), 4)) for k, v in targets.items()})


def quartet(rec, a1, b1, a2, b2):
    pa, pb = a2.start-a1.start, b2.start-b1.start
    lag, drift = b2.start-a2.start, pb-pa
    guesses = forecast(a1.length, b1.length, lag, drift)
    a, b = a2.length, b2.length
    close = any(abs(x-y) <= 2 for ar in (a1, a2) for br in (b1, b2)
                for x in ar.marks for y in br.marks)
    def first(r):
        return r.marks[1]-r.start if len(r.marks) > 1 else None
    return dict(rec=rec, day=DATES[rec[:6]], ids=[r.line for r in (a1, b1, a2, b2)],
                roles=(a2.role, b2.role), start=b2.start, close=close,
                na=len(a2.marks), nb=len(b2.marks), ia=first(a2), ib=first(b2),
                a=a, b=b, pa=pa, pb=pb, lag=lag, drift=drift, diff=b-a,
                first_lag=b1.start-a1.start, pred=guesses,
                err={k: abs(b-v) for k, v in guesses.items()})


def select(groups, bad):
    counts = defaultdict(Counter)
    cases = []
    for rec, rows in sorted(groups.items()):
        seq = sorted(rows, key=lambda r: (r.start, r.line))
        c = counts[DATES[rec[:6]]]
        starts = Counter(r.start for r in seq)
        c.update(rows=len(rows), too_few=min(3, len(seq)))
        for j in range(3, len(seq)):
            e, f, a, b = four = seq[j-3:j+1]
            if (a.role == 1) == (b.role == 1) or {e.role, f.role} != {a.role, b.role}:
                c['roles'] += 1
                continue
            u, v = (e, f) if e.role == a.role else (f, e)
            if any(starts[r.start] != 1 for r in four):
                c['tie'] += 1
            elif any(r.line in bad for r in four):
                c['credit'] += 1
            elif max(f.start-e.start, b.start-a.start) > 2000:
                c['pair_gap'] += 1
            elif max(a.start-u.start, b.start-v.start) > 10000:
                c['period'] += 1
            elif u.marks[-1] >= a.start or v.marks[-1] >= b.start:
                c['overlap_self'] += 1
            elif max(u.marks[-1], v.marks[-1]) > b.start-400:
                c['too_recent'] += 1
            else:
                cases.append(quartet(rec, u, v, a, b))
                c['eligible'] += 1
    return cases, counts


def disjoint(cases):
    used = set()
    for r in sorted(cases, key=lambda r: (r['rec'], r['start'])):
        if not used.intersection(r['ids']):
            used.update(r['ids'])
            yield r


def groups_of(cases):
    blocks = defaultdict(list)
    for r in cases:
        blocks[r['rec'], *r['roles']].append(r)
    return [sorted(blocks[key], key=lambda r: r['start'])
            for key in sorted(blocks) if len(blocks[key]) >= 2]


def components(r):
    """Each metric is |fixed + rotated|. The first four keep the final pair intact."""
    drift, lag, diff = r['drift'], r['lag'], r['diff']
    out = dict(span=(drift, diff), finish=(lag, diff),
               wrong_span=(drift, -diff), wrong_finish=(lag, -diff),
               planted=(drift, clip(-drift)), period=(-r['pa'], r['pb']),
               length=(-r['a'], r['b']), before_span=(drift, 0), before_finish=(lag, 0))
    if r['ia'] is not None and r['ib'] is not None:
        out['first'] = -r['ia'], r['ib']
    return out


def offsets(block, name):
    terms = [components(r)[name] for r in block]
    n = len(block)
    return [sum(abs(left+terms[(i+k) % n][1]) for i, (left, _) in enumerate(terms))
            for k in range(n)]


def avg(rows):
    rows = list(rows)
    return {k: mean(r[k] for r in rows) for k in rows[0]} if rows else {}


def record(values):
    return dict(observed=values[0], rotated=mean(values), gain=mean(values)-values[0])


def summarize(cases, name, simulate=False):
    if name == 'first':
        cases = [r for r in cases if r['ia'] is not None and r['ib'] is not None]
    blocks = groups_of(cases)
    nday = Counter()
    for g in blocks:
        nday[g[0]['day']] += len(g)
    if not blocks:
        return dict(n=0, days={}, equal={})
    rng = np.random.default_rng(10519)
    samples = np.zeros(19999)
    sums = defaultdict(Counter)
    for g in blocks:
        d = g[0]['day']
        vals = offsets(g, name)
        sums[d].update(record(vals))
        if simulate:
            draws = rng.integers(0, len(g), len(samples))
            samples += np.array(vals, float)[draws]/nday[d]/len(nday)
    days = {d: {k: F(v, nday[d]) for k, v in s.items()} for d, s in sorted(sums.items())}
    n = sum(nday.values())
    equal = avg(days.values())
    pooled = {k: sum(stats[k] for stats in sums.values())/n for k in equal}
    out = dict(n=n, blocks=len(blocks), counts=nday, days=days, equal=equal, pooled=pooled,
               omit={d: avg(v for other, v in days.items() if other != d) for d in days})
    if simulate:
        hits = int((samples <= float(equal['observed'])+1e-9).sum())
        out.update(hits=hits, tail=(1+hits)/(len(samples)+1))
    return out


def flips(values):
    diffs = list(values)
    dest = sum(diffs)
    return sum(sum(s*v for s, v in zip(signs, diffs)) >= dest
               for signs in product((-1, 1), repeat=len(diffs)))/2**len(diffs)


def predictions(cases):
    if not cases:
        return dict(n=0)
    groups = defaultdict(list)
    for r in cases:
        groups[r['day']].append(r['err'])
    days = {d: avg(v) for d, v in sorted(groups.items())}
    def gains(k):
        return [s[k]-s['span'] for s in days.values()]
    return dict(n=len(cases), days=days, counts={k: len(v) for k, v in groups.items()},
                pooled=avg(r['err'] for r in cases), equal=avg(days.values()),
                tail={k: flips(gains(k)) for k in ('own', 'coda')},
                omit={d: avg(v for other, v in days.items() if other != d) for d in days},
                wins={k: sum(r['err']['span'] < r['err'][k] for r in cases)
                      for k in ('own', 'coda', 'finish', 'wrong')})


def analyze(cases):
    movable = [r for g in groups_of(cases) for r in g]
    by_rec = Counter(r['rec'] for r in movable)
    if not movable:
        return dict(n=len(cases), forecasts=predictions(cases), movable=0)
    largest = max(sorted(by_rec), key=by_rec.get)
    sets = dict(no_close=[r for r in cases if not r['close']],
                disjoint=list(disjoint(cases)),
                no_largest=[r for r in cases if r['rec'] != largest],
                different=[r for r in cases if r['na'] != r['nb']],
                same=[r for r in cases if r['na'] == r['nb']],
                first_a=[r for r in cases if r['first_lag'] > 0],
                first_b=[r for r in cases if r['first_lag'] < 0])
    checks = {k: dict(span=summarize(v, 'span'), finish=summarize(v, 'finish'),
                      forecast=predictions(v)) for k, v in sets.items()}
    metrics = {name: summarize(cases, name, True)
               for name in ('span','finish','wrong_span','wrong_finish','period',
                            'length','first','before_span','before_finish','planted')}
    return dict(n=len(cases), movable=len(movable), records=len(by_rec),
                all_records=len({r['rec'] for r in cases}), largest=largest,
                lines=len({i for r in cases for i in r['ids']}),
                metrics=metrics, forecasts=predictions(cases), checks=checks)


def panel(path, digest, margin=30):
    groups, bad, tags = load(path, digest, margin)
    cases, audit = select(groups, bad)
    return dict(tags=tags, counts=audit, total=sum(audit.values(), Counter()),
                result=analyze(cases), cases=cases)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    panels = dict(s01=panel(args.s01, S01), s19a=panel(args.s19a, S19A),
                  at_flag=panel(args.s01, S01, 0))
    print(json.dumps(panels, indent=2, sort_keys=True, default=float, allow_nan=False))
