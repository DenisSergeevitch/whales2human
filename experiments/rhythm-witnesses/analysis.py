"""Count simultaneous Gulf matches with distinct blocks, locations and instruments."""
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from math import asin, cos, log, radians, sin, sqrt
from pathlib import Path
from statistics import fmean, median

import numpy as np


def read(file, digest):
    raw = Path('experiments', file).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(file)
    return list(csv.DictReader(raw.decode().splitlines()))


@dataclass(frozen=True)
class Call:
    name: str
    dep: str
    date: str
    block: str
    g: tuple
    grade: str
    pace: int


def load():
    sites = read('deep-gulf/positions-corrected.csv',
                 '8c059b32e665652c257a89e3b9dfcef243b951156be9da814fec62dfb925cd5c')
    refs = read('coda-new-places/surer-gulf.csv',
                '76a1a6a14465be70a26b60fa93908442e9b3f26666273d95dc28928dfb3101ba')
    looks = read('coda-new-places/looks.csv',
                 'a7bb794998c1963b7e33b900b39714ec773b285513a6ff9c5116c1c6dcbcb111')
    rows = read('coda-catalogue/codas-gulf.csv',
                'd2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d')
    rows += read('coda-catalogue/left-out-gulf.csv',
                 '525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41')
    via, roster, dropped = {}, [], Counter()

    def root(d):
        while via.setdefault(d, d) != d:
            d = via[d]
        return d

    for r in rows:
        n, rec = int(r['nClicks']), r['recording'][:8]
        day = r['utc'][:10] or rec
        if r['recorder'] == 'dep04_s9' and rec >= '20200402':
            dropped['repeat'] += 1
            continue
        if r['grade'] not in ('clear', 'likely', 'doubtful', 'piece of a row') or not 5 <= n <= 10:
            dropped['grade or click count'] += 1
            continue
        g = tuple(Decimal(r[f'ICI{i}']) for i in range(1, n))
        if min(g) <= 0:
            dropped['gap'] += 1
            continue
        k = bisect_right([70, 100, 140], 1000*median(g))
        a, b = root(day.replace('-', '')), root(rec)
        via[max(a,b)] = min(a,b)
        roster.append((r['coda'], r['recorder'], day, tuple(map(float,g)), r['grade'], k))
    data = [Call(key, dep, day, root(day.replace('-', '')), g, grade, k)
            for key, dep, day, g, grade, k in roster]
    assert len({t.name for t in data}) == len(data)
    print('Records', len(data), 'excluded', dict(dropped), 'blocks', len({t.block for t in data}))
    print('Day joins', {d:root(d) for d in sorted(via) if d!=root(d)})
    return (data, {r['deployment']:r for r in sites},
            {r['coda']:int(r['other_dates']) for r in refs},
            {r['coda']:r['word'] for r in looks if r['look']=='3'})


def distance(a, b):
    lat, lat2 = (radians(float(x['latitude'])) for x in (a, b))
    dl = radians(float(a['longitude'])-float(b['longitude']))
    h = sin((lat-lat2)/2)**2+cos(lat)*cos(lat2)*sin(dl/2)**2
    return 2*6371*asin(sqrt(h))


def links(sites):
    far = {(i,j) for i in sites for j in sites if distance(sites[i], sites[j]) >= 25}
    hard = {(i,j) for i,j in far if sites[i]['instrument'] != sites[j]['instrument']}
    named = {(i,j) for i,j in hard if i.split('_')[1] != j.split('_')[1]}
    return far, hard, named


def find(candidates, ok, chosen):
    """Search actual rows. A deployment and block need only one representative."""
    if len(chosen) == 4:
        return chosen[1:]
    for k, y in enumerate(candidates):
        if all(x.block != y.block and (x.dep, y.dep) in ok for x in chosen):
            yes = find(candidates[k+1:], ok, chosen+[y])
            if yes:
                return yes
    return []


def hall(candidates, ok, target):
    """Alternative count using Hall's criterion on three sets of available dates."""
    days = defaultdict(set)
    for y in candidates:
        if (target.dep,y.dep) in ok and target.block != y.block:
            days[y.dep].add(y.block)
    for triple in combinations(days, 3):
        if not all(ij in ok for ij in combinations(triple, 2)):
            continue
        a, b, c = (days[i] for i in triple)
        if min(len(a|b), len(a|c), len(b|c)) >= 2 and len(a|b|c) >= 3:
            return True
    return False


def test():
    a,b,c,d,e = [Call(str(i), dep, '', day, (), '', 0)
                 for i,(dep,day) in enumerate(zip('abcdd','01123'))]
    pairs = {(u,v) for u in 'abcd' for v in 'abcd' if u!=v}
    for q,expect in [([b,c,d,e],False), ([b,c,d,e,Call('5','b','','2',(),'',0)],True)]:
        assert bool(find(q,pairs,[a])) == hall(q,pairs,a) == expect


