"""Small direct products. Enumerate complete global possibilities at each split."""
from functools import cache
from itertools import product
from pathlib import Path
from random import Random
import runpy

s=runpy.run_path(str(Path(__file__).with_name('sequential.py')))


def brute(data,cap,follow):
    all_cases=[((x,y), (d1,d2), p+q) for (x,(p,d1)),(y,(q,d2)) in
               product(*[t.items() for t in data]) if p+q<=cap]
    questions=[(i,b) for i,t in enumerate(data) for b in range(max(t).bit_length())]
    @cache
    def play(state):
        here=[all_cases[j] for j in state]
        if not any(p<=follow for _,_,p in here):
            return 0
        if len(set(target for _,target,_ in here))==1:
            return 0
        profits=[]
        for i,b in questions:
            yes=frozenset(j for j in state if all_cases[j][0][i]&(1<<b))
            no=state-yes
            if yes and no:
                profits.append(1+max(play(yes),play(no)))
        return min(profits)
    return play(frozenset(range(len(all_cases))))


def draw(rng):
    n=rng.randrange(2,4)
    facts=rng.sample(range(2**n),rng.randint(2,2**n))
    return {v:(0 if j==0 else rng.randrange(3),rng.randrange(3))
            for j,v in enumerate(facts)}


def main():
    rng=Random(34651)
    trivial={0:(0,0)}
    strict=0
    for _ in range(120):
        data=[draw(rng),draw(rng)]
        cap=rng.randrange(4)
        summaries=[]
        for t in data:
            depth=s['engine'](t)
            exact={}
            for c in range(cap+1):
                for a in range(c+1):
                    v=depth(c,a)
                    assert v==brute([t,trivial],c,a)
                    exact[c,a]=v
            summaries.append((exact[cap,cap],exact,0))
        lo,hi=s['aggregate'](summaries,cap)
        actual=brute(data,cap,cap)
        assert max(lo)<=actual<=hi
        strict+=int(actual<hi)
    print('120 shared-budget products bracketed, local depths exact, strict savings',strict)


if __name__=='__main__':
    main()
