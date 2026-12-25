"""What is left of "faster in company" when the change that the method makes by itself is taken away? See plan.md.

    python3 score.py COAST GULF [COAST-LINK GULF-LINK]        tables of coast.py and gulf.py, the last two with a planted link

Slopes as in ../crowd.py: percent of the interval for each doubling of the whales heard, within a recorder. The same days are drawn for the published and the planted whales."""
import csv
import gzip
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import even  # noqa: E402

EVEN, PLACES, REPS = 0.10, ("anywhere", "beside", "on top"), 4000


def table(path, coast):
    """columns of the planted whales. Day and recorder as the published tables call them"""
    R = list(csv.DictReader(gzip.open(path, "rt")))
    num = lambda k: np.array([float(r[k] or "nan") for r in R])
    d = {k: num(k) for k in ("others", "others_even", "even", "planted", "heard", "unevenness")}
    d["place"] = np.array([r["place"] for r in R])
    if coast:
        day = {(r["recorder"], r["recording"]): r["recorder"] + r["day"] for r in csv.DictReader(gzip.open(HERE.parent / "atlantic.csv.gz", "rt"))}
        d["unit"], d["day"] = np.array([r["recorder"] for r in R]), np.array([day[r["recorder"], r["recording"]] for r in R])
    else:
        d["unit"], d["day"] = np.array([r["site"] for r in R]), np.array([r["day"] for r in R])
    return d


def sums(y, n, unit, day, names):
    """per day the sums for a slope within a recorder"""
    x, u = np.log2(1 + n), np.unique(unit, return_inverse=True)[1]
    c = np.bincount(u)
    x, y = x - (np.bincount(u, x) / c)[u], y - (np.bincount(u, y) / c)[u]
    d = np.searchsorted(names, day)
    return np.array([np.bincount(d, v, len(names)) for v in (np.ones(len(y)), x, y, x * x, x * y)])


def fit(s):
    return 100 * np.expm1((s[4] - s[1] * s[2] / s[0]) / (s[3] - s[1] ** 2 / s[0]))


def text(v, b):
    return f"{v:+.1f}% ({np.nanpercentile(b, 2.5):+.1f} to {np.nanpercentile(b, 97.5):+.1f})"


def one(name, real, d, link=None):
    y, n, unit, day = real
    names = np.unique(np.r_[day, d["day"]])
    rng = np.random.default_rng(0)
    m = len(names)
    D = np.array([np.bincount(rng.integers(m, size=m), minlength=m) for _ in range(REPS)], float)
    A = sums(y, n, unit, day, names)
    a, ab = fit(A.sum(1)), fit(A @ D.T)
    print(f"\n{name}\n   published, only even tracks       {text(a, ab)}, {len(y)} whales, {len(np.unique(day))} days")
    ok = np.isfinite(d["heard"]) & (d["unevenness"] < EVEN)
    left = {}
    for p in PLACES:
        k = (d["place"] == p) & (d["even"] == 1) & ok
        B = sums(np.log(d["heard"][k]), d["others_even"][k], d["unit"][k], d["day"][k], names)
        b, bb = fit(B.sum(1)), fit(B @ D.T)
        e = sums(np.log(d["heard"][k] / d["planted"][k]), d["others_even"][k], d["unit"][k], d["day"][k], names)
        left[p] = a - b, np.nanpercentile(ab - bb, [2.5, 97.5])
        print(f"   {p:9s} the method alone makes {text(b, bb)}, of this by a wrong interval {text(fit(e.sum(1)), fit(e @ D.T))}. LEFT {text(a - b, ab - bb)}, {k.sum()} planted whales")
        if link is not None:
            q = (link["place"] == p) & (link["even"] == 1) & np.isfinite(link["heard"]) & (link["unevenness"] < EVEN)
            C = sums(np.log(link["heard"][q]), link["others_even"][q], link["unit"][q], link["day"][q], names)
            print(f"             with a planted link the method finds {fit(C.sum(1)):+.1f}%, less its own {fit(C.sum(1)) - b:+.1f}%")
    below = {p: v[1][1] < 0 for p, v in left.items()}
    print("   ->", "STANDS" if below["anywhere"] and below["beside"] else "NOT SHOWN" if not below["anywhere"] else "DEPENDS ON WHERE THE WHALES ARE")
    print("   by others in company 0, 1, 2, 3 to 4, 5 to 8, 9 or more")
    c = np.digitize(d["others"], [1, 2, 3, 5, 9])
    show = lambda v, k: " ".join(f"{100 * np.mean(v[k & (c == q)]):4.0f}%" if (k & (c == q)).any() else "    -" for q in range(6))
    for p in PLACES:
        k = d["place"] == p
        h = k & np.isfinite(d["heard"])
        print(f"      {p:9s} heard {show(np.isfinite(d['heard']), k)}   interval wrong by 5% or more {show(abs(np.log(d['heard'] / d['planted'])) > 0.05, h)}   not even {show(~(d['unevenness'] < EVEN), h)}")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    link = [table(q, i == 0) for i, q in enumerate(sys.argv[3:5])] or [None, None]
    y, n, unit, day, _, _ = even.atlantic()["Off Virginia to Florida"]
    one("Off Virginia to Florida", (y, n, unit, day), table(sys.argv[1], True), link[0])
    G, _, y, n, once, apart, unit, day = even.gulf()
    sites = np.array(even.NEW)
    one("Gulf of Mexico, new hours", (y, n, sites[unit.astype(int)], G.names[day.astype(int)]), table(sys.argv[2], False), link[1])
