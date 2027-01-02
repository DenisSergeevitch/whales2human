"""Years shuffled once per clan or unit, for the ten rows of T-1854. See shared-year-plan.md.

Standard library only (Python 3.11+). Rows and slopes come from score.py.
Panels are built again here, and their number and slope are checked against score.analyze_panels.
Usage:
    python3 -I experiments/tempo-decades-confounds/shared_year.py \
        "$D/S02/pacific_coda_data.csv" "$D/S01/DominicaCodas.csv"
"""
import itertools
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

DRAWS = 4999


def panel_years(rows, key, median):
    """{panel: [(year, value)]}: codas to dates to years, as in score.analyze_panels, before its filter."""
    mid = statistics.median if median else lambda v: sum(v) / len(v)
    days, years, out = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows:
        if key(r) is not None:
            days[key(r), r["year"], r["date"]].append(r["ln_dur"])
    for (k, y, _), v in days.items():
        years[k, y].append(mid(v))
    for (k, y), v in sorted(years.items()):
        out[k].append((y, mid(v)))
    return {k: v for k, v in sorted(out.items()) if len(v) >= 3}


def spans(years, least):
    return max(years) - min(years) >= least


def slope(panels, new=None, least=None):
    """Within-panel slope per decade. new(panel) gives the map from real to shuffled years."""
    if new:
        panels = {k: [(new(k)[y], v) for y, v in pts] for k, pts in panels.items()}
    if least:
        panels = {k: v for k, v in panels.items() if spans([y for y, _ in v], least)}
    return score.fe_decade_slope(panels)


def shared(panels, group, least=None):
    """Slopes with one order of years per group: all orders if few, else DRAWS. Also the number of orders per group."""
    years = defaultdict(set)
    for k, pts in panels.items():
        years[group(k)] |= {y for y, _ in pts}
    years = {g: sorted(v) for g, v in sorted(years.items())}
    orders = {g: math.factorial(len(v)) for g, v in years.items()}
    exact = math.prod(orders.values()) <= DRAWS
    rng = random.Random(score.SEED)
    if exact:
        sets = itertools.product(*(itertools.permutations(v) for v in years.values()))
    else:
        sets = ([rng.sample(v, len(v)) for v in years.values()] for _ in range(DRAWS))
    out = []
    for one in sets:
        maps = {g: dict(zip(v, o)) for (g, v), o in zip(years.items(), one)}
        out.append(slope(panels, lambda k: maps[group(k)], least))
    return out, exact, orders


def apart(panels):
    """Slopes with the old shuffle, one order per panel."""
    rng, out = random.Random(score.SEED), []
    for _ in range(DRAWS):
        maps = {k: dict(zip(ys, rng.sample(ys, len(ys)))) for k, pts in panels.items() for ys in [[y for y, _ in pts]]}
        out.append(slope(panels, maps.get))
    return out


def p_value(real, fake, exact):
    hits = sum(abs(f) >= abs(real) - 1e-12 for f in fake)
    return hits / len(fake) if exact else (hits + 1) / (len(fake) + 1)


