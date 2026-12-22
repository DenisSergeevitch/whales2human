"""T-218. Fix the timeline and exchange labels between comparable overlap groups."""
import csv
import hashlib
import sys
import random
from fractions import Fraction
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import xlrd


class Call(NamedTuple):
    row: int
    role: int
    start: float
    end: float


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected file: {path.name}")
    return path


# Same S19A and S04 reader as #213, retained for standalone replay.
def read(root):
    groups = defaultdict(list)
    src = checked(root/"roles.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with src.open(encoding="utf8", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] != "sw103a":
                continue
            start = float(r["TsTo"])
            duration = sum(float(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"])))
            if duration:
                groups["20160412", r["REC"]].append(
                    Call(i, int(r["Whale"]), start, start+duration))
            else:
                print("no duration", i)
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if not name.startswith("S04/"):
            continue
        path = checked(root/name, digest)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) != {0, 1}:
            print("roles", path.stem, sheet.nrows-1)
            continue
        day = "20180520" if path.stem.startswith("sw140") else "20180523"
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            clicks = [float(x) for x in row[4:] if x != ""]
            if len(clicks) >= 2:
                groups[day, path.stem].append(Call(i+1, int(row[1]), clicks[0], clicks[-1]))
            else:
                print("short", path.stem, i+1)
    return groups


def development(root):
    path = checked(root/"dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    groups = defaultdict(list)
    views = set("106a 114b 119a 061b 078a 085a 090a".split())
    with path.open(encoding="utf8", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            rec = row["REC"]
            if rec[2:6] in views:
                t = float(row["TsTo"])
                if int(row["nClicks"]) == 1:
                    print("single", rec, i)
                    continue
                length = sum(float(row[f"ICI{j}"]) for j in range(1, int(row["nClicks"])))
                assert length > 0
                groups[rec[2:6], rec].append(Call(i, int(row["Whale"]), t, t+length))
    return groups


def layout(calls, buffer):
    blocks = []
    latest = float("-inf")
    for call in sorted(calls, key=lambda c: (c.start, c.row)):
        if call.start > latest+buffer:
            blocks.append([])
        blocks[-1].append(call)
        latest = max(latest, call.end)
    pools = defaultdict(list)
    slots = {}
    for block in blocks:
        vector = tuple(c.role for c in block)
        names = {}
        pattern = tuple(names.setdefault(v, len(names)) for v in vector)
        for pos, call in enumerate(block):
            slots[call.row] = (pattern, len(pools[pattern]), pos)
        pools[pattern].append(vector)
    return pools, slots


def probability(pools, left, right):
    p, a, i = left
    q, b, j = right
    if p == q and a == b:
        return Fraction(int(p[i] != p[j]))
    x = Counter(v[i] for v in pools[p])
    y = Counter(v[j] for v in pools[q])
    same = sum(n*y[k] for k, n in x.items())
    total = len(pools[p])*len(pools[q])
    if p == q:
        # Different groups of this pattern draw different vector indices.
        total -= len(pools[p])
        same -= len(pools[p])*int(p[i] == p[j])
    return 1-Fraction(same, total)


def ordered(calls, slots, pairs):
    """Rotate all labels together, respecting every within-block equality."""
    seq = sorted(calls, key=lambda c: (c.start, c.row))
    indices = {slots[c.row]: i for i, c in enumerate(seq)}
    labels = [c.role for c in seq]
    constraints = [(i-j+a, i, pattern[a] == pattern[j])
                   for (pattern, _, j), i in indices.items() for a in range(j)]
    indices_pairs = [(indices[x], indices[y]) for x, y in pairs]
    counts = [0]*len(pairs)
    valid = 0
    for i in range(len(labels)):
        shifted = labels[i:]+labels[:i]
        if any((shifted[x] == shifted[y]) != same for x, y, same in constraints):
            continue
        valid += 1
        for k, (x, y) in enumerate(indices_pairs):
            counts[k] += shifted[x] != shifted[y]
    return Counter(locked=int(valid == 1), changing=sum(0 < n < valid for n in counts),
                   ordered=Fraction(sum(counts), valid))


def measure(key, calls, rng, buffer):
    pools, slots = layout(calls, buffer)
    pairs = []
    stats = Counter(recordings=1, calls=len(calls))
    for a in calls:
        for b in calls:
            if not a.end+2.5 < b.start <= a.end+3.5:
                continue
            left, right = slots[a.row], slots[b.row]
            expected = probability(pools, left, right)
            actual = int(a.role != b.role)
            stats.update({"pairs": 1, "observed": actual, "expected": expected,
                          "variable": int(0 < expected < 1)})
            pairs.append((left, right))
            if "--rows" in sys.argv:
                print("pair", *key, a.row, b.row, actual, expected)
    stats.update(ordered(calls, slots, pairs))
    simulated = []
    if pairs:
        for _ in range(1999):
            for vectors in pools.values():
                rng.shuffle(vectors)
            simulated.append(sum(pools[p][a][i] != pools[q][b][j]
                                 for (p, a, i), (q, b, j) in pairs))
    else:
        simulated = [0]*1999
    return stats, simulated


def report(label, records):
    stats = sum((v[0] for v in records.values()), Counter())
    sims = [sum(row) for row in zip(*(v[1] for v in records.values()))]
    tail = (1+sum(x >= stats["observed"] for x in sims))/2000
    print(label, *(stats[k] for k in ("recordings", "calls", "pairs", "variable", "observed")),
          round(float(stats["expected"]), 4), "tail", tail)
    print("ordered", label, stats["locked"], stats["changing"], round(float(stats["ordered"]), 4))
    return stats["observed"]-stats["expected"]


def nearby(calls, key, details):
    """Match central pairs to nearby delays at the same ordinal distance."""
    seq = sorted(calls, key=lambda c: c.start)
    multiplicity = Counter(c.start for c in seq)
    cells = defaultdict(lambda: [[], [], []])
    counts = Counter()
    for i, a in enumerate(seq):
        for j in range(i+1, len(seq)):
            b = seq[j]
            if b.start > a.end+4.5:
                break
            if b.start <= a.end+1.5:
                continue
            side = int(b.start > a.end+2.5)+int(b.start > a.end+3.5)
            if multiplicity[a.start] > 1 or multiplicity[b.start] > 1:
                counts["tie" if side == 1 else "flank_tie"] += 1
                continue
            cells[a.role, j-i-1][side].append((a.row, b.row, int(a.role != b.role)))
    for (role, rank), (early, middle, late) in cells.items():
        if not middle:
            continue
        counts["central"] += len(middle)
        for mode in ("either", "both"):
            if not (early or late) or (mode == "both" and not (early and late)):
                continue
            parts = [early, late] if mode == "both" else [early+late]
            expected = sum(Fraction(sum(r[2] for r in part), len(part))
                           for part in parts)/len(parts)
            counts[mode, "controls"] += len(early)+len(late)
            counts[mode, "used"] += len(middle)
            counts[mode, "changes"] += sum(r[2] for r in middle)
            counts[mode, "expected"] += expected*len(middle)
            if details:
                print("cell", *key, mode, role, rank, early, middle, late, expected)
    return counts


def contrast(records):
    def show(label, counts, mode):
        n = counts[mode, "used"]
        obs, exp = counts[mode, "changes"], counts[mode, "expected"]
        diff = float((obs-exp)/n) if n else float("nan")
        if label:
            print(label, mode, counts["central"], counts["tie"], counts["flank_tie"],
                  n, counts[mode, "controls"], obs, round(float(exp), 5), round(diff, 5))
        return diff

    for mode in ("either", "both"):
        for day in sorted({k[0] for k in records}):
            show(day, sum((v for k, v in records.items() if k[0] == day), Counter()), mode)
        pool = sum(records.values(), Counter())
        show("total", pool, mode)
        drop = [(show(None, pool-v, mode), k) for k, v in records.items()]
        print("omit", min(drop), max(drop))


def run(groups, buffer, disputed=False):
    rng = random.Random(213)
    records = {}
    for key, calls in sorted(groups.items()):
        if disputed and key[1] in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        span = max(c.end for c in calls)-min(c.start for c in calls)+2
        if len({c.role for c in calls}) < 2 or span < 30:
            if not buffer and not disputed:
                print("exclude", *key, len(calls), round(span, 3))
            continue
        if "--nearby" in sys.argv:
            records[key] = nearby(calls, key, "--rows" in sys.argv)
        else:
            records[key] = measure(key, calls, rng, buffer)
    if "--nearby" in sys.argv:
        return contrast(records)
    for day in sorted({k[0] for k in records}):
        report(day, {k: v for k, v in records.items() if k[0] == day})
    gap = report("total", records)
    drop = [(float(gap-s["observed"]+s["expected"]), k) for k, (s, _) in records.items()]
    print("omit", min(drop), max(drop))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    later = read(root)
    for sample, groups in (("later", later), ("development", development(root))):
        for buffer in ([0] if "--nearby" in sys.argv else [0, .2]):
            print(sample, buffer)
            run(groups, buffer)
    print("later omit disputed")
    run(later, 0, True)
