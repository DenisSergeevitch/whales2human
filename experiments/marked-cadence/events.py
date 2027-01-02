"""One opportunity per marked return. See plan.md and record.md."""
import csv
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import accumulate
from math import log
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

from inputs import S01, S19A, checked, sensor

# Same clock and buffers as #642. These flags are not attachment certificates.
OFF = dict(zip("106a 114b 119a 061b 078a 085a".split(),
               (30655, 23390, 33470, 26830, 35600, 34260), strict=True))
# Other tag minus primary seconds from #244. Retrospective audit only.
OFFSETS = {"119a": ("119b", "-1870.161"), "078a": ("078c", "-2466.838"),
           "090a": ("090b", "-1449.715"), "133a": ("133b", "-109.238")}


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: int
    time: D
    marks: tuple
    gaps: tuple
    complete: bool
    pulse: D | None


def read(root, tags):
    data = defaultdict(list)
    days = {t[:3] for t in tags}
    with checked(root, S19A).open(encoding="utf-8-sig", newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            tag = row["Tag"][2:]
            if tag[:3] not in days:
                continue
            rec, start = row["REC"], D(row["TsTo"])
            role = int(row["Whale"]) if row["Focal"] else 0
            valid = ((role == 1 and row["Focal"] == "1.0" and row["IDN"] != "0")
                     or (role > 1 and row["Focal"] == "0.0" and row["IDN"] == "0")
                     or (tag == "133b" and not role))
            if not valid or not rec.startswith("sw" + tag):
                raise ValueError(f"Check tag or source at line {i}")
            n = int(row["nClicks"])
            gaps = []
            for j in range(1, min(n, 41)):
                gap = D(row[f"ICI{j}"] or 0)
                if gap <= 0:
                    break
                gaps.append(gap)
            marks = tuple(accumulate(gaps, initial=start))
            ipi = [D(row[f"IPI{j}"] or 0) for j in (1, 2, 3)]
            ipi = [p for p in ipi if 0 < p < 65535]
            pulse = median(ipi) if len(ipi) >= 2 and len(marks) >= 3 else None
            data[tag].append(Call(i, rec, role, start, marks, tuple(gaps), len(marks) == n, pulse))
    return {t: sorted(cs, key=lambda a: (a.time, a.line)) for t, cs in data.items()}


def original_roles(root):
    roles = defaultdict(list)
    with checked(root, S01).open(encoding="utf-8-sig", newline="") as src:
        for row in csv.DictReader(src):
            tag = row["REC"][2:6]
            t = D(row["TsTo"]) - (D("7446.3355") if tag == "133a" else 0)
            roles[tag, t].append(int(row["Whale"]))
    return roles


def audit(tag, all_calls):
    """Report source ambiguity. No link, pulse or dispute informs the forecast."""
    calls = all_calls[tag]
    other = [c for t, cs in all_calls.items() if t != tag and t[:3] == tag[:3]
             for c in cs if c.complete and c.role == 1]

    def match(a, b):
        return (a.complete and b.complete and len(a.gaps) == len(b.gaps)
                and all(abs(x-y) <= D(".002") for x, y in zip(a.gaps, b.gaps)))

    disputed = {a.line for a in calls if a.role == 1 and any(match(a, b) for b in other)}
    pulse = {}
    refs = [(a.marks[2], a.pulse) for a in calls if a.role == 1 and a.pulse is not None]
    for a in calls:
        past = [p for t, p in refs if t < a.time]
        if len(past) >= 10 and a.pulse is not None:
            pulse[a.line] = "near" if abs(a.pulse - median(past)) <= D(".10") else "far"
    links = {}
    if tag in OFFSETS:
        peer, offset = OFFSETS[tag]
        pairs = [(a, b) for a in calls for b in all_calls[peer] if match(a, b)]
        for shift in (-10, 0, 10):
            candidates = [(a, b) for a, b in pairs if abs(b.time-a.time-D(offset)-shift) <= D(".5")]
            degree = Counter(x.line for pair in candidates for x in pair)
            for a, b in candidates:
                if degree[a.line] != 1 or degree[b.line] != 1:
                    status = "ambiguous"
                elif b.role == 1:
                    status = "wearer-conflict" if any(match(b, c) for c in calls if c.role == 1) else "wearer"
                else:
                    status = "other" if b.role else "unassigned"
                links[a.line, shift] = status
    return disputed, pulse, links


class Track:
    def __init__(self, path, tag):
        keys = ["head", "pitch", "roll", "p"]
        data = loadmat(path, variable_names=keys+["fs"], squeeze_me=True)
        self.fs = D(str(data["fs"]))
        if self.fs != (D("12.5") if tag == "134a" else 10):
            raise ValueError("Check sampling rate")
        a = np.column_stack([data[k] for k in keys]).astype(float)
        stop = len(a) - int(60 * self.fs)
        if tag in OFF:
            stop = min(stop, int((OFF[tag]-30) * self.fs))
        self.data = a[:stop]

    def samples(self, start, end):
        i, j = int(start*self.fs), int(end*self.fs)
        if start < 0 or j >= len(self.data):
            return None
        a = self.data[i:j+1]
        return a if np.isfinite(a).all() else None

    def rates(self, a):
        # Consecutive two-second path lengths. A reversal adds distance.
        r = Rotation.from_euler("ZYX", a[:, :3] * [1, -1, 1])
        step = np.degrees((r[:-1].inv() * r[1:]).magnitude())
        return np.log1p(step.reshape(-1, int(2*self.fs)).sum(axis=1)/2)

    def motion(self, end):
        a = self.samples(end-10, end)
        if a is None:
            return None
        z = a[-1, 3]
        return (*self.rates(a), z, a[-1, 1], (z-a[-1-int(2*self.fs), 3])/2, (z-a[0, 3])/10)

    def target(self, start):
        a = self.samples(start, start+2)
        return None if a is None else self.rates(a)[0]


def contested(triple, marks, radius):
    # Each tested mark is at most w+0.95. Even at 20 ms the search
    # stops before the decision. Include other roles and other excerpts.
    for a in triple:
        for t in a.marks[:3]:
            i = bisect_left(marks, (t-radius,))
            while i < len(marks) and marks[i][0] <= t+radius:
                if a.line != marks[i][1]:
                    return True
                i += 1
    return False


@dataclass(frozen=True)
class Issue:
    triple: tuple
    beat: bool
    x: tuple
    close: bool
    disjoint: bool
    own: tuple


def issue(calls, track, flow):
    """Chronological decisions. No later exclusion can free a slot."""
    times = [c.time for c in calls]
    marks = sorted((t, c.line) for c in calls for t in c.marks)
    streams = defaultdict(list)
    used = set()
    last = -100
    for w in calls:
        if w.role <= 1:
            continue
        flow["incoming"] += 1
        stream = streams[w.rec, w.role]
        stream.append(w)
        if len(stream) < 3:
            flow["no-pair"] += 1
            continue
        triple = tuple(stream[-3:])
        u, v, _ = triple
        g, h = v.time-u.time, w.time-v.time
        if not (2 <= g <= 8 and 2 <= h <= 8):
            flow["wait"] += 1
            continue
        beat = abs(h-g) <= D(".6")
        if any(len(c.gaps) < 2 or min(c.gaps[:2]) < D(".01") or
               sum(c.gaps[:2]) > D(".95") for c in triple):
            flow["prefix"] += 1
            continue
        if contested(triple, marks, D(".005")):
            flow["competition"] += 1
            continue
        t = w.time
        if track.samples(t-16, t+1) is None:
            flow["history"] += 1
            continue
        if t-last < 2:
            flow["spacing"] += 1
            continue
        last = t
        lines = {c.line for c in triple}
        disjoint = lines.isdisjoint(used)
        if disjoint:
            used.update(lines)
        prev = calls[bisect_left(times, t-20):bisect_left(times, t)]
        own = [c for c in prev if c.role == 1]
        age = t-own[-1].time if own else 20
        x = (*track.motion(t+1), float(g), float(h), float(g*g), float(h*h),
             log(w.gaps[0]), log(w.gaps[1]), len(own), len(prev)-len(own), float(age))
        flow["issued"] += 1
        yield Issue(triple, beat, x, contested(triple, marks, D(".02")), disjoint,
                    tuple(c.line for c in own))


def load_track(root, tag):
    return Track(checked(root, sensor(tag)), tag)
