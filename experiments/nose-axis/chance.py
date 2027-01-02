#!/usr/bin/env python3
"""Between two stays of the nose axis: how often would the check of rule 23 pass if the tag sat somewhere else? Asked by @crimeacs in #3765 and @siriusfreak in #4215, after the result.

  python3 chance.py               reads gaps.csv and stays.csv beside it. Needs NumPy, no recordings. Takes a second

Rule 23 lets a gap pass if level lies between the readings of the two noses, 10 degrees wider on each side. Two noses far apart hold it easily.
The whale lies level. First the tag may lie anywhere on it, every direction as likely as any other, so that straight up is any point of a sphere.
Then the tag has slipped from one of its two places, so that straight up has moved by some degrees to any side.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE, WIDE, STEPS = Path(__file__).resolve().parent, np.sin(np.radians(10)), 200_000


def anywhere(apart):
    """Share of all places in which level lies between the readings of two noses this many degrees apart, 10 degrees wider on each side."""
    first = WIDE + (np.arange(STEPS) + .5) / STEPS * (1 - WIDE)                 # sine of the first reading, above 10 degrees. Even on a sphere
    reach = np.sqrt(1 - first ** 2) * np.sin(np.radians(apart))
    also = np.arccos(np.clip((WIDE - first * np.cos(np.radians(apart))) / reach, -1, 1)) / np.pi  # share of the circle on which the second is above it, too
    return 1 - 2 * float(also.mean()) * (1 - WIDE) / 2                          # both up or both down: the gap fails


def slipped(apart, by):
    """The same for a tag that has slipped from one of the two places, so that straight up has moved by so many degrees."""
    to = (np.arange(STEPS) + .5) / STEPS * 2 * np.pi                            # the side to which it has slipped
    turn, apart = np.radians(by), np.radians(apart)
    first = np.sin(turn) * np.cos(to)                                           # sine of the reading of the nose of that place
    middle = np.cos(apart) * first                                              # that of the other nose lies on a circle round this, wherever the whale rolls
    reach = np.sin(apart) * np.sqrt(np.cos(turn) ** 2 + (np.sin(turn) * np.sin(to)) ** 2)
    above = np.arccos(np.clip((WIDE - middle) / reach, -1, 1)) / np.pi          # share of the circle on which it reads more than 10 degrees up
    below = np.arccos(np.clip((WIDE + middle) / reach, -1, 1)) / np.pi          # and more than 10 degrees down
    return 1 - float(np.mean(np.where(first > WIDE, above, 0) + np.where(first < -WIDE, below, 0)))


def add(shares):
    """How likely each number of passes is, if every gap counts by itself."""
    odds = np.array([1.0])
    for p in shares:
        odds = np.convolve(odds, [1 - p, p])
    return odds


def main():
    rows = {name: list(csv.DictReader(open(HERE / name, newline=""))) for name in ("gaps.csv", "stays.csv")}
    nose = lambda r: np.array([float(r["forward_" + k]) for k in "xyz"])
    wide, share, passed = [], [], []
    print("tag        from_s   to_s  noses apart  any place passes  passed  readings of a calm whale")
    for g in rows["gaps.csv"]:
        s = [r for r in rows["stays.csv"] if r["tag"] == g["tag"]]
        before, after = next(r for r in s if r["to_s"] == g["from_s"]), next(r for r in s if r["from_s"] == g["to_s"])
        wide.append(float(np.degrees(np.arccos(np.clip(nose(before) @ nose(after), -1, 1)))))
        share.append(anywhere(wide[-1]))
        passed.append(float(g["holds_level"]) >= .5)
        far = "   neither is nearer to level than 10" if passed[-1] and min(abs(int(g["before"])), abs(int(g["after"]))) >= 10 else ""
        print(f"{g['tag']} {g['from_s']:>7} {g['to_s']:>6} {wide[-1]:12.0f} {share[-1]:17.0%} {'yes' if passed[-1] else 'no':>7} {int(g['before']):+6d} {int(g['after']):+4d}{far}")
    wide, share, passed = np.array(wide), np.array(share), np.array(passed)
    odds, n = add(share), passed.sum()
    low, high = np.searchsorted(np.cumsum(odds), [.025, .975])
    print(f"\n{n} of {len(wide)} gaps passed, on {len({g['tag'] for g in rows['gaps.csv']})} tags. If every gap counts by itself:")
    print(f"tags lying anywhere would pass in {share.sum():.1f}, {low} to {high} in 95 of 100 such sets, and in {n} or more with p = {odds[n:].sum():.0e}")
    for word, k in (("less than 50 degrees apart", wide < 50), ("50 or more", wide >= 50)):
        print(f"  noses {word}: {passed[k].sum()} of {k.sum()} passed, {share[k].sum():.1f} would, p = {add(share[k])[passed[k].sum():].sum():.1g}")
    for by in (10, 15, 20, 30, 45):
        p = np.array([slipped(w, by) for w in wide])
        print(f"tags slipped by {by} degrees would pass in {p.sum():.1f}, and in {n} or more with p = {add(p)[n:].sum():.1g}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(print(__doc__))
    main()
