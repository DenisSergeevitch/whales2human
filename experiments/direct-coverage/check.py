"""Independent certificates and tiny exhaustive tests for T-3387."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from random import Random
import runpy
import sys

here = Path(__file__).parent
main = runpy.run_path(str(here/'coverage.py'))
table = runpy.run_path(str(here/'recount.py'))['table']


def feasible(a,b,v):
    # Extreme possible emission differences. Work directly in rational ms.
    def limits(x,y):
        q, r = y[0]-x[1], y[1]-x[0]
        return q-F(v,1500)*abs(q), r+F(v,1500)*abs(r)
    (x,y),(u,w) = [limits(a[k],b[k]) for k in (1,2)]
    return max(x,u) <= min(y,w)


def hand():
    comp = main['compatible']
    for sign in (-1,1):
        zero = (0,(0,0),(0,0))
        for diff in (-1,0,1):
            a, b = 299*sign, (301+diff)*sign
            end = (0,(a,a),(b,b))
            assert comp(zero,end,5) == feasible(zero,end,5) == (diff <= 0)
    assert not comp(zero,(0,(1,1),(-1,-1)),5)
    assert comp(zero,(0,(-1,1),(-1,1)),5)
    # Extra width only on the early side. Unavailable marks cannot substitute.
    opts = main['options'](F(8000),(1,0),[(F(7998),2,0),(F(8000),1,0)],
                           [10]*100,0,5,1,{(2,0)})
    assert opts[:-1] == [(F(15997,2),F(16001,2),0)]
    print('hand: signed equality, strict sides, reversal, zero and extra width passed')


def tiny():
    rng = Random(3387)
    tally = [0,0,0,0]
    for _ in range(120):
        states = []
        for i in range(rng.randint(2,5)):
            a = 100*i
            x, y = a+rng.randrange(-5,6), a+rng.randrange(-5,6)
            def choices(z):
                out = [(z-1,z+1,0),(z-rng.randint(2,12),z+1,1)]
                if rng.random() < .15:
                    out.insert(0,(z-2,z,0))
                return out
            raw = [(u[2]+w[2],u,w) for u,w in product(choices(x),choices(y))]
            states.append(sorted(raw))
        v = rng.choice([5,10])
        bad = main['conflicts'](states,v)
        for i,j in combinations(range(len(states)),2):
            assert bad.get((i,j),set()) == {
                (k,l) for k,a in enumerate(states[i]) for l,b in enumerate(states[j])
                if not feasible(a,b,v)}
        sol,_ = main['solve'](states,bad)
        cost = None if sol is None else sum(s[j][0] for s,j in zip(states,sol))
        best = min((sum(states[i][j][0] for i,j in enumerate(pick))
                    for pick in product(*(range(len(s)) for s in states))
                    if all((pick[i],pick[j]) not in blocks for (i,j),blocks in bad.items())),
                   default=None)
        assert cost == best
        tally[3 if best is None else min(best,2)] += 1
    print('120 full enumerations by zero / one / two or more / infeasible:', *tally)


def witness(pairs,pool,depth,v,extra,exclude,scale,states,pick):
    # Reconstruct every selected option from the catalogue without the
    # main reader's bisection, dominance test or rounding.
    occupied = {p[0][k:k+2] for p in pairs for k in [0,2]}
    for (key,a,b),ss,j in zip(pairs,states,pick):
        out = [ss[j][0]]
        for side,t in enumerate((a,b)):
            lo,hi,c = ss[j][side+1]
            lo,hi = F(lo,scale),F(hi,scale)
            z = min(1000*(1+F(float(depth[side][i]))) + v*(abs(t-i*100)+F(1,2))
                    for i in (int(t/100),int(t/100)+1))
            start = t-F(1,2)-2*z/(1500-v)
            end = t+F(1,2)
            own = key[2*side:2*side+2]
            if c:
                assert (lo,hi) == (start,end)
            else:
                assert any(max(start,u-F(1,2)-(extra if (k,l)==own else 0)) == lo
                           and min(end,u+F(1,2)) == hi for u,k,l in pool[side]
                           if not exclude or (k,l)==own or (k,l) not in occupied)
            out.append((lo,hi))
        yield out


def all_free(row,pool,depth,v,extra,forbid):
    # Deliberately allow even wholly clipped candidate windows to be
    # checked first. Keep every nonempty intersection including duplicates.
    key,a,b = row
    options = []
    for side,t in enumerate((a,b)):
        own = key[2*side:2*side+2]
        d = min(F(float(depth[side][i]))*1000+1000+v*(abs(t-i*100)+F(1,2))
                for i in range(t//100,t//100+2))
        low, high = t-F(1,2)-2*d/(1500-v), t+F(1,2)
        allowed = []
        for u,k,l in pool[side]:
            if (k,l) in forbid and (k,l)!=own:
                continue
            x = max(low,u-F(1,2)-(extra if (k,l)==own else 0))
            y = min(high,u+F(1,2))
            if y >= x:
                allowed.append((x,y))
        assert allowed
        options.append(allowed)
    return [(0,x,y) for x,y in product(*options)]


def run(folder):
    hand()
    tiny()
    depth = main['pressure'](folder)
    new = table(folder)
    for episode,(pairs,pool,_) in enumerate(main['source']['rebuild'](folder),1):
        assert (pairs,pool) == next(new)
        for v,extra,exclude in product((5,10),(0,1),(False,True)):
            scale,states = main['states_for'](pairs,pool,depth,v,extra,exclude)
            bad = main['conflicts'](states,v)
            pick,_ = main['solve'](states,bad)
            chosen = list(witness(pairs,pool,depth,v,extra,exclude,scale,states,pick))
            assert all(feasible(x,y,v) for x,y in combinations(chosen,2))
            cost = sum(x[0] for x in chosen)
            used,pack = set(),[]
            forbid = {p[0][s:s+2] for p in pairs for s in [0,2]} if exclude else set()
            for i,j in sorted(bad):
                if i in used or j in used or (0,0) not in bad[i,j]:
                    continue
                free = [all_free(pairs[k],pool,depth,v,extra,forbid) for k in (i,j)]
                if not any(feasible(x,y,v) for x,y in product(*free)):
                    used.update((i,j))
                    pack.append(main['label'](pairs[i][0])+'--'+main['label'](pairs[j][0]))
            print(episode,v,extra,int(exclude),'upper',cost,'disjoint lower',len(pack),*pack)
            assert len(pack) == cost


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    run(Path(sys.argv[1]))
