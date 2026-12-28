"""Recount repaired T-339 joins from A forward and use exact rational weights."""
import csv
import gzip
import itertools
import math
import runpy
import sys
from bisect import bisect_left
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

study = runpy.run_path(str(Path(__file__).with_name("run.py")))


def tick(x):
    return round(Decimal(str(x)) * 1000)


def rebuild(folder):
    # Share integrity checks, R decoder and list of groups only.
    old, new = study["inputs"](folder)
    with study["PATCH"].open() as f:
        for record in csv.DictReader(f):
            if int(record["add_starts_per_row"]) > 0:
                start, end = int(record["first_row"]) - 1, int(record["last_row"])
                new[1]["BUZZ_pres"][start:end] = [1] * (end - start)

    minute = defaultdict(dict)
    starts = defaultdict(list)
    elapsed = {}
    for early, c, base in (old, new):
        for i, label in enumerate(c["Tag_ID" if early else "ind"]):
            tag = label[-4:]
            if tag not in " ".join(study["GROUPS"]).split():
                continue
            t = tick(c["Start_UTC" if early else "datetime"][i])
            mark = c["nBUZZ" if early else "BUZZ_pres"][i]
            if early:
                elapsed[tag] = t - tick(c["sfromtot"][i])
            if base[i] == 1 and mark is not None and math.isfinite(mark):
                minute[tag][t] = (i + 1, int(mark), c["depth_first"][i])
    with gzip.open(study["EVENTS"], "rt") as f:
        for r in csv.DictReader(f):
            k = r["ind"][-4:]
            if r["label"] != "BUZZ" or k not in minute:
                continue
            stamp = r["sfromtot" if k in elapsed else "GMTtime"]
            if stamp in ("NA", "", "NaN"):
                continue
            dur = r["duration"]
            starts[k].append((tick(stamp) + elapsed.get(k, 0),
                              0 if dur in ("NA", "", "NaN") else tick(dur)))
    for events in starts.values():
        events.sort()

    def listed(tag, t):
        seq = starts[tag]
        return seq[bisect_left(seq, (t,)):bisect_left(seq, (t+60000,))]

    cells = defaultdict(list)
    for group in study["GROUPS"]:
        for a, b in itertools.permutations(group.split(), 2):
            if b == "255d":
                continue
            times = sorted(minute[b])
            for s, (ai, x, _) in minute[a].items():
                i = bisect_left(times, s+60000)
                if i == len(times) or times[i] >= s+120000:
                    continue
                u = times[i]
                if u-60000 not in minute[b] or u-120000 not in minute[b]:
                    continue
                bi, y, z = minute[b][u]
                _, prev, last_z = minute[b][u-60000]
                if not math.isfinite(z) or not math.isfinite(last_z):
                    continue
                code = (a, b, prev > 0, minute[b][u-120000][1] > 0,
                        z < 20, z-last_z > 10, z-last_z < -10)
                m = None
                if x and y:
                    donor, target = listed(a, s), listed(b, u)
                    match = (len(donor) == x and len(target) == y if a in elapsed
                             else bool(donor and target))
                    if match and min(d for _, d in donor) > 0:
                        ends = sorted(t + d for t, d in donor)
                        first = target[0][0]
                        m = first-ends[-1], u-ends[-1], first-ends[0]
                cells[code].append((((a, b), ai, bi), x > 0, y > 0, m))
    return cells


def verify(folder):
    cells = rebuild(folder)
    groups = study["collect"](study["load"](folder), "repair")
    reference = {}
    numerator = weight = 0
    for cell in cells.values():
        n = len(cell)
        n1 = sum(x for _, x, _, _ in cell)
        n0 = n - n1
        hits = sum(x and y for _, x, y, _ in cell)
        others = sum(not x and y for _, x, y, _ in cell)
        weight += Fraction(n0 * n1, n)
        numerator += Fraction(n0 * hits - n1 * others, n)
        for key, x, y, m in cell:
            if x and y:
                reference[key] = (m, Fraction(n0, n))
    rows = sum(groups.values(), [])
    assert len(rows) == sum(map(len, cells.values()))
    rd, cases, scores = study["score"](rows)
    assert abs(rd - 100 * numerator / weight) < 1e-10
    assert reference.keys() == cases.keys()
    for key, (m, w) in reference.items():
        assert cases[key] == (m, float(w))
    for (name, d), (n, p, low, high) in scores.items():
        i = ("order", "issue", "earliest").index(name)
        for permissive, total, expected in ((True, n, high), (False, p, low)):
            lost = []
            for m, w in reference.values():
                if m is None:
                    keep = permissive
                else:
                    keep = m[i] + d >= 0 if permissive else m[i] - d > 0
                if not keep:
                    lost.append(w)
            assert len(lost) == total
            assert abs(100 * (numerator - sum(lost)) / weight - expected) < 1e-10
    print("Agreed:", len(rows), "targets,", len(cases), "joint keys, margins and weights,",
          len(scores)*2, "pooled endpoints")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O")
    verify(Path(sys.argv[1]))
