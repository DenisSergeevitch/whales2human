"""Second count for clock.py, by another and simpler method. Standard library only.

  python3 -I check.py LEVELS

One band (10 Hz), no robust units: an earthquake is a hit if the loudest of the five minutes round its arrival is at least
3 dB above the median of the hour before it. Hits are counted with the clock right and with it moved by each of 48 half hours.
Then the same for the first and the second half of the earthquakes. It imports nothing from clock.py.
"""
import csv
import datetime as dt
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
ZERO = dt.datetime(2015, 8, 1)
PLACE = {"384": ("16", 44.1923, -53.2744), "510": ("16", 44.1927, -53.2748), "386": ("13", 55.2280, -54.1905), "507": ("13", 55.2280, -54.1901),
         "383": ("17", 44.9714, -48.7337), "505": ("17", 44.9714, -48.7336), "376": ("14", 53.0157, -53.4602), "504": ("14", 53.0157, -53.4605),
         "377": ("15", 50.4133, -49.1964), "506": ("15", 50.4133, -49.1959), "385": ("19", 48.7287, -49.3809), "509": ("19", 48.3802, -46.5254)}
MOVED = [m for m in range(-720, 721, 30)]


def minute(text):
    return (dt.datetime.fromisoformat(text) - ZERO).total_seconds() / 60


def km(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    return 6371 * math.acos(min(1, math.sin(a) * math.sin(c) + math.cos(a) * math.cos(c) * math.cos(b - d)))


def share(level, at, moved):
    hits = asked = 0
    for t in at:
        m = round(t + moved)
        now = [level[i] for i in range(m - 1, m + 4) if i in level]
        before = [level[i] for i in range(m - 62, m - 2) if i in level]
        if now and len(before) >= 20:
            asked += 1
            hits += max(now) - statistics.median(before) >= 3
    return hits, asked


def percent(r):
    return 100 * r[0] / r[1] if r[1] else float("nan")


if __name__ == "__main__":
    quakes = [(minute(r["time_utc"].rstrip("Z")), float(r["latitude"]), float(r["longitude"])) for r in csv.DictReader(open(HERE / "quakes.csv"))]
    for device, (station, lat, lon) in PLACE.items():
        path = next(pathlib.Path(sys.argv[1]).glob(f"*AMAR{device}.1.8000*.csv"))
        with open(path, newline="") as lines:
            rows = csv.DictReader(lines)
            level = {round(minute(r["Time"])): float(r["Ddec10Hz"]) for r in rows}
        first, last = min(level) + 800, max(level) - 800
        at = [t + km(lat, lon, a, b) / 1.48 / 60 for t, a, b in quakes]
        at = [t for t in at if first < t < last]
        by = {m: share(level, at, m) for m in MOVED}
        others = sorted(percent(by[m]) for m in MOVED if m)
        half = len(at) // 2
        halves = [share(level, v, 0) for v in (at[:half], at[half:])]
        local = " ".join(f"{percent(by[m]):.0f}" for m in (-150, -180, -210, -240))
        print(f"station {station}, AMAR{device}: louder by 3 dB at {by[0][0]:3d} of {by[0][1]:3d} arrivals ({percent(by[0]):.0f}%), at the other 48 clocks {others[0]:.0f} to {others[-1]:.0f}%,"
              f" 2.5, 3, 3.5 and 4 h behind {local}%. Halves {percent(halves[0]):.0f} and {percent(halves[1]):.0f}%")
