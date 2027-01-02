"""At k+1, does a wide interval at k still distinguish near endings?"""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import fmean, median

import numpy as np

HASH = {
    'calls-1': '654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f',
    'calls-2': 'ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5',
    'others-1': '2262ffea53743e91d2f2679f44dc907d6ad8bf7095e7abbd5f4cba57bd43746d',
    'others-2': '68fa6fe6783bfa88357105e28e980c95870a367abb2fe6f11377883d5dec932c',
    'made-gulf': '31b591a46ee07880b7e423528eb33d1f1c2edfa4c41d7b18326b92ca9c0b8d12',
}


def read(name):
    raw = Path('experiments', 'own-clicks', name+'.csv').read_bytes()
    if sha256(raw).hexdigest() != HASH[name]:
        raise ValueError(name)
    return list(csv.DictReader(raw.decode().splitlines()))


@dataclass
class Row:
    key: int
    g: tuple
    p: float
    cell: tuple
    group: int
    clock: int | None


def prepare(key, text, cell=(), group=1, clock=None):
    values = [10*Decimal(v) for v in text.split()]
    g = tuple(map(int, values))
    assert list(g) == values
    if len(g)<8 or min(g[:8])<150 or max(g[:2])>2300:
        return
    start = 1+int(g[0]<g[1]) if max(g[:2])>=1000 else 0
    p = median(g[start:start+6])
    if 300<=p<=600:
        return Row(key, g, p, cell, group, clock)


def roster(sea, second=False):
    rows = [(i,r) for i,r in enumerate(read('calls-1')+read('calls-2'),1) if r['sea']==sea]
    links = {}
    if second:
        other = read('others-1')+read('others-2')
        links = {(r['file'],r['start']):r['second_gaps_ms'] for r in other}
        assert len(links)==len(other)
    assert len({(r['file'],r['start']) for i,r in rows})==len(rows)
    parent, seen = {}, {}

    def root(k):
        while parent.setdefault(k,k)!=k:
            k = parent[k]
        return k

    for i,r in rows:
        for key in [('date',r['utc'][:10]),('encounter',r['encounter'])]:
            a,b = root(i),root(seen.setdefault(key,i))
            parent[max(a,b)] = min(a,b)
    safe = {}
    for i,r in rows:
        assert not ('_s9' in r['deployment'] and r['file'][:8]>='20200402')
        d = datetime.fromisoformat(r['utc'])
        clock = d.hour*3600+d.minute*60+d.second
        cell = (r['deployment'],r['encounter'],r['utc'][:10])
        text = links[r['file'],r['start']] if second else r['gaps_ms']
        row = prepare(i,text,cell,root(i),clock)
        if row:
            safe[i] = row
    print(sea, 'second' if second else 'first', len(rows), 'opening exclusions', len(rows)-len(safe))
    return safe


def controls(planted):
    eligible = {}
    for i,r in enumerate(read('made-gulf'),1):
        if r['order']!='lot' or (not planted and (r['found']!='1' or float(r['level'])<22)):
            continue
        row = prepare(i,r['gaps_true_ms'] if planted else r['gaps_ms'])
        if row:
            eligible[i] = row
    return eligible


def pairs(rows, start, reverse):
    by_stage = defaultdict(lambda:([],[]))
    for row in rows.values():
        g = row.g
        for j in range(7,len(g)-1):
            alarm = g[j]>=1000
            if j+2>=start and g[j+1]<1000:
                info = row.p, sum(g[:j]), g[j-1], median(g[j-4:j-1]), g[j+1]
                by_stage[j+2,row.cell][alarm].append((row,info))
            if alarm:
                break
    locked, picks = set(), []
    sign = -1 if reverse else 1
    for (k,_),(peers,events) in sorted(by_stage.items()):
        pool = []
        for x,tx in events:
            if x.key in locked:
                continue
            for y,ty in peers:
                if y.key in locked or (x.clock is not None and abs(x.clock-y.clock)<2):
                    continue
                p,t,l,m,q = [abs(a-b) for a,b in zip(tx,ty)]
                if t<=1000 and max(p,l,m,q)<=100:
                    pool.append((t+4*(p+l+m+q),sign*x.key,sign*y.key))
        for _,i,h in sorted(pool):
            a,b = sign*i,sign*h
            if a not in locked and b not in locked:
                picks.append((k,a,b))
                locked.update([a,b])
    return sorted(picks)


