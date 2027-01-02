"""Enumerate all ways of keeping the endpoints and three interior clicks."""
from collections import defaultdict
import csv
from datetime import date
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import sys

import numpy as np

HASH = {
    'S01':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'S02':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'pairs':'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',
    'gulf':'d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d',
    'pacific':'f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944',
}


def read(path,name):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest()!=HASH[name]:
        raise ValueError(path)
    return csv.DictReader(data.decode('utf-8-sig').splitlines())


def gaps(row,n):
    return tuple(D(row[f'ICI{i}'] or '0') for i in range(1,n))


def clr(g):
    L = np.log(g)
    return L-L.mean(axis=-1,keepdims=True)


def distance(g,m):
    return np.max(abs(clr(g)-m),axis=-1)


def templates(path):
    duplicate = {int(r['click_twice'] or max(int(r['line']),int(r['other_line'])))
                 for r in read('tools/coda-pairs.csv','pairs') if r['table']=='DominicaCodas'}
    all_five,selected,alternative = [],[],[]
    for i,r in enumerate(read(path,'S01'),2):
        if r['Clan']!='EC1' or int(r['nClicks'])!=5 or min(gaps(r,5))<=0:
            continue
        g = tuple(map(float,gaps(r,5)))
        all_five.append(g)
        if r['CodaType']=='1+1+3':
            selected.append(g)
            if i not in duplicate and r['codaNUM2018'] not in ('5734','6574','6754'):
                alternative.append(g)
    m = clr(selected).mean(axis=0)
    hits = sum(distance(all_five,m)<.2)
    print('EC1 five, named, named after filtering, shape matches',
          len(all_five),len(selected),len(alternative),hits)
    assert (len(all_five),hits)==(5692,3261)
    return m,np.log(selected).mean(axis=0),clr(alternative).mean(axis=0)


def outside(name,path):
    parent = {}
    def top(d):
        while parent.setdefault(d,d)!=d:
            d = parent[d]
        return d
    data = []
    for r in read(path,name):
        n = int(r['nclicks' if name=='S02' else 'nClicks'])
        if not 5<=n<=10:
            continue
        g = gaps(r,n)
        if name=='S02':
            day = r['date']
            if len(day)!=10 or date.fromisoformat(day).year!=int(r['year']) or min(g)<D('.015'):
                continue
            if ('1992-06-01'<=day<='1993-04-30' and
                    all(abs(x*1000-5*round(x*200))<D('.051') for x in g)):
                continue
        else:
            if r['grade']!='clear' or min(g)<=0:
                continue
            fileday = r['recording'][:8]
            if r['recorder']=='dep04_s9' and fileday>='20200402':
                continue
            day = r['utc'][:10].replace('-','') or fileday
            a,b = top(day),top(fileday)
            parent[max(a,b)] = min(a,b)
        data.append((day,n,g))
    grouped = defaultdict(list)
    for day,n,g in data:
        grouped[n].append((top(day),tuple(map(float,g))))
    return grouped


def positions(n):
    return [(0,)+q+(n-1,) for q in combinations(range(1,n-1),3)]


def ideal(m):
    best = {}
    for n in range(6,11):
        pos = positions(n)
        d = distance(np.diff(pos,axis=1),m)
        mask = pos[d.argmin()]
        best[n] = (min(d),mask)
        print('Ideal',n,'retain',*(i+1 for i in mask),'distance',f'{min(d):.6f}',
              'passing positions',sum(d<.2),len(pos))
    choice = min(best,key=lambda n:(best[n][0],n))
    print('Selected',choice,'minimum deletions to match',
          min([n-5 for n in best if best[n][0]<.2],default='none'))
    return choice,best


def outcomes(data,positions,m):
    g = np.array([u for day,u in data])
    raw = np.empty((len(data),len(positions),4))
    for i,mask in enumerate(positions):
        for j,(a,b) in enumerate(zip(mask,mask[1:])):
            raw[:,i,j] = g[:,a:b].sum(axis=1)
    answer = distance(raw,m)<.2
    # Alternative calculation on time stamps as ratios to the template.
    clock = np.pad(g.cumsum(axis=1),((0,0),(1,0)))
    ratio = np.diff(clock[:,positions],axis=-1)/np.exp(m)
    scale = ratio.prod(axis=-1)**.25
    check = (ratio.max(axis=-1)<scale*np.exp(.2)) & (ratio.min(axis=-1)>scale*np.exp(-.2))
    assert np.array_equal(answer,check)
    return raw,answer


