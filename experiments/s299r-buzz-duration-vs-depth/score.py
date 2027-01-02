#!/usr/bin/env python3
"""Does feeding-buzz duration scale with capture depth on Norwegian baseline tags? (S299R)

Implements experiments/s299r-buzz-duration-vs-depth/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_S299R = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
SEED = 20261224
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


def load_buzzes(path: Path, pre_sonar_only: bool, min_depth: float | None) -> list[dict]:
    if sha256_file(path) != SHA_S299R:
        raise ValueError(f"SHA-256 mismatch for {path.name}")

    seen: set[tuple[str, float]] = set()
    by_tag: dict[str, list[dict]] = defaultdict(list)
    first_sonar: dict[str, float] = {}

    with path.open("r", encoding="utf-8-sig", newline="") as f:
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

    out = []
    for ind in sorted(by_tag.keys()):
        rows = sorted(by_tag[ind], key=lambda r: r["sfromtot"])
        t_cut = first_sonar.get(ind, math.inf)
        cl = ind[:8]
        for r in rows:
            if r["label"] != "BUZZ" or not r["Focal"] or r["ExposureType"] != "BP":
                continue
            if pre_sonar_only and not (r["sfromtot"] < t_cut):
                continue
            if r["duration"] is None or r["duration"] <= 0.0:
                continue
            if r["depth_first"] is None or r["depth_first"] < 0.0:
                continue
            if min_depth is not None and r["depth_first"] < min_depth:
                continue
            out.append(
                {
                    "ind": ind,
                    "cluster": cl,
                    "depth_km": r["depth_first"] / 1000.0,
                    "ln_dur": math.log(r["duration"]),
                }
            )
    return out


def avg_ranks(x: np.ndarray) -> np.ndarray:
    xr = np.round(x, 12)
    order = np.argsort(xr, kind="mergesort")
    ranks = np.empty(len(xr), dtype=np.float64)
    i = 0
    n = len(xr)
    while i < n:
        j = i
        while j + 1 < n and xr[order[j + 1]] == xr[order[i]]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    xc = x - np.mean(x)
    yc = y - np.mean(y)
    return float(np.sum(xc * yc) / np.sum(xc * xc))


def spearman_rho(x: np.ndarray, y: np.ndarray) -> float:
    rx = avg_ranks(x)
    ry = avg_ranks(y)
    xc = rx - np.mean(rx)
    yc = ry - np.mean(ry)
    den = math.sqrt(float(np.sum(xc * xc) * np.sum(yc * yc)))
    return float(np.sum(xc * yc) / den) if den > 0.0 else 0.0


def exact_sign_flip_p(vals: np.ndarray) -> float:
    n = len(vals)
    obs = abs(float(np.mean(vals)))
    total = 1 << n
    cnt = 0
    for mask in range(total):
        s = 0.0
        for i in range(n):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / n) >= obs - 1e-15:
            cnt += 1
    return cnt / total


def boot_ci(vals: np.ndarray, n_boot: int, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def eval_cohort(rows: list[dict], use_spearman: bool, n_shifts: int, seed: int) -> dict:
    by_cl: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_cl[r["cluster"]].append(i)

    x_all = np.array([r["depth_km"] for r in rows], dtype=np.float64)
    y_all = np.array([r["ln_dur"] for r in rows], dtype=np.float64)

    qual_cl = []
    for cl in sorted(by_cl.keys()):
        idxs = np.asarray(by_cl[cl], dtype=np.int64)
        if len(idxs) >= 10 and float(np.std(x_all[idxs], ddof=0)) > 1e-6:
            qual_cl.append((cl, idxs))

    stat_fn = spearman_rho if use_spearman else ols_slope
    cl_vals = {}
    n_buzz = 0
    tags_used = set()
    for cl, idxs in qual_cl:
        cl_vals[cl] = stat_fn(x_all[idxs], y_all[idxs])
        n_buzz += len(idxs)
        for i in idxs:
            tags_used.add(rows[int(i)]["ind"])

    arr = np.array([cl_vals[cl] for cl, _ in qual_cl], dtype=np.float64)
    b_bar = float(np.mean(arr))
    pos_cl = int(np.sum(arr > 0.0))
    p_cl = exact_sign_flip_p(arr)
    rng = np.random.default_rng(seed)
    ci = list(boot_ci(arr, 2000, rng))

    # Within-tag circular shift
    by_tag: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_tag[r["ind"]].append(i)
    multi_tags = [np.asarray(by_tag[t], dtype=np.int64) for t in sorted(by_tag.keys()) if len(by_tag[t]) >= 2]

    ge = 0
    obs_abs = abs(b_bar)
    for _ in range(n_shifts):
        y_sh = y_all.copy()
        for tidx in multi_tags:
            k = int(rng.integers(1, len(tidx)))
            y_sh[tidx] = np.roll(y_all[tidx], k)
        sh_vals = [stat_fn(x_all[idxs], y_sh[idxs]) for _, idxs in qual_cl]
        if abs(float(np.mean(sh_vals))) >= obs_abs - 1e-15:
            ge += 1
    p_sh = float((1 + ge) / (n_shifts + 1))

    return {
        "n_clusters": len(qual_cl),
        "n_tags": len(tags_used),
        "n_buzzes": n_buzz,
        "b_bar": b_bar,
        "pos_clusters": pos_cl,
        "p_cluster": p_cl,
        "p_shift": p_sh,
        "ci95": ci,
        "by_cluster": cl_vals,
    }


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    for label, slope in [("AR(1) null", 0.0), ("Planted +0.50/km", 0.50)]:
        rows = []
        for c in range(12):
            cl = f"sw16_{100+c}"
            ind = f"{cl}a"
            x = [0.4]
            e = [0.0]
            for _ in range(59):
                x.append(0.7 * x[-1] + 0.3 * 0.4 + float(rng.normal(0.0, 0.12)))
                e.append(0.5 * e[-1] + float(rng.normal(0.0, 0.35)))
            for xi, ei in zip(x, e):
                rows.append({"ind": ind, "cluster": cl, "depth_km": max(0.05, xi), "ln_dur": 2.0 + slope * xi + ei})
        res = eval_cohort(rows, False, 200, SEED + 1)
        print(f"  [{label}] b_bar={res['b_bar']:+.4f}, p_cl={res['p_cluster']:.4f}, p_sh={res['p_shift']:.4f}")
        if slope == 0.0:
            assert res["p_shift"] > 0.10
        else:
            assert abs(res["b_bar"] - 0.50) < 0.20 and res["p_shift"] < 0.01
    print("Self-test PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.data_dir:
        raise SystemExit("--data-dir required")

    csv_path = args.data_dir / "s299r_supplement.csv"
    rows_p1 = load_buzzes(csv_path, pre_sonar_only=True, min_depth=None)
    rows_g1 = load_buzzes(csv_path, pre_sonar_only=True, min_depth=200.0)
    rows_g3 = load_buzzes(csv_path, pre_sonar_only=False, min_depth=None)

    p1 = eval_cohort(rows_p1, False, 500, SEED)
    g1 = eval_cohort(rows_g1, False, 500, SEED + 10)
    g2 = eval_cohort(rows_p1, True, 500, SEED + 20)
    g3 = eval_cohort(rows_g3, False, 500, SEED + 30)

    sgn = 1.0 if p1["b_bar"] >= 0 else -1.0
    if (
        abs(p1["b_bar"]) >= 0.15
        and p1["p_cluster"] <= 0.01
        and p1["p_shift"] <= 0.01
        and g1["b_bar"] * sgn > 0
        and g1["p_cluster"] <= 0.025
        and g1["p_shift"] <= 0.025
    ):
        verdict = "BUZZ_DUR_DEPTH_COUPLED"
    elif p1["p_cluster"] > 0.05 or p1["p_shift"] > 0.05 or abs(p1["b_bar"]) < 0.05:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S299R FEEDING-BUZZ DURATION VS CAPTURE DEPTH ===")
    for name, r in [
        ("P1 pre-sonar OLS      ", p1),
        ("G1 depth>=200m OLS    ", g1),
        ("G2 pre-sonar Spearman ", g2),
        ("G3 all-BP OLS         ", g3),
    ]:
        print(
            f"{name} | cl={r['n_clusters']:2d} tags={r['n_tags']:2d} buzz={r['n_buzzes']:4d} | "
            f"b_bar={r['b_bar']:+.4f} (pos={r['pos_clusters']}/{r['n_clusters']}) "
            f"p_cl={r['p_cluster']:.4f} p_sh={r['p_shift']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
        )
    print(f"\nVERDICT: {verdict}")

    out = {"verdict": verdict, "P1": p1, "G1": g1, "G2": g2, "G3": g3}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
