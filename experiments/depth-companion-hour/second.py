"""A second program, written from plan.md without forecast.py or hour.py. It should give the numbers of score.txt.   python3 second.py"""
import csv
import gzip
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "forecast"


def mean(x):
    x = [v for v in x if v is not None]
    return sum(x) / len(x) if x else None


def circle_median(b):
    """median of one track's bearings, the circle cut at its largest gap"""
    if max(b) - min(b) > 180:
        s = sorted(b)
        gaps = [(s[(k + 1) % len(s)] - s[k]) % 360 for k in range(len(s))]
        cut = gaps.index(max(gaps))
        if cut < len(s) - 1:
            b = [v + 360 if v <= s[cut] else v for v in b]
    return statistics.median(b)


def read(name, curve):
    W = {}
    for x in csv.DictReader(gzip.open(DATA / f"{name}.csv.gz", "rt")):
        w = W.setdefault((x["recording"], x["whale"]), {"site": x["site"] + x["recording"].split(".")[0], "rec": x["recording"], "d": {}, "b": []})
        m = int(x["minute"])
        if m >= 30:
            continue
        if x["depth"]:
            d = float(x["depth"])
            w["b"].append(float(x["bearing"]))
            if curve and x["site"] in curve:                                    # other stations have no curve and keep their depth
                d -= float(np.polyval(curve[x["site"]], float(x["range"]) / 1000))
            w["d"][m] = d
    W = list(W.values())
    for w in W:
        w["t"] = datetime.strptime(w["rec"].split(".")[1], "%Y%m%dT%H%M%SZ")
        w["all"] = mean(list(w["d"].values()))
    places = defaultdict(list)
    for w in W:
        places[w["site"]].append(w)
    for group in places.values():
        for w in group:
            old = [o["all"] for o in group if o["all"] is not None and 0 < (w["t"] - o["t"]).total_seconds() <= 720 * 3600]
            w["usual"] = sum(old) / len(old) if len(old) >= 5 else None
    for w in W:
        u = w["usual"]
        w["a"] = {m: d - u for m, d in w["d"].items()} if u is not None else {}
        w["whole"] = mean(list(w["a"].values()))
        w["mid"] = circle_median(w["b"]) if w["b"] else None
    return places


def apart(a, b):
    return a is not None and b is not None and abs((a - b + 180) % 360 - 180) >= 15


def cases(names, curve):
    out = []
    for name in names:
        for site, group in read(name, curve).items():
            S = [w for w in group if w["whole"] is not None]
            for w in S:
                here = [o for o in S if o is not w and o["rec"] == w["rec"] and apart(o["mid"], w["mid"])]
                before = [o["whole"] for o in S if 1200 <= (w["t"] - o["t"]).total_seconds() <= 5400 and apart(o["mid"], w["mid"])]
                if not here or not before:
                    continue
                for m in range(30):
                    own = mean([w["a"].get(m - 2), w["a"].get(m - 1)])
                    nxt = mean([w["a"].get(m + 1), w["a"].get(m + 2)])
                    J = [v for o in here if (v := mean([o["a"].get(m - 2), o["a"].get(m - 1)])) is not None]
                    if own is not None and nxt is not None and J:
                        out.append((w["rec"], site + w["rec"].split(".")[1][:8], nxt, np.array(J), np.array(before)))
    return out


def weights(c):
    n = defaultdict(int)
    for x in c:
        n[x[0]] += 1
    return [1 / n[x[0]] for x in c]


def main():
    r = list(csv.DictReader(gzip.open(DATA / "2018-2019.csv.gz", "rt")))
    curve = {p: np.polyfit(*np.array([(float(x["range"]) / 1000, float(x["depth"])) for x in r if x["site"] == p and x["depth"]]).T, 2)
             for p in ("ble", "sav", "wil")}
    for label, c in (("A", None), ("B", curve)):
        dev, test = cases(["2018-2019"], c), cases(["2017-2018", "2019-2020"], c)
        beta = []
        for at in (3, 4):
            w = weights(dev)
            beta.append(sum(k * x[at].mean() * x[2] for k, x in zip(w, dev)) / sum(k * (x[at] ** 2).mean() for k, x in zip(w, dev)))
        days = sorted({x[1] for x in test})
        S = np.zeros((len(days), 3))
        for k, x in zip(weights(test), test):
            S[days.index(x[1])] += k * np.array([x[2] ** 2, ((x[2] - beta[0] * x[3]) ** 2).mean(), ((x[2] - beta[1] * x[4]) ** 2).mean()])
        boot = S[np.random.default_rng(0).integers(len(days), size=(4000, len(days)))].sum(1)
        t = S.sum(0)
        print(f"{label}: {len(dev)} and {len(test)} forecasts, {len(days)} days, coefficients {beta[0]:.3f} {beta[1]:.3f}")
        for name, top, low in (("companion", 0, 1), ("earlier", 0, 2), ("difference", 2, 1)):
            q = np.percentile((boot[:, top] - boot[:, low]) / boot[:, 0], [2.5, 97.5])
            print(f"  {name:12s}{100 * (t[top] - t[low]) / t[0]:+5.1f}% ({100 * q[0]:+.1f} to {100 * q[1]:+.1f})")


if __name__ == "__main__":
    main()
