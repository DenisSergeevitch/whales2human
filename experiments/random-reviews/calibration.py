"""Check calibration of the adaptive vote rule, q=9/8, r=2.

T-4421. Synthetic checks only. No external libraries.
"""
from fractions import Fraction as F
from itertools import product
from math import comb


Q = F(9, 8)
P = (F(1, 5), F(7, 27), F(3, 10))


def direct(p, n):
    # Independent short paths. Compute the variance identity term by term.
    ans = F(0)
    for path in product((-1, 1), repeat=n):
        prev = F(1)
        s, value, prob = 0, F(0), F(1)
        for t, answer in enumerate(path, 1):
            s += answer
            prob *= p if answer < 0 else 1 - p
            now = max(prev, Q**t * 2**abs(s))
            value += (now-prev) * (F(1, 4) if s == 0 else int(s < 0))
            prev = now
        ans += prob * value
    return ans


def record_sums(n, checkpoints):
    """Exact integer path counts and height increments, signed sums.

    The same counts give answers for several different actual error levels.
    A state may be dropped only if no later negative record is possible.
    """
    scale = 8**n
    heights = [9**t * 8**(n-t) for t in range(n+1)]
    paths = {0: {scale: 1}}
    numerators = [0] * len(P)
    for t in range(1, n+1):
        paths_next = {}
        numerators = [u*p.denominator for u, p in zip(numerators, P)]
        for k in range(-t, t+1, 2):
            h = heights[t] << abs(k)
            future = (heights[n] << (n-t-k)) if n-t > k else 0
            next_k = {}
            delta = 0
            for previous in (k-1, k+1):
                for old, multiplicity in paths.get(previous, {}).items():
                    if old < h and k < 0:
                        delta += (h-old) * multiplicity
                    record = max(old, h)
                    if record < future:
                        next_k[record] = next_k.get(record, 0) + multiplicity
            if next_k:
                paths_next[k] = next_k
            if delta:
                wrong = (t-k)//2
                for j, p in enumerate(P):
                    weight = p.numerator**wrong * (p.denominator-p.numerator)**(t-wrong)
                    numerators[j] += weight * delta
        paths = paths_next
        if t in checkpoints:
            yield t, tuple(F(u, scale * p.denominator**t)
                           for u, p in zip(numerators, P))


def fixed_variance(n):
    # Only for iid errors 1/5 and survival independent of the answers.
    result = F(0)
    for t in range(1, n+1):
        loss = sum(comb(t,k) * 4**(t-k) for k in range(t//2+1,t+1))
        if t % 2 == 0:
            loss += F(comb(t,t//2) * 4**(t//2), 4)
        result += Q**(t-1) * (Q-1) * loss / 5**t
    return result, result + (Q-1)/Q * F(9,10)**(n+1) * 10


def show(label, low, high, scale=10**6):
    assert low <= high
    print(label, low*scale // 1, -(-high*scale // 1))


def main():
    for p in P:
        print("error, geometric factor", p, Q*((1-p)/2 + 2*p))
    for t, values in record_sums(300, set(range(1,11)) | {100,200,300}):
        if t <= 10:
            assert values == tuple(direct(p, t) for p in P)
            if t < 10:
                continue
            print("direct path checks through 10 agree")
        for p, v in zip(P, values):
            show(f"partial sum in millionths, t={t} p={p}", v, v)
    fixed = fixed_variance(300)
    adaptive = values[0], values[0] + 10 * F(9,10)**301
    assert F(1015979,10**6) < adaptive[0] < adaptive[1] < F(1015980,10**6)
    # At the main calibration, reuse the independently bounded adaptive
    # mean cost interval from depth.txt. The fixed mean is exactly nine.
    for name, (lo, hi), (c, d) in (
        ("fixed", fixed, (9,9)),
        ("adaptive", adaptive, (F(2303238,10**6),F(2303239,10**6))),
    ):
        show(name+" variance in millionths", lo, hi)
        for offset in (0, F(3,16), F(11,144)):
            show(name+f" mean answers times (V + {offset}) in millionths",
                 c*(lo+offset), d*(hi+offset))
    for m, a in ((F(1,4),1), (F(1,12),F(9,11))):
        assert (1-m)*a == F(3,4)
        assert 1-a <= F(1,5)
        print("copied, miss, accuracy, mean signed error",m,m+(1-m)*a,(1-m)*(a-1))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    main()
