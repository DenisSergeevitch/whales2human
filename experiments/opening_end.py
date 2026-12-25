"""T-684. Times in 1/30,000,000 s ticks for both S01 and 60 kHz S04."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd

MS = 30000
days = ("091", "100", "133", "134", "140")
groups = defaultdict(list)
audio = {}


class Call(NamedTuple):
    rec: str
    line: int
    focal: bool
    t: tuple

    @property
    def gap(self):
        return self.t[1] - self.t[0]


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)


def load(csv_path, folder):
    check(csv_path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    with csv_path.open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if rec[2:5] not in days[:-1]:
                continue
            fields = ["TsTo"] + [f"ICI{k}" for k in range(1, int(r["nClicks"]))]
            t = tuple(accumulate(round(Decimal(r[k])*1000*MS) for k in fields))
            groups[rec].append(Call(rec, i, r["Whale"] == "1", t))
    for line in Path(__file__).with_name("sensor-shape.sha256").read_text().splitlines():
        digest, name = line.split()
        path = folder / name
        check(path, digest)
        if path.suffix == ".flac":
            data, rate = sf.read(path)
            assert rate == 60000 and data.ndim == 1
            audio[path.stem] = np.abs(np.diff(data, prepend=data[0]))
            continue
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            r = sheet.row_values(i)
            t = tuple(round(v*60000)*500 for v in r[4:] if v != "")
            assert len(t) == r[0] and r[1] in (0, 1)
            groups[path.stem].append(Call(path.stem, i+1, r[1] == 1, t))
    for seq in groups.values():
        seq.sort(key=lambda c: c.t[0])
        assert all(x < y for c in seq for x, y in pairwise(c.t))


def links(calls):
    by_size = defaultdict(list)
    for c in calls:
        by_size[len(c.t)].append(c)
    match = defaultdict(list)
    for c in calls:
        for d in by_size[len(c.t)]:
            if c.rec[5] != d.rec[5] and all(
                abs((b-a)-(y-x)) <= 2*MS
                for (a, b), (x, y) in zip(pairwise(c.t), pairwise(d.t))
            ):
                match[c].append(d)
    return {c: ds[0] for c, ds in match.items()
            if len(ds) == 1 and len(match[ds[0]]) == 1}


def audit(case, matches):
    if any(c not in matches for c in case):
        return "unlinked"
    other = [matches[c] for c in case]
    if any(c.focal == d.focal for c, d in zip(case, other)):
        return "credit"
    offsets = [c.t[0]-d.t[0] for c, d in zip(case, other)]
    if (len({d.rec for d in other}) > 1 or max(offsets)-min(offsets) > 100*MS
            or any(c.t[0] >= d.t[0] for c, d in pairwise(other))):
        return "clock"
    return "paired"


def sound(a, deadline, wait):
    if a.rec not in audio:
        return "no_audio"
    signal = audio[a.rec]
    start, stop = a.t[0]//500, deadline//500
    if start < 60000 or stop > len(signal):
        return "edge"
    before = signal[start-60000:start].reshape(-1, 600).max(axis=1)
    tail = signal[stop-(wait-10)*60:stop]
    return "veto" if tail.max() > 12*np.median(before) else "clear"


def test(seq, i, wait, matches, stats, cases):
    a = seq[i]
    if a.focal or not i or not seq[i-1].focal:
        return "no_switch"
    prior = [b for b in seq[:i] if b.focal and a.t[0]-b.t[0] <= 30000*MS]
    if len(prior) < 2:
        return "history"
    old, b = prior[-2:]
    if max(old.t[-1], b.t[-1]) >= a.t[0] or len(old.t) == len(b.t):
        return "overlap_or_equal"
    if min(map(len, (a.t, b.t, old.t))) < 2:
        return "short"
    deadline = a.t[1] + wait*MS
    for mark in a.t[2:]:
        if mark > deadline:
            break
        deadline = mark + wait*MS
    if any(a.t[0] <= t <= deadline for c in seq if c != a for t in c.t):
        return "busy"
    status = sound(a, deadline, wait)
    stats[status] += 1
    stats["false_end"] += int(a.t[-1] > deadline)
    if i+1 == len(seq):
        return "missing"
    y = seq[i+1]
    if not 100*MS <= y.t[0]-deadline <= 5000*MS:
        return "outside"
    if not y.focal or (i+2 < len(seq) and seq[i+2].t[0] == y.t[0]):
        return "other_or_tie"
    case = old, b, a, y
    label = audit(case, matches)
    if a.rec[5] == "a":
        cases["single"].append(case)
    if label == "paired":
        cases["paired"].append(case)
        if status == "clear":
            cases["screened"].append(case)
    print("case", wait, a.rec, *(c.line for c in case), label, status,
          "later_A", a.t[-1] > deadline, "counts", *(len(c.t) for c in case))
    return label


def score(data):
    sums = np.zeros(4)
    for i, (old, b, a, y) in enumerate(data):
        x, z = len(old.t), len(b.t)

        def choose(g):
            return x if abs(old.gap-g) < abs(b.gap-g) else z

        p = choose(a.gap)
        assert p == (x if (2*a.gap-old.gap-b.gap)*(old.gap-b.gap) > 0 else z)
        sums += np.abs(np.array([p, z, (x+z)/2, choose(data[i-1][2].gap)])-len(y.t))
    return sums.tolist()


if __name__ == "__main__":
    load(Path(sys.argv[1]), Path(sys.argv[2]))
    for day in days:
        segments = [groups[k] for k in sorted(groups) if k[2:5] == day]
        calls = [c for seq in segments for c in seq]
        matches = links(calls)
        print(day, len(segments), len(calls), sum(len(c.t) for c in calls),
              "links", len(matches)//2, "reciprocal", sum(
                  c.focal and not d.focal for c, d in matches.items()))
        for wait in (400, 200, 600):
            stats, cases = Counter(), defaultdict(list)
            reasons = Counter(test(seq, i, wait, matches, stats, cases)
                              for seq in segments for i in range(len(seq)))
            print(day, wait, dict(reasons), dict(stats))
            for key, data in cases.items():
                print(day, wait, key, len(data), score(data))
