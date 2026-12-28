"""Prospective fixed design for M=144, free ends. No random draws."""
from fractions import Fraction as Q
from functools import cache
from itertools import pairwise, product
from pathlib import Path
from typing import NamedTuple
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
import refine

R, M, TARGET = Q(47,100), 144, Q(97,100)


class Row(NamedTuple):
    H: Q
    F: Q
    method: str
    weight: Q


class Design(NamedTuple):
    ratio: Q
    H: Q
    F: Q
    rows: tuple


def coarse(n,a,D,t):
    """Upper bound on passing pairs minus true changes for each true minority b."""
    alpha = 2*t/n
    C = Q((n-1)*(n-2),n)
    for b in range(n//2+1):
        cross = (a-b)*(n-a) if a>=b else (b-a)*a
        loss = (1-alpha)*(D==0 and b>0) + alpha*max(0,cross-D)
        yield t*(C-audit.reference(n,b))-loss


@cache
def sharp(word,j):
    """Exact maximum of passing pairs minus true changes, t=j/10."""
    n = len(word)
    majority = int(2*sum(word)>n)
    p = tuple(x ^ majority for x in word)
    a = sum(p)
    # (true ones, overlap, last true bit). Scale scores by 10n.
    table = {(0,0,0):0}
    if n>=2:
        table[1,p[0],1] = 0
    for left,right in pairwise(p):
        nxt = {}
        for (b,x,prev),mass in table.items():
            for new in range(min(1,n//2-b)+1):
                key = b+new, x+new*right, new
                diff = prev!=new
                delta = -2*j if diff==(left!=right) else -10*n*diff
                if key not in nxt or mass+delta>nxt[key]:
                    nxt[key] = mass+delta
        table = nxt
    out = [None]*(n//2+1)
    for (b,x,_),mass in table.items():
        same = sum(c*(c-1)//2 for c in (x,a-x,b-x,n-a-b+x))
        value = Q(mass+2*j*same,10*n)
        if out[b] is None or value>out[b]:
            out[b] = value
    return out


def options(w,bound):
    n,D = len(w),audit.changes(w)
    a = min(sum(w),n-sum(w))
    C = Q((n-1)*(n-2),n)
    J = refine.problem(n,R)[0]
    for j in range(11):
        t = Q(j,10)
        values = list(coarse(n,a,D,t))
        if bound=="sharp":
            exact = sharp(tuple(w),j)
            assert all(y<=z for y,z in zip(exact,values,strict=True))
            values = exact
        H = max(y+z for y,z in zip(J,values,strict=True))
        yield Row(H,D+t*(C-audit.reference(n,a)),"pair",t)
    pts = [(Q(b),y-(D==0 and b>0)) for b,y in enumerate(J)]
    for v,k in refine.lines(pts,Q(2)):
        assert all(k+v*b>=y for b,y in pts)
        yield Row(k+v*n,D+v*(n-a),"role",v)


def fit(blocks,bound="counts",method="combined"):
    if bound not in ("counts","sharp") or method not in ("pair","role","combined"):
        raise ValueError("Unknown design")
    def select(w):
        allowed = (r for r in options(w,bound) if method in ("combined",r.method))
        return min(allowed,key=lambda r:r.H-TARGET*r.F)
    rows = tuple(select(w) for w in blocks)
    H,F = M*audit.price(R)+sum(r.H for r in rows),sum(r.F for r in rows)
    if H>=F:
        raise ValueError("Abstain")
    return Design(H/F,H,F,rows)


def local(w,row):
    key = len(w),min(sum(w),len(w)-sum(w))
    return refine.tickets([w],{key:row})


def tickets(blocks,design):
    """Same ticket format as refine.tickets. Decisions can now depend on order."""
    for i,(w,row) in enumerate(zip(blocks,design.rows,strict=True)):
        for (kind,_,*fields),mass in local(w,row):
            yield (kind,i,*fields),mass


def exhaustive():
    checks = 0
    for n in range(1,7):
        words = list(product((0,1),repeat=n))
        for p in words:
            rows = list(options(p,"counts"))
            for k,row in enumerate(rows):
                true = [None]*(n//2+1)
                pool = list(local(p,row))
                assert sum(m for _,m in pool)==row.F
                for z in words:
                    passed = Q(0)
                    for (kind,_,i,j,*rest),weight in pool:
                        if (z[i]==j if kind=="role" else (z[i]!=z[j])==rest[0]):
                            passed += weight
                    b = min(sum(z),n-sum(z))
                    val = passed-audit.changes(z)
                    assert val+refine.burden(n,b,R)<=row.H
                    if true[b] is None or val>true[b]:
                        true[b] = val
                    checks += 1
                if row.method=="pair":
                    assert true==sharp(p,k)
    print("short proposal, truth and weight tests",checks)


def run(blocks):
    for bound in ("counts","sharp"):
        for method in ("pair","role","combined"):
            design = fit(blocks,bound,method)
            mass = [Q(0)]*len(blocks)
            role = Q(0)
            for (kind,i,j,k,*rest),weight in tickets(blocks,design):
                w = blocks[i]
                assert weight>0
                if kind=="role":
                    assert w[j]==k and not rest
                    role += weight
                else:
                    assert kind=="pair" and (w[j]!=w[k])==rest[0]==(j+1==k)
                mass[i] += weight
            assert mass==[r.F for r in design.rows] and sum(mass)==design.F
            q = design.ratio
            d = audit.cost(q)
            assert 20*q**d<=1<20*q**(d-1)
            print(bound,method,"H F",float(design.H),float(design.F),"draws",d,
                  "risks",float(q**(d-1)),float(q**d),"expected roles and endpoints",
                  float(d*role/design.F),float(d*(2-role/design.F)),flush=True)


if __name__=="__main__":
    exhaustive()
    run([w for group in audit.load(Path(sys.argv[1])).values() for w in group])
