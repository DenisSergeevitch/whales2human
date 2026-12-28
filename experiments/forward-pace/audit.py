"""Independent recount from the thirteen source tables, using only the standard library."""
import calendar
import csv
from datetime import datetime
from functools import lru_cache
import hashlib
from itertools import groupby
import json
from math import log, fsum
from pathlib import Path
from statistics import mean
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]


def load_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def independently_read():
    mapping = {
        'sides-': {'aeon2-ecs':'georges2023', 'aeon1':'2022'},
        '': {'aeon1-nec':'2023'}, 'last-': {'aeon1-nec':'2024'},
        'inner-': {'aeon2':'georges2022', 'aeon2-ecs':'georges2024', 'aeon3-geb':'basin2023',
                   'aeon4-job':'jordan2023', 'aeon5-wib':'wilkinson2024'}}
    manifest = (ROOT/'forward-pace/tables.sha256').read_text().splitlines()
    for line in manifest:
        sha, file = line.split()
        with (ROOT/file).open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == sha
    assert len(manifest)==13
    for prefix, sites in mapping.items():
        pace = load_csv(ROOT/'aeon'/(prefix+'pace.csv'))
        for site, name in sites.items():
            signatures = {}
            for r in load_csv(ROOT/'who'/(name+'-peaks.csv')):
                # Integer microseconds and tenths of prominence.
                p = []
                for item in r['peaks'].split():
                    x,h = item.split('/')
                    assert len(x.split('.')[1])==3 and len(h.split('.')[1])==1
                    p.append((int(x.replace('.','')),int(h.replace('.',''))))
                k = (r['recording'], r['whale'])
                assert k not in signatures
                signatures[k] = p
            data = []
            for line, r in enumerate(pace,2):
                if r['station_day'][:-8] != site:
                    continue
                stamp = r['recording'].split('.')[1]
                tick = datetime.strptime(stamp,'%Y%m%dT%H%M%SZ')
                assert tick.strftime('%Y%m%d') == r['station_day'][-8:]
                peaks = signatures.get((r['recording'],r['whale']),[])
                ok = [(x,h) for x,h in peaks if 4300<x<9000]
                clear = ok and ok[0][1]>=120 and (len(ok)==1 or ok[1][1]*2<=ok[0][1])
                x,h = ok[0] if clear else (-1,0)
                data.append(SimpleNamespace(line=line, number=int(r['whale']), x=x, h=h, all=peaks,
                        t=calendar.timegm(tick.timetuple()), date=tick.date().isoformat(),
                        p=log(float(r['pace'])), last=log(float(r['late'] or r['pace'])),
                        left=int(r['start']), right=int(r['end']), angle=round(float(r['bearing'])*10)))
            yield name, sorted(data,key=lambda r:(r.t,r.number))


def looks_like(w, other):
    return any(abs(x-other.x)<120 and h>=40 and 100*h>=15*w.h for x,h in w.all)


def forecast(data):
    for b in data:
        if b.x<0:
            continue
        near = [w for w in data if w.t == b.t and w.x>0 and w is not b]
        if any(abs(w.x-b.x)<100 for w in near):
            continue
        contenders = []
        for a in near:
            if abs(a.x-b.x)<=300 or looks_like(b,a) or looks_like(a,b):
                continue
            if abs((a.angle-b.angle+1800)%3600-1800)<150:
                continue
            overlap = min(b.right,a.right)-max(b.left,a.left)
            if overlap>=60:
                contenders.append((-overlap,a.number,a))
        history = [r.p for r in data if b.t-648000<r.t<b.t-600]
        if contenders and history:
            a = sorted(contenders)[0][2]
            yield b,a,mean(history)


def find(data, tick, x, sign):
    window = [r for r in data if 720 < sign*(r.t-tick) < 5400]
    if not window:
        return 'no_rows',None
    clean = [r for r in window if r.x>0]
    if not clean:
        return 'no_clear',None
    hits = sorted((r for r in clean if abs(r.x-x)<100),key=lambda r:r.t*sign)
    if not hits:
        return 'no_match',None
    if len(hits)>1 and hits[0].t==hits[1].t:
        return 'ambiguous',None
    return 'unique',hits[0]


def optimal(edges):
    """Frontier DP. A used track can be forgotten after its last candidate predecessor."""
    ids = sorted(edges)
    last = {col:i for i,k in enumerate(ids) for col in edges[k]}

    @lru_cache(None)
    def walk(i, taken):
        if i==len(ids):
            return (0.,0.,(0,0,()),1)
        options = []
        for j, (delta,distance,seconds) in edges[ids[i]].items():
            if j in taken:
                continue
            still = frozenset(v for v in taken|{j} if last[v]>i)
            left,right,(d,s,choices),n = walk(i+1,still)
            if n:
                options.append((delta+left,delta+right,(d+distance,s+seconds,(j,)+choices),n))
        if not options:
            return (0.,0.,(0,0,()),0)
        return (min(z[0] for z in options), max(z[1] for z in options),
                min(z[2] for z in options), sum(z[3] for z in options))

    low, high, (_,_,cols), number = walk(0,frozenset())
    return low, high, dict(zip(ids,cols,strict=True)), number


