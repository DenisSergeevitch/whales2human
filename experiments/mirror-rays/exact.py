"""T-4042. Independent integer checks. 'pair' means two synthetic direct sources."""
from collections import defaultdict
from csv import DictReader
from decimal import Decimal as D
from itertools import product
from math import isqrt
import sys

H = [-4, -2, -1, 0, 1, 2, 4]
GRID = [v for v in product(H, H, [-1, -.5, 0, .5, 1]) if any(v)]


def cross(a, b):
    return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))


def dot(a, b):
    return sum(i*j for i, j in zip(a, b))


def plus(a, b):
    return tuple(i+j for i, j in zip(a, b))


def moved(a, v, t):
    return tuple(i+t*j for i, j in zip(a, v))


def det(p, q, v, w):
    # Coefficients of 1, t and t squared in the unnormalized cross product.
    c0 = cross(p, q)
    c1 = plus(cross(p, w), cross(v, q))
    c2 = cross(v, w)
    return dot(c0, cross(c1, c2))


def close_angle(a, b, five=False):
    # cos^2(10 degrees) is the only root above 3/4 of
    # 64x^3 - 96x^2 + 36x - 3. Use integer products only.
    ab = dot(a, b)
    num, den = ab*ab, dot(a, a)*dot(b, b)
    if five:
        # Within five degrees iff double the angle is within ten.
        if ab <= 0:
            return False
        ab = 2*num-den
        num, den = ab*ab, den*den
    return (ab > 0 and 4*num > 3*den and
            64*num**3 - 96*num*num*den + 36*num*den**2 >= 3*den**3)


def tick(v):
    # Integer coordinates in half metres, hence 3 units per millisecond.
    x, y, z = (int(2*c) for c in v)
    a = (x, y, z)
    image = (-x, y, z)
    other = (2, 6, -2)
    angular = direct = True
    scale = 10**10
    lags = {t: 0 for t in range(-10, 41, 10)}
    for station in (0, 560):
        p, q = (1000-station, 1600, 700), (-2600-station, 1600, 700)
        above = (1000-station, 1600, 2772)
        assert det(p, q, a, image) == det(p, above, a, (x, y, -z)) == 0
        if station == 0:
            fails = bool(det(p, q, a, other))
        else:
            fails |= bool(det(p, q, a, other))
        for t in lags:
            u, w = moved(q, image, t), moved(q, other, t)
            angular &= close_angle(u, w)
            direct &= close_angle(u, w, five=True)
            diff = isqrt(dot(w, w)*scale**2)-isqrt(dot(u, u)*scale**2)
            lags[t] += diff if station == 0 else -diff
    # Each difference of four floor roots differs from the exact scaled
    # value by less than two units. Include zeros for the common first track.
    values = [0, *lags.values()]
    fixed = max(map(abs, values))
    free = max(values)-min(values)
    assert abs(fixed-30*scale) > 2 and abs(free-60*scale) > 4
    assert abs(fixed-15*scale) > 2 and abs(free-30*scale) > 4
    return (fails, angular, angular and fixed < 30*scale, angular and free < 60*scale,
            direct and fixed < 15*scale, direct and free < 30*scale)


def census(path, verified, unpenalized=False):
    cells = defaultdict(dict)
    with open(path, newline="", encoding="utf-8-sig") as src:
        for row in DictReader(src):
            key = row["panel"], tuple(float(row[i]) for i in "xyz")
            length = row["length"]
            assert length not in cells[key]
            cells[key][length] = row
    assert set(cells) == set(product(("side", "surface", "pair"), GRID))

    def win(row, m=".119075"):
        return (D(row["two"])+D(m) < D(row["image"]) and
                D(row["two"]) < D(row["constant"]))

    def good(row):
        return all(row[k+"_cap"] == "0" and row[k+"_physical"] == "1"
                   for k in ("two", "image"))

    for name in ("side", "surface", "pair"):
        sections = [set() for _ in range(8)]
        clean = [0, 0]
        for v in GRID:
            links = cells[name, v]
            a = links["280"]
            raw = win(a, "0")
            margin = win(a)
            if name == "pair" and margin and good(a):
                clean[0] += int(verified[v][4])
                clean[1] += int(verified[v][5])
            if unpenalized:
                assert set(links) == {"280"}
                if margin:
                    sections[1].add(v)
                    if good(a):
                        sections[4].add(v)
                        if verified[v][2]:
                            sections[6].add(v)
                        if verified[v][3]:
                            sections[7].add(v)
                continue
            assert ("250" in links) == margin
            both = margin and win(links["250"])
            ok = both and good(a) and good(links["250"])
            assert ("89.037" in links) == ok
            all_three = ok and win(links["89.037"]) and good(links["89.037"])
            for bucket, keep in zip(sections, (raw, margin, win(a, ".129075"), both,
                                              ok, all_three, margin and verified[v][2],
                                              margin and verified[v][3])):
                if keep:
                    bucket.add(v)
        if unpenalized:
            print(name, "no penalty margin and quality margin", len(sections[1]), len(sections[4]))
            if name == "pair":
                print("post hoc: quality margin and common-fixed common-free",
                      *(len(b) for b in sections[6:]))
                print("post hoc: quality margin and direct fixed free", *clean)
            continue
        print(name, "raw margin raised both admissible all3", *(len(b) for b in sections[:6]))
        if name == "pair":
            print("pair margin and common-fixed common-free", *(len(b) for b in sections[6:]))
            print("post hoc: quality margin and direct fixed free", *clean)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O for the checks.")
    print("All scenes synthetic. pair = two simulated direct sources.")
    verified = {v: tick(v) for v in GRID}
    print("pair rank exclusions, angle, fixed, free, post hoc direct fixed and free",
          *map(sum, zip(*verified.values())))
    if sys.argv[1:]:
        census(sys.argv[1], verified)
    if sys.argv[2:]:
        census(sys.argv[2], verified, unpenalized=True)
