"""Two checks on the depth, after the score of forecast.py.   python3 depth.py

1. Does another whale still add something when the own past includes the own speed up or down?
2. Is it the distance? A wrong distance gives a wrong depth, so two whales equally far away could look alike in depth."""
import csv
import gzip

import numpy as np

import forecast as F


def rates(c, names):
    """own vertical speed and depth in absolute terms in the minutes before each forecast"""
    own, deep = (np.full(len(c["y"]), np.nan) for _ in range(2))
    for name in names:
        for kind, out in (("rate", own), ("depth", deep)):
            p = F.window(F.table(kind, name)[0], -2, -1)
            at = {k: n for n, k in enumerate(whales(name))}                    # table() numbers whales in this order for both kinds
            d = whales(name)
            for x in np.flatnonzero(c["name"] == name):
                n = at.get(d[c["whale"][x]])
                if n is not None:
                    out[x] = p[n, c["minute"][x]]
    return own, deep


def whales(name):
    key = {}
    for x in csv.DictReader(gzip.open(F.HERE / f"{name}.csv.gz", "rt")):
        key.setdefault((x["recording"], x["whale"]), len(key))
    return list(key)


def matrix(c, names, extra):
    r, z = rates(c, names)
    z = z / 500
    X = [np.ones(len(r)), c["own"], r, z, np.minimum(z, .6), z ** 2, r * z]
    return np.stack(X + [c[a] for a in extra], 1)


if __name__ == "__main__":
    dev, test = (F.cases("depth", F.FILES[s][0]) for s in ("development", "test"))
    out = {}
    for lab, extra in (("own", ()), ("own and another", ("another",)), ("own and the others", ("group",)), ("own and the hour", ("hour_mate",))):
        A, B = matrix(dev, F.FILES["development"][0], extra), matrix(test, F.FILES["test"][0], extra)
        k = np.isfinite(A).all(1)
        w = F.weights(dev)[k]
        b = np.linalg.solve((A[k] * w[:, None]).T @ A[k] + 1e-9 * np.eye(A.shape[1]), (A[k] * w[:, None]).T @ dev["y"][k])
        out[lab] = B @ b
        print(f"{lab:20s} coefficients {np.round(b, 3).tolist()}")
    for how in ("recording", "forecast", "day"):
        print(f"-- every {how} alike")
        w = F.weights(test, how)
        F.say("own depth and speed", F.skill(test, out["own"], w))
        for lab in ("own and another", "own and the others", "own and the hour"):
            F.say(lab + ": what it adds", F.skill(test, out[lab], w, other=out["own"]))

    print("-- the distance taken out: depth less a curve of the distance, fitted on 2018-2019, for both whales")
    table = F.table

    def flat(kind, name):
        """as table(), depth less what is usual at that distance and station"""
        v, b, e, rec, site = table(kind, name)
        far = np.full_like(v, np.nan)
        key = {k: n for n, k in enumerate(whales(name))}
        for x in csv.DictReader(gzip.open(F.HERE / f"{name}.csv.gz", "rt")):
            if int(x["minute"]) < 30:
                far[key[x["recording"], x["whale"]], int(x["minute"])] = float(x["range"]) / 1000
        place = np.array([s.split("AMAR")[0] for s in site])
        for p, b_ in curves.items():
            k = place == p
            v[k] -= b_[0] + b_[1] * far[k] + b_[2] * far[k] ** 2
        return v, b, e, rec, site

    r = list(csv.DictReader(gzip.open(F.HERE / "2018-2019.csv.gz", "rt")))
    curves = {}
    for p in ("ble", "sav", "wil"):
        q = np.array([(float(x["range"]) / 1000, float(x["depth"])) for x in r if x["site"] == p and x["depth"]])
        curves[p] = np.polyfit(q[:, 0], q[:, 1], 2)[::-1]
        print(f"  {p}: usual depth at 1, 2 and 3 km {', '.join(f'{np.polyval(curves[p][::-1], z):.0f}' for z in (1, 2, 3))} m")
    F.table = flat
    dev, test = (F.cases("depth", F.FILES[s][0]) for s in ("development", "test"))
    for how in ("recording", "forecast", "day"):
        for who in ("another whale", "a whale of the hour"):
            F.say(f"every {how} alike, {who}", F.skill(test, F.design(test, who) @ F.fit(dev, who, F.weights(dev)), F.weights(test, how)))
