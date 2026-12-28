"""Post-publication length checks for T-4245. Python 3.12 standard library only.

Run with assertions enabled. No field data or other project files.
The left sides start from two original hidden states, not diagonal coordinates.
"""
from collections import Counter
from fractions import Fraction as H
from itertools import product
from math import lcm

ZERO = (0, 0, 0, 0)
I = (1, 0, 0, 1)
Q0 = (H(1,2),)*4
A = ((-1, H(1,3)), (2, H(2,3)))
B = ((H(1,2), H(8,9)), (5, H(1,9)))


def plus(a,b):
    return tuple(x+y for x,y in zip(a,b))


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def times(r,a):
    return tuple(r*x for x in a)


def det(a):
    x,y,z,t=a
    return x*t-y*z


def trace(a):
    return a[0]+a[3]


def inverse(a):
    x,y,z,t=a
    return times(H(1,det(a)),(t,-y,-z,x))


def dot(a,b):
    x,y,z,t=a
    h,i,j,k=b
    return (x*h+y*j,x*i+y*k,z*h+t*j,z*i+t*k)


def move(a,b):
    u,v=a
    x,y,z,t=b
    return (u*x+v*z,u*y+v*t)


def stationary(q):
    assert q[0]+q[1]==q[2]+q[3]==1
    assert min(q)>=0 and q[1]+q[2]>0
    return H(q[2],q[1]+q[2]),H(q[1],q[1]+q[2])


def operators(law):
    f,d0,d1=law
    r=minus(I,f)
    assert min(f+d0+d1)>=0
    p=plus(plus(f,d0),d1)
    assert min(p[1:3])>0
    stationary(p)
    assert det(r)>0
    m0,m1=[dot(inverse(r),d)for d in (d0,d1)]
    for m,d in ((m0,d0),(m1,d1)):
        assert min(m)>=0 and minus(m,d)==dot(f,m)
    q=plus(m0,m1)
    return p,q,(m0,m1),stationary(q)


def orientation(level,eps):
    lam=H(level,32)
    a,b=(H(1,4)+lam)/2,(H(1,4)-lam)/2
    f=(a,b,b,a)
    m=(H(2,5),H(1,4),H(1,4),H(1,10))
    if eps<0:
        m=m[2:]+m[:2]
    r=minus(I,f)
    law=f,dot(r,minus(Q0,m)),dot(r,m)
    p,q,marks,w=operators(law)
    assert trace(p)-1==lam and q==Q0 and marks[1]==m
    assert sum(move(move(w,m),m))-H(1,4)==eps*H(3,20)**2
    return law


def probabilities(law,n,gaps):
    """Expand every outcome, including answers, in original coordinates."""
    _,_,marks,w=operators(law)
    assert w==(H(1,2),)*2
    choices=[]
    for i in range(n):
        opts=[]
        for x,m in enumerate(marks):
            if i in gaps:
                adjacent=law[1+x]
                opts.extend([adjacent,minus(m,adjacent)])
            else:
                opts.append(m)
        choices.append(opts)
    scale=lcm(*(x.denominator for opts in choices for op in opts for x in op))
    path=[(1,1)]
    for opts in choices:
        matrices=[tuple(int(r*scale)for r in op)for op in opts]
        path=[move(v,m)for v in path for m in matrices]
    weights=[x+y for x,y in path]
    assert sum(weights)==2*scale**n and min(weights)>=0
    return weights,2*scale**n


def mixture(mix,n,gaps):
    rows=[]
    for level,p in mix:
        for eps in (-1,1):
            values,denom=probabilities(orientation(level,eps),n,gaps)
            rows.append((values,p/(2*denom)))
    den=lcm(*(p.denominator for _,p in rows))
    return [sum(int(p*den)*a[i]for a,p in rows)for i in range(len(rows[0][0]))],den


