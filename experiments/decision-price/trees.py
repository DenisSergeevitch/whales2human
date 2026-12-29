"""Independent finite-tree checks for T-4437. No study data or optimizer."""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import product

getcontext().prec = 55
INF = D("Infinity")


def words(d):
    return ["".join(w) for w in product("01",repeat=d)]


def policies(d,prefix=""):
    if len(prefix)==d:
        yield (prefix,)
        return
    if prefix:
        yield (prefix,)
    for left,right in product(policies(d,prefix+"0"),policies(d,prefix+"1")):
        yield left+right


def error(mode,s):
    if mode=="perfect" or (mode=="last" and s.endswith("0")):
        return F(0)
    return F(1,5)


def prefix(p,mode,s):
    # Compute path probabilities directly by hidden bit.
    total = F()
    for truth,start in (("0",1-p),("1",p)):
        prob = start
        for i,b in enumerate(s):
            e = error(mode,s[:i])
            prob *= (1-e if b==truth else e)
        total += prob
    return total


def decimal(x):
    return D(x.numerator)/x.denominator


def value(a,b):
    if not a:
        return D(0)
    if not b:
        return INF
    return decimal(a)*decimal(a/b).ln()


def direct(d,p,q,a,b):
    # Generate complete answer strings, then apply each candidate rule.
    left = {s:prefix(p,a,s) for s in words(d)}
    right = {s:prefix(q,b,s) for s in words(d)}
    scores = []
    for leaves in policies(d):
        parts = [{x:sum(v for s,v in data.items() if s.startswith(x)) for x in leaves}
                 for data in (left,right)]
        assert all(sum(dct.values())==1 for dct in parts)
        cost = sum(len(x)*parts[0][x] for x in leaves)
        info = sum(value(parts[0][x],parts[1][x]) for x in leaves)
        scores.append((info,decimal(cost)))
    return scores


def tree(d,p,q,a,b,price):
    # Generate prefix masses in one pass from the two starting mixtures.
    def gain(x,z):
        mass = z[0]+z[1]
        stop = value(mass,z[2]+z[3])
        if len(x)==d or not mass:
            return stop
        u,w = error(a,x),error(b,x)
        prob = u,1-u,w,1-w
        yes = tuple(t*v for t,v in zip(z,prob))
        no = tuple(t-v for t,v in zip(z,yes))
        ask = gain(x+"0",no)+gain(x+"1",yes)-price*decimal(mass)
        return max(ask,stop) if x else ask
    return gain("",(1-p,p,1-q,q))


if __name__=="__main__":
    P,Q = F(3,4),F(11,12)
    total=checks=0
    for d in (1,2,3):
        for p,q in ((P,Q),(Q,P)):
            count=0
            for a,b in product(("independent","perfect","last"),repeat=2):
                sols = direct(d,p,q,a,b)
                total+=len(sols)
                best = max(v/c for v,c in sols)
                if best.is_finite():
                    count+=1
                for c in [D(0),D("0.02406"),D("0.02814"),D(1)]+([best] if best.is_finite() else []):
                    v = max(k-c*w for k,w in sols)
                    u = tree(d,p,q,a,b,c)
                    assert u==v or abs(u-v)<D("1e-49")
                    if best==c:
                        assert abs(u)<D("1e-49")
                    checks+=1
            print(d,p,"stopping rules",len(sols),"finite comparisons",count,"of 9")
    print("rule-law comparisons",total,"checks at fixed prices",checks)
