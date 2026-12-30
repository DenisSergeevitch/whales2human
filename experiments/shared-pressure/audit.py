"""Cross-study S06 sample reuse. Only S19A and published summaries are read."""

import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise, product
from math import floor
from pathlib import Path
from typing import NamedTuple

PAIRS = [
    ("078a", "078c", D("-2466.838")),
    ("090a", "090b", D("-1449.715")),
    ("091a", "091b", D("-2000.202")),
]
STOP = dict(
    zip(
        ["078a", "078c", "090a", "090b", "091a", "091b"], (35538, 36143, 36851, 32423, 31504, 29500)
    )
)
SKIP = {"078c": 163460, "091a": 64320}
TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
KEYS = "b56b8a6d648ddd7079108c95c9027d68a4cd4be7d1f90a664c38a7fd8e5ce57c"
FUTURE = [(1, 10), (41, 50)]
FULL = [(-49, -40), (-9, 0)] + FUTURE


class Mark(NamedTuple):
    tag: str
    line: int
    start: D
    end: D
    gaps: tuple
    role: str

    @property
    def t(self):
        return floor(10 * (self.end + 1))

    @property
    def flags(self):
        a, b, c, d = self.gaps
        return b > a, d > c, b + c > a + d, b + d > a + c


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected SHA256 for {path.name}")
    with path.open(newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def marks(path):
    tags = defaultdict(list)
    for i, row in enumerate(checked(path, TABLE), 2):
        tag = row["Tag"][2:]
        if tag not in STOP:
            continue
        n = int(row["nClicks"])
        gaps = tuple(D(row[f"ICI{k}"]) for k in range(1, n)) if 3 <= n <= 41 else ()
        f, w = row["Focal"], row["Whale"]
        role = (
            "A" if (f, w) == ("1.0", "1") else ("B" if f == "0.0" and w not in ("", "1") else "?")
        )
        start = D(row["TsTo"])
        tags[tag].append(Mark(tag, i, start, start + sum(gaps), gaps, role))
    return tags


def match(xs, ys, offset, counts):
    if not all(any(m.role == "A" for m in side) for side in (xs, ys)):
        raise ValueError("Missing wearer credit")
    disputed, candidates = set(), []
    for x, y in product(xs, ys):
        if not x.gaps or len(x.gaps) != len(y.gaps) or min(x.gaps + y.gaps) <= 0:
            continue
        if any(abs(a - b) > D(".002000000001") for a, b in zip(x.gaps, y.gaps)):
            continue
        if x.role == y.role == "A":
            disputed.update([x, y])
        candidates.append((x, y))

    def links(delta, tolerance, record=False):
        edges = [
            (x, y)
            for x, y in candidates
            if max(abs(y.start - x.start - delta), abs(y.end - x.end - delta)) <= tolerance
        ]
        degree = Counter(m for pair in edges for m in pair)
        kept = set()
        for x, y in edges:
            if max(degree[x], degree[y]) > 1:
                reason = "ambiguous"
            elif {x.role, y.role} != {"A", "B"}:
                reason = "role"
            elif disputed.intersection((x, y)):
                reason = "dispute"
            elif len(x.gaps) != 4:
                reason = "count"
            elif x.flags[1] != y.flags[1]:
                reason = "ending"
            else:
                kept.add((x, y) if x.role == "A" else (y, x))
                reason = "kept"
            if record:
                counts["edges"] += 1
                counts[reason] += 1
        return kept

    main = links(offset, D(".5"), True)
    tight = links(offset, D(".1"))
    wrong = [len(links(offset + d, D(".5"))) for d in (-60, 60)]
    return main, tight, wrong


def coverage(tag, lo, hi):
    start = 53730 if tag == "091b" else 0
    if not start <= lo <= hi < 10 * STOP[tag] or lo <= SKIP.get(tag, -1) <= hi:
        raise ValueError("Outside inherited pressure coverage")


def panels(tags):
    counts, recent, ascent, reversal = Counter(), set(), set(), set()
    for x, y, offset in PAIRS:
        pairs, tight, wrong = match(tags[x], tags[y], offset, counts)
        uncertain = sum(
            any(
                (m.tag == "078c" and m.end >= 16346) or (m.tag == "091a" and m.start < 6432)
                for m in pair
            )
            for pair in pairs
        )
        for tag in (x, y):
            rows = sorted(
                (p for p in pairs if p[1].tag == tag), key=lambda p: (p[1].start, p[1].line)
            )
            for a, b in rows:
                coverage(tag, b.t - 199, b.t + 50)
                reversal.add(b)
            for prev, now in pairwise(rows):
                if all(0 < n.start - p.start <= 10 and p.end <= n.start for p, n in zip(prev, now)):
                    recent.add(now[1])
            pool = [(a, b) for a, b in rows if a.flags == b.flags]
            counts["flags"] += len(rows) - len(pool)
            last = -50
            for a, b in sorted(pool, key=lambda p: (p[1].t, p[1].line)):
                # Only existence matters for membership.
                if not any(
                    0 <= a.start - u.end <= 60 and 0 <= b.start - v.end <= 60 for u, v in pool
                ):
                    counts["no reference"] += 1
                    continue
                s = floor(10 * (a.start - 1))
                coverage(a.tag, s - 99, s)
                if b.t - last < 50:
                    counts["spacing"] += 1
                    continue
                last = b.t
                ascent.add((a, b))
        print(
            x[:3],
            "uncertain",
            uncertain,
            "wrong -/+60",
            *wrong,
            "tight lost R/U",
            len(pairs - tight),
            len((pairs - tight) & ascent),
        )
    print(dict(sorted(counts.items())))
    path = Path(__file__).resolve().parents[1] / "call-influence/results/deletions.csv"
    published = [r["current"] for r in checked(path, KEYS) if r["current"]]
    keys = {f"{a.tag}:{a.line}/{b.tag}:{b.line}" for a, b in ascent}
    if keys != set(published) or len(published) != 68:
        raise ValueError("Ascent roster mismatch")
    return reversal, recent, {b for a, b in ascent}


def hit(r, u, shift=0, intervals=FUTURE, first=1):
    lag = u.t + shift - r.t
    return r.tag == u.tag and any(lo <= lag + 40 and lag + first <= hi for lo, hi in intervals)


def overlap(rs, us, shift=0, intervals=FUTURE, first=1):
    return {r for r in rs if any(hit(r, u, shift, intervals, first) for u in us)}


def sensitivity(rs, us):
    shifts = range(-5, 6)
    sets = [overlap(rs, us, d) for d in shifts]
    # Given one R shift, each U may move independently to avoid it.
    always = {
        r
        for r in rs
        if all(any(all(hit(r, u, du - dr) for du in shifts) for u in us) for dr in shifts)
    }
    ever = set.union(*(overlap(rs, us, d) for d in range(-10, 11)))
    return len(set.intersection(*sets)), len(set.union(*sets)), len(always), len(ever)


def same_time(rs, us):
    return {r for r in rs if any((r.tag, r.t) == (u.tag, u.t) for u in us)}


def show(rs, us):
    same = same_time(rs, us)
    future = overlap(rs, us)
    span = overlap(rs, us, intervals=[(1, 50)])
    full = overlap(rs, us, intervals=FULL, first=-9)
    print(
        len(rs),
        len(same),
        len(future),
        len(span),
        len(full),
        len(rs - full),
        *(len(overlap(rs, us, d)) for d in (-600, 600)),
        *sensitivity(rs, us),
    )


# Micro-Brier from T-2954, movement minus local previous-ending model.
GAINS = (190905 - 175436, 80711 - 81220, 744 - 1183)


def score(label, drop, recent):
    n, k = len(drop), len(drop & recent)
    if n == 6:
        print(label, "empty date")
        return
    factor = 2 * (3 - k) / (6 - n)
    gain = (factor * GAINS[0] + sum(GAINS[1:])) / 3
    print(label, n, k, f"{gain:.3f} +/- {(factor + 2) / 3:.3f}")


def main(path):
    rs, recent, us = panels(marks(path))
    for day, expected in zip(("078", "090", "091"), [(6, 3, 3), (72, 53, 41), (45, 34, 24)]):
        sizes = tuple(sum(m.tag[:3] == day for m in s) for s in (rs, recent, us))
        if sizes != expected:
            raise ValueError((day, sizes))
    march = {m for m in rs if m.tag.startswith("078")}
    if {m.line for m in march & recent} != {1482, 1334, 1335}:
        raise ValueError("March recent marks differ")
    # T-2941 and T-2954 apply different predictors to the same R roster.
    targets = {
        (m.tag, m.t, outcome)
        for panel, outcome in [(rs, "reverse5"), (us, "rise4")]
        for m in panel
    }
    print("scores, unique targets", 2 * len(rs) + len(us), len(targets))
    print(
        "date subset R same future span full dateOnly -60 +60 commonAlwaysEver independentAlwaysEver"
    )
    for day in ("078", "090", "091", ""):
        rows = {m for m in rs if m.tag.startswith(day)}
        for label, part in [("all", rows), ("recent", rows & recent), ("other", rows - recent)]:
            print(day or "sum", label, end=" ")
            show(part, us)
    print("March R line, recent, U line and U minus R ticks for future hits")
    for r in sorted(march):
        print(r.line, int(r in recent), [(u.line, u.t - r.t) for u in sorted(us) if hit(r, u)])
    print("omitting each date, micro-Brier", *((sum(GAINS) - g) / 2 for g in GAINS))
    print("comparison removed recent gain in micro-Brier and rounding bound")
    score("original", set(), recent)
    score("anchor", same_time(march, us), recent)
    for d in [-600, *range(-5, 6), 600]:
        score(f"shift {d}", overlap(march, us, d), recent)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
