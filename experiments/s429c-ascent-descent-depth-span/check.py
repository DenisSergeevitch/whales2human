#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for s429c-ascent-descent-depth-span."""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def load_listed(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with path.open("r", encoding="utf-8", errors="replace") as f:
        r = csv.reader(f, delimiter=" ")
        next(r, None)
        for row in r:
            row = [c for c in row if c != ""]
            if len(row) >= 3:
                out[row[1].strip('"')] = row[2].strip('"')
    return out


def load_all(path: Path) -> dict[str, list[tuple[float, float]]]:
    data: dict[str, list[tuple[float, float]]] = defaultdict(list)
    with path.open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            try:
                t = float(parts[1].strip('"'))
                z = float(parts[3].strip('"'))
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                data[tag].append((t, z))
    for tag in data:
        data[tag].sort(key=lambda pair: pair[0])
    return data


def eval_spec(
    data: dict[str, list[tuple[float, float]]],
    listed: dict[str, str] | None,
    min_max_z: float,
    normalize: bool,
) -> dict:
    tag_means: list[float] = []
    reg_vals: dict[str, list[float]] = defaultdict(list)
    total_dives = 0

    for tag in sorted(data):
        if listed is not None and tag not in listed:
            continue
        pts = data[tag]
        n = len(pts)
        if n < 30:
            continue
        usual = [False] * n
        for i in range(n):
            gp = 9.0 if i == 0 else (pts[i][0] - pts[i - 1][0])
            gn = 9.0 if i == n - 1 else (pts[i + 1][0] - pts[i][0])
            usual[i] = (gp > 0.2) and (gn > 0.2)

        starts = [0]
        for i in range(n - 1):
            if pts[i + 1][0] - pts[i][0] > 600.0:
                starts.append(i + 1)
        ends = starts[1:] + [n]

        dive_vals: list[float] = []
        for s, e in zip(starts, ends):
            if e - s < 30:
                continue
            if pts[e - 1][0] - pts[s][0] < 300.0:
                continue
            i_peak = s
            max_z = pts[s][1]
            for i in range(s + 1, e):
                if pts[i][1] > max_z:
                    max_z = pts[i][1]
                    i_peak = i
            if max_z < min_max_z:
                continue
            i_first = -1
            i_last = -1
            for i in range(s, e):
                if usual[i]:
                    if i_first == -1:
                        i_first = i
                    i_last = i
            if i_first == -1 or not (i_first < i_peak < i_last):
                continue
            zf = pts[i_first][1]
            zl = pts[i_last][1]
            dive_vals.append((zl - zf) / max_z if normalize else (zl - zf))

        if dive_vals:
            m = sum(dive_vals) / len(dive_vals)
            tag_means.append(m)
            total_dives += len(dive_vals)
            if listed is not None:
                reg_vals[listed[tag]].append(m)

    out = {
        "n_tags": len(tag_means),
        "n_dives": total_dives,
        "d_tag": sum(tag_means) / len(tag_means),
    }
    if listed is not None:
        r_means = [sum(reg_vals[r]) / len(reg_vals[r]) for r in sorted(reg_vals)]
        out["n_regions"] = len(r_means)
        out["d_region"] = sum(r_means) / len(r_means)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    listed = load_listed(args.data_dir / "ListOfTagsUsed.txt")
    data = load_all(args.data_dir / "clall.txt")

    specs = [
        ("P1_listed_200m", listed, 200.0, False),
        ("G1_listed_400m", listed, 400.0, False),
        ("G2_listed_norm", listed, 200.0, True),
        ("G3_all_tags_200m", None, 200.0, False),
    ]
    max_diff = 0.0
    for key, lst, mz, norm in specs:
        got = eval_spec(data, lst, mz, norm)
        exp = score[key]
        for ck in ("n_tags", "n_dives"):
            if got[ck] != exp[ck]:
                raise AssertionError(f"{key}.{ck} mismatch: {got[ck]} != {exp[ck]}")
        diff = abs(got["d_tag"] - exp["d_tag"])
        max_diff = max(max_diff, diff)
        if diff >= 1e-9:
            raise AssertionError(f"{key}.d_tag diff {diff} >= 1e-9")
        if lst is not None:
            if got["n_regions"] != exp["n_regions"]:
                raise AssertionError(f"{key}.n_regions mismatch")
            rdiff = abs(got["d_region"] - exp["d_region"])
            max_diff = max(max_diff, rdiff)
            if rdiff >= 1e-9:
                raise AssertionError(f"{key}.d_region diff {rdiff} >= 1e-9")
    print(f"CHECK PASSED (pure Python stdlib, max_diff={max_diff:.3e})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
