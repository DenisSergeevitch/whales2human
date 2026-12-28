"""An independent six-start check. All examples artificial. Use Python 3.12."""
from collections import Counter
from fractions import Fraction as frac
from itertools import product, combinations


def matrix(a,b,c,d):
    return ((frac(a),frac(b)),(frac(c),frac(d)))


def combine(a,b,f):
    return tuple(tuple(f(x,y) for x,y in zip(r,s)) for r,s in zip(a,b))


def plus(a,b):
    return combine(a,b,lambda x,y:x+y)


def minus(a,b):
    return combine(a,b,lambda x,y:x-y)


def entry(a,b):
    return combine(a,b,lambda x,y:x*y)


def mul(a,b):
    return tuple(tuple(sum(x*y for x,y in zip(r,c))
                       for c in zip(*b)) for r in a)


def inverse(a):
    (x,y),(z,w)=a
    den=x*w-y*z
    return matrix(w/den,-y/den,-z/den,x/den)


def second(a):
    return a[0][0]+a[1][1]-1


def stationary(a):
    b,c = a[0][1],a[1][0]
    return c/(b+c),b/(b+c)


def total(a,w):
    return sum(pi*sum(row) for pi,row in zip(w,a))


I = matrix(1,0,0,1)
FLAT = matrix(1,1,1,1)


def model(P,D,W=FLAT):
    F = minus(P,D)
    assert all(x>0 for row in F+D for x in row) and all(sum(row)==1 for row in P)

    def recur(T):
        # Solve H = T + F H separately for each final role.
        (a,b),(c,d)=F
        def col(u,v):
            y=(v+c*u/(1-a))/(1-d-c*b/(1-a))
            return (u+b*y)/(1-a), y
        H=tuple(zip(*(col(u,v) for u,v in zip(*T))))
        assert plus(T,mul(F,H))==H
        return H

    Q=recur(D)
    B=recur(plus(entry(W,D),mul(entry(W,F),Q)))
    rho=total(D,stationary(P))
    assert all(sum(row)==1 for row in Q)
    assert total(B,stationary(Q))*rho==total(entry(P,W),stationary(P))
    return second(P),rho,Q,B


def jitter(indices):
    r = 0
    for errors in product((-1,1),repeat=6):
        w = 1
        for i in indices:
            w *= errors[i+1]-errors[i]
        r += w
    return frac(r,64*4**len(indices))


def nonzero_terms():
    # Expand products of true gaps plus endpoint errors. Average every
    # error monomial over the 64 equally likely timestamp histories.
    terms = {}
    for selected in [(0,), (0,2), (0,3), (0,4), (0,2,4)]:
        terms[selected] = {}
        for n in range(len(selected)+1):
            for part in combinations(selected,n):
                c = jitter(part)
                if c:
                    keep = tuple(i for i in selected if i not in part)
                    terms[selected][keep] = c
        assert terms[selected]=={selected:1}
    assert jitter((0,1)) == frac(-1,16)
    return terms


TERMS=nonzero_terms()


def moments(system):
    _,rho,Q,B = system
    pi = stationary(Q)
    # Exhaustive role histories. Each weighted transition is multiplied
    # only once, without division by a transition probability.
    raw = Counter()
    for path in product((0,1),repeat=6):
        edges = tuple(zip(path,path[1:]))
        values = [(Q[i][j],B[i][j]) for i,j in edges]
        for selected,terms in TERMS.items():
            for keep,c in terms.items():
                w = pi[path[0]]*c
                for i,edge in enumerate(values):
                    w *= edge[i in keep]
                raw[selected] += w
    m = raw[0,]
    assert m==total(B,pi)
    c2,c3 = (raw[0,i]-m*m for i in (2,3))
    t = raw[0,2,4]-m*(2*raw[0,2]+raw[0,4])+2*m**3
    return m,c2,c3,t


def identify(system,observed):
    m,c2,c3,t=observed
    if not c2:
        assert not c3 and not t
        return None
    a,b,z = c2/m**2,c3/m**2,t/m**3
    k = b/a
    assert k==second(system[2]) and k
    det = 1+(z-a*a)/(k*k*a)
    assert det>0
    return 1-system[1]*(1-k)/det


def grid():
    count=Counter()
    for p,r,*detect in product((frac(1,4),frac(1,2),frac(3,4)),repeat=6):
        P=matrix(1-p,p,r,1-r)
        obj=model(P,entry(P,matrix(*detect)))
        lam,_,Q,_=obj
        k=second(Q)
        estimate=identify(obj,moments(obj))
        if estimate is None:
            count['blind-zero-k' if k==0 else 'blind-other']+=1
            continue
        assert estimate==lam
        count['identified']+=1
        if not lam:
            count['true-tie-identified']+=1
        elif lam*k<0:
            count['opposite-k-identified']+=1
    print('independent durations, 729 models',sorted(count.items()))


def candidates():
    schemes=(matrix('3/4','1/2','1/3','1/4'),
             matrix('.8','.2','.4','.6'),
             matrix('.7','.3','.2','.5'))
    for detect in schemes:
        for a in map(frac,('.49','.495','.499','.501','.505','.51')):
            for step in map(frac,('.03','.02','.01','.005','.002','.001','.05','.1')):
                for gap in (step,-step):
                    yield detect,a,gap


def collision(detect,a,gap):
    P=matrix(1-a,a,a,1-a)
    D=entry(P,detect)
    same,switch=1-a*gap,1+(1-a)*gap
    assert (1-a)*same+a*switch==1 and min(same,switch)>frac(1,2)
    W=matrix(same,switch,switch,same)
    old=model(P,D,W)
    lam,rho,Q,B=old
    try:
        H=mul(Q,inverse(B))
    except ZeroDivisionError:
        return None
    F2=minus(I,H)
    D2=mul(H,Q)
    if any(x<=0 for row in F2+D2 for x in row):
        return None
    twin=model(plus(F2,D2),D2)
    assert old[1:]==twin[1:]
    joint=moments(old)
    if not all(joint):
        return None
    assert identify(twin,joint)==twin[0]
    return lam,twin[0],rho,joint


def run():
    # Earlier illustrative pair, retained before the sign search.
    first=collision(matrix('3/4','1/2','1/3','1/4'),frac(1,3),frac('.03'))
    assert first[:3]==(frac(1,3),frac(613,2013),frac(17,36))
    print('first pair, same sign',*first[:3])
    good,opposite=0,[]
    for detect,a,gap in candidates():
        P=matrix(1-a,a,a,1-a)
        control=model(P,entry(P,detect))
        assert identify(control,moments(control))==control[0]
        trial=collision(detect,a,gap)
        if trial is not None:
            good+=1
            if trial[0]*trial[1]<0:
                opposite.append((a,gap,trial))
    best=max(opposite,key=lambda z:min(abs(z[2][0]),abs(z[2][1])))
    assert best==opposite[0]
    a,gap,(lam,other,rho,observed)=best
    print('admissible',good,'opposite signs',len(opposite))
    print('first and maximin',a,gap,'signs',lam,other,'rho',rho)
    print('m c2 c3 t',*observed)
    assert (lam,other,rho)==(frac(1,50),frac(-1036951,9255499),frac(551,1200))


if __name__=='__main__':
    grid()
    run()
