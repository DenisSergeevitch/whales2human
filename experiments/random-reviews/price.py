"""T-4421. Finite decision certificates. Performed by @weals-theater with OpenAI Codex."""
from fractions import Fraction as R
from functools import lru_cache

S = 10**16
D = 14


def small(a, b):
    """Enclose S log(a/b) on [1,2] using integer arithmetic only."""
    assert b <= a <= 2*b
    u, v = a-b, a+b
    x, y = u, v
    lo = 0
    for j in range(1, 28, 2):
        lo += (2*S*x)//(j*y)
        x *= u*u
        y *= v*v
    # Fourteen floors. The remaining geometric tail starts at power 29.
    tail = (2*S*x*v*v)//(29*y*(v*v-u*u)) + 1
    return lo, lo + 14 + tail


L2, U2 = small(2, 1)


def upper(a, b):
    """Upper bound S log(a/b) for positive integers."""
    assert a > 0 and b > 0
    k = a.bit_length()-b.bit_length()
    if k > 0:
        b <<= k
    else:
        a <<= -k
    if a < b:
        a *= 2
        k -= 1
    return small(a, b)[1] + k*(U2 if k >= 0 else L2)


def lower_bound(high):
    # State order is numerator-zero, numerator-one, denominator-zero,
    # denominator-one. Each mass has denominator 12*200**depth.
    if high:
        fp, fn = (40,40,40,34,10,1,1), (18,16,28,37,39,40,40)
        root, budget, target = (1,11,3,9), 2406, 110
    else:
        fp, fn = (40,40,38,34,19,8,3), (40,1,19,36,40,40,40)
        root, budget, target = (3,9,1,11), 2814, 94
    assert min(fp+fn) > 0 and max(fp+fn) <= 40
    price = budget*(S//100000)

    @lru_cache(None)
    def value(depth, score, w):
        a,b,c,d = w
        p,q = a+b,c+d
        factor = 200**(D-depth)
        if depth == D:
            ask = a*upper(a,c) + b*upper(b,d)
        else:
            i = min(6, max(0, score+4))
            e = (fp[i],40,40,fn[i]) if high else (40,fn[i],fp[i],40)
            ask = 0
            for bit in (0,1):
                child = tuple(t*(200-r if j%2 == bit else r)
                              for j,(t,r) in enumerate(zip(w,e)))
                ask += value(depth+1, score+2*bit-1, child)
        ask -= price*p*factor
        if depth == 0:
            return ask
        return max(ask, p*factor*upper(p,q))

    cap = value(0,0,root)
    assert cap < 0
    lower = -upper(1,19)
    assert 9*lower > 10*target*price
    print("high" if high else "low", "nats per 100000 answers", budget)
    print("root ask bound in billionths", -((-10**9*cap)//(12*S*200**D)))
    print("required mean answers >", target, "certified floor in millionths",
          (9*lower*10**6)//(10*price))


# For each nonterminal counter use two blocks, one per truth.
# Each block has five yes-minus-no values from -3 through 1.


def counter(high, radius, error, delta):
    # error in hundredths and possible drift delta in 3000ths
    S = 10**13
    M = 2*radius-1
    p = 2750 if high else 2250

    def fresh(v):
        return [((3000-p)*v[i+3] + p*v[i+8] + delta*abs(v[i+8]-v[i+3]) + 2999)//3000
                for i in range(0,10*M,10)]

    def step(v, count):
        pay = S if count else 0
        lo, hi = (0,0) if count else (int(high)*S,int(not high)*S)
        start = [lo]*29 + fresh(v) + [hi]*5
        out = []
        for i in range(M):
            # A negative window loses 29, a positive window gains 5.
            neg, pos = start[i], start[i+34]
            for t in (0,1):
                a = 10*i + 5*t
                block = [neg]+v[a:a+5]+[pos]
                for j in range(1,6):
                    right, wrong = block[j+2*t-1],block[j+1-2*t]
                    out.append(pay + right + max(0,(error*(wrong-right)+99)//100))
        return out

    print("radius", radius, "high" if high else "low")
    for count in (False,True):
        v = [0]*(10*M)
        for k in range(10000):
            nxt = step(v,count)
            if all(x<=y for x,y in zip(nxt,v)):
                break
            v = [x+1000 for x in nxt]
        else:
            raise RuntimeError("no certificate found")
        # Only the inequalities below are needed for validity.
        assert min(v)>=0 and all(x<=y for x,y in zip(step(v,count),v))
        value = fresh(v)[radius-1]
        assert value < (150*S if count else S//20)
        print("answers" if count else "risk", "at most in millionths",
              (10**6*value+S-1)//S)


def positive(high,e,delta):
    p = R(11,12)-delta if high else R(3,4)+delta
    r = (1-e)/e
    if high:
        return p*(1-(r**2-1)/(r**6-1))
    return p+(1-p)*(r**4-1)/(r**6-1)


def stops(radius):
    # At (n,k) the signed counter is 34*k-29*n. For the original
    # rule keep its original ratio even when the calibration changes.
    U,L = R(209,273),R(748,819)
    yes,no = (5,-29) if radius else (L/U, (1-L)/(1-U))
    current = {0:0 if radius else 1}
    for _ in range(1500):
        following = {}
        ends = {}
        for k,r in current.items():
            for j,a in ((k,no),(k+1,yes)):
                if j in ends:
                    continue
                x = r+a if radius else r*a
                if x >= (radius or 20):
                    ends[j] = 1
                elif x <= (-radius or R(1,20)):
                    ends[j] = 0
                else:
                    ends[j] = None
                    following[j] = x
        yield ends
        current = following


def risk(layers,high,t):
    # A lower bound for each decision by rounding all masses down.
    scale = 10**18
    a,b = t.numerator,t.denominator
    current = {0:scale}
    trapped = [0,0]
    for layer in layers:
        following = {}
        for j,stop in layer.items():
            q = (current.get(j-1,0)*a+current.get(j,0)*(b-a))//b
            if stop is None:
                following[j] = q
            else:
                trapped[stop] += q
        current = following
    low = trapped[1-int(high)]
    up = scale-trapped[int(high)]
    assert low<=up and up-low < scale//10**8
    return low//10**10,-((-up)//10**10)


if __name__ == "__main__":
    for high in (False,True):
        lower_bound(high)
        counter(high,80,20,0)
        counter(high,83,21,3)
    print("radius (0 for original), error and drift in thousandths, low/high risks in 1e-8")
    tests = [(200,0),(201,0),(210,0),(200,1),(200,10)]
    for radius in (0,80,81,82,83):
        layers = list(stops(radius))
        for e,d in (tests if radius in (0,80) else [])+[(210,1)]:
            v = [risk(layers,h,positive(h,R(e,1000),R(d,1000))) for h in (False,True)]
            if (e,d)==(210,1) and radius:
                if radius<83:
                    assert max(a for a,b in v)>5000000
                else:
                    assert max(b for a,b in v)<5000000
            print(radius,e,d,*v)
