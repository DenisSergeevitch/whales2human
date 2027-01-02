"""T-4399. Algebraic expansion and a raw score for a uniform k-gap audit."""
from fractions import Fraction as R
from itertools import product
from math import comb


def length(k):
    if k < 1:
        raise ValueError("positive budget required")
    h = k + (k % 2 == 0)
    return 2*h+k+5


def terms(k, j, kind="W"):
    """Generate (sign, word) before choosing the score A.

    A and Q consume a mark. R checks the gap before the next consumed mark.
    W: weighted moment. U: reweighted moment. I: scalar matrix U I.
    """
    if not 0 <= j <= k or k < 1 or kind not in ("W", "U", "I"):
        raise ValueError("invalid expansion")
    if kind == "I" and j != 0:
        raise ValueError("scalar has no gap checks")
    h = k + (k % 2 == 0)
    c = ((1, "AQ"), (-1, "QA"))
    first = c if kind != "U" else tuple(
        p for s, w in c for p in ((2*s, w), (-s, "Q"+w), (-s, w+"Q")))
    for det in product((-1, 0, 1), repeat=h-1):
        left, right = "A"*det.count(0), "A"*det.count(1)
        slots = ["AA" if d == -1 else "A" for d in det] + [""]
        for (f, initial), (g, second) in product(first, c):
            sign = f*g*(-1)**det.count(-1)
            prefix = left+initial+right+second
            if kind == "I":
                for (u, third), (v, fourth) in product(c, repeat=2):
                    yield sign*u*v, prefix+third+fourth+"".join(slots)
                continue
            for bs in product(("", "Q"), repeat=j+1):
                body = "".join(("R"+bs[i+1] if i < j else "") + slot
                               for i, slot in enumerate(slots))
                yield -sign*(-1)**bs.count("Q"), prefix+"A"+bs[0]+body+"A"


def polynomial(k, b):
    """Coefficients of p(lambda)-1, increasing powers of 1-lambda."""
    if not 0 < b < 1 or k < 1:
        raise ValueError("require 0 < b < 1 and k >= 1")
    x, y = 1-R(2)/b, R(2)/b
    prev, now = [1], [x, y]
    for _ in range(1, k):
        next_poly = [-p for p in prev]+[0, 0]
        for i, v in enumerate(now):
            next_poly[i] += 2*x*v
            next_poly[i+1] += 2*y*v
        prev, now = now, next_poly
    now[0] -= 1
    return [v/2 for v in now]


def compile_score(k, b):
    """One exact score, for small k. Call on independent windows.

    Supply L marks and k gaps sampled uniformly without replacement.
    Use a dictionary from zero-based left mark position to 0 or 1.
    A one confirms true adjacency. Extra checks require a new sampling weight.
    """
    n = length(k)
    paths = []
    for j, v in enumerate(polynomial(k, b)):
        weight = v*comb(n-1, j)/comb(k, j)
        for u, word in terms(k, j):
            pos = 0
            marks, gaps = [], []
            for token in word:
                if token == "R":
                    gaps.append(pos-1)
                else:
                    if token == "A":
                        marks.append(pos)
                    pos += 1
            assert pos <= n and len(set(gaps)) == len(gaps) == j
            assert all(0 <= i < pos-1 for i in gaps)
            paths.append((u*weight, marks, gaps))

    def score(bits, answers):
        if len(bits) != n or not all(v in (0, 1) for v in bits):
            raise ValueError("wrong marks")
        if len(answers) != k or any(type(i) is not int or not 0 <= i < n-1
                                    or v not in (0, 1) for i, v in answers.items()):
            raise ValueError("wrong gap audit")
        total = R(0)
        for weight, marks, gaps in paths:
            if all(answers.get(i) == 1 for i in gaps):
                count = sum(bits[i] for i in marks)
                # Sum of X products, (1-X) products and (2X-1) products.
                total += weight*((count == len(marks)) + (count == 0)
                                 + (-1)**(len(marks)-count))
        return total

    return score


if __name__ == "__main__":
    score = compile_score(1, R(1, 2))
    print("one artificial window", score((0, 1, 1, 0, 0, 1, 0, 1), {4: 1}))
