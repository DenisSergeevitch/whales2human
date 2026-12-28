"""Two whales that clicked in the same minute: python3 pairs.py makes the folder pairs from minutes. Needs only the standard library

Every study of neighbours works these out again, each in its own way. Only what cannot be read off `minutes` directly is here, and nothing is left out or judged."""

import collections
import csv
import gzip
import itertools
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def rows(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def pair(a, b):
    """side (degrees), angle (degrees), metres, deeper (m) of whale b as seen from a. The last two need depth and range of both"""
    side = (float(b["bearing"]) - float(a["bearing"]) + 180) % 360 - 180
    p, q, s = (math.radians(float(x)) for x in (a["height"], b["height"], side))
    angle = math.degrees(math.acos(max(-1, min(1, math.sin(p) * math.sin(q) + math.cos(p) * math.cos(q) * math.cos(s)))))
    if not all((a["depth"], a["range"], b["depth"], b["range"])):
        return f"{side:.1f}", f"{angle:.1f}", "", ""
    deeper, r, t = float(b["depth"]) - float(a["depth"]), float(a["range"]), float(b["range"])
    return f"{side:.1f}", f"{angle:.1f}", f"{math.sqrt(max(0, r * r + t * t - 2 * r * t * math.cos(s)) + deeper**2):.0f}", f"{deeper:.0f}"


def pairs(minutes):
    """One row for each two whales of a recording and each minute in which both clicked"""
    there = collections.defaultdict(list)
    for m in minutes:
        if int(m["clicks"]):
            there[m["recording"], int(m["minute"])].append(m)
    for (recording, minute), some in sorted(there.items()):
        for a, b in itertools.combinations(sorted(some, key=lambda m: int(m["whale"])), 2):
            yield recording, minute, a["whale"], b["whale"], *pair(a, b)


if __name__ == "__main__":
    (HERE / "pairs").mkdir(exist_ok=True)
    total = placed = 0
    for path in sorted((HERE / "minutes").glob("*.csv.gz")):
        lines = [",".join(map(str, r)) for r in pairs(rows(path))]
        text = "\n".join(["recording,minute,a,b,side,angle,metres,deeper", *lines]) + "\n"
        with (HERE / "pairs" / path.name).open("wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
            z.write(text.encode())
        total, placed = total + len(lines), placed + sum(not x.endswith(",,") for x in lines)
    print(f"{total} rows, {placed} of them with a distance")
