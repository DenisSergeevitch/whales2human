"""Finite rational bounds and certified expected log intervals. Python 3.12."""
import csv
from fractions import Fraction as Q
from functools import cache
from math import comb
from pathlib import Path
import sys

MODELS = {"two": [Q(1, 2), Q(1)],
          "three": [Q(".129275"), Q(".546325"), Q(".9904833")]}
S = 10**16
N, K = 96, 13
HOURS = (1, 2, 4)
W = (Q(1, 25), Q(8, 25), Q(16, 25))


def save(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def scaled(x):
    return x.numerator*S//x.denominator


def geom(h, j, t):
    lam = j*Q(3, 5)*(h-Q(1, 4))
    return W[j]*lam**t/(1+lam)**(t+1)


def prob(h, t):
    return sum(geom(h, j, t) for j in range(3))


def finite(h, values, u=Q(1, 5), target=Q(1, 10)):
    # Condition on the number of groups with exactly one pair, unequal.
    groups = 384//h
    p, b = 1-prob(h, 0), u*prob(h, 1)
    mag = sum(values)/len(values)
    a = 1+Q(9, 20)*(mag-target)
    avg = 1+p*Q(9, 20)*(u*mag-target)
    rest = avg-b*a
    # P(K=k) vs E[product * 1{K=k}]/20 for all-positive contrasts.
    bound = sum(comb(groups, k)*min(b**k*(1-b)**(groups-k),
                                    (b*a)**k*rest**(groups-k)/20)
                for k in range(groups+1))
    return p, b, min(Q(1), avg**groups/20), bound


@cache
def weights(h):
    # Each row is an unordered pair of active visit counts. A zero includes
    # whole loss as well as survival followed by no pairs.
    out = {}
    for t in range(1, N+1):
        for a in range(t//2+1):
            p = geom(h, 2, t)*comb(t, a)*(1 if t == 2*a else 2)/2**t
            if a == 0:
                p += geom(h, 1, t)
            out[a, t-a] = scaled(p)
    return out


def moments(values, u):
    # Powers of the visit mean of Z=1-|difference|, including ties at Z=1.
    one = [scaled(1-u+u*sum((1-m)**k for m in values)/len(values)) for k in range(K+1)]
    z = [None, one]
    for n in range(2, N+1):
        z.append([sum(comb(k, i)*(n-1)**i*z[n-1][i]*one[k-i] for i in range(k+1))
                  //(S*n**k) for k in range(K+1)])
    return z


@cache
def growth(model, u):
    # log(1 + .45*(M-.10)) = sum_k ((81/281)^k - (90/281)^k*(1-M)^k)/k
    # M is the mean of nonempty visit means. An empty group contributes 0.
    z = moments(MODELS[model], u)
    const = sum(scaled(Q(81, 281)**k/k) for k in range(1, K+1))
    coeff = [0]+[scaled(Q(90, 281)**k/k) for k in range(1, K+1)]
    triangle = [(k, i, comb(k, i) << (K-k)) for k in range(1, K+1) for i in range(k+1)]
    table = {}
    for a, b in weights(1):
        if a == 0:
            cost = sum(x*y for x, y in zip(coeff, z[b]))//S
        else:
            cost = sum(c*coeff[k]*z[a][i]*z[b][k-i] for k, i, c in triangle)//(S*S*2**K)
        table[a, b] = const-cost
    return {h: Q(sum(w*table[key] for key, w in weights(h).items()), S*S) for h in HOURS}


@cache
def tolerance(h):
    # Both power-series tails, the omitted geometric tail (|log| < 1),
    # and a conservative absolute fixed-point rounding allowance.
    r = Q(90, 281)
    rest = 1-sum(prob(h, t) for t in range(N+1))
    return 2*r**(K+1)/((K+1)*(1-r)) + rest + Q(len(weights(h))+4*N+4*K+10, S)


def bracket(model, h):
    # Monotone in the non-tie probability by coupling with uniforms.
    low, high = 0, 10000
    while high-low > 1:
        mid = (low+high)//2
        v = growth(model, Q(mid, 10000))[h]
        if v > tolerance(h):
            high = mid
        elif v < -tolerance(h):
            low = mid
        else:
            # Test the adjacent grid points using the same enclosure.
            low, high = mid-1, mid+1
            break
    assert growth(model, Q(low, 10000))[h]+tolerance(h) < 0
    assert growth(model, Q(high, 10000))[h]-tolerance(h) > 0
    return low/10000, high/10000


def down(v):
    return (v*10**10//1)/10**10


def main(out):
    out.mkdir(exist_ok=True, parents=True)
    logs, bounds = [], []
    for model, values in MODELS.items():
        for h in HOURS:
            v, e = growth(model, Q(1, 5))[h], tolerance(h)
            lo, hi = bracket(model, h)
            logs.append(dict(model=model, hours=h, mean_abs_ms=round(float(200*sum(values)/len(values)), 6),
                             log_low=down(v-e), log_high=-down(-v-e), root_low=lo, root_high=hi))
            for target in (Q(0), Q(1, 10)):
                p, b, raw, bound = finite(h, values, target=target)
                assert 0 <= bound <= raw <= 1
                bounds.append(dict(model=model, hours=h, threshold_ms=int(1000*target),
                                   groups=384//h, p_active=round(float(p), 10),
                                   p_single_unequal=round(float(b), 10),
                                   unconditioned_upper=-down(-raw), conditioned_upper=-down(-bound)))
    save(out/"growth.csv", logs)
    save(out/"bounds.csv", bounds)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
