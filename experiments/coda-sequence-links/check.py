"""Independent ordered recount. No imports from the analysis or its parent."""
import csv
from fractions import Fraction
import hashlib
import io
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]


def read(path, digest, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected {path.name}")
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))


def inputs(path):
    table = read(path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    cells = {"119": {}, "090": {}, "091": {}}
    for number, item in enumerate(table, 2):
        tag = item["REC"].strip()[:6]
        day = tag[2:5]
        if day not in cells or tag not in ("sw" + day + "a", "sw" + day + "b"):
            continue
        if int(item["nClicks"]) != 5:
            continue
        start = Fraction(item["TsTo"])
        intervals = tuple(Fraction(item["ICI" + str(k)]) * 1000 for k in range(1, 5))
        end = start + sum(intervals) / 1000
        if min(intervals) <= 0:
            continue
        if tag == "sw119b" and start <= Fraction("1023.2") and end >= Fraction("1019.2"):
            continue
        if tag == "sw091a" and start <= 6432 <= end:
            continue
        cells[day][number] = (tag[-1], start, intervals)
    roster = read(ROOT / "tools/coda-pairs.csv",
                  "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b", True)
    links = [(int(x["line"]), int(x["other_line"])) for x in roster
             if x["table"] == "dialogues" and int(x["part"]) == 0]
    for day, rows in cells.items():
        ref = {(a, b) for a, b in links if a in rows and b in rows}
        assert len({q for e in ref for q in e}) == 2 * len(ref)
        assert all(rows[a][0] == "a" and rows[b][0] == "b" for a, b in ref)
        time = {k: v[1] for k, v in rows.items()}
        edges = {}
        for i, (tag, _, x) in rows.items():
            if tag == "a":
                for j, (other, _, y) in rows.items():
                    if other == "b" and all(abs(m - n) <= 2 for m, n in zip(x, y)):
                        edges[i, j] = max(abs(m - n) for m, n in zip(x, y))
        yield day, ref, time, edges


def grid(edges, t):
    """Longest common subsequence on unique starts. Track all optima by bitsets."""
    ix = {z: i + 1 for i, z in enumerate(sorted({t[a] for a, _ in edges}))}
    iy = {z: i + 1 for i, z in enumerate(sorted({t[b] for _, b in edges}))}
    allowed = {}
    for k, (a, b) in enumerate(edges):
        cell = ix[t[a]], iy[t[b]]
        allowed[cell] = allowed.get(cell, 0) | (1 << k)
    prev = [(0, 0, 0)] * (len(iy) + 1)
    for i in range(1, len(ix) + 1):
        row = [(0, 0, 0)]
        for j in range(1, len(iy) + 1):
            # Maximize count, intersect compulsory sets, unite possible sets.
            x, y = prev[j], row[-1]
            opt, must, may = x if x[0] > y[0] else y
            if x[0] == y[0]:
                must &= x[1]
                may |= x[2]
            flags = allowed.get((i, j), 0)
            if flags:
                length, definite, candidates = prev[j-1]
                candidates |= flags
                if flags.bit_count() == 1:
                    definite |= flags
                if length + 1 > opt:
                    opt, must, may = length + 1, definite, candidates
                elif length + 1 == opt:
                    must &= definite
                    may |= candidates
            row.append((opt, must, may))
        prev = row
    n, must, may = prev[-1]
    return n, *({e for i, e in enumerate(edges) if mask >> i & 1} for mask in (must, may))


def recount(graph, ref, time):
    size, fixed, maybe = grid(graph, time)
    out = [len(ref), len(graph), size, len(fixed & ref), len(fixed - ref), len(maybe - ref)]
    for side in (0, 1):
        owners = {e[1-side]: e[side] for e in ref}
        one, two = [0, 0], [0, 0]
        for real in ref:
            alternatives = {e for e in graph if e[side] == real[side] and e != real}
            if not alternatives:
                continue
            without = {e for e in graph if real[1-side] not in e}
            for k, panel in enumerate(grid(without, time)[1:]):
                one[k] += bool(alternatives & panel)
            for alt in alternatives:
                other = owners.get(alt[1-side])
                if other is not None:
                    reduced = {e for e in without if other not in e}
                    for k, panel in enumerate(grid(reduced, time)[1:]):
                        two[k] += alt in panel
        out.extend(one + two)
    return out


if __name__ == "__main__":
    expected = {
        1: [366, 277, 274, 274, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        2: [366, 319, 286, 284, 0, 2, 1, 3, 1, 5, 1, 2, 1, 5],
    }
    tables = list(inputs(Path(sys.argv[1])))
    print("ms date N edges size reference extra possible_extra | A once/possible twice/possible | B likewise")
    for ms in expected:
        parts = []
        for day, ref, t, edges in tables:
            stats = recount({e for e, d in edges.items() if d <= ms}, ref, t)
            print(ms, day, *stats)
            parts.append(stats)
        totals = list(map(sum, zip(*parts)))
        print(ms, "all", *totals)
        assert totals == expected[ms]
    print("Independent grid recount agrees.")
