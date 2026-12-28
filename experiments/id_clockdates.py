"""Reconstruct the clock transfer tag roster without running any matcher."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import math
import re
import sys

PIN = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
OLD = "pm13_061 sw02_238 sw02_239 sw02_240 sw03_165 sw03_197 sw03_206 sw03_249 sw03_253 sw14_119"


def calendar_day(tag):
    m = re.fullmatch(r'(?:pm|sw)([0-9]{2})_([0-9]{3})[a-z]', tag)
    if not m:
        return None
    year = 2000 + int(m[1])
    d = date(year, 1, 1) + timedelta(days=int(m[2])-1)
    return d if d.year == year else None


def read(path):
    with path.open('rb') as f:
        if sha256(f.read()).hexdigest() != PIN:
            raise ValueError('Check clall.txt version')
    stamps = defaultdict(set)
    with path.open(newline='') as f:
        rows = csv.reader(f, delimiter=' ', skipinitialspace=True)
        assert next(rows) == ['sss', 'tag', 'z']
        for n, (_, text, tag, _) in enumerate(rows, 1):
            t = float(text)
            assert math.isfinite(t)
            stamps[tag].add(t)
    return n, stamps


def output(suffix, header, rows):
    with Path(__file__).with_name('id-clockdates'+suffix+'.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def main(root):
    n, stamps = read(root / 'clall.txt')
    masked = {calendar_day(code+'a') + timedelta(days=k)
              for code in OLD.split() for k in (-1, 0, 1)}
    valid = {tag: calendar_day(tag) for tag in stamps if calendar_day(tag)}
    pool = defaultdict(list)
    for tag, d in valid.items():
        if d not in masked and len(stamps[tag]) >= 3000:
            pool[d].append(tag)
    kept = []
    for d in sorted(pool):
        if not kept or (d-kept[-1]).days > 1:
            kept.append(d)
    ordered = sorted((min(pool[d]) for d in kept), key=lambda t: sha256(t.encode('ascii')).digest())
    pairs = [(i, a, b) for i, (a, b) in enumerate(zip(ordered[::2], ordered[1::2]))]
    used = set(ordered[:2*len(pairs)])
    output('-pairs', ('pair', 'x', 'y'), pairs)
    print('excluded syntax/date', sorted(set(stamps)-valid.keys()))
    print('leftover', sorted(set(ordered)-used))
    print('named faults in pairs', sorted(used & set('sw19_243a sw19_241a sw16_134a sw16_134ad sw15_078c sw15_091a'.split())))
    sizes = dict(rows=n, tags=len(stamps), repeated=n-sum(map(len, stamps.values())),
                 valid=len(valid), masked=sum(d in masked for d in valid.values()),
                 short_after_mask=sum(d not in masked and len(stamps[t]) < 3000 for t,d in valid.items()),
                 eligible=sum(map(len, pool.values())), dates=len(pool),
                 multi=sum(len(g)>1 for g in pool.values()),
                 cross_prefix=sum(len({t[:2] for t in g})>1 for g in pool.values()),
                 retained=len(ordered), pairs=len(pairs), used_dates=len({valid[t] for t in used}),
                 used_masked=sum(valid[t] in masked for t in used),
                 used_adjacent=sum(abs((valid[a]-valid[b]).days)==1 for a,b in combinations(used,2)))
    output('', sizes.keys(), [sizes.values()])
    counts = Counter()
    best = {}
    for a,b in combinations(sorted(stamps), 2):
        x,y = stamps[a], stamps[b]
        shared = len(x.intersection(y))
        for group in ('all', 'used' if {a,b} <= used else 'other'):
            counts[group, 'total'] += 1
            counts[group, 'identical'] += shared == len(x) == len(y)
            stat = shared/min(len(x), len(y)), a, b, shared, min(len(x), len(y))
            best[group] = max(best.get(group, stat), stat)
            if (a,b) == ('sw19_241a','sw19_243a'):
                best['flagged'] = stat
    output('-overlap', ('scope','comparisons','identical','tag1','tag2','shared','smaller','fraction'),
           [(g, counts[g,'total'], counts[g,'identical'], a,b,c,m,f'{p:.6f}')
            for g,(p,a,b,c,m) in best.items() if g != 'flagged'] +
           [('flagged',1,int(stamps['sw19_241a']==stamps['sw19_243a']),
             *best['flagged'][1:], f"{best['flagged'][0]:.6f}")])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
