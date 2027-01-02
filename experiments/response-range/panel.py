"""One 10 Hz response schedule per date. No movement readings are used."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import file_digest
from math import ceil


TAGS = ("106a", "061b", "078a", "085a", "090b", "100b")
# On and off seconds from experiments/behaviour-labels/deployments.csv.
BOUNDS = dict(zip(TAGS, [(9925, 30598), (0, 26738), (0, 35538),
                         (0, 34153), (0, 32423), (0, 33917)], strict=True))
DROPS = {"repeat set": ("078a", "085a", "090b"), "frames": ("061b", "090b")}
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def number(s):
    try:
        return F(s.strip())
    except (ValueError, ZeroDivisionError):
        return F(-1)


def read(path):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PIN:
            raise ValueError("Unexpected version of S19A")
    marks = {tag: [] for tag in TAGS}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row["Tag"].removeprefix("sw")
            if tag not in marks:
                continue
            s, n, role, bout, focal = [number(row[k]) for k in
                                         ("TsTo", "nClicks", "Whale", "Bout", "Focal")]
            assert s >= 0
            gaps = []
            if n.denominator == 1 and 2 <= n <= 41:
                gaps = [number(row[f"ICI{i}"]) for i in range(1, int(n))]
            valid = bool(gaps) and min(gaps) > 0
            end = s + (sum(gaps) if valid else max(0, number(row["Duration"])))
            label = row["guy_coda_type"].strip()
            typed = label.lower() not in ("", "unknown", "na", "nan", "unclassified")
            group = 0 if label == "1+1+3" else 1 if typed and n == 5 else 2
            reason = None
            if not valid or n != 5 or not typed:
                reason = "count/type"
            elif focal or role < 2 or bout < 0 or role.denominator != 1 or bout.denominator != 1:
                reason = "role/bout"
            marks[tag].append((s, end, line, group, (bout, role), reason))
    return marks


def schedule(marks, on, off):
    """Reuse the selection and weighting from T-3973. Class applies to every row."""
    marks.sort()
    cells = defaultdict(lambda: [[], []])
    totals = Counter(rows=len(marks))
    latest = -1
    times = {}
    for k, (s, e, line, group, key, reason) in enumerate(marks):
        r = ceil(10*e) + 2
        times[line] = r, group
        if not reason:
            b = ceil(10*s) - 52
            if latest >= s-F(1, 100) or k+1 < len(marks) and marks[k+1][0] <= e+F(1, 100):
                reason = "overlap"
            elif 2*b-r < 10*on or r+49 >= 10*off:
                reason = "attachment"
            else:
                cells[key][group].append(line)
        latest = max(latest, e)
        totals[reason or "eligible"] += 1
    pairs = {k: (x, y) for k, (x, y) in cells.items() if x and y}
    denom = sum(min(len(x), len(y)) for x, y in pairs.values())
    weights = {}
    for x, y in pairs.values():
        scale = F(min(len(x), len(y)), denom)
        weights.update(dict.fromkeys(x, scale/len(x)))
        weights.update(dict.fromkeys(y, -scale/len(y)))
        totals["targets"] += len(x)
        totals["controls"] += len(y)
    assert sum(weights.values()) == 0 and sum(map(abs, weights.values())) == 2
    totals["cells"] = len(pairs)
    totals["bouts"] = len({k[0] for k in pairs})
    totals["unsupported"] = totals.pop("eligible") - len(weights)
    return [(r, k, weights.get(i, F(0))) for i, (r, k) in times.items()], totals


def panels(path):
    result, total = {}, Counter()
    for tag, items in read(path).items():
        result[tag], counts = schedule(items, *BOUNDS[tag])
        print(tag, dict(counts))
        total.update(counts)
    print("pooled", dict(total))
    assert [total[k] for k in ("rows", "targets", "controls", "cells", "bouts")] == [
        2452, 84, 34, 20, 17]
    return result


def active(schedule, isolated=False):
    by_time = defaultdict(list)
    for i, (r, k, c) in enumerate(schedule):
        for lag in range(50):
            t = (50*i if isolated else r) + lag
            by_time[t].append((50*k+lag, c))
    return {t: tuple(sorted(items)) for t, items in by_time.items()}
