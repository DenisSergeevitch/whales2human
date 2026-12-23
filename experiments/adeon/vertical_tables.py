"""The shared depth from small tables, without the audio.

    python3 vertical_tables.py replay                              read the tables and score again
    python3 vertical_tables.py write tracks.pkl [tracks.pkl ...]   make vertical-minutes.csv from the tracks of scan.py

vertical-minutes.csv   one row per whale and minute: depth (m) and the whale's median range (m)
heading-pairs.csv      whales of one recording that count as a pair, from the shared course
vertical-forecasts.csv the strict forecasts, from depth_checks.py"""
import argparse
import csv
from pathlib import Path

import numpy as np

import vertical
from earlier import partial
from heading import line

HERE = Path(__file__).parent
MINUTES, PAIRS, FORECASTS = HERE / "vertical-minutes.csv", HERE / "heading-pairs.csv", HERE / "vertical-forecasts.csv"


def write(files):
    with open(MINUTES, "w") as f:
        f.write("recording,station_day,minutes,whale,minute,depth,range\n")
        for g in files:
            for j, (w, x) in enumerate(zip(g["minutes"], g["whales"])):
                for k, m in enumerate(w):
                    if np.isfinite(m[1]):
                        f.write(f"{g['name'].split('/')[-1]},{g['day']},{len(w)},{j},{k},{m[1]:.1f},{x['far']:.0f}\n")


def load():
    files = {}
    for r in csv.DictReader(open(MINUTES)):
        f = files.setdefault(r["recording"], dict(name=r["recording"], station=r["station_day"][:3], day=r["station_day"], n=int(r["minutes"]), w={}))
        f["w"].setdefault(int(r["whale"]), []).append((int(r["minute"]), float(r["depth"]), float(r["range"])))
    for f in files.values():
        n = max(f["w"]) + 1
        f["minutes"], f["whales"], f["apart"] = [[(np.nan, np.nan)] * f["n"] for _ in range(n)], [dict(far=np.nan)] * n, np.zeros((n, n), bool)
        for j, rows in f["w"].items():
            f["whales"][j] = dict(far=rows[0][2])
            for k, d, _ in rows:
                f["minutes"][j][k] = (0.0, d)
    for r in csv.DictReader(open(PAIRS)):
        f, i, j = files.get(r["recording"]), int(r["whale_a"]), int(r["whale_b"])
        if f and max(i, j) < len(f["minutes"]):
            f["apart"][i, j] = f["apart"][j, i] = True
    return list(files.values())


def shared(label, files, m=lambda day: np.ones(len(day), bool)):
    day, z = vertical.together(files, vertical.standard(files))
    k = m(day)
    line(label, day[k], z[k, 0], np.ones(k.sum()))


def replay():
    files, heavy = load(), "ble20200615"
    level = vertical.without_range(files)
    print("depth of two whales in the same minute, correlation")
    shared("all pairs", files)
    shared("without 15 June 2020", files, lambda d: d != heavy)
    shared("range removed", level)
    shared("  without 15 June 2020", level, lambda d: d != heavy)
    shared("without CHB", files, lambda d: ~np.char.startswith(d, "chb"))
    names = {w.split("/")[-1] for w in open(HERE.parent / "adeon-listener.sha256").read().split()}
    left = [f for f in files if f["name"] not in names]
    print(f"  {len(files) - len(left)} of these recordings were scored before in #1060")
    shared("  without them", left)

    print("strict forecast, partial r of the neighbours' depth with the next movement")
    r = list(csv.DictReader(open(FORECASTS)))
    day = np.array([x["station_day"] for x in r])
    v = {k: np.array([float(x[k] or "nan") for x in r]) for k in list(r[0])[4:]}
    d = v["depth_m"] / 500
    own = np.c_[np.ones(len(d)), v["last_rate"], v["rate_before"], d, np.minimum(500 * d, 300) / 300, d ** 2]
    deep = v["neighbours_depth_m"] / 500 - d
    e0 = (v["next_rate"] - own @ np.array(vertical.OWN)) ** 2
    e1 = (v["next_rate"] - np.c_[own, v["neighbours_rate"], deep] @ np.array(vertical.NEIGHBOUR)) ** 2
    line("gain", day, e0 - e1, e0)
    partial("neighbours' depth", day, own, v["next_rate"], deep)
    k = day != heavy
    partial("without 15 June 2020", day[k], own[k], v["next_rate"][k], deep[k])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=("replay", "write"))
    p.add_argument("tracks", nargs="*")
    a = p.parse_args()
    if a.what == "write":
        write(vertical.load(a.tracks))
    replay()


if __name__ == "__main__":
    main()