def donors(rows):
    for n in sorted({len(t.g) for t in rows}):
        clear = [t for t in rows if t.grade=='clear' and len(t.g)==n]
        bank = np.log([t.g for t in clear])
        for t in rows:
            if len(t.g) != n:
                continue
            rms = np.sqrt(((bank-np.log(t.g))**2).mean(axis=1))
            chosen = [clear[i] for i in np.flatnonzero(rms<.06)]
            check = [y for y in clear if sum(log(u/v)**2 for u,v in zip(y.g,t.g)) < n*.06**2]
            assert chosen == check
            yield t, chosen


def classify(data, refs, sites):
    far, hard, named = links(sites)
    count, fate, failures = {}, {}, Counter()
    examples = Counter()
    for t, close in donors(data):
        raw = len({y.date for y in close}-{t.date})
        if t.grade in ('likely','doubtful') and raw>=3:
            count[t.name] = raw
        one = {(y.dep, y.block):y for y in close if y.block != t.block}
        oth = list(one.values())
        blocks = len({r.block for r in oth})>=3
        assert not blocks or raw>=3
        f, h, s = [find(oth, ok, [t]) for ok in [far, hard, named]]
        assert bool(h) == hall(close,hard,t)
        state = (raw>=3, blocks, bool(f), bool(h), bool(s))
        assert sorted(state,reverse=True)==list(state)
        fate[t] = state
        if t.name in refs:
            if examples[bool(h)] < 2:
                print('Originally supported', t.name, 'new support', bool(h),
                      'witness IDs', *(r.name for r in h),
                      'eligible other blocks', len({y.block for y in oth}),
                      'far deployments', len({y.dep for y in oth if (t.dep,y.dep) in far}))
                examples[bool(h)] += 1
            # Deleting a block outside this triple cannot kill it.
            for y in h:
                reduced = [r for r in oth if r.block!=y.block]
                kept = bool(find(reduced, hard, [t]))
                assert kept == hall(reduced,hard,t)
                if not kept:
                    failures[y.block] += 1
    assert count == refs and len(count)==565
    return fate, failures


def report(fate, failures, looks):
    unsure = [t for t in fate if t.grade in ('likely','doubtful')]
    orig = [t for t in unsure if fate[t][0]]
    pieces = [t for t in fate if t.grade=='piece of a row']
    print('Group, total, original, blocks, distance, +instrument, +name')
    groups = {k:[t for t in fate if t.grade==k] for k in sorted({t.grade for t in fate})}
    groups.update(unsure=unsure)
    groups.update({f'{n} clicks among 565':[t for t in orig if len(t.g)==n-1] for n in range(5,11)})
    for name, rows in groups.items():
        print(name, len(rows), *(sum(fate[t][i] for t in rows) for i in range(5)))
    assert [(len(g),sum(fate[t][0] for t in g)) for g in [groups['clear'],unsure,pieces]] == [
        (2740,1097), (2242,565), (460,40)]
    assert len(looks)==72 and set(looks) <= {t.name for t in unsure}
    print('Original, new, picture judgement')
    print(sorted(Counter((fate[t][0],fate[t][3],looks[t.name]) for t in unsure if t.name in looks).items()))
    for i in [0,3]:
        by = defaultdict(list)
        for t in pieces:
            by[len(t.g),t.pace].append(fate[t][i])
        common = [t for t in unsure if (len(t.g),t.pace) in by]
        print('Common support original' if i==0 else 'Common support new', len(common),
              'unsure', round(fmean(fate[t][i] for t in common),6),
              'weighted pieces',round(fmean(fmean(by[len(t.g),t.pace]) for t in common),6))

    def survive(rows):
        return sum(fate[t][3] for t in rows)

    blocks = {t.block for t in fate}
    eligible = {t.block for t in orig}
    out = []
    print('Target blocks', len(eligible), 'equal weight', round(fmean(
        fmean(fate[t][3] for t in orig if t.block==b) for b in sorted(eligible)),6))
    for d in sorted(blocks):
        keep = [t for t in orig if t.block != d]
        k = survive(keep)-failures[d]
        out.append((k/len(keep), d, k, len(keep), failures[d]))
    print('Drop block: fraction, day, retained, eligible, dependent survivors lost')
    print('Min',min(out),'max',max(out))
    print('Full',survive(orig),len(orig),survive(orig)/len(orig))
    print('Half retained?',min(out)[0]>=.5 and 2*survive(orig)>=len(orig))


if __name__=='__main__':
    test()
    data, sites, refs, looks = load()
    report(*classify(data, refs, sites), looks)
