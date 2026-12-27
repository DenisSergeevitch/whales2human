"""Finite history sets for the two-rival game. No floating-point scoring."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import groupby
from math import lcm
from pathlib import Path
import runpy
import sys

import numpy as np

READER='0e0b6dda46ed2a233abf7114647536919acc3f311978d2394aa1a3da15751e39'
INF=10000


def sample(folder,path):
    if sha256(Path(path).read_bytes()).hexdigest()!=READER:
        raise ValueError('Use the pinned windows.py from #3445')
    reader=runpy.run_path(str(path))
    return [(key[0][:5],a,b,reader['issues'](w))
            for key,_,a,b,w in reader['blocks'](Path(folder))]


def names(a,b):
    unique=sorted(set(a))
    return tuple(map(unique.index,b))


def pairings(a,b):
    x=names(a,a)
    y=names(b,b)
    n=max(x)+1

    def visit(m):
        if len(m)>max(y):
            yield tuple((i,m[j]) for i,j in zip(x,y))
            return
        yield from visit(m+(n+len(m),))
        for i in range(n):
            if i not in m:
                yield from visit(m+(i,))
    yield from visit(())


def grouped(a,b,signs):
    """One pairing for all rows. Combine identical problems only."""
    windows=sorted(signs)
    runs=[]
    for j in windows:
        if not runs or j-runs[-1][-1]>2:
            runs.append([])
        runs[-1].append(j)
    seen=set()
    for t in runs:
        seen.update(range(t[0]-2,t[-1]+1))
    outside=sorted(set(range(len(a)))-seen)

    def key(pairs):
        ids={}
        return tuple(tuple(ids.setdefault(u,len(ids)) for u in pair) for pair in pairs)
    best={}
    for pairs in pairings(a,b):
        price=sum(pairs[i][0]!=pairs[i][1] for i in outside)
        shapes=tuple((key(pairs[t[0]-2:t[-1]+1]),tuple(i-t[0]+2 for i in t)) for t in runs)
        if price<best.get(shapes,INF):
            best[shapes]=price
    return best


@lru_cache(None)
def vectors(sequence,windows):
    """For each possible vector d store the minimum cost over all
    histories. The matrix indices are the last two symbol codes.
    """
    n=max(max(row) for row in sequence)+4
    names=np.arange(n)
    eye=np.eye(n,dtype=bool)
    mat=np.zeros((1,n,n),dtype=np.int16)
    codes=np.empty((1,0),dtype=np.int8)
    for i,(left,right) in enumerate(sequence):
        cost=(names!=left).astype(np.int16)+(names!=right)
        if i not in windows:
            mat=mat.min(axis=1)[:,:,None]+cost
            continue
        # Previous pair u,v. Next pair v,w. All transitions with
        # u,v,w distinct give zero, as does an all-equal triple.
        prev=mat.swapaxes(1,2) # indexed by (v,u)
        dplus=np.where(eye,INF,prev)
        dminus=np.where(eye,dplus.min(axis=2)[:,:,None],INF)
        # The cheapest u different from w for each (v,w).
        winner=prev.argmin(axis=2)[:,:,None]
        vals=np.partition(prev,1,axis=2)
        diff=np.where(names==winner,vals[:,:,1:2],vals[:,:,:1])
        dzero=np.where(eye,prev,diff)
        keep=[]
        paths=[]
        for d,candidate in ((-1,dminus),(0,dzero),(1,dplus)):
            ok=candidate.min(axis=(1,2))<INF
            if ok.any():
                keep.append(candidate[ok]+cost)
                ext=np.full((int(ok.sum()),1),d,dtype=np.int8)
                paths.append(np.hstack((codes[ok],ext)))
        mat=np.concatenate(keep)
        codes=np.concatenate(paths)
    prices=mat.min(axis=(1,2))
    assert int(prices.min())==sum(a!=b for a,b in sequence)
    return {int(c):codes[prices==c] for c in np.unique(prices)}


def compile_block(a,b,signs):
    alternatives=[]
    base=len(a)+1
    for runs,cost in grouped(a,b,signs).items():
        parts=[]
        offset=0
        for seq,ends in runs:
            table=vectors(seq,ends)
            floor=min(table)
            cost+=floor
            parts.append((offset,offset+len(ends),table,floor))
            offset+=len(ends)
        base=min(base,cost)
        alternatives.append((cost,parts))
    return base,alternatives


def lower(table):
    """Prune larger costs with no smaller objective."""
    lo=None
    for k in sorted(table):
        val=table[k]
        if lo is None or val[0]<lo:
            yield k,val
            lo=val[0]


def join(x,y,cap):
    out={}
    for k,(u,a) in x.items():
        for j,(v,b) in y.items():
            if k+j<=cap and (k+j not in out or u+v<out[k+j][0]):
                out[k+j]=u+v,a+b
    return dict(lower(out))


def weights(pop,equal=True):
    sizes=defaultdict(int)
    for date,_,_,s in pop:
        sizes[date]+=len(s)
    counts={d:n for d,n in sizes.items() if n}
    scale=lcm(*counts.values()) if equal else 1
    denom=scale*len(counts) if equal else sum(counts.values())
    coef=tuple((scale//counts[d] if equal else 1) for d,_,_,s in pop for i in s)
    assert sum(coef)==denom
    return coef,denom


class Game:
    def __init__(self,pop):
        self.parts=[]
        self.base=0
        self.signs=[]
        for date,a,b,signs in pop:
            base,shapes=compile_block(a,b,signs)
            self.base+=base
            ix=len(self.signs)
            self.signs.extend(signs[k] for k in sorted(signs))
            if signs:
                self.parts.append((ix,len(self.signs),base,shapes))
        self.n=len(self.signs)
        self.pop=pop

    def separate(self,coeff,cap,informed=0):
        """Minimum of coeff dot d. If informed use coeff dot 1[d=sign]."""
        assert len(coeff)==self.n and sum(map(abs,coeff))<2**60
        weights=np.array(coeff,dtype=np.int64)
        acc={0:(0,())}
        cache={}
        for start,stop,base,shapes in self.parts:
            best={}
            for price,parts in shapes:
                if price>base+cap:
                    continue
                current={price-base:(0,())}
                for l,r,data,floor in parts:
                    key=start+l,start+r,id(data)
                    if key not in cache:
                        w=weights[start+l:start+r]
                        tmp={}
                        for c,codes in sorted(data.items()):
                            if c-floor>cap:
                                continue
                            z=codes if not informed else codes==informed
                            vals=z@w
                            j=int(vals.argmin())
                            tmp[c-floor]=int(vals[j]),tuple(map(int,codes[j]))
                        cache[key]=dict(lower(tmp))
                    current=join(current,cache[key],cap)
                for c,answer in current.items():
                    if c not in best or answer[0]<best[c][0]:
                        best[c]=answer
            acc=join(acc,dict(lower(best)),cap)
        val,vec=min(acc.values())
        assert len(vec)==self.n
        return val,vec

    def price(self,d):
        """Least additional cost supporting this particular d, no pruning."""
        if len(d)!=self.n or not set(d)<={-1,0,1}:
            return INF
        total=0
        for start,stop,base,shapes in self.parts:
            best=INF
            for p,parts in shapes:
                for l,r,data,floor in parts:
                    target=np.array(d[start+l:start+r])
                    p+=min((c-floor for c,v in data.items() if (v==target).all(axis=1).any()),
                           default=INF)
                    if p>=best:
                        break
                best=min(best,p)
            total+=best-base
        return total


def field(folder,reader):
    pop=sample(folder,reader)
    assert len(pop)==43 and sum(len(a) for _,a,_,s in pop)==447
    sizes=defaultdict(int)
    for d,_,_,s in pop:
        sizes[d]+=len(s)
    assert dict(sizes)=={'sw078':1,'sw090':55,'sw091':30,'sw119':29,'sw133':1}
    game=Game(pop)
    assert game.base==63 and game.n==116
    return game


if __name__=='__main__':
    sample_game=field(*sys.argv[1:3])
    print('blocks',len(sample_game.pop),'minimum',sample_game.base,'decisions',sample_game.n)
    print('distinct runs',vectors.cache_info().currsize)
    for equal in (True,False):
        w,scale=weights(sample_game.pop,equal)
        for cap in (0,1,2,4,8,16):
            seen=[]
            for c in (0,1):
                coeff=[v*(int(s>0)-c) for v,s in zip(w,sample_game.signs)]
                score,d=sample_game.separate(coeff,cap)
                assert sample_game.price(d)<=cap
                seen.append(score)
            print('equal',int(equal),'budget',cap,'opening vs V,U',*seen,'scale',scale,flush=True)
