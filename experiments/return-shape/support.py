"""Count support without evaluating target opening contrasts."""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path
import sys

SEC = 1_000_000
SKIP = {'2014-04-16', '2015-04-01', '2016-05-12'}


@dataclass
class Call:
    line: int
    role: int
    kind: str
    gaps: tuple
    times: tuple

    @property
    def start(self):
        return self.times[0]

    @property
    def end(self):
        return self.times[-1]

    @property
    def opening(self):
        return Fraction(100*self.gaps[0], sum(self.gaps[:2]))


def labels(path):
    if sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('Check S19A version')
    days = {}
    with open('tools/encounters.csv', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            tags = [v.replace('S19A:', 'sw') for v in r['views'].split() if v.startswith('S19A:')]
            if tags and r['date'] not in SKIP:
                days[min(tags)] = r['date']
    assert len(days) == 11
    groups, bad = defaultdict(list), set()
    gap_errors, missing_fields = set(), set()
    with path.open(encoding='utf-8-sig') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r['Tag']
            if tag not in days:
                continue
            key = tag, r['REC']
            try:
                role, n = float(r['Whale']), int(r['nClicks'])
                gaps = tuple(round(SEC*float(r[f'ICI{i}'])) for i in range(1,n))
                times = tuple(accumulate(gaps, initial=round(SEC*float(r['TsTo']))))
                if any(t <= 0 for t in gaps):
                    gap_errors.add(key)
                if (not key[1].strip() or not role.is_integer() or role <= 0 or n < 1
                        or float(r['Focal']) != int(role == 1) or any(t <= 0 for t in gaps)):
                    raise ValueError
            except KeyError:
                missing_fields.add(key)
                bad.add(key)
                continue
            except (ValueError, OverflowError):
                bad.add(key)
                continue
            groups[key].append(Call(line, int(role), r['decision_tree_coda_type'].strip(), gaps, times))
    print('recordings, nonpositive gaps, missing fields', len(groups.keys() | bad),
          len(gap_errors), len(missing_fields))
    return days, groups, bad


def triples(seq, stats):
    seq = sorted(seq, key=lambda x:(x.start,x.line))
    own = [x for x in seq if x.role == 1]
    others = [x for x in seq if x.role != 1]
    starts = [x.start for x in others]
    ticks = sorted(t for x in others for t in x.times)
    def close(t):
        j = bisect_left(ticks, t-2000)
        return j < len(ticks) and ticks[j] <= t+2000
    crowded = {x.line for x in own if any(close(t) for t in x.times)}
    arms = [[], []]
    for a,b,c in zip(own, own[1:], own[2:]):
        stats['triples'] += 1
        if not (a.kind == b.kind == c.kind and b.kind.lower() not in ('','nan')
                and len(a.times) == len(b.times) == len(c.times) >= 4
                and 0 < b.start-a.end <= 10*SEC and 0 < c.start-b.end <= 10*SEC):
            continue
        stats['repeat'] += 1
        if any(x.line in crowded for x in (a,b,c)):
            continue
        stats['clean'] += 1
        inside = [x for x in others if b.start < x.start < b.end]
        if inside:
            if len(inside) != 1 or inside[0].start <= b.times[2]:
                continue
            stats['late'] += 1
            g = inside[0].gaps
            if len(g) >= 3 and all(abs(g[i]-b.gaps[i]) <= 2000 for i in range(3)):
                continue
        activity = bisect_left(starts,b.start)-bisect_left(starts,b.start-10*SEC)
        arms[bool(inside)].append(((a,b,c), activity))
    stats['exposed'] += len(arms[1])
    stats['control'] += len(arms[0])
    return arms


def match(arms, ref, stats):
    edges = []
    for (x,n),(y,m) in product(arms[1],arms[0]):
        b,d = x[1],y[1]
        delta = abs(b.start-d.start)
        ids = {v.line for v in x+y}
        if len(ids) != 6 or b.kind != d.kind or len(b.times) != len(d.times) or delta > 60*SEC:
            continue
        stats['local'] += 1
        if any(4*max(u,v)>5*min(u,v) for u,v in
               [(sum(x[i].gaps),sum(y[i].gaps)) for i in (ref,1)]):
            continue
        stats['tempo'] += 1
        u,v = [z[ref].start-z[1].end if ref==2 else z[1].start-z[ref].end for z in (x,y)]
        if max(u,v)>2*min(u,v):
            continue
        stats['pause'] += 1
        if abs(abs(x[ref].opening-b.opening)-abs(y[ref].opening-d.opening)) > 5:
            continue
        stats['shape'] += 1
        if abs(n-m) <= 2:
            edges.append((delta,b.line,d.line,ids))
    stats['edges'] += len(edges)
    used = set()
    for _,_,_,ids in sorted(edges):
        if not used.intersection(ids):
            stats['pairs'] += 1
            used.update(ids)


def main(path):
    days, groups, bad = labels(path)
    print('recordings excluded',len(bad))
    data = defaultdict(Counter)
    for (tag,rec),seq in groups.items():
        if (tag,rec) in bad:
            continue
        day = days[tag]
        arms = triples(seq,data[day,'screen'])
        match(arms,0,data[day,'forward'])
        match(arms,2,data[day,'reverse'])
    common = [d for d in days.values() if all(data[d,k]['pairs'] for k in ('forward','reverse'))]
    for group in ('screen','forward','reverse'):
        fields = ('triples repeat clean late exposed control' if group=='screen'
                  else 'local tempo pause shape edges pairs').split()
        print(group, *fields)
        for day in sorted(days.values()):
            print(day, *(data[day,group][f] for f in fields))
        print('all', *(sum(data[d,group][f] for d in days.values()) for f in fields))
    counts = [sum(data[d,k]['pairs'] for d in common) for k in ('forward','reverse')]
    print('common dates and pairs',len(common),*counts)
    print('eligible for scoring',len(common)>=4 and min(counts)>=30)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
