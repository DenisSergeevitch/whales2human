"""Try to break both inequalities by direct enumeration."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product, combinations
from pathlib import Path
from random import Random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import refine


def direct(word):
    # Shuffle expectation by counting all pairs instead of using role totals.
    return Q(2*sum(x!=y for x,y in combinations(word,2)), len(word))


def minority(w):
    return min(sum(w),len(w)-sum(w))


def check_insertions():
    count = 0
    worst = {}
    for n in range(1,8):
        for m in range(4):
            keep = list(combinations(range(n+m),n))
            for z in product(range(2),repeat=n+m):
                baseline = direct(z)-audit.changes(z)
                for seq in keep:
                    w = tuple(z[i] for i in seq)
                    key = (n,minority(w),m)
                    y = baseline+audit.changes(w)
                    worst[key] = max(y,worst.get(key,y))
                    count += 1
    print("ordered completions",count)
    failures = 0
    for (n,b,m),y in worst.items():
        for r in audit.GRID:
            effective = y-m*audit.price(r)
            assert effective <= refine.burden(n,b,r)
            for a in range(n//2+1):
                t,h,_ = audit.terms(n,a,r)
                failures += effective > h-t*Q((n-1)*(n-2),n)+t*audit.reference(n,b)
    # This failed line motivated the discrete revision. At n=2 both
    # proposed credits can be the same, while retained truth is mixed.
    t,h,f = audit.terms(2,0,Q(1,2))
    assert failures and h+t == Q(3,4) < direct((0,1))
    print("failed original line, grouped violations",failures)
    # Independent optimization over all count and budget choices up to 2n.
    for n in range(1,11):
        for b in range(n//2+1):
            values = []
            for m in range(2*n+1):
                values.append(max(audit.reference(n+m,b+x)-int(b==0 and x>0)
                                  for x in range(m+1)))
            for r in audit.GRID:
                assert refine.burden(n,b,r)==max(v-audit.price(r)*m for m,v in enumerate(values))


def agreement(proposal,truth):
    # Passing comparisons, including their sign, are a subset of the
    # comparisons favorable under the truth. Check the claimed inequality
    # without using either of the algebraic mass simplifications.
    n=len(truth)
    near=far=members=0
    majority = int(sum(proposal)*2>n)
    for i,x in enumerate(proposal):
        members+=int(x==truth[i]==majority)
        for j in range(i+1,n):
            if j==i+1:
                near+=int(x!=proposal[j] and truth[i]!=truth[j])
            else:
                far+=int(x==proposal[j] and truth[i]==truth[j])
    return near,far,members


def check_tickets():
    total=0
    grouped=set()
    for n in range(1,7):
        words=list(product(range(2),repeat=n))
        for p,w in product(words,repeat=2):
            total+=1
            near,far,members=agreement(p,w)
            grouped.add((n,minority(p),minority(w),near-audit.changes(w),far-near,members))
    print("proposal truth pairs and distinct inequalities",total,len(grouped))
    # Coefficients and bounds depend on this group only. Test all slopes
    # at all 101 prices including the primary optimum.
    for r in audit.GRID:
        for n,b,j,loss,diff,members in grouped:
            t,h,f=audit.terms(n,b,r)
            burden=refine.burden(n,j,r)
            for row in refine.options(n,b,r):
                for H,_,kind,u in row:
                    extra=Q(2*diff,n)*u if kind=='pair' else members*u
                    assert loss+extra+burden <= H
    print("all corrected inequalities passed")
    tickets = list(audit.public_tickets([(1,0,1)],Q(1)))
    assert len(tickets)==3
    assert len(audit.sample(tickets,10,Random(9)))==10
    assert audit.cost(Q(1)) is None and audit.cost(Q(1,20))==1


if __name__=="__main__":
    check_insertions()
    check_tickets()
