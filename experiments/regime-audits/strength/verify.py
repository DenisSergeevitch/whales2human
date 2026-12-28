"""Independent exact check using hidden-state coordinates and bounded logarithms."""
from fractions import Fraction as F
from itertools import product, combinations
from math import ceil, isqrt

# One unit is 1/64 for lambda, 1/9 for mixture weights.
LAWS = (((-2,3),(4,6)), ((1,8),(10,1)))
TALLY = 18 * 20**6 * 128**3


def leaf(word, query, flags, law):
    total = 0
    for theta, mass in law:
        u,v = 1,1
        for gap, mark in enumerate(word,1):
            # Original state basis. A factor 20 on every mark.
            h = 2+6*mark
            u,v = h*u+5*v, 5*u+(10-h)*v
            if gap in query:
                # The nonadjacent operator and its complement in units of 1/128.
                x,y = 16+theta,16-theta
                if flags[query.index(gap)]:
                    x,y = 128-x,-y
                u,v = u*x+v*y,u*y+v*x
        total += (u+v)*mass
    return total


def negative_log(x):
    assert 0<x<1
    t = (1-x)/(1+x)
    n = 4 if t<F(1,1000) else 400
    a = t
    s = F(0)
    for k in range(n):
        s += 2*a/(2*k+1)
        a *= t*t
    return s,s+2*a/((2*n+1)*(1-t*t))


def cutoff(lo,hi,sufficient=False):
    a,b = negative_log(F(1,20) if sufficient else F(19,100))
    factor = 1 if sufficient else 2
    left = ceil(a/(factor*negative_log(lo)[1]))
    right = ceil(b/(factor*negative_log(hi)[0]))
    assert left==right
    return left


def main():
    differences = [abs(sum(w*F(t,64)**d for t,w in LAWS[0])-
                       sum(w*F(t,64)**d for t,w in LAWS[1]))/9 for d in range(4)]
    assert differences==[0,0,0,F(9,32768)]
    delta = differences[-1]/512
    eps = delta**2*F(13,2)**3/8
    print('Third difference, leaf cap, loss cap',differences[-1],delta,eps)
    print('Necessary under original bound',cutoff(1-eps,1-eps))
    for a in (F(1,5),F(49,232),(F(1,4)-F(9,25)**2/32)/(1+F(9,25)**2)):
        loss = delta**2/8/(a*(1-a))**3
        print('Complementary branches',a,'loss',loss,'necessary',cutoff(1-loss,1-loss))
    scale = 10**55
    worst,low,high = F(0),F(1),F(0)
    count = 0
    for query in combinations(range(1,6),3):
        mass = 0
        floor_sum = 0
        for word in product((0,1),repeat=6):
            probs = [{flags:leaf(word,query,flags,law)
                      for flags in product((0,1),repeat=3)} for law in LAWS]
            u,v = probs
            den = sum(u.values())
            assert den==sum(v.values())>0
            mass += den
            for y,p in u.items():
                q = v[y]
                count += 1
                worst = max(worst,F(abs(p-q),den))
                floor_sum += isqrt(p*q*scale**2)
                for table in probs:
                    assert F(table[y],den)>=F(1,5)**y.count(0)*F(2,3)**y.count(1)
                    for i in range(3):
                        pre,suf = y[:i],y[i+1:]
                        x,z = (table[pre+(j,)+suf] for j in (0,1))
                        a = F(x,x+z)
                        low,high = min(low,a),max(high,a)
        assert mass==TALLY
        if query==(1,3,5):
            lo = F(floor_sum,scale*TALLY)
            hi = F(floor_sum+512,scale*TALLY)
            print('Fixed odd checks necessary and sufficient',cutoff(lo,hi),cutoff(lo,hi,True))
            print('Loss',float(1-lo))
    print('Leaves, largest conditional difference, conditional range',count,worst,low,high)
    print('Decimal conditional range',float(low),float(high))
    assert worst<=delta and F(1,5)<=low<=high<=F(1,3)


if __name__=='__main__':
    main()
