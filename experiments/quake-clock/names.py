"""Do the sound levels and the file names used by T-4060 share one clock? Added after the score. Standard library only.

  python3 -I names.py LEVELS

The earthquakes test the stamps of the sound levels. T-4060 takes its hours from the names of the sound files. Recordings
repeat every 20 minutes, so a shift of whole recordings between the two could hide. Each name carries the number of air-gun
shots found in that file. Shots are loud at 50 Hz, so the change in their number from one recording to the next has to go
with the change in level. We move the names by -36 to +36 recordings (12 hours either way) and look where it fits best.
"""
import collections
import csv
import datetime as dt
import gzip
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
ZERO = dt.datetime(2015, 8, 1)


def correlation(pairs):
    x, y = zip(*pairs)
    a, b = statistics.fmean(x), statistics.fmean(y)
    return sum((u - a) * (v - b) for u, v in pairs) / math.sqrt(sum((u - a) ** 2 for u in x) * sum((v - b) ** 2 for v in y))


if __name__ == "__main__":
    shots = collections.defaultdict(dict)
    with gzip.open(HERE.parent / "day-pace-canada" / "recordings.csv.gz", "rt") as lines:
        for r in csv.DictReader(lines):
            if r["unreadable"] != "1":
                t = dt.datetime.strptime(r["recording"].split(".")[2], "%Y%m%dT%H%M%SZ")
                shots[r["station"], r["deployment"]][int((t - ZERO).total_seconds())] = math.log1p(int(r["shots"]))
    for (station, device), found in sorted(shots.items()):
        path = next(pathlib.Path(sys.argv[1]).glob(f"*AMAR{device}.1.8000*.csv"))
        level = {}
        with open(path, newline="") as lines:
            for r in csv.DictReader(lines):
                level[round((dt.datetime.fromisoformat(r["Time"]) - ZERO).total_seconds() / 60)] = float(r["Ddec50Hz"])
        loud = {}

        def heard(t):
            if t not in loud:
                v = [level[m] for m in range(round(t / 60), round(t / 60) + 11) if m in level]
                loud[t] = statistics.median(v) if len(v) >= 8 else None
            return loud[t]

        fit, count = {}, {}
        for move in range(-36, 37):
            pairs = []
            for t, n in found.items():
                if t + 1200 in found:
                    a, b = heard(t + 1200 * move), heard(t + 1200 * (move + 1))
                    if a is not None and b is not None:
                        pairs.append((found[t + 1200] - n, b - a))
            if len(pairs) > 100:
                fit[move], count[move] = correlation(pairs), len(pairs)
        best = max(fit, key=fit.get)
        away = max((m for m in fit if abs(m - best) > 1), key=fit.get)
        print(f"{station} AMAR{device}: best with the names moved by {best / 3:+.1f} h ({fit[best]:.2f}, {count[best]} changes), "
              f"unmoved +0.0 h ({fit[0]:.2f}, {count[0]} changes), best elsewhere {away / 3:+.1f} h ({fit[away]:.2f}, {count[away]} changes)")
