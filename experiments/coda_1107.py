"""T-1107. Fixed-margin pilot of strict nesting in the S01 catalogue."""
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random
from statistics import median
import csv
import sys


def read(p):
    if sha256(p.read_bytes()).hexdigest() != '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
        raise ValueError('Unexpected S01 file')
    with p.open(encoding='utf-8-sig',newline='') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            if not 1<=int(r['codaNUM2018'])<=4930:
                continue
            day = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
            kind = r['CodaType'].strip()
            if not (2005<=day.year<=2012 and r['Unit'] and r['Clan'] and kind and 'NOISE' not in kind):
                continue
            g = tuple(int((Decimal(r[f'ICI{i}'] or '0')*10**6).to_integral_value(
                rounding=ROUND_HALF_UP)) for i in range(1,int(r['nClicks'])))
            if g and min(g)>0:
                yield day,r['Clan'],r['Unit'],line,kind,g


def seasons(rows,variant):
    cells = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    seen = defaultdict(list)
    for day,clan,unit,line,label,gaps in rows:
        pool = seen[day,len(gaps)]
        if variant=='screen' and any(max(abs(x-y) for x,y in zip(gaps,h))<2000 for h in pool):
            continue
        pool.append(gaps)
        cells[clan,day.year][unit][day.isoformat()].append((line,label))
    print(variant,'retained',sum(map(len,seen.values())))
    for (clan,year),units in sorted(cells.items()):
        once = {u:v for u,v in units.items() if len(v)>=2}
        if len(once)<2:
            continue
        yield clan,year,'calls',once
        yield clan,year,'dates',once
        deep = {u:v for u,v in once.items() if len(v)>=4}
        all_days = sorted({d for v in deep.values() for d in v})
        left = set(all_days[::2])
        both = {u:v for u,v in deep.items() if min(len(v.keys()&left),len(v.keys()-left))>=2}
        for i,name in enumerate(('odd','even')):
            allowed = set(all_days[i::2])
            yield clan,year,name,{u:{d:t for d,t in v.items() if d in allowed} for u,v in both.items()}


def select(panel,units,draw):
    groups = {}
    for u,by_date in sorted(units.items()):
        def rank(kind,key):
            return sha256(f'40|{draw}|{kind}|{u}|{key}'.encode()).digest(),key

        if panel=='calls':
            pools = [[record for day in by_date.values() for record in day]]
        else:
            selected = sorted(by_date,key=lambda d:rank('date',d))[:2]
            pools = [by_date[d] for d in selected]
        groups[u] = [sorted(pool,key=lambda t:rank('row',t[0])) for pool in pools]
    depth = min(len(pool) for pools in groups.values() for pool in pools)
    sets = [{label for pool in pools for _,label in pool[:depth]} for pools in groups.values()]
    return depth,sets


@cache
def conditional(rows,cols):
    # Each column is labelled. Equal residual capacities permit relabelling
    # for counting, but each choice of row indices remains a distinct branch.
    n = len(rows)

    @cache
    def count(j,rem):
        if j==len(cols):
            return int(not any(rem))
        total = 0
        for chosen in feasible(j,rem):
            nxt = tuple(sorted((v-(i in chosen) for i,v in enumerate(rem)),reverse=True))
            total += count(j+1,nxt)
        return total

    def feasible(j,rem):
        m = len(cols)-j
        forced = rem.count(m)
        if forced<=cols[j]:
            for part in combinations(range(forced,n-rem.count(0)),cols[j]-forced):
                yield tuple(range(forced))+part

    @cache
    def moves(j,rem):
        ends,steps = [],[]
        size = 0
        for chosen in feasible(j,rem):
            after = tuple(v-(i in chosen) for i,v in enumerate(rem))
            order = tuple(sorted(range(n),key=lambda i:-after[i]))
            nxt = tuple(after[i] for i in order)
            ways = count(j+1,nxt)
            if ways:
                size += ways
                ends.append(size)
                steps.append((chosen,order,nxt))
        assert size==count(j,rem)
        return ends,steps

    def value(rank):
        masks = [0]*n
        labels = tuple(range(n))
        rem = rows
        for j,k in enumerate(cols):
            ends,steps = moves(j,rem)
            choice = bisect_right(ends,rank)
            if choice:
                rank -= ends[choice-1]
            chosen,order,rem = steps[choice]
            assert len(chosen)==k
            for i in chosen:
                masks[labels[i]] |= 1<<j
            labels = tuple(labels[i] for i in order)
        assert rank==0 and tuple(x.bit_count() for x in masks)==rows
        return sum((masks[a]&masks[b])==masks[b] for a,b in comparable)

    comparable = [(a,b) for a,b in combinations(range(n),2) if rows[a]>rows[b]]
    total = count(0,rows)
    assert total>0
    gen = Random(1107)
    indices = range(total) if total<=2000 else [gen.randrange(total) for _ in range(999)]
    scores = [value(i) for i in indices]
    count.cache_clear()
    moves.cache_clear()
    return total,min(scores),median(scores),max(scores)


