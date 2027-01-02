#!/usr/bin/env python3
"""The six worlds built once more, by the supervisor, with its own placement.

between.py places a buzz by calling the bench's `place_hunt` and `place_clock`.
Check W shows that this gives the bench's own lists when no hunt or every hunt is
locked. It cannot show that the lists in between are the plan's lists. This file
builds every list of L25, L50 and L75 from the plan's text: its own draw of `u`,
its own lock rule, its own clock placement and its own hunt placement. From the
bench it takes only the loaded tags (the grid, the hunts, the buzz starts) and the
pools of strangers.

It prints, for each world, how many of the 2,296 lists (1,148 pairs, with and
without the exposure cut) equal the program's list value for value, the share of
hunts locked, the number of cues placed, and the positions, and it says whether
worlds.txt prints the same positions. It runs no study.

    python3 -I experiments/tag-world-between/recount.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(HERE))

import tag_onset_bench as tb  # noqa: E402

DAY = 86400
EDGE = 120  # a cue needs 120 s of record on both sides
LEVELS = (25, 50, 75)
DRAWS = ("a", "b")


def fits(idx, length):
    return EDGE <= idx <= length - EDGE - 1


def by_clock(second, grid):
    """The same UTC time of day on the listener's record, nearest the middle of it."""
    time_of_day = second % DAY
    middle = (grid.g0 + grid.g1) / 2.0
    first_day = grid.g0 - grid.g0 % DAY
    found = []
    for day in range(-1, 4):
        at = first_day + day * DAY + time_of_day
        if fits(at - grid.g0, grid.length):
            found.append((abs(at - middle), at))
    if not found:
        return None
    # The nearest to the middle; of two equally near, the earlier.
    found.sort()
    return found[0][1] - grid.g0


def by_hunt(raw, k, stranger, grid):
    """The same fraction along hunt k of the listener."""
    if k >= len(grid.hunts):
        return None
    start, end = stranger.hunts[k]
    if end <= start:
        return None
    l_start, l_end = grid.hunts[k]
    image = l_start + (raw - start) / (end - start) * (l_end - l_start)
    idx = int(math.floor(image + 0.5)) - grid.g0
    return idx if fits(idx, grid.length) else None


def cues_of(stranger, grid, locked):
    out = []
    for raw, second, k in stranger.events:
        if k < 0:
            continue
        idx = by_hunt(float(raw), int(k), stranger, grid) if locked[int(k)] else by_clock(int(second), grid)
        if idx is not None:
            out.append(int(idx))
    return sorted(out)


def share_on_hunt(grid, cues):
    if not cues:
        return None
    return sum(1 for c in cues if grid.hunt_index[c] >= 0) / len(cues)


def mean(values):
    kept = [v for v in values if v is not None]
    return sum(kept) / len(kept) if kept else None


def main():
    data = tb.ensure()
    names = sorted(data["tags"])
    place = {name: i for i, name in enumerate(names)}
    listeners = [listener for _t, listener, _m in data["encounters"]]
    printed = {}
    world = None
    for line in (HERE / "worlds.txt").read_text().splitlines():
        parts = line.split()
        if parts[0] == "POSITION":
            world = parts[1]
        elif world and len(parts) == 2 and parts[0] in data["tags"]:
            printed[(world, parts[0])] = parts[1]

    import between  # the program's own lists, for the comparison only

    between.install_worlds(data)
    print("tag-world-between recount")
    print(f"tags={len(names)} listeners={len(listeners)} pairs={sum(len(data['pool'][l]) for l in listeners)}")
    bad = 0
    base = {}
    for listener in listeners:
        grid = data["tags"][listener]
        for end, every in (("W0", False), ("W1", True)):
            shares = []
            for stranger in data["pool"][listener]:
                other = data["tags"][stranger]
                shares.append(share_on_hunt(grid, cues_of(other, grid, [every] * len(other.hunts))))
            base[(end, listener)] = mean(shares)
    for q in LEVELS:
        for d, letter in enumerate(DRAWS):
            world = f"L{q}{letter}"
            same = differs = hunts = locked_n = placed = 0
            positions = {}
            for listener in listeners:
                shares = []
                for stranger in data["pool"][listener]:
                    other = data["tags"][stranger]
                    u = np.random.default_rng([770077, d, place[listener], place[stranger]]).random(len(other.hunts))
                    locked = [bool(x < q / 100) for x in u]
                    hunts += len(locked)
                    locked_n += sum(locked)
                    for exposure in (False, True):
                        grid = data["prefix"].get(listener, data["tags"][listener]) if exposure else data["tags"][listener]
                        mine = cues_of(other, grid, locked)
                        theirs = [int(x) for x in data["cache"][(listener, stranger, world, "buzz", exposure)]]
                        if mine == theirs:
                            same += 1
                        else:
                            differs += 1
                        if not exposure:
                            placed += len(mine)
                            shares.append(share_on_hunt(grid, mine))
                s0, s1 = base[("W0", listener)], base[("W1", listener)]
                positions[listener] = (mean(shares) - s0) / (s1 - s0)
            agree = sum(1 for l in listeners if f"{positions[l]:.6f}" == printed.get((world, l)))
            ordered = sorted(positions.values())
            bad += differs + (len(listeners) - agree)
            print(
                f"{world} lists same {same}, differ {differs}; hunts locked {locked_n} of {hunts} "
                f"({locked_n / hunts:.4f}); cues placed {placed}; positions as printed {agree} of {len(listeners)}; "
                f"median {ordered[len(ordered) // 2]:.6f} min {ordered[0]:.6f} max {ordered[-1]:.6f}"
            )
    # Nested: the same draw at a higher level locks every hunt locked at a lower one.
    nested = True
    for listener in listeners:
        for stranger in data["pool"][listener]:
            n = len(data["tags"][stranger].hunts)
            for d in (0, 1):
                u = np.random.default_rng([770077, d, place[listener], place[stranger]]).random(n)
                nested = nested and bool(np.all((u < 0.25) <= (u < 0.5))) and bool(np.all((u < 0.5) <= (u < 0.75)))
    print(f"nested locks: {'yes' if nested else 'NO'}")
    print(f"recount: {'all the same' if bad == 0 and nested else 'DIFFERS'}")
    return 0 if bad == 0 and nested else 1


if __name__ == "__main__":
    sys.exit(main())
