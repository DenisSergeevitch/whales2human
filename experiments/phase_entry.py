"""T02. Predict a marked return during an expected pause. See phase-entry-plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import log
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import xlrd

DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATE = "091b 097a 100b 115b 133b 134a".split()


class Call(NamedTuple):
    key: str
    clip: str
    tag: str
    start: float
    gaps: tuple
    b: bool

    @property
    def end(self):
        return self.start + sum(self.gaps)


def source(file, digest):
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError(file)
    return file


def read(s01, sheets):
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if name == "S01/sperm-whale-dialogues.csv":
            with source(s01, digest).open(newline="") as f:
                for n, r in enumerate(csv.DictReader(f), 2):
                    g = tuple(float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"])))
                    yield Call(str(n), r["REC"], r["REC"][2:6], float(r["TsTo"]),
                               g, r["Whale"] == "1")
        if not name.startswith("S04/"):
            continue
        path = source(sheets / Path(name).name, digest)
        if path.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        ws = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if not set(ws.col_values(1)[1:]) <= {0, 1}:
            print("unclear", path.name)
            continue
        for i in range(1, ws.nrows):
            t = [float(x) for x in ws.row_values(i)[4:] if x != ""]
            if t:
                yield Call(f"{path.stem}:{i+1}", path.stem, path.stem[2:6],
                           t[0], tuple(v-u for u, v in zip(t, t[1:])),
                           bool(ws.cell_value(i, 1)))


def select(rows):
    indexed, clips = defaultdict(list), defaultdict(list)
    for x in rows:
        indexed[x.tag[:3], len(x.gaps)].append(x)
    bad = {x.key for group in indexed.values() for x in group for y in group
           if x.tag != y.tag and all(abs(a-b) <= .002 for a, b in zip(x.gaps, y.gaps))}
    kept = set(DEV + LATE + ["140a", "140b", "143a"])
    for x in rows:
        if x.tag in kept:
            clips[x.clip].append(x)
    print("input", len(rows), "in clips", sum(map(len, clips.values())),
          "disputed all views", len(bad))
    return clips, bad


def landmarks(clips, bad, shift):
    counts = Counter()
    groups = defaultdict(list)
    for clip, calls in sorted(clips.items()):
        left, right = min(x.start for x in calls), max(x.end for x in calls)
        bs = sorted((x for x in calls if x.b), key=lambda x: x.start)
        others = [x for x in calls if not x.b]
        counts["B"] += len(bs)
        counts["first"] += bool(bs)
        for i, x in enumerate(bs[1:], 1):
            a = bs[i-1]
            t = x.end + 1
            gap = x.start - a.end
            nxt = bs[i+1] if i+1 < len(bs) else None
            cues = [y for y in others if t+shift-1 < y.start <= t+shift]
            if not 2 <= gap <= 15:
                counts["prior gap"] += 1
            elif any(z.end > a.start for z in bs[:i-1]) or (nxt and nxt.start <= t):
                counts["overlap/early"] += 1
            elif min(t-1, t+shift-1) < left or max(t+1, t+shift) > right:
                counts["edge"] += 1
            elif any(z.key in bad for z in [a, x] + cues) or (
                    nxt and nxt.start <= t+1 and nxt.key in bad):
                counts["disputed"] += 1
            else:
                lag = nxt.start-t if nxt and nxt.start <= t+1 else None
                groups[x.tag].append((x, gap, bool(cues), lag))
                counts["A" if cues else "control"] += 1
    print("shift", shift, dict(counts))
    return groups


def match(rows):
    peers = {x.key: (x, g, y) for x, g, cue, y in rows if not cue}
    for x, g, cue, y in sorted(rows, key=lambda r: (r[0].start, r[0].key)):
        if not cue:
            continue
        options = [(abs(log(g/h)), abs(sum(x.gaps)-sum(z.gaps)), key)
                   for key, (z, h, _) in peers.items()
                   if .5 <= g/h <= 2 and abs(sum(x.gaps)-sum(z.gaps)) <= .75]
        if options:
            z, _, w = peers.pop(min(options)[2])
            yield x.key, z.key, y, w


def contrast(groups):
    """Equal weight per date. Exact one-sided sign flips, exploratory."""
    if not groups:
        return "no pairs"
    means = [mean(g) for g in groups.values()]
    top = max(groups, key=lambda d: (len(groups[d]), d))
    other = [mean(g) for d, g in groups.items() if d != top]
    p = sum(sum(x*s for x, s in zip(means, signs)) >= sum(means)-1e-10
            for signs in product((-1, 1), repeat=len(means))) / 2**len(means)
    return (f"days={len(groups)} gain={mean(means):.6f} p={p:.6f} "
            f"omit={top} remaining={mean(other) if other else None}")


def run(groups):
    days, delayed = defaultdict(list), defaultdict(list)
    for tag in sorted(groups):
        day = tag[:3]
        rows = list(match(groups[tag]))
        for x, z, y, w in rows:
            print("pair", tag, x, z, y, w)
            days[day].append(int(y is not None)-int(w is not None))
            delayed[day].append(int((y or 0) > .1)-int((w or 0) > .1))
        print("tag", tag, len(rows), sum(y is not None for _, _, y, _ in rows),
              sum(w is not None for _, _, _, w in rows))
    for name, subset in [("development", DEV), ("later", LATE),
                         ("S01", DEV+LATE), ("May", ["140", "143"])]:
        keys = {t[:3] for t in subset}
        both = [{k: v for k, v in d.items() if k in keys} for d in (days, delayed)]
        print(name, sum(map(len, both[0].values())), *map(contrast, both))


if __name__ == "__main__":
    data, excluded = select(list(read(*map(Path, sys.argv[1:]))))
    for shift in (0, 3, -5):
        run(landmarks(data, excluded, shift))
