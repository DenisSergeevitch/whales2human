#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s299r-rc-source-level-vs-pace.

Uses ZERO numpy/scipy. Verifies counts, b_bar, and exact p_cluster across P1, G1, G2, G3, G4 to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

SHA_S299R = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SONAR_TYPES = {"CAS", "HPS", "MPS"}
CLIP_DB = 187.9


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pf(s: str) -> float | None:
    s = s.strip()
    if not s or s.upper() == "NA":
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ols_beta1(X: list[list[float]], y: list[float]) -> float:
    p = len(X[0])
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for row, yv in zip(X, y):
        for i in range(p):
            Xty[i] += row[i] * yv
            for j in range(p):
                XtX[i][j] += row[i] * row[j]
    return solve_linear(XtX, Xty)[1]


def exact_sign_flip_p(vals: list[float]) -> float:
    n = len(vals)
    obs = abs(sum(vals) / n)
    total = 1 << n
    cnt = 0
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--score-json", type=Path, required=True)
    args = ap.parse_args()

    score = json.loads(args.score_json.read_text(encoding="utf-8"))
    csv_path = args.data_dir / "s299r_supplement.csv"
    assert sha256_file(csv_path) == SHA_S299R

    seen = set()
    by_tag = defaultdict(list)
    first_sonar = {}
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            ind = row["ind"].strip()
            st = pf(row["sfromtot"])
            if st is None or (ind, st) in seen:
                continue
            seen.add((ind, st))
            exp = row["ExposureType"].strip()
            if exp in SONAR_TYPES and (ind not in first_sonar or st < first_sonar[ind]):
                first_sonar[ind] = st
            by_tag[ind].append(
                {
                    "ind": ind,
                    "sfromtot": st,
                    "label": row["label"].strip(),
                    "Focal": row["Focal"].strip().upper() == "TRUE",
                    "ExposureType": exp,
                    "zpeak0": pf(row["zpeak0"]),
                    "ICI_med": pf(row["ICI_med"]),
                    "depth_first": pf(row["depth_first"]),
                    "depth_last": pf(row["depth_last"]),
                    "vspeed_mean": pf(row["vspeed_mean"]),
                    "pitch_mean": pf(row["pitch_mean"]),
                    "odba_rms": pf(row["odba_rms"]),
                }
            )

    specs = [
        ("P1", True, True, None, False),
        ("G1", True, True, 200.0, False),
        ("G2", True, True, None, True),
        ("G3", True, False, None, False),
        ("G4", False, True, None, False),
    ]
    max_diff = 0.0
    for key, pre_s, unclip, min_d, biv in specs:
        by_cl = defaultdict(list)
        for ind in sorted(by_tag.keys()):
            t_cut = first_sonar.get(ind, math.inf)
            for r in sorted(by_tag[ind], key=lambda z: z["sfromtot"]):
                if r["label"] != "RC" or not r["Focal"] or r["ExposureType"] != "BP":
                    continue
                if pre_s and not (r["sfromtot"] < t_cut):
                    continue
                req = ("zpeak0", "ICI_med", "depth_first", "depth_last", "vspeed_mean", "pitch_mean", "odba_rms")
                if any(r[k] is None for k in req) or r["ICI_med"] <= 0.0:
                    continue
                if unclip and r["zpeak0"] >= CLIP_DB:
                    continue
                dm = 0.5 * (r["depth_first"] + r["depth_last"])
                if min_d is not None and dm < min_d:
                    continue
                x = [1.0, math.log(r["ICI_med"])] if biv else [
                    1.0,
                    math.log(r["ICI_med"]),
                    dm / 1000.0,
                    r["vspeed_mean"],
                    r["pitch_mean"],
                    r["odba_rms"],
                ]
                by_cl[ind[:8]].append((x, r["zpeak0"]))

        vals = []
        n_tr = 0
        for cl in sorted(by_cl.keys()):
            pts = by_cl[cl]
            if len(pts) < 20:
                continue
            vals.append(ols_beta1([p[0] for p in pts], [p[1] for p in pts]))
            n_tr += len(pts)

        ref = score[key]
        assert len(vals) == ref["n_clusters"], f"{key} n_clusters"
        assert n_tr == ref["n_trains"], f"{key} n_trains"
        b_bar = sum(vals) / len(vals)
        p_cl = exact_sign_flip_p(vals)
        max_diff = max(max_diff, abs(b_bar - ref["b_bar"]), abs(p_cl - ref["p_cluster"]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (5 cohorts + exact p_cluster verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
