"""Separate verification of the standard-window split and the night example.

Run after audit.py has checked the versions. No tracker or audit imports.
"""
import csv
import gzip
import math
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "next-way-elsewhere"


def key(r):
    return r["recorder"], r["recording"], int(r["half_minute"]), float(r["bearing"])


def predictions(r):
    """Solve for the two components with the focal bearing as zero."""
    xx = yy = 1.
    xy = dx = dy = total = 0.
    peers = r["neighbours"].split(";")
    for item in peers:
        bearing, d = map(float, item.split(":"))
        angle = math.radians(bearing - float(r["bearing"]))
        x, y = math.cos(angle), math.sin(angle)
        xx += x*x
        yy += y*y
        xy += x*y
        dx += x*d
        dy += y*d
        total += d
    way = (dx*yy - dy*xy) / (xx*yy - xy*xy)
    last, long = float(r["last"]), float(r["long"])
    return (.113*last + .269*long,
            .111*last + .240*long + .380*way - .162*total/(1+len(peers)))


odd = {key(r): float(r["own_s"]) for r in csv.DictReader((TABLES / "odd-trains.csv").open())}
flagged = {key(r) for r in csv.DictReader((TABLES / "double-clicks.csv").open()) if r["double_click"] == "1"}
groups = {"slow target": [], "ordinary target": []}
for name in sorted({k[0] for k in flagged}):
    with gzip.open(TABLES / "forecasts" / (name + ".csv.gz"), "rt") as source:
        for r in csv.DictReader(source):
            k = key(dict(r, recorder=name))
            if k not in flagged:
                continue
            flagged.remove(k)
            own, joint = predictions(r)
            outcome = float(r["next"])
            delta = (outcome-own)**2 - (outcome-joint)**2
            group = "slow target" if odd[k] >= 1.5 else "ordinary target"
            groups[group].append(delta)
            print(k[1], k[2], k[3], group, f"{own:+.6f} {joint:+.6f} {outcome:+.4f} {delta:+.6f}")
if flagged:
    raise ValueError(flagged)
for group, values in groups.items():
    print(group, len(values), f"{sum(values):+.6f}")

# Post-score checks of the two scored entries and the unscored slow candidate.
# Counts at the final neighbour bearing, independent of track assignment.
path = Path(sys.argv[1]) / "VAC2018-510.parquet"
for rec, c, bearing in (("20190505T062139Z", 12, -141.2), ("20190430T100139Z", 8, 164.1),
                        ("20190523T092139Z", 8, 169.65)):
    bins = [0]*c
    for i, count in duckdb.execute("""
        SELECT floor(second/30)::int, count(*) FROM read_parquet(?)
        WHERE recording=? AND height<=60 AND abs(bearing-?)<=2.500001
        AND second>=0 AND second<? GROUP BY 1
    """, [str(path), rec, bearing, 30*c]).fetchall():
        bins[i] = count
    print(rec, bearing, bins)
    if rec.startswith("20190523"):
        with gzip.open(TABLES / "forecasts/VAC2018-510.csv.gz", "rt") as source:
            row, = [r for r in csv.DictReader(source) if r["recording"] == rec
                    and int(r["half_minute"]) == c and float(r["bearing"]) == -77.1]
        own, joint = predictions(row)
        print("Missing slow entry, gain at -4 and +4:",
              [round((y-own)**2-(y-joint)**2, 6) for y in (-4, 4)])