def measure(sets):
    sizes = tuple(sorted(map(len,sets),reverse=True))
    freq = Counter(s for group in sets for s in group)
    cols = tuple(sorted(freq.values(),reverse=True))
    comparable = [(a,b) for a,b in combinations(sets,2) if len(a)!=len(b)]
    n = len(comparable)
    hits = sum(a<b or b<a for a,b in comparable)
    total,lo,mid,hi = conditional(sizes,cols)
    if not n:
        state = 'empty'
    elif total==1:
        state = 'unique'
    elif lo==hi:
        state = 'constant' if total<=2000 else 'sample-flat'
    else:
        state = 'variable'
    gain = (hits-mid)/n if state=='variable' else 0.
    return sizes,cols,total,state,hits,n,lo,mid,hi,gain


def audit_flat(rows,cols,total):
    # Additional exact diagnostic only. No change to the original gate.
    if min(rows)>sum(k>=2 for k in cols):
        return 0  # Every row needs at least one private type.
    if len(rows)!=3:
        return None
    t,q,s = (cols.count(k) for k in (3,2,1))
    def ways(a,b,c):
        return comb(a+b+c,a)*comb(b+c,b)
    nonzero = count = 0
    for i in range(q+1):
        for j in range(q-i+1):
            # x[k] doubleton types omit unit k. y[k] occur only there.
            x = i,j,q-i-j
            y = tuple(v-t-q+n for v,n in zip(rows,x))
            if min(y)<0:
                continue
            assert sum(y)==s
            w = ways(*x)*ways(*y)
            count += w
            if any(rows[a]>rows[b]==t+x[3-a-b] for a,b in combinations(range(3),2)):
                nonzero += w
    assert count==total
    return nonzero


def panel_summary(key,panel,units):
    print('units',key,*sorted(units))
    if len(units)<2:
        print('summary',key,'missing')
        return
    depths,denoms,gains,sizes = [],[],[],[]
    states = Counter()
    for draw in range(1,64):
        depth,picked = select(panel,units,draw)
        r,c,total,state,hits,n,lo,mid,hi,gain = measure(picked)
        if state=='sample-flat':
            print('flat audit',key,draw,'matrices with a nested pair',audit_flat(r,c,total),'of',total)
        depths.append(depth)
        denoms.append(n)
        sizes.append(total)
        gains.append(gain)
        states[state] += 1
        if '--draws' in sys.argv:
            print('draw',key,draw,depth,','.join(map(str,r)),','.join(map(str,c)),total,state,
                  hits,n,f'{lo:g}',f'{mid:g}',f'{hi:g}',f'{gain:.9f}')
    print('gain signs',key,'positive zero negative',sum(g>0 for g in gains),
          gains.count(0),sum(g<0 for g in gains))
    outcome = ('unresolved' if states['variable']<32 else
               'positive' if median(gains)>0 else 'nonpositive')
    print('summary',key,'depth',min(depths),median(depths),max(depths),'pairs',min(denoms),max(denoms),
          'null size',min(sizes),max(sizes),'states',sorted(states.items()),
          'gains',*(f'{v:.8f}' for v in (min(gains),median(gains),max(gains))),outcome,flush=True)


if __name__=='__main__':
    records = list(read(Path(sys.argv[1])))
    print('eligible before copies',len(records))
    for variant in ('screen','all'):
        for clan,year,panel,units in seasons(records,variant):
            panel_summary(f'{variant}-{clan}-{year}-{panel}',panel,units)
