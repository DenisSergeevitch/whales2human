"""Where did the third S1 of the Gulf stand? Distances and ship's speed from the numbers of the archive. Standard library only.

    python3 -I experiments/gulf-recorder/where.py"""
import csv
import datetime as dt
from itertools import combinations
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
LISTED, RIGHT = (27.9271, -89.5604), (27.9271, -88.5604)
SHEETS = list(csv.DictReader(open(HERE / "drops.csv")))         # the crew's own sheets, read by sheets.py
# latitude, longitude and the hour the recorder went over the side, UTC
DROPS = {r["site"]: (float(r["latitude"]), float(r["longitude"]), r["drop_utc"]) for r in SHEETS if r["sheet"] == "DEP3.xlsx"}


def km(a, b):
    (p, q), (r, s) = (map(radians, x[:2]) for x in (a, b))
    return 2 * 6371 * asin(sqrt(sin((r - p) / 2) ** 2 + cos(p) * cos(r) * sin((s - q) / 2) ** 2))


def knots(a, b):
    hours = (dt.datetime.fromisoformat(b[2]) - dt.datetime.fromisoformat(a[2])).total_seconds() / 3600
    return km(a, b) / 1.852 / hours


def stations(name):
    """{period: {station: place}} of a table of positions"""
    out = {}
    for r in csv.DictReader(open(HERE.parent / "deep-gulf" / name)):
        period, station = r["deployment"].split("_")[:2]
        out.setdefault(period, {})[station] = float(r["latitude"]), float(r["longitude"])
    return out


if __name__ == "__main__":
    print(f"The listed place is {km(LISTED, RIGHT):.0f} km from the right one, the right one {1000 * km(RIGHT, DROPS['S01']):.0f} m from the drop sheet")
    print(f"Straight from S1 to the next drop, S9: {knots((*LISTED, DROPS['S01'][2]), DROPS['S09']):.1f} knots from the listed place, {knots(DROPS['S01'], DROPS['S09']):.1f} from the right one")
    for name in ("positions.csv", "positions-corrected.csv"):
        P = stations(name)
        P["dep02"]["s7"] = 28.490, -89.257                           # the other slip, which the studies had mended themselves
        apart = [km(a, b) for p in P.values() for a, b in combinations(p.values(), 2)]
        moved = ", ".join(f"{s.upper()} {km(P['dep02'][s], P['dep03'][s]):.0f}" for s in ("s1", "s3", "s9"))
        print(f"{name}: stations of one period {min(apart):.0f} to {max(apart):.0f} km apart, moved in May 2019 by {moved} km")

    print("Listed against the crew's sheets")
    LIST = {n: {r["deployment"]: r for r in csv.DictReader(open(HERE.parent / "deep-gulf" / n))} for n in ("positions.csv", "positions-corrected.csv")}
    for name, site, field in (("dep03_s1", "S01", "longitude"), ("dep02_s7", "S07", "longitude"), ("dep04_s7", "S07", "instrument")):
        r = next(r for r in SHEETS if r["sheet"] == f"DEP{name[4]}.xlsx" and r["site"] == site)
        print(f"{name} {field}: listed {LIST['positions.csv'][name][field]}, {r['sheet']} row {r['row']} {r['unit' if field == 'instrument' else field]}, corrected {LIST['positions-corrected.csv'][name][field]}")
