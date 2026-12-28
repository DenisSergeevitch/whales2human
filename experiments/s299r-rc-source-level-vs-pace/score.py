#!/usr/bin/env python3
"""Does regular search-click level scale with click interval beyond 3D kinematics? (S299R)

Implements experiments/s299r-rc-source-level-vs-pace/plan.md verbatim.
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


def load_rc_trains(
    path: Path,
    pre_sonar_only: bool,
    unclipped_only: bool,
    min_depth: float | None,
) -> list[dict]:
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

    out = []
    for ind in sorted(by_tag.keys()):
        rows = sorted(by_tag[ind], key=lambda r: r["sfromtot"])
        t_cut = first_sonar.get(ind, math.inf)
        cl = ind[:8]
        for r in rows:
            if r["label"] != "RC" or not r["Focal"] or r["ExposureType"] != "BP":
                continue
            if pre_sonar_only and not (r["sfromtot"] < t_cut):
                continue
            req = ("zpeak0", "ICI_med", "depth_first", "depth_last", "vspeed_mean", "pitch_mean", "odba_rms")
            if any(r[k] is None for k in req):
                continue
            if r["ICI_med"] <= 0.0:
                continue
            if unclipped_only and r["zpeak0"] >= CLIP_DB:
                continue
            d_mean = 0.5 * (r["depth_first"] + r["depth_last"])
            if min_depth is not None and d_mean < min_depth:
                continue
            out.append(
                {
                    "ind": ind,
                    "cluster": cl,
                    "zpeak0": r["zpeak0"],
                    "ln_ici": math.log(r["ICI_med"]),
                    "depth_km": d_mean / 1000.0,
                    "vspeed_mean": r["vspeed_mean"],
                    "pitch_mean": r["pitch_mean"],
                    "odba_rms": r["odba_rms"],
                }
            )
    return out


def ols_beta1(X: np.ndarray, y: np.ndarray) -> float:
    XtX = X.T @ X
    Xty = X.T @ y
    beta = np.linalg.solve(XtX, Xty)
    return float(beta[1])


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


def eval_cohort(rows: list[dict], bivariate: bool, n_shifts: int, seed: int) -> dict:
    by_cl: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_cl[r["cluster"]].append(i)

    if bivariate:
        X_all = np.array([[1.0, r["ln_ici"]] for r in rows], dtype=np.float64)
    else:
        X_all = np.array(
            [[1.0, r["ln_ici"], r["depth_km"], r["vspeed_mean"], r["pitch_mean"], r["odba_rms"]] for r in rows],
            dtype=np.float64,
        )
    y_all = np.array([r["zpeak0"] for r in rows], dtype=np.float64)

    qual = []
    for cl in sorted(by_cl.keys()):
        idxs = np.asarray(by_cl[cl], dtype=np.int64)
        if len(idxs) >= 20:
            qual.append((cl, idxs))

    cl_vals = {}
    n_trains = 0
    tags_used = set()
    for cl, idxs in qual:
        cl_vals[cl] = ols_beta1(X_all[idxs], y_all[idxs])
        n_trains += len(idxs)
        for i in idxs:
            tags_used.add(rows[int(i)]["ind"])

    arr = np.array([cl_vals[cl] for cl, _ in qual], dtype=np.float64)
    b_bar = float(np.mean(arr))
    pos_cl = int(np.sum(arr > 0.0))
    p_cl = exact_sign_flip_p(arr)
    rng = np.random.default_rng(seed)
    ci = list(boot_ci(arr, 2000, rng))

    by_tag: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_tag[r["ind"]].append(i)
    multi = [np.asarray(by_tag[t], dtype=np.int64) for t in sorted(by_tag.keys()) if len(by_tag[t]) >= 2]

    # Precompute cluster projection matrices (X^T X)^{-1} X^T row 1 for fast exact circular shifts
    proj_rows = []
    for _, idxs in qual:
        Xc = X_all[idxs]
        P = np.linalg.solve(Xc.T @ Xc, Xc.T)[1]
        proj_rows.append((idxs, P))

    ge = 0
    obs_abs = abs(b_bar)
    for _ in range(n_shifts):
        y_sh = y_all.copy()
        for tidx in multi:
            k = int(rng.integers(1, len(tidx)))
            y_sh[tidx] = np.roll(y_all[tidx], k)
        sh_mean = sum(float(P @ y_sh[idxs]) for idxs, P in proj_rows) / len(proj_rows)
        if abs(sh_mean) >= obs_abs - 1e-15:
            ge += 1
    p_sh = float((1 + ge) / (n_shifts + 1))

    return {
        "n_clusters": len(qual),
        "n_tags": len(tags_used),
        "n_trains": n_trains,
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
    for label, slope in [("AR(1) null", 0.0), ("Planted +5.0 dB/ln-ICI", 5.0)]:
        rows = []
        for c in range(12):
            cl = f"sw16_{100+c}"
            ind = f"{cl}a"
            li, zp = [-0.3], [170.0]
            for _ in range(79):
                li.append(0.6 * li[-1] + 0.4 * (-0.3) + float(rng.normal(0.0, 0.25)))
                zp.append(0.5 * (zp[-1] - 170.0) + 170.0 + float(rng.normal(0.0, 3.0)))
            for l_i, z_i in zip(li, zp):
                dk = float(rng.uniform(0.1, 0.8))
                vs = float(rng.normal(0.0, 0.5))
                pm = float(rng.normal(0.0, 0.4))
                od = float(rng.uniform(0.5, 2.0))
                y = z_i + slope * l_i + 2.0 * dk
                rows.append(
                    {
                        "ind": ind,
                        "cluster": cl,
                        "zpeak0": y,
                        "ln_ici": l_i,
                        "depth_km": dk,
                        "vspeed_mean": vs,
                        "pitch_mean": pm,
                        "odba_rms": od,
                    }
                )
        res = eval_cohort(rows, False, 200, SEED + 1)
        print(f"  [{label}] b_bar={res['b_bar']:+.4f}, p_cl={res['p_cluster']:.4f}, p_sh={res['p_shift']:.4f}")
        if slope == 0.0:
            assert res["p_shift"] > 0.10
        else:
            assert abs(res["b_bar"] - 5.0) < 1.5 and res["p_shift"] < 0.01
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
    rows_p1 = load_rc_trains(csv_path, pre_sonar_only=True, unclipped_only=True, min_depth=None)
    rows_g1 = load_rc_trains(csv_path, pre_sonar_only=True, unclipped_only=True, min_depth=200.0)
    rows_g3 = load_rc_trains(csv_path, pre_sonar_only=True, unclipped_only=False, min_depth=None)
    rows_g4 = load_rc_trains(csv_path, pre_sonar_only=False, unclipped_only=True, min_depth=None)

    p1 = eval_cohort(rows_p1, False, 500, SEED)
    g1 = eval_cohort(rows_g1, False, 500, SEED + 10)
    g2 = eval_cohort(rows_p1, True, 500, SEED + 20)
    g3 = eval_cohort(rows_g3, False, 500, SEED + 30)
    g4 = eval_cohort(rows_g4, False, 500, SEED + 40)

    sgn = 1.0 if p1["b_bar"] >= 0 else -1.0
    if (
        abs(p1["b_bar"]) >= 1.0
        and p1["p_cluster"] <= 0.01
        and p1["p_shift"] <= 0.01
        and g1["b_bar"] * sgn > 0
        and g1["p_cluster"] <= 0.025
        and g1["p_shift"] <= 0.025
        and g3["b_bar"] * sgn > 0
        and g3["p_cluster"] <= 0.025
        and g3["p_shift"] <= 0.025
    ):
        verdict = "LEVEL_PACE_COUPLED"
    elif p1["p_cluster"] > 0.05 or p1["p_shift"] > 0.05 or abs(p1["b_bar"]) < 0.5:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S299R REGULAR SEARCH-CLICK LEVEL VS CLICK INTERVAL ===")
    for name, r in [
        ("P1 pre-sonar unclipped partial ", p1),
        ("G1 depth>=200m unclipped       ", g1),
        ("G2 bivariate (no kinematics)   ", g2),
        ("G3 incl. clipped rows          ", g3),
        ("G4 all-BP unclipped            ", g4),
    ]:
        print(
            f"{name} | cl={r['n_clusters']:2d} tags={r['n_tags']:2d} tr={r['n_trains']:4d} | "
            f"b_bar={r['b_bar']:+.4f} dB (pos={r['pos_clusters']}/{r['n_clusters']}) "
            f"p_cl={r['p_cluster']:.4f} p_sh={r['p_shift']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
        )
    print(f"\nVERDICT: {verdict}")

    out = {"verdict": verdict, "P1": p1, "G1": g1, "G2": g2, "G3": g3, "G4": g4}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
