"""Test the frozen warning on additional dates. Run with -I and xlrd 2.0.2."""
import argparse
import hashlib
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import DEV, MANIFEST, ratio, read, turns

LATER = "091a 097a 100b 115b 133a 134a".split()


def may(root):
    """Use the #1240 first-sheet selection. Map focal 1 to role 1 and 0 to 2."""
    records = {}
    for line in MANIFEST.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith("S04/"):
            continue
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (path.stem in {"sw140b_Coda_27", "sw143a_Coda_8"}
                or not set(sheet.col_values(1)[1:]) <= {0, 1}):
            print("omit", path.stem, sheet.nrows-1)
            continue
        calls = []
        for j in range(1, sheet.nrows):
            row = sheet.row_values(j)
            marks = tuple(Decimal(str(x))*1000 for x in row[4:] if x != "")
            assert len(marks) == row[0] and sorted(set(marks)) == list(marks)
            calls.append((j+1, 2-int(row[1]), marks))
        records[path.stem] = calls
    assert len(records) == 17
    return records


def group(records, details=False):
    roles = {(rec, i): r for rec, calls in records.items() for i, r, _ in calls}
    groups = defaultdict(list)
    for t in turns(records, 100, details):
        _, a, b = t.lines
        groups[t.rec, roles[t.rec, b], roles[t.rec, a]].append(t)
    return groups


def combine(left, right):
    counts = Counter()
    for x, n in left.items():
        for y, m in right.items():
            counts[x+y] += n*m
    return counts


def sample(groups, details):
    stats = Counter()
    distribution = Counter({0: 1})
    for key, rows in groups.items():
        n = len(rows)
        stats["singletons"] += n == 1
        false = [0]*n
        for i, t in enumerate(rows):
            flags = [ratio(t.gap, rows[i-s].cue, 5, 4) for s in range(n)]
            assert flags[0] == t.flag
            error = [int(f != t.event) for f in flags]
            near = [error[1]] if i else []
            if i+1 < n:
                near.append(error[-1])
            kind = "miss" if t.event else "false"
            stats[kind + "_n"] += 1
            stats[kind] += error[0]
            stats[kind + "_null"] += Fraction(sum(error), n)
            stats[kind + "_near"] += mean(map(Fraction, near or [error[0]]))
            stats[kind + "_variable"] += len(set(error)) > 1
            if not t.event:
                false = [x+y for x, y in zip(false, error)]
            if details:
                print("case", *key, *t.lines, int(t.flag), int(t.event),
                      sum(flags), n)
        distribution = combine(distribution, Counter(false))
    assert sum(k*v for k, v in distribution.items()) == stats["false_null"]*distribution.total()
    return stats, distribution


def report(title, groups, tags, details=False, descriptive=False):
    print(title, "nonbreaks, FA, expected, adjacent, variable | breaks, misses,"
          " expected, adjacent, variable | singletons")
    days = {}
    total = Counter()
    for tag in tags:
        part = {k: g for k, g in groups.items() if k[0].startswith("sw"+tag)}
        stats, dist = sample(part, details)
        values = [stats[k+s] for k in ("false", "miss")
                  for s in ("_n", "", "_null", "_near", "_variable")]
        print(tag, *(round(float(x), 5) for x in values), stats["singletons"])
        total.update(stats)
        if stats["false_n"]:
            days[tag] = stats, dist
    print("total", {k: round(float(v), 6) for k, v in total.items()})
    if not days:
        return
    savings = [(s["false_null"]-s["false"])/s["false_n"] for s, _ in days.values()]
    local = [(s["false_near"]-s["false"])/s["false_n"] for s, _ in days.values()]
    print("saved pp", float(100*mean(savings)), "adjacent", float(100*mean(local)))
    if len(days) > 1:
        print("drop pp", {tag: round(100*float((sum(savings)-x)/(len(days)-1)), 5)
                          for tag, x in zip(days, savings)})
    if descriptive:
        return
    # Keep integer counts of rotations. Scale rates to a common denominator.
    scale = math.lcm(*(s["false_n"] for s, _ in days.values()))
    joint = Counter({0: 1})
    for s, dist in days.values():
        unit = scale // s["false_n"]
        joint = combine(joint, {(k-s["false"])*unit: n for k, n in dist.items()})
    tail = sum(n for k, n in joint.items() if k <= 0)
    print("lower tail", tail, "/", joint.total(), "=", tail/joint.total())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    for tags in (DEV, LATER):
        records = read(args.s01, tags, "S01/sperm-whale-dialogues.csv")
        for tag in tags:
            calls = [xs for rec, xs in records.items() if rec[2:6] == tag]
            starts = [m[0]/1000 for xs in calls for _, _, m in xs]
            print(tag, len(calls), len(starts), min(starts), max(starts))
        details = args.rows and tags == LATER
        report("S01", group(records, details), tags, details, tags == DEV)
    sheets = may(args.root)
    groups = group(sheets, args.rows)
    for day in ("140", "143"):
        print("May", day, sum(len(v) for k, v in sheets.items() if k[2:5] == day))
    report("S04", groups, ["140", "143"], args.rows)
    report("S04 focal B", {k: v for k, v in groups.items() if k[1] == 1}, ["140", "143"])


if __name__ == "__main__":
    main()