def check(rows,start):
    # Search from each row's first crossing, scanning every possible control.
    # Reconstruct previous intervals from click times in one-based positions.
    prim = defaultdict(list)
    t = {}
    for r in rows.values():
        clock = {1:0}
        for i,interval in enumerate(r.g,2):
            clock[i] = clock[i-1]+interval
        prim[r.cell].append(r)
        t[r.key] = clock

    def features(r,k):
        a = t[r.key]
        offset = max(range(2,4),key=lambda j:a[j]-a[j-1])
        stop = offset if a[offset]-a[offset-1]>=1000 else 1
        h = sorted(a[j]-a[j-1] for j in range(stop+1,stop+7))
        w = sorted(a[j]-a[j-1] for j in range(k-4,k-1))
        return ((h[2]+h[3])/2, a[k-1]-a[k-2], w[1], a[k+1]-a[k])

    links = {}
    for r in rows.values():
        x = t[r.key]
        k = next((j for j in range(9,len(x)+1) if x[j]-x[j-1]>=1000),None)
        if k is None or k<start or k+1 not in x or x[k+1]-x[k]>=1000:
            continue
        z = features(r,k)
        for other in prim[r.cell]:
            y = t[other.key]
            if k+1 not in y or any(y[j]-y[j-1]>=1000 for j in range(9,k+2)):
                continue
            if r.clock is not None and abs(r.clock-other.clock)<=1:
                continue
            d = abs(x[k-1]-y[k-1])
            w = [abs(p-q) for p,q in zip(z,features(other,k))]
            if d<=1000 and all(v<=100 for v in w):
                links[k,r.key,other.key] = d+4*sum(w)
    selected = []
    while links:
        k,i,j = min(links, key=lambda q:(q[0],links[q],q[1],q[2]))
        selected.append((k,i,j))
        links = {q:v for q,v in links.items() if {i,j}.isdisjoint(q[1:])}
    return sorted(selected), t


def panel(label, rows, start=9, reverse=False, verify=False):
    chosen = pairs(rows,start,reverse)
    if verify:
        alt,t = check(rows,start)
        assert chosen == alt
    print(label, 'eligible rows, pairs', len(rows),len(chosen))
    margins = defaultdict(lambda:np.zeros((2,3),dtype=int))
    discordance = Counter()
    examples = set()
    for k,i,j in chosen:
        group = rows[i].group
        assert group == rows[j].group
        a,b = (len(rows[key].g)-k for key in [i,j])
        if verify:
            for tail,key in [(a,i),(b,j)]:
                assert tail == sum(x>t[key][k+1] for x in t[key].values())
        assert min(a,b)>=0
        margins[group][0,min(2,a)] += 1
        margins[group][1,min(2,b)] += 1
        event = (a<=1,b<=1)
        discordance[event] += 1
        if verify and event not in examples:
            print('Example k, IDs, gaps ending at k and k+1 (tenths ms), remaining',k,i,j,
                  rows[i].g[k-2:k],rows[j].g[k-2:k],a,b)
            examples.add(event)
    print('joint near endings',sorted(discordance.items()))
    if not margins:
        return 0,0,0,0,0,0
    y = np.stack([margins[key] for key in sorted(margins)])
    total = y.sum(axis=0)
    print('Counts at 0/1/more (wide vs peer)',total.tolist())
    print('Group key, counts at 0/1/more (wide vs peer)')
    for key in sorted(margins):
        print(key,*margins[key][0],*margins[key][1])
    differences = (y[:,0]-y[:,1])/y[:,0].sum(axis=1)[:,None]
    rate = differences[:,:2].sum(axis=1)
    print('Groups',len(rate),'pooled',round((total[1,2]-total[0,2])/len(chosen),6),
          'group 0 and 1',np.round(differences.mean(axis=0)[:2],6).tolist())
    avg = fmean(rate)
    lo,hi,mn,mx = [float('nan')]*4
    if len(rate)>1:
        rng = np.random.Generator(np.random.PCG64(5518))
        lo,hi = np.quantile(rng.choice(rate,(10000,len(rate))).mean(axis=1),[.025,.975])
        omit = (sum(rate)-rate)/(len(rate)-1)
        mn,mx = min(omit),max(omit)
        print(f'Overall {avg:+.6f} interval [{lo:+.6f},{hi:+.6f}] omit [{mn:+.6f},{mx:+.6f}]')
    else:
        print(f'Overall {avg:+.6f}, only one pool')
    return len(chosen), len(rate), avg, lo, hi, mn


def synthetic():
    def r(i,u,v):
        return prepare(i,'50 '*7+f'{u} {v} 50')
    rows = {1:r(1,100,99),2:r(2,99,89),3:r(3,99,88),4:r(4,100,100),5:r(5,101,99)}
    assert pairs(rows,9,False)==check(rows,9)[0]==[(9,1,2)]
    assert pairs(rows,9,True)==[(9,5,2)]
    assert pairs(rows,12,False)==[]


if __name__=='__main__':
    synthetic()
    gulf = roster('gulf')
    n,g,avg,lo,hi,mn = panel('Gulf',gulf,verify=True)
    rev = panel('Reverse ties',gulf,reverse=True)
    panel('Late k',gulf,start=12)
    panel('Other reader',roster('gulf',True))
    panel('Pacific',roster('pacific'))
    sim = [panel(name,controls(flag)) for name,flag in [('Planted',True),('Recovered',False)]]
    ok = all(a>=30 and diff<.10 for a,_,diff,*_ in sim)
    print('Controls', ok)
    answer = 'unresolved'
    if n>=30 and g>=8:
        if hi<.10:
            answer = 'against size'
        elif avg>=.10 and lo>0 and mn>0 and rev[2]>0 and ok:
            answer = 'support'
    print('Decision',answer)
