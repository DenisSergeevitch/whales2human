"""T-4953. Apply the T-4890 coefficient to the measured Blake angles and timing."""

import csv
import sys
from fractions import Fraction as F
from functools import cache
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import load_picks, separation, sine, cosine
from summary import fraction_text as down, up

HERE = Path(__file__).resolve().parent

M = F(29, 31)
PRIMARY = ("B24", "B48", "P")
# Order here is station 384, then station 705. Gaps are signed (B-A) in samples
# from two-clocks/angles.csv. Cross-checked against the four raw files.
GAPS = {9: {384: 3696, 705: 108}, 18: {384: 82, 705: 3221}}
DAY = {9: "2019-10-31", 18: "2019-11-01"}
SITES = tuple(GAPS[9])
NEAR = {i: min(g, key=g.get) for i, g in GAPS.items()}  # shorter gap, not nearer source


def margin(length, ticks, late=25):
    # Positive part of a *length* may be used thanks to the triangle inequality.
    assert isinstance(length, (int, F)) and isinstance(ticks, int)
    return (1000 * max(length, 0) - 20000 - 1450 * (F(ticks, 16) + 4 + late)) / 1470


@cache
def projection(height, elev=5000):
    # Rays in a spherical cap. The signed azimuth cannot turn through 90 deg.
    hi = height + 2
    assert 0 < hi <= 30001 and hi + elev < 90000
    a, b = 0, 20000
    right = sine(elev).hi
    c = cosine(hi).lo
    while b - a > 1:
        z = (a + b) // 2
        if sine(z).lo * c >= right:
            b = z
        else:
            a = z
    assert sine(b).lo * c >= right
    return b


def halfwidth(r, mode):
    if mode == "parent":
        assert r.height < 30000 and sine(6000).lo * cosine(30000).lo > sine(5000).hi
        return 6000
    if mode == "project":
        return projection(r.height)
    if mode == "simple":
        if r.height + 2 <= 11000:
            assert sine(5100).lo * cosine(11000).lo >= sine(5000).hi
            return 5100
        return halfwidth(r, "parent")
    if mode == "wide":
        assert r.height < 30000 and sine(12000).lo * cosine(30000).lo > sine(10000).hi
        return 12000
    raise ValueError(mode)


def endpoint(p, err):
    return max(0, p - 1 - err), min(180000, p + 2 + err)


