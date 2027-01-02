"""Do the frames turn by themselves within minutes? A turning frame would make all whales drift alike. No sound is read.

    ONC_TOKEN=... python3 turning.py get WORK     # minute logs of two hydrophones a frame, every seventh day of 2024, half an hour
    ONC_TOKEN=... python3 turning.py storm WORK   # the same for 10 and 11 May 2024, a magnetic storm, and the field sensor of the Barkley node
    python3 turning.py ask WORK                   # turning.txt

From 2024 on the hydrophones at three places write their own accelerometer and magnetometer into the minute log (last six numbers, x along the hydrophone).
If the frame turns, both compasses of it see the field turn together. If only the sensors are noisy, they do not. So what they share is the turning.
How much a sensor answers is not written anywhere, and iron near it adds a field of its own that does not turn. So its scale is taken from the storm:
what the places have in common then is the change of the field of the earth, in microtesla by the sensor of the Barkley node."""
import datetime as dt
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

PAIRS = {"CQSH": ("H1", "H2"), "CBCH": ("H1", "H2"), "KEMFH": ("H2", "H3")}
STORM = ["2024-05-10", "2024-05-11"]
DAYS = [(dt.date(2024, 1, 1) + dt.timedelta(k)).isoformat() for k in range(0, 366, 7)]


def day(a):
    import archive as A
    h, d = a
    f = [x["filename"] for x in A.files(h, d + "T00:00:00.000Z", d + "T01:00:00.000Z") if x["filename"].endswith("txt")]
    rows = []
    for line in A.get("archivefile/download", filename=f[0]).decode(errors="replace").splitlines() if f else ():
        try:
            t, v = line.split(" ", 1)
            v = [float(x) for x in v.split(",")]
            if len(v) >= 22:
                rows.append([dt.datetime.strptime(t[:15] + "+0000", "%Y%m%dT%H%M%S%z").timestamp(), *v[-6:]])
        except ValueError:
            pass
    return rows


EARTH = 18.6   # microtesla, the horizontal field near 48 N 128 W, by the common field models, rounded


def means(X, seconds):
    """means of the three axes over a while, only full ones"""
    X = X[np.argsort(X[:, 0])]
    u, i, c = np.unique((X[:, 0] // seconds).astype(int), return_inverse=True, return_counts=True)
    m = np.column_stack([np.bincount(i, X[:, j]) / c for j in (-3, -2, -1)])
    return {int(q): v for q, v, n in zip(u, m, c) if n >= 0.8 * seconds / 60}


def common(S):
    """size of the change that a sensor shares with the others, from its links with every two of them at other places"""
    k = sorted(set.intersection(*map(set, S.values())))
    V = {n: np.array([v[q] for q in k]) - np.mean([v[q] for q in k], 0) for n, v in S.items()}
    link = lambda a, b: np.linalg.svd(V[a].T @ V[b] / len(k))[1][0]   # noqa: E731
    out = {}
    for a in V:
        x = [link(a, b) * link(a, c) / link(b, c) for b in V for c in V if len({n.split(".")[0] for n in (a, b, c)}) == 3 and b < c]
        out[a] = np.sqrt(np.median(x))
    return out, len(k)


def barkley():
    import archive as A
    r = A.ask("scalardata/location", locationCode="BACNH", deviceCategoryCode="ORIENTATION", dateFrom="2024-05-10T00:00:00.000Z", dateTo="2024-05-12T00:00:00.000Z",
              resamplePeriod=60, resampleType="avg", rowLimit=100000, metadata="minimum", sensorCategoryCodes="magnetic_x,magnetic_y,magnetic_z")
    d = {s["sensorCategoryCode"][-1]: s["data"] for s in r["sensorData"]}
    t = [dt.datetime.fromisoformat(x.replace("Z", "+00:00")).timestamp() for x in d["x"]["sampleTimes"]]
    return np.column_stack([t] + [np.array(d[c]["values"], float) for c in "xyz"])


def main(what, work):
    work = Path(work)
    names = [f"{p}.{h}" for p, pair in PAIRS.items() for h in pair]
    if what != "ask":
        for n in names:
            with ThreadPoolExecutor(3) as p:
                np.save(work / f"{n}{'-storm' * (what == 'storm')}.npy", np.array([r for d in p.map(day, [(n, d) for d in (STORM if what == "storm" else DAYS)]) for r in d]))
        if what == "storm":
            np.save(work / "BACNH-storm.npy", barkley())
        return
    size, n = common({x: means(np.load(work / f"{x}-storm.npy"), 1800) for x in ["BACNH", *names]})
    print(f"Storm of 10 and 11 May 2024, {n} half hours. Shared change at the Barkley node {size['BACNH']:.3f} microtesla. Units of the others for one microtesla: "
          + ", ".join(f"{x} {size[x] / size['BACNH']:.0f}" for x in names))
    for place, pair in PAIRS.items():
        a, b = (f"{place}.{h}" for h in pair)
        A, B = (means(np.load(work / f"{x}.npy"), 600) for x in (a, b))
        k = [x for x in A if x + 1 in A and x in B and x + 1 in B]
        da, db = (np.array([C[x + 1] - C[x] for x in k])[:, 1:] / (size[n] / size["BACNH"]) / EARTH for C, n in ((A, a), (B, b)))   # the two axes across the hydrophone, in radians
        ok = (abs(da) < np.radians(20)).all(1) & (abs(db) < np.radians(20)).all(1)
        da, db = da[ok], db[ok]
        link = lambda x: np.linalg.svd(da.T @ x / len(da))[1][0]   # noqa: E731
        real = link(db)
        rng = np.random.default_rng(1)
        none = [link(db[(np.arange(len(db)) + rng.integers(50, len(db) - 50)) % len(db)]) for _ in range(500)]   # the same, one of them moved to other hours
        # a turn that both share, added by hand: how large must it be to stand above 97.5% of the moved ones in 95% of draws
        need = None
        for deg in (0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8, 1.2, 1.6):
            hit = 0
            for _ in range(200):
                m = (np.arange(len(db)) + rng.integers(50, len(db) - 50)) % len(db)
                t = rng.normal(0, np.radians(deg), len(da))
                hit += np.linalg.svd((da + np.outer(t, [0.6, 0.8])).T @ (db[m] + np.outer(t, [0.28, -0.96])) / len(da))[1][0] > np.percentile(none, 97.5)
            if hit >= 190:
                need = deg
                break
        print(f"{place}: {len(da)} steps from ten minutes to the next. Each compass alone changes by {np.degrees(np.sqrt((da ** 2).sum(1).mean() / 2)):.2f} and {np.degrees(np.sqrt((db ** 2).sum(1).mean() / 2)):.2f} degrees. "
              f"What both share would be a turn of {np.degrees(np.sqrt(real)):.2f}, moved to other hours it is as much in {np.mean(np.array(none) >= real):.0%}. A true turn of {need} degrees would be seen in 95%")


if __name__ == "__main__":
    main(*sys.argv[1:3])
