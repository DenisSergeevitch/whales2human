"""Reused S01 annotations and first S06 array only. Python 3.10+."""

import csv
import hashlib
import math
import struct
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[2]
END = {"078a": 35538, "085a": 34153, "090b": 32423}
HASH = {
    "dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "078a.bin": "6a09150c1170d4ce173b0a352bb23a10ddb1fc44df9f87be73074f87814d2cd4",
    "085a.bin": "ea706b491076bdde3dae38cae84a79e826c6333a12acc01f590de5f7f1e76f5f",
    "090b.bin": "20d1d493e84cb047c1040e8a6af1ef4fa97234cdac526bd7faea4cbed22d45a0",
    "coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "second.txt": "5f45f234d65885b66c0d6fc34f81e3828fc38dd70c8265bc8a3e4abd3ebbcf73",
    "deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
}


def read(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASH[path.name]:
        raise ValueError(path.name)
    return data


def verify():
    matches = (
        read(ROOT / "experiments/tag-names/second.txt")
        .decode()
        .split("2. The rule where")[1]
        .splitlines()
    )
    wear = list(
        csv.DictReader(
            read(ROOT / "experiments/behaviour-labels/deployments.csv")
            .decode()
            .splitlines()
        )
    )
    for t, end in END.items():
        name = "sw15_" + t
        row = next(x for x in matches if x.startswith(name))
        assert row.split()[2:6] == ["5151", "3", "of", "3"] and "named;" in row
        w = next(x for x in wear if x["tag"] == name)
        assert int(w["on_whale_s"]) == 0 and int(w["off_whale_s"]) == end


def inputs(folder):
    verify()
    p = {}
    for t in END:
        data = read(folder / (t + ".bin"))
        assert data[172:173] == b"p"
        p[t] = struct.unpack_from(f"<{(len(data) - 184) // 8}d", data, 184)
    marks = defaultdict(list)
    calls = {}
    for i, r in enumerate(
        csv.DictReader(read(folder / "dialogues.csv").decode().splitlines()), 2
    ):
        t = r["REC"][2:6]
        if t[:3] not in {"078", "085", "090"}:
            continue
        gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, min(29, int(r["nClicks"])))]
        clicks = list(accumulate(gaps, initial=Decimal(r["TsTo"])))
        calls[i] = t, int(r["Whale"]), gaps, clicks
        marks[t].extend((c, i) for c in clicks)
    links = defaultdict(list)
    for r in csv.DictReader(read(ROOT / "tools/coda-pairs.csv").decode().splitlines()):
        if r["table"] == "dialogues":
            i, j = int(r["line"]), int(r["other_line"])
            links[i].append(j)
            links[j].append(i)
    return p, calls, marks, links


def clean(i, calls, marks):
    t, _, g, c = calls[i]
    if len(g) < 4 or min(g[:4]) < Decimal(".015"):
        return "short or malformed"
    if any(
        j != i and x <= c[4] and any(abs(x - y) <= Decimal(".002") for y in c[:5])
        for x, j in marks[t]
    ):
        return "competing"
    return ""


def partner(i, calls, marks, links):
    if len(links[i]) != 1:
        return None
    (j,) = links[i]
    if links[j] != [i] or calls[j][1] != 1 or clean(j, calls, marks):
        return None
    a, b = calls[i][2][:4], calls[j][2][:4]
    if max(abs(x - y) for x, y in zip(a, b)) > Decimal(".002"):
        return None
    if (sum(a) < 0.5) != (sum(b) < 0.5):
        return None
    return j


def state(p, k):
    d = median(p[k - 9 : k + 1])
    v = (d - median(p[k - 59 : k - 49])) / 5
    return d, v


def opportunities(data, shift=0, strict=False, verbose=False):
    p, calls, marks, links = data
    rows = []
    for t, end in END.items():
        counts = Counter()
        tag = [i for i in calls if calls[i][0] == t]
        own = [calls[i][3][0] for i in tag if calls[i][1] == 1]
        previous = -10
        for i in sorted(tag, key=lambda i: (calls[i][3][:5][-1], i)):
            _, role, _, c = calls[i]
            if role == 1:
                counts["wearer"] += 1
                continue
            reason = clean(i, calls, marks)
            if reason:
                counts[reason] += 1
                continue
            fast = c[4] - c[0] < 0.5
            first = math.ceil(c[0] * 10) - 1 + shift
            k = math.floor(c[4] * 10) + shift
            lo, hi = math.floor(c[0] * 10) + shift - 160, k + 50
            if (
                lo < 300
                or hi >= 10 * (end - 30)
                or (t == "078a" and lo <= 39991 <= hi)
                or not all(map(math.isfinite, p[t][lo : hi + 1]))
            ):
                counts["coverage fast" if fast else "coverage slow"] += 1
                continue
            if strict:
                j = partner(i, calls, marks, links)
                if j is None:
                    counts["no counterpart"] += 1
                    continue
                if verbose:
                    print("link", i, j, "B minus A", c[0] - calls[j][3][0])
            if c[4] - previous < 10:
                counts["thinned"] += 1
                continue
            previous = c[4]
            d, v = state(p[t], first)
            stage = (
                d <= 10,
                (v > 0.2) - (v < -0.2),
                any(c[0] - 10 <= x < c[0] for x in own),
            )
            rows.append((t, i, stage, d, v, k, fast))
            counts["fast" if fast else "slow"] += 1
        if verbose:
            print(t, len(tag), sum(len(calls[i][3]) for i in tag), dict(counts))
    return rows


def errors(pressure, tick, actual, sham):
    depth, speed = state(pressure, tick)
    target = median(pressure[tick + 41 : tick + 51])
    trend = depth + 5 * speed
    return [abs(depth - target)] + [
        abs(max(0, trend + step) - target) for step in (0, actual, sham)
    ]


def compare(rows, p, omit="", verbose=False):
    used = set()
    out = defaultdict(list)
    possible = Counter()
    for t, i, s, d, v, k, f in rows:
        if t == omit:
            continue
        pool = [
            (abs(d - x) / 3 + abs(v - y) / 0.4, j, g)
            for u, j, z, x, y, _, g in rows
            if u != omit and u < t and z == s and abs(d - x) <= 3 and abs(v - y) <= 0.4
        ]
        if any(g != f for _, _, g in pool):
            possible[t] += 1
        best = min((e for e in pool if e[1] not in used), default=None)
        if not best:
            continue
        _, j, g = best
        used.add(j)

        e = errors(p[t], k, f, g)
        back = errors(p[t], k - 100, f, g)
        out[t].append((f != g, *e, back[3] - back[2]))
        if verbose:
            print(
                "match", i, j, int(f), int(g), s, *[round(x, 6) for x in out[t][-1][1:]]
            )
    print("possible", dict(possible))
    overall = []
    for t, values in out.items():
        summary = [mean(col) for col in zip(*values)]
        overall.append(summary)
        print(
            t,
            len(values),
            sum(v[0] for v in values),
            *[round(x, 6) for x in summary[1:]],
        )
    if overall:
        print("date mean", *[round(mean(col), 6) for col in list(zip(*overall))[1:]])
    return out


if __name__ == "__main__":
    data = inputs(Path(sys.argv[1]))
    for strict, shift in [(False, 0), (True, 0), (False, -2), (False, 2)]:
        print("two tags", strict, "shift", shift, "hold trend actual sham pre-gain")
        rows = opportunities(data, shift, strict, not shift)
        compare(rows, data[0], verbose=not shift)
        if not strict and not shift:
            for t in END:
                print("remove", t)
                compare(rows, data[0], t)
