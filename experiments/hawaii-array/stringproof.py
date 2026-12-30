"""Independent certificates. Run python -IB stringproof.py next to six-fit.tsv. All lengths in metres."""

from csv import DictReader
from fractions import Fraction as F
from math import ceil, floor, isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
src = Path(__file__).resolve().parent
with (src / "six-fit.tsv").open() as stream:
    rows = [{k: F(v) for k, v in row.items()} for row in DictReader(stream, delimiter="\t")]
assert len(rows) == 7
scale = 10**22
e = F(1, 10)
t = F(1, 10000)
drift = F(20, 10**6)


def root(x, upper):
    q = isqrt(x * scale**2 // 1)
    assert q * q <= x * scale**2 < (q + 1) ** 2
    return F(q + upper, scale)


def show(bounds, unit=1, places=7):
    def render(q):
        return (
            ("-" if q < 0 else "")
            + str(abs(q) // 10**places)
            + "."
            + str(abs(q) % 10**places).zfill(places)
        )

    l, u = bounds
    assert u >= l
    return (
        "["
        + render(floor(l * unit * 10**places))
        + ", "
        + render(ceil(u * unit * 10**places))
        + "]"
    )


def geometry(row):
    z0, s, R, p, Z, c = map(row.get, ("z0", "s", "R", "b", "Z", "c"))
    center = z0 + 15 * s
    assert 5 < center - 20 <= 6
    D2 = R**2 + 225 - 30 * p
    # Positive transverse coordinate for P, Q at surface and Q at same depth.
    for depth, proj, r2 in (
        (Z, p, R**2),
        (0, p - 2 * Z * s, R**2 + 4 * z0 * Z),
        (Z, p - 2 * Z * s, R**2 + 4 * z0 * Z),
    ):
        assert (r2 - (depth - z0) ** 2) * (1 - s * s) > (proj - s * (depth - z0)) ** 2
    return center, D2, Z, c


def vertical(d, upper):
    image = []
    rivals = [[], []]
    for row in rows:
        center, D2, Z, c = geometry(row)
        direct = D2 + d * d + 2 * d * (center - Z)
        mirror = direct + 4 * (center + d) * Z
        width = 2 * e / c
        image.append(
            ((root(mirror, upper) - root(direct, not upper)) / c - width) * (1 - drift) - 2 * t
        )
        for j, qz in enumerate((0, Z)):
            other = mirror - 2 * d * (qz + Z)
            rivals[j].append(
                ((root(other, not upper) - root(direct, upper)) / c + width) * (1 + drift) + 2 * t
            )
    return (
        min(image),
        max(rivals[0]),
        min(image) - max(rivals[0]),
        min(image) - max(rivals[1]),
        min(i - j for i, j in zip(image, rivals[0])),
    )


def surface(b, H, A, N, upper):
    a = 20
    assert 0 < N <= b
    r = (b * b + 2 * b * H - N * N) / (2 * N)
    M = root(r * r + a * a + 2 * a * H, not upper) - r
    return A - M, r


def fixtures():
    H = F(6)
    count = 0
    for b in (30, 40, 50, 60, 75, 90, 120):
        for Z in (0, 1, 6, 9, 16, 30, 100, 3000):
            for rho in (0, 1, 20, 1000, 10**9):

                def distance(x, up, rho=rho, Z=Z):
                    return root(rho**2 + (H + x - Z) ** 2, up)

                m = distance(20, False) - distance(0, True)
                n = distance(b, True) - distance(0, False)
                if n <= 0:
                    assert m <= 0
                else:
                    assert surface(b, H, m, min(n, b), False)[0] <= 0
                count += 1
    print(count, "direct controls pass")


def string(row, b, c, mode, upper):
    center, D2, Z, ci = geometry(row)
    z = center - 20
    h = z + Z
    H = {"row": z, "max": max(geometry(x)[0] - 20 for x in rows), "six": F(6)}[mode]
    R2 = D2 + 4 * center * Z - 40 * (center + Z) + 400
    a = 20
    # Bounds also certify monotonicity on [20,120].
    assert 490**2 < R2 < 5010**2 and 55 < h and (120 + 2 * h) ** 2 < R2 / 4 and c / ci < F(105, 100)

    def target(x, up):
        return c * (root(R2 + x * x + 2 * x * h, up) - root(R2, not up)) / ci

    A = target(a, upper)
    N = target(b, not upper)
    assert 0 < N < b
    D, r = surface(b, H, A, N, upper)
    assert r > H + 1
    return (
        D - 2 * e * (1 + c / ci) - 4 * c * t,
        (D - 2 * e * (1 + c / ci)) / (4 * c),
        (D - 4 * c * t) / (2 * (1 + c / ci)),
        r,
        D,
        A,
        N,
    )


def worst(b, mode, upper):
    allpairs = [string(row, b, c, mode, upper) for row in rows for c in (1450, 1550)]
    return [min(x) for x in zip(*allpairs)]


def threshold(mode):
    l, u = F(20), F(120)
    assert worst(l, mode, True)[0] < 0 < worst(u, mode, False)[0]
    while u - l > F(1, 10**9):
        mid = (u + l) / 2
        if worst(mid, mode, False)[0] > 0:
            u = mid
        else:
            assert worst(mid, mode, True)[0] < 0
            l = mid
    return l, u


if __name__ == "__main__":
    fixtures()
    # The sharper comparison has to pass at 60 and 75 m. At 50 m a
    # surface rival already fits within budget at the exact first-row depth.
    assert worst(60, "six", False)[0] > 0 and worst(75, "six", False)[0] > 0
    assert string(rows[0], 50, 1450, "row", True)[0] < 0
    assert string(rows[0], 50, 1450, "row", False)[4] > 0
    print(
        "Vertical station: d, lower image, upper unrestricted, margins unrestricted / Q at P's depth / unrestricted rowwise (us)"
    )
    for d in (0, 2, 5, 10, 15, 20, 30):
        vals = tuple(zip(vertical(d, False), vertical(d, True)))
        print(d, *(show(sorted(pair), 10**6, 4) for pair in vals))
    for mode in ("row", "max", "six"):
        print("String, H =", mode, "b, slack (m), critical t (us), critical e (m)")
        for b in (30, 40, 50, 60, 75, 90, 120):
            vals = tuple(zip(worst(b, mode, False), worst(b, mode, True)))
            assert vals[4][0] > 0
            print(b, show(vals[0]), show(vals[1], 10**6), show(vals[2]))
        print("critical length (m)", show(threshold(mode)))
    for b in (50, 75):
        v = tuple(
            zip(string(rows[0], b, 1450, "row", False), string(rows[0], b, 1450, "row", True))
        )
        print(
            "row 1 surface at 1450 m/s, b =",
            b,
            "r,D,cA,cB in m",
            *(show(sorted(pair)) for pair in v[3:]),
        )
