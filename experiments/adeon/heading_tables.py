"""Every number of the shared-course page from small tables, without the audio.

    python3 heading_tables.py replay                              read the three tables below and score again
    python3 heading_tables.py write tracks.pkl [tracks.pkl ...]   make them from the tracks of scan.py

heading-windows.csv    one row per whale and 30 s: sideways speed (m/s), its error, bearing (rad), horizontal range (m), depth (m)
heading-pairs.csv      whales of one recording that count as a pair (not two echoes of one whale, at least 5 degrees apart in three
                       dimensions), with the difference of their horizontal bearings
heading-forecasts.csv  the forecasts of strict.py: neighbours' velocity (x, y), the whale's axis (x, y), own last, own mean, older course, next"""
import argparse
import csv
import datetime as dt
from pathlib import Path

import numpy as np

import heading
import strict
from earlier import partial
from heading import FULL, OWN, STEP, between_files, line, pair_windows

HERE = Path(__file__).parent
WINDOWS, PAIRS, FORECASTS = (HERE / f"heading-{x}.csv" for x in ("windows", "pairs", "forecasts"))
HEAVY = ("ble20200626", "ble20200706")


def bearings_apart(a, b):
    """Median difference of the two bearings from the lander, degrees"""
    t = np.linspace(max(a["t"][0], b["t"][0]), min(a["t"][-1], b["t"][-1]), 25)
    d = np.radians(np.interp(t, a["t"], a["az"]) - np.interp(t, b["t"], b["az"]))
    return np.degrees(np.median(abs(np.arctan2(np.sin(d), np.cos(d)))))


def write(files):
    short = [f["name"].split("/")[-1] for f in files]
    with open(WINDOWS, "w") as w, open(PAIRS, "w") as p:
        w.write("recording,station_day,windows,whale,window,speed,error,bearing,range,depth\n")
        p.write("recording,whale_a,whale_b,degrees_apart\n")
        for name, f in zip(short, files):
            for j, (v, x) in enumerate(zip(f["v"], f["whales"])):
                for k in np.flatnonzero(np.isfinite(v[:, 0])):
                    w.write(f"{name},{f['day']},{len(v)},{j},{k},{v[k, 0]:.4f},{v[k, 1]:.4f},{v[k, 2]:.5f},{v[k, 3]:.0f},"
                            f"{np.interp((k + 0.5) * STEP, x['t'], x['dep']):.1f}\n")
            for i, j in np.argwhere(np.triu(f["apart"])):
                p.write(f"{name},{i},{j},{bearings_apart(f['whales'][i], f['whales'][j]):.2f}\n")
    day, z = strict.forecasts(files)
    with open(FORECASTS, "w") as g:
        g.write("recording,station_day,neighbours_x,neighbours_y,axis_x,axis_y,own_last,own_mean,older,next\n")
        for d, r in zip(day, z):
            g.write(f"{short[int(r[0])]},{d}," + ",".join("" if np.isnan(x) else f"{x:.5f}" for x in r[1:]) + "\n")


def load(degrees=0.0):
    files = {}
    for r in csv.DictReader(open(WINDOWS)):
        stamp = r["recording"].split(".")[-2][:15]
        hour = (dt.datetime.strptime(stamp, "%Y%m%dT%H%M%S") - dt.datetime(2018, 1, 1)).total_seconds() / 3600
        f = files.setdefault(r["recording"], dict(name=r["recording"], station=r["station_day"][:3], day=r["station_day"], hour=hour, n=int(r["windows"]), w={}))
        f["w"].setdefault(int(r["whale"]), []).append([float(r[x]) for x in ("window", "speed", "error", "bearing", "range", "depth")])
    for f in files.values():
        n = max(f["w"]) + 1
        f["v"], f["whales"], f["apart"] = [np.full((f["n"], 4), np.nan) for _ in range(n)], [dict(t=np.zeros(1), dep=np.zeros(1))] * n, np.zeros((n, n), bool)
        for j, rows in f["w"].items():
            rows = np.array(rows)
            f["v"][j][rows[:, 0].astype(int)] = rows[:, 1:5]
            f["whales"][j] = dict(t=(rows[:, 0] + 0.5) * STEP, dep=rows[:, 5])
    for r in csv.DictReader(open(PAIRS)):
        f, i, j = files.get(r["recording"]), int(r["whale_a"]), int(r["whale_b"])
        if f and max(i, j) < len(f["v"]) and float(r["degrees_apart"]) >= degrees:
            f["apart"][i, j] = f["apart"][j, i] = True
    return list(files.values())


