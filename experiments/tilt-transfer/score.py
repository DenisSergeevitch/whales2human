"""Rebuild within-coda direction comparisons from the pinned public tables."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

WEAR = {"119a": (697, 33363), "119b": (0, 31572), "090a": (0, 36851),
        "090b": (0, 26886), "091a": (0, 31504), "091b": (5373, 29500)}
DATES = {"119": 1870, "090": 1450, "091": None}
LINK = ROOT / "tools/coda-pairs.csv"
TIMES = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
SPEC = "S182C/clickspec.csv"
TYPE = "S58B/codasp.csv"


def sensor(tag):
    return f"S06/sw{14 if tag.startswith('119') else 15}_{tag}prh10.mat"


def verify(folder):
    expected = {name: h for h, name in (s.split(maxsplit=1) for s in
                (ROOT / "experiments/inputs.sha256").read_text().splitlines()
                if s and not s.startswith("#"))}
    paths = {folder / name: expected[name] for name in [TIMES, *map(sensor, WEAR)]}
    paths.update({
        folder / SPEC: "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60",
        folder / TYPE: "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
        LINK: "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"})
    for path, digest in paths.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong release: {path.name}")


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


@dataclass
class Call:
    line: int
    num: str
    rec: str
    rhythm: str
    gaps: np.ndarray
    marks: np.ndarray
    focal: bool
    masked: bool
    pose: tuple = ()
    overlap: bool = False
    change: float = 0
    level: float = 0


def read_calls(folder):
    types = {r["codanum"]: r["codatype"] for r in rows(folder / TYPE)}
    specs = defaultdict(dict)
    with (folder / SPEC).open(newline="") as stream:
        data = csv.reader(stream)
        hz = np.array(next(data)[2:], float)
        keep = (hz >= 1000) & (hz < 10000)
        assert np.array_equal(hz[keep], np.arange(5, 43) * 234.375)
        for num, k, *values in data:
            assert int(k) not in specs[num]
            specs[num][int(k)] = np.array(values, float)[keep]
    calls = defaultdict(list)
    for line, r in enumerate(rows(folder / TIMES), 2):
        tag = r["REC"][2:6]
        if tag not in WEAR:
            continue
        n, t, num = int(r["nClicks"]), float(r["TsTo"]), r["codaNUM2018"]
        gaps = np.array([r[f"ICI{k}"] or "nan" for k in range(1, min(n, 41))], float)
        masked = n > 41 or not np.isfinite(gaps).all()
        marks = t + (np.array([0, float(r["Duration"])]) if masked else np.r_[0, gaps.cumsum()])
        calls[tag].append(Call(line, num, r["REC"], types.get(num, ""), gaps,
                               marks, float(r["Focal"]) == 1, masked))
    return calls, specs, types, hz[keep] >= 5000


def compatible(x, y, limit):
    return len(x.gaps) == len(y.gaps) and max(abs(x.gaps-y.gaps)) <= limit


def pairs(day, sides):
    def search(offset):
        links = [(x, y) for x, y in product(*sides)
                 if abs(x.marks[0] - y.marks[0] - offset) < .5]
        counts = Counter(c.line for pair in links for c in pair)
        unique = [(x, y) for x, y in links if counts[x.line] == counts[y.line] == 1]
        return len(links), len(unique), [(x, y) for x, y in unique
                                        if len(x.gaps) >= 4 and compatible(x, y, .002)]

    if day == "091":
        a, b = [{int(c.num): c for c in side} for side in sides]
        return [(a[i], b[i+91]) for i in range(7564, 7570)
                if len(a[i].gaps) >= 4 and compatible(a[i], b[i+91], .002)]
    n, m, found = search(DATES[day])
    decoy = [len(search(DATES[day]+k)[2]) for k in range(-10, 11) if k]
    print(day, "starts/unique/gap", n, m, len(found), "decoy sum/max", sum(decoy), max(decoy))
    return found


def measure(c, others, table, high):
    lo, hi = WEAR[c.rec[2:6]]
    first, last = c.marks[[0, -1]]
    if first < lo or last > hi:
        return "wear"
    if c.rec[2:6] == "091a" and first <= 6450 and last >= 6414:
        return "skip"
    if c.masked or min(c.gaps) < .015 or sorted(table) != list(range(1, len(c.marks)+1)):
        return "incomplete"
    for other in others:
        if other is c or other.marks[0] > last+.002 or other.marks[-1] < first-.002:
            continue
        if other.masked or abs(c.marks[:, None]-other.marks).min() <= .002:
            return "collision"
        c.overlap |= other.marks[0] <= last and other.marks[-1] >= first
    power = np.array([table[k] for k in sorted(table)])
    if not np.isfinite(power).all() or power.min() <= 0:
        return "power"
    db = 10*np.log10(power)
    tilt = db[:, high].mean(axis=1) - db[:, ~high].mean(axis=1)
    c.change = tilt[-2:].mean() - tilt[:2].mean()
    c.level = (10*np.log10(power.sum(axis=1))).mean()
    return None


def stable(c, data, jumps, shift, save=False):
    lo = floor(10*c.marks[0]) + shift
    hi = ceil(10*c.marks[-1]) + shift
    if lo < 0 or hi >= len(data["p"]) or any(lo <= t*10 <= hi for t in jumps):
        return False
    span = slice(lo, hi+1)
    depth = data["p"][span]
    up = s06.unit(data["Aw"][span])
    east = s06.unit(np.cross(up, data["Mw"][span]))
    frames = np.stack((np.cross(east, up), east, up), axis=1)
    if save:
        c.pose = (frames[0].copy(), depth[0], lo, jumps)
    trace = (frames * frames[0]).sum(axis=(1, 2))
    return np.ptp(depth) <= 5 and np.all((trace-1)/2 >= np.cos(np.radians(15)))


def screen(day, folder, found, calls, specs, high, links):
    kept = []
    print(day, "candidates/double credit", len(found), sum(x.focal and y.focal for x, y in found))
    for x, y in found:
        if frozenset((x.line, y.line)) not in links:
            print("unlinked", x.num, y.num)
            continue
        flags = [measure(c, calls[c.rec[2:6]], specs[c.num], high) for c in (x, y)]
        if any(flags):
            print("excluded", x.num, y.num, flags)
        else:
            kept.append((x, y))

    eligible = {key: set() for key in ("main", "mag", "clock", "isolated", "noS10")}
    pose = {}
    for j, suffix in enumerate("ab"):
        path = folder / sensor(day+suffix)
        jumps = s06.jumps(s06.tag_of(path))
        for blame in ("acc", "mag"):
            data = s06.loadmat(path, variable_names=["Aw", "Mw", "p", "fs"],
                               repair=s06.KNOWN, blame=blame, squeeze_me=True)
            assert data["fs"] == 10
            for pair in kept:
                c = pair[j]
                pose[c.num, blame] = stable(c, data, jumps, 0, save=blame == "acc")
                if blame == "acc":
                    pose[c.num, "clock"] = all(stable(c, data, jumps, k) for k in range(-20, 21))
    for x, y in kept:
        if pose[x.num, "mag"] and pose[y.num, "mag"]:
            eligible["mag"].add(x.num)
        if not (pose[x.num, "acc"] and pose[y.num, "acc"]):
            print("pose exclusion", x.num, y.num)
            continue
        eligible["main"].add(x.num)
        if not (x.overlap or y.overlap):
            eligible["isolated"].add(x.num)
        if not (8516 <= int(x.num) <= 8532 and int(y.num) == int(x.num)+94):
            eligible["noS10"].add(x.num)
        if pose[x.num, "clock"] and pose[y.num, "clock"]:
            eligible["clock"].add(x.num)
        print(day, x.num, y.num, len(x.marks), f"{x.change:+.6f} {y.change:+.6f}",
              "miss" if x.change*y.change < 0 else "", *(k for k in eligible if x.num in eligible[k]))
    return {k: [p for p in kept if p[0].num in ids] for k, ids in eligible.items()}


def hit(x, y):
    return int(x.change * y.change > 0)


def similar(x, y):
    a, d, i, jumps = x.pose
    b, e, j, _ = y.pose
    return (abs(d-e) <= 5 and ((a*b).sum()-1)/2 >= np.cos(np.radians(15))
            and not any(min(i, j) <= t*10 <= max(i, j) for t in jumps))


def influence(events, edges):
    changes = {}
    for x, _ in events:
        rest = [(a-b)/2 for ids, a, b in edges if x.num not in ids]
        if rest:
            changes[x.num] = mean(rest)
    if changes:
        low = min(changes.values())
        print("delete range", low, max(changes.values()), "min at",
              [k for k, v in changes.items() if v == low])


def control(events, level, posture=False, delete=False):
    edges = []
    for left, right in combinations(events, 2):
        kinds = {c.rhythm for c in left + right}
        if len(kinds) != 1 or kinds & {"", "NOISE"}:
            continue
        if all(x.rec == y.rec and abs(x.marks[0]-y.marks[0]) <= 120
               and (not posture or similar(x, y))
               and compatible(x, y, .020) and (not level or abs(x.level-y.level) <= 3)
               for x, y in zip(left, right)):
            a, b = left
            c, d = right
            edges.append(({a.num, c.num}, hit(a, b)+hit(c, d), hit(a, d)+hit(c, b)))
    separate = any(not x[0] & y[0] for x, y in combinations(edges, 2))
    n = len(edges)*2
    wins = sum(r for _, r, _ in edges)
    swapped = sum(s for _, _, s in edges)
    if delete:
        influence(events, edges)
    print("pose" if posture else "level" if level else "rhythm", "edges/events/ties/disjoint2",
          len(edges), len(set().union(*(e[0] for e in edges))),
          sum(r == s for _, r, s in edges), separate, "right/swap/n", wins, swapped, n)
    return (wins/n, swapped/n) if n else (None, None)


def summarize(pairs, primary):
    events = [(x, y) for x, y in pairs if x.change*y.change != 0]
    strong = [(x, y) for x, y in events if min(abs(x.change), abs(y.change)) >= 1]
    wins = sum(hit(*p) for p in events)
    errors = [abs(x.change-y.change)/2 for x, y in events]
    print("calls/clicks/zero", len(pairs), sum(len(x.marks) for x, y in pairs),
          len(pairs)-len(events), "right/reverse", wins, len(events)-wins,
          "strong right/n", sum(hit(*p) for p in strong), len(strong),
          "over 1/max", sum(e > 1 for e in errors), round(max(errors, default=0), 4))
    if primary:
        control(events, True, posture=True)
    return (wins/len(events) if events else None, *control(events, False),
            *control(events, True, delete=primary))


def main(folder):
    verify(folder)
    calls, specs, types, high = read_calls(folder)
    links = {frozenset((int(r["line"]), int(r["other_line"])))
             for r in rows(LINK) if r["table"] == "S19A"}
    samples = {}
    for day in DATES:
        sides = [[c for c in calls[day+s] if c.num in specs and c.num in types] for s in "ab"]
        samples[day] = screen(day, folder, pairs(day, sides), calls, specs, high, links)
    for mode in samples["119"]:
        print(mode)
        scores = {}
        for day in DATES:
            print(day, end=" ")
            scores[day] = summarize(samples[day][mode], mode == "main")
        for skip in [None, *DATES]:
            columns = zip(*(v for day, v in scores.items() if day != skip))
            print("omit", skip, "agreement, rhythm vs swap, level vs swap",
                  *(round(mean(z), 5) if (z := [v for v in col if v is not None]) else "-"
                    for col in columns))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