def check(out):
    calc = json.loads((out/'scores.json').read_text())
    alt = json.loads((out/'relink.json').read_text())
    rows = {(r['deployment'],int(r['B'])):r for r in load_csv(out/'decisions.csv')}
    links = {(r['deployment'],int(r['B'])):r for r in load_csv(out/'assignments.csv')}
    seen, missing, largest = [], [], []
    losses, earlier, displaced = [], [], []
    n_links, low, high, near, n_edges = 1, 0., 0., 0., 0
    dated, counted = {}, {}

    def close(x,y):
        assert abs(x-float(y)) < 1e-7,(x,y)

    for name, data in independently_read():
        issued, edges = list(forecast(data)), {}
        occupied = {k:set() for k in ('low','high','nearest','original')}
        for b,a,c in issued:
            key = name,b.line
            r = rows.pop(key)
            assert int(r['A'])==a.line and r['date']==b.date
            h,q = .7*b.p+.3*c, .7*b.p+.1*c+.2*a.p
            close(100*abs(h-q),r['leverage'])
            why,y = find(data,b.t,b.x,1)
            assert why==r['status']
            counted[b.date] = 1+counted.get(b.date,0)
            dated.setdefault(b.date,[])
            prior = [i for i in issued if i[0].t<=b.t-86400]
            if prior:
                db,da,dc = min(prior,key=lambda i:(-i[0].t,i[0].number))
                decoy = find(data,b.t,db.x,1)[1]
                displaced.append((bool(y),bool(decoy)))
            if y is None:
                assert not r['target'] and not r['gain']
                missing.append(100*abs(h-q))
                continue
            assert int(r['target'])==y.line
            def net(w):
                return 100*(abs(w.p-h)-abs(w.p-q))
            close(net(y),r['gain'])
            seen.append(net(y))
            dated[b.date].append(net(y))
            losses.append([100*abs(y.p-p) for p in (h,q,b.p,.7*b.last+.3*c)])
            back = find(data,b.t,b.x,-1)[1]
            if back:
                earlier.append((net(y),net(back)))
            edges[b.line] = {w.line:(net(w),abs(w.x-b.x),w.t-b.t) for w in data
                             if 720<w.t-b.t<5400 and w.x>0 and abs(w.x-b.x)<=abs(y.x-b.x)}
            l = links[key]
            assert int(l['original'])==y.line and int(l['choices'])==len(edges[b.line])
            n_edges += len(edges[b.line])
            for label, used in occupied.items():
                j = int(l[label])
                assert j in edges[b.line] and j not in used
                used.add(j)
        lo,hi,nearest,ways = optimal(edges)
        for k,j in nearest.items():
            assert j == int(links[name,k]['nearest'])
            near += edges[k][j][0]
        for label, extreme in [('low',lo),('high',hi)]:
            close(sum(edges[k][int(links[name,k][label])][0] for k in edges),extreme)
        low += lo
        high += hi
        n_links *= ways
    assert not rows and len(links)==len(seen)
    for r in load_csv(out/'dates.csv'):
        d=r['date']
        xs=dated.pop(d)
        assert int(r['issued'])==counted[d] and int(r['checked'])==len(xs)
        if xs:
            close(mean(xs),r['gain'])
    assert not dated
    n=len(seen)
    m=n+len(missing)
    bounds=[(fsum(seen)+s*fsum(missing))/m for s in (-1,1)]
    values=list(map(mean,zip(*losses)))
    for x,y in zip(values+bounds,calc['main']['losses']+calc['main']['bounds'],strict=True):
        close(x,y)
    for label,x in [('nearest',near),('low',low),('high',high)]:
        close(x/n,alt[label]['gain'])
    assert n_edges == alt['edges']
    assert [len(displaced),*map(sum,zip(*displaced))] == [
        calc['identity']['n'],calc['identity']['real']['unique'],calc['identity']['displaced']['unique']]
    now,past = map(mean,zip(*earlier))
    close(now,calc['time']['gain_now'])
    close(past,calc['time']['gain_past'])
    print(f'13 hashes, {m} forecasts, {n} matches. All locators and date results agree.')
    print('History, cue, persistence, last-half losses',*(round(x,6) for x in values))
    print('Gain',round(mean(seen),6),'completion bounds',*(round(x,6) for x in bounds))
    print(f'{len(earlier)} two-sided matches, gains later {now:.6f} earlier {past:.6f}')
    print('Common, actual, displaced signature matches',len(displaced),*map(sum,zip(*displaced)))
    print('Edges',n_edges,'compatible assignments',n_links)
    print(f'One-to-one gain from {low/n:.6f} to {high/n:.6f}, closest {near/n:.6f}')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
