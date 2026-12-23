"""Do hunting whales go deeper by day? See depth-plan.md.

    python3 depth.py make depth.csv TRACKS.pkl [...]      one row per whale, from the tracks of ../adeon/scan.py. Needs moves.py and hour.py of #2097
    python3 depth.py score depth.csv ble                  where it was found
    python3 depth.py score depth.csv sav wil              the planned test"""
import csv
import sys

import numpy as np

import daylight as D


def make(out, paths):
    import hour
    from moves import load

    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("recording station time depth pace range".split())
        for path in paths:
            for r in load([path]):
                name = r["name"].split("/")[-1]
                unit, s = name.split(".")[:2]
                t = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}") - np.datetime64("2016-01-01")) / np.timedelta64(1, "h")
                for i, x in enumerate(r["whales"]):
                    m = np.array(r["minutes"][i])
                    deep, pace = m[np.isfinite(m[:, 1]), 1], hour.pace(x["t"])
                    w.writerow([name, r["station"], f"{t + np.median(x['t']) / 3600:.3f}", f"{deep.mean():.0f}" if len(deep) >= 2 else "", f"{pace:.4f}" if np.isfinite(pace) else "", f"{x['far']:.0f}"])


def read(path, stations):
    r = [x for x in csv.DictReader(open(path)) if x["station"] in stations]
    g = lambda k: np.array([float(x[k] or "nan") for x in r])
    unit, t = np.array([x["station"] + x["recording"].split(".")[0] for x in r]), g("time")
    solar = t + np.array([D.EAST[x["station"]] for x in r]) / 15
    d = dict(unit=unit, t=t, solar=solar % 24, day=np.array([f"{u} {int(s // 24)}" for u, s in zip(unit, solar)]))
    return d, g("depth"), g("pace"), np.log(np.maximum(g("range"), 100))


def part(d, k):
    return {n: v[k] for n, v in d.items()}


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(sys.argv[2], sys.argv[3:])
        sys.exit()
    d, depth, pace, far = read(sys.argv[2], sys.argv[3:])
    line = lambda n, r, f=".0f": print(f"{n}: by day less evening {r[0]:+{f}} ({r[1][0]:+{f}} to {r[1][1]:+{f}}), {r[2]} whales by day, {r[3]} in the evening, {r[4]} weeks")
    k = np.isfinite(depth)
    q = part(d, k)
    y = D.usual(q, depth[k])
    r = D.contrast(q, y)
    line("DEPTH, m", r)
    print("  ->", "no verdict, fewer than ten weeks" if r[4] < 10 else "deeper by day" if r[1][0] > 0 else "not confirmed")
    line("  every day once", D.contrast(q, y, once=True))
    print("  by solar hour, m:", " ".join(f"{h}-{h + 3}h {np.nanmean(y[(q['solar'] >= h) & (q['solar'] < h + 3)]):+.0f}" for h in range(0, 24, 3)))
    for u in np.unique(q["unit"]):
        m = q["unit"] == u
        if np.isfinite(y[m]).sum() >= 20:
            line(f"  {u}", D.contrast(q, y, m))
    k = np.isfinite(depth) & np.isfinite(pace)
    q = part(d, k)
    p, z, f = (D.usual(q, v[k]) for v in (pace, depth, far))
    m = np.isfinite(p)
    X = np.stack([z, f, f ** 2], 1)
    b = np.linalg.lstsq(X[m], p[m], rcond=None)[0]
    line("PACE of whales with a depth, log", D.contrast(q, p), ".3f")
    line("  the same, depth and range taken out", D.contrast(q, p - X @ b), ".3f")
    print(f"  100 m deeper: interval {100 * (np.exp(100 * b[0]) - 1):+.1f}%")
