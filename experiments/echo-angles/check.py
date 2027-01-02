"""Recount the page from echoes.csv. Standard library only: python3 -I experiments/echo-angles/check.py"""
import csv
import random
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

SPEED = 1500.0                                              # m/s, straight rays, level sea floor
NOAA = {"AMAR384": 868.0, "AMAR705": 900.0}                 # depth of each lander in NOAA's records, see SOURCES.md
SCORED = {"AMAR384": 868.0, "AMAR705": 868.0}               # what the scored run used for both
rows = list(csv.DictReader(open(Path(__file__).resolve().parent / "echoes.csv")))
measured = [r for r in rows if r["verdict"] != "not measured"]


def expected(elevation, delay_ms, depth):
    """Elevation of the surface echo, and depth of the whale, from the elevation of the click and the delay (surface as a mirror)."""
    s, c = sin(radians(elevation)), cos(radians(elevation))
    extra = lambda r: hypot(r * c, 2 * depth - r * s) - r - SPEED * delay_ms / 1e3
    low, high = 1.0, 0.9999 * depth / s if s > 0.01 else 60000.0
    for _ in range(200):
        mid = (low + high) / 2
        low, high = (mid, high) if extra(mid) > 0 else (low, mid)
    return degrees(atan2(2 * depth - low * s, low * c)), depth - low * s


def judge(r, depths, rise=5, bearing=15, tolerance=10):
    """right, elevation (fits in elevation only) or miss; the difference in degrees; the depth of the whale"""
    e1, e2, turn = (float(r[k]) for k in ("elevation_click", "elevation_echo", "bearing_change"))
    want, z = expected(e1, float(r["echo_delay_ms"]), depths[r["recording"][:7]])
    off = abs(e2 - want)
    word = "right" if e2 - e1 >= rise and abs(turn) <= bearing and off <= tolerance else "elevation" if off <= 10 and e2 > e1 + 1 else "miss"
    return word, off, z


def summary(name, depths, part=measured):
    J = [judge(r, depths) for r in part]
    right = sorted(j[1] for j in J if j[0] == "right")
    print(f"{name}: right {len(right)} of {len(J)}, elevation only {sum(j[0] == 'elevation' for j in J)}, miss {sum(j[0] == 'miss' for j in J)}; right ones differ by {right[len(right) // 2]:.2f} degrees (median), {right[-1]:.2f} at most")


assert all((judge(r, SCORED)[0] == "right") == (r["verdict"] == "right") for r in measured)
print(f"groups with an echo: {len(rows)}, direction measured: {len(measured)}")
summary("868 m for both landers, as scored", SCORED)
summary("868 m and 900 m, NOAA", NOAA)
below = [r for r in measured if judge(r, NOAA)[2] > NOAA[r["recording"][:7]]]
for r in below:
    print(f"  whale below the assumed floor: {r['recording']} at {r['start_s']} s, {judge(r, NOAA)[2]:.0f} m, {judge(r, NOAA)[0]}")
possible = [r for r in measured if r not in below]
summary("NOAA depths, without those", NOAA, possible)
overhead = [r for r in measured if float(r["elevation_click"]) > 75]
summary("NOAA depths, without clicks from above 75 degrees", NOAA, [r for r in measured if r not in overhead])
print("tolerances, NOAA depths, right of", len(measured))
for k, values in (("bearing", (10, 15, 20, 25)), ("rise", (0, 3, 5)), ("tolerance", (5, 10, 15))):
    print(f"  {k}: " + ", ".join(f"{v} degrees {sum(judge(r, NOAA, **{k: v})[0] == 'right' for r in measured)}" for v in values))
date = lambda r: r["recording"][8:16]
days = {}
for r in measured:
    days.setdefault(date(r), []).append(judge(r, NOAA)[0] == "right")
share = lambda names: sum(sum(days[d]) for d in names) / sum(len(days[d]) for d in names)
draw = random.Random(0)
B = sorted(share([draw.choice(list(days)) for _ in days]) for _ in range(20000))
out = {d: share([e for e in days if e != d]) for d in days}
print(f"share right {share(days):.2f}; whole dates drawn again: {B[500]:.2f} to {B[19499]:.2f} (95%), under one half in {sum(b < .5 for b in B) / 20000:.2f}; lowest without one date {min(out.values()):.2f} (without {min(out, key=out.get)})")
moved = [r[k] for r in rows for k in ("moved_m45", "moved_m30", "moved_30", "moved_45")]
print(f"delay moved: {moved.count('right')} right of {len(moved) - moved.count('not measured')} measured, {moved.count('not measured')} of {len(moved)} not measured")
print(f"before the click: {sum(r['before_click'] == 'right' for r in rows)} right of {sum(r['before_click'] != 'not measured' for r in rows)} measured")
whole = [r for r in rows if r["full_10s_before"] == "yes"]
both = lambda k, part: sum(int(r[k + "_before"]) >= 6 and int(r[k + "_after"]) >= 6 for r in part)
print(f"inside steady clicking from the same direction: {both('same_direction_10s', whole)} of {len(whole)} groups with a full 10 s before them ({len(rows) - len(whole)} has less); mirrored direction: {both('mirrored_10s', whole)}")
one = [r for r in overhead if judge(r, NOAA)[0] == "elevation" and r["recording"] == "AMAR384.20181126T092618Z"]
print(f"whale nearly overhead: {len(one)} groups, depth {judge(one[0], NOAA)[2]:.0f} m at {one[0]['start_s']} s to {judge(one[-1], NOAA)[2]:.0f} m at {one[-1]['start_s']} s")
for d in sorted({date(r) for r in rows}):
    J = [judge(r, NOAA)[0] for r in measured if date(r) == d]
    print(f"{d}: {sum(date(r) == d for r in rows)} groups, right {J.count('right')}, elevation only {J.count('elevation')}, miss {J.count('miss')}")
