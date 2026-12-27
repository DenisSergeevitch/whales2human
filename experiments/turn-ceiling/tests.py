"""Enumerate partitions without a shared label map or path optimization."""
from fractions import Fraction as F
from itertools import permutations,product
from pathlib import Path
from random import Random
import runpy

audit=runpy.run_path(str(Path(__file__).with_name('verify.py')))
api=audit['api']
Game,weights,upper,decode=(api[x] for x in ('Game','weights','upper','decode'))


def partitions(n,prefix=(0,)):
    if len(prefix)==n:
        yield prefix
    else:
        for x in range(max(prefix)+2):
            yield from partitions(n,prefix+(x,))


def edits(view,z):
    symbols=sorted(set(view))
    ix=list(map(symbols.index,view))
    return min(sum(w!=m[i] for i,w in zip(ix,z))
               for m in permutations(range(max(max(z)+1,len(symbols))),len(symbols)))


def brute(a,b,signs):
    out={}
    for z in partitions(len(a)):
        cost=edits(a,z)+edits(b,z)
        d=tuple((z[i]==z[i-2])-(z[i]==z[i-1]) for i in sorted(signs))
        out[d]=min(out.get(d,cost),cost)
    return out


def check(a,b,s,cap):
    def make(x,y):
        return Game([('d',x,y,s)])
    data=brute(a,b,s)
    best=min(data.values())
    game=make(a,b)
    flip=make(b,a)
    rename=make([44-i for i in a],[3*i+7 for i in b])
    assert best==game.base==flip.base==rename.base
    for d in product((-1,0,1),repeat=len(s)):
        for g in (game,flip,rename):
            if d in data:
                assert g.price(d)==data[d]-best
            else:
                assert g.price(d)>2*len(a)
    w,total=weights(game.pop)
    strategies=[d for d,cost in data.items() if cost<=best+cap]
    row=api['optimize'](game,w,cap)
    lo,hi=audit['check'](game,w,cap,row)
    q,*p=row['policy']
    exact=min(F(sum((v-c*q)*x for v,x in zip(p,d)),q*total)
              for d in strategies for c in (0,1))
    assert exact==lo and lo<=hi<lo+F(1,10**6)
    mix=[(m,c,decode(d)) for m,c,d in row['mixture']]
    assert all(d in strategies for m,c,d in mix)
    # The best response to a fixed mixture has a binary optimum.
    value=max(F(sum(m*sum((v-c)*x for v,x in zip(guess,d)) for m,c,d in mix),
                total*sum(m for m,c,d in mix)) for guess in product((0,1),repeat=len(s)))
    assert value==hi
    informed=min(min(d.count(1),d.count(-1)) for d in strategies)
    assert informed==min(game.separate(w,cap,k)[0] for k in (1,-1))
    assert lo<=F(informed,total)
    return lo,hi,F(informed,total)


def main():
    rng=Random(34453)
    gaps=0
    for _ in range(120):
        n=rng.randint(3,6)
        a=tuple(rng.randrange(3) for i in range(n))
        b=tuple(rng.randrange(3) for i in range(n))
        s={j:rng.choice([-1,1]) for j in range(2,n)}
        lo,hi,known=check(a,b,s,rng.randrange(3))
        gaps+=known>hi
    print('enumerations 120, exchanges 120, renamings 120, informed strictly better',gaps)
    for z in ((0,0,0),(0,1,0),(0,1,1),(0,1,2)):
        assert check(z,z,{2:1},0)==(0,0,0)
    example=check((0,1,0),(0,1,1),{2:1},0)
    assert example==(F(-1,2),F(-1,2),F(0))
    assert check((0,1,0,1),(0,0,1,1),{2:1,3:-1},0)
    print('zero information, opposite winners, ties passed')
    print('one disputed answer, lower upper informed',*example)


if __name__=='__main__':
    main()
