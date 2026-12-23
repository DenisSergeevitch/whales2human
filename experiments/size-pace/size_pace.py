"""Within a Dominica unit and date, do whales with longer pulse intervals click more slowly?

python size_pace.py IPI_dataset.xlsx              counts and power; prints nothing about the real relation
python size_pace.py IPI_dataset.xlsx --rehearse   the scoring path with pace dealt out at random
python size_pace.py IPI_dataset.xlsx --score      the frozen score; run once, after the plan is public
Needs numpy and openpyxl. Every comparison with a limit is made in whole numbers: times in microseconds,
pulse estimates in 0.01 ms, the size of a click in 0.005 ms, the size of a train in 0.0025 ms.
"""
import argparse, collections, hashlib, itertools
import numpy as np
import openpyxl

SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"
ADULT, SMALL = 2.7, 0.10
FLIPS = {n: np.array(list(itertools.product((1, -1), repeat=n))) for n in range(1, 8)}


def number(v):
    """A number, also when the sheet holds it as text; otherwise None."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if np.isfinite(v) else None


def whole(v, per):
    """v in units of 1/per, a half goes up. Halves are common: recorder times fall on them, and 802 first-click estimates."""
    return int(np.floor(v * per + 0.5 + 1e-5))


def load(path):
    """Clicks by (unit, date, 'sys' or '1st', recording), by time; equal times stay in the order of the sheet."""
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == SHA, "another workbook"
    out = collections.defaultdict(list)
    for sheet in openpyxl.load_workbook(path, read_only=True):
        for r in list(sheet.iter_rows(values_only=True))[1:]:
            if (t := number(r[4])) is not None:
                est = [whole(v, 100) for v in map(number, r[5:8]) if v is not None]
                out[sheet.title, str(r[2])[:10], str(r[1]).strip()[:3], str(r[3]).strip()].append((whole(t, 1e6), est))
    return {k: sorted(v, key=lambda c: c[0]) for k, v in sorted(out.items())}


def click_size(est):
    """Middle of the two closest estimates, in 0.005 ms; None if over 0.10 ms apart or outside 1.8 to 5 ms."""
    e = sorted(est)
    if len(e) < 2:
        return None
    if len(e) == 3 and e[1] - e[0] == e[2] - e[1]:
        near, twice = e[1] - e[0], 2 * e[1]                 # two pairs equally close: the estimate they share
    else:
        near, twice = min((b - a, a + b) for a, b in zip(e, e[1:]))
    return twice if near <= 10 and 360 <= twice <= 1000 else None


def steady(t):
    """Stretches of 10+ clicks: gaps of 0.3 to 2 s, the longer of two neighbours at most 1.25 times the shorter.

    A gap that breaks the run opens the next one, so each gap is used once and the click between them twice."""
    g, i = [b - a for a, b in zip(t, t[1:])], 0
    fits = [300_000 <= x <= 2_000_000 for x in g]
    while i < len(g):
        j = i
        if fits[i]:
            while j + 1 < len(g) and fits[j + 1] and 4 * max(g[j], g[j + 1]) <= 5 * min(g[j], g[j + 1]):
                j += 1
            if j - i + 2 >= 10:
                yield i, j + 2
        i = j + 1


def train_size(sizes):
    """Median click size, in 0.0025 ms; None under 8 sized clicks or if fewer than 70% lie within 0.15 ms of it."""
    s = sorted(2 * v for v in sizes if v is not None)
    if len(s) < 8:
        return None
    m = (s[(len(s) - 1) // 2] + s[len(s) // 2]) // 2        # exact: every s is even
    return m if 10 * sum(abs(v - m) <= 60 for v in s) >= 7 * len(s) else None


def trains(clicks, kind):
    """(unit, date, recording, size, log pace, first click, clicks) for each train that sounds like one whale."""
    rows, seen = [], collections.Counter(k[3] for k in clicks if k[2] == kind)
    for (unit, date, k, rec), v in clicks.items():
        if k != kind or seen[rec] > 1:                      # a name under two dates or units of this sample
            continue
        v = [c for i, c in enumerate(v) if i == 0 or c[0] - v[i - 1][0] > 20_000]
        t, sizes = [c[0] for c in v], [click_size(c[1]) for c in v]
        for a, b in steady(t):
            if (m := train_size(sizes[a:b])) is not None:
                rows.append((unit, date, rec, m, float(np.log(np.median(np.diff(t[a:b])) / 1e6)), t[a], b - a))
    return rows


def design(rows, floor=None, inside=False):
    """Everything the slope needs besides pace: units, a matrix that turns the pace of all trains into unit sums
    of size x pace, the unit sums of size x size, and counts. Trains of one unit, date and size bin make a cell."""
    keep = [i for i, r in enumerate(rows) if floor is None or r[3] >= round(floor * 400)]
    cell = collections.defaultdict(list)
    for i in keep:
        u, d, rec, m = rows[i][:4]
        cell[(u, d, rec if inside else ""), (m + 20) // 40].append(i)          # nearest 0.1 ms, a half goes up
    group = collections.defaultdict(list)
    for g, b in cell:
        group[g].append(b)
    group = {g: b for g, b in group.items() if len(b) > 1}
    units = sorted({g[0] for g in group})
    M, xx = np.zeros((len(units), len(rows))), np.zeros(len(units))
    for g, bins in group.items():
        for b in bins:
            x = (b - sum(bins) / len(bins)) / 10
            M[units.index(g[0]), cell[g, b]] += x / len(bins) / len(cell[g, b])
            xx[units.index(g[0])] += x * x / len(bins)
    return units, M, xx, (len(keep), len(group), sum(map(len, group.values())))


def flips(s):
    """Exact one-sided p along the last axis: each unit's sum may as well have had the other sign."""
    s = np.atleast_2d(s)
    return (s @ FLIPS[s.shape[1]].T >= s.sum(1, keepdims=True) - 1e-12).mean(1)


