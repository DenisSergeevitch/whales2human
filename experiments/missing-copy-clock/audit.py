"""Audit support, never infer silence. Python 3.12 + scipy, run from root."""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat

CLICKS = "8b254a42317c6517e977df828acb88cb8f25a11411685fd27f90df82408bb8b7"


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected version of {path.name}")
    return path


def inputs(data):
    pins = {name: h for h, name in (line.split() for line in
            Path("experiments/inputs.sha256").read_text().splitlines() if line and not line.startswith("#"))}
    retag = verify(data / "retag.csv", pins["retag.csv"])
    calls = defaultdict(list)
    with retag.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if row["Tag"] in ("sw100a", "sw100b"):
                gaps = tuple(D(row[f"ICI{k}"]) for k in range(1, int(float(row["nClicks"]))))
                calls[row["Tag"][-1]].append((D(row["TsTo"]), i, row["Focal"] == "1.0", gaps))
    depth, clicks = {}, {"a": set(), "b": set()}
    for tag in "ab":
        name = f"S06/sw15_100{tag}prh10.mat"
        mat = loadmat(verify(data / name, pins[name]), variable_names=["p", "fs"])
        if mat["fs"].item() != 10:
            raise ValueError(name)
        depth[tag] = mat["p"].ravel()
        calls[tag].sort()
    with verify(data / "pair.txt", CLICKS).open("rb") as f:
        for line in f:
            if b'"sw15_100' in line:
                _, time, tag, _ = line.split()
                if tag in (b'"sw15_100a"', b'"sw15_100b"'):
                    clicks[chr(tag[-2])].add(D(time.decode()))
    if not all(clicks.values()):
        raise ValueError("Missing click stream")
    return calls, depth, {tag: sorted(stream) for tag, stream in clicks.items()}


def bands(stream, t, sign, shift=0, erase=False):
    """Closed union in common clock-error coordinates. No unobserved filler."""
    lo, hi = bisect_left(stream, t - shift - 6), bisect_right(stream, t - shift + 6)
    result = []
    for u in sorted(sign * (x + shift - t) for x in stream[lo:hi]
                    if not (erase and abs(x - t) <= 6)):
        a, b = max(D(-5), u - 1), min(D(5), u + 1)
        if result and result[-1][1] >= a:
            result[-1] = (result[-1][0], max(result[-1][1], b))
        else:
            result.append((a, b))
    return result


def has(union, error):
    return any(a <= error <= b for a, b in union)


def span(tag, t, pad, p):
    first, last = round(10 * (t - 60 - pad)), round(10 * (t + 30 + pad))
    return {
        "pressure": 0 <= first <= last < len(p) and np.isfinite(p[first:last+1]).all(),
        "wear": first >= 0 and last < {"a": 205100, "b": 339170}[tag],
        "fault_free": tag != "b" or first > 20 or last < 0,
    }


def count_range(unions):
    edges = sorted({D(-5), D(5)} | {x for group in unions for pair in group for x in pair})
    probes = edges + [(x + y) / 2 for x, y in pairwise(edges)]
    values = [sum(has(group, x) for group in unions) for x in probes]
    return min(values), max(values)


def audit(calls, raw, clicks):
    repaired = {"a": raw["a"][:205100], "b": raw["b"][:339200].copy()}
    repaired["b"][:21] = raw["b"][21]
    cases = {}
    for a, b, sign in (("a", "b", 1), ("b", "a", -1)):
        stats = Counter()
        previous = D("-Infinity")
        for s, line, focal, gaps in calls[a]:
            if not focal:
                continue
            stats["focal"] += 1
            if s - previous > 60:
                bout = (a, line)
            previous = s
            t = s - sign * 2751
            disputes, copies = [], []
            for v, _, own, g in calls[b]:
                if not own:
                    copies.append(abs(v - t))
                elif (g and len(g) == len(gaps) and min(g + gaps) > 0
                      and all(abs(x-y) <= D(".002") for x, y in zip(gaps, g))):
                    disputes.append(abs(v - t))
            if min(disputes, default=99) <= 2:
                stats["double"] += 1
                continue
            if min(copies, default=99) <= 1:
                stats["copy"] += 1
                continue
            i, j = round(s*10), round(t*10)
            for name, p in (("raw", raw), ("parent", repaired)):
                if not (0 <= i < len(p[a]) and 0 <= j < len(p[b])):
                    stats[name+"_outside"] += 1
                elif p[a][i] >= 5 and p[b][j] >= 5:
                    stats[name+"_deep"] += 1
                else:
                    stats[name+"_shallow"] += 1
            if not (0 <= i < len(repaired[a]) and 0 <= j < len(repaired[b])
                    and repaired[a][i] >= 5 and repaired[b][j] >= 5):
                continue
            for pad in (0, 5):
                masks = [span(a, s, 0, raw[a]), span(b, t, pad, raw[b])]
                for key in masks[0]:
                    stats[f"fail_{pad}_{key}"] += int(not all(m[key] for m in masks))
            stable = (all(all(m.values()) for m in masks)
                      and raw[b][j-50:j+51].min() >= 5
                      and min(disputes, default=99) > 7 and min(copies, default=99) > 6)
            stats["stable"] += int(stable)
            if bands(clicks[b], t, sign, erase=True):
                raise AssertionError("Erasure failed")
            near = abs(raw[a][i] - raw[b][j]) < 100
            cases[line] = (bout, near, stable, [bands(clicks[b], t, sign, h) for h in (0, -60, 60)])
        print(a, "samples", len(raw[a]), "click times", len(clicks[a]), dict(stats))
    return cases


def report(cases):
    largest = Counter(row[0] for row in cases.values()).most_common(1)[0][0]
    groups = defaultdict(list)
    print("line bout gap<100 stable nominal all/partial/none grid -60 +60")
    for line, (bout, near, stable, triples) in cases.items():
        group, early, late = triples
        status = "all" if group == [(-5, 5)] else "partial" if group else "none"
        print(line, "".join(map(str, bout)), int(near), int(stable), int(has(group, 0)), status,
              int(all(has(group, x) for x in (-5, 0, 5))), int(early == [(-5, 5)]), int(late == [(-5, 5)]))
        if stable:
            for name in ("total", bout, "near" if near else "far", "without largest" if bout != largest else "largest"):
                groups[name].append(triples)
    print("stable groups: n nominal all partial none grid -60 +60 common range")
    for key, values in groups.items():
        actual, early, late = zip(*values)
        full = actual.count([(-5, 5)])
        print(key, len(actual), sum(has(u, 0) for u in actual), full,
              sum(bool(u) for u in actual)-full, actual.count([]),
              sum(all(has(u, x) for x in (-5, 0, 5)) for u in actual),
              early.count([(-5, 5)]), late.count([(-5, 5)]), count_range(actual))


if __name__ == "__main__":
    report(audit(*inputs(Path(sys.argv[1]))))
