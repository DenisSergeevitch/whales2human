#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for s429c-first-vs-last-bout-pace (zero numpy/scipy)."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def load_s429c(data_dir: Path) -> dict[str, tuple[list[float], list[float]]]:
    listed = set()
    with (data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            p = [x.strip('"') for x in line.strip().split()]
            if len(p) >= 5:
                listed.add(p[1])
    raw = defaultdict(list)
    with (data_dir / "clall.txt").open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            p = line.strip().split()
            if len(p) < 4:
                continue
            tag = p[2].strip('"')
            if tag not in listed:
                continue
            try:
                t, z = float(p[1]), float(p[3])
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                raw[tag].append((t, z))
    out = {}
    for tag, pts in raw.items():
        pts.sort(key=lambda x: x[0])
        out[tag] = ([p[0] for p in pts], [p[1] for p in pts])
    return out


def strip_rapid(t: list[float], z: list[float]) -> tuple[list[float], list[float]]:
    n = len(t)
    if n < 6:
        return t, z
    mask = [False] * n
    i = 0
    while i < n - 1:
        if t[i + 1] - t[i] < 0.2:
            j = i
            while j < n - 1 and t[j + 1] - t[j] < 0.2:
                j += 1
            if j - i >= 5:
                for k in range(i, j + 1):
                    mask[k] = True
            i = j + 1
        else:
            i += 1
    return [t[k] for k in range(n) if not mask[k]], [z[k] for k in range(n) if not mask[k]]


def split_segments(t: list[float], z: list[float], min_z: float = 200.0) -> list[tuple[int, int]]:
    n = len(t)
    if n < 30:
        return []
    segs = []
    s0 = 0
    for i in range(1, n):
        if t[i] - t[i - 1] > 120.0:
            segs.append((s0, i))
            s0 = i
    segs.append((s0, n))
    return [(i, j) for i, j in segs if (j - i) >= 30 and (t[j - 1] - t[i]) >= 300.0 and max(z[i:j]) >= min_z]


def day_id(tag: str) -> str:
    return tag[:-1] if tag and tag[-1].isalpha() else tag


def avg_ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def spearman(x: list[float], y: list[float], min_n: int = 6) -> float | None:
    if len(x) < min_n:
        return None
    rx, ry = avg_ranks(x), avg_ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    d = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / d if d > 1e-12 else None


def pct(vals: list[float], q: float) -> float:
    s = sorted(vals)
    pos = (len(s) - 1) * (q / 100.0)
    lo, hi = int(math.floor(pos)), int(math.ceil(pos))
    return s[lo] if lo == hi else s[lo] + (s[hi] - s[lo]) * (pos - lo)


def agg(tag_vals: dict[str, float], n_items: int, by_day: bool):
    if by_day:
        d = defaultdict(list)
        for tag, v in tag_vals.items():
            d[day_id(tag)].append(v)
        arr = [sum(d[k]) / len(d[k]) for k in sorted(d.keys())]
    else:
        arr = [tag_vals[k] for k in sorted(tag_vals.keys())]
    return len(arr), n_items, sum(arr) / len(arr), sum(1 for x in arr if x > 0.0)


def eval_spec(clicks, spec: str):
    mz_cut = 400.0 if spec == "G3" else 200.0
    tv, nit = {}, 0
    for tag in sorted(clicks.keys()):
        t, z = clicks[tag]
        if spec == "G1":
            t, z = strip_rapid(t, z)
        segs = split_segments(t, z, mz_cut)
        ratios = []
        for i, j in segs:
            ts, zs = t[i:j], z[i:j]
            bouts_idx, s0 = [], 0
            for k in range(1, len(ts)):
                if ts[k] - ts[k - 1] > 5.0:
                    bouts_idx.append((s0, k))
                    s0 = k
            bouts_idx.append((s0, len(ts)))
            bouts = []
            for a, b in bouts_idx:
                if b - a < 5:
                    continue
                if spec == "G4" and (sum(zs[a:b]) / (b - a)) < 200.0:
                    continue
                u = [ts[k + 1] - ts[k] for k in range(a, b - 1) if 0.20 < (ts[k + 1] - ts[k]) <= 2.50]
                if len(u) >= 4:
                    bouts.append(pct(u, 50.0))
            if len(bouts) >= 3:
                ratios.append(math.log(bouts[-1] / bouts[0]))
        if len(ratios) >= 3:
            tv[tag] = sum(ratios) / len(ratios)
            nit += len(ratios)
    return agg(tv, nit, by_day=(spec == "G2"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()
    scored = json.loads(args.score_json.read_text(encoding="utf-8"))
    clicks = load_s429c(args.data_dir)
    md = 0.0
    for spec in ["P1", "G1", "G2", "G3", "G4"]:
        u, it, ms, pos = eval_spec(clicks, spec)
        ref = scored["results"][spec]
        ref_val = ref.get("obs_raw", ref["mean_stat"])
        assert (u, it) == (ref["units"], ref["items"]), (spec, u, it, ref)
        if "obs_raw" not in ref:
            assert pos == ref["pos_units"], (spec, pos, ref["pos_units"])
        diff = abs(ms - ref_val)
        md = max(md, diff)
        assert diff < 1e-9, (spec, ms, ref_val)
    print(f"CHECK_PASS max_diff={md:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
