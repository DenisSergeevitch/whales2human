"""Predict the #5738 ending from other places of a clan or other clans of a place."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import fmean, median
import sys

import numpy as np


def read(file, digest):
    raw = Path(file).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(file)
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


def code(g):
    m = np.median(g[:-2])
    shape = (np.ptp(np.log(g[:-3])) < .3 and g[-1]/m >= 1.5 and g[-2]/m >= 1.1
             and g[-1]>g[-2]>g[-3]*.97)
    return bool(np.median(g)>=.09), bool(shape)


def decimal(g):
    a,b = g[-2:]
    m = median(g[:-2])
    top = max(g[:-3]) < D('1.349858807576003')*min(g[:-3])
    return median(g)>=90, top and 2*b>=3*m and 10*a>=11*m and b>a and 100*a>97*g[-3]


def check_blake():
    assert decimal([100,100,100,100,110,150])==(True,True)
    assert decimal([100,100,100,100,110,149])==(True,False)
    assert decimal([90,90,90,90,140,140])==(True,False)
    root = Path('experiments/coda-new-places')
    r = read(root/'codas.csv','ca75e536479e6f54d55bd6f7fb18d5b1d0e281757abed8f5794518d5e0c39120')
    r += read(root/'also-in-the-project.csv','c1304f83691f0ab99170f50ab487ecaaccbe71da62662a042d65e4d8830b9d6b')
    y = []
    for row in r:
        n = int(row['nClicks'])
        if row['place']=='Blake Escarpment' and 7<=n<=10:
            g = np.array([float(row[f'ICI{i}']) for i in range(1,n)])
            if min(g)>0:
                keep,hit = code(g)
                if keep:
                    y.append(hit)
    print('Blake',sum(y),len(y))
    assert (sum(y),len(y))==(94,188)


@dataclass
class Call:
    block: str
    n: int
    pace: int
    clan: str
    loc: str
    hit: bool
    coarse: bool


def pacific(path):
    data = read(path,'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf')
    parent, by = {}, {}

    def top(d):
        while parent.setdefault(d,d)!=d:
            d = parent[d]
        return d

    dated, losses = [], Counter()
    for r in data:
        day, grp = r['date'],r['grpvar']
        if len(day)!=10 or date.fromisoformat(day).year != int(r['year']):
            losses['date'] += 1
            continue
        if {grp,r['loc'],r['clan_name']} & {'','#N/A'}:
            losses['label'] += 1
            continue
        x,y = top(day),top(by.setdefault(grp,day))
        parent[max(x,y)] = min(x,y)
        dated.append(r)
    calls, diff = [], Counter()
    for r in dated:
        n,day = int(r['nclicks']),r['date']
        if not 7<=n<=10:
            losses['n'] += 1
            continue
        g = [1000*D(r[f'ICI{i}'] or '0') for i in range(1,n)]
        if min(g)<15:
            losses['short'] += 1
            continue
        a,b = decimal(g)
        c,d = code(np.array([float(x/1000) for x in g]))
        if a!=c or (a and b!=d):
            diff[a,b,c,d] += 1
        if not a:
            losses['median'] += 1
            continue
        coarse = ('1992-06-01'<=day<='1993-04-30'
                  and all(abs(x-5*round(x/5)) < D('.051') for x in g))
        p = median(g[:-3])*2*10**6  # twice the pace in nanoseconds
        assert p==int(p)
        calls.append(Call(top(day),n,int(p),r['clan_name'],r['loc'],b,coarse))
    print('Source rows',len(data),'sequential losses',dict(losses))
    print('Different decimal and float inclusions or eligible shape decisions',dict(diff))
    print('Coarse among eligible',sum(x.coarse for x in calls))
    return calls


def rates(rows):
    print('All calls: slower endings, eligible, blocks')
    print('all',sum(x.hit for x in rows),len(rows),len({x.block for x in rows}))
    for name in ['loc','clan']:
        for key in sorted({getattr(x,name) for x in rows}):
            group = [x for x in rows if getattr(x,name)==key]
            print(name,key,sum(x.hit for x in group),len(group),len({x.block for x in group}))


def by_block(data, index, size, pace):
    z = np.full((len(data),3,size), np.nan)
    length = np.array([t.n for t in data])
    p = np.array([t.pace for t in data])
    c = np.array([t.clan for t in data])
    a = np.array([t.loc for t in data])
    y = np.array([t.hit for t in data])
    for i,t in enumerate(data):
        use = (index != index[i]) & (length == t.n)
        if pace:
            use &= (4*p <= 5*t.pace) & (4*t.pace <= 5*p)
        clan, site = c==t.clan, a==t.loc
        for j,mask in enumerate([use & clan & ~site, use & site & ~clan, use]):
            counts = np.bincount(index[mask],minlength=size)
            hits = np.bincount(index[mask & y],minlength=size)
            z[i,j] = np.divide(hits,counts,out=np.full(size,np.nan),where=counts>0)
    return z


def verify(data,z):
    # Direct donor scan, with no vector masks or saved block indices.
    for i,t in enumerate(data):
        groups = [defaultdict(list) for _ in range(3)]
        for r in data:
            if t.n!=r.n or t.block==r.block or 4*max(r.pace,t.pace)>5*min(r.pace,t.pace):
                continue
            groups[2][r.block].append(r.hit)
            if t.clan==r.clan and t.loc!=r.loc:
                groups[0][r.block].append(r.hit)
            if t.loc==r.loc and t.clan!=r.clan:
                groups[1][r.block].append(r.hit)
        for k,g in enumerate(groups):
            block_rates = [fmean(g[name]) for name in sorted(g)]
            assert block_rates==list(z[i,k,np.isfinite(z[i,k])])


def panel(rows,pace):
    blocks = sorted({t.block for t in rows})
    ix = np.array([blocks.index(t.block) for t in rows])
    y = np.array([t.hit for t in rows])
    print('Matched pace',pace)
    z = by_block(rows,ix,len(blocks),pace)
    if pace:
        verify(rows,z)
    sums, counts = np.nansum(z,axis=2),np.isfinite(z).sum(axis=2)

    def score(k):
        # Remove a donor block before eligibility and forecasting, and
        # exclude it as a target block. All prior block identities fixed.
        n = counts if k<0 else counts-np.isfinite(z[:,:,k])
        use = (ix!=k) & (n[:,:2].min(axis=1)>=2)
        if k<0:
            print('Insufficient donor blocks (clan, place)',
                  sorted(Counter((x<2,y<2) for x,y in counts[:,:2].tolist()).items()))
        if not use.any():
            return None
        total = sums if k<0 else sums-np.nan_to_num(z[:,:,k])
        predictions = total[use]/n[use]
        losses = (predictions-y[use,None])**2
        keys = ix[use]
        rates = [losses[keys==b].mean(axis=0) for b in np.unique(keys)]
        loss = np.mean(rates,axis=0)
        sizes = [sum(use),len(rates),len({t.clan for i,t in enumerate(rows) if use[i]}),
                 len({t.loc for i,t in enumerate(rows) if use[i]})]
        if k<0:
            print('Scored rows, target blocks, clans, places', *sizes)
            print('Scored hits, uncovered rows and hits',sum(y[use]),sum(~use),sum(y[~use]))
            print('Brier clan, place, unrestricted',*(f'{v:.8f}' for v in loss))
            print('Contrast place minus clan',f'{loss[1]-loss[0]:+.8f}')
        return loss, sizes

    base = score(-1)
    if base is None:
        print('Unresolved because no eligible target')
        return
    loss,sizes = base
    dropped = [score(k) for k in range(len(blocks))]
    changes = [v[0][1]-v[0][0] for v in dropped if v is not None]
    cover = [v[1][0] for v in dropped if v is not None]
    print('Defined block deletions',len(cover),'of',len(blocks))
    verdict = 'unresolved'
    if changes:
        print('Contrast after removing one block', f'{min(changes):+.8f}',f'{max(changes):+.8f}',
              'scored rows range',min(cover),max(cover))
    if all(a>=b for a,b in zip(sizes,[100,10,3,3])) and len(cover)==len(blocks):
        if loss[0]<min(loss[1:]) and min(changes)>0:
            verdict = 'clan'
        if loss[1]<min(loss[0],loss[2]) and max(changes)<0:
            verdict = 'place'
    print('Decision',verdict)


if __name__ == '__main__':
    check_blake()
    all_rows = pacific(sys.argv[1])
    rows = [x for x in all_rows if not x.coarse]
    rates(rows)
    print('Restoring coarse')
    rates(all_rows)
    panel(rows,True)
    panel(rows,False)
