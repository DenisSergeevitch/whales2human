"""Recount via rational matching, T-3678 published keys and explicit sample IDs."""

import csv
import runpy
import sys
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ROSTER = "b56b8a6d648ddd7079108c95c9027d68a4cd4be7d1f90a664c38a7fd8e5ce57c"


def rows(file, digest):
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError("Digest mismatch")
    with file.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def reconstruct(path):
    tags, start, end, gaps, role = {}, {}, {}, {}, {}
    streams = defaultdict(list)
    for i, row in enumerate(rows(path, S19A), 2):
        tag = row["Tag"].removeprefix("sw")
        if tag not in ["078a", "078c", "090a", "090b", "091a", "091b"]:
            continue
        tags[i] = tag
        streams[tag].append(i)
        n = int(row["nClicks"])
        gaps[i] = [F(row["ICI" + str(j)]) for j in range(1, n)] if 3 <= n <= 41 else []
        start[i] = F(row["TsTo"])
        end[i] = start[i] + sum(gaps[i])
        w = row["Whale"]
        role[i] = (
            1
            if w == "1" and row["Focal"] == "1.0"
            else -1
            if w not in ("", "1") and row["Focal"] == "0.0"
            else 0
        )

    def equivalent(i, j):
        a, b = gaps[i], gaps[j]
        return (
            a
            and len(a) == len(b)
            and min(a + b) > 0
            and all(abs(u - v) <= F(2000000001, 10**12) for u, v in zip(a, b))
        )

    recent, paired = set(), {}
    for x, y, ms in [
        ("078a", "078c", 2466838),
        ("090a", "090b", 1449715),
        ("091a", "091b", 2000202),
    ]:
        near, veto = defaultdict(list), set()
        for i in streams[x]:
            for j in streams[y]:
                if not equivalent(i, j):
                    continue
                if role[i] == role[j] == 1:
                    veto.update([i, j])
                if all(abs(1000 * (t[i] - t[j]) - ms) <= 500 for t in (start, end)):
                    near[i].append(j)
                    near[j].append(i)
        for tag in [x, y]:
            old = None
            for b in sorted(streams[tag], key=start.get):
                if role[b] != -1 or len(near[b]) != 1 or len(gaps[b]) != 4:
                    continue
                (a,) = near[b]
                if role[a] != 1 or len(near[a]) != 1 or a in veto:
                    continue
                if (gaps[b][-1] > gaps[b][-2]) != (gaps[a][-1] > gaps[a][-2]):
                    continue
                paired[b] = a
                if old and all(end[p] <= start[q] <= start[p] + 10 for p, q in zip(old, (a, b))):
                    recent.add(b)
                old = (a, b)
    ascent = set()
    for row in rows(HERE.parent / "call-influence/results/deletions.csv", ROSTER):
        if row["current"]:
            a, b = (int(s.split(":")[1]) for s in row["current"].split("/"))
            assert paired[b] == a
            ascent.add(b)
    return {b: (tags[b], end[b] * 10 // 1 + 10) for b in paired}, recent, ascent


def check(path):
    loc, recent, ascent = reconstruct(path)
    audit = runpy.run_path(str(HERE / "audit.py"))
    with redirect_stdout(StringIO()):
        rs, prev, us = audit["panels"](audit["marks"](path))
    assert loc == {m.line: (m.tag, m.t) for m in rs}
    assert recent == {m.line for m in prev} and ascent == {m.line for m in us}
    assert (len(loc), len(recent), len(ascent)) == (123, 90, 68)
    assert len(set(loc.values())) == 123

    def samples(b, offsets, shift=0):
        tag, t = loc[b]
        return {(tag, t + i + shift) for i in offsets}

    future = [*range(1, 11), *range(41, 51)]
    full = [*range(-49, -39), *range(-9, 1), *future]

    def shared(d, r_offsets=future, u_start=1):
        pool = set().union(*(samples(b, range(u_start, 41), d) for b in ascent))
        return {b for b in loc if samples(b, r_offsets) & pool}

    for d in (-600, *range(-10, 11), 600):
        assert shared(d) == {m.line for m in audit["overlap"](rs, us, d)}
    assert shared(0, full, -9) == {
        m.line for m in audit["overlap"](rs, us, intervals=audit["FULL"], first=-9)
    }
    assert shared(0, range(1, 51)) == {
        m.line for m in audit["overlap"](rs, us, intervals=[(1, 50)])
    }
    # Independent shifts: intersect each U's samples over its positions
    # only AFTER testing whether each position hits this R window.
    shifts = range(-5, 6)
    forced = set()
    for b in loc:
        possible = {dr: samples(b, future, dr) for dr in shifts}
        for u in ascent:
            if loc[b][0] != loc[u][0] or abs(loc[b][1] - loc[u][1]) > 60:
                continue
            positions = [samples(u, range(1, 41), du) for du in shifts]
            possible = {
                dr: ticks for dr, ticks in possible.items() if any(not ticks & p for p in positions)
            }
        if not possible:
            forced.add(b)
    assert len(forced) == 75
    march = {b for b in loc if loc[b][0].startswith("078")}
    # Exact per-row gain in units of one millionth, from published means.
    scores = {b: 2 * (190905 - 175436) if b in recent else 0 for b in march}
    for drop, expected in [(set(), F(14521, 3)), (ascent, F(28094, 9)), (shared(0), F(-316))]:
        assert mean([mean(F(scores[b]) for b in march - drop), F(-509), F(-439)]) == expected
    assert march - shared(0) == {1478}
    assert (march & recent) - ascent == {1335}
    assert forced & march == march - {1478}
    assert set.union(*(shared(d) for d in range(-10, 11))) & march == march - {1478}
    assert len(samples(1335, future) & samples(1334, range(1, 41))) == 10
    print("Matched 123 reversal locators, 90 recent, 68 published ascent keys.")
    print("All 23 shifts, past inputs, spans, 75 forced and three gain checks passed.")

    example = next(iter(rs))
    for lag in range(-60, 61):
        other = example._replace(end=example.end + audit["D"](lag) / 10)
        expected = bool(set(future) & set(range(lag + 1, lag + 41)))
        assert audit["hit"](example, other) == expected
        assert not audit["hit"](example, other._replace(tag="other"))
    print("121 boundary placements and their different-tag controls passed.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
