"""Exact joint sets for paired local histories and overlapping decisions."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import lcm
from pathlib import Path
import runpy
import sys

reader = runpy.run_path(str(Path(__file__).with_name('windows.py')))
blocks,issues = reader['blocks'],reader['issues']


@lru_cache(None)
def renamings(L,R,restrict):
    """All partial injections from labels on R to labels on L.
    Each unmatched symbol gets its own new ID. Retain zero edges.
    """
    def visit(i,used,m):
        if i==len(R):
            yield m
            return
        yield from visit(i+1,used,m+(len(L)+i,))
        for j,x in enumerate(L):
            if j in used or (restrict and R[i]==x=='1'):
                continue
            yield from visit(i+1,used|{j},m+(j,))
    saved=[]
    for m in visit(0,set(),()):
        if len(saved)>=2_000_000:
            raise ValueError('map cap')
        saved.append(m)
    return saved


def repair(a,b,restrict=False):
    L,R = tuple(sorted(set(a))),tuple(sorted(set(b)))
    x,y = tuple(map(L.index,a)),tuple(map(R.index,b))
    pairs = Counter(zip(x,y))
    best = -1
    maps = []
    for m in renamings(L,R,restrict):
        s = sum(w for (i,j),w in pairs.items() if i==m[j])
        if s>best:
            best,maps=s,[]
        if s==best:
            maps.append(m)
    return len(a)-best,[tuple((i,) if i==m[j] else (i,m[j]) for i,j in zip(x,y))
                        for m in maps]


def outcome(u,v,w,sign):
    """Gain over V, gain over U, three labels, return after a switch."""
    d = int(w==u)-int(w==v)
    return (d if sign>0 else 0, -d if sign<0 else 0,
            int(u!=v and w!=v and w!=u),int(w==u and u!=v))


def raw(a,signs):
    x=y=t=h=0
    for j,s in signs.items():
        u,v,r,b=outcome(*a[j-2:j+1],s)
        x+=u
        y+=v
        t+=r
        h+=b
    return x,y,t,h


def chunks(signs):
    """Only neighboring windows that share an index need a common DP."""
    chunk=[]
    for i in sorted(signs):
        if chunk and i-chunk[-1]>=3:
            yield chunk
            chunk=[]
        chunk.append(i)
    if chunk:
        yield chunk


def plus(a,b):
    return {(i+k,j+l) for i,j in a for k,l in b}


def frontier(pairs):
    """Maximal pairs, descending first coordinate."""
    floor=None
    for x,y in sorted(pairs,reverse=True):
        if floor is None or y>floor:
            yield x,y
            floor=y


def joint(rows,signs):
    """The exact set of gain pairs. Group disjoint chunks only within a map."""
    result=set()
    for options in rows:
        totals={(0,0)}
        for run in chunks(signs):
            states={(None,None,0,0)}
            for i in range(run[0]-2,run[-1]+1):
                s=signs.get(i)
                nxt=set()
                for u,v,x,y in states:
                    for w in options[i]:
                        if s:
                            d=(u==w)-(v==w)
                            nxt.add((v,w,x+d if s>0 else x,y-d if s<0 else y))
                        else:
                            nxt.add((v,w,x,y))
                states=nxt
            totals=plus(totals,{(x,y) for _,_,x,y in states})
        result.update(totals)
    return result


def counts(rows,signs):
    """Min/max thirds and returns, then separate-window thirds."""
    lows,highs=[],[]
    local={i:set() for i in signs}
    for options in rows:
        d={(None,None):(0,0,0,0)}
        for i,choices in enumerate(options):
            nxt={}
            for (u,v),(m,M,r,R) in d.items():
                for w in choices:
                    k=h=0
                    if i in signs:
                        _,_,k,h=outcome(u,v,w,signs[i])
                        local[i].add(k)
                    values = m+k,M+k,r+h,R+h
                    if (v,w) in nxt:
                        a,b,c,f=nxt[v,w]
                        values=min(a,m+k),max(b,M+k),min(c,r+h),max(f,R+h)
                    nxt[v,w]=values
            d=nxt
        lows.extend((k,r) for k,_,r,_ in d.values())
        highs.extend((k,r) for _,k,_,r in d.values())
    return (min(k for k,r in lows),max(k for k,r in highs),
            min(r for k,r in lows),max(r for k,r in highs),
            sum(map(min,local.values())),sum(map(max,local.values())))


def combine(dates,equal=True):
    """From {date: (window count, set of attainable total gain vectors)}."""
    entries=[(n,pts) for n,pts in dates.values() if n]
    if not entries:
        return None
    scale=lcm(*(n for n,_ in entries)) if equal else 1
    denom=scale*len(entries) if equal else sum(n for n,_ in entries)
    lo=[0,0]
    high={(0,0)}
    for n,scores in entries:
        mul=scale//n if equal else 1
        for j in (0,1):
            lo[j]+=mul*min(x[j] for x in scores)
        scaled={(x*mul,y*mul) for x,y in frontier(scores)}
        high=set(frontier(plus(high,scaled)))
    return F(min(lo),denom),F(max(min(v) for v in high),denom)


def as_text(interval):
    if interval is None:
        return 'NA'
    return ' '.join(f'{q} ({float(q):+.6f})' for q in interval)
