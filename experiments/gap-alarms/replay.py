"""Exact synthetic checks. All generating rates appear below."""
from itertools import permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import I, R, B, STATES, add, sub, det, fit, inv, mm, prod, row, times


def mat(xs, d=10):
    return tuple(R(x, d) for x in xs)


def stationary(p):
    z = p[1]+p[2]
    return p[2]/z, p[1]/z


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def observe(model, common=False, flux=False):
    f, labels, sens, alarm = model
    r = sub(I, f)
    m = [mm(inv(r), a) for a in labels]
    if flux:
        # Alternatively count first mark by stationary true-step flux,
        # and solve continuation probabilities by scalar first steps.
        pi = stationary(add(f, add(*labels)))
        raw = [row(pi, a) for a in labels]
        mass = sum(map(sum, raw))
        left = [times(1/mass, a) for a in raw]
    else:
        pi = stationary(add(*m))
        left = [row(pi, a) for a in m]
    no = []
    for s in range(8):
        mask = [i for i in range(3) if B[i] & s]
        beta = (R(9, 10) if common and s else prod(1-alarm[i] for i in mask))
        silent = tuple(w*prod(1-sens[i][j] for i in mask) for j, w in enumerate(f))
        if flux:
            x, y, z, t = silent
            right = []
            for a, b, c, d in labels:
                u = (a+b+y*(c+d)/(1-t))/(1-x-y*z/(1-t))
                v = (c+d+z*u)/(1-t)
                right.append((u, v))
            table = tuple(beta*dot(h, u) for h in left for u in right)
        else:
            table = tuple(beta*sum(row(h, mm(inv(sub(I, silent)), a)))
                          for h in left for a in labels)
        no.append(table)
    triples = [tuple(sum(row(h, mm(a, b))) for h in left for b in m) for a in m]
    assert sum(no[0]) == sum(map(sum, triples)) == 1
    return no[0], triples, no


def swapped(model):
    f, labels, sens, alarm = model
    return f[::-1], tuple(a[::-1] for a in labels), tuple(a[::-1] for a in sens), alarm


def test():
    f = mat([8, 36, 33, 36], 200)
    p = mat([8, 12, 11, 9], 20)
    keep = sub(p, f)
    d = tuple(x*y for x, y in zip(keep, mat([8, 2, 7, 3])))
    labels = d, sub(keep, d)
    searches = [mat(v) for v in [(2, 3, 4, 7), (4, 8, 2, 5), (8, 6, 3, 2)]]
    for name in ["primary", "none", "constant", "common"]:
        common = name == "common"
        alarm = mat([2, 4, 5], 20)
        if name == "none":
            alarm = mat([0]*3)
        if common:
            alarm = mat([1]*3)
        sens = [mat([5]*4)]*3 if name == "constant" else searches
        ranks = []
        matches = 0
        for order in permutations(range(3)):
            model = (f, labels, tuple(sens[i] for i in order),
                     tuple(alarm[i] for i in order))
            obs = observe(model, common)
            assert obs == observe(model, common, True)
            rank, found = fit(*obs)
            ranks.append(rank)
            if name in ("primary", "none"):
                assert rank == 7 and found in (model, swapped(model))
                assert observe(found, flux=True) == obs
                matches += 1
            if common:
                assert rank > 7
        print(name, "ranks", *ranks, "exact recoveries", matches)
    print("det(P)", det(p))


if __name__ == "__main__":
    test()
