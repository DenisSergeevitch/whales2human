"""Do kinds of call that differ more in pace keep to different recordings in the Caribbean too? See plan-2.md.

Usage: python3 -I experiments/two-forms-apart/caribbean.py S28V.xlsx DominicaCodas.csv --counts | --planted | --score
Needs NumPy, pandas and openpyxl.
"""
import hashlib
import pathlib
import sys
from itertools import combinations

import numpy as np
import pandas as pd

SHA = ("0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
SHUFFLES, WORLDS = 10000, 200


def table(path_rec, path_type):
    """Calls with a recording (S28V) and a type of the authors (S01), joined by date, number of clicks and the first five gaps in ms."""
    for p, s in zip((path_rec, path_type), SHA):
        if hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() != s:
            sys.exit("Another file than the plan names: SHA-256 differs")
    v = pd.read_excel(path_rec, sheet_name="FULL")
    d = pd.read_csv(path_type, encoding="utf-8-sig")
    v["date"] = pd.to_datetime(dict(year=v.Year, month=v.Month, day=v.Day), errors="coerce")
    d["date"] = pd.to_datetime(d.Date.str.replace("-", "/"), format="%d/%m/%Y", errors="coerce")
    for t, n in ((v, "NumClicks"), (d, "nClicks")):
        g = [np.where(t[f"ICI{i}"].notna(), t[f"ICI{i}"].fillna(0) * 1000, 0).round().astype(int) for i in range(1, 6)]
        t["key"] = list(zip(t[n].astype(int), *g))
    d = d.drop_duplicates(["key", "date"])[["key", "date", "CodaType"]]
    m = v.merge(d, on=["key", "date"], how="inner")
    m = m[~m.CodaType.astype(str).str.contains("NOISE") & m.CodaType.notna() & m.TotalDur.gt(0) & m.NumClicks.ge(3)]
    m["pace"] = np.log(m.TotalDur / (m.NumClicks - 1))
    m["day"] = m.FVUnit.astype(str) + "|" + m.date.astype(str)
    m = m[m.groupby("CodaType").pace.transform("size") >= 30]
    return m[["day", "REC", "CodaType", "NumClicks", "pace"]].reset_index(drop=True)


def index(m):
    """For each pair of types the days that qualify: file numbers and which of the two each call is. As in apart.py."""
    kinds = sorted(m.CodaType.unique())
    code = m.CodaType.map({k: i for i, k in enumerate(kinds)}).values
    rec = pd.factorize(m.REC)[0]
    by_day = [np.flatnonzero(m.day.values == d) for d in sorted(m.day.unique())]
    return kinds, code, rec, by_day


def all_k(code, rec, by_day, kinds):
    """K = 1 - unlike pairs inside files / between files, days equal, for every pair of types with 5 days or more."""
    got = {}
    for idx in by_day:
        c, r = code[idx], rec[idx]
        t = np.zeros((r.max() + 1, len(kinds)))
        np.add.at(t, (r, c), 1)
        t = t[t.sum(1) > 0]
        here = np.flatnonzero(t.sum(0) >= 3)
        for x, y in combinations(here, 2):
            u = t[:, [x, y]]
            u = u[u.sum(1) >= 3]
            a, b = u.sum(0)
            if len(u) < 2 or min(a, b) == 0:
                continue
            n = u.sum(1)
            inside, pairs, every = (u[:, 0] * u[:, 1]).sum(), (n * (n - 1) / 2).sum(), (a + b) * (a + b - 1) / 2
            got.setdefault((x, y), []).append((inside / pairs, (a * b - inside) / (every - pairs)))
    return {p: (1 - sum(v[0] for v in d) / sum(v[1] for v in d), len(d)) for p, d in got.items() if len(d) >= 5}


def ranks(v):
    return pd.Series(v).rank().values


def corr(x, y, z=None):
    """Rank correlation, with z held fixed if given."""
    c = np.corrcoef([ranks(q) for q in (x, y) + (() if z is None else (z,))])
    return c[0, 1] if z is None else (c[0, 1] - c[0, 2] * c[1, 2]) / np.sqrt((1 - c[0, 2] ** 2) * (1 - c[1, 2] ** 2))


def test(k, pace, clicks, rng, shuffles, hold=False):
    """The paces of the types are dealt anew among the names, clicks along with them."""
    pairs = np.array(list(k))
    v = np.array([k[tuple(p)][0] for p in pairs])
    x, y = pairs.T

    def one(o):
        return corr(abs(pace[o][x] - pace[o][y]), v, abs(clicks[o][x] - clicks[o][y]) if hold else None)
    real = one(np.arange(len(pace)))
    null = np.array([one(rng.permutation(len(pace))) for _ in range(shuffles)])
    return real, (1 + (null >= real - 1e-12).sum()) / (shuffles + 1)


def main():
    m, rng, mode = table(*sys.argv[1:3]), np.random.default_rng(20261226), sys.argv[3]
    kinds, code, rec, by_day = index(m)
    pace = np.array([np.median(m.pace.values[code == i]) for i in range(len(kinds))])
    clicks = np.array([m.NumClicks.values[code == i][0] for i in range(len(kinds))])
    if mode == "--counts":
        k = all_k(code, rec, by_day, kinds)
        print(f"{len(m)} calls of {len(kinds)} types in {m.REC.nunique()} recordings on {len(by_day)} days of a family")
        print(f"{len(k)} pairs of types with 5 days or more; days of a pair {min(n for _, n in k.values())} to {max(n for _, n in k.values())}; types in them {len({i for p in k for i in p})}")
        return
    if mode == "--planted":
        z = (pace[code] - pace[code].mean()) / pace[code].std()
        for b in (0, .25, .5, 1, 2):
            r, hit, mid = [], 0, []
            for _ in range(WORLDS):
                new = code.copy()
                lean = rng.normal(size=rec.max() + 1)
                for idx in by_day:            # the calls of a day go to its places again: quick calls rather to quick files
                    who = np.argsort(b * z[idx] + rng.normal(size=len(idx)))
                    where = np.argsort(b * lean[rec[idx]] + rng.normal(size=len(idx)))
                    new[idx[where]] = code[idx[who]]
                k = all_k(new, rec, by_day, kinds)
                a, p = test(k, pace, clicks, rng, 200)
                r.append(a)
                hit += p < .05
                mid.append(np.median([x for x, _ in k.values()]))
            print(f"files lean to a pace by {b}: middle K {np.median(mid):+.2f}, link {np.median(r):+.2f} ({np.quantile(r, .025):+.2f} to {np.quantile(r, .975):+.2f}), held {hit / WORLDS:.2f}", flush=True)
        return
    k = all_k(code, rec, by_day, kinds)
    r, p = test(k, pace, clicks, rng, SHUFFLES)
    print(f"1. {len(k)} pairs, middle K {np.median([x for x, _ in k.values()]):+.2f}; link between difference in pace and K {r:+.2f}, p {p:.4f}: {'HOLDS' if p < .05 and r > 0 else 'DOES NOT HOLD'}")
    a, q = test(k, pace, clicks, rng, SHUFFLES, True)
    print(f"2. with the difference in number of clicks held fixed {a:+.2f}, p {q:.4f}")
    for (x, y), (v, n) in sorted(k.items(), key=lambda i: -i[1][0]):
        print(f"   {kinds[x]:6} and {kinds[y]:6} K {v:+.2f}  {n:2} days  pace {np.exp(abs(pace[x] - pace[y])):.2f} times")
    out = []
    for i in sorted({i for p in k for i in p}):
        w = {p: v for p, v in k.items() if i not in p}
        xy = np.array(list(w)).T
        out.append((corr(abs(pace[xy[0]] - pace[xy[1]]), [v[0] for v in w.values()]), kinds[i]))
    print("   without one type: " + ", ".join(f"{t} {c:+.2f}" for c, t in sorted(out)))


if __name__ == "__main__":
    main()