def lower():
    raw=lambda m,j:sum(weight*H(level,32)**j for level,weight in m)
    assert all(raw(A,j)==raw(B,j)for j in range(3))
    delta=raw(A,3)-raw(B,3)
    assert delta
    total=0
    for n in range(1,8):
        gaps=tuple(range(1,n))
        x,a=mixture(A,n,gaps)
        y,b=mixture(B,n,gaps)
        assert all(i*b==j*a for i,j in zip(x,y,strict=True))
        total+=len(x)
    print('Lengths 1 to 7, all gaps, equal probabilities',total)
    for skip in (1,3,5,7):
        gaps=tuple(i for i in (1,3,5,7) if i!=skip)
        x,a=mixture(A,8,gaps)
        y,b=mixture(B,8,gaps)
        diff=[abs(i*b-j*a) for i,j in zip(x,y,strict=True)]
        tv=H(sum(diff),2*a*b)
        assert min(diff)>0 and tv==2**10*abs(delta)*H(3,20)**8
        print('Length 8, gaps',gaps,'different',len(diff),'TV',tv)


def schedule(j,lengths,positions=None):
    """Each term gives a sign, a mark mask and one-based gaps to inspect.

    A 1 in the mask applies the score. A 0 gives the unit score. A gap
    contributes its adjacency indicator, never a conditional likelihood.
    """
    if positions is None:
        positions=tuple(range(j))
    assert len(positions)==j
    for bits in product((0,1),repeat=3+j):
        z=iter(bits)
        mask=[1]*lengths[0]
        gaps=[]
        for i,k in enumerate(lengths[1:]):
            if next(z):
                mask.append(0)
            if i in positions:
                gaps.append(len(mask))
                if next(z):
                    mask.append(0)
            mask.extend([1]*k)
        assert len(mask)<=11+j and sum(mask)==8
        assert len(gaps)==j and all(0<g<len(mask)for g in gaps)
        assert all(b-a>=2 for a,b in zip(gaps,gaps[1:]))
        yield (-1)**sum(bits),tuple(mask),tuple(gaps)


def expectation(law,j,score,positions):
    # For each term, stream the exact weighted path sum. Direct transitions
    # are used on an audited adjacency. A failed check gives score zero.
    _,q,marks,w=operators(law)
    direct=law[1:]
    def pooled(v):
        return plus(times(score[0],v[0]),times(score[1],v[1]))
    values={(False,0):q,(True,0):plus(*direct),
            (False,1):pooled(marks),(True,1):pooled(direct)}
    value=0
    for k,s in [(2,1),(3,-1)]:
        for sign,mask,gaps in schedule(j,(1,k,6-k,1),positions):
            row=w
            for i,bit in enumerate(mask):
                row=move(row,values[i in gaps,bit])
            value+=s*sign*sum(row)
    return value


def grid():
    for mix in (A,B):
        for level,_ in mix:
            for eps in (-1,1):
                yield orientation(level,eps)
    cases=((0,0,0,0),(1,3,2,1),(3,0,0,3))
    scores=((1,1,1,1),(0,4,0,4),(2,0,3,1))
    for a,b,loss,detection in product((1,2,3),(1,2,3),cases,scores):
        p=tuple(H(x,4)for x in (4-a,a,b,4-b))
        f=tuple(x*H(y,4) for x,y in zip(p,loss))
        hit=minus(p,f)
        d1=tuple(x*H(y,4) for x,y in zip(hit,detection))
        yield f,minus(hit,d1),d1
    yield ZERO,(0,0,1,0),(0,1,0,0)


def test():
    from itertools import combinations
    c=Counter()
    for law in grid():
        p,q,marks,w=operators(law)
        lam=trace(p)-1
        gamma=trace(q)-1
        c['laws']+=1
        c['q zero']+=gamma==0
        c['q negative']+=gamma<0
        c['lambda zero']+=lam==0
        m=marks[1]
        h=sum(move(move(w,m),m))-sum(move(w,m))**2
        c['positive']+=h>0
        c['negative']+=h<0
        c['invisible']+=not h
        mass=0
        for score in ((0,1),(1,0),(-1,1)):
            a=plus(times(score[0],marks[0]),times(score[1],marks[1]))
            weight=(1-gamma)**3*(h*(score[1]-score[0])**2*det(a))**2
            mass+=weight
            for j in range(4):
                for positions in combinations(range(3),j):
                    lhs=expectation(law,j,score,positions)
                    assert lhs==weight*(1-lam)**j
                    c['agreements']+=1
        assert (mass>0)==(h!=0)
        if h and not det(marks[0]) and not det(marks[1]):
            c['needs third score']+=1
    assert min(c.values())>0
    print('Upper bound, original-coordinate event checks')
    for k in sorted(c):
        print(k,c[k])


if __name__=='__main__':
    assert __debug__
    lower()
    test()
