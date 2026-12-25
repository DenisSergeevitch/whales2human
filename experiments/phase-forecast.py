"""Conditional next-start forecasts from S19A and S04. No fitted constants."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from math import floor
from pathlib import Path
from random import Random
from statistics import mean

import xlrd

DEV = "061b 078a 085a 090a 106a 114b 119b".split()
LATER = "091b 097a 100b 103a 115b 133a 134a".split()
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass
class Call:
    tag: str
    file: str
    row: int
    bout: str
    voice: int
    start: float
    gaps: tuple
    bad: str = ""

    @property
    def day(self):
        return self.tag[:3]


def verify(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected version of {path.name}")


def dominica(path):
    verify(path, SOURCE)
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            n, voice = int(r["nClicks"]), int(r["Whale"])
            gaps = tuple(float(r[f"ICI{j}"]) for j in range(1, min(n, 41)))
            if (n > 41 or min(gaps) <= 0 or r["Focal"] not in ("1.0", "0.0")
                    or (voice == 1) != (r["Focal"] == "1.0")):
                voice = -1
            yield Call(r["Tag"][2:], r["REC"], i, r["Bout"], voice, float(r["TsTo"]), gaps)


def may(folder):
    manifest = Path(__file__).with_name("inputs.sha256")
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        path = folder / Path(name).name
        verify(path, digest)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            t = [float(x) for x in r[4:] if x != ""]
            if len(t) != r[0]:
                raise ValueError((name, i+1))
            voice = {1: 1, 0: 2}.get(r[1], -1)
            yield Call(path.stem[2:6], path.stem, i+1, "", voice, t[0],
                       tuple(b-a for a, b in pairwise(t)))


def similar(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x-y) <= .002000001 for x, y in zip(a.gaps, b.gaps))


def screen(calls):
    # Check disputed credits across all tags before choosing a view.
    focal = defaultdict(list)
    files = defaultdict(list)
    for c in calls:
        if c.voice == 1 and len(c.gaps) >= 3:
            focal[c.day, len(c.gaps)].append(c)
        files[c.file].append(c)
    for seq in files.values():
        seq.sort(key=lambda c: (c.start, c.row))
        marks = [round(c.start + sum(c.gaps[:j]), 9)
                 for c in seq for j in range(len(c.gaps)+1)]
        for c in seq:
            if c.voice < 1:
                c.bad = "role"
            elif c.voice == 1 and any(d.tag != c.tag and similar(c, d)
                                      for d in focal[c.day, len(c.gaps)]):
                c.bad = "disputed"
            elif not 2 <= len(c.gaps) <= 11:
                c.bad = "length"
            elif sum(abs(t-c.start) <= .002 for t in marks) > 1:
                c.bad = "near"
            elif min(c.gaps) <= .010:
                c.bad = "internal"
    return files


def forecast(x0, y0, x1, y1, x2):
    # x0 establishes alternation. Only completed periods enter the forecast.
    p = y1.start - y0.start
    q = x2.start - x1.start
    elapsed = x2.start - y1.start
    own = max(0, p - elapsed)
    lag = max(0, (p+q)/2 - elapsed)

    def rounded(n):
        step = q/n
        return step * floor(lag/step + .5)

    return own, lag, rounded(4), rounded(8), y1.start - x1.start


def trials(seq, counts):
    for i in range(4, len(seq)):
        history = seq[i-4:i+1]
        x = history[0]
        if x.voice < 2 or [c.voice for c in history] != [x.voice, 1, x.voice, 1, x.voice]:
            continue
        counts["prefix"] += 1
        if any(c.bad or c.bout != x.bout for c in history):
            counts["marks"] += 1
            continue
        if any(not .05 <= round(b.start-a.start, 9) <= 6 or similar(a, b)
               for a, b in pairwise(history)):
            counts["link"] += 1
            continue
        last_y, last_x = history[-2:]
        if last_y.start + sum(last_y.gaps) >= last_x.start:
            counts["unfinished"] += 1
            continue
        pred = forecast(*history)
        if i+1 == len(seq):
            counts["end"] += 1
            continue
        y = seq[i+1]
        lag = y.start - last_x.start
        if (y.bad or y.bout != x.bout or not .05 <= round(lag, 9) <= 6
                or similar(last_x, y)):
            counts["screened"] += 1
            continue
        if y.voice != 1:
            counts["other"] += 1
            continue
        counts["scored"] += 1
        yield y, 1000*lag, [1000*v for v in pred], i+1, 250*(last_x.start-history[2].start)


def report(name, data, tags, details, review):
    counts = Counter()
    errors = defaultdict(list)
    used = set()
    windows = []
    for seq in data.values():
        if seq[0].tag not in tags:
            continue
        previous = -6
        for y, target, pred, end, step in trials(seq, counts):
            # Sorted six-mark windows overlap iff their endpoints differ by < 6.
            if end-previous >= 6:
                cluster = (y.file, end)
            previous = end
            windows.append(Window(y.day, cluster, target, pred[1], pred[2], step))
            used.add(y.file)
            errors[y.day].append([abs(t-target) for t in pred])
            if details:
                print("event", y.file, y.row, target, *pred)
    print(name, dict(counts), "files", len(used))
    daily = {d: list(map(mean, zip(*v))) for d, v in sorted(errors.items())}
    for d, values in daily.items():
        print(d, len(errors[d]), *(round(x, 2) for x in values))
    largest = max(daily, key=lambda d: len(errors[d]))

    def average(days):
        return [round(mean(daily[d][j] for d in days), 2) for j in range(5)]

    print("own, midpoint, quarter, eighth, prior lag (ms)", average(daily))
    print("omit", largest, average(daily.keys() - {largest}))
    print("eighth follow-up excluding 091", average(daily.keys() - {"091"}))
    diffs = {d: v[2]-v[1] for d, v in daily.items()}
    loo = [mean(v for d, v in diffs.items() if d != omit) for omit in daily]
    print("quarter minus midpoint, omit one date", round(min(loo), 2), round(max(loo), 2))
    if review:
        controls(windows)


@dataclass
class Window:
    day: str
    cluster: tuple
    target: float
    lag: float
    rounded: float
    step: float  # Q/4 in ms


def noise_loss(w):
    """Expected absolute error after uniform +/- half-step noise and flooring."""
    lo, hi = w.lag - w.step/2, w.lag + w.step/2
    a, b = lo - w.target, hi - w.target
    # Below zero the error is constant, so subtract that triangular excess.
    return (b*abs(b) - a*abs(a) - min(0, lo)**2) / (2*w.step)


def controls(windows):
    sizes = Counter(w.cluster for w in windows)
    days = Counter(w.day for w in windows)
    groups = Counter()
    for day, cluster in {(w.day, w.cluster) for w in windows}:
        groups[day] += 1
    print("clusters", len(sizes), "by day", sorted(groups.items()),
          "additional overlapping windows", len(windows)-len(sizes))
    for equal_clusters in (False, True):
        weights = [1 / (len(days) * (groups[w.day]*sizes[w.cluster]
                   if equal_clusters else days[w.day])) for w in windows]
        errors = [sum(a * abs(getattr(w, field)-w.target)
                      for a, w in zip(weights, windows)) for field in ("lag", "rounded")]
        print("cluster" if equal_clusters else "window", "within date",
              "continuous and anchored", *(round(e, 3) for e in errors))
        if not equal_clusters:
            anchored = errors[1]
            expected = sum(a * noise_loss(w) for a, w in zip(weights, windows))
            print("exact random mean", round(expected, 3), "increase", round(expected-errors[0], 3))
            for unit in ("cluster", "day", "window"):
                simulate(windows, weights, unit, anchored, expected)


def simulate(windows, weights, unit, anchored, expected):
    # Reset for each comparison so each sample is reproducible in isolation.
    rng = Random(409)
    keys = {}
    terms = []
    for i, (w, weight) in enumerate(zip(windows, weights)):
        key = i if unit == "window" else getattr(w, unit)
        j = keys.setdefault(key, len(keys))
        terms.append((j, w.lag/w.step, w.step, w.target, weight))
    draws = []
    for _ in range(20000):
        u = [rng.random() for _ in keys]
        score = 0
        for j, x, step, target, weight in terms:
            grid = floor(x-u[j]+.5) + u[j]
            score += weight * abs(max(0, step*grid)-target)
        draws.append(score)
    draws.sort()
    print(unit, "null 2.5/50/97.5", *(round(draws[k], 3) for k in (499, 9999, 19499)),
          "at or below", sum(x <= anchored for x in draws), "of", len(draws),
          "mean minus exact", round(mean(draws)-expected, 3))


def alternatives(files, sheets):
    complete = [seq for seq in sheets.values() if all(c.voice > 0 for c in seq)]
    print("May sheets", len(sheets), "complete", len(complete), "both roles",
          sum(len({c.voice for c in seq}) == 2 for seq in complete))
    skip = {"sw140b_Coda_27", "sw143a_Coda_8"}
    for label, records, tags, omitted in (
        ("119a", files, (set(DEV)-{"119b"}) | {"119a"}, set()),
        ("no 140a", sheets, {"140b", "143a"}, set()),
        ("no 27 or 8", sheets, {"140a", "140b", "143a"}, skip),
        ("both cuts", sheets, {"140b", "143a"}, skip),
    ):
        by_day = defaultdict(list)
        counts = Counter()
        for f, seq in records.items():
            if seq[0].tag in tags and f not in omitted:
                for y, target, pred, _, _ in trials(seq, counts):
                    by_day[y.day].append([abs(v-target) for v in pred[1:3]])
        print(label, counts["scored"], "windows", len(by_day), "dates",
              *(round(mean(mean(v[k] for v in rows) for rows in by_day.values()), 2)
                for k in range(2)))


def example(seq):
    # Selected after seeing the data. These fractions use a future start.
    times = {c.row: c.start for c in seq}
    for i in (788, 790, 792, 794):
        phase = (times[i]-times[i-1]) / (times[i+1]-times[i-1])
        print("retrospective", i, round(100*phase, 4))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("sheets", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--review", action="store_true", help="Replay random grids and selection checks")
    args = parser.parse_args()
    files = screen(dominica(args.csv))
    if args.details:
        example(files["sw061b00"])
    sheets = screen(may(args.sheets))
    report("development", files, DEV, args.details, args.review)
    report("later", files, LATER, args.details, args.review)
    report("May", sheets, ["140a", "140b", "143a"], args.details, args.review)
    if args.review:
        alternatives(files, sheets)
