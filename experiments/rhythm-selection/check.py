"""Independent arithmetic on the saved joint hit counts. Standard library only."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from statistics import variance
from math import sqrt


def sum_loss(n, k):
    """Minimum squared loss summed over n binary outcomes with k successes."""
    return F(k * (n - k), n)


def gain(left, right, y):
    a, b = sum(left), sum(right)
    i = sum(w * v for w, v in zip(left, y))
    j = sum(w * v for w, v in zip(right, y))
    loss = sum_loss(a + b, i + j) - sum_loss(a, i) - sum_loss(b, j)
    return loss / (a + b)


def maximum(left, right):
    return max(gain(left, right, y) for y in product((0, 1), repeat=len(left)))


def check(lines):
    seed = int(lines[0])
    records = [row.split() for row in lines[1:]]
    totals = {m: [0]*4 for m in "SU"}
    by_mode = {m: [[0]*4 for _ in range(2)] for m in "SU"}
    delta = [0]*4
    variances = []
    strata = set()
    for row in records:
        if row[0] != "joint":
            continue
        mode, parity, *cells = map(int, row[1:])
        assert len(cells) == 16 and min(cells) >= 0 and sum(cells) == 500
        assert (mode, parity) not in strata
        strata.add((mode, parity))
        sample = []
        for mask, n in enumerate(cells):
            ur, uf, sr, sf = map(int, f"{mask:04b}")
            sample.extend([ur - uf - sr + sf] * n)
            for name, f, r in (("S", sf, sr), ("U", uf, ur)):
                cell = [(1, 0), (0, 1), (1, 1), (0, 0)].index((f, r))
                totals[name][cell] += n
                by_mode[name][0][mode] += n*f
                by_mode[name][1][mode] += n*r
        variances.append(variance(sample))
        delta[mode] += sum(sample)
    assert strata == set(product(range(4), range(2)))
    print("seed", seed)
    for name in "SU":
        pair, = [r for r in records if r[:2] == [name, "W2"]]
        assert list(map(int, pair[-4:])) == totals[name]
        for j, suffix in enumerate("+-"):
            row, = [r for r in records if r[:2] == [name, "W2"+suffix]]
            fp, fn, errors, kept_errors = map(int, row[-4:])
            assert fn == 4000 - sum(by_mode[name][j])
            assert fp + fn == errors and kept_errors <= errors
        f, r, c, _ = totals[name]
        print(name, "reverse minus forward pp", (r-f)/40)
        if name == "U":
            a, b = f+c, r+c
            assert b >= a
            tv = F(b-c, b)
            bound = F(a*b, (a+b)**2) * tv**2
            left, right = [f, 0, c], [0, r, c]
            assert maximum(left, right) == gain(left, right, [0, 1, 0]) == bound
            assert maximum([c], [c]) == 0
            assert maximum(*by_mode[name]) <= bound
            print("U selection ceiling", f"{float(bound):.9f}",
                  "four modes alone", f"{float(maximum(*by_mode[name])):.9f}")
    effect = sum(delta)/40
    primary, = [r for r in records if r[0] == "extra"]
    assert effect == float(primary[4])
    leave, = [r for r in records if r[0] == "leave"]
    assert [f"{(sum(delta)-x)/30:.4f}" for x in delta] == leave[-4:]
    se = 100*sqrt(sum(variances)/500)/8
    print("difference pp", effect, "by mode", [x/10 for x in delta])
    print("normal check 95%", *(f"{effect+s*1.96*se:.4f}" for s in (-1, 1)))
    return seed


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    raw = Path(__file__).with_name("results.txt").read_text(encoding="utf-8")
    panels = raw.split("\nseed ")[1:]
    assert [check(p.splitlines()) for p in panels] == [72061229, 91341702]
