"""Exact replay of adaptive.py on the small constructed laws."""
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from math import lcm
from pathlib import Path

spec = spec_from_file_location("adaptive", Path(__file__).with_name("adaptive.py"))
ad = module_from_spec(spec)
spec.loader.exec_module(ad)


def manual(bits, reply, r):
    # Evaluate each moment separately, reading the full path even on zeros.
    out = []
    for j in range(2*r):
        t, value = 0, 1
        for i in range(2*r):
            value *= bits[t] - bits[t+1]
            t += 2
            if i < j:
                t += reply[t]
            value *= bits[t] - bits[t+1]
            t += 2
        out.append(value)
    return tuple(out)


def leaves(node, path=()):
    if isinstance(node, ad.Choice):
        for i, sub in enumerate((node.missed, node.adjacent)):
            yield from leaves(sub, path+((node.gap, i),))
    else:
        yield path, node


def compare(x, r):
    # All 2^(2r-1) sequences of successive answers. An unused answer
    # cannot influence the prefix of decisions in the manual policy.
    tree = ad.design(x, r)
    for answers in product((0, 1), repeat=2*r-1):
        lookup, offset = {}, 2
        for answer in answers:
            lookup[offset] = answer
            offset += 4 + answer
        used = []

        def check(g):
            used.append(g)
            return lookup[g]

        got = ad.read(tree, check)
        assert used == list(lookup)[:len(used)]
        assert got == manual(x, lookup, r)
    return tree


def matrices(lam):
    # 2560 M_x, 2560 F M_x and 2560 (I-F) M_x.
    out = {}
    u, v = 16+lam*64, 16-lam*64
    for bit, m in enumerate(((2, 5, 5, 8), (8, 5, 5, 2))):
        all_ = tuple(128*z for z in m)
        ff = tuple(u*z + v*m[i ^ 2] for i, z in enumerate(m))
        assert all(z.denominator == 1 for z in ff)
        ff = tuple(map(int, ff))
        out[bit, None] = all_
        out[bit, 0] = ff
        out[bit, 1] = tuple(a-b for a, b in zip(all_, ff))
    return out


def mass(mats, x, path):
    checked = dict(path)
    a, b = 1, 1
    for i, bit in enumerate(x):
        u, v, w, z = mats[bit, checked.get(i)]
        a, b = a*u+b*w, a*v+b*z
    return a+b


def evaluate():
    params = [F(-1, 32), F(1, 16), F(1, 64), F(5, 32)]
    weights = ((F(1, 3), F(2, 3), 0, 0), (0, 0, F(8, 9), F(1, 9)))
    mats = [matrices(lam) for lam in params]
    raw = [[0]*9 for _ in params]
    hist = [0]*4
    for x in product((0, 1), repeat=19):
        node = compare(x, 2)
        depth = 0
        for path, scores in leaves(node):
            depth = max(depth, len(path))
            if not path and not any(scores):
                continue  # zero score and zero cost, keep full denominator
            for m, tally in zip(mats, raw):
                z = mass(m, x, path)
                for j, a in enumerate(scores):
                    tally[j] += z * a
                    tally[4+j] += z * a*a
                tally[8] += z * len(path)
        hist[depth] += 1
    print("full words by maximum tree depth", *hist)
    k, v = F(-9, 400), F(91, 200)**8
    for lam, sums in zip(params, raw):
        row = [F(z, 2*2560**19) for z in sums]
        assert row[:4] == [k**4*lam**j for j in range(4)]
        assert row[4:8] == [v]*4
        print("lambda", lam, "means and seconds OK, cost %.10f" % float(row[8]))
    for tag, wt in zip("AB", weights):
        rate = F(sum(a*s[8] for a, s in zip(wt, raw)), 2*2560**19)
        print(tag, "joint mean checks", rate, "%.10f" % float(rate), "below .02", rate < F(1, 50))
        ideal = [k**4 * sum(a*x**j for a, x in zip(wt, params)) for j in (1, 2, 3)]
        probs = [((v+m)/2, (v-m)/2) for m in ideal]
        n0 = lcm(*(p.denominator for pair in probs for p in pair))
        for mult in (1, 100000):
            n = n0 * mult
            counts = [(int(n*u), int(n*w)) for u, w in probs]
            rules = [(1,), (1, 32), (-1, 16)]
            found = ad.signs(n, counts, rules)
            print(tag, "ideal frequencies n", n, "certified", sorted(found))
            if mult == 100000:
                assert found == ({1, -1} if tag == 'A' else {1})


def boundaries():
    for r in (1, 3):
        length = 10*r-1
        for i in range(1, 32):
            compare(tuple((k//i + k) % 2 for k in range(length)), r)
    assert ad.signs(10**6, [(0, 0)]*3, [(1,), (1, 2)]) == set()
    assert ad.signs(40, [(10, 5), (9, 8), (7, 9)], [(1,), (1, -1)]) == set()
    assert ad.signs(10000, [(5000, 0)], [(1,)]) == {1}
    tree = ad.design((1, 0)*9+(1,))
    assert isinstance(tree, ad.Choice)
    for f in (lambda: ad.design([0]*18), lambda: ad.design([2]*19),
              lambda: ad.design([0]*19, 0), lambda: ad.read(tree, lambda g: None),
              lambda: ad.read(tree, {}.__getitem__), lambda: ad.read(tree, lambda g: 2),
              lambda: ad.signs(5, [(4, 2)], [(1,)])):
        try:
            f()
        except (ValueError, KeyError):
            continue
        raise AssertionError("invalid input accepted")
    print("boundaries and r=1,3 OK")


if __name__ == "__main__":
    boundaries()
    evaluate()
