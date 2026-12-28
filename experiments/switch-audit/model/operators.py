"""Rebuild the law of reports and intervening misses from short tables."""
import sys
from itertools import product as words
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import collapse, example, grid_law
from laws import F, Law, eye, inverse, minus, product, total


def tables(law):
    """Return the two endpoint margins, pairs, triples by middle and audited pairs."""
    u = [product(law.w, m)[0] for m in law.m]

    def by_state(matrices):
        cols = [product(m, law.one) for m in matrices]
        return [[col[i][0] for col in cols] for i in range(law.n)]

    v = by_state(law.m)
    direct = by_state(law.d)
    return (product(u, law.one), product(law.w, v), product(u, v),
            [product(u, m, v) for m in law.m], product(u, direct))


def basis(pairs):
    """Select independent rows and pivot columns, even with many marks."""
    rows, pivots = [], {}
    for i, source in enumerate(pairs):
        row = [F(x) for x in source]
        for j, pivot in pivots.items():
            if row[j]:
                row = [x - row[j]*y for x, y in zip(row, pivot, strict=True)]
        j = next((j for j, x in enumerate(row) if x), None)
        if j is not None:
            rows.append(i)
            pivots[j] = [x/row[j] for x in row]
    return rows, list(pivots)


def reconstruct(k, left, right, pairs, triples, adjacent):
    """Use only the exact tables and the assumed number of roles."""
    rows, cols = basis(pairs)
    if len(rows) < k:
        return None
    if len(rows) > k:
        raise ValueError("pair rank exceeds the proposed order")

    def block(table):
        return [[table[i][j] for j in cols] for i in rows]

    inv = inverse(block(pairs))
    end = product(inv, [left[i] for i in rows])
    r = product(inv, block(adjacent))
    f = minus(eye(k), r)
    d = [product(r, inv, block(h)) for h in triples]
    start = [[right[0][j] for j in cols]]
    visits = product(start, inverse(r))
    mean = product(visits, end)[0][0]
    return f, d, start, [[x/mean for x in visits[0]]], end, 1/mean, cols


def gaps(w, f, d, end):
    masses = []
    for _ in range(5):
        masses.append(product(w, total(d), end)[0][0])
        w = product(w, f)
    masses.append(product(w, end)[0][0])
    assert sum(masses) == 1
    return masses


def check(title, law, dependent=False):
    k = law.n
    control = Law(law.f, [total(law.d)])
    assert reconstruct(k, *tables(control)) is None
    result = reconstruct(k, *tables(law))
    if result is None:
        print(title, "deficient rank, abstain")
        return False
    f, d, w, pi, end, coverage, cols = result
    # The generator enters only for validation.
    v = [[sum(law.m[j][i]) for j in cols] for i in range(k)]
    for a, b in zip([law.f, *law.d], [f, *d]):
        assert product(inverse(v), a, v) == b
    assert product(law.w, v) == w and product(law.pi, v) == pi
    assert coverage == law.coverage
    original = [law.f, *law.d]
    rebuilt = [f, *d]
    for word in words(range(len(original)), repeat=3):
        direct = [original[i] for i in word]
        fitted = [rebuilt[i] for i in word]
        assert product(pi, *fitted, end) == product(law.pi, *direct, law.one)
    dist = gaps(w, f, d, end)
    assert dist == gaps(law.w, law.f, law.d, law.one)
    print(title, "coverage", coverage, "words", len(original)**3,
          "miss counts 0,1,2,3,4,5+", *(str(x) for x in dist))
    if dependent:
        both = product(w, total(d), total(d), end)[0][0]
        assert both == product(law.w, total(law.d), total(law.d), law.one)[0][0]
        print("two adjacent gaps", both, "product", dist[0]**2)
        assert dist[0] != coverage and both != dist[0]**2
    return True


def three(singular=False, unequal=False):
    probs = [[F(n, 8) for n in row] for row in ((5, 2, 1), (1, 5, 2), (2, 1, 5))]
    ids = range(3)
    weight = 1 if unequal else 2
    f = [[F(1, 12) if singular else probs[i][j] * F(3-(i+weight*j) % 3, 4)
          for j in ids] for i in ids]
    d = [[[x * (F(3, 4) if j == m else F(1, 8))
           for j, x in enumerate(row)] for row in minus(probs, f)] for m in ids]
    return Law(f, d)


def main():
    for k, mix in [(F(-1, 4), False), (F(0), False), (F(0), True)]:
        for z in (F(3, 5), F(11, 10)):
            good = check(f"k={k} z={z} mix={mix}", collapse(example(k, z, mix)))
            assert good == bool(k or mix)
    for singular in (False, True):
        good = check(f"three roles, singular F={singular}", three(singular))
        assert good
    try:
        Law(eye(2), [[[F(0)]*2 for _ in range(2)]])
    except ValueError as e:
        assert str(e) == "no eventual detection"
        print("All misses rejected, eight single-mark controls abstain, mismatches 0")
    else:
        raise AssertionError("Accepted perpetual misses")
    print("Follow-up with unequal detection")
    binary = grid_law(F(1, 4), F(1, 2), [F(i, 4) for i in (1, 3, 2, 3)])
    for law in (collapse(binary), three(unequal=True)):
        good = check(f"{law.n} roles", law, dependent=True)
        assert good
    # Implementation check on the same generator before merging its labels.
    good = check("same binary input, all eight marks", binary, dependent=True)
    assert good


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Replay with assertions enabled.")
    main()
