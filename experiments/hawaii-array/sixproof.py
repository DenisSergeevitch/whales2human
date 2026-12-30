"""Exact rational timing inequalities. Neither the search nor its scores are used."""

import csv
import math
import sys
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHA = "cc1addf52e2f923170e28766e5803ed8874e925723aecad4df59be928b7c2c41"
T0 = F("9.7")
SAMPLE = F(1, 72000)
LIMIT = F(1, 10000)


def cases(file):
    with file.open() as f:
        for row in csv.DictReader(f, delimiter="\t"):
            yield [F(row[k]) for k in ["c", "v", "z0", "s", "R", "b", "Z", "E1", "E2", "E3"]]


def read(file):
    if sha256(file.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check measured values in double.tsv")
    with file.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert [(int(r["no"]), int(r["ch"])) for r in rows] == [
        (j, k) for j in (1, 2, 3) for k in range(1, 7)
    ]
    for r in rows:
        for late in [False, True]:
            yield (
                int(r["no"]) - 1,
                int(r["ch"]),
                F(r["h_cm"]) / 100,
                F(r["z_cm"]) / 100,
                late,
                F(r["late" if late else "early"]) * SAMPLE,
            )


def verify(rows, parameters):
    c, v, z0, s, R, b, Z, *emissions = parameters
    assert 0 <= v < c and 1450 <= c <= 1550 and 30 <= R <= 5000 and 1 <= Z <= 3000
    assert emissions[0] < emissions[1] < emissions[2]
    assert 30**2 <= R * R + 4 * z0 * Z <= 5000**2
    C2 = 1 - s * s
    assert C2 > 0
    # Xp and Xq are x coordinates times sqrt(1-s^2).
    Xp = b - s * (Z - z0)
    Xq = Xp - 2 * s * Z
    yp2 = R * R - (Z - z0) ** 2 - Xp**2 / C2
    yq2 = R * R + 4 * z0 * Z - (Z - z0) ** 2 - Xq**2 / C2
    assert min(yp2, yq2) > 0 and (Xq - Xp) ** 2 / C2 >= 10**2

    # The two quadratic polynomials in the receiver coordinate a have
    # exactly the same constant term, linear term and unit leading term.
    def coefficients(X, y2, z):
        return X * X / C2 + y2 + (z - z0) ** 2, -2 * (X + s * (z - z0)), F(1)

    direct = coefficients(Xp, yp2, Z)
    image = coefficients(Xp, yp2, -Z)
    other = coefficients(Xq, yq2, Z)
    assert direct == (R * R, -2 * b, 1)
    assert image == other == (R * R + 4 * z0 * Z, -2 * b + 4 * Z * s, 1)

    def test(err):
        depth = F(0)
        for i, k, h, z, late, t in rows:
            poly = image if late else direct
            E = emissions[i]
            if t - err <= E:
                return False, None
            for sign in [-1, 1]:
                r = t + sign * err
                a = h - v * (r - T0)
                offset = abs(z0 + a * s - z)
                if z0 + a * s <= 0 or offset > 2:
                    return False, None
                depth = max(depth, offset)
                lhs = c * c * (r - E) ** 2
                rhs = poly[0] + a * (poly[1] + a)
                if (lhs - rhs) * sign < 0:
                    return False, None
        return True, depth

    # c(t-E) - range(t) increases at least c-v > 0. Opposite
    # signs at these rational endpoints isolate a unique arrival.
    ok, depth = test(LIMIT)
    if not ok:
        raise ValueError("The 100 microsecond test failed")
    low, high = 0, 100000  # ns, upper endpoint rounded out
    while high - low > 1:
        mid = (low + high) // 2
        if test(F(mid, 10**9))[0]:
            high = mid
        else:
            low = mid
    assert test(F(high, 10**9))[0]
    # The remaining displays are rounded floats, outside verification.
    co = math.sqrt(C2)
    dx = (Xq - Xp) / co
    dy = math.sqrt(yq2) - math.sqrt(yp2)
    out = {
        "c": int(c),
        "speed": int(v),
        "ticks": len(rows),
        "arrival_upper_ns": high,
        "depth_upper_um": math.ceil(depth * 10**6),
        "source_m": round(float(Z), 5),
        "range_at_origin_m": round(float(R), 4),
        "separation_m": round(math.hypot(dx, dy), 6),
    }
    return out


def run(folder):
    measurements = list(read(folder / "double.tsv"))
    assert len(measurements) == 36
    audits = [verify(measurements, q) for q in cases(HERE / "six-fit.tsv")]
    print("Exact inequalities at 100 us, 36 selected times in each case.")
    print(*audits[0].keys())
    for r in audits:
        print(*r.values())
    assert len(audits) == 7 and [r["arrival_upper_ns"] for r in audits] == [
        90124,
        63350,
        58478,
        56730,
        56851,
        56746,
        56720,
    ]
    rejected = list(cases(HERE / "six-first-failed.tsv"))
    assert len(rejected) == 4
    for _, _, z0, _, R, _, Z, *_ in rejected:
        assert R <= 5000 and R**2 + 4 * z0 * Z > 5000**2
    print("All four earlier trials fail the 5 km range cap on Q.")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
