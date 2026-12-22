"""Rank matched intervals of a single annotated wearer, in half-second bins."""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, product
from math import log1p
from pathlib import Path
from statistics import mean
import sys

import xlrd

S = 10**9
H = S//2
CUT = '2015-04-01'


def ns(x):
    return round(Decimal(str(x))*S)


@dataclass
class Call:
    tag: str
    rec: str
    line: int
    b: bool
    times: list
    gaps: list
    bad: bool


def inputs(root, panel, mode):
    data = defaultdict(list)

    def verify(path, pin):
        assert sha256(path.read_bytes()).hexdigest() == pin, path
        return path

    if panel != 'may':
        p = verify(root/'retagged/codas.csv',
                   '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
        with p.open(encoding='utf-8-sig') as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                stamp = r['Date'].replace('מרץ', '03').replace('מאי', '05')
                d = datetime.strptime(stamp, '%d-%m-%Y').date().isoformat()
                if (d < CUT) != (panel == 'early'):
                    continue
                n = int(r['nClicks'])
                gaps = [ns(r[f'ICI{j}']) for j in range(1, min(n, 41))]
                ok = 2 <= n <= 41 and min(gaps)>0 and r['Focal'] in ('1.0', '0.0')
                t = list(accumulate(gaps, initial=ns(r['TsTo'])))
                data[d].append(Call(r['Tag'], r['REC'], i, r['Focal']=='1.0', t, gaps, not ok))
    else:
        pins = Path(__file__).with_name('inputs.sha256')
        for line in pins.read_text().splitlines():
            h, name = line.split()
            if not name.startswith('S04/'):
                continue
            p = verify(root/name, h)
            sheet = xlrd.open_workbook(p).sheet_by_index(0)
            if set(sheet.col_values(1)[1:]) != {0, 1}:
                print('skip roles', p.stem, sheet.nrows-1)
                continue
            d = '2018-05-20' if p.stem.startswith('sw140') else '2018-05-23'
            for i in range(1, sheet.nrows):
                r = sheet.row_values(i)
                t = [ns(x) for x in r[4:] if x != '']
                g = [y-x for x, y in zip(t, t[1:])]
                data[d].append(Call(p.stem[:6], p.stem, i+1, r[1]==1, t, g,
                                    not g or min(g)<=0))
    if mode != 'raw' and panel == 'early':
        f = verify(root/'S01/sperm-whale-dialogues.csv',
                   '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
        with f.open(encoding='utf-8-sig') as source:
            times = [(ns(r['TsTo']), r['REC']) for r in csv.DictReader(source)
                     if r['REC'].startswith('sw061b')]
        n = Counter()
        for x in data['2015-03-02']:
            if x.rec == 'sw061b00':
                x.rec, = {rec for t, rec in times if abs(t-x.times[0])<=S//10000}
                n[x.rec] += 1
        print('sections', dict(n))
    if mode == 'local':
        for rows in data.values():
            last, index = {}, Counter()
            for x in sorted(rows, key=lambda a:a.times[0]):
                rec = x.rec
                if rec in last and x.times[0]-last[rec]>30*S:
                    index[rec] += 1
                last[rec] = x.times[0]
                x.rec = rec+'-'+str(index[rec])
    return data


def prepare(rows, may):
    counts = Counter()
    tags = Counter(x.tag for x in rows if x.b)
    top = min(tags, key=lambda k: (-tags[k], k))
    for x, y in combinations(rows, 2):
        if (x.tag != y.tag and (x.b or y.b) and x.gaps and len(x.gaps)==len(y.gaps)
                and max(abs(a-b) for a,b in zip(x.gaps, y.gaps)) <= S//500):
            x.bad = y.bad = True
            counts['tag_pairs'] += 1
    recs = defaultdict(list)
    for x in rows:
        counts['input'] += 1
        if not may and x.tag != top:
            counts['other_view'] += 1
        elif x.rec.split('-')[0] in ('sw140b_Coda_27', 'sw143a_Coda_8'):
            counts['disputed_sheet'] += 1
        else:
            recs[x.rec].append(x)
    for calls in recs.values():
        calls.sort(key=lambda x: (x.times[0], x.line))
        for x, y in combinations(calls, 2):
            if x.b != y.b and any(abs(a-b)<=S//500 for a,b in product(x.times, y.times)):
                x.bad = y.bad = True
                counts['cross_pairs'] += 1
        for x in calls:
            counts['B' if x.b else 'A'] += 1
            if x.bad:
                counts['bad_B' if x.b else 'bad_A'] += 1
    return recs, counts


def bins(rows, c):
    own = [a for a in rows if a.b]
    clicks = [u for x in own for u in x.times]
    marks = [(a.times[1]+S//10, a.bad) for a in rows if not a.b and len(a.times)>=2]
    slots = defaultdict(list)
    c['no_previous'] += bool(own)
    c['last_without_next'] += len(own)>1
    for p, q, z in zip(own, own[1:], own[2:]):
        if p.bad or q.bad or z.bad:
            c['bad_triple'] += 1
            continue
        start = q.times[0]
        gap = z.times[0]-start
        c['short' if gap<=H else 'beyond' if gap>10*S else 'in_range'] += 1
        for k in range(1, 20):
            now = start+k*H
            if gap <= k*H:
                break
            hit = gap <= (k+1)*H
            if any(bad and now-2*S<u<=now for u, bad in marks):
                c['bad_release'] += 1
                c['blocked_hit'] += hit
                continue
            due = abs(start-p.times[0]-k*H-H//2) <= H
            busy = any(now-H//2<t<=now for t in clicks)
            def recent(end, width):
                return any(not bad and end-width<t<=end for t, bad in marks)
            ctx = recent(now, 2*S)
            d = (due, busy, ctx)
            base = (2 if due else 1)*(.5 if busy else 1)*(1.5 if ctx else 1)
            w = [base]+[base*(1.5 if recent(now+j*H, H) else 1) for j in (0,-1,1)]
            slots[k].append((q.line, z.line, hit, d, w))
            c['ticks'] += 1
    return slots


def score(data):
    for day, rows in sorted(data.items()):
        recs, c = prepare(rows, day.startswith('2018'))
        out = []
        for rec, calls in sorted(recs.items()):
            for k, group in sorted(bins(calls, c).items()):
                for i, j, hit, d, w in group:
                    if not hit:
                        continue
                    losses, strict = [], []
                    wins = harms = 0
                    for a, b, other, flags, v in group:
                        if other:
                            continue
                        loss = [log1p(y/x) for x,y in zip(w,v)]
                        losses.append(loss)
                        wins += loss[0]>loss[1]
                        harms += loss[0]<loss[1]
                        if d==flags:
                            strict.append(loss)
                        print('pair', day, rec, k, i, j, a, b, int(d==flags), *w, *v)
                    if not losses:
                        c['unmatched'] += 1
                        continue
                    c.update(pairs=len(losses), wins=wins, harms=harms)
                    avg = list(map(mean, zip(*losses)))
                    same = mean(x-y for x,y,*_ in strict) if strict else None
                    out.append((day, rec, bool(wins+harms), avg, same))
                    print('hit', day, rec, k, i, j, len(losses), wins, harms, *avg, same)
        print('flow', day, len(recs), dict(c))
        if out:
            print('date', day, *summary(out))
            yield from out


def summary(group):
    vals = [r[3] for r in group]
    tight = [r[4] for r in group if r[4] is not None]
    return (len(group), sum(r[2] for r in group), *map(mean, zip(*vals)), len(tight),
            mean(tight) if tight else None)


def aggregate(rows, label):
    dates = defaultdict(list)
    for r in rows:
        dates[r[0]].append(r)
    if not dates:
        print(label, 'empty')
        return
    table = [summary(g) for g in dates.values()]
    base, cue, older, future = map(mean, zip(*(r[2:6] for r in table)))
    tight = [r[-1] for r in table if r[-1] is not None]
    delta = [r[2]-r[3] for r in table]
    extreme = sum(sum(i*j for i,j in zip(s, delta))>=sum(delta)
                  for s in product((1,-1), repeat=len(table)))
    print(label, len(dates), len(rows), sum(t[1] for t in table), sum(t[1]>0 for t in table),
          base, cue, base-cue, base-older, base-future, sum(t[6] for t in table),
          mean(tight) if tight else None, extreme, 2**len(table))


if __name__ == '__main__':
    root, panel, mode = sys.argv[1:]
    assert mode in ('raw', 'sections', 'local')
    assert panel in ('early', 'later', 'may')
    rows = list(score(inputs(Path(root), panel, mode)))
    aggregate(rows, 'all')
    for day in sorted({r[0] for r in rows}):
        aggregate([r for r in rows if r[0]!=day], 'omit '+day)
    if rows:
        n = Counter(r[1] for r in rows)
        top = min(n, key=lambda v: (-n[v], v))
        aggregate([r for r in rows if r[1]!=top], 'drop '+top)
