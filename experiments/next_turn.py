"""T-213. Partition the delayed cross-role hits in #138 by onset order."""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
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


def classify(events, times, start, target, a, b):
    i, j = bisect_right(times, start), bisect_left(times, target)
    first_b = all(role != b for _, role, _ in events[i:j])
    if i-bisect_left(times, start) > 1 or bisect_right(times, target)-j > 1:
        return "tie", False
    if i == j:
        return "next", True
    roles = {role for t, role, _ in events[i:j] if t == times[i]}
    if len(roles) > 1:
        return "tie", first_b
    role = roles.pop()
    return ("A" if role == a else "B" if role == b else "other"), first_b


def score(key, calls, details):
    lo = min(c.start for c in calls)-1
    last = max(c.end for c in calls)
    span = (last+1)-lo
    roles = {c.role for c in calls}
    if len(roles) < 2 or span < 30:
        print("excluded", *key, len(calls), len(roles), round(span, 3))
        return None
    result = Counter(calls=len(calls), bounded=sum(c.end+3.5 <= last for c in calls))
    unique = set()
    for b in roles:
        anchors = [c for c in calls if c.role != b]
        train = [c for c in calls if c.role == b]
        fixed = [(c.start, c.role, c.row) for c in anchors]
        result["pairs"] += len(anchors)
        for k in range(-1, 200):
            offset = 5+k*(span-10)/200
            shifted = sorted((c.start if k < 0 else lo+(c.start-lo+offset) % span,
                              b, c.row) for c in train)
            events = sorted(fixed+shifted)
            times = [x[0] for x in events]
            starts = [x[0] for x in shifted]
            for a in anchors:
                left = bisect_right(starts, a.end+2.5)
                right = bisect_right(starts, a.end+3.5)
                for t, _, row in shifted[left:right]:
                    label, first = classify(events, times, a.start, t, a.role, b)
                    # Starts up to and including the last click are already known.
                    after = events[bisect_right(times, a.end):bisect_left(times, t)]
                    single = bisect_right(times, t)-bisect_left(times, t) == 1
                    next_end = single and not after
                    first_end = single and all(role != b for _, role, _ in after)
                    prefix = "obs" if k < 0 else "rot"
                    for subset in ("all", "full") if a.end+3.5 <= last else ("all",):
                        for item in ("total", label):
                            result[subset, prefix, item] += 1
                        result[subset, prefix, "first"] += int(first)
                        result[subset, prefix, "next_end"] += int(next_end)
                        result[subset, prefix, "first_end"] += int(first_end)
                    if k < 0:
                        unique.add(row)
                        if details:
                            print("hit", *key, a.row, row, a.role, b, round(t-a.end, 6),
                                  label, int(first), int(a.end+3.5 <= last), int(next_end), int(first_end))
    result["unique"] = len(unique)
    return result


def report(label, counts, subset="all"):
    print(label, *(counts[k] for k in ("calls", "pairs", "bounded", "unique")),
          *(f"{k}={counts[subset,'obs',k]}/{counts[subset,'rot',k]/200:.3f}"
            for k in ("total", "next", "A", "B", "other", "tie", "first", "next_end", "first_end")))


def main(root):
    records = {}
    for key, calls in sorted(read(root).items()):
        counts = score(key, calls, "--rows" in sys.argv)
        if counts:
            records[key] = counts
            report(key, counts)
    for day in sorted({d for d, _ in records}):
        report(day, sum((v for (d, _), v in records.items() if d == day), Counter()))
    pool = sum(records.values(), Counter())
    report("pooled", pool)
    report("bounded", pool, "full")
    report("omit-disputed", sum((v for (_, r), v in records.items()
                                  if r not in ("sw140b_Coda_27", "sw143a_Coda_8")), Counter()))
    # Fractions of the signed net excess. No reweighting by date.
    def excess(c, item):
        return c["all", "obs", item]-c["all", "rot", item]/200

    for day in sorted({d for d, _ in records}):
        rest = sum((v for (d, _), v in records.items() if d != day), Counter())
        print("omit date", day, *(round(excess(rest, label)/excess(rest, "total"), 4)
                                  for label in ("next", "next_end")))
    drop = []
    for key, counts in records.items():
        left = pool-counts
        drop.append((excess(left, "next"), key))
    print("omit one", min(drop), max(drop))
    for label in ("next", "next_end"):
        ratios = [(excess(pool-c, label)/excess(pool-c, "total"), key)
                  for key, c in records.items()]
        print("omit one share", label, min(ratios), max(ratios))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
