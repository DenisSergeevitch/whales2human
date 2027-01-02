"""Click pace and way of the whales of ends.csv.gz, and what a surely different whale tells of them 1 to 45 minutes later. Third step of plan.md.

    python3 more.py table more.csv.gz NAME=tracks.pkl [...]      tracks as for ends.py: middle steady click interval, sideways speed
    python3 more.py count
    python3 more.py score

Pace: logarithm of the middle steady interval, as in ../moves-together/hour.py. Way: only its part across the line of sight can be heard, so two whales are compared by
the cosine of the angle between their bearings, as there (../adeon/heading.py)."""
import csv
import gzip
import io
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for x in ("moves-together", "adeon"):
    sys.path.append(str(HERE.parent / x))
import again as G  # noqa: E402

A = G.A
FAR = 3500.0                                 # heading.py gives no sideways speed beyond


def table(out, *sources):
    from heading import sideways
    from hour import pace
    text = "deployment,file,first,last,pace,sideways\n"
    n = 0
    for s in sources:
        name, path = s.split("=")
        d = pickle.load(open(path, "rb"))
        for k in sorted(d["files"]):
            for w in d["files"][k][0]:
                if A.E.hunting(w) is None:
                    continue
                q = G.ROWS[n]
                n += 1
                if (q["deployment"], q["first"], q["last"]) != (name, f"{w['t'].min():.0f}", f"{w['t'].max():.0f}") or q["file"] not in k:
                    sys.exit(f"row {n} is not the whale of ends.csv.gz")
                v = sideways(w, d["depth"], np.ceil(w["t"].max()) + 30)[:, 0]
                v = v[np.isfinite(v)]
                p = pace(w["t"])
                text += f"{name},{q['file']},{q['first']},{q['last']},{'' if np.isnan(p) else f'{p:.4f}'},{f'{v.mean():.3f}' if len(v) >= 2 else ''}\n"
    if n != len(G.ROWS):
        sys.exit(f"{n} whales, not {len(G.ROWS)}")
    with gzip.GzipFile(out, "wb", mtime=0) as g:
        g.write(text.encode())
    print(n, "whales in the order of ends.csv.gz")


def load(season):
    q = list(csv.DictReader(io.TextIOWrapper(gzip.open(HERE / "more.csv.gz"))))
    keep = [r["deployment"] in A.SEASONS[season] for r in G.ROWS]
    return {k: np.array([float(r[k] or "nan") for r, m in zip(q, keep) if m]) for k in ("pace", "sideways")}


def free(W, z):
    """less what is usual for the recorder, the distance and the bearing, in its own spread, as Whales.plain, for the whales that have it"""
    out = np.full(len(z), np.nan)
    for s in dict.fromkeys(W.dep):
        m = (W.dep == s) & np.isfinite(z)
        if m.sum() < 20:
            continue
        a, r = np.radians(W.a[m]), W.r[m] / 1e3
        X = np.column_stack([np.ones(m.sum()), r, r ** 2, np.cos(a), np.sin(a)])
        v = z[m] - X @ np.linalg.lstsq(X, z[m], rcond=None)[0]
        out[m] = v / v.std()
    return out


def values(season, what, rule):
    P = G.Later(season, rule)
    z = load(season)[what]
    if what == "pace":
        return P, free(P.W, z), np.ones(len(P.i))
    y = np.full(len(z), np.nan)
    for s in dict.fromkeys(P.W.dep):                                         # both ways are alike, so the zero stays
        m = (P.W.dep == s) & np.isfinite(z)
        if m.sum() >= 20:
            y[m] = z[m] / np.sqrt(np.mean(z[m] ** 2))
    return P, y, np.cos(np.radians(P.W.a[P.i] - P.W.a[P.j]))


def likeness(P, y, c, D, m=None):
    m = (np.ones(len(P.i), bool) if m is None else m) & np.isfinite(y[P.i]) & np.isfinite(y[P.j])
    i, j, k, c, n = P.i[m], P.j[m], P.day[m], c[m], len(P.names)
    w = 1 / np.bincount(j, minlength=len(y))[j]
    a, b = np.bincount(k, w * c * y[i] * y[j], n), np.bincount(k, w * c ** 2 * (y[i] ** 2 + y[j] ** 2) / 2, n)
    return a.sum() / b.sum(), *np.percentile((D @ a) / (D @ b + 1e-12), [2.5, 97.5]), m.sum(), len(set(j)), len(set(k))


