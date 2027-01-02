"""Exact synthetic witnesses for the two laws of T-5661. Python 3."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

BITS = (0, 1)
CELLS = list(product(BITS, repeat=3))  # h, a, y
R = F(2, 25)


def chance(bit, p):
    return p if bit else 1-p


def outcome(shared, h, u, a):
    return F(1+2*h+5*u, 10) if shared else F(2+2*h+3*a, 10)


def law(shared):
    return {(h, a, y, u): F(1, 4)*chance(a, F(1+3*u, 5))*chance(y, outcome(shared, h, u, a))
            for h, a, y in CELLS for u in BITS}


def effect(shared):
    rates = [sum(outcome(shared, h, u, a) for h, u in product(BITS, repeat=2))/4
             for a in BITS]
    return rates[1]-rates[0]


def verify(name, worlds, channel, expected):
    visible = []
    for shared, joint in worlds.items():
        seen, errors = defaultdict(F), defaultdict(F)
        for (h, a, y, u), mass in joint.items():
            p = channel(shared, h, a, y, u)
            assert 0 <= p <= 1
            for w in BITS:
                amount = mass*chance(w, p)
                seen[h, a, y, w] += amount
                if w != u:
                    errors[u] += amount
        assert sum(seen.values()) == 1 and len(seen) == 16
        assert [2*errors[u] for u in BITS] == [expected]*2
        visible.append(seen)
    assert visible[0] == visible[1]
    print(name, "equal cells", len(visible[0]), "false alarm and miss", expected)


def main():
    worlds = {shared: law(shared) for shared in (True, False)}
    s, r = worlds[True], worlds[False]
    assert effect(True) == 0 and effect(False) == F(3, 10)
    gaps = {}
    for z in CELLS:
        h, a, y = z
        assert sum(s[z+(u,)] for u in BITS) == sum(r[z+(u,)] for u in BITS)
        gaps[z] = s[z+(1,)]-r[z+(1,)]
        # Separate calculation from the posterior of U given A.
        t = F(1+3*a, 5)
        assert gaps[z] == (2*y-1)*F(1, 4)*t*(1-t)*F(1, 2)
    assert sum(map(abs, gaps.values()))/2 == R
    print("minimum by cell distances", R, "effects", effect(True), effect(False))

    def midpoint(shared, h, a, y, u):
        z = h, a, y
        change = gaps[z]*(-1 if shared else 1)/2
        mass = worlds[shared][z+(u,)]
        if u:
            return 1+min(0, change)/mass
        return max(0, change)/mass

    verify("separate retrospective", worlds, midpoint, R)
    verify("copy A", worlds, lambda shared, h, a, y, u: F(a), F(1, 5))
    verify("fair coin", worlds, lambda *args: F(1, 2), F(1, 2))
    mix = (F(1, 10)-R)/(F(1, 2)-R)
    verify("ten percent", worlds, lambda *args: (1-mix)*midpoint(*args)+mix/2, F(1, 10))


if __name__ == "__main__":
    main()
