"""Second count for shared_year.py. Imports nothing from here. Needs NumPy.

Reads both tables on its own, fits a regression with one column per panel, and shuffles with another seed.
Compares with the saved shared-year.txt and stops on a difference.
Tested: slopes, shared-year p, the three clustered intervals. Not tested: p with calendar years, p with panels chosen
again, the numbers of orders, the shares past the old 5% limit, and the old p and intervals.
Usage:
    python check_shared_year.py pacific_coda_data.csv DominicaCodas.csv shared-year.txt
"""
import csv
import re
import sys
from datetime import datetime

import numpy as np

DRAWS, RNG = 4999, np.random.default_rng(77)


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return float("nan")


def codas(path, group, kind, count, date, place=None):
    """(group, place, type, year, day, log length) of each kept coda"""
    kept, seen = [], {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        g, t, n = r[group].strip(), r[kind].strip(), number(r[count])
        if g.lower() in ("", "na", "#n/a") or t.lower() in ("", "na", "#n/a", "i") or t.lower().endswith("noise") or not n >= 3 or n % 1:
            continue
        text = r[date].strip()
        for form in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                day = datetime.strptime(text, form)
                break
            except ValueError:
                day = None
        gaps = np.array([number(r[f"ICI{i}"]) for i in range(1, int(n))])
        if day is None or not np.all(np.isfinite(gaps) & (gaps >= 0.015)):
            continue
        if place:  # only the Pacific table was cleared of doubled rows
            before = seen.setdefault((day, g, n), [])
            if any(np.abs(gaps - b).max() <= 0.002 for b in before):
                continue
            before.append(gaps)
        kept.append((g, r[place].strip() if place else "", t, day.year, day, np.log(gaps.sum())))
    return kept


def table(rows, key, least, mid):
    """Panel, group, year and value of each panel-year that qualifies"""
    days = {}
    for r in rows:
        days.setdefault((key(r), r[0], r[3]), {}).setdefault(r[4], []).append(r[5])
    years = {}
    for (k, g, y), d in days.items():
        years.setdefault((k, g), []).append((y, mid([mid(v) for v in d.values()])))
    out = [(i, g, y, v) for i, ((_, g), pts) in enumerate(p for p in years.items() if len(p[1]) >= 3 and max(p[1])[0] - min(p[1])[0] >= least) for y, v in pts]
    p, g, y, v = zip(*out)
    return np.array(p), np.unique(g, return_inverse=True)[1], np.array(y), np.array(v)


def t95(df):
    """95% point of Student t: the angle a = atan(t / sqrt(df)) has density cos(a)^(df-1)"""
    a = np.linspace(0, np.pi / 2, 400001)
    f = np.cos(a) ** (df - 1)
    area = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2)])
    return np.sqrt(df) * np.tan(np.interp(0.95 * area[-1], area, a))


def fit(p, x, v, cluster, lost):
    """Slope and clustered interval from the full regression"""
    X = np.column_stack([x] + [p == i for i in np.unique(p)]).astype(float)
    bread = np.linalg.inv(X.T @ X)
    b = bread @ X.T @ v
    left = v - X @ b
    names = np.unique(cluster)
    S = np.array([X[cluster == c].T @ left[cluster == c] for c in names])
    c, (n, k) = len(names), X.shape
    error = np.sqrt((bread @ S.T @ S @ bread)[0, 0] * c / (c - 1))
    half = t95(c - lost) * error * np.sqrt((n - 1) / (n - k))
    return b[0], b[0] - half, b[0] + half, b[0] - 1.96 * error, b[0] + 1.96 * error


def share(p, g, y, v, real):
    """p with one order of years per group"""
    size = np.bincount(p)
    v = v - (np.bincount(p, v) / size)[p]
    hits = 0
    for _ in range(DRAWS):
        x = np.empty(len(y))
        for one in np.unique(g):
            own = np.unique(y[g == one])
            x[g == one] = RNG.permutation(own)[np.searchsorted(own, y[g == one])] / 10
        x -= (np.bincount(p, x) / size)[p]
        hits += abs(x @ v / (x @ x)) >= abs(real) - 1e-9
    return (hits + 1) / (DRAWS + 1)


def near(a, b, what, by=0.0051):
    assert abs(a - b) <= by, f"{what}: {a} here, {b} saved"


pacific = codas(sys.argv[1], "clan_name", "coda_type", "nclicks", "date", "loc")
dominica = codas(sys.argv[2], "Unit", "CodaType", "nClicks", "Date")
assert (len(pacific), len(dominica)) == (21686, 8106)
saved = {part.split("\n")[0]: part for part in open(sys.argv[3], encoding="utf-8").read().strip().split("\n\n")}
late, gal = [r for r in pacific if r[3] >= 2000], [r for r in pacific if r[1] == "GAL"]
placed, five = (lambda rows: [r for r in rows if r[1]]), [r for r in dominica if r[2] == "1+1+3"]
mean, middle = np.mean, np.median
ROWS = {
    "Pacific clan": (pacific, lambda r: r[0], 5),
    "Pacific clan, type": (pacific, lambda r: (r[0], r[2]), 5),
    "Pacific clan, place (GAL only)": (placed(pacific), lambda r: r[:2], 5),
    "Pacific clan, place, type (GAL only)": (placed(pacific), lambda r: r[:3], 5),
    "Pacific GAL rows without place: clan, type": (gal, lambda r: (r[0], r[2]), 5),
    "Pacific from 2000: clan, type": (late, lambda r: (r[0], r[2]), 5),
    "Pacific from 2000: clan, place, type": (placed(late), lambda r: r[:3], 5),
    "Dominica 1+1+3 pooled": ([("all",) + r[1:] for r in five], lambda r: r[0], 4),
    "Dominica unit, 1+1+3": (five, lambda r: r[0], 4),
    "Dominica unit, type": (dominica, lambda r: (r[0], r[2]), 4),
}
assert set(ROWS) == set(saved)
for name, (rows, key, least) in ROWS.items():
    text = saved[name]
    for word, mid in (("means", mean), ("medians", middle)):
        p, g, y, v = table(rows, key, least, mid)
        got = fit(p, y / 10 - 200, v, g * 10000 + y, len(np.unique(g)) + 1)
        line = re.search(rf"{word} +(\S+)% per decade .*shared years (\S+)", text)
        near(100 * np.expm1(got[0]), float(line[1]), name + " slope")
        chance, there = share(p, g, y, v, got[0]), float(line[2])
        near(chance, there, name + " p", 5 * (2 * max(there * (1 - there), 1e-3) / DRAWS) ** 0.5)
        if word == "means":
            year = fit(p, y / 10 - 200, v, y, 2)
            for label, a, b in (("\\| by group-year", *got[1:3]), ("narrower form by group-year:", *got[3:]), ("by calendar year", *year[1:3])):
                line = re.search(rf"{label} (\S+) to (\S+) \(", text)
                near(100 * np.expm1(a), float(line[1]), name + " " + label)
                near(100 * np.expm1(b), float(line[2]), name + " " + label)
        print(f"{name}, {word}: {100 * np.expm1(got[0]):+.2f}, shared-year p {chance:.4f} here, {there:.4f} saved")
print("CHECK PASS: slopes and intervals agree to .01, p values within the noise of two sets of shuffles")
