"""T-4091. Build the opportunity list without reading any movement values."""

import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations
from math import isfinite
from pathlib import Path
from statistics import median

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
S19 = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PAIRS = ROOT / "tools/coda-pairs.csv"
PAIR_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
EPS = 1e-10
MAIN = ("119", "090", "091")
# Alphabetical order within a pair, a clock minus the other clock.
OFFSETS = {"119": 1870.1607, "078": 2466.8383, "090": 1449.7150, "091": 2000.2020}
END = {"119a": 33440, "119b": 31580, "078a": 35570, "078c": 36143,
       "090a": 36851, "090b": 32480, "091a": 31520, "091b": 29540}


def checked(directory, key):
    pins = dict(line.split()[::-1] for line in
                (ROOT / "experiments/inputs.sha256").read_text().splitlines())
    path = directory / key
    with path.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != pins[key]:
            raise ValueError(f"Different release of {key}")
    return path


def mat(tag):
    return "S06/sw" + ("14_" if tag[:3] == "119" else "15_") + tag + "prh10.mat"


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    focal: int
    role: str
    bout: str
    clicks: tuple
    gaps: tuple
    pulse: float

    @property
    def first(self):
        return self.clicks[0]

    @property
    def last(self):
        return self.clicks[-1]


@dataclass(frozen=True)
class Event:
    a: Mark
    b: Mark
    strict: bool
    isolated: bool

    @property
    def day(self):
        return self.b.tag[:3]

    @property
    def issue(self):
        return self.b.last + 1


def marks(directory):
    by_line, by_tag = {}, defaultdict(list)
    with checked(directory, S19).open(encoding="utf-8-sig", newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            tag = row["Tag"].removeprefix("sw")
            if tag not in END:
                continue
            n = int(row["nClicks"])
            gaps = tuple(float(row[f"ICI{k}"]) for k in range(1, n))
            pulses = [float(row[f"IPI{k}"]) for k in range(1, n + 1)]
            valid = [x for x in pulses if 1 <= x <= 8]
            t = float(row["TsTo"])
            rec = Mark(i, tag, int(float(row["Focal"])), row["Whale"], row["Bout"],
                       tuple(t + dt for dt in accumulate(gaps, initial=0.0)), gaps,
                       median(valid) if len(valid) >= 3 else float("nan"))
            by_line[i] = rec
            by_tag[tag].append(rec)
    return by_line, by_tag


def edges():
    data = PAIRS.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != PAIR_SHA:
        raise ValueError("Expected the T-3074 list pinned in plan.md")
    return [r for r in csv.DictReader(data.decode().splitlines()) if r["table"] == "S19A"]


def contrast(gaps):
    g = np.asarray(gaps)
    return np.abs(np.diff(g)).mean() / pair_gap(g) - 1


def pair_gap(g):
    return np.mean([abs(u - v) for u, v in combinations(g, 2)])


def covered(m):
    lo, hi = m.first - 34, m.last + 10
    if lo < 0 or hi >= END[m.tag]:
        return False
    if m.tag == "091a" and lo <= 6432 <= hi or m.tag == "078c" and hi >= 16346:
        return False
    faults = [(0, 2.2)]
    if m.tag == "119b":
        faults += [(1020.2, 1022.3), (2818.8, 2820.8)]
    if m.tag == "078a":
        faults += [(3998.1, 4000.1)]
    return not any(lo <= end and hi >= start for start, end in faults)


def competition(m, stream):
    marks_near = [t for r in stream if r.line != m.line for t in r.clicks
                  if m.first - .002 - EPS <= t <= m.last + .002 + EPS]
    shared = any(abs(x - y) <= .002 + EPS for x in m.clicks for y in marks_near)
    return shared, all(t < m.first or t > m.last for t in marks_near)


def reference(m, stream):
    past = [r.pulse for r in stream if r.focal and r.last < m.first - 1
            and isfinite(r.pulse)]
    return median(past) if len(past) >= 3 else float("nan")


def flags(a, b, by_tag):
    sa, sb = by_tag[a.tag], by_tag[b.tag]
    ca, ia = competition(a, sa)
    cb, ib = competition(b, sb)
    ra, rb = reference(a, sa), reference(b, sb)
    strict = all(abs(v - ra) < abs(v - rb) for v in (a.pulse, b.pulse))
    return ca or cb, strict, ia and ib


def classify(edge, degree, records, streams):
    i, j = int(edge["line"]), int(edge["other_line"])
    if i not in records or j not in records:
        return "outside"
    x, y = sorted([records[i], records[j]], key=lambda m: m.tag)
    if x.tag[:3] != y.tag[:3] or x.tag == y.tag:
        return "outside"
    if int(edge["part"]) or degree[i] != 1 or degree[j] != 1:
        return "partial or multiple"
    if x.focal == y.focal:
        return "both focal" if x.focal else "neither focal"
    a, b = (x, y) if x.focal else (y, x)
    if a.role != "1" or b.role in ("", "1"):
        return "role"
    n = len(x.clicks)
    if n != len(y.clicks) or not 5 <= n <= 41 or int(edge["together"]) != n:
        return "count or incomplete"
    if (any(not isfinite(t) or t < .015 - EPS for t in x.gaps + y.gaps)
            or any(abs(u - v) > .002 + EPS for u, v in zip(x.gaps, y.gaps))
            or len(set(x.gaps)) < 2 or len(set(y.gaps)) < 2):
        return "gaps"
    clock = OFFSETS[x.tag[:3]]
    if any(abs(u - v - clock) > .2 + EPS for u, v in
           [(x.first, y.first), (x.last, y.last)]):
        return "clock"
    shared, strict, isolated = flags(a, b, streams)
    if shared:
        return "shared click"
    if not abs(a.pulse - b.pulse) <= .1 + EPS:
        return "pulse"
    if not (covered(a) and covered(b)):
        return "coverage"
    return Event(a, b, strict, isolated)


def cohort(directory):
    records, streams = marks(directory)
    table = edges()
    degree = Counter(int(e[k]) for e in table for k in ("line", "other_line"))
    exclusions, eligible = Counter(), []
    for edge in table:
        result = classify(edge, degree, records, streams)
        if isinstance(result, Event):
            eligible.append(result)
        else:
            exclusions[result] += 1
    last, chosen = {}, []
    for e in sorted(eligible, key=lambda e: (e.issue, e.b.line)):
        if e.issue - last.get(e.b.tag, -1e6) < 8 - EPS:
            exclusions["overlap"] += 1
        else:
            last[e.b.tag] = e.issue
            chosen.append(e)
    print(f"{len(table)} links. First exclusions {dict(exclusions)}")
    for day in (*MAIN, "078"):
        rows = [e for e in chosen if e.day == day]
        print(day, sum(e.day == day for e in eligible), "eligible,", len(rows), "kept,",
              sum(e.strict for e in rows), "stricter credit,",
              sum(e.isolated for e in rows), "isolated")
    return sorted(chosen, key=lambda e: e.b.line), streams


if __name__ == "__main__":
    import sys

    cohort(Path(sys.argv[1]))