def panel(name,data,choice,best,m,absolute,second):
    print(name)
    five = np.array([g for day,g in data[5]])
    k = int(sum(distance(five,m)<.2))
    print('Original five-click matches',k,len(five))
    if name in ('gulf','pacific'):
        assert (k,len(five))==((7,1387) if name=='gulf' else (3,426))
    print('n, calls, date groups, ideal-mask matches, all matches, total masks over calls, uniform rate, any')
    decision = 'no support'
    for n in range(6,11):
        if not data[n]:
            continue
        pos = positions(n)
        assert len(pos)==comb(n-2,3)
        i = pos.index(best[n][1])
        raw,hits = outcomes(data[n],pos,m)
        fixed = hits[:,i]
        days = np.array([day for day,g in data[n]])
        print(n,len(days),len(set(days)),sum(fixed),hits.sum(),hits.size,
              f'{hits.mean():.6f}',hits.any(axis=1).sum())
        if n!=choice:
            continue
        direct = np.abs(np.log(raw[:,i])-absolute).max(axis=1)<.2
        other = distance(raw[:,i],second)<.2
        print('Chosen: ideal-mask rate, also absolute, alternative center, row disagreements',
              f'{fixed.mean():.6f}',(fixed&direct).sum(),other.sum(),(other!=fixed).sum())
        def margins(keep):
            a,b = fixed[keep],hits[keep]
            return a.mean(), b.mean(), 10*a.sum()>=a.size and a.sum()*len(pos)>=3*b.sum()
        if len(days)>=100 and len(set(days))>=5:
            omit = [margins(days!=d) for d in sorted(set(days))]
            full = margins(np.ones(len(days),dtype=bool))
            print('Date deletion rate range',min(x for x,_,_ in omit),max(x for x,_,_ in omit),
                  'minimum margin over three times uniform',min(x-3*y for x,y,_ in omit))
            decision = 'pass' if full[-1] and all(x[-1] for x in omit) else 'miss'
        print('Decision',decision)
    return decision


if __name__=='__main__':
    # Equal gaps, keeping positions 1,4,7,8,9 produces 3:3:1:1.
    example = np.diff([1,4,7,8,9])
    assert list(example)==[3,3,1,1] and distance(10*example,clr(example))<1e-12
    m,absolute,second = templates(sys.argv[1])
    choice,best = ideal(m)
    results = []
    for name in ['gulf','pacific','S02']:
        path = sys.argv[2] if name=='S02' else f'experiments/coda-catalogue/codas-{name}.csv'
        results.append(panel(name,outside(name,path),choice,best,m,absolute,second))
    print('Combined decision','miss' if 'miss' in results else
          'pass' if set(results)=={'pass'} else 'unresolved')

    # After viewing the scores, check whether any paired S01 entry shows
    # seven versus five and the proposed retained indices.
    linked = [p for p in read('tools/coda-pairs.csv','pairs') if p['table']=='DominicaCodas']
    source = {i:r for i,r in enumerate(read(sys.argv[1],'S01'),2)}
    candidates = [p for p in linked if {p['clicks'],p['other_clicks']}=={'5','7'}]
    print('Post hoc, links, links with five vs seven',len(linked),len(candidates))
    for p in candidates:
        s,t = sorted([source[int(p[k])] for k in ['line','other_line']],key=lambda r:int(r['nClicks']))
        assert int(s['nClicks'])==5 and int(t['nClicks'])==7
        five,seven = [np.r_[0,np.cumsum(tuple(map(float,gaps(r,n))))] for n,r in zip([5,7],[s,t])]
        err = lambda mask: np.ptp(seven[list(mask)]-five)*500
        bestfit = min(combinations(range(7),5),key=err)
        print('Best retained positions',tuple(i+1 for i in bestfit),'max residual ms with free shift',
              round(float(err(bestfit)),3),'proposed',round(float(err(best[7][1])),3))
        print('Lines',p['line'],p['other_line'],'longer flagged click_twice',p['click_twice']==p['other_line'],
              'min longer gap below 15 ms',min(gaps(t,7))<D('.015'),
              'shorter labelled EC1 1+1+3',s['Clan']=='EC1' and s['CodaType']=='1+1+3',
              'five matches shape',distance(np.diff(five),m)<.2)