def course(label, day, z, m=None):
    m = np.ones(len(day), bool) if m is None else m
    line(label, day[m], (z[:, 2] * z[:, 0] * z[:, 1])[m], (z[:, 2] * z[:, 0] ** 2)[m])


def gain(label, day, own, q, y, m=None):
    m = np.ones(len(day), bool) if m is None else m
    e0, e1 = (y - own @ np.array(OWN)) ** 2, (y - np.c_[q, own] @ np.array(FULL)) ** 2
    line(label, day[m], (e0 - e1)[m], e0[m])


def replay():
    files = load()
    day, z = pair_windows(files)
    c, light = z[:, 0], ~np.isin(day, HEAVY)
    print("shared velocity, m2/s2 per component")
    course("all pairs", day, z)
    for name, m in (("same side", c > 0.5), ("opposite sides", c < -0.5)):
        line("product, " + name, day[m], (z[:, 2] * z[:, 1])[m], z[m, 2])
    course("both below 300 m", day, z, (z[:, 4] > 300) & (z[:, 5] > 300))
    course("both above 300 m", day, z, (z[:, 4] < 300) & (z[:, 5] < 300))
    course("without 26 June, 6 July", day, z, light)
    course("without CHB", day, z, ~np.char.startswith(day, "chb"))
    wide = [f for f in load(15) if f["station"] != "chb"]
    course("15 degrees apart, no CHB", *pair_windows(wide))
    d, b = between_files(files)
    for lo, hi in ((0, 1.5), (1.5, 4), (4, 12), (12, 24), (24, 48)):
        m = (b[:, 0] >= lo) & (b[:, 0] < hi)
        line(f"{lo}-{hi} h apart", d[m], b[m, 1], b[m, 2])

    print("planned forecast, looks a few seconds ahead: part of the squared error removed by the neighbours")
    d, x = heading.forecasts(files)
    gain("neighbours", d, x[:, 1:3], x[:, 0], x[:, 3])
    d, x = heading.forecasts(wide)
    gain("15 degrees apart, no CHB", d, x[:, 1:3], x[:, 0], x[:, 3])
    g = []
    for s in range(20):
        d, x = heading.forecasts(files, np.random.default_rng(s))
        e0, e1 = (x[:, 3] - x[:, 1:3] @ np.array(OWN)) ** 2, (x[:, 3] - x[:, :3] @ np.array(FULL)) ** 2
        g.append((e0 - e1).sum() / e0.sum())
    print(f"  {'neighbours of another day':26s} {np.mean(g):+.4f} on average, {min(g):+.4f} to {max(g):+.4f} in 20 random choices")

    print("strict forecast, nothing from the future")
    rows = list(csv.DictReader(open(FORECASTS)))
    day, names = np.array([r["station_day"] for r in rows]), [r["recording"] for r in rows]
    rec = np.unique(names, return_inverse=True)[1]
    z = np.array([[float(v or "nan") for v in list(r.values())[2:]] for r in rows])
    clip = lambda v: np.clip(v, -2.5, 2.5)
    q, own, old, y = clip((z[:, :2] * z[:, 2:4]).sum(1)), clip(z[:, 4:6]), clip(z[:, 6]), clip(z[:, 7])
    gain("neighbours, gain", day, own, q, y)
    gain("without 26 June, 6 July", day, own, q, y, ~np.isin(day, HEAVY))
    partial("neighbours", day, own, y, q)
    m = np.isfinite(old)
    partial("neighbours, given earlier", day[m], np.c_[own, old][m], y[m], q[m])
    strict.swap(day, rec, own, y, q, lambda new: clip((z[new, :2] * z[:, 2:4]).sum(1)))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=("replay", "write"))
    p.add_argument("tracks", nargs="*")
    a = p.parse_args()
    if a.what == "write":
        write([f for path in a.tracks for f in heading.read(path)])
    replay()


if __name__ == "__main__":
    main()
