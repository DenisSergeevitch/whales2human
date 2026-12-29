"""T-4555. Read two public tables, verify the inputs, return pairs only in memory."""
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from math import lcm
from pathlib import Path
import csv
import sys

RAW = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LINKS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"


def csv_rows(path, digest):
    file = Path(path)
    if sha256(file.read_bytes()).hexdigest() != digest:
        sys.exit("Input differs from the revision in plan.md")
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def day(value):
    try:
        d, m, y = value.split("-")
        month = {"מרץ": "03", "מאי": "05"}.get(m, m)
        return date(int(y), int(month), int(d))
    except ValueError:
        return None


def tail_tag(rows):
    flags = Counter()
    late = Counter()
    for row in rows:
        if row["Focal"].strip() and float(row["Focal"]) == 1:
            flags[row["Tag"]] += 1
            if Fraction(row["TsTo"]) >= 30625:
                late[row["Tag"]] += 1
    (name,) = (tag for tag in flags if (flags[tag], late[tag]) == (50, 25))
    return name


def positions(row, n):
    gaps = [1000 * Fraction(row["ICI" + str(i)]) for i in range(1, n)]
    if min(gaps) < 15:
        raise ValueError("interval below the floor")
    return tuple(accumulate(gaps, initial=Fraction(0)))


def load(raw, refs, metadata=None):
    rows = csv_rows(raw, RAW)
    edges = [e for e in csv_rows(refs, LINKS) if e["table"] == "S19A"]
    removed = tail_tag(rows)
    degree = Counter(int(e[key]) for e in edges for key in ("line", "other_line"))
    audit = Counter(rows=len(rows), edges=len(edges))
    items = []
    for e in edges:
        a, b = int(e["line"]), int(e["other_line"])
        assert min(a, b) >= 2 and max(a, b) <= len(rows) + 1
        first, second = rows[a - 2], rows[b - 2]
        n, m = int(first["nClicks"]), int(second["nClicks"])
        assert (first["Tag"], second["Tag"]) == (e["tag"], e["other_tag"])
        assert (n, m) == (int(e["clicks"]), int(e["other_clicks"]))
        if max(degree[a], degree[b]) > 1:
            audit["reused"] += 1
            continue
        if e["part"] != "0" or e["click_twice"].strip():
            audit["split_or_repeat"] += 1
            continue
        t = day(first["Date"])
        if not t or t != day(second["Date"]) or first["Tag"] == second["Tag"]:
            audit["date_or_tag"] += 1
            continue
        if n != m or not 4 <= n <= 10:
            audit["outside_equal_count"] += 1
            if abs(n - m) != 1 or not 4 <= max(n, m) <= 10:
                continue
        try:
            x = positions(first, n)
            y = positions(second, m)
        except (ValueError, ZeroDivisionError):
            audit["bad_equal_gap" if n == m else "bad_unequal_gap"] += 1
            continue
        tail = any(r["Tag"] == removed and Fraction(r["TsTo"]) >= 30625
                   for r in (first, second))
        skip = t.year == 2015 and t.timetuple().tm_yday in (78, 91)
        full = n == m == int(e["together"])
        audit["one_extra" if n != m else "full" if full else "partial"] += 1
        if metadata is not None and n == m:
            metadata.append(((first["Tag"], second["Tag"]),
                             (Fraction(first["TsTo"]), Fraction(second["TsTo"])),
                             e["usual_rule"] == "1"))
        items.append((t, x, y, full, tail, skip))
    # One time unit is 1 / unit milliseconds. No clock rounding.
    unit = lcm(4, *(v.denominator for _, x, y, *_ in items for v in x + y))
    dates = sorted({d for d, *_ in items})
    ix = {d: i + 1 for i, d in enumerate(dates)}

    def ticks(a):
        return tuple(int(v * unit) for v in a)
    aligned = []
    natural = []
    for d, x, y, full, tail, skip in items:
        a, b = ticks(x), ticks(y)
        if len(x) == len(y):
            aligned.append((ix[d], a, b, full, tail, skip))
        else:
            if len(a) < len(b):
                a, b = b, a
            natural.append((ix[d], a, b))
    return aligned, natural, unit, audit


def group(records, floor=10, partial=False, drop_tail=False, drop_skip=False):
    days = defaultdict(list)
    for d, x, y, full, tail, skip in records:
        if (full or partial) and not (drop_tail and tail) and not (drop_skip and skip):
            days[d].append((x, y))
    return {d: days[d] for d in sorted(days) if len(days[d]) >= floor}
