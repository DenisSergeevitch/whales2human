"""Do calls change from the start to the end of an encounter? See plan.md.

Usage: python3 -I experiments/session-trend/score.py S02.csv S782M.csv S01.csv --shuffled | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.stats

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]
SEAS = ["Pacific", "Mediterranean", "Dominica"]


def serial(v):
    """Order inside a day: 0012 and TON0012 are both 12. No Pacific day mixes prefixes."""
    return v.astype(str).str.extract(r"(\d+)$")[0].astype(float)


def read(paths):
    """Per day: sea, place, rank and residual of every usable call, with group codes."""
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b, c = (pd.read_csv(p, low_memory=False) for p in paths)
    a = a[a.date.str.len() == 10]
    b = b[b.codacontam == "clean"]
    parts = [pd.DataFrame(dict(sea="Pacific", place=a["loc"], day=a.date, clan=a.clan_name, kind=a.coda_type, n=a.nclicks, length=a.duration, number=serial(a.coda_number))),
             pd.DataFrame(dict(sea="Mediterranean", place=b["loc"], day=b.date, clan=b.dialectname, kind=b.codatype, n=b.nclicks, length=b.duration, number=b.codanum)),
             pd.DataFrame(dict(sea="Dominica", place="DOM", day=c.Date.str.replace("-", "/"), clan=c.Clan, kind=c.CodaType, n=c.nClicks, length=c.Duration, number=c.codaNUM2018))]
    d = pd.concat(parts, ignore_index=True).dropna(subset=["number"])
    d = d[(d.length > 0) & (d.n >= 2)].copy()
    d["clan"], d["kind"] = d.clan.fillna("none").astype(str), d.kind.astype(str)
    d["Count"] = np.log(d.n) - np.log(d.n).groupby([d.sea, d.clan]).transform("mean")
    day = [d.sea, d.place, d.day]
    d["rank"] = d.number.groupby(day).rank(method="first") - 1
    d["rank"] /= np.maximum(d["rank"].groupby(day).transform("max"), 1)
    out = {"Tempo": [], "Count": []}
    for (sea, place, _), g in d.groupby(["sea", "place", "day"]):
        t = g[g.n.between(3, 10) & ~g.kind.str.contains("NOISE")]
        t = t[t.groupby(["clan", "kind", "n"]).length.transform("size") >= 5]
        if len(t) >= 20:
            code = pd.factorize(t.clan + "|" + t.kind + "|" + t.n.astype(str))[0]
            out["Tempo"].append((sea, place, t["rank"].values, np.log(t.length.values), code))
        if len(g) >= 20:
            out["Count"].append((sea, place, g["rank"].values, g.Count.values, np.zeros(len(g), int)))
    return out


def slope(x, y, code):
    """Slope on rank with a constant for every group."""
    n = np.bincount(code)
    x = x - (np.bincount(code, x) / n)[code]
    y = y - (np.bincount(code, y) / n)[code]
    s = x @ x
    return x @ y / s if s > 0 else np.nan


def flip(v, rng, k=20000):
    fake = rng.choice([-1, 1], (k, len(v))) @ v
    return (1 + np.sum(np.abs(fake) >= abs(v.sum()) - 1e-15)) / (k + 1), (1 + np.sum(np.sign(v.sum()) * fake >= abs(v.sum()) - 1e-15)) / (k + 1)


def show(name, v, rng):
    half = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
    pct = [100 * (np.exp(z) - 1) for z in (v.mean(), v.mean() - half, v.mean() + half)]
    two, one = flip(v, rng)
    return f"{name:34} days {len(v):3}  first to last call {pct[0]:+.1f}% ({pct[1]:+.1f} to {pct[2]:+.1f})  p {two:.4f}  one-sided {one:.4f}  up on {np.sum(v > 0)}"


def shuffled(days):
    rng = np.random.default_rng(1)
    for k in days:
        use = [d for d in days[k] if d[0] == "Pacific"]
        line = []
        for size in (0, .02, .05, .10):
            hits = []
            for _ in range(300):
                v = []
                for _, _, x, y, code in use:
                    order = np.lexsort((rng.random(len(x)), code))
                    z = y.copy()
                    z[np.argsort(code, kind="stable")] = y[order]
                    v.append(slope(x, z + np.log(1 + size) * x, code))
                hits.append(flip(np.array(v), rng, 1000)[0] < .05)
            line.append(f"{100 * size:.0f}% found {np.mean(hits):.2f}")
        print(k, "Pacific days", len(use), "|", ", ".join(line), flush=True)


def real(days):
    rng = np.random.default_rng(2)
    for k in days:
        v = {s: np.array([slope(*d[2:]) for d in days[k] if d[0] == s]) for s in SEAS}
        v = {s: a[np.isfinite(a)] for s, a in v.items()}
        for s in SEAS:
            print(show(f"{k} {s}", v[s], rng))
        print(show(f"{k} Mediterranean + Dominica", np.concatenate([v[s] for s in SEAS[1:]]), rng))
        print(show(f"{k} all three", np.concatenate(list(v.values())), rng))
        places = [d[1] for d in days[k] if d[0] == "Pacific"]
        big = max(set(places), key=places.count)
        rest = np.array([slope(*d[2:]) for d in days[k] if d[0] == "Pacific" and d[1] != big])
        print(show(f"{k} Pacific without {big}", rest[np.isfinite(rest)], rng))
        turned = []
        for _ in range(500):
            u = [slope((x + rng.random()) % 1, y, c) for s, _, x, y, c in days[k] if s == "Pacific"]
            turned.append(np.nanmean(u))
        print(f"{k} Pacific against turned days: p {(1 + np.sum(np.abs(turned) >= abs(v['Pacific'].mean()))) / 501:.4f}")


if __name__ == "__main__":
    found = read(sys.argv[1:4])
    shuffled(found) if "--shuffled" in sys.argv else real(found)
