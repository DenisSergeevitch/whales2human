"""Independent direct enumeration. Python standard library only."""
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import gain, harm
from examples import STRESS, EMPTY


def direct(cells, labels):
    # Reconstruct each method's counts from one complete allocation.
    fp, fn, bg, sig = ([0, 0] for _ in range(4))
    shared, gap = 0, 0
    for k, ((n, _, _), y) in enumerate(zip(cells, labels)):
        pair = divmod(k, 3)
        for side, call in enumerate(pair):
            if call == 2:
                continue
            bg[side] += n - y
            sig[side] += y
            if call == 1:
                fp[side] += n - y
            else:
                fn[side] += y
        if 2 not in pair:
            shared += n
            gap += (pair[0] - pair[1]) * (n - 2*y)

    def difference(count, size):
        if not min(size):
            return None
        return Fraction(count[1], size[1]) - Fraction(count[0], size[0])

    risk = difference([fp[i] + fn[i] for i in (0, 1)],
                      [bg[i] + sig[i] for i in (0, 1)])
    return (None if risk is None else -risk,
            Fraction(gap, shared) if shared else None,
            difference(fp, bg), difference(fn, sig))


def verify(cells):
    ranges = [range(p, n - q + 1) for n, p, q in cells]
    all_scores = list(zip(*(direct(cells, values) for values in product(*ranges))))
    results = gain(cells), gain(cells, shared=True), harm(cells, 0), harm(cells, 1)
    for k, (observed, got) in enumerate(zip(all_scores, results)):
        if None in observed:
            assert got is None, (k, cells, got)
            continue
        assert got is not None
        assert (min(observed), max(observed)) == tuple(v.value for v in got), (k, cells)
        for v in got:
            assert len(v.signals) == 9
            assert all(y in r for y, r in zip(v.signals, ranges))
            assert direct(cells, v.signals)[k] == v.value
    return len(all_scores[0])


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    choices = (EMPTY, (1, 0, 0), (1, 1, 0), (1, 0, 1))
    count = total = 0
    for items in product(choices, repeat=8):
        total += verify(items + (EMPTY,))
        count += 1
    print("All binary-size layouts excluding double abstention", count, total)
    random = Random(4976)
    count = total = 0
    for _ in range(600):
        cells = []
        for k in range(9):
            p, q = random.randrange(8), random.randrange(8)
            u = random.randrange(5 if k in (0, 4) else 2)
            cells.append((p+q+u, p, q))
        total += verify(cells)
        count += 1
    print("Additional layouts including double abstention", count, total)
    print("Constructed example, completions", verify(STRESS))
    large = list(STRESS)
    large[4] = (10**24, 0, 0)
    assert harm(large, 1)[1].value == Fraction(1, 2)
    for bad in ([EMPTY]*8, [EMPTY]*10, [(1, 1, 1)]*9, [(1, -1, 0)]*9,
                [{0: 0, 1: 0, 2: 0}]*9, [(True, 0, 0)]*9, [(1.0, 0, 0)]*9):
        for f in (gain, lambda a: harm(a, 0)):
            try:
                f(bad)
            except ValueError:
                continue
            raise AssertionError(bad)
    for call in (lambda: gain(STRESS, shared="False"), lambda: harm(STRESS, 2)):
        try:
            call()
        except ValueError:
            continue
        raise AssertionError("Invalid flag")
    print("Large-count turn, invalid inputs, endpoints and witnesses passed")


if __name__ == "__main__":
    main()
