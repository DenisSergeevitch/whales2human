"""Partial orders on reused Dominica crop clocks. Python 3.11+, no downloads."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, pairwise, permutations
from pathlib import Path
from typing import NamedTuple

BASE = Path(__file__).resolve().parents[1]
SECOND = 4410000  # 100 ticks per frame, exact at 0.1 ms too
DAY = "2005-01-23"


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"wrong digest for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def clocks():
    edges = defaultdict(list)
    for row in read(
        BASE / "id-pcmshort-all.csv",
        "c57f4055af1861fb04c3308a0aadb5bbc8d380bf89313ad462a2611cc0575940",
    ):
        if row["reverse"] == "0" and row["whole"] == "1":
            a, b = int(row["a"]), int(row["b"])
            delta = int(row["start_a"]) - int(row["start_b"])
            edges[a].append((b, delta))
            edges[b].append((a, -delta))
    origins = {}
    for root in range(1, 363):
        if root in origins:
            continue
        pending = [(root, 0)]
        while pending:
            i, t = pending.pop()
            if i in origins:
                assert origins[i] == (root, t)
            else:
                origins[i] = root, t
                pending.extend((j, t + d) for j, d in edges[i])
    return origins


class Mark(NamedTuple):
    clip: int
    uid: int
    label: int
    n: int
    group: int
    start: int
    end: int


def panels(src):
    rows = read(src, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    offsets = clocks()
    index = {
        int(r["clip"]): int(r["line"])
        for r in read(
            BASE / "s07-join-audit/clip-rows.csv",
            "32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55",
        )
    }
    named = {
        int(r["clip"]): r
        for r in read(
            BASE / "id-audioindependence-components.csv",
            "9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c",
        )
        if r["day"] == DAY
    }
    other = {
        int(r["clip"]): r
        for r in read(
            BASE / "id-sequence.csv",
            "82c24412b21b703165a3fe1356a1d6406d6875f61bae0a7418b53996556316ce",
        )
        if r["date"] == DAY and r["channel"] == "0"
    }
    assert set(other) == set(named)
    links = read(
        BASE / "borrow-links.csv",
        "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466",
    )
    links = {int(r["clip"]): r for r in links if r["clip"] and int(r["clip"]) <= 362}
    selected = {
        i: rows[line - 2]
        for i, line in index.items()
        if i <= 362 and rows[line - 2]["Date"].replace("-", "/") == "23/01/2005"
    }
    assert named.keys() <= selected.keys() <= links.keys()
    assert len({links[i]["key"] for i in selected}) == 1
    all_marks = []
    for i, row in selected.items():
        key = int(row["codaNUM2018"])
        assert 1 <= key <= 4930 and key == int(links[i]["uid"])
        if not row["IDN"].isdecimal() or int(row["IDN"]) in (0, 9999):
            assert i not in named
            continue
        who = int(row["IDN"])
        group, frame = offsets[i]
        start = (frame + 22050) * 100
        duration = Decimal(row["Duration"]) * SECOND
        assert duration == int(duration) > 0
        if i in named:
            assert index[i] == int(named[i]["line"])
            assert who == int(named[i]["label"]) == int(other[i]["label"])
        all_marks.append(
            Mark(i, key, who, int(row["nClicks"]), group, start, start + int(duration))
        )
    print(
        "mapped, unassigned, excluded by crop screen",
        len(selected),
        len(selected) - len(all_marks),
        len(all_marks) - len(named),
    )
    for a, b in combinations(all_marks, 2):
        i, j = a.clip, b.clip
        same = a.group == b.group
        delta = a.start - b.start
        assert same == (links[i]["group"] == links[j]["group"])
        if same:
            ns = int(links[i]["relative_ns"]) - int(links[j]["relative_ns"])
            assert abs(ns * SECOND - delta * 10**9) <= SECOND
        if i in named and j in named:
            if same != (other[i]["part"] == other[j]["part"]):
                assert {i, j} in ({66, 77}, {77, 84})
            if other[i]["part"] == other[j]["part"]:
                assert delta == 100 * (int(other[i]["start"]) - int(other[j]["start"]))
    yield "screened", [x for x in all_marks if x.clip in named]
    yield (
        "50ms",
        [x._replace(group=int(other[x.clip]["part"])) for x in all_marks if x.clip in named],
    )
    yield "all named", all_marks


def pairs(marks, guard, details=False):
    totals = Counter()
    for x, y in combinations(marks, 2):
        if x.label == y.label:
            continue
        totals["cross"] += 1
        if x.group != y.group:
            continue
        totals["linked"] += 1
        a, b = sorted((x, y), key=lambda r: r.start)
        if b.start - a.start <= 2 * guard:
            totals["uncertain"] += 1
            continue
        totals["ordered"] += 1
        totals["reversed"] += a.uid > b.uid
        ready = b.start - a.end >= SECOND // 4 + 2 * guard
        totals["ready"] += ready
        if details:
            print(
                "order",
                a.clip,
                b.clip,
                "key-backwards" if a.uid > b.uid else "key-forward",
                "finished" if ready else "too close",
            )
    return dict(totals)


def possible(p, a, b, guard):
    if guard is None:
        return True
    spare = 2 * guard
    if p.group == a.group and p.start >= a.start + spare:
        return False
    if p.group == b.group and (p.end > b.start + spare or b.start - p.start > 60 * SECOND + spare):
        return False
    return a.group != b.group or a.end + SECOND // 4 <= b.start + spare


def acyclic(*slots):
    # Topological elimination on at most six crop components.
    edges = {(u.group, v.group) for slot in slots for u, v in pairwise(slot) if u.group != v.group}
    while edges:
        targets = {v for _, v in edges}
        remaining = {(u, v) for u, v in edges if u in targets}
        if remaining == edges:
            return False
        edges = remaining
    return True


def minimum(marks, guard, blocks=False, collect=None):
    roles = defaultdict(list)
    for mark in marks:
        roles[mark.label].append(mark)
    result = {}
    timed = 0
    for sender, receiver in permutations(sorted(roles), 2):
        slots = defaultdict(list)
        for p, b in permutations(roles[receiver], 2):
            for a in roles[sender]:
                if p.n == a.n or not possible(p, a, b, guard):
                    continue
                if blocks and not acyclic((p, a, b)):
                    continue
                groups = frozenset((p.group, a.group, b.group))
                slots[p.n].append((p, a, b, groups))
                timed += len(groups) == 1
        best = 5
        for n, rows in slots.items():
            # Orient the comparison so the first return changes score.
            donors = defaultdict(list)
            for x, cue, y, groups in rows:
                donors[cue.n, len(groups) - 1].append((x, cue, y, groups))
            for p, a, b, g in rows:
                limit = best if collect is None else 2
                if b.n == n or len(g) - 1 >= limit:
                    continue
                for (r, extra), alternatives in donors.items():
                    if extra >= limit:
                        continue
                    if (abs(b.n - r) < abs(n - r)) == (abs(b.n - a.n) < abs(n - a.n)):
                        continue
                    for x, cue, y, h in alternatives:
                        if extra >= limit:
                            break
                        if x == p or y == b or (x == b and y == p):
                            continue
                        cost = len(g | h) - (2 if g.isdisjoint(h) else 1)
                        if cost >= limit:
                            continue
                        if blocks and not acyclic((p, a, b), (x, cue, y)):
                            continue
                        if collect is not None:
                            collect.add(tuple(sorted(((p, a, b), (x, cue, y)))))
                        if cost < best:
                            if collect is None:
                                limit = cost
                            best = cost
                            result[sender, receiver] = (
                                cost,
                                tuple(k.clip for k in (p, a, b, x, cue, y)),
                            )
                        if collect is None and best == len(g) - 1:
                            break
        # The largest possible cost is four links for two disjoint triples.
    return timed, result


if __name__ == "__main__":
    for panel, marks in panels(Path(sys.argv[1])):
        sizes = Counter(m.group for m in marks)
        largest = min(sizes, key=lambda g: (-sizes[g], g))
        print(
            panel,
            len(marks),
            "clicks",
            sum(m.n for m in marks),
            "components",
            len(sizes),
            "largest",
            largest,
            sizes[largest],
        )
        for desc, subset in [("full", marks), ("omit", [x for x in marks if x.group != largest])]:
            for guard in (SECOND // 40, 0, None):
                if guard is not None:
                    print(
                        desc,
                        guard,
                        pairs(subset, guard, panel == "screened" and desc == "full" and guard > 0),
                    )
                collect = (
                    set()
                    if panel == "screened" and desc == "full" and guard == SECOND // 40
                    else None
                )
                timed, result = minimum(subset, guard)
                if collect is not None:
                    minimum(subset, guard, collect=collect)
                    for left, right in sorted(collect):
                        print("one link", tuple(x.clip for x in left), tuple(x.clip for x in right))
                print(
                    desc,
                    guard,
                    "timed slots" if guard is not None else "same-group inventory",
                    timed,
                    "minimum links",
                    result,
                )
                if guard is not None and desc == "full" and panel != "50ms":
                    print("block order", minimum(subset, guard, blocks=True))
