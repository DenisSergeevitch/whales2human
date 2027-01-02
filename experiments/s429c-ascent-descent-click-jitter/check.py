#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s429c-ascent-descent-click-jitter.

Uses ZERO numpy/scipy. Verifies counts, d_tag, and d_region across P1, G1, G2, G3 to < 1e-9.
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


def median_lin(xs: list[float]) -> float:
    s = sorted(xs)
    n = len(s)
    m = n // 2
    return s[m] if n % 2 == 1 else 0.5 * (s[m - 1] + s[m])


def scale_val(xs: list[float], use_mad: bool) -> float:
    if use_mad:
        med = median_lin(xs)
        return median_lin([abs(x - med) for x in xs])
    n = len(xs)
    mu = sum(xs) / n
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1)) / math.sqrt(2.0)


def leg_diffs(t: list[float], z: list[float], u: list[bool], s: int, e: int, z_lo: float, z_hi: float) -> list[float]:
    out = []
    for i in range(s, e - 2):
        if not (u[i] and u[i + 1] and u[i + 2]):
            continue
        if not (z_lo <= z[i] <= z_hi and z_lo <= z[i + 1] <= z_hi and z_lo <= z[i + 2] <= z_hi):
            continue
        dt1 = t[i + 1] - t[i]
        dt2 = t[i + 2] - t[i + 1]
        if 0.20 < dt1 <= 2.50 and 0.20 < dt2 <= 2.50:
            out.append(math.log(dt2) - math.log(dt1))
    return out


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

    parsed = {}
    for tag in sorted(raw.keys()):
        pts = raw[tag]
        pts.sort(key=lambda x: x[0])
        n = len(pts)
        t = [p[0] for p in pts]
        z = [p[1] for p in pts]
        u = [(9.0 if i == 0 else t[i] - t[i - 1]) > 0.2 and (9.0 if i == n - 1 else t[i + 1] - t[i]) > 0.2 for i in range(n)]
        starts = [0] + [i + 1 for i in range(n - 1) if t[i + 1] - t[i] > 600.0]
        ends = starts[1:] + [n]
        parsed[tag] = (t, z, u, list(zip(starts, ends)))

    specs = [
        ("P1", True, 0.0, 200.0, 20, False),
        ("G1", True, 200.0, 350.0, 15, False),
        ("G2", True, 0.0, 200.0, 20, True),
        ("G3", False, 0.0, 200.0, 20, False),
    ]
    max_diff = 0.0
    for key, listed, z_lo, mdz, min_tr, use_mad in specs:
        by_tag = defaultdict(list)
        n_dives = 0
        for tag, (t, z, u, dives) in parsed.items():
            if listed and tag not in tag_reg:
                continue
            for s, e in dives:
                max_z = max(z[s:e])
                if max_z < mdz:
                    continue
                i_max = s + next(i for i in range(e - s) if z[s + i] == max_z)
                z_hi = 0.75 * max_z
                dd = leg_diffs(t, z, u, s, i_max + 1, z_lo, z_hi)
                da = leg_diffs(t, z, u, i_max, e, z_lo, z_hi)
                if len(dd) < min_tr or len(da) < min_tr:
                    continue
                jd = scale_val(dd, use_mad)
                ja = scale_val(da, use_mad)
                if jd <= 0.0 or ja <= 0.0:
                    continue
                by_tag[tag].append(math.log(ja / jd))
                n_dives += 1

        ref = score[key]
        assert len(by_tag) == ref["n_tags"], f"{key} n_tags"
        assert n_dives == ref["n_dives"], f"{key} n_dives"
        tm = {tg: sum(vs) / len(vs) for tg, vs in by_tag.items()}
        d_tag = sum(tm.values()) / len(tm)
        max_diff = max(max_diff, abs(d_tag - ref["d_tag"]))
        if listed:
            by_reg = defaultdict(list)
            for tg, val in tm.items():
                by_reg[tag_reg[tg]].append(val)
            d_reg = sum(sum(vs) / len(vs) for vs in by_reg.values()) / len(by_reg)
            max_diff = max(max_diff, abs(d_reg - ref["d_region"]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (4 cohorts + equal-region verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
