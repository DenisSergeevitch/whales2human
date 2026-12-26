#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S429C descent click-onset depth vs max dive depth."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def det3(m: list[list[float]]) -> float:
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def partial_ols(rows: list[tuple[float, float, float]]) -> float | None:
    if len(rows) < 6:
        return None
    n = float(len(rows))
    sx = sum(r[0] for r in rows)
    sz = sum(r[1] for r in rows)
    sy = sum(r[2] for r in rows)
    sxx = sum(r[0] * r[0] for r in rows)
    szz = sum(r[1] * r[1] for r in rows)
    sxz = sum(r[0] * r[1] for r in rows)
    sxy = sum(r[0] * r[2] for r in rows)
    szy = sum(r[1] * r[2] for r in rows)
    a = [[n, sx, sz], [sx, sxx, sxz], [sz, sxz, szz]]
    d = det3(a)
    if abs(d) <= 1e-12:
        return None
    a1 = [[n, sy, sz], [sx, sxy, sxz], [sz, szy, szz]]
    return det3(a1) / d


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
    rx = avg_ranks(x)
    ry = avg_ranks(y)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    sxx = sum((v - mx) ** 2 for v in rx)
    syy = sum((v - my) ** 2 for v in ry)
    denom = math.sqrt(sxx * syy)
    if denom <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / denom


def slope(x: list[float], y: list[float]) -> float | None:
    if len(x) < 6:
        return None
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    sxx = sum((v - mx) ** 2 for v in x)
    if sxx <= 1e-12:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx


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


def eval_spec(clicks: dict[str, list[tuple[float, float]]], spec: str) -> tuple[int, int, float, int]:
    drop_last = spec == "G4"
    tag_vals: dict[str, float] = {}
    total_dives = 0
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
        if drop_last and dives:
            dives = dives[:-1]
        dvs = []
        for dv in dives:
            if len(dv) < 30 or (dv[-1][0] - dv[0][0]) < 300.0:
                continue
            mz = max(p[1] for p in dv)
            zf = dv[0][1]
            if mz < 200.0 or not (zf < mz):
                continue
            th = 0.70 * mz
            bl = []
            for i in range(len(dv) - 1):
                if dv[i][1] >= th and dv[i + 1][1] >= th:
                    dt = dv[i + 1][0] - dv[i][0]
                    if 0.2 <= dt <= 2.0:
                        bl.append(math.log(dt))
            mb = (sum(bl) / len(bl)) if len(bl) >= 10 else None
            dvs.append((zf, mz, mb))
        if spec == "G1":
            rows = [(zf / 1000.0, mz / 1000.0, mb) for zf, mz, mb in dvs if mb is not None]
            v = partial_ols(rows)
            if v is not None:
                tag_vals[tag] = v
                total_dives += len(rows)
        elif spec == "G2":
            v = spearman([d[0] for d in dvs], [d[1] for d in dvs])
            if v is not None:
                tag_vals[tag] = v
                total_dives += len(dvs)
        else:
            v = slope([d[0] for d in dvs], [d[1] for d in dvs])
            if v is not None:
                tag_vals[tag] = v
                total_dives += len(dvs)
    if spec == "G3":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, v in tag_vals.items():
            did = tag[:-1] if tag and tag[-1].isalpha() else tag
            by_day[did].append(v)
        vals = [sum(u) / len(u) for u in by_day.values()]
    else:
        vals = list(tag_vals.values())
    return len(vals), total_dives, sum(vals) / len(vals), sum(1 for x in vals if x > 0.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    clicks = load_data(args.data_dir)
    max_diff = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        units, dives, mean_stat, pos_units = eval_spec(clicks, spec)
        ref = scored["results"][spec]
        assert units == ref["units"], (spec, units, ref["units"])
        assert dives == ref["dives"], (spec, dives, ref["dives"])
        assert pos_units == ref["pos_units"], (spec, pos_units, ref["pos_units"])
        diff = abs(mean_stat - ref["mean_stat"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_stat, ref["mean_stat"], diff)
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