def factors(a, b, c, mode, line=10000, base=250):
    """a,b at a receiver, c = b at the other. m scaled by the slower speed."""
    wa, wb, wc = (halfwidth(v, mode) for v in (a, b, c))
    lo, hi = endpoint(b.beta, line + wb)
    lo2, hi2 = endpoint(c.beta, line + wc)
    assert lo + lo2 < 180000
    den = min(90000, 180000 - lo - lo2, hi + hi2)
    assert den > 0
    R = F(base) * sine(min(lo2, 180000 - hi2)).lo / sine(den).hi
    phi = max(0, separation(a, b) - 1 - wa - wb)

    # Same even millidegree rounding and 1 ppb enclosure as T-4535, with
    # signs directed away from an exclusion.
    def ppb(x):
        return F((x * 10**9) // 1, 10**9)

    if mode == "parent":
        numer = ppb(sine(min(lo2, 180000 - hi2)).lo)
        denom = -ppb(-sine(den).hi)
        R = F(base) * numer / denom
    h = 10000 if mode == "wide" else 5000
    sa, sb = cosine(a.height + 2 + h).lo, cosine(b.height + 2 + h).lo
    k = 2 * sine(phi // 2).lo ** 2
    if mode == "parent":
        sa, sb = ppb(sa), ppb(sb)
        k = 2 * ppb(sine(phi // 2).lo) ** 2
    H = M**3 * k * sa
    old = min(1, H) - (1 - M) / (M * sb)
    return R, H, old, phi


def primary(picks, i, tag, mode, line=10000, base=250):
    choice = {(d, r): picks[i, d, r][tag] for d in SITES for r in "AB"}
    dt = {d: GAPS[i][d] + choice[d, "B"].shift - choice[d, "A"].shift for d in SITES}
    assert min(dt.values()) > 64
    out = []
    for a, b, sign in [("A", "B", 1), ("B", "A", -1)]:
        for d in SITES:
            g = sign * dt[d]
            r, H, old, phi = factors(
                choice[d, a], choice[d, b], choice[1089 - d, b], mode, line, base
            )
            lower = margin(r * H, g)
            out.append(
                dict(
                    case=i,
                    day=DAY[i],
                    tag=tag,
                    method=mode,
                    way=a + b,
                    receiver=d,
                    ticks=g,
                    R_m=r,
                    H=H,
                    phi_mdeg=phi,
                    term_m=r * H,
                    legacy_D0=margin(r * old, g, 0),
                    legacy_D25=margin(r * old, g),
                    D25=lower,
                    critical_D=25 + (lower - 15) * F(147, 145),
                    base_required_m=max(
                        F(0), F(base) * (42050 + 1450 * (29 + F(g, 16))) / (1000 * r * H)
                    )
                    if H > 0
                    else None,
                )
            )
    return out


def best(rows, field="D25"):
    return {
        w: max((r for r in rows if r["way"] == w), key=lambda q: q[field]) for w in ("AB", "BA")
    }


def scan(picks, i, mode, line=10000, base=250):
    return [(s, primary(picks, i, s, mode, line, base)) for s in PRIMARY]


def lower(rows, field="D25"):
    return min(r[field] for tag, data in rows for r in best(data, field).values())


def long_gap(i, full=True):
    return margin(F(0), -max(GAPS[i].values()) + (64 if full else 0))


def three_rays(picks, i, mode, kind="all", line=10000, base=250, shifts=True):
    """All triples of admissible directions. No elevation needed at the long-gap station.
    For an observed angle larger than 11 deg we use the original 6 deg azimuth
    allowance. The fourth ray isn't needed. Work with only the minimum far angle.
    """
    d = NEAR[i]

    def options(st, r):
        for key, y in picks[i, st, r].items():
            if kind == "primary" and key not in PRIMARY:
                continue
            if key.startswith("alt-") and kind != "rival":
                continue
            yield y

    short = GAPS[i][d] + (64 if shifts else 0)
    records = []
    for a, b, c in product(options(d, "A"), options(d, "B"), options(1089 - d, "B")):
        wa, wb, wc = (halfwidth(v, mode) for v in (a, b, c))
        amin = b.beta - 1 - wb - line
        gmin = c.beta - 1 - wc - line
        assert amin > 90000 and gmin > 0 and amin + gmin < 180000
        R = F(base) * sine(gmin).lo / sine(amin + gmin).hi
        height = a.height + 2 + (10000 if mode == "wide" else 5000)
        phi = separation(a, b) - 1 - wa - wb
        assert 0 < phi < 180000
        H = M**3 * cosine(height).lo * (1 - cosine(phi).hi)
        records.append((margin(R * H, short), a.key, b.key, c.key, amin, gmin, phi, height, R, H))
    return len(records), min(records), long_gap(i, shifts)


def all_bounds(picks):
    rows = []
    for i in GAPS:
        for mode in ("parent", "simple", "project"):
            cases = scan(picks, i, mode)
            for name, ls in cases:
                rows.extend(ls)
                win = best(ls)
                print(
                    i,
                    mode,
                    name,
                    "AB BA",
                    *(f"{down(v['D25'], 6)}@{v['receiver']}" for v in win.values()),
                )
            print("  minimum", down(lower(cases), 6), "Dcrit", down(lower(cases, "critical_D"), 6))
            if mode == "parent":
                v0, v25 = lower(cases, "legacy_D0"), lower(cases, "legacy_D25")
                print("  legacy 0/25", down(v0, 6), down(v25, 6))
        for mode in ("parent", "simple", "project"):
            for kind in ("primary", "all", "rival"):
                n, result, reverse = three_rays(picks, i, mode, kind)
                print(
                    i,
                    "enlarged",
                    mode,
                    kind,
                    n,
                    down(result[0], 6),
                    down(reverse, 6),
                    "extremes",
                    *result[1:4],
                )
    return rows


def export(rows, f):
    with f.open("x", newline="") as file:
        wr = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        wr.writeheader()
        for row in rows:
            wr.writerow(
                {
                    k: (up(v, 9) if k == "base_required_m" else down(v, 9))
                    if isinstance(v, F)
                    else v
                    for k, v in row.items()
                }
            )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "lags.csv"
    readings = load_picks(path)
    results = all_bounds(readings)
    if len(sys.argv) > 2:
        export(results, Path(sys.argv[2]))
