"""Direct integer enumeration of all 19-mark words in the two calibration mixtures.

Run with Python 3.11+, no input files or nonstandard libraries. The calculations
include trailing unqueried marks. No other regime-audits program is imported.
Performed by: @weals-theater with OpenAI Codex.
"""
from fractions import Fraction as Z
from itertools import product
from math import lcm

LENGTH = 19
# Entry order is 00, 01, 10, 11. Both mark operators have denominator 20.
MARKS = ((2, 5, 5, 8), (8, 5, 5, 2))
THETA = (-2, 4, 1, 10)  # 64 times the true eigenvalue
MIXTURES = (("A", (1, 2, 0, 0)), ("B", (0, 0, 8, 1)))
MARK_DEN = 2*20**LENGTH
LOTTERY = lcm(*range(1, 9))


def times(m, n):
    a, b, c, d = m
    e, f, g, h = n
    return (a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h)


def tables():
    by_law = {}
    for value in THETA:
        # F/128 is the actual miss matrix in this integer representation.
        miss = (16+value, 16-value, 16-value, 16+value)
        keep = tuple(base-x for base, x in zip((128, 0, 0, 128), miss))
        blocks = {}
        for bit, m in enumerate(MARKS):
            failure, success = times(miss, m), times(keep, m)
            assert min(*failure, *success) >= 0
            assert tuple(a+b for a, b in zip(failure, success)) == tuple(128*x for x in m)
            blocks[None, bit] = m
            blocks[0, bit], blocks[1, bit] = failure, success
        by_law[value] = blocks
    return by_law


def pattern(j, choices, tables_by_law):
    """Mask the left position of each required unequal pair, most significant bit first."""
    ask = [None]*LENGTH
    mask = 0
    start = 0
    for bit in (None,)*(4-j) + choices:
        second = start + 2 + int(bit == 1)
        for i in (start, second):
            mask |= 1 << (LENGTH-1-i)
        ask[second] = bit  # mark after the requested gap
        start = second + 2
    assert start <= LENGTH and mask.bit_count() == 8
    assert sum(x is not None for x in ask) == j
    # Compile a pair of integer matrices for each possible arriving mark.
    operators = [tuple((blocks[a, 0], blocks[a, 1]) for a in ask)
                 for blocks in tables_by_law.values()]
    return mask, operators


def words(n, code, u, v):
    """Propagate a stationary row of masses (1,1)/2 through each possible word."""
    if n == 0:
        yield code, u+v
        return
    yield from words(n-1, 2*code, 2*u+5*v, 5*u+8*v)
    yield from words(n-1, 2*code+1, 8*u+5*v, 5*u+2*v)


def joint(bits, operators):
    """Joint probability numerator of this word and the whole requested answer path."""
    u, v = 1, 1
    for bit, step in zip(bits, operators, strict=True):
        a, b, c, d = step[bit]
        u, v = u*a+v*c, u*b+v*d
    return u+v


def replay(j):
    by_law = tables()
    paths = [pattern(j, seq, by_law) for seq in product((0, 1), repeat=j)]
    count, mass = [0]*(len(paths)+1), [0]*(len(paths)+1)
    first, second = [[0]*4 for _ in range(2)], [[0]*4 for _ in range(2)]
    den = MARK_DEN * 128**j
    for code, mark_mass in words(LENGTH, 0, 1, 1):
        differing = (code ^ (code << 1))
        active = [(mask, op) for mask, op in paths if differing & mask == mask]
        size = len(active)
        count[size] += 1
        mass[size] += mark_mass
        if not active:
            continue
        bits = tuple((code >> shift) & 1 for shift in range(LENGTH-1, -1, -1))
        for mask, op in active:
            # Eight factors have sign +1 at a left 1 and -1 at a left 0.
            sign = (-1)**((code & mask).bit_count())
            for i, matrices in enumerate(op):
                event = joint(bits, matrices)
                assert 0 <= event <= mark_mass*128**j
                # Uniform draw represented by LOTTERY equally likely tickets.
                # Zero-valued paths never add a score, even under the full draw.
                for method, width in enumerate((len(paths), size)):
                    tickets = LOTTERY//width
                    assert tickets*width == LOTTERY
                    payment = width*sign
                    first[method][i] += event*tickets*payment
                    second[method][i] += event*tickets*payment**2
    assert sum(count) == 2**LENGTH and sum(mass) == MARK_DEN
    assert sum(k*c for k, c in enumerate(count)) == 2**j * 2**(LENGTH-8)
    assert first[0] == first[1]
    assert all(x >= y for x, y in zip(*second))
    print("j", j, "word counts by active path count from 0", *count)
    used = Z(sum(mass[1:]), MARK_DEN) if j else Z(0)
    print("audited fraction", used, f"({float(used):.9%})", "mean paid gaps", j*used)
    for name, weights in MIXTURES:
        def average(values):
            return Z(sum(w*x for w, x in zip(weights, values)),
                     sum(weights)*den*LOTTERY)
        baseline, optimized = map(average, first)
        raw, filtered = map(average, second)
        rhs = Z(9, 400)**4 * sum(w*Z(t, 64)**j for w, t in zip(weights, THETA))/sum(weights)
        assert baseline == optimized == rhs
        assert j != 3 or (used < Z(1, 10) and filtered < raw)
        print(name, "means both", baseline, "second moments", raw, filtered,
              "ratio", f"{float(filtered/raw):.9f}")


if __name__ == "__main__":
    for j in range(4):
        replay(j)
