"""Row overlap only. Independently reconstruct the S01 rule in #1305."""

import argparse
import csv
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quick import issue, read_panels

MS = 10_000  # 100 ns units, exact for the printed S01 values
TAGS = {"sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090a"}


class Call(NamedTuple):
    start: int
    row: int
    role: int
    marks: tuple[int, ...]


def ticks(seconds):
    t = Decimal(seconds) * (1000 * MS)
    assert t == int(t)
    return int(t)


def overlap_sample(path):
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), start=2):
            name = r["REC"]
            if name[:6] in TAGS:
                x = [ticks(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"]))]
                assert all(v > 0 for v in x)
                t = ticks(r["TsTo"])
                recordings[name].append(
                    Call(t, row, int(r["Whale"]), tuple(accumulate(x, initial=t)))
                )
    assert sum(map(len, recordings.values())) == 2490
    scored = {}
    disputed = set()
    for calls in recordings.values():
        calls.sort()
        occupied = Counter(c.start for c in calls)
        timeline = sorted((t, c.row) for c in calls for t in c.marks)
        for j in range(2, len(calls)):
            p, a, b = triple = calls[j - 2 : j + 1]
            if not (p.role == b.role > 0 and a.role > 0 and a.role != b.role):
                continue
            if any(occupied[c.start] > 1 for c in triple) or len(b.marks) < 2:
                continue
            if any(
                len(u.marks) < 3 or v.start - u.start > 5000 * MS or v.start - u.marks[2] < 100 * MS
                for u, v in ((p, a), (a, b))
            ):
                continue
            if any(
                collision(timeline, c.row, t, b.marks[1])
                for c in triple
                for t in c.marks[: 2 if c is b else 3]
            ):
                continue
            assert len(b.marks) >= 3 and b.marks[2] - b.marks[1] <= 500 * MS
            if collision(timeline, b.row, b.marks[2], b.marks[2] + 2 * MS):
                disputed.add(b.row)
                continue
            first = b.marks[1] - b.start
            second = b.marks[2] - b.marks[1]
            scored[b.row] = (p.row, a.row, 5 * max(first, second) >= 6 * min(first, second))
    assert disputed == {385, 2220} and len(scored) == 261
    assert sum(event for _, _, event in scored.values()) == 31
    return scored


def collision(timeline, owner, t, end):
    i = bisect_left(timeline, (t - 2 * MS,))
    while i < len(timeline) and timeline[i][0] <= min(end, t + 2 * MS):
        if timeline[i][1] != owner:
            return True
        i += 1
    return False


def compare(path):
    bank, _ = read_panels(path)  # pins the CSV via the #88 reader
    breaks = overlap_sample(path)
    misses = {row: bool(y) for _, _, y, _, _, row in issue(bank, bank)}
    shared = Counter()
    by_date = Counter()
    for q in bank:
        if q.b.row in breaks:
            prev, other, change = breaks[q.b.row]
            assert (q.p.row, q.a.row) == (prev, other)
            by_date[q.day] += 1
            shared[misses[q.b.row], change] += 1
    print("shared B rows and triples", shared.total(), "by date", sorted(by_date.items()))
    print(
        "both, miss only, rhythm change only, neither",
        shared[True, True],
        shared[True, False],
        shared[False, True],
        shared[False, False],
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    compare(parser.parse_args().s01)
