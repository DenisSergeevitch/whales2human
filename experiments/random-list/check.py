"""Enumerate both audit designs under every endpoint-anchored binary mask."""
from fractions import Fraction as Q
from itertools import product, pairwise
from pathlib import Path
from runpy import run_path

code = run_path(str(Path(__file__).with_name('design.py')))
estimate, inspect = code['estimate'], code['inspect']
coeff, variance, equal = code['coeff'], code['variance'], code['equal']


def enum(bits, keep, p, whole):
    first = ''.join(bits[i] for i in keep)
    jobs = ([(j, bits[a+1:b]) for j, (a, b) in enumerate(pairwise(keep)) if b > a+1]
            if whole else [i for i in range(len(bits)) if i not in keep])
    # Empty gaps do not affect the score. Sum over their choices implicitly.
    mass = err = mse = Q(0)
    for decisions in product((0, 1), repeat=len(jobs)):
        chosen = [job for job, yes in zip(jobs, decisions) if yes]
        prob = p**len(chosen) * (1-p)**(len(jobs) - len(chosen))
        if whole:
            score = inspect(first, dict(chosen), p)
        else:
            observed = [('A' if i in keep else 'B') + b for i, b in enumerate(bits)
                        if i in keep or i in chosen]
            score = estimate(observed, p)
        mass += prob
        err += prob * (score - equal(bits))
        mse += prob * (score - equal(bits))**2
    assert mass == 1 and err == 0
    return mse, 2**len(jobs)


def run(p):
    r = (1-p)/p
    masks = n_event = n_gap = 0
    for n in range(1, 8):
        for x in product('01', repeat=n):
            bits = ''.join(x)
            for include in product((False, True), repeat=max(n-2, 0)):
                keep = [i for i in range(n) if i == 0 or i == n-1 or include[i-1]]
                terms = [coeff(bits[a:b+1]) for a, b in pairwise(keep)]
                v, e = enum(bits, keep, p, False)
                w, g = enum(bits, keep, p, True)
                assert v == sum(variance(c, r) for c, _ in terms)
                assert w == sum(delta for _, delta in terms) * r
                masks += 1
                n_event += e
                n_gap += g
    print('p, masks, event outcomes, gap outcomes', p, masks, n_event, n_gap)


if __name__ == '__main__':
    for rate in code['RATES']:
        run(rate)
    assert estimate(['A0', 'B1', 'A0'], Q(1, 4)) == -3
    assert coeff('0110000') == ({1:5, 2:4}, 9)
    print('All conditional means and variances match exactly.')