def t95(df):
    """Two-sided 95% point of Student t, by Simpson's rule and halving."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)

    def inside(t, n=2000):
        h = t / n
        f = [(1 + (i * h) ** 2 / df) ** (-(df + 1) / 2) for i in range(n + 1)]
        return 2 * c * h / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))

    lo, hi = 0.0, 20.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if inside(m) < 0.95 else (lo, m)
    return lo


def interval(panels, cluster, lost, narrow=False):
    """95% interval in % per decade, clustered. lost: degrees of freedom to take off the number of clusters.
    narrow (added after the first run): 1.96 for t and no allowance for the number of panels."""
    b, sums, sxx, n = slope(panels), defaultdict(float), 0.0, 0
    for k, pts in panels.items():
        mx, my = sum(y for y, _ in pts) / len(pts) / 10, sum(v for _, v in pts) / len(pts)
        for y, v in pts:
            dx = y / 10 - mx
            sums[cluster(k, y)] += dx * (v - my - b * dx)
            sxx += dx * dx
            n += 1
    c = len(sums)
    if c - lost < 1:
        return "none"
    fix = c / (c - 1) * (1 if narrow else (n - 1) / (n - len(panels) - 1))
    half = (1.96 if narrow else t95(c - lost)) * math.sqrt(fix * sum(s * s for s in sums.values())) / sxx
    return f"{pct(b - half):+.2f} to {pct(b + half):+.2f} ({c} clusters)"


def pct(b):
    return 100 * (math.exp(b) - 1)


def main():
    s02, s01 = score.load_s02(Path(sys.argv[1])), score.load_s01_codas(Path(sys.argv[2]))
    late = [r for r in s02 if r["year"] >= 2000]
    first, whole = (lambda k: k[0]), (lambda k: k)
    place = lambda r: (r["clan"], r["loc"], r["ctype"]) if r["loc"] else None  # noqa: E731
    kind = lambda r: (r["clan"], r["ctype"])  # noqa: E731
    even = lambda r: r["ctype"] == "1+1+3"  # noqa: E731
    for name, rows, key, group, least in (
        ("Pacific clan", s02, lambda r: r["clan"], whole, 5),
        ("Pacific clan, type", s02, kind, first, 5),
        ("Pacific clan, place (GAL only)", s02, lambda r: (r["clan"], r["loc"]) if r["loc"] else None, first, 5),
        ("Pacific clan, place, type (GAL only)", s02, place, first, 5),
        ("Pacific GAL rows without place: clan, type", s02, lambda r: kind(r) if r["loc"] == "GAL" else None, first, 5),
        ("Pacific from 2000: clan, type", late, kind, first, 5),
        ("Pacific from 2000: clan, place, type", late, place, first, 5),
        ("Dominica 1+1+3 pooled", s01, lambda r: "all" if even(r) else None, whole, 4),
        ("Dominica unit, 1+1+3", s01, lambda r: r["unit"] if even(r) else None, whole, 4),
        ("Dominica unit, type", s01, lambda r: (r["unit"], r["ctype"]), first, 4),
    ):
        old = {m: score.analyze_panels(rows, key, lambda r: "", 3, least, m) for m in (False, True)}
        print(f"\n{name}")
        for median in (False, True):
            loose = panel_years(rows, key, median)
            panels = {k: v for k, v in loose.items() if spans([y for y, _ in v], least)}
            b = slope(panels)
            assert abs(pct(b) - old[median]["pct_per_decade"]) < 1e-9 and len(panels) == old[median]["panels"]
            fake, exact, orders = shared(panels, group)
            again, exact2, _ = shared(loose, group, least)
            year, exact3, _ = shared(panels, lambda k: "")
            word = "medians" if median else "means"
            print(f"  {word:8} {pct(b):+.2f}% per decade | p old {old[median]['p_perm']:.3f}, shared years {p_value(b, fake, exact):.4f}"
                  f"{' (all orders)' if exact else ''} | panels chosen again {p_value(b, again, exact2):.4f}, calendar years {p_value(b, year, exact3):.4f}")
            if not median:
                groups = len(orders)
                lo, hi = old[False]["ci_95"]
                limit = sorted(abs(f) for f in apart(panels))[math.ceil(0.95 * DRAWS) - 1]
                print(f"  interval old {lo:+.2f} to {hi:+.2f} | by group-year {interval(panels, lambda k, y: (group(k), y), groups + 1)}"
                      f" | by calendar year {interval(panels, lambda k, y: y, 2)}")
                print(f"  added after the first run, narrower form by group-year: {interval(panels, lambda k, y: (group(k), y), groups + 1, True)}")
                print(f"  past the old 5% limit without any trend: {100 * sum(abs(f) > limit for f in fake) / len(fake):.1f}% of shared-year orders")
                print(f"  panels {len(panels)}, orders {math.prod(orders.values()):.3g}: " + ", ".join(f"{g if isinstance(g, str) else g[0]} {n:,}" for g, n in orders.items()))


if __name__ == "__main__":
    main()
