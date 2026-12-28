#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s429c-dive-depth-sequence-autocorr.

Uses ZERO numpy/scipy. Verifies counts, adj_tag, and adj_region across all 6 metrics to < 1e-9.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def adj_lag1(xs: list[float]) -> float | None:
    n = len(xs)
    if n < 5:
        return None
    mu = sum(xs) / n
    r = [x - mu for x in xs]
    s2 = sum(v * v for v in r)
    if s2 <= 1e-18:
        return None
    r1 = sum(r[i] * r[i + 1] for i in range(n - 1)) / s2
    return r1 + 1.0 / n


def longest_bout(dlist: list[dict], max_gap: float = 3600.0) -> list[dict]:
    best: list[dict] = []
    cur: list[dict] = [dlist[0]]
    for d in dlist[1:]:
        if d["t_start"] - cur[-1]["t_end"] <= max_gap:
            cur.append(d)
        else:
            if len(cur) > len(best):
                best = cur
            cur = [d]
    if len(cur) > len(best):
        best = cur
    return best


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    assert sha256_file(args.data_dir / "ListOfTagsUsed.txt") == SHA_TAGS
    assert sha256_file(args.data_dir / "clall.txt") == SHA_CLALL

    tag_reg = {}
    with (args.data_dir / "ListOfTagsUsed.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            p = line.strip().split()
            if len(p) >= 5:
                tag_reg[p[1].strip('"')] = p[2].strip('"')

    raw = defaultdict(list)
    with (args.data_dir / "clall.txt").open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            p = line.split()
            if len(p) < 4 or p[1] == "NA" or p[3] == "NA":
                continue
            try:
                tv, zv = float(p[1]), float(p[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw[p[2].strip('"')].append((tv, zv))

    dbt = {}
    for tag in sorted(raw.keys()):
        pts = raw[tag]
        pts.sort(key=lambda x: x[0])
        n = len(pts)
        if n < 2:
            continue
        t = [p[0] for p in pts]
        z = [p[1] for p in pts]
        um = [False] * n
        for i in range(n):
            gp = 9.0 if i == 0 else (t[i] - t[i - 1])
            gn = 9.0 if i == n - 1 else (t[i + 1] - t[i])
            um[i] = (gp > 0.2) and (gn > 0.2)
        starts = [0]
        for i in range(n - 1):
            if t[i + 1] - t[i] > 600.0:
                starts.append(i + 1)
        ends = starts[1:] + [n]
        dlist = []
        for s, e in zip(starts, ends):
            max_z = max(z[s:e])
            if max_z < 200.0 or (t[e - 1] - t[s]) < 300.0:
                continue
            tu = [t[i] for i in range(s, e) if um[i]]
            zu = [z[i] for i in range(s, e) if um[i]]
            thr = 0.75 * max_z
            ln_icis = []
            for i in range(len(tu) - 1):
                ici = tu[i + 1] - tu[i]
                if zu[i] >= thr and zu[i + 1] >= thr and 0.20 < ici <= 2.50:
                    ln_icis.append(math.log(ici))
            if len(ln_icis) < 20:
                continue
            dlist.append(
                {
                    "max_dive_z": max_z,
                    "mean_ln_ici_bot": sum(ln_icis) / len(ln_icis),
                    "t_start": t[s],
                    "t_end": t[e - 1],
                }
            )
        if dlist:
            dbt[tag] = dlist

    specs = [
        ("P1_depth", "max_dive_z", True, False),
        ("P2_pace", "mean_ln_ici_bot", True, False),
        ("G1_depth", "max_dive_z", True, True),
        ("G1_pace", "mean_ln_ici_bot", True, True),
        ("G2_depth", "max_dive_z", False, False),
        ("G2_pace", "mean_ln_ici_bot", False, False),
    ]
    max_diff = 0.0
    for key, field, listed, contig in specs:
        vals = {}
        n_dives = 0
        for tag in sorted(dbt.keys()):
            if listed and tag not in tag_reg:
                continue
            dl = longest_bout(dbt[tag], 3600.0) if contig else dbt[tag]
            if len(dl) < 5:
                continue
            v = adj_lag1([d[field] for d in dl])
            if v is not None:
                vals[tag] = v
                n_dives += len(dl)
        ref = score[key]
        assert len(vals) == ref["n_tags"], f"{key} n_tags"
        assert n_dives == ref["n_dives"], f"{key} n_dives"
        adj_tag = sum(vals.values()) / len(vals)
        max_diff = max(max_diff, abs(adj_tag - ref["adj_tag"]))
        if listed:
            by_reg = defaultdict(list)
            for tg, val in vals.items():
                by_reg[tag_reg[tg]].append(val)
            adj_reg = sum(sum(vs) / len(vs) for vs in by_reg.values()) / len(by_reg)
            max_diff = max(max_diff, abs(adj_reg - ref["adj_region"]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (6 metrics + equal-region verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