def spread(rows):
    """Scatter of log pace within unit and date."""
    y = np.array([r[4] for r in rows])
    _, k = np.unique([r[0] + r[1] for r in rows], return_inverse=True)
    n = np.bincount(k)
    return np.sqrt(((y - (np.bincount(k, y) / n)[k]) ** 2).sum() / (len(y) - len(n)))


def reading(all_sizes, adult, xy, xy_adult):
    """Row of the reading table, 1 to 5, for each run."""
    up, big = flips(xy) <= 0.05, xy_adult.sum(1) / adult[2].sum() >= SMALL
    low = flips(SMALL * all_sizes[2] - xy) <= 0.05
    return np.select([up & big & (flips(xy_adult) <= 0.05), up, flips(-xy) <= 0.05, low], [1, 2, 3, 4], 5)


def power(rows, whales, own, blur, rng, n=10000):
    """Made-up pace on the real trains. `own` = share of the scatter that is each whale's own pace.

    blur 0: size is read without error. blur 0.12: a whale's reading wanders by 0.12 ms and the
    whales are drawn at random, so many trains sit far from their whale (harsh)."""
    A, B, sd = design(rows), design(rows, ADULT), spread(rows)
    x, unit = np.array([r[3] / 400 for r in rows]), np.array([r[0] for r in rows])
    print(f"  {whales} whales a unit, own pace {own:.1f}, size {'blurred' if blur else 'exact'}")
    for b in (0, 0.1, 0.25, 0.4):
        y = rng.normal(0, sd * (1 - own) ** 0.5, (n, len(x)))
        for u in np.unique(unit):
            g = np.flatnonzero(unit == u)
            if blur:
                mu = rng.choice(x[g], (n, whales))
                p = np.exp(-0.5 * ((x[g][None, :, None] - mu[:, None, :]) / blur) ** 2) + 1e-9
                j = ((p / p.sum(2, keepdims=True)).cumsum(2) > rng.random((n, len(g), 1))).argmax(2)
                true = np.take_along_axis(mu, j, 1)
            else:
                mu = np.quantile(x[g], (np.arange(whales) + 0.5) / whales)
                j, true = np.tile(abs(x[g][:, None] - mu).argmin(1), (n, 1)), x[g]
            y[:, g] += np.take_along_axis(rng.normal(0, sd * own ** 0.5, (n, whales)), j, 1) + b * true
        xy, xb = y @ A[1].T, y @ B[1].T
        row = np.bincount(reading(A, B, xy, xb), minlength=6)[1:] / n
        print(f"    slope {b:.2f}: p <= .05 in {(flips(xy) <= .05).mean():.3f}, from {ADULT} ms {(flips(xb) <= .05).mean():.3f}"
              f" | rows 1 to 5: " + " ".join(f"{v:.3f}" for v in row))


def score(D, pace):
    units, M, xx, _ = D
    xy = M @ np.asarray(pace)
    print(f"  slope {xy.sum() / xx.sum():+.3f} log gap per ms, one-sided p {flips(xy)[0]:.4f} (slower), "
          f"{flips(-xy)[0]:.4f} (faster), {flips(SMALL * xx - xy)[0]:.4f} (below +{SMALL:.2f})")
    print("  without", ", ".join(f"{u} {(xy.sum() - a) / (xx.sum() - b):+.3f}" for u, a, b in zip(units, xy, xx)))
    return xy


def main():
    a = argparse.ArgumentParser()
    a.add_argument("workbook")
    a.add_argument("--rehearse", action="store_true")
    a.add_argument("--score", action="store_true")
    a = a.parse_args()
    clicks, rng = load(a.workbook), np.random.default_rng(2026)
    for kind, name in (("sys", "systematic"), ("1st", "first clicks")):
        rows, sums = trains(clicks, kind), []
        pace = np.array([r[4] for r in rows])
        for label, floor, inside in (("within date", None, False), (f"within date, {ADULT} ms and up", ADULT, False),
                                     ("within recording", None, True)):
            D = design(rows, floor, inside)
            print(f"{name}, {label}: {D[3][0]} trains, {D[3][1]} groups with two sizes, {D[3][2]} cells in them, units {', '.join(D[0])}")
            if a.score or a.rehearse:
                sums.append((D, score(D, rng.permutation(pace) if a.rehearse else pace)))
        if kind == "sys" and sums:
            (A, xy), (B, xb) = sums[:2]
            print(f"  row {reading(A, B, xy[None], xb[None])[0]} of the reading table")
        elif kind == "sys":
            print(f"  scatter of log pace within a date {spread(rows):.3f}")
            for whales, own, blur in itertools.product((6, 10), (0.3, 0.7), (0, 0.12)):
                power(rows, whales, own, blur, rng)


if __name__ == "__main__":
    main()
