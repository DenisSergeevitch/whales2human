#!/usr/bin/env python3
"""Ascent vs. descent transit click-to-click timing jitter across seven regions (S429C).

Implements experiments/s429c-ascent-descent-click-jitter/plan.md verbatim.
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


def leg_triple_diffs(t_leg: np.ndarray, z_leg: np.ndarray, u_leg: np.ndarray, z_lo: float, z_hi: float) -> np.ndarray:
    if len(t_leg) < 3:
        return np.zeros(0, dtype=np.float64)
    ok_c = u_leg & (z_leg >= z_lo) & (z_leg <= z_hi)
    dt = np.diff(t_leg)
    ok_i = (dt > 0.20) & (dt <= 2.50)
    ok_t = ok_c[:-2] & ok_c[1:-1] & ok_c[2:] & ok_i[:-1] & ok_i[1:]
    if not np.any(ok_t):
        return np.zeros(0, dtype=np.float64)
    return np.log(dt[1:][ok_t]) - np.log(dt[:-1][ok_t])


def scale_val(d: np.ndarray, use_mad: bool) -> float:
    if use_mad:
        med = float(np.median(d))
        return float(np.median(np.abs(d - med)))
    return float(np.std(d, ddof=1) / math.sqrt(2.0))


def eval_cohort(
    tags_data: dict[str, tuple[np.ndarray, np.ndarray]],
    tag_meta: dict[str, dict],
    listed_only: bool,
    z_lo: float,
    min_dive_z: float,
    min_triples: int,
    use_mad: bool,
    seed: int,
) -> dict:
    by_tag: dict[str, list[float]] = defaultdict(list)
    desc_j: dict[str, list[float]] = defaultdict(list)
    asc_j: dict[str, list[float]] = defaultdict(list)
    n_dives = 0

    for tag in sorted(tags_data.keys()):
        if listed_only and tag not in tag_meta:
            continue
        t, z = tags_data[tag]
        if len(t) < 3:
            continue
        um = usual_mask(t)
        gaps = np.diff(t)
        splits = np.where(gaps > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]

        for s, e in zip(starts, ends):
            td, zd, umd = t[int(s) : int(e)], z[int(s) : int(e)], um[int(s) : int(e)]
            max_z = float(np.max(zd))
            if max_z < min_dive_z:
                continue
            i_max = int(np.argmax(zd))
            z_hi = 0.75 * max_z
            dd = leg_triple_diffs(td[: i_max + 1], zd[: i_max + 1], umd[: i_max + 1], z_lo, z_hi)
            da = leg_triple_diffs(td[i_max:], zd[i_max:], umd[i_max:], z_lo, z_hi)
            if len(dd) < min_triples or len(da) < min_triples:
                continue
            jd = scale_val(dd, use_mad)
            ja = scale_val(da, use_mad)
            if jd <= 0.0 or ja <= 0.0:
                continue
            by_tag[tag].append(math.log(ja / jd))
            desc_j[tag].append(jd)
            asc_j[tag].append(ja)
            n_dives += 1

    tags = sorted(by_tag.keys())
    tag_means = np.array([float(np.mean(by_tag[tg])) for tg in tags], dtype=np.float64)
    d_tag = float(np.mean(tag_means)) if tags else math.nan
    pos_tags = int(np.sum(tag_means > 0.0)) if tags else 0
    mean_jd = float(np.mean([float(np.mean(desc_j[tg])) for tg in tags])) if tags else math.nan
    mean_ja = float(np.mean([float(np.mean(asc_j[tg])) for tg in tags])) if tags else math.nan
    rng = np.random.default_rng(seed)
    p_tag = mc_sign_flip_p(tag_means, 10000, rng) if tags else 1.0
    ci = list(boot_ci(tag_means, 2000, rng)) if tags else [math.nan, math.nan]

    reg_summary = {}
    d_region = math.nan
    p_region = 1.0
    same_sign_regs = 0
    if listed_only and tags:
        by_reg: dict[str, list[float]] = defaultdict(list)
        for tg, val in zip(tags, tag_means):
            by_reg[tag_meta[tg]["region"]].append(float(val))
        regs = sorted(by_reg.keys())
        rvals = np.array([float(np.mean(by_reg[r])) for r in regs], dtype=np.float64)
        d_region = float(np.mean(rvals))
        p_region = exact_sign_flip_p(rvals)
        sgn = 1.0 if d_tag >= 0 else -1.0
        same_sign_regs = int(np.sum(rvals * sgn > 0.0))
        for r, rv in zip(regs, rvals):
            reg_summary[r] = {"n_tags": len(by_reg[r]), "mean": float(rv), "pos": sum(1 for x in by_reg[r] if x > 0.0)}

    return {
        "n_tags": len(tags),
        "n_dives": n_dives,
        "mean_desc_jit": mean_jd,
        "mean_asc_jit": mean_ja,
        "d_tag": d_tag,
        "pos_tags": pos_tags,
        "p_tag": p_tag,
        "ci95": ci,
        "d_region": d_region,
        "p_region": p_region,
        "same_sign_regs": same_sign_regs,
        "regions": reg_summary,
    }


def run_self_test() -> None:
    print("Running --self-test ...")
    rng = np.random.default_rng(SEED)
    meta = {f"T{i}": {"region": f"R{i % 7}"} for i in range(42)}
    for label, mult in [("Equal jitter (1.0x)", 1.0), ("Planted 1.5x ascent jitter", 1.5)]:
        data = {}
        for tg in meta:
            ts, zs = [], []
            tc = 0.0
            for _ in range(5):
                for s in range(120):
                    ts.append(tc)
                    zs.append(750.0 * s / 120.0)
                    tc += 0.7 * math.exp(float(rng.normal(0.0, 0.04)))
                ts.append(tc)
                zs.append(800.0)
                tc += 0.7
                for s in range(120):
                    ts.append(tc)
                    zs.append(750.0 * (1.0 - s / 120.0))
                    tc += 0.7 * math.exp(float(rng.normal(0.0, 0.04 * mult)))
                tc += 900.0
            data[tg] = (np.asarray(ts, dtype=np.float64), np.asarray(zs, dtype=np.float64))
        res = eval_cohort(data, meta, True, 0.0, 200.0, 20, False, SEED + 1)
        print(f"  [{label}] d_tag={res['d_tag']:+.4f}, p_tag={res['p_tag']:.4f}")
        if mult == 1.0:
            assert res["p_tag"] > 0.10
        else:
            assert abs(res["d_tag"] - math.log(1.5)) < 0.12 and res["p_tag"] < 0.01

    # Boundary-crossing constant-ICI dive -> exact 0.0 jitter
    ts_b, zs_b = [], []
    tc = 0.0
    for s in range(100):
        ts_b.append(tc); zs_b.append(800.0 * s / 100.0); tc += 0.7
    ts_b.append(tc); zs_b.append(800.0); tc += 0.7
    for zv in list(np.linspace(780, 500, 60)) + list(np.linspace(510, 720, 60)) + list(np.linspace(710, 50, 120)):
        ts_b.append(tc); zs_b.append(float(zv)); tc += 0.7
    tb, zb = np.asarray(ts_b), np.asarray(zs_b)
    da = leg_triple_diffs(tb[100:], zb[100:], usual_mask(tb)[100:], 0.0, 600.0)
    assert len(da) >= 20 and scale_val(da, False) < 1e-12
    print(f"  [Boundary-crossing constant ICI] n_triples={len(da)}, jitter={scale_val(da, False):.3e}")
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

    p1 = eval_cohort(tags_data, tag_meta, True, 0.0, 200.0, 20, False, SEED)
    g1 = eval_cohort(tags_data, tag_meta, True, 200.0, 350.0, 15, False, SEED + 10)
    g2 = eval_cohort(tags_data, tag_meta, True, 0.0, 200.0, 20, True, SEED + 20)
    g3 = eval_cohort(tags_data, tag_meta, False, 0.0, 200.0, 20, False, SEED + 30)

    sgn = 1.0 if p1["d_tag"] >= 0 else -1.0
    if (
        abs(p1["d_tag"]) >= 0.05
        and p1["p_tag"] <= 0.01
        and p1["same_sign_regs"] >= 5
        and g1["d_tag"] * sgn > 0
        and g1["p_tag"] <= 0.025
        and g2["d_tag"] * sgn > 0
        and g2["p_tag"] <= 0.025
    ):
        verdict = "TRANSIT_JITTER_ASYMMETRIC"
    elif p1["p_tag"] > 0.05 or abs(p1["d_tag"]) < 0.02:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    print("=== S429C ASCENT VS DESCENT TRANSIT CLICK-TO-CLICK TIMING JITTER ===")
    for name, r in [
        ("P1 transit SD (listed)  ", p1),
        ("G1 midwater 200..0.75z  ", g1),
        ("G2 transit MAD (listed) ", g2),
        ("G3 all tags SD          ", g3),
    ]:
        print(
            f"{name} | tags={r['n_tags']:3d} dives={r['n_dives']:4d} | "
            f"desc={r['mean_desc_jit']:.4f} asc={r['mean_asc_jit']:.4f} d_tag={r['d_tag']:+.4f} "
            f"(pos={r['pos_tags']}/{r['n_tags']}) p_tag={r['p_tag']:.4f} CI=[{r['ci95'][0]:+.4f}, {r['ci95'][1]:+.4f}]"
        )
    print(f"  P1 Equal-region (7 regs): d_reg={p1['d_region']:+.4f}, same_sign={p1['same_sign_regs']}/7, p_reg={p1['p_region']:.4f}")
    for reg, rv in sorted(p1["regions"].items()):
        print(f"    {reg:15s}: n={rv['n_tags']:2d}, mean={rv['mean']:+.4f} (pos={rv['pos']}/{rv['n_tags']})")
    print(f"\nVERDICT: {verdict}")

    out = {"verdict": verdict, "P1": p1, "G1": g1, "G2": g2, "G3": g3}
    if args.json_out:
        args.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
