"""Independent reconstruction by quadratic resultants. Exact rational examples."""
from itertools import combinations, permutations
from math import isqrt
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from corners import (R,I,plus,minus,times,mul,solve,det,build,shifted,
                     measure,subsets)


# Polynomials in t, constant first.
def trim(a):
    while a and not a[-1]:
        a.pop()
    return a


def diff(a,b):
    return trim([(a[i] if i<len(a) else R(0))-(b[i] if i<len(b) else R(0))
                 for i in range(max(len(a),len(b)))])


def conv(a,b):
    out = [R(0)]*(len(a)+len(b))
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            out[i+j] += x*y
    return trim(out)


def gcd(items):
    a = []
    for b in items:
        while b:
            while len(a)>=len(b):
                a = diff(a,conv([R(0)]*(len(a)-len(b))+[a[-1]/b[-1]],b))
            a,b = b,a
    return [v/a[-1] for v in a]


def prod2(x,y):
    u,v = x
    p,q = y
    return conv(u,p),diff(conv(u,q),[-z for z in conv(v,p)]),conv(v,q)


def res(x,y):
    c,b,a = x
    f,e,d = y
    # Resultant of au^2+bu+c and du^2+eu+f.
    h = diff(conv(a,f),conv(c,d))
    i = diff(conv(a,e),conv(b,d))
    j = diff(conv(b,f),conv(c,e))
    return diff(conv(h,h),conv(i,j))


def directions(Z):
    # Bilinear polynomial (t,1) Z (u,1)' as a polynomial in u.
    a,b,c,d,bc,bd,cd = [([x[3],x[1]],[x[2],x[0]]) for x in Z]
    rows = []
    for x,y,z,w in [(a,bc,b,c),(a,bd,b,d),(a,cd,c,d),(c,bd,b,cd),(d,bc,b,cd)]:
        rows.append([diff(p,q) for p,q in zip(prod2(x,y),prod2(z,w))])
    common = gcd(res(p,q) for p,q in combinations(rows,2))
    if len(common)!=3:
        raise ValueError("row axes not resolved by this check")
    C,B,A = common
    delta = B*B-4*A*C
    assert delta>0
    h = R(isqrt(delta.numerator),isqrt(delta.denominator))
    if h*h!=delta:
        raise ValueError("example checker supports rational roots only")
    roots = []
    for t in [(-B-h)/(2*A),(-B+h)/(2*A)]:
        vals = [trim([sum((v*t**i for i,v in enumerate(p)),R(0)) for p in row]) for row in rows]
        u = gcd(vals)
        assert len(u)==2
        roots.append((t,-u[0]/u[1]))
    return roots


def cov(m,k,j):
    return m[k,]*m[j,]-m[tuple(sorted([k,j]))]


def alarms(diag):
    # Each diagonal gives linear conditions on all b's. Solve jointly.
    rows = []
    for m in diag:
        for i,j,k in ((0,1,2),(1,2,0),(2,0,1)):
            row = [R(0)]*4
            row[k] = cov(m,i,j)
            row[j] = -cov(m,i,k)
            row[3] = row[k]*m[k,]+row[j]*m[j,]
            rows.append(row)
    for k in range(3):
        l = next((i for i in range(k,len(rows)) if rows[i][k]),None)
        if l is None:
            raise ValueError("alarm equations lack rank")
        rows[k],rows[l] = rows[l],rows[k]
        rows[k] = times(rows[k],1/rows[k][k])
        for i,r in enumerate(rows):
            if i!=k:
                rows[i] = minus(r,times(rows[k],r[k]))
    assert all(not any(r) for r in rows[3:])
    b = tuple(r[3] for r in rows[:3])
    assert min(b)>=1
    return b


def recover(N,z):
    # Only the lag-two sum z is supplied in addition to the quiet tables.
    G = N[()]
    if det(G)==0:
        raise ValueError("singular primary table")
    assert G[1]==G[2] and sum(G)==1
    Z = [solve(N[S],G) for S in subsets]
    (r0,s1),(r1,s0) = directions(Z)
    weights = (1-s1)/(s0-s1)
    W = (s0*weights,s1*(1-weights),weights,1-weights)  # V inverse
    J = (r0,R(1),r1,R(1))
    H = [mul(mul(J,a),W) for a in Z]
    m = [{S:a[i]/H[0][i] for S,a in zip(subsets,H)} for i in (0,3)]
    b = alarms(m)
    r = []
    for i in range(2):
        f = (m[i][0,]-b[0])*(m[i][1,]-b[1])/cov(m[i],0,1)
        r.extend(times(J[2*i:2*i+2],(1-f)/H[0][3*i]))
    T = mul(r,W)  # I-F
    F = minus(I,T)
    p = tuple(1-1/x for x in b)
    a = []
    for k in range(3):
        missed = minus(I,times(mul(mul(r,Z[k+1]),W),1/b[k]))
        a.append(tuple(1-v/f for v,f in zip(missed,F)))
    # Build total label mass D and one admissible split at fixed z.
    mu = G[0]+G[1]
    def operator(v):
        return mul(mul(r,solve(G,v)),W)
    D = operator((z,mu-z,mu-z,1-2*mu+z))
    start = operator((R(0),G[0],G[0],G[1]-G[0]))
    slope = operator((R(1),R(-1),R(-1),R(1)))
    left,right = R(0),G[0]
    for x,y,d in zip(start,slope,D):
        if not y:
            assert 0<x<d
            continue
        lo,hi = sorted((-x/y,(d-x)/y))
        left,right = max(left,lo),min(right,hi)
    if left>=right:
        raise ValueError("no positive split")
    D0 = plus(start,times(slope,(left+right)/2))
    model = F,(D0,minus(D,D0)),tuple(a),p
    n2,z2,dets,_ = measure(model)
    assert n2==N and z2==z
    assert dets[0]==det(plus(F,D)) and dets[1]==(z-mu*mu)/det(G)
    return dets, model


def test():
    cases = [(name+('' if noise else '-zero'),build(name,noise))
             for name in ('primary','double') for noise in (False,True)]
    cases += [(f'boundary{k:+d}',shifted(R(k,1000))) for k in (-1,0,1)]
    cases += [(name,build(name)) for name in ('fresh1','fresh2')]
    for name,(f,d,a,p) in cases:
        count = 0
        for order in permutations(range(3)):
            model = f,d,tuple(a[i] for i in order),tuple(p[i] for i in order)
            N,z,truth,_ = measure(model)
            out,(g,k,s,h) = recover(N,z)
            assert out==truth and h==model[3]
            assert (g==f and s==model[2] and plus(*d)==plus(*k)) or (
                g==f[::-1] and s==tuple(v[::-1] for v in model[2])
                and plus(*d)[::-1]==plus(*k))
            count+=1
        print(name,count,"orders, determinants",*out)
    f,d,a,p = build("primary")
    equal = times(plus(*d),R(1,2))
    for case in [(f,(equal,equal),a,p),(f,d,((R(1,2),)*4,)*3,p)]:
        try:
            recover(*measure(case)[:2])
        except ValueError as ex:
            print("abstained",ex)
        else:
            raise AssertionError("unexpected success")


if __name__ == '__main__':
    test()
