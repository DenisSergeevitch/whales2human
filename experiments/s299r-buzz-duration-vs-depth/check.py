#!/usr/bin/env python3
"""Independent pure-Python stdlib verifier for experiments/s299r-buzz-duration-vs-depth.

Uses ZERO numpy/scipy. Verifies counts, b_bar, and exact p_cluster across P1, G1, G2, G3 to < 1e-9.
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


def avg_ranks(xs: list[float]) -> list[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: round(xs[i], 12))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and round(xs[order[j + 1]], 12) == round(xs[order[i]], 12):
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def ols_slope(xs: list[float], ys: list[float]) -> float:
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    rx = avg_ranks(xs)
    ry = avg_ranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((x - mx) * (y - my) for x, y in zip(rx, ry))
    dx = sum((x - mx) ** 2 for x in rx)
    dy = sum((y - my) ** 2 for y in ry)
    den = math.sqrt(dx * dy)
    return num / den if den > 0.0 else 0.0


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
                    "duration": pf(row["duration"]),
                    "label": row["label"].strip(),
                    "Focal": row["Focal"].strip().upper() == "TRUE",
                    "ExposureType": exp,
                    "depth_first": pf(row["depth_first"]),
                }
            )

    specs = [
        ("P1", True, None, False),
        ("G1", True, 200.0, False),
        ("G2", True, None, True),
        ("G3", False, None, False),
    ]
    max_diff = 0.0
    for key, pre_s, min_d, use_sp in specs:
        by_cl = defaultdict(list)
        for ind in sorted(by_tag.keys()):
            t_cut = first_sonar.get(ind, math.inf)
            for r in sorted(by_tag[ind], key=lambda z: z["sfromtot"]):
                if r["label"] != "BUZZ" or not r["Focal"] or r["ExposureType"] != "BP":
                    continue
                if pre_s and not (r["sfromtot"] < t_cut):
                    continue
                if r["duration"] is None or r["duration"] <= 0.0:
                    continue
                if r["depth_first"] is None or r["depth_first"] < 0.0:
                    continue
                if min_d is not None and r["depth_first"] < min_d:
                    continue
                by_cl[ind[:8]].append((r["depth_first"] / 1000.0, math.log(r["duration"])))

        vals = []
        n_buzz = 0
        for cl in sorted(by_cl.keys()):
            pts = by_cl[cl]
            if len(pts) < 10:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            mx = sum(xs) / len(xs)
            sdx = math.sqrt(sum((x - mx) ** 2 for x in xs) / len(xs))
            if sdx <= 1e-6:
                continue
            vals.append(spearman_rho(xs, ys) if use_sp else ols_slope(xs, ys))
            n_buzz += len(pts)

        ref = score[key]
        assert len(vals) == ref["n_clusters"], f"{key} n_clusters"
        assert n_buzz == ref["n_buzzes"], f"{key} n_buzzes"
        b_bar = sum(vals) / len(vals)
        p_cl = exact_sign_flip_p(vals)
        max_diff = max(max_diff, abs(b_bar - ref["b_bar"]), abs(p_cl - ref["p_cluster"]))

    assert max_diff < 1e-9, f"Max diff {max_diff} >= 1e-9"
    print(f"check.py PASSED (4 cohorts + exact p_cluster verified, max abs diff = {max_diff:.3e} < 1e-9)")


if __name__ == "__main__":
    main()
