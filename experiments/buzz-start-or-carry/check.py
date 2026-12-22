"""Independently build matches by walking A's minutes on a tenths grid."""
import hashlib
import json
import math
import os
import sys
import warnings
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import mean

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"

import rdata

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
FIELDS = ["Tag_ID", "Start_UTC", "Session", "depth_first", "fl_rate", "BUZZ_prop", "nBUZZ"]
LIMITS = (5, 100, 30, 5, 15, 1, 100, 30, 5, 15, 1, 15)


def load(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        table = rdata.read_rda(path)["mtab"]
    by_tag = {}
    for tag in ("sw05_199a", "sw05_199b", "sw05_199c",
                "sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"):
        rows = {}
        index = table[table.Tag_ID == tag][FIELDS].sort_values("Start_UTC")
        for rid, _, utc, session, depth, stroke, seconds, count in index.itertuples():
            ok = (session == "Baseline"
                  and all(math.isfinite(x) for x in (depth, stroke, seconds, count))
                  and depth >= 20 and stroke >= 0 and 0 <= seconds <= 60
                  and count >= 0 and count == int(count))
            rows[round(utc*10)] = (int(rid), bool(ok), depth, stroke, seconds, count)
        assert rows
        by_tag[tag[-4:]] = rows
    return by_tag


def context(rows, tick):
    depth = rows[tick][2]
    before = [rows[t] for t in range(tick-1800, tick, 600)]
    return (depth, depth - before[-1][2], mean(r[3] for r in before),
            mean(r[4] for r in before), sum(r[5] > 0 for r in before))


def valid(rows, start, stop):
    return all(t in rows and rows[t][1] for t in range(start, stop+1, 600))


def combine(a, b, A, B, shift):
    result = [[], []]
    timeline = sorted(B)
    for t, (rid, ok, _, _, seconds, count) in A.items():
        if not ok or seconds <= 0 or not valid(A, t-1800, t):
            continue
        arrival = t + shift*10
        j = bisect_left(timeline, arrival+900)
        if j == len(timeline):
            continue
        now = timeline[j]
        if now >= arrival+1500:
            continue
        p = bisect_right(timeline, arrival-600)-1
        if p < 0:
            continue
        pre = timeline[p]
        if not valid(B, pre-1800, now):
            continue
        vector = (seconds, *context(A, t), *context(B, pre), (now-arrival-600)/10)
        row = (a, b, rid, B[now][0], B[pre][0], int(B[pre][5] > 0), int(B[now][5] > 0))
        result[int(count > 0)].append((t, now, vector, row))
    return result


def compare(tags, shift):
    matches = set()
    for a, A in tags.items():
        for b, B in tags.items():
            if a == b or a[:3] != b[:3]:
                continue
            zero, one = combine(a, b, A, B, shift)
            edges = []
            for (at, bt, xf, xr), (az, bz, zf, zr) in product(one, zero):
                if not 3000 <= abs(bt-bz) <= 12000:
                    continue
                if not valid(A, min(at, az), max(at, az)):
                    continue
                if not valid(B, min(bt, bz), max(bt, bz)):
                    continue
                distance = [abs(x-z)/d for x, z, d in zip(xf, zf, LIMITS)]
                if max(distance) <= 1:
                    edges.append((sum(d*d for d in distance), abs(bt-bz), xr[3], zr[3], xr, zr))
            used = set()
            for _, _, i, j, xr, zr in sorted(edges):
                if i not in used and j not in used:
                    used.update((i, j))
                    matches.add((xr, zr))
    return matches


def main():
    raw_file, cases_file = map(Path, sys.argv[1:])
    tags = load(raw_file)
    observed = json.loads(cases_file.read_text(encoding="utf-8"))
    for shift, output in observed.items():
        replay = compare(tags, int(shift))
        original = {tuple(map(tuple, pair)) for pair in output["pairs"]}
        if replay != original:
            raise AssertionError((shift, len(replay-original), len(original-replay)))
        counts = Counter()
        for (a, _, *_, pre1, post1), (_, _, *_, pre0, post0) in replay:
            g = a[:3]
            counts[g, "matches"] += 1
            counts[g, "pre1"] += pre1
            counts[g, "pre0"] += pre0
            counts[g, "post1"] += post1
            counts[g, "post0"] += post0
        for group in ("199", "182", "186"):
            expected = output["scores"][group]
            assert counts[group, "matches"] == expected["matches"]
            assert [counts[group, "pre1"], counts[group, "pre0"]] == expected["pre"]
            assert [counts[group, "post1"], counts[group, "post0"]] == expected["post"]
        print(f"{shift} s: {len(replay)} matches and all endpoint counts agree")


if __name__ == "__main__":
    main()
