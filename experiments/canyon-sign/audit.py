"""Reconstruct #2615 opportunities in rest2018 and invert the published sine."""
import argparse
import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from datetime import datetime, timezone
from functools import cache
from itertools import pairwise
from math import hypot, isfinite
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "gulf-pace"
OFFSETS = (-25, 50, 75)
CENTERS = (-60, 0, 60, 90, 120)


def read(name):
    with (gzip.open if name.endswith(".gz") else open)(TABLES / name, "rt", newline="") as src:
        yield from csv.DictReader(src)


def load():
    pins = dict(line.split()[::-1] for line in (ROOT / "gulf-slowing.sha256").read_text().splitlines())
    for name in ("inputs.csv", "whales-rest2018.csv", "minutes-rest2018.csv.gz", "pairs-rest2018.csv"):
        if hashlib.sha256((TABLES / name).read_bytes()).hexdigest() != pins[name]:
            raise ValueError(f"Unmatched digest: {name}")
    files = sorted(Path(r["file"]).stem[5:] for r in read("inputs.csv")
                   if r["file"].startswith("shru_2018/boem_ngomexpam_shru_2018_canyon/"))
    starts = [int(datetime.strptime(f, "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp())
              for f in files]
    clocks = {f: (s, min(s + 13740, end))
              for f, s, end in zip(files, starts, starts[1:] + [starts[-1] + 13740])}
    names = {int(r["whale"]): r["file"] for r in read("whales-rest2018.csv")}
    tracks = defaultdict(lambda: defaultdict(dict))
    for r in read("minutes-rest2018.csv.gz"):
        b, t = int(r["whale"]), int(r["time"])
        tracks[names[b]][b][t] = round(float(r["interval"]) * 10000), round(float(r["sine"]) * 1000)
    screened = set()
    for r in read("pairs-rest2018.csv"):
        repeat, twin = float(r["repeats"]), float(r["twin"])
        if isfinite(repeat) and isfinite(twin) and repeat <= .20 and twin <= .25:
            screened.add(frozenset((int(r["whale"]), int(r["other"]))))
    return clocks, tracks, screened


def history(rows, start, c):
    times = sorted(t for t in rows if t <= c)
    if times[0] < start + 60 or len(times) < 8 or c - times[0] < 480 or any(rows[t][0] <= 0 for t in times):
        return None
    blocks = []
    for end in (c, c - 120, c - 240):
        gaps = [rows[t][0] for t in (end, end - 60) if t in rows]
        if not gaps:
            return None
        blocks.append(median(gaps))
    n, last = 0, start - 60
    for t in times:
        if t - last >= 60:
            last = t
            n += 1
    cue = (blocks[0] > blocks[1]) - (blocks[0] < blocks[1])
    return n, cue, {t: rows[t][1] for t in times if t >= c - 300}


def select(tracks, start, c, drops):
    heard = {}
    for k, rows in tracks.items():
        if c in rows:
            h = history(rows, start, c)
            if h is None:
                drops["history"] += 1
            else:
                heard[k] = h
    for b in sorted(heard):
        n, _, y = heard[b]
        if n < 13:
            drops["short"] += 1
            continue
        options = defaultdict(list)
        for a, (_, cue, x) in heard.items():
            shared = x.keys() & y.keys()
            if a != b and len(shared) >= 5 and all(abs(x[t] - y[t]) >= 80 for t in shared):
                options[len(shared), abs(x[c] - y[c]), -x[c]].append((a, cue))
        if not options or len(options[max(options)]) != 1:
            drops["partner"] += 1
            continue
        a, cue = options[max(options)][0]
        yield b, a, cue


def weighted(r, z):
    base = hypot(r, 200 - z)
    q = [(hypot(r, 200 + d - z) - base) / d for d in OFFSETS]
    return sum(d*d*v for d, v in zip(OFFSETS, q)) / 8750, median(q)


@cache
def depth(r, sine):
    """Shallow limit, point estimate and deep limit, or no valid inversion."""
    roots = []
    for target in ((sine + .5)/1000, sine/1000, (sine - .5)/1000):
        lo, hi = 10., 330.
        if not weighted(r, lo)[0] >= target >= weighted(r, hi)[0]:
            return None
        for _ in range(55):
            mid = (lo + hi) / 2
            if weighted(r, mid)[0] > target:
                lo = mid
            else:
                hi = mid
        z = (lo + hi) / 2
        full, middle = weighted(r, z)
        if abs(full - middle) >= .03 or abs(full - target) > 1e-9:
            return None
        roots.append(z)
    return roots


def change(first, last):
    # Positive depth change means down. Equal limits cannot give a strict sign.
    return (last[0] > first[2]) - (last[2] < first[0])


def audit(sines, r, speeds=(-1, 0, 1)):
    paths = []
    for speed in speeds:
        path = [depth(r + speed * max(0, t - 60), s) for t, s in zip(CENTERS, sines)]
        if None in path:
            return "geometry", None
        for (u, v), (x, y) in zip(pairwise(CENTERS), pairwise(path)):
            if max(y[2] - x[0], x[2] - y[0]) > 2 * (v - u):
                return "speed", None
        paths.append(path)
    near, fixed, far = [change(p[2], p[4]) for p in paths]
    status = "tie" if not fixed else "reversal" if near * far == -1 else "other"
    return status, paths


def summary(rows):
    return sum(row["status"] == "reversal" for row in rows), len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    clocks, tracks, screened = load()
    drops = Counter()
    cases = []
    for file in sorted(tracks):
        start, end = clocks[file]
        for c in range(start + 30, end - 719, 300):
            for b, a, cue in select(tracks[file], start, c, drops):
                x = tracks[file][b]
                sines = [x[c + t][1] if c + t in x else None for t in CENTERS]
                cases.append((file, c, b, a, cue, sines))
    print("files with tracks", len(tracks), "tracks", sum(map(len, tracks.values())))
    print("excluded", dict(drops), "selected", len(cases))
    for r in (500, 1000):
        valid, counts, controls = [], Counter(), 0
        for file, c, b, a, cue, sines in cases:
            row = dict(file=file, center=c, B=b, A=a, cue=cue, sines=sines,
                       screened=frozenset((a, b)) in screened)
            if sines[0] is None:
                status = "prior"
            elif None in sines:
                status = "followup"
            else:
                status, paths = audit(sines, r)
                if paths:
                    row["prior"] = change(paths[1][0], paths[1][1])
                    row["steps"] = [round(p[4][1] - p[2][1], 6) for p in paths]
                    valid.append(row)
                    controls += audit(sines, r, (0, 0, 0))[0] == "reversal"
            row["status"] = status
            counts[status] += 1
            if args.cases:
                print(r, row)
        print(r, "m", dict(counts), "reversals / feasible", summary(valid), "fixed control", controls)
        print("files, B, ordered pairs", len({v["file"] for v in valid}), len({v["B"] for v in valid}),
              len({(v["B"], v["A"]) for v in valid}))
        for key in ("cue", "prior", "screened"):
            print(key, {k: summary([v for v in valid if v[key] == k]) for k in sorted({v[key] for v in valid})})
        days = defaultdict(list)
        for v in valid:
            days[v["file"][:9]].append(v)
        print("days", {day: summary(group) for day, group in days.items()})
        if days:
            largest = min(days, key=lambda d: (-len(days[d]), d))
            print("omit", largest, summary([v for v in valid if v["file"][:9] != largest]))
        witness = next((v for v in valid if v["status"] == "reversal"), None)
        if witness:
            print("first", witness)
            for path in audit(witness["sines"], r)[1]:
                print("depths", [round(x[1], 4) for x in path],
                      "net bounds", round(path[4][0] - path[2][2], 4), round(path[4][2] - path[2][0], 4))

        checked = next((v for v in valid if v["status"] == "reversal" and v["screened"]), None)
        if checked:
            print("first screened reversal", checked)


if __name__ == "__main__":
    main()
