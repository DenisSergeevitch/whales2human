"""Replay game certificates using integer payoffs and rational mixtures."""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import json
import runpy
import sys

api=runpy.run_path(str(Path(__file__).with_name('game.py')))
field,weights,conditions,separate,decode,upper,compact=(api[x] for x in
    ('field','weights','conditions','separate','decode','upper','compact'))


def check(g,w,cap,row):
    mix=[(m,c,decode(s)) for m,c,s in row['mixture']]
    assert all(type(m) is int and type(c) is int for m,c,d in mix)
    costs=[g.price(d) for _,c,d in mix]
    assert max(costs)<=cap and min(costs)>=0
    assert all(type(t) is int for t in row['policy'])
    lo=min(v for v,c,d in separate(g,w,row['policy'],cap))
    hi=upper(mix,w)
    assert lo<=hi
    assert lo==F(row['lower']) and hi==F(row['upper'])
    return lo,hi


def simplify(g,w,cap,row):
    """Optional. Look for an exact rational policy matching the upper bound."""
    hi=F(row['upper'])
    q,*vec=row['policy']
    for bound in (100,1000,20000,200000,1000000):
        small=[F(x,q).limit_denominator(bound) for x in vec]
        d=lcm(*(x.denominator for x in small))
        if d*sum(w)>=2**60:
            continue
        policy=compact([int(x*d) for x in small],d)
        lo=min(v for v,c,s in separate(g,w,policy,cap))
        if lo==hi:
            return dict(row,lower=str(lo),policy=policy)
    return row


def scores(g,w,cap,policy):
    known=min(F(g.separate(w,cap,u)[0],sum(w)) for u in (1,-1))
    q,*numerators=policy
    rounded=[int(2*p>=q) for p in numerators]
    simple=[[1]*g.n,[0]*g.n,[int(x>0) for x in g.signs],[int(x<0) for x in g.signs]]
    vals=[min(v for v,c,d in separate(g,w,[1]+guess,cap))
          for guess in [rounded]+simple]
    return known,vals


def run(folder,reader,source,dest=None):
    book=json.loads(Path(source).read_text())
    root=field(folder,reader)
    seen=set()
    exact=0
    print('panel E base n lower upper informed rounded best_simple alwaysU alwaysV opening reverse')
    for name,g,equal,caps in conditions(root):
        w,_=weights(g.pop,equal)
        last_lo=last_info=last_hi=F(2)
        for cap in caps:
            tag=f'{name}-{cap}'
            seen.add(tag)
            if dest:
                book[tag]=simplify(g,w,cap,book[tag])
            row=book[tag]
            lo,hi=check(g,w,cap,row)
            known,vals=scores(g,w,cap,row['policy'])
            if name=='equal' and cap==0:
                assert vals[3]==F(-2499,15950)
            if name=='pooled' and cap==0:
                assert vals[3]==F(-8,29)
            assert lo<=last_hi and hi<=last_hi+F(1,10**6)
            assert lo<=last_lo+F(1,10**6) and known<=last_info
            assert lo<=known and max(vals)<=hi
            last_lo,last_hi,last_info=lo,hi,known
            exact+=int(lo==hi)
            state='unresolved' if hi-lo>=F(1,10**6) else ''
            print(name,cap,g.base,g.n,lo,hi,known,vals[0],max(vals[1:]),*vals[1:],
                  *([state] if state else []),flush=True)
    assert seen==set(book)
    print('exact',exact,'of',len(book))
    if dest:
        Path(dest).write_text(json.dumps(book,sort_keys=True,separators=(',',':'))+'\n')


if __name__=='__main__':
    run(*sys.argv[1:])
