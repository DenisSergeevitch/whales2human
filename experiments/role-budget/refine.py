"""Discrete envelopes for incomplete sequences. All reported risks are rational."""
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from math import ceil
from functools import cache

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit

ZERO = Q(0)
ONE = Q(1)


def burden(n, b, r, interior=False):
    """Minimum role count b. Inserting that role helps up to balance."""
    if n == 1 and interior:
        return Q(0)
    m0 = max(0, (2*(n-b))//(1+r)-n)
    best = audit.reference(n, b)
    for m in {m0, m0+1}:
        if 0 < m <= n-2*b:
            best = max(best, audit.reference(n+m, b+m)-audit.price(r)*m-(1+interior)*(b == 0))
    return best


def lines(points, limit):
    """Lines above all points whose slopes are breakpoints or endpoints."""
    top = []
    for x, y in points:
        while len(top) > 1:
            (a,b), (c,d) = top[-2:]
            if (d-b)*(x-c) > (y-d)*(c-a):
                break
            top.pop()
        top.append((x,y))
    out = [(ZERO, max(y for x,y in top)), (limit, max(y-limit*x for x,y in top))]
    for (x,y), (a,b) in zip(top,top[1:]):
        slope = (b-y)/(a-x)
        if 0 < slope < limit:
            out.append((slope, y-slope*x))
    return out


@cache
def problem(n, r, interior=False):
    vals = [burden(n,b,r,interior) for b in range(n//2+1)]
    pairs = lines([(audit.reference(n,b), y) for b,y in enumerate(vals)], ONE)
    roles = lines([(Q(b), y) for b,y in enumerate(vals)], Q(2))
    return vals, pairs, roles


def options(n, b, r, interior=False):
    """(H without price, F without the switch count, kind, coefficient)."""
    vals, pairs, roles = problem(n,r,interior)
    C = Q((n-1)*(n-2), n)
    h = audit.reference(n,b)
    t = audit.terms(n,b,r)[0]
    k = max(y-t*audit.reference(n,j) for j,y in enumerate(vals))
    fixed = (k+t*C, t*(C-h), 'pair', t)
    pair = [(k+t*C, t*(C-h), 'pair', t) for t,k in pairs]
    unary = [(k+v*n, v*(n-b), 'role', v) for v,k in roles]
    return [fixed], pair, unary


def describe(blocks):
    return [(len(w), min(sum(w), len(w)-sum(w)), audit.changes(w)) for w in blocks]


def fit(blocks, budgets, kinds=('fixed','pair','role','combined'), interior=False):
    # The search proposes a design in floating point. Rebuild the best
    # candidates exactly before using them to bound risk or cost.
    desc = describe(blocks)
    counts = Counter((n,b) for n,b,s in desc)
    S = sum(s for n,b,s in desc)
    winners = {}
    last = {}
    for r in audit.GRID:
        candidates = {key:options(*key,r,interior) for key in counts}
        for style in kinds:
            j = ('fixed','pair','role','combined').index(style)
            rows = []
            for key, cnt in counts.items():
                a = candidates[key]
                pool = a[j] if j != 3 else a[1]+a[2]
                rows.append((key,cnt,[(float(H),float(f),i) for i,(H,f,_,_) in enumerate(pool)],pool))
            # For q=1 the largest covered M uses the smallest H-F.
            seed = [min(pool, key=lambda a:a[0]-a[1]) for _,_,_,pool in rows]
            excess = S+sum(cnt*(v[1]-v[0]) for (_,cnt,_,_),v in zip(rows,seed))
            covered = ceil(excess/audit.price(r))-1
            if style not in last or covered > last[style][0]:
                last[style] = covered, r
            for M in budgets:
                if covered < M:
                    continue
                q = 1.
                for iteration in range(50):
                    H, F, ids = float(M*audit.price(r)), float(S), []
                    for key,cnt,table,pool in rows:
                        h,f,i = min(table,key=lambda a:a[0]-q*a[1])
                        H += cnt*h
                        F += cnt*f
                        ids.append(i)
                    ratio = H/F
                    if q-ratio < 1e-13:
                        break
                    q = ratio
                else:
                    raise RuntimeError("fractional search did not converge")
                if ratio > winners.get((style,M), (2,))[0] + 1e-10:
                    continue
                design = {row[0]:row[3][i] for row,i in zip(rows,ids)}
                H = M*audit.price(r)+sum(cnt*design[key][0] for key,cnt in counts.items())
                F = S+sum(cnt*design[key][1] for key,cnt in counts.items())
                if (style,M) not in winners or H/F < winners[style,M][0]:
                    winners[style,M] = H/F,r,H,F,design
    return winners,last


def validate(blocks, M, answer, interior=False):
    ratio,r,H,F,design = answer
    total_H, total_F = M*audit.price(r), Q(0)
    for n,b,s in describe(blocks):
        h,f,mode,t = design[n,b]
        total_H += h
        total_F += f+s
        for j,y in enumerate(problem(n,r,interior)[0]):
            if mode == 'pair':
                slack = h - t*Q((n-1)*(n-2),n) + t*audit.reference(n,j)-y
            else:
                slack = h - t*(n-j)-y
            assert slack >= 0
    assert (total_H,total_F,total_H/total_F) == (H,F,ratio)


def tickets(blocks, design):
    """Each role check asks whether a named index has the proposed majority bit."""
    for k,word in enumerate(blocks):
        n = len(word)
        b = min(sum(word), n-sum(word))
        h,f,kind,t = design[n,b]
        if kind == 'pair':
            for i,j,diff,mass in audit.pair_weights(word,t):
                yield ('pair', k, i, j, diff), mass
        else:
            majority = int(2*sum(word)>n)
            for i,x in enumerate(word):
                if t and x == majority:
                    yield ('role', k, i, majority), t
                if i and x != word[i-1]:
                    yield ('pair', k, i-1, i, True), ONE


def show(blocks, budgets, kinds, interior=False):
    winners,last = fit(blocks, budgets, kinds, interior)
    print("family last_feasible any_attaining_r")
    for mode,(m,r) in last.items():
        print(mode,m,float(r))
    print("mode M r ratio draws expected_endpoints role_fraction")
    for (style,M), value in sorted(winners.items()):
        validate(blocks,M,value,interior)
        ratio,r,H,F,design = value
        pool = Counter()
        for item,weight in tickets(blocks, design):
            pool[item[0]] += weight
        assert sum(pool.values()) == F
        draws = audit.cost(ratio)
        assert 20*ratio**draws <= 1 < 20*ratio**(draws-1)
        if M == 144 and style == 'combined':
            wrong = [tuple(x ^ (i%2) for i,x in enumerate(w)) for w in blocks]
            pass_mass = Q(0)
            for item,weight in tickets(blocks,design):
                kind,b,i,j,*diff = item
                w = wrong[b]
                if (w[i] == j if kind=='role' else (w[i]!=w[j])==diff[0]):
                    pass_mass += weight
            print('primary H F powers at k-1 and k',float(H),float(F),
                  float(ratio**(draws-1)),float(ratio**draws))
            print('alternating errors: E and probability of success',
                  float(sum(audit.changes(w)-audit.reference(len(w),sum(w)) for w in wrong)),
                  float((pass_mass/F)**draws))
        share = pool['role']/F
        print(style,M,float(r),round(float(ratio),9),draws,round(float(draws*(2-share)),2),round(float(share),5))


if __name__ == '__main__':
    dates = audit.load(Path(sys.argv[1]))
    show([w for blocks in dates.values() for w in blocks],
         [0,72,144,200,229,230], ('fixed','pair','role','combined'))
    reduced = [w for d,blocks in dates.items() if d!='085a' for w in blocks]
    print('without 085a')
    show(reduced, [sum(map(len,reduced))//20], ('combined',))
