"""An upper bound and a realizable risk when the unit slot cap can fail."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from independent import read, changes, SCALE, undominated
from endpoint_check import extrema

BAD = -(2**55)
DESIGNS = ((4,32,13),(2,31,20))


def profiles(word,E,b,packet):
    # For packet=True the b extras are repeats of one inserted bit.
    # Otherwise drop up to b extras before bounding the change count.
    n=len(word)
    plus,minus=extrema(word,1),extrema(word,-1)
    j=plus//3
    assert np.array_equal(j,(minus+2)//3)
    smin=plus-3*j
    smax=3*j-minus
    f0,f1=np.nonzero(np.indices(j.shape).sum(axis=0)<=E)
    s=np.r_[smin[f0,f1],smax[f0,f1]][:,None].astype(np.int64)
    e=np.tile(f0+f1,2)
    k=np.tile(sum(word)+f0-f1,2)[:,None]
    j=np.tile(j[f0,f1],2)[:,None].astype(np.int64)
    assert np.all((s+j)%2==0)
    A=k+(j+s)//2
    B=n-k+(j+2-s)//2
    m=np.arange(n+2+b,dtype=np.int64)[None,:]
    size=n+m
    out=np.full((min(n,E)+1,n+2+b),BAD,dtype=np.int64)
    best=np.full((len(s),n+2+b),BAD,dtype=np.int64)
    for bit in ((0,1) if packet else (0,)):
        # u counts ordinary inserted ones in a packet construction, all
        # inserted ones for an upper bound on the gain.
        ordinary=m-b if packet else m
        extra=b*bit if packet else 0
        margin=0 if packet else b
        left=bit if packet else 0
        right=ordinary-1+bit if packet else m
        free_l=np.maximum(0,ordinary-B-margin)
        free_r=np.minimum(ordinary,A+margin)
        center=np.clip(size//2-k-extra,free_l,free_r)
        center=np.clip(center,left,right)
        for step in (-2,-1,0,1,2):
            u=np.clip(center+step,left,right)
            a=k+u+extra
            v=ordinary-u
            ones=np.maximum(u-k-margin+(j-s)//2,2*(u-k-margin)-2)
            zeros=np.maximum(v-(n-k)-margin+(j+s-2)//2,2*(v-(n-k)-margin)-2)
            edges=np.maximum(j,np.maximum(ones,zeros))
            reward=(2*SCALE*a*(size-a))//size-SCALE*edges
            if packet:
                reward[:,:b+1]=BAD
            np.maximum(best,reward,out=best)
    np.maximum.at(out,e,best)
    return np.maximum.accumulate(np.maximum.accumulate(out,axis=0),axis=1)


def update(dest,src,tile,before,buf):
    interesting=np.ones_like(tile,dtype=bool)
    interesting[1:] &= tile[1:]>tile[:-1]
    interesting[:,1:] &= tile[:,1:]>tile[:,:-1]
    interesting &= tile>BAD
    if before is not None:
        # Last column is extended by the at-most rule.
        interesting[:,:-1] &= tile[:,:-1]>before
        interesting[:,-1] &= tile[:,-1]>before[:,-1]
    for e,m in zip(*np.nonzero(interesting)):
        if e>=dest.shape[-2] or m>=dest.shape[-1]:
            continue
        write=dest[...,e:,m:]
        w,h=write.shape[-2:]
        tmp=buf[:write.shape[0],:w,:h]
        np.add(src[...,:w,:h],tile[e,m],out=tmp)
        np.maximum(write,tmp,out=write)


def benefit(words,E,M,b):
    # Rows 0..b hold relaxations, final row requires one packet.
    base=np.zeros((b+2,E+1,M+1),dtype=np.int64)
    base[-1]=BAD
    buf=np.empty_like(base)
    for word in words:
        new=np.full_like(base,BAD)
        before=None
        for r in range(b+1):
            t=profiles(word,E,r,False)
            if r==0:
                update(new,base,t,None,buf)
            else:
                update(new[r:b+1],base[:b+1-r],t,before,buf)
            before=t
        p=profiles(word,E,b,True)
        update(new[-1:],base[:1],p,None,buf)
        base=new
    assert np.all(np.diff(base[:b+1],axis=0)>=0)
    assert np.all(base[-1]<=base[b])
    return base


def brute_one(word,b):
    n=len(word)
    shape=(n+1,n+2+b)
    all_cases=np.full(shape,BAD,dtype=np.int64)
    restricted=all_cases.copy()
    # Enumerate ordinary slots, then put up to b more bits after the
    # first in occupied slots. Include mixed packets for the upper check.
    for ordinary in product(((),(0,),(1,)),repeat=n+1):
        possible=[i for i,v in enumerate(ordinary) if v]
        for extra in range(b+1):
            for indices in product(possible,repeat=extra):
                if tuple(sorted(indices))!=indices:
                    continue
                for values in product((0,1),repeat=extra):
                    added=list(ordinary)
                    for i,y in zip(indices,values):
                        added[i]+=(y,)
                    m=len(possible)+extra
                    packet=(extra==b and len(set(indices))==1 and
                            len(set(added[indices[0]]))==1)
                    for v in product((0,1),repeat=n):
                        e=sum(x!=y for x,y in zip(v,word))
                        final=sum((slot+(x,) for slot,x in zip(added,v)),())+added[-1]
                        a=sum(final)
                        val=2*SCALE*a*(n+m-a)//(n+m)-SCALE*changes(final)
                        all_cases[e,m]=max(all_cases[e,m],val)
                        if packet:
                            restricted[e,m]=max(restricted[e,m],val)
    def cum(tile):
        return np.maximum.accumulate(np.maximum.accumulate(tile,axis=0),axis=1)
    assert np.all(cum(all_cases)<=profiles(word,n,b,False))
    assert np.array_equal(cum(restricted),profiles(word,n,b,True))


def validate():
    for n in range(1,4):
        for word in product((0,1),repeat=n):
            for b in (1,2):
                brute_one(word,b)
    print('14 words checked with 1 or 2 extra items',flush=True)


def pass_chance(design,e,m,b):
    d,x,y=design
    f=lambda r: 1-Q(y,1000)+Q(y,1000*d**r)
    a=min(b,max(0,m-1))
    return (1-Q(x,1000))**e * (f(1)**(m-a-1)*f(a+1) if m else 1)


def worst(table,design,b,blocks):
    assert np.all(np.diff(table,axis=1)>=0)
    pairs=[]
    for e,r in enumerate(table):
        if r[-1]+blocks<=0:
            continue
        assert np.all((r>=0)|(r+blocks<=0))
        m=int(np.flatnonzero(r>=0)[0])
        pairs.append((pass_chance(design,e,m,b),e,m))
    return max(pairs)


def run(words):
    E,M=104,322
    # In a singleton append 263 zeros then 263 ones, matching first
    # packet role to the original. One added change. Final balance 264:263.
    assert any(len(v)==1 for v in words)
    observed=sum(changes(v)-Q(2*sum(v)*(len(v)-sum(v)),len(v)) for v in words)
    final=observed+1-Q(2*264*263,527)
    assert final<0
    print('one unlimited slot, 526 omissions',float(final),flush=True)
    pending=set(DESIGNS)
    for b in range(1,7):
        result=benefit(words,E,M,b)
        assert np.flatnonzero(result[0,0]>=0)[0]==M
        for design in DESIGNS:
            if design not in pending:
                continue
            d,x,y=design
            upper,e,m=worst(result[b],design,b,len(words))
            lower,i,j=worst(result[-1],design,b,len(words))
            assert j>b and i<=E
            conservative=pass_chance(design,E+1,0,b)
            tail=pass_chance(design,0,M+1,b)
            assert max(conservative,tail)<=upper
            assert lower<=upper
            status='undecided'
            if 20*upper<=1:
                status='safe'
            if 20*lower>1:
                status='unsafe'
                pending.remove(design)
            gain=int(result[-1,i,j])
            print('q=1/'+str(d),'extra',b,status,'upper',float(upper),e,m,
                  'witness',float(lower),i,j,'score upper',float(Q(-gain,SCALE)),flush=True)
        if not pending:
            break


if __name__=='__main__':
    validate()
    words,_=read(Path(sys.argv[1]),Path(sys.argv[2]))
    run(words)
