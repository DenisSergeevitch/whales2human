"""How far does a recorder lean? From ships, where the echoes of whales are too few to tell.

  python3 ships_lean.py [FOLDER]     FOLDER holds ships-heard.csv.gz, ships-passed.csv.gz, recorders.csv and, if a recorder moved, moved.csv. Without it: the 32 recorders of this folder

How high the sound of a ship comes in depends on its distance. What goes round with its bearing is the lean: on one side ships seem too low, on the other too high. We fit both at
once: four heights for ships at 0.7, 2, 6 and 25 times the depth of the recorder, with straight lines between them, and the vertical. The error comes from leaving out one ship after
the other. The leans in recorders.csv come from clicks and their echoes (place.py) and are only printed beside it.

Rule, written before any ship was heard in the Gulf of Maine: the lean of the ships is used if its error is 4 degrees or less and it is at least twice its error. Otherwise the recorder
counts as upright, which means that we do not know. On a slope the sea floor does the same as a lean, because sound comes in steeper from the deep side. There it takes several years of
recorders at one place to tell the two apart."""

import collections
import csv
import gzip
import pathlib
import sys

import numpy as np
from scipy.optimize import least_squares

AGREE, FEW, SHIPS = 0.65, 8, 5  # as in ships.py; directions in a recording; ships
FAR = np.log([0.7, 2, 6, 25])  # distance over depth
LARGEST, TIMES = 4.0, 2.0  # degrees; lean over error


def read(folder):
    """For each recorder its passages: ship, recording, directions in which it was heard, distance (m)"""
    heard, passed, out = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for name, into, columns in (("heard", heard, ("second", "x", "y", "up", "agree")), ("passed", passed, ("second", "east", "north", "ship"))):
        with gzip.open(folder / f"ships-{name}.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                into[r["recorder"], r["recording"]].append([float(r[k]) for k in columns])
    for (recorder, recording), rows in heard.items():
        d, w = np.array(rows), np.array(passed[recorder, recording])
        d = d[(d[:, 4] > AGREE) & (d[:, 0] > w[0, 0]) & (d[:, 0] < w[-1, 0])]
        if len(d) >= FEW:
            away = np.hypot(*(np.interp(d[:, 0], w[:, 0], w[:, k]) for k in (1, 2)))
            out[recorder].append((int(w[0, 3]), recording, d[:, 1:4] / np.linalg.norm(d[:, 1:4], axis=1)[:, None], away))
    return out


def upright(a, b):
    return np.array([a, b, np.sqrt(max(1 - a * a - b * b, 1e-6))])


def fit(some, deep):
    """Two parts of the vertical, and the heights at the four distances"""
    data = [(u, np.interp(np.log(away / deep), FAR, np.arange(4))) for *_, u, away in some]
    first = np.degrees(np.arctan2(1, np.exp(FAR))) + 2  # straight from the surface, and a little more. A weak vote where no ship was

    def cost(v):  # a recording counts like 12 directions of 4 degrees each, however long it is
        up = upright(*v[:2])
        misses = [(np.degrees(np.arcsin(np.clip(u @ up, -1, 1))) - np.interp(k, np.arange(4), v[2:])) / 4 * np.sqrt(12 / len(u)) for u, k in data]
        return np.concatenate([*misses, (v[2:] - first) / 10])

    begin = [(a, b, *first) for a, b in ((0, 0), (0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2))]
    return min((least_squares(cost, v, loss="cauchy", x_scale=[0.05, 0.05, 3, 3, 3, 3]) for v in begin), key=lambda s: s.cost).x


def lean(some, deep):
    """Lean, the bearing towards which the true vertical lies, error, heights at the four distances"""
    ships = sorted({p[0] for p in some})
    v, n = fit(some, deep), len(ships)
    without = np.array([fit([p for p in some if p[0] != s], deep)[:2] for s in ships])
    error = np.degrees(np.sqrt((n - 1) / n * ((without - without.mean(0)) ** 2).sum()))
    return np.degrees(np.arcsin(np.hypot(v[0], v[1]))), np.degrees(np.arctan2(v[1], v[0])), error, v[2:]


def times(folder, r):
    """The days from which a recorder leaned another way: from, until, lean, toward"""
    moved = folder / "moved.csv"
    late = [m for m in csv.DictReader(moved.read_text().splitlines()) if m["recorder"] == r["recorder"]] if moved.exists() else []
    begin = [("", r["lean"] or 0, r["toward"] or 0), *((m["from"], m["lean"], m["toward"]) for m in late)]
    return [(day, end, float(a), float(b)) for (day, a, b), end in zip(begin, [*(m["from"] for m in late), "9"], strict=True)]


if __name__ == "__main__":
    folder = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
    passages = read(folder)
    for r in csv.DictReader((folder / "recorders.csv").read_text().splitlines()):
        for day, end, known, toward in times(folder, r):
            some = [p for p in passages.get(r["recorder"], ()) if day <= p[1][:8] < end]
            name, ships = r["recorder"] + (f"+{day}" if day else ""), len({p[0] for p in some})
            if ships < SHIPS:
                print(f"{name:21s} {ships:2d} ships, too few", flush=True)
                continue
            a, b, error, heights = lean(some, float(r["depth_m"]))
            cosine = np.dot(
                *(upright(np.sin(np.radians(x)) * np.cos(np.radians(y)), np.sin(np.radians(x)) * np.sin(np.radians(y))) for x, y in ((a, b), (known, toward)))
            )
            print(
                f"{name:21s} {ships:2d} ships, {len(some):2d} recordings: {a:4.1f} toward {b:4.0f}, error {error:4.1f}, {'use' if error <= LARGEST and a >= TIMES * error else '-  '}",
                f"| recorders.csv {known:4.1f} toward {toward:4.0f}, apart {np.degrees(np.arccos(min(cosine, 1))):4.1f} | heights {' '.join(f'{h:.0f}' for h in heights)}",
                flush=True,
            )
