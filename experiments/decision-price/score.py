"""T-4437. Exact checks for two graded scores and their binary baseline."""
from fractions import Fraction as F


def unit(x):
    # Lower and upper bounds on log(x) for 1 <= x <= 2.
    assert 1<=x<=2
    z = (x-1)/(x+1)
    lo = 2*sum(z**j/j for j in range(1,28,2))
    return lo,lo+2*z**29/(29*(1-z*z))


def log_lower(x):
    k = 0
    while x<1:
        x *= 2
        k -= 1
    while x>2:
        x /= 2
        k += 1
    value = unit(x)[0]+k*unit(F(2))[int(k<0)]
    return F(int(value*10**14//1),10**14)


def extreme(t,a,b,big):
    good,bad = (b,a) if t else (a,b)
    return (max if big else min)(good,(4*good+bad)/5)


def walk(t,down,yes,no,c,big):
    # Bound expected terminal value less c per future vote.
    # Check every state against both endpoints of the error interval.
    v = {-down:no, 2:yes}
    total = 2+down
    for s in range(-down+1,2):
        m = 2-s if t else down+s
        l = total-m
        wrong = F(4**m-1,4**total-1)
        g,b = (yes,no) if t else (no,yes)
        iid = g+(b-g)*wrong-c*F(5,3)*(m-total*wrong)
        avoid = g-c*(F(5*m,3)-F(8,9)*F(1,4)**(l-1)*(1-F(1,4)**m))
        v[s] = (max if big else min)(iid,avoid)
    for s in range(-down+1,2):
        assert v[s]==extreme(t,v[s-1],v[s+1],big)-c
    return v


def evaluate(p,r,d,w,c,big):
    early,pos0,neg0,pos1,neg1 = w
    def conditional(t):
        first_no = walk(t,4,pos0,neg0,c,big)[-1]
        first_yes = r*early+(1-r)*walk(t,d,pos1,neg1,c,big)[1]
        return extreme(t,first_no,first_yes,big)-c
    return (1-p)*conditional(0)+p*conditional(1)


def certify(high,binary):
    p,q = (F(11,12),F(3,4)) if high else (F(3,4),F(11,12))
    if binary:
        # Same binary summary used in rates.py, now pricing work jointly.
        u,l = F(209,273),F(748,819)
        if high:
            u,l = l,u
        a,b = u/l,(1-u)/(1-l)
        r,d,w = F(0),4,[a,a,b,a,b]
    elif high:
        r,d,w = F(55,100),6,list(map(F,[1135,1179,414,1197,123]))
    else:
        r,d,w = F(58,100),4,list(map(F,[878,848,2500,836,4740]))
    B = evaluate(q,r,d,w,F(0),True)
    unit_scores = [x/B for x in w]
    assert evaluate(q,r,d,unit_scores,F(0),True)==1
    z = list(map(log_lower,unit_scores))
    lo,hi = 0,10**6
    while hi-lo>1:
        k = (lo+hi)//2
        if evaluate(p,r,d,z,F(k,10**6),False)>=0:
            lo=k
        else:
            hi=k
    assert evaluate(p,r,d,z,F(lo,10**6),False)>=0
    print(("high" if high else "low"),("binary" if binary else "graded"),
          "B",B,"certified millionths",lo)
    return lo


if __name__=="__main__":
    for side in (False,True):
        ordinary = certify(side,True)
        improved = certify(side,False)
        assert improved>ordinary
        assert improved>=(21560 if side else 24650)
