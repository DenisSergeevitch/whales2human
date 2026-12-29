"""Recover the hidden transition using a representative role audit.

The identities work for any square full-rank reported pair kernel.
The example matrices here have order three. No reported Markov assumption.
"""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from construct import (IX, I, PI, BASE, mul, inv, lin, minimum, det,
                       diagonal, pair, norm)


def row(v,m):
    return tuple(sum(v[i]*m[i][j] for i in IX) for j in IX)


def identify(q,c,h,alpha,confusion):
    """Exact compatible tables only. Confusion rows are true, columns reported."""
    retain = row(alpha,inv(confusion))
    r = tuple(tuple(retain[j]*confusion[j][i]/alpha[i] for j in IX) for i in IX)
    u = mul(c,inv(q))
    w = lin((1,I),(-1,u),(1,mul(mul(u,h),inv(q))))
    p = mul(mul(inv(r),w),r)
    return r,w,p


def check_case(pi,p,gap,marks):
    joint = tuple(row(pi,m) for m in marks)
    retention = sum(map(sum,joint))
    alpha = tuple(sum(v)/retention for v in joint)
    r = tuple(tuple(x/sum(v) for x in v) for v in joint)
    confusion = tuple(tuple(v/sum(group) for v in group) for group in zip(*joint))
    m = [mul(inv(lin((1,I),(-1,gap))),u) for u in marks]
    k = tuple(tuple(sum(a[i]) for a in m) for i in IX)
    b = tuple(tuple(sum(a[i]) for a in marks) for i in IX)
    q = mul(r,k)
    c = mul(r,b)
    triples = [mul(mul(r,a),k) for a in m]
    h = lin(*[(1,a) for a in triples])
    rr,w,pp = identify(q,c,h,alpha,confusion)
    assert rr == r and pp == p and det(q) and minimum(q) > 0
    for old,table in zip(marks,triples):
        # Individual marked operators, including dependence on the starting state.
        assert mul(mul(inv(r),mul(c,inv(q))),mul(mul(table,inv(q)),r)) == old
    return q,c,h,alpha,w


def control_cases():
    # Retention and labeling depend on endpoints. Uniform true occupancy.
    pi = (F(1,3),)*3
    p = lin((F(1,10),((6,3,1),(1,6,3),(3,1,6))))
    assert row(pi,p) == pi
    for g in (0,1,2):
        gap = tuple(tuple(p[i][j]*F(1+(i+2*j+g)%3,8) for j in IX) for i in IX)
        for d in (1,2,3):
            marks = []
            for k in IX:
                def label(i,j):
                    error = F(d+i,50)
                    return 1-2*error if k == j else error
                marks.append(tuple(tuple((p[i][j]-gap[i][j])*label(i,j)
                                         for j in IX) for i in IX))
            yield pi,p,gap,marks


def controls():
    n = 0
    for pi,p,gap,marks in control_cases():
        q,c,h,alpha,w = check_case(pi,p,gap,marks)
        assert h != mul(q,q) and w != lin((1,I),(-1,mul(c,inv(q))),(1,c))
        a,b = I,I
        for _ in range(12):
            a,b = mul(a,p),mul(b,w)
            assert sum(a[i][i]-b[i][i] for i in IX) == 0
        n += 1
    print("non-Markov reported controls with equal true shares",n)
    print("exact operator recovery and equal traces at lags 1 through 12")


def margin():
    total = 0
    for family in ("A","B"):
        for d in (10,100,1000,10000):
            for mode in (["none","quarter","edge"] if family=="A" else ["none","quarter"]):
                err = F(1,d)
                _,_,_,models = pair(err,family,mode)
                for p,gap,marks,r in models:
                    q,c,h,alpha,w = check_case(PI,p,gap,marks)
                    delta = max(err*(1-x)/((1-err)*x) for x in alpha)
                    assert delta < F(1,2) and norm(lin((1,r),(-1,I))) <= 2*delta
                    penalty = min(sum(abs(x-t) for x in PI) for t in PI)
                    limit = 2*delta*penalty/(1-2*delta)
                    a,b = I,I
                    for _ in range(8):
                        a,b = mul(a,p),mul(b,w)
                        assert abs(diagonal(a)-diagonal(b)) <= limit
                        total += 1
                    if family == "A":
                        t = sum(w[i][i] for i in IX)-1
                        assert abs(det(w))*(1-diagonal(BASE)) < abs(t-1)*2*limit
    print("weighted diagonal comparisons within margin",total)


if __name__ == "__main__":
    controls()
    margin()
