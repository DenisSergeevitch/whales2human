#!/usr/bin/env python3
"""Dive-to-dive persistence in foraging depth and bottom-phase click pace across seven regions (S429C).

Implements experiments/s429c-dive-depth-sequence-autocorr/plan.md verbatim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_TAGS = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_tag_meta(path: Path) -> dict[str, dict]:
    if sha256_file(path) != SHA_TAGS:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    meta = {}
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            p = line.strip().split()
            if len(p) >= 5:
                meta[p[1].strip('"')] = {"region": p[2].strip('"')}
    return meta


def load_clall(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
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
                tag = p[2].strip('"')
                raw_t[tag].append(tv)
                raw_z[tag].append(zv)
    out = {}
    for tag in sorted(raw_t.keys()):
        t = np.asarray(raw_t[tag], dtype=np.float64)
        z = np.asarray(raw_z[tag], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tag] = (t[order], z[order])
    return out


def usual_mask(t: np.ndarray) -> np.ndarray:
    if len(t) == 0:
        return np.zeros(0, dtype=bool)
    if len(t) == 1:
        return np.ones(1, dtype=bool)
    g = np.diff(t)
    return (np.r_[9.0, g] > 0.2) & (np.r_[g, 9.0] > 0.2)


def extract_dives_by_tag(tags_data: dict[str, tuple[np.ndarray, np.ndarray]]) -> dict[str, list[dict]]:
    dives_by_tag: dict[str, list[dict]] = {}
    for tag in sorted(tags_data.keys()):
        t, z = tags_data[tag]
        if len(t) < 2:
            continue
        um = usual_mask(t)
        gaps = np.diff(t)
        splits = np.where(gaps > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]
        dlist = []
        for s, e in zip(starts, ends):
            td, zd, umd = t[int(s) : int(e)], z[int(s) : int(e)], um[int(s) : int(e)]
            max_z = float(np.max(zd))
            if max_z < 200.0:
                continue
            dur = float(td[-1] - td[0])
            if dur < 300.0:
                continue
            tu, zu = td[umd], zd[umd]
            if len(tu) < 2:
                continue
            icis = np.diff(tu)
            thr = 0.75 * max_z
            valid = (zu[:-1] >= thr) & (zu[1:] >= thr) & (icis > 0.20) & (icis <= 2.50)
            if int(np.sum(valid)) < 20:
                continue
            dlist.append(
                {
                    "max_dive_z": max_z,
                    "mean_ln_ici_bot": float(np.mean(np.log(icis[valid]))),
                    "t_start": float(td[0]),
                    "t_end": float(td[-1]),
                }
            )
        if dlist:
            dives_by_tag[tag] = dlist
    return dives_by_tag


def longest_contiguous_bout(dlist: list[dict], max_gap: float = 3600.0) -> list[dict]:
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


def adj_lag1(xs: np.ndarray) -> float | None:
    n = len(xs)
    if n < 5:
        return None
    r = xs - np.mean(xs)
    s2 = float(np.sum(r * r))
    if s2 <= 1e-18:
        return None
    r1 = float(np.sum(r[:-1] * r[1:]) / s2)
    return r1 + 1.0 / n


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


def mc_sign_flip_p(vals: np.ndarray, n_flips: int, rng: np.random.Generator) -> float:
    obs = abs(float(np.mean(vals)))
    signs = rng.choice([-1.0, 1.0], size=(n_flips, len(vals)))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_flips + 1))


def boot_ci(vals: np.ndarray, n_boot: int, rng: np.random.Generator) -> tuple[float, float]:
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def eval_metric(
    dives_by_tag: dict[str, list[dict]],
    tag_meta: dict[str, dict],
    field: str,
    listed_only: bool,
    contiguous_only: bool,
    n_perms: int,
    seed: int,
) -> dict:
    seqs: list[tuple[str, np.ndarray]] = []
    obs_vals: list[float] = []
    n_dives = 0
    for tag in sorted(dives_by_tag.keys()):
        if listed_only and tag not in tag_meta:
            continue
        dlist = longest_contiguous_bout(dives_by_tag[tag], 3600.0) if contiguous_only else dives_by_tag[tag]
        if len(dlist) < 5:
            continue
        xs = np.array([d[field] for d in dlist], dtype=np.float64)
        v = adj_lag1(xs)
        if v is None:
            continue
        seqs.append((tag, xs))
        obs_vals.append(v)
        n_dives += len(xs)

    arr = np.asarray(obs_vals, dtype=np.float64)
    adj_tag = float(np.mean(arr)) if len(arr) else math.nan
    pos_tags = int(np.sum(arr > 0.0)) if len(arr) else 0
    rng = np.random.default_rng(seed)
    p_tag = mc_sign_flip_p(arr, 10000, rng) if len(arr) else 1.0
    ci = list(boot_ci(arr, 2000, rng)) if len(arr) else [math.nan, math.nan]

    # Within-tag dive-order permutation null
    ge = 0
    obs_abs = abs(adj_tag)
    for _ in range(n_perms):
        pvals = []
        for _tg, xs in seqs:
            xp = rng.permutation(xs)
            pv = adj_lag1(xp)
            if pv is not None:
                pvals.append(pv)
        if abs(float(np.mean(pvals))) >= obs_abs - 1e-15:
            ge += 1
    p_perm = float((1 + ge) / (n_perms + 1))

    reg_summary = {}
    adj_region = math.nan
    p_region = 1.0
    pos_regs = 0
    if listed_only and seqs:
        by_reg: dict[str, list[float]] = defaultdict(list)
        for (tg, _), val in zip(seqs, obs_vals):
            by_reg[tag_meta[tg]["region"]].append(val)
        regs = sorted(by_reg.keys())
        rvals = np.array([float(np.mean(by_reg[r])) for r in regs], dtype=np.float64)
        adj_region = float(np.mean(rvals))
        p_region = exact_sign_flip_p(rvals)
        pos_regs = int(np.sum(rvals > 0.0))
        for r, rv in zip(regs, rvals):
            reg_summary[r] = {
                "n_tags": len(by_reg[r]),
                "mean": float(rv),
                "pos": sum(1 for x in by_reg[r] if x > 0.0),
            }

    return {
        "n_tags": len(seqs),
        "n_dives": n_dives,
        "adj_tag": adj_tag,
        "pos_tags": pos_tags,
        "p_tag": p_tag,
        "p_perm": p_perm,
        "ci95": ci,
        "adj_region": adj_region,
        "p_region": p_region,
        "pos_regs": pos_regs,
        "regions": reg_summary,
    }


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    meta = {f"T{i}": {"region": f"R{i % 7}"} for i in range(56)}
    for label, phi in [("IID dive null (phi=0)", 0.0), ("AR(1) persistent (phi=0.5)", 0.5)]:
        dbt = {}
        for tg in meta:
            xs = [float(rng.normal(0.0, 1.0))]
            for _ in range(11):
                xs.append(phi * xs[-1] + math.sqrt(1.0 - phi * phi) * float(rng.normal(0.0, 1.0)))
            dbt[tg] = [{"max_dive_z": 700.0 + 100.0 * v, "mean_ln_ici_bot": -0.3, "t_start": i * 3000.0, "t_end": i * 3000.0 + 2000.0} for i, v in enumerate(xs)]
        res = eval_metric(dbt, meta, "max_dive_z", True, False, 200, SEED + 1)
        print(f"  [{label}] adj_tag={res['adj_tag']:+.4f}, p_tag={res['p_tag']:.4f}, p_perm={res['p_perm']:.4f}")
        if phi == 0.0:
            assert res["p_perm"] > 0.10
        else:
            assert res["adj_tag"] > 0.25 and res["p_perm"] < 0.01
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

    tag_meta = load_tag_meta(args.data_dir / "ListOfTagsUsed.txt")
    tags_data = load_clall(args.data_dir / "clall.txt")
    dbt = extract_dives_by_tag(tags_data)

    p1 = eval_metric(dbt, tag_meta, "max_dive_z", True, False, 500, SEED)
    p2 = eval_metric(dbt, tag_meta, "mean_ln_ici_bot", True, False, 500, SEED + 10)
    g1_d = eval_metric(dbt, tag_meta, "max_dive_z", True, True, 500, SEED + 20)
    g1_p = eval_metric(dbt, tag_meta, "mean_ln_ici_bot", True, True, 500, SEED + 30)
    g2_d = eval_metric(dbt, tag_meta, "max_dive_z", False, False, 500, SEED + 40)
    g2_p = eval_metric(dbt, tag_meta, "mean_ln_ici_bot", False, False, 500, SEED + 50)

    if (
        p1["adj_tag"] >= 0.05
        and p1["p_tag"] <= 0.01
        and p1["p_perm"] <= 0.01
        and p1["pos_regs"] >= 5
        and g1_d["adj_tag"] > 0.0
        and g1_d["p_tag"] <= 0.025
    ):
        verdict = "DIVE_DEPTH_PERSISTENT"
    elif p1["p_tag"] > 0.05 or p1["p_perm"] > 0.05 or p1["adj_tag"] < 0.02:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S429C DIVE-TO-DIVE PERSISTENCE IN DEPTH AND BOTTOM CLICK PACE ===")
    for name, r in [
        ("P1 max_dive_z (listed)     ", p1),
        ("P2 mean_ln_ici_bot (listed)", p2),
        ("G1_depth contiguous <=3600s", g1_d),
        ("G1_pace  contiguous <=3600s", g1_p),
        ("G2_depth all tags          ", g2_d),
        ("G2_pace  all tags          ", g2_p),
    ]:
        print(
            f"{name} | tags={r['n_tags']:3d} dives={r['n_dives']:4d} | "
            f"adj_tag={r['adj_tag']:+.4f} (pos={r['pos_tags']}/{r['n_tags']}) "
            f"p_tag={r['p_tag']:.4f} p_perm={r['p_perm']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
        )
    print(f"  P1 Equal-region (7 regs): adj_reg={p1['adj_region']:+.4f}, pos={p1['pos_regs']}/7, p_reg={p1['p_region']:.4f}")
    for reg, rv in sorted(p1["regions"].items()):
        print(f"    {reg:15s}: n={rv['n_tags']:2d}, mean={rv['mean']:+.4f} (pos={rv['pos']}/{rv['n_tags']})")
    print(f"  P2 Equal-region (7 regs): adj_reg={p2['adj_region']:+.4f}, pos={p2['pos_regs']}/7, p_reg={p2['p_region']:.4f}")
    print(f"\nVERDICT: {verdict}")

    out = {
        "verdict": verdict,
        "P1_depth": p1,
        "P2_pace": p2,
        "G1_depth": g1_d,
        "G1_pace": g1_p,
        "G2_depth": g2_d,
        "G2_pace": g2_p,
    }
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