def ahead(P, y, c):
    """mean of the earlier whales, turned to the line of sight of the later one, and the later one"""
    m = np.isfinite(y[P.i]) & np.isfinite(y[P.j])
    i, j = P.i[m], P.j[m]
    n = np.bincount(j, minlength=len(y))
    k = n > 0
    return np.bincount(j, c[m] * y[i], len(y))[k] / n[k], y[k], np.unique(P.W.day[k], return_inverse=True)[1]


def count():
    for what in ("pace", "sideways"):
        for season in A.SEASONS:
            for rule in ("first", "ends", "sure"):
                P, y, _ = values(season, what, rule)
                m = np.isfinite(y[P.i]) & np.isfinite(y[P.j])
                w = np.bincount(P.day[m], 1 / np.bincount(P.j[m])[P.j[m]])
                print(f"{what}, {season}, rule {rule}: {m.sum()} pairs, {len(set(P.j[m]))} later whales on {(w > 0).sum()} days worth {w.sum() ** 2 / (w ** 2).sum():.1f} equal ones, without the two heavy days {len(set(P.j[m & ~P.heavy]))}")


def both(what, rule):
    """the days of all seasons together: per day the two sums of the likeness, whether it is one of the two heavy days, later whales"""
    out = []
    for season in A.SEASONS:
        P, y, c = values(season, what, rule)
        m = np.isfinite(y[P.i]) & np.isfinite(y[P.j])
        i, j, k, c = P.i[m], P.j[m], P.day[m], c[m]
        w = 1 / np.bincount(j, minlength=len(y))[j]
        n = np.bincount(k, w)
        out += [(x, z, d in A.HEAVY, u) for x, z, d, u in zip(np.bincount(k, w * c * y[i] * y[j]), np.bincount(k, w * c ** 2 * (y[i] ** 2 + y[j] ** 2) / 2), P.names, n) if u > 0]
    return np.array(out, float)


def score():
    rng = np.random.default_rng(0)
    for what in ("pace", "sideways"):
        for rule in ("sure", "ends", "first"):
            r, say, low = both(what, rule), [], []
            for q in (r, r[r[:, 2] == 0]):
                k = rng.integers(len(q), size=(A.REPS, len(q)))
                lo, hi = np.percentile(q[k, 0].sum(1) / q[k, 1].sum(1), [2.5, 97.5])
                t = rng.choice([-1.0, 1.0], (20000, len(q))) @ q[:, 0]
                say.append(f"{q[:, 0].sum() / q[:, 1].sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {q[:, 3].sum():.0f} later whales on {len(q)} days worth {q[:, 3].sum() ** 2 / (q[:, 3] ** 2).sum():.1f}, days turned as high {np.mean(t >= q[:, 0].sum() - 1e-9):.4f}")
                low.append(lo > 0)
            print(f"{what}, rule {rule}: {say[0]}; without the two heavy days {say[1]}" + (f"   {'STANDS' if all(low) else 'NOT DECIDED'}" if rule == "sure" else ""))
    print("without a vote, season by season, and as a forecast learned on the other seasons")
    for season, other in (("test", "development"), ("development", "test")):
        for what in ("pace", "sideways"):
            P, y, c = values(season, what, "sure")
            fx, fy, _ = ahead(*values(other, what, "sure"))
            b = (fx * fy).sum() / (fx * fx).sum()
            x, v, k = ahead(P, y, c)
            e, t = np.bincount(k, v ** 2 - (v - b * x) ** 2), np.bincount(k, v ** 2)
            q = np.random.default_rng(1).integers(len(e), size=(A.REPS, len(e)))
            lo, hi = np.percentile(e[q].sum(1) / t[q].sum(1), [2.5, 97.5])
            print(f"  {season}, {what}: {A.text(likeness(P, y, c, P.draws(A.REPS)))}; forecast {b:.2f} times, {e.sum() / t.sum():+.1%} ({lo:+.1%} to {hi:+.1%})")


if __name__ == "__main__":
    {"table": table, "count": count, "score": score}[sys.argv[1]](*sys.argv[2:])
