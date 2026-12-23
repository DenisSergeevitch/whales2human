"""Reconstruct the audit forward from A with a dictionary of B boundaries."""
import sys
from collections import defaultdict
from datetime import UTC,datetime
from decimal import Decimal
from hashlib import sha256
from itertools import pairwise
from math import isfinite
from pathlib import Path
from typing import NamedTuple

import rdata


class Boundary(NamedTuple):
    line: int
    depth: float
    h: float
    valid: bool
    cue: float


def load(root,old):
    if old:
        filename = 'S148M/Manuscript_mtab_etab.Rd'
        digest = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
        groups = [('05_199a','05_199b','05_199c'),('17_182a','17_182b'),('17_186a','17_186b')]
        select = ['Tag_ID','Start_UTC','nBUZZ']
    else:
        filename = 'S160W/Supplementary_data.Rdata'
        digest = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
        groups = [('19_241a','19_241b'),('19_244a','19_245a'),
                  ('19_255b','19_255c'),('19_259a','19_259b')]
        select = ['ind','datetime','BUZZ_pres']
    path = root/filename
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Check the R file version')
    obj = rdata.read_rda(path)
    table = obj['mtab']
    masks = table.Session.eq('Baseline') if old else obj['fitBool_baseline']
    tracks = {k:{} for group in groups for k in group}

    def parse(x):
        try:
            return float(x)
        except (TypeError,ValueError):
            return float('nan')

    rows = table[select+['depth_first','Bathy_First']].itertuples(name=None)
    for (line,tag,time,label,depth,h),flag in zip(rows,masks,strict=True):
        k = tag[2:]
        if k not in tracks:
            continue
        use = bool(flag)
        t = datetime.fromtimestamp(time,UTC)
        if k[:-1] == '17_182':
            use &= t < datetime.fromisoformat('2017-07-01T22:18:00+00:00')
        if k[:-1] == '17_186':
            use &= t < datetime.fromisoformat('2017-07-06T04:12:00+00:00')
        ms = round(time*1000)
        assert ms not in tracks[k]
        tracks[k][ms] = Boundary(int(line),parse(depth),-parse(h),use,parse(label))
    for group in groups:
        for k in group:
            grid = tracks[k]
            assert all(y-x==60000 for x,y in pairwise(sorted(grid)))
            known = [v.h for v in grid.values() if isfinite(v.h)]
            valid = [v for v in grid.values() if isfinite(v.depth) and isfinite(v.h)]
            negative = [v for v in valid if v.depth > v.h]
            worst = max(negative,key=lambda v:v.depth-v.h).line if negative else '-'
            print('track',k,len(grid),len(known),len(set(known)),len(valid),len(negative),
                  sum(v.depth > v.h+10 for v in valid),worst)
        yield {k:tracks[k] for k in group}


def candidates(group):
    cases = []
    for a,A in group.items():
        for b,B in group.items():
            if a==b:
                continue
            lag = 60000+(min(B)-min(A))%60000
            for u,v in A.items():
                t = u+lag
                slots = [A.get(u-60000),v,B.get(t-60000),B.get(t),B.get(t+60000)]
                if any(m is None or not m.valid or not isfinite(m.depth) for m in slots):
                    continue
                prev,_,prior,x,y = slots
                if not isfinite(prev.cue) or v.depth<100 or x.depth<100:
                    continue
                if Decimal(str(x.depth))-Decimal(str(prior.depth)) < 5:
                    continue
                cases.append((a,v.line,b,x.line,y.line,int(prev.cue>=1),lag//100,
                              x.depth,y.depth,x.h,y.h))
    return sorted(cases)


def summarize(day,cases):
    boundary = {}
    stats = defaultdict(list)
    for rec in cases:
        a,j,b,i,k,mark,lead,x,y,h,g = rec
        c,d = h-x,g-y
        delta = d-c
        missing = not isfinite(delta)
        state = 'missing' if missing else 'changed' if h!=g else 'fixed'
        for row,z in [(i,c),(k,d)]:
            if isfinite(z):
                boundary[b,row] = z
        if '--cases' in sys.argv and day != 'total':
            print('case',day,a,j,b,i,k,mark,lead,state,*(f'{n:.9f}' for n in (c,d,y-x,delta)))
        for label in (mark,'all'):
            stats[label].append(((b,i),state,x,y,h,g,abs(delta+(y-x))))
    finite = list(boundary.values())
    print('boundaries',day,len(finite),sum(v<0 for v in finite),sum(v < -10 for v in finite))
    for label in (0,1,'all'):
        entries = stats[label]
        states = [v[1] for v in entries]
        residual = [v[-1] for v in entries if v[1]!='missing']
        print('support',day,label,len(entries),len({v[0] for v in entries}),
              *(states.count(s) for s in ['missing','fixed','changed']),
              f'{max(residual):.12g}' if residual else '-')
        for threshold in [1,5,10]:
            rise,fall,proxy,eligible = set(),set(),set(),set()
            for i,(_,state,x,y,h,g,res) in enumerate(entries):
                dx = Decimal(str(y))-Decimal(str(x))
                if dx <= -threshold:
                    rise.add(i)
                if dx >= threshold:
                    fall.add(i)
                if state != 'missing':
                    eligible.add(i)
                    if Decimal(str(g))-Decimal(str(h)) >= dx+threshold:
                        proxy.add(i)
            print('test',day,label,threshold,len(rise),len(fall),len(proxy),
                  len(rise & eligible),len(proxy ^ (rise & eligible)),
                  len(fall & eligible),len(proxy & fall))


if __name__ == '__main__':
    complete = []
    for old in [True,False]:
        for series in load(Path(sys.argv[1]), old):
            records = candidates(series)
            summarize(next(iter(series))[3:6],records)
            complete.extend(records)
    summarize('total',complete)
