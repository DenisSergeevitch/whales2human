"""At click three forecast the next two marks with and without a reply."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from math import log
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import may_join as may

TAGS = '106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a'.split()
ECHO = {899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799}


class Row(NamedTuple):
    block: tuple
    group: str
    line: int
    role: int
    times: tuple
    valid: bool

    @property
    def gaps(self):
        return tuple(y-x for x, y in pairwise(self.times))

    @property
    def start(self):
        return self.times[0]


def read(root, rel, cols):
    path = root/rel
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if [digest, rel] not in [s.split() for s in (HERE/'inputs.sha256').read_text().splitlines()]:
        raise ValueError(rel)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day = r['Date'].replace('-', '/').replace('מרץ', '03').replace('מאי', '05')
            day = datetime.strptime(day, '%d/%m/%Y').date()
            n = int(r['nClicks'])
            raw = [round(Decimal(r['ICI'+str(j)] or 0)*10**6) for j in range(1, cols+1)]
            ok = 2<=n<=cols+1 and min(raw[:n-1])>=10000 and not any(raw[n-1:])
            yield i, r, day, tuple(g for g in raw if g>0), ok


def dominica(root):
    blocks = defaultdict(list)
    for i, r, day, gaps, ok in read(root, 'S19A/dswp-2014-2016-retagged-maor-2025.csv', 40):
        tag = r['Tag'][2:]
        if tag in TAGS:
            key = tag, r['REC'], r['Bout']
            group = {'091b': '090b', '134a': '133a'}.get(tag, tag)
            t = round(Decimal(r['TsTo'])*10**6)
            blocks[key].append(Row(key, group, i, int(r['Whale']), tuple(accumulate(gaps, initial=t)), ok))
    return blocks


def worksheets(root):
    sheets = may.load_s04(root)
    views = may.screen_views(sheets | may.load_s04(root, screen_only=True))
    blocks, flags = defaultdict(list), set()
    for name, sheet in sorted(sheets.items()):
        raw = sheet['rows']
        if any(r['focal'] not in (0, 1) for r in raw):
            print('no roles', name, len(raw))
            continue
        other = [r['times'] for v in views.values() if v['date']==sheet['date']
                 and v['tag']!=sheet['tag'] for r in v['wearer']]
        times = {}
        for r in raw:
            ts = sorted(r['times'])
            ticks = tuple(round(v*10**6) for v in ts)
            ok = len(ts)==r['size'] and len(ts)>=2 and all(y-x>=10000 for x, y in pairwise(ticks))
            row = Row((name,), sheet['date'], r['line'], int(r['focal']), ticks, ok)
            blocks[row.block].append(row)
            times[row] = ts
            if row.role and any(may.same_coda(ts, v) for v in other):
                flags.add(row)
        for a, b in combinations(times, 2):
            if a.role!=b.role and abs(a.start-b.start)<=10**6 and may.same_coda(times[a], times[b]):
                flags.update((a, b))
    return blocks, flags


def screen(blocks, flags=None):
    primary = flags is None
    suspect = set() if primary else set(flags)
    invalid = set()
    for rows in blocks.values():
        rows.sort(key=lambda r: (r.start, r.line))
        counts = Counter(r.start for r in rows)
        for r in rows:
            if not r.valid or counts[r.start]>1:
                invalid.add(r)
            if primary and r.line-2 in ECHO:
                suspect.add(r)
        for a, b in combinations(rows, 2):
            if a.role!=b.role and b.start-a.times[-1]<1000:
                if any(abs(x-y)<1000 for x in a.times for y in b.times):
                    suspect.update((a, b))
    return invalid | suspect, invalid


def clean_prefix(r, k, t, rows):
    times = r.times[:k]
    if len(times)<k or any(y-x<10000 for x,y in pairwise(times)):
        return False
    for v in rows:
        if v.start>t:
            break
        if v!=r and v.start==r.start:
            return False
        if v.role!=r.role and any(abs(x-y)<1000 for x in times for y in v.times if y<=t):
            return False
    return True


def features(a, b=None):
    f = (log(a[1]-a[0]), log(a[2]-a[1]))
    if b is None:
        return f
    return f+((b[0]-a[0])/(a[2]-a[0]), log(b[1]-b[0]))


class Query(NamedTuple):
    a: Row
    b: Row | None
    x: tuple
    y: tuple

    @property
    def t(self):
        return self.a.times[2]

    @property
    def key(self):
        return self.a.block+(self.a.role, self.b.role)


def collect(blocks, bad, skip=(), verbose=False):
    """bad=None uses only marks recorded by A3 for quality checks."""
    flow, own, entries, replies = Counter(), [], [], []
    for key, rows in blocks.items():
        if key[0] in skip:
            continue
        for i, a in enumerate(rows):
            flow['rows'] += 1
            if len(a.times)<3:
                flow['short'] += 1
                continue
            t = a.times[2]
            good = a not in bad if bad is not None else clean_prefix(a, 3, t, rows)
            y = tuple(min(600000, a.times[j]-t) if j<len(a.times) else 600000 for j in (3, 4))
            if good:
                own.append(Query(a, None, features(a.times), y))
            if i+1==len(rows) or not a.start<rows[i+1].start<t:
                flow['no new onset'] += 1
                continue
            b = rows[i+1]
            if b.role==a.role:
                flow['same'] += 1
                continue
            status = ('absent' if len(b.times)<2 else 'before' if b.times[1]<t else
                      'at' if b.times[1]==t else 'later')
            flow['raw', status] += 1
            if not good or (b in bad if bad is not None else
                            not clean_prefix(b, 2 if status=='before' else 1, t, rows)):
                flow['flag', status] += 1
                continue
            if bad is None and status!='before':
                continue
            q = Query(a, b, features(a.times, b.times), y)
            entries.append(q)
            if status=='before':
                assert q.x==features(tuple(v for v in a.times if v<=t),
                                     tuple(v for v in b.times if v<=t))
                replies.append(q)
    if verbose:
        print('flow', flow, 'eligible own/entry/reply', len(own), len(entries), len(replies))
    return own, entries, replies


class Fit:
    def __init__(self, examples):
        assert len(examples)>=15
        ordered = sorted(examples, key=lambda q:q.a.line)
        self.x = np.array([q.x for q in ordered])
        self.y = np.array([q.y for q in ordered])

    def predict(self, x, n):
        distance = ((self.x[:, :n]-x[:n])**2).sum(axis=1)
        nearest = self.y[np.argsort(distance, kind='stable')[:15]]
        return np.median(nearest, axis=0), (nearest<600000).mean(axis=0)


class Result(NamedTuple):
    q: Query
    movable: bool
    error: np.ndarray
    brier: np.ndarray


def evaluate(queries, train, donors, lookahead=False):
    strata, decoy, fits = defaultdict(list), {}, {}
    if not lookahead:
        for q in queries:
            strata[q.key].append(q)
        for group in strata.values():
            for i, q in enumerate(group):
                prev = group[i-1]
                gap = prev.b.gaps[0]*(q.t-q.b.start)/(prev.t-prev.b.start)
                decoy[q] = q.x[:3]+(log(gap),), len(group)>1
    out = []
    for q in queries:
        g = q.a.group
        if g not in fits:
            pool = [z for z in train if z.a.group!=g]
            all_a = [z for z in donors if z.a.group!=g]
            if min(len(pool), len(all_a))<15:
                print('abstain', g)
                continue
            fits[g] = Fit(pool), Fit(all_a)
        matched, own = fits[g]
        pred = [matched.predict(q.x, n) for n in (2, 3, 4)]
        movable = False
        if not lookahead:
            wrong, movable = decoy[q]
            pred.append(matched.predict(wrong, 4))
        pred.append(own.predict(q.x, 2))
        repeat = np.minimum(600000, np.arange(1,3)*q.a.gaps[1])
        pred.append((repeat, (repeat<600000).astype(float)))
        times, probs = map(np.array, zip(*pred))
        out.append(Result(q, movable, abs(times-q.y)/1000,
                          (probs-(np.array(q.y)<600000))**2))
    return out


def loss(rows, field='error'):
    return np.mean([getattr(r, field) for r in rows], axis=0)


def rounded(x):
    return x.round(5).tolist()


def report(label, rows, details=False):
    if not rows:
        print(label, 0)
        return
    groups = defaultdict(list)
    for r in rows:
        groups[r.q.a.group].append(r)
    by = np.array([loss(z).mean(axis=1) for z in groups.values()])
    gain = by[:,1]-by[:,2]
    omit = [(sum(gain)-v)/(len(gain)-1) for v in gain] if len(gain)>1 else []
    print(label, len(rows), len(groups), rounded(by.mean(axis=0)), 'omit',
          rounded(np.array([min(omit), max(omit)])) if omit else '-')
    if details:
        print('pooled', rounded(loss(rows).mean(axis=1)))
        print('coordinates', rounded(np.mean([loss(z) for z in groups.values()], axis=0)))
        print('Brier', rounded(np.mean([loss(z,'brier') for z in groups.values()], axis=(0,2))))
        for j in (0,1):
            print('target', j+4, 'missing, late', sum(len(r.q.a.times)<=j+3 for r in rows),
                  sum(len(r.q.a.times)>j+3 and r.q.y[j]==600000 for r in rows))
        for g, z in sorted(groups.items()):
            report(g, z)


def run(label, s19, may_data, detailed=False):
    donors, entries, train = s19
    for name, (_, all_b, qs) in [('S19A', s19), ('S04', may_data)]:
        print('panel', label, name)
        out = evaluate(qs, train, donors)
        report('primary', out, detailed)
        if not detailed:
            continue
        for r in out:
            a, b = r.q.a, r.q.b
            print('case', a.block[0], a.line, b.line, r.q.y, rounded(r.error.mean(axis=1)))
        report('movable', [r for r in out if r.movable])
        report('after A2', [r for r in out if r.q.b.start>r.q.a.times[1]])
        report('after 150', [r for r in out if r.q.b.start-r.q.a.start>150000])
        report('margin 10', [r for r in out if r.q.t-r.q.b.times[1]>=10000])
        report('both observed', [r for r in out if r.q.y[1]<600000])
        kept, until = [], {}
        for r in out:
            key = r.q.a.block
            if key not in until or r.q.a.start>until[key]:
                kept.append(r)
                until[key] = r.q.t+600000
        report('disjoint', kept)
        future = evaluate(all_b, entries, donors, True)
        report('lookahead', future, True)
        report('B2 late', [r for r in future if r.q.b.times[1]>=r.q.t])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    blocks = dominica(root)
    sheets, flags = worksheets(root)
    strict, light = screen(blocks)
    strict_may, light_may = screen(sheets, flags)
    may_main = collect(sheets, strict_may, may.DISPUTED, True)
    main = collect(blocks, strict, verbose=True)
    run('strict', main, may_main, True)
    run('prefix', collect(blocks, None, verbose=True), collect(sheets, None, may.DISPUTED, True))
    run('light', collect(blocks, light), collect(sheets, light_may, may.DISPUTED))
    for skip in [('061b',), ('119b', '090b', '091b')]:
        run('omit '+str(skip), collect(blocks, strict, skip), may_main)
    run('disputed', main, collect(sheets, strict_may))
