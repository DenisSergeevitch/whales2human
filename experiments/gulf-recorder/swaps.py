"""Where did the fourth recorders stand, at the third places as the archive lists them, or where the crew's fourth sheet puts them?

At each visit the crew dropped the new recorder and took up the old one. The sheets give both times, and the ship cannot be at
two places at once. Standard library only.

    python3 -I experiments/gulf-recorder/swaps.py
    python3 -I experiments/gulf-recorder/swaps.py OTHER.csv      # also writes the table of positions with the four places of the sheet
The last part undoes one slip of typing: 28 degrees 23.123 minutes entered as 28 degrees 23 minutes 123 seconds."""
import csv
import datetime as dt
import math
import random
import sys
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from where import SHEETS, km  # noqa: E402

SLACK = 6                       # minutes: the sheet rounds the drop to 1 minute and the time on deck to 5
VISITS = {"DEP3.xlsx": "DEP2.xlsx", "DEP4.xlsx": "DEP3.xlsx"}
ROWS = {(r["sheet"], r["site"]): r for r in SHEETS}


def place(r):
    return float(r["latitude"]), float(r["longitude"])


def speed(new, old):
    """minutes from the drop of the new one to the old one on deck, km between their places in the sheets, knots this needs at least"""
    wait = (dt.datetime.fromisoformat(old["on_deck_utc"]) - dt.datetime.fromisoformat(new["drop_utc"])).total_seconds() / 60
    apart = km(place(new), place(old))
    return wait, apart, apart / 1.852 / ((abs(wait) + SLACK) / 60)


def typed(x):
    """every number of degrees and minutes with three decimals that the slip turns into x"""
    seconds = round(abs(x) * 3600)
    return [math.copysign((m + (seconds - 60 * m) / 1000) / 60, x) for m in range(seconds // 60 - 16, seconds // 60 + 1) if seconds - 60 * m < 1000]


def undone(entry, old):
    """km from the old recorder to the nearest place that the slip turns into this entry"""
    return min((km(old, p), p) for p in product(*map(typed, entry)))


for sheet, before in VISITS.items():
    print(f"{sheet}, each new recorder against the old one of {before}")
    for site in ("S01", "S03", "S06", "S07", "S09"):
        new, old = ROWS[sheet, site], ROWS[before, site]
        wait, apart, knots = speed(new, old)
        order = "dropped before the old one was on deck" if wait > 0 else "dropped after the old one was on deck"
        print(f"  {site}: {abs(wait):3.0f} min {order}, {apart:4.1f} km apart in the sheets, at least {knots:4.1f} knots")

table = list(csv.DictReader(open(HERE.parent / "deep-gulf" / "positions-corrected.csv")))
other = [dict(r) for r in table]
for r in other:
    if r["deployment"].startswith("dep04"):
        new = ROWS["DEP4.xlsx", "S0" + r["deployment"][-1]]
        print(f"{r['deployment']}: the sheet is {km(place(r), place(new)):.1f} km from the table")
        r["latitude"], r["longitude"] = new["latitude"], new["longitude"]
for name, rows in (("the table", table), ("the four places of the sheet", other)):
    periods = {}
    for r in rows:
        periods.setdefault(r["deployment"][:5], []).append(place(r))
    apart = [km(a, b) for p in periods.values() for a, b in combinations(p, 2)]
    print(f"Stations of one period by {name}: {min(apart):.0f} to {max(apart):.0f} km apart")

print("The fourth sheet with the slip of typing undone, nearest place to the old recorder")
visits = [(place(ROWS["DEP4.xlsx", s]), place(ROWS["DEP3.xlsx", s]), s) for s in ("S01", "S03", "S06", "S07", "S09")]
for entry, old, site in visits:
    near, (lat, lon) = undone(entry, old)
    print(f"  {site}: {1000 * near:3.0f} m away, {int(lat)} {abs(lat) % 1 * 60:.3f} N, {int(-lon)} {abs(lon) % 1 * 60:.3f} W")
whole = [sum(abs(float(r[k]) * 3600 - round(float(r[k]) * 3600)) < .01 for r in SHEETS if r["sheet"] == sheet for k in ("latitude", "longitude")) for sheet in ("DEP2.xlsx", "DEP3.xlsx", "DEP4.xlsx")]
print(f"  entries that are whole seconds of arc, of ten: {', '.join(map(str, whole))} in DEP2, DEP3 and DEP4")
rng, farthest, draws, wide = random.Random(1), max(undone(e, o)[0] for e, o, _ in visits), 2000, 15 / 60
near = [[undone((o[0] + rng.uniform(0, wide), o[1] - rng.uniform(0, wide)), o)[0] <= farthest for _, o, _ in visits] for _ in range(draws)]
one = sum(map(sum, near)) / (5 * draws)
print(f"  an entry made up at random, up to 15 minutes north and west, comes as near in {one:.0%} of cases, so all five in about 1 of {round(1 / one ** 5, -3):,.0f}")
if len(sys.argv) > 1:
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.DictWriter(f, table[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(other)
