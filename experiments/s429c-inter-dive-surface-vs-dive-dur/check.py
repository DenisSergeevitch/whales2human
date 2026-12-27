#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S429C dive duration vs inter-dive recovery gap."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def load_data(data_dir: Path) -> dict[str, list[tuple[float, float]]]:
    listed = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                listed.add(parts[1])
    clicks: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in listed:
                continue
            try:
                t = float(parts[1])
                z = float(parts[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                clicks[tag].append((t, z))
    for tag in clicks:
        clicks[tag].sort(key=lambda x: x[0])
    return clicks


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    denom = math.sqrt(sum((v - mx) ** 2 for v in rx) * sum((v - my) ** 2 for v in ry))
    if denom <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / denom


def log_slope(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    lx = [math.log(v) for v in x]
    ly = [math.log(v) for v in y]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    sxx = sum((v - mx) ** 2 for v in lx)
    if sxx <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sxx


def eval_spec(clicks: dict[str, list[tuple[float, float]]], spec: str) -> tuple[int, int, float, int]:
    gap_lo = 300.0 if spec == "G3" else 120.0
    gap_hi = 1800.0 if spec == "G3" else 3600.0
    inc_lo = spec == "G3"
    min_z_k = 400.0 if spec == "G4" else 200.0

    tag_vals: dict[str, float] = {}
    total_pairs = 0
    for tag, series in clicks.items():
        if not series:
            continue
        dives = []
        s0 = 0
        for i in range(1, len(series)):
            if series[i][0] - series[i - 1][0] > 120.0:
                dives.append(series[s0:i])
                s0 = i
        dives.append(series[s0:])
        pairs = []
        for k in range(len(dives) - 1):
            d0, d1 = dives[k], dives[k + 1]
            if len(d0) < 30 or len(d1) < 30:
                continue
            dur0, dur1 = d0[-1][0] - d0[0][0], d1[-1][0] - d1[0][0]
            if dur0 < 300.0 or dur1 < 300.0:
                continue
            if max(p[1] for p in d0) < min_z_k or max(p[1] for p in d1) < 200.0:
                continue
            gap = d1[0][0] - d0[-1][0]
            if ((gap >= gap_lo) if inc_lo else (gap > gap_lo)) and gap <= gap_hi:
                pairs.append((dur0, gap))
        xs, ys = [p[0] for p in pairs], [p[1] for p in pairs]
        v = log_slope(xs, ys) if spec == "G1" else spearman(xs, ys)
        if v is not None:
            tag_vals[tag] = v
            total_pairs += len(pairs)

    if spec == "G2":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            did = tag[:-1] if tag and tag[-1].isalpha() else tag
            by_day[did].append(v)
        vals = [sum(u) / len(u) for u in by_day.values()]
    else:
        vals = list(tag_vals.values())
    return len(vals), total_pairs, sum(vals) / len(vals), sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    clicks = load_data(args.data_dir)
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        units, pairs, mean_stat, pos_units = eval_spec(clicks, spec)
        ref = scored["results"][spec]
        assert units == ref["units"], (spec, units, ref["units"])
        assert pairs == ref["pairs"], (spec, pairs, ref["pairs"])
        assert pos_units == ref["pos_units"], (spec, pos_units, ref["pos_units"])
        diff = abs(mean_stat - ref["mean_stat"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_stat, ref["mean_stat"], diff)
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
