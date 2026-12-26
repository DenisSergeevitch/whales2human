#!/usr/bin/env python3
"""Independent pure-Python stdlib verification for s429c-ascent-click-deceleration.

Zero shared code with score.py; uses only Python stdlib (no numpy/scipy).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

SHA_C = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_T = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"


def sha_ok(p: Path, exp: str) -> None:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    if h.hexdigest() != exp:
        raise SystemExit(f"SHA mismatch: {p.name}")


def gauss(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        d = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= d
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def slope_py(dkm: list[float], prog: list[float], y: list[float], ctrl_depth: bool) -> float | None:
    n = len(y)
    mp = sum(prog) / n
    pc = [v - mp for v in prog]
    if not ctrl_depth:
        den = sum(v * v for v in pc)
        return (sum(a * b for a, b in zip(pc, y)) / den) if den > 1e-12 else None
    md = sum(dkm) / n
    dc = [v - md for v in dkm]
    dd = sum(v * v for v in dc)
    if dd > 1e-12:
        k = sum(a * b for a, b in zip(pc, dc)) / dd
        pp = [a - k * b for a, b in zip(pc, dc)]
    else:
        pp = pc
    den = sum(v * v for v in pp)
    return (sum(a * b for a, b in zip(pp, y)) / den) if den > 1e-12 else None


def extract_py(raw, subset, win_s, min_i, min_sp, min_cl):
    out = {}
    for tag, pts in raw.items():
        if subset is not None and tag not in subset:
            continue
        n = len(pts)
        if n < min_i + 2:
            continue
        dids = [0] * n
        dmax = []
        cd, cmx = 0, pts[0][1]
        for i in range(1, n):
            if pts[i][0] - pts[i - 1][0] > 600.0:
                dmax.append(cmx)
                cd += 1
                cmx = pts[i][1]
            else:
                if pts[i][1] > cmx:
                    cmx = pts[i][1]
            dids[i] = cd
        dmax.append(cmx)

        kept = []
        for i in range(n):
            gp = 9.0 if i == 0 else (pts[i][0] - pts[i - 1][0])
            gn = 9.0 if i == n - 1 else (pts[i + 1][0] - pts[i][0])
            if gp > 0.2 and gn > 0.2:
                kept.append((pts[i][0], pts[i][1], dids[i]))

        dm = defaultdict(list)
        for i in range(len(kept) - 1):
            t0, z0, d0 = kept[i]
            t1, z1, d1 = kept[i + 1]
            if d0 != d1 or z0 < 0.0 or z1 < 0.0 or dmax[d0] < 200.0:
                continue
            ici = t1 - t0
            if 0.20 < ici <= 2.50:
                dm[d0].append((0.5 * (t0 + t1), 0.5 * (z0 + z1), math.log(ici)))

        dives = []
        for d0 in sorted(dm):
            arr = dm[d0]
            tend = arr[-1][0]
            w = [x for x in arr if x[0] >= tend - win_s]
            if len(w) < min_i:
                continue
            sp = w[-1][0] - w[0][0]
            if sp < min_sp or (w[0][1] - w[-1][1]) < min_cl:
                continue
            t0 = w[0][0]
            dives.append(([x[1] / 1000.0 for x in w], [(x[0] - t0) / sp for x in w], [x[2] for x in w]))
        if dives:
            out[tag] = dives
    return out


def summ_py(by_tag, ctrl: bool):
    tmeans = {}
    nd, ni = 0, 0
    for tg in sorted(by_tag):
        vals = []
        for dkm, pr, y in by_tag[tg]:
            s = slope_py(dkm, pr, y, ctrl)
            if s is not None:
                vals.append(s)
                nd += 1
                ni += len(y)
        if vals:
            tmeans[tg] = sum(vals) / len(vals)
    return len(tmeans), nd, ni, sum(tmeans.values()) / len(tmeans), tmeans


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=str, default=os.environ.get("W2H_DATA_DIR", "."))
    ap.add_argument("--score-json", type=str, required=True)
    args = ap.parse_args()

    ref = json.loads(Path(args.score_json).read_text(encoding="utf-8"))
    d = Path(args.data_dir)
    sha_ok(d / "ListOfTagsUsed.txt", SHA_T)
    sha_ok(d / "clall.txt", SHA_C)

    meta = {}
    with (d / "ListOfTagsUsed.txt").open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            p = line.strip().split()
            if len(p) >= 3:
                meta[p[1].strip('"')] = p[2].strip('"')

    raw = defaultdict(list)
    with (d / "clall.txt").open("r", encoding="utf-8-sig") as f:
        next(f)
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
    for k in raw:
        raw[k].sort(key=lambda x: x[0])

    listed = set(meta.keys())
    w300 = extract_py(raw, listed, 300.0, 30, 60.0, 50.0)
    w180 = extract_py(raw, listed, 180.0, 20, 45.0, 30.0)
    wall = extract_py(raw, None, 300.0, 30, 60.0, 50.0)

    checks = [
        ("p1", summ_py(w300, True), ref["p1"]),
        ("g1_unadj", summ_py(w300, False), ref["g1_unadj"]),
        ("g2_180s", summ_py(w180, True), ref["g2_180s"]),
        ("g3_all", summ_py(wall, True), ref["g3_all"]),
    ]
    md = 0.0
    for name, (nt, nd, ni, bt, tm), exp in checks:
        assert nt == exp["n_tags"] and nd == exp["n_dives"] and ni == exp["n_intervals"], f"{name} counts"
        diff = abs(bt - exp["b_tag"])
        md = max(md, diff)
        assert diff < 1e-9, f"{name} diff {diff}"
        if name == "p1":
            rv = defaultdict(list)
            for tg, v in tm.items():
                rv[meta[tg]].append(v)
            br = sum(sum(v) / len(v) for v in rv.values()) / len(rv)
            rd = abs(br - exp["b_region"])
            md = max(md, rd)
            assert rd < 1e-9, f"b_region diff {rd}"

    print(f"check.py PASSED (4 cohorts + equal-region verified, max abs diff = {md:.3e} < 1e-9)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
