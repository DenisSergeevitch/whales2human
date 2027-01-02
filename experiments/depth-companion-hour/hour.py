"""Does a whale heard in the same minutes tell more of another whale's depth than one heard earlier, on the same forecasts? See plan.md.

    python3 hour.py count    forecasts and days that have both sources; reads no score
    python3 hour.py score    the planned score
"""
import csv
import gzip
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forecast"))
import forecast as F  # noqa: E402

REPS = 4000
PLAIN_TABLE = F.table


def keys(name):
    out = {}
    for x in csv.DictReader(gzip.open(F.HERE / f"{name}.csv.gz", "rt")):
        out.setdefault((x["recording"], x["whale"]), len(out))
    return out


def curves():
    """usual depth at a distance, per station, from 2018-2019, as in ../forecast/depth.py"""
    r = list(csv.DictReader(gzip.open(F.HERE / "2018-2019.csv.gz", "rt")))
    out = {}
    for p in ("ble", "sav", "wil"):
        q = np.array([(float(x["range"]) / 1000, float(x["depth"])) for x in r if x["site"] == p and x["depth"]])
        out[p] = np.polyfit(q[:, 0], q[:, 1], 2)
    return out


def flat(name, curve):
    """the depth table less the usual depth at the distance, as in ../forecast/depth.py"""
    v, b, e, rec, site = PLAIN_TABLE("depth", name)
    far = np.full_like(v, np.nan)
    key = keys(name)
    for x in csv.DictReader(gzip.open(F.HERE / f"{name}.csv.gz", "rt")):
        if int(x["minute"]) < 30:
            far[key[x["recording"], x["whale"]], int(x["minute"])] = float(x["range"]) / 1000
    place = np.array([s.split("AMAR")[0] for s in site])
    for p, q in curve.items():
        k = place == p
        v[k] -= np.polyval(q, far[k])
    return v, b, e, rec, site


def cases(names, curve=None):
    """one entry per forecast (whale, minute) that has at least one companion and at least one earlier whale"""
    out = []
    for name in names:
        v, b, _, rec, site = flat(name, curve) if curve else PLAIN_TABLE("depth", name)
        with np.errstate(all="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            hour = F.stamp(rec)
            v = v - F.usual(v, hour, rec, site)[:, None]
            past, nxt, whole = F.window(v, -2, -1), F.window(v, 1, 2), np.nanmean(v, 1)
            mid = np.nanmedian(b, 1)
        for s in np.unique(site):
            S = np.flatnonzero((site == s) & np.isfinite(whole))
            for i in S:
                away = abs(F.turn(mid[S] - mid[i])) >= F.APART
                here = S[(rec[S] == rec[i]) & (S != i) & away]
                before = S[F.earlier(hour[i] - hour[S]) & away]
                if not len(here) or not len(before):
                    continue
                for m in np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i])):
                    J = here[np.isfinite(past[here, m])]
                    if len(J):
                        out.append((rec[i], s + rec[i].split(".")[1][:8], nxt[i, m], past[J, m], whole[before]))
    return out


def weights(c):
    g = np.unique([x[0] for x in c], return_inverse=True)[1]
    return 1 / np.bincount(g)[g]


def fit(c, at):
    """one coefficient, no constant; every whale of a forecast has an equal share of its weight"""
    w = weights(c)
    top = sum(wk * np.mean(x[at]) * x[2] for wk, x in zip(w, c))
    return top / sum(wk * np.mean(x[at] ** 2) for wk, x in zip(w, c))


def score(dev, test):
    COMPANION, EARLIER = 3, 4
    a, b = fit(dev, COMPANION), fit(dev, EARLIER)
    w = weights(test)
    day = np.unique([x[1] for x in test], return_inverse=True)[1]
    parts = {"usual": [x[2] ** 2 for x in test],
             "companion": [np.mean((x[2] - a * x[COMPANION]) ** 2) for x in test],
             "earlier": [np.mean((x[2] - b * x[EARLIER]) ** 2) for x in test]}
    s = {k: np.bincount(day, w * np.array(v)) for k, v in parts.items()}
    r = np.random.default_rng(0).integers(len(s["usual"]), size=(REPS, len(s["usual"])))
    boot = {k: v[r].sum(1) for k, v in s.items()}
    print(f"  coefficients of 2018-2019: companion {a:.3f}, earlier whale {b:.3f}")
    for label, top, low in (("companion, same minutes", "usual", "companion"), ("whale heard 20 to 90 min earlier", "usual", "earlier"),
                            ("companion more than earlier", "earlier", "companion")):
        v = (s[top].sum() - s[low].sum()) / s["usual"].sum()
        q = np.percentile((boot[top] - boot[low]) / boot["usual"], [2.5, 97.5])
        print(f"  {label:34s} {100 * v:+5.1f}% ({100 * q[0]:+.1f} to {100 * q[1]:+.1f})")


if __name__ == "__main__":
    curve = curves()
    for label, c in (("A. depth as published", None), ("B. usual depth at the distance taken out", curve)):
        dev, test = (cases(F.FILES[k][0], c) for k in ("development", "test"))
        print(label)
        for name, x in (("2018-2019", dev), ("test", test)):
            print(f"  {name}: {len(x)} forecasts, {len({y[0] for y in x})} recordings, {len({y[1] for y in x})} days")
        if sys.argv[1] == "score":
            score(dev, test)
