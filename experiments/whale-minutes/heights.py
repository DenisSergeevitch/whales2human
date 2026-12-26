"""Which way is up, asked once more, of the heights of clicks and echoes alone. place.py takes it from the planes of the two, so this is a check of its own.

  python3 heights.py OUT [RECORDER ...]    from what listen.py kept: one line for each time in which a recorder stood the same way (recorders.csv, moved.csv)

How high a click comes in, and how much later its echo off the surface, foretell how high the echo comes in. Up is the direction for which this fits. Sound is faster in the warm
water above, so its paths are bent, and straight lines would put every echo too low. How much faster is found together with up. The whales must be higher than the recorder, so only
recorders deeper than 400 m have a line."""

import itertools
import multiprocessing
import sys

import listen
import numpy as np
import place

FASTER = np.arange(0, 0.11, 0.02)  # m/s for each m further up
DELAY = np.arange(0.002, 1.3, 0.002)  # s
LOW = np.arange(0.5, 75.1, 0.5)  # degrees
DEEP = 400  # m
WORST = 5  # degrees. A miss counts no more than this, and so does a click for which no place in the water fits


def foretold(bottom, faster):
    """Heights of the echo, for every height LOW of a click and every DELAY. Where sound gets faster evenly, its paths are parts of circles"""
    c, above = place.lander.C, np.linspace(0, bottom, 241)
    slope = np.radians(np.arange(0.25, 89.6, 0.25))[:, None]
    if faster:
        speed = c + faster * above
        there = np.sqrt(np.where(np.cos(slope) * speed < c, 1 - (np.cos(slope) * speed / c) ** 2, np.nan))  # sine of the slope at each height above the bottom
        away = (np.sin(slope) - there) * c / (np.cos(slope) * faster)
        took = np.log(speed / c * (1 + np.sin(slope)) / (1 + there)) / faster
    else:
        away, took = above / np.tan(slope), above / np.sin(slope) / c
    over, late = (2 * v[:, -1:] - v for v in (away, took))  # up to the surface and down again
    out = np.full((len(LOW), len(DELAY)), np.nan)
    for row, i in zip(out, np.searchsorted(np.degrees(slope[:, 0]), LOW - 1e-6)):
        high, delay = np.full((2, len(above)), np.nan)
        for k in range(1, len(above) - 1):
            ok = np.isfinite(over[:, k])
            far, steep = over[ok, k][::-1], slope[ok, 0][::-1]
            if far[0] < away[i, k] < far[-1]:
                high[k] = np.interp(away[i, k], far, steep)
                delay[k] = np.interp(away[i, k], far, late[ok, k][::-1]) - took[i, k]
        ok = np.isfinite(delay)
        if ok.sum() > 2:
            order = np.argsort(delay[ok])
            row[:] = np.interp(DELAY, delay[ok][order], np.degrees(high[ok][order]), left=np.nan, right=np.nan)
    return out


def missed(rows, w, up, table):
    """By how much the echoes are missed in the middle of all minutes, degrees"""
    low, high = (np.degrees(np.arcsin(np.clip(v @ up / np.linalg.norm(v, axis=1), -1, 1))) for v in (rows[:, :3], rows[:, 3:6]))
    x, y = (low - LOW[0]) / 0.5, (rows[:, 6] - DELAY[0]) / 0.002
    ok = (x >= 0) & (x < len(LOW) - 1) & (y >= 0) & (y < len(DELAY) - 1)
    i, j = (np.where(ok, v, 0).astype(int) for v in (x, y))
    a, b = x - i, y - j
    miss = abs(high - (1 - a) * ((1 - b) * table[i, j] + b * table[i, j + 1]) - a * ((1 - b) * table[i + 1, j] + b * table[i + 1, j + 1]))
    return (w * np.where(ok & (miss < WORST), miss, WORST)).sum() / w.sum()


def vertical(lean, toward):
    a, b = np.radians([lean, toward])
    return np.array([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)])


def best(rows, w, tables):
    """The lean, where to, and how much faster sound is above, with the smallest miss"""
    tries = [(n, lean, toward) for n in range(len(tables)) for lean in range(0, 36, 3) for toward in range(-180, 180, 20 if lean else 360)]
    for close in 2, 1, 0.5, 0:  # degrees
        miss, n, lean, toward = min((missed(rows, w, vertical(q[1], q[2]), tables[q[0]]), *q) for q in tries)
        turn = min(60, 60 / max(lean, 1))
        tries = [(n, max(lean + close * a, 0), toward + turn * close * b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)]
    return miss, n, lean, toward


def stand(pool, folder, name, day, until):
    paths = [p for p in place.kept(folder, name) if day <= place.begins(p) < until]
    cal = listen.array(name, place.begins(paths[0]))
    tables = [foretold(cal["depth"], f) for f in FASTER]
    say = lambda v: f"{np.degrees(np.arccos(v[2])):4.1f} toward {round(np.degrees(np.arctan2(v[1], v[0]))):4d}"
    up = place.MAST
    for _ in range(
        9
    ):  # which sound passes for an echo depends on the vertical, so again until it stays, as in place.settled. Each time from halfway to the last answer
        found = pool.map(place.minutes, [(p, cal | {"up": up}) for p in paths], chunksize=4)
        rows = np.array([r for _, some in found for r in some]).reshape(-1, 7)
        stamps = [stamp for stamp, some in found for _ in some]
        if len(rows) < 20:
            return "too few echoes"
        w = place.planes(rows, stamps)[1]
        miss, n, *here = best(rows, w, tables)
        last, new = up, vertical(*here)
        settled = place.apart(new, last) < 1
        if settled:
            break
        up = (last + new) / np.linalg.norm(last + new)
    ours = cal["up"]
    a, b = (min(missed(rows, w, v, t) for t in tables) for v in (place.MAST, ours))
    return (
        f"from the planes {say(ours)}, from the heights {say(new)}{'' if settled else ' (not settled)'}, {place.apart(new, ours):4.1f} apart. Echoes missed by {b:.2f} and {miss:.2f}, with the mast {a:.2f}. "
        f"Sound faster by {FASTER[n]:.2f} m/s for each m up; {len(rows)} minutes in {len(set(stamps))} recordings"
    )


if __name__ == "__main__":
    if not sys.argv[1:]:
        sys.exit(__doc__)
    with multiprocessing.Pool(listen.JOBS) as pool:
        for name in sys.argv[2:] or [r for r, a in listen.ARRAYS.items() if a["depth"] > DEEP]:
            days = ["", *(m["from"] for m in listen.MOVED if m["recorder"] == name), "9"]
            for day, until in itertools.pairwise(days):
                print(f"{f'{name}+{day}' if day else name:20s} {stand(pool, sys.argv[1], name, day, until)}", flush=True)
