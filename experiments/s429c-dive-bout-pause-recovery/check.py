#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for S429C dive bout duration vs pause recovery."""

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


def ols_beta_x(pairs: list[tuple[float, float, float]]) -> float | None:
    if len(pairs) < 10:
        return None
    n = float(len(pairs))
    sx = sum(p[0] for p in pairs)
    sy = sum(p[1] for p in pairs)
    sz = sum(p[2] for p in pairs)
    sxx = sum(p[0] * p[0] for p in pairs)
    szz = sum(p[2] * p[2] for p in pairs)
    sxz = sum(p[0] * p[2] for p in pairs)
    sxy = sum(p[0] * p[1] for p in pairs)
    szy = sum(p[2] * p[1] for p in pairs)
    a = [[n, sx, sz], [sx, sxx, sxz], [sz, sxz, szz]]
    d = det3(a)
    if abs(d) <= 1e-12:
        return None
    a1 = [[n, sy, sz], [sx, sxy, sxz], [sz, szy, szz]]
    return det3(a1) / d


def load_data(data_dir: Path) -> dict[str, list[tuple[float, float]]]:
    allowed = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        f.readline()
        for line in f:
            parts = [p.strip('"') for p in line.strip().split()]
            if len(parts) >= 5:
                allowed.add(parts[1])
    clicks: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        f.readline()
        for line in f:
            parts = line.strip().split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            if tag not in allowed:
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
    pause_min = 10.0 if spec == "G1" else (3.0 if spec == "G2" else 5.0)
    min_depth = 200.0 if spec == "G4" else None
    tag_betas: dict[str, float] = {}
    total_pairs = 0
    for tag, series in clicks.items():
        if len(series) < 10:
            continue
        bouts = []
        s0 = 0
        for i in range(1, len(series)):
            if series[i][0] - series[i - 1][0] > pause_min:
                seg = series[s0:i]
                bouts.append((seg[0][0], seg[-1][0], len(seg), sum(p[1] for p in seg) / len(seg)))
                s0 = i
        seg = series[s0:]
        bouts.append((seg[0][0], seg[-1][0], len(seg), sum(p[1] for p in seg) / len(seg)))
        pairs = []
        for k in range(len(bouts) - 1):
            t0, t1, n1, zm1 = bouts[k]
            nt0, _nt1, n2, _zm2 = bouts[k + 1]
            if n1 < 5 or n2 < 5:
                continue
            dur = t1 - t0
            pause = nt0 - t1
            if dur <= 0.0 or not (pause_min < pause <= 60.0):
                continue
            if min_depth is not None and zm1 < min_depth:
                continue
            pairs.append((math.log(dur), math.log(pause), zm1 / 1000.0))
        b = ols_beta_x(pairs)
        if b is not None:
            tag_betas[tag] = b
            total_pairs += len(pairs)
    if spec == "G3":
        by_day: dict[str, list[float]] = defaultdict(list)
        for tag, b in tag_betas.items():
            did = tag[:-1] if tag and tag[-1].isalpha() else tag
            by_day[did].append(b)
        vals = [sum(v) / len(v) for v in by_day.values()]
    else:
        vals = list(tag_betas.values())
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
        units, pairs, mean_beta, pos_units = eval_spec(clicks, spec)
        ref = scored["results"][spec]
        assert units == ref["units"], (spec, units, ref["units"])
        assert pairs == ref["pairs"], (spec, pairs, ref["pairs"])
        assert pos_units == ref["pos_units"], (spec, pos_units, ref["pos_units"])
        diff = abs(mean_beta - ref["mean_beta"])
        max_diff = max(max_diff, diff)
        assert diff < 1e-9, (spec, mean_beta, ref["mean_beta"], diff)
    print(f"CHECK_PASS max_diff={max_diff:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
