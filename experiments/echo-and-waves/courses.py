#!/usr/bin/env python3
"""The mean course of the echo and of the click itself for each of the 83 encounters, and the lengths fitted once more to these alone.

    python3 courses.py make pieces.pkl       courses.csv from the pieces of smear.py (needs the sound)
    python3 courses.py > courses.txt         the lengths from courses.csv, without sound

courses.csv has three rows for every encounter, numbered as in pieces.csv, with a value for each step from 14.1 ms before to 31.8 ms after the place:
click   the click itself, mean over all pieces, as a share of its highest energy (capped at .3)
line    the echo where its line says that it is, mean over all pieces, as a share of the energy of the click. Nothing is fitted here
begin   the same with the beginnings of the echoes laid together, by the column "begin" of pieces.csv
"""
import csv
import pathlib
import pickle
import sys

import numpy as np

import compare as cmp
import smear as s

HERE = pathlib.Path(__file__).resolve().parent
MS = s.X / s.FB * 1e3
POWER = .51                                      # within an encounter the tail grows with the delay to this power (smear.py)


def make(path):
    rows = list(csv.DictReader(open(HERE / "waves.csv")))
    number, by = {r["call"]: i for i, r in enumerate(rows)}, {}
    for z in filter(s.counts, pickle.load(open(path, "rb"))):
        if z["call"] in number:
            by.setdefault(number[z["call"]], []).append(z)

    def together(z):
        k, out = int(round(z["shift"] * s.FB / 1e3)), np.full(len(MS), np.nan)
        at = np.arange(len(MS)) + k
        ok = (at >= 0) & (at < len(MS))
        out[ok] = z["echo"][at[ok]]
        return out

    with open(HERE / "courses.csv", "w") as f:
        f.write("encounter,course,pieces," + ",".join(f"{x:.2f}" for x in MS) + "\n")
        for i in sorted(by):
            for name, y in (("click", [z["click"] for z in by[i]]), ("line", [z["echo"] for z in by[i]]), ("begin", [together(z) for z in by[i]])):
                f.write(f"{i},{name},{len(by[i])}," + ",".join(f"{x:.4g}" for x in np.nanmean(np.array(y, "f8"), 0)) + "\n")


def main():
    rows, weather = list(csv.DictReader(open(HERE / "waves.csv"))), {r["call"]: r for r in csv.DictReader(open(HERE / "weather.csv"))}
    length = {}
    for r in csv.DictReader(open(HERE / "courses.csv")):
        y = np.array(list(r.values())[3:], float)
        length.setdefault(r["course"], []).append(np.log(s.fit(np.nan_to_num(y))["T"]))
    less = POWER * np.log([float(r["delay"]) / 200 for r in rows])
    for i, r in enumerate(rows):
        r.update(click2=length["click"][i], line=length["line"][i] - less[i], begin=length["begin"][i] - less[i], wind=weather[r["call"]]["wind"], height=weather[r["call"]]["height"])
    U = cmp.join(rows, ["value", "click", "click2", "line", "begin", "wind", "height"])
    group = np.array([u["deployment"] for u in U])
    keep = np.array([np.sum(group == g) > 1 for g in group])
    U, group = [u for u, k in zip(U, keep) if k], np.unique(group[keep], return_inverse=True)[1]
    x = {k: np.array([u[k] for u in U]) for k in ("value", "click", "click2", "line", "begin", "wind", "height")}
    print(f"{len(rows)} encounters, {len(U)} recorder days. Links within a recorder (1 = the same order, 0 = nothing)\n")
    print("                                                     middle, ms   with the length in waves.csv   with the wind   with the height of the waves")
    for name, k, first in (("tail in waves.csv, mean of the pieces", "value", "value"), ("tail of the mean course where the line is", "line", "value"), ("tail of the mean course, beginnings together", "begin", "value"),
                           ("click in waves.csv, mean of the pieces", "click", "click"), ("tail of the mean click", "click2", "click")):
        print(f"{name:<50}{np.exp(np.median(x[k])):>12.2f}{cmp.tie(x[k], x[first], group):>+31.2f}{cmp.tie(x[k], x['wind'], group):>+16.2f}{cmp.tie(x[k], x['height'], group):>+31.2f}")


if __name__ == "__main__":
    make(sys.argv[2]) if sys.argv[1:2] == ["make"] else main()
