"""Second calculation. No binomial mass, threshold or mixture code shared."""
from itertools import product
from math import fsum
from pathlib import Path
import sys


def binomial(n, risk):
    # Advance the count distribution one answer at a time.
    a = [1.]
    for _ in range(n):
        a = [x*(1-risk)+y*risk for x,y in zip(a+[0.], [0.]+a)]
    return a


def try_policy(m, n, policies, weights):
    values = []
    for risk in [.5, .55]:
        p, q = binomial(m, risk), binomial(n, risk)
        rejected, continued = [], []
        for (l,h,r), w in zip(policies, weights):
            for i, u in enumerate(p):
                if i >= h:
                    rejected.append(w*u)
                elif i >= l:
                    continued.append(w*u)
                    rejected.extend(w*u*v for j,v in enumerate(q) if i+j >= r)
        values.extend([fsum(rejected), fsum(continued)])
    return values


def shared(d, hidden):
    independent = [binomial(405, p) for p in [.5, .55]]
    blocks = [[binomial(237, p+t*d) for p in [.5, .55]] for t in [-1,1]]
    if hidden:
        blocks = [[[x+y for x,y in zip(a,b)] for a,b in zip(*blocks)]]
    events = []
    for u,v in blocks:
        for p,q in zip(*independent):
            for a,b in zip(u,v):
                events.append((q*b/(p*a), .5*p*a, .5*q*b))
    left = .05
    power = 0.
    for ratio,p,q in sorted(events, reverse=True):
        if p >= left:
            return power + left*ratio
        left -= p
        power += q
    raise ArithmeticError


def tiny():
    # Enumerate all ordered two-bit histories, each with 6 policies:
    # stop either way, or continue and choose one of four maps of bit three.
    from fractions import Fraction as F
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from check import price
    for x, y, w in [(F(5), F(4), F(1,2)), (F(13), F(15), F(0)), (F(40), F(40), F(1))]:
        options = []
        for bits in product([0,1], repeat=2):
            p, q = F(1,4), F(11**sum(bits)*9**(2-sum(bits)), 400)
            values = [0, x*q-y*p]
            for j,k in product([0,1], repeat=2):
                values.append(x*q*(9*j+11*k)/20 - y*p*(j+k)/2 - w*p - (1-w)*q)
            options.append(values)
        assert max(map(sum, product(*options))) == price(2, 1, x, y, w)[0]
    print("All 1,296 small policies at three prices agree.")


if __name__ == "__main__":
    tiny()
    for m, n, policies, weights, costs in [
            (405, 237, [(207,223,343), (207,224,343), (208,224,343)],
             [.061173338139, .141622821602, .797203840259], [.298244373159, .465023242628]),
            (237, 405, [(115,136,343), (115,137,344), (115,137,343)],
             [.425949454707, .064146188070, .509904357223], [.687048719723, .752318344309])]:
        got = try_policy(m,n,policies,weights)
        print(m,n,"P reject, P open, Q reject, Q open",*got)
        assert max(abs(a-b) for a,b in zip(got,[.05,costs[0],.8,costs[1]])) < 1e-10
    for hidden, expected in [(True, .776580095), (False, .814306914)]:
        value = shared(.02,hidden)
        assert abs(value-expected) < 1e-9
        print("2 pp, hidden",hidden,"power",value)
