"""Exact finite-population ambiguity for anonymous independent reviews through k=9."""
from fractions import Fraction as F
from math import comb

N = 3109
COUNTS = (293,-619,707,-867,1204,-719,90,-134,67,-33,11)
INITIAL = ('0.016816701274608','0.061946432254016','0.123188285047124',
           '0.177549123610420','0.195954186861145','0.803871039492612',
           '0.827903123943505','0.894699424628583','0.964080825713749')
INNER = COUNTS[1:-1]
RADIUS = F(1,10**18)


def residual(x):
    nodes = (F(0),*x,F(1))
    return [sum(w*y**j for w,y in zip(COUNTS,nodes))/j for j in range(1,10)]


def inverse(x):
    # For F_j=sum w_i u_i^j/j, J_ji=w_i u_i^(j-1). Lagrange polynomials give the rows.
    out = []
    for i,(xi,wi) in enumerate(zip(x,INNER)):
        p = [F(1,wi)]
        for k,r in enumerate(x):
            if k!=i:
                p = [(a-r*b)/(xi-r) for a,b in zip([0]+p,p+[0])]
        assert all(w*sum(c*y**n for n,c in enumerate(p))==int(i==k)
                   for k,(w,y) in enumerate(zip(INNER,x)))
        out.append(p)
    return out


def correction(x):
    fx = residual(x)
    return [sum(a*b for a,b in zip(row,fx)) for row in inverse(x)]


def center():
    x = tuple(map(F,INITIAL))
    scale = 10**40
    for _ in range(2):
        x = tuple(F(round((a-b)*scale),scale) for a,b in zip(x,correction(x)))
    return x


def prove():
    x = center()
    r = RADIUS
    assert min(b-a for a,b in zip((F(0),*x),(*x,F(1))))>2*r
    assert x[4]+r<F(1,5) and x[5]-r>F(4,5)
    inv = inverse(x)
    bound = max(sum(map(abs,row)) for row in inv)
    distance = max(map(abs,correction(x)))
    # Supremum norm. All entries in the box are in [0,1].
    contraction = bound*8*sum(map(abs,INNER))*r
    assert distance<r/2 and contraction<F(1,2)
    assert sum(COUNTS)==0 and sum(COUNTS[6:])==1
    print('center coordinates, denominator 10^40')
    print(*(int(y*10**40) for y in x),sep='\n')
    print('box radius 1e-18')
    for label,q in [('inverse infinity norm',bound),('residual correction',distance),
                    ('Lipschitz bound',contraction)]:
        print(label,'<',power_above(q))
    # Bounds are verified as rational inequalities. A root exists in this box.
    for sign in (-1,1):
        chosen = [max(0,sign*w) for w in COUNTS]
        print('side',sign,'count',sum(chosen),'affected',sum(chosen[6:]))
        assert sum(chosen)==2372 and sum(chosen[6:])==167+int(sign>0)
    for T in (218,322):
        plus_affected = T-168
        plus_clean = N-2372-plus_affected
        assert min(plus_affected,plus_clean)>=0
        print('target',T,'same affected padding',plus_affected,'same clean padding',plus_clean)
        for sign in (-1,1):
            law = [max(0,sign*w) for w in COUNTS]
            law[0] += plus_clean
            law[-1] += plus_affected
            assert sum(law)==N and sum(law[6:])==T-int(sign<0)
    # The kth count basis is triangular in ordinary moments, with the following
    # expansion. Verify normalization and degree on all 54 bins for k<=9.
    total = 0
    for k in range(1,10):
        polynomials = []
        for i in range(k+1):
            p = [0]*i+[comb(k,i)*comb(k-i,h)*(-1)**h for h in range(k-i+1)]
            assert len(p)==k+1 and k<=9
            polynomials.append(p)
            total += 1
        assert list(map(sum,zip(*polynomials)))==[1]+[0]*k
    print('count-basis coordinates determined by matching moments',total)
    assert total==54


def power_above(q):
    if not q:
        return '1e-100'
    e = 0
    while q>=F(10)**e:
        e += 1
    while q<F(10)**(e-1):
        e -= 1
    assert q<F(10)**e
    return '1e'+str(e)


if __name__ == '__main__':
    prove()
