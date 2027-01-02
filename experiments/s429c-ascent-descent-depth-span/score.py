#!/usr/bin/env python3
"""Score S429C descent click-onset vs ascent click-cessation depth asymmetry."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

CLALL_SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TAGS_SHA256 = "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6"
SEED = 20261224


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def load_listed_tags(path: Path) -> dict[str, str]:
    tags: dict[str, str] = {}
    with path.open("r", encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f, delimiter=" ")
        header = next(reader, None)
        if header is None:
            raise ValueError("Empty ListOfTagsUsed.txt")
        for row in reader:
            row = [c for c in row if c != ""]
            if len(row) < 3:
                continue
            tags[row[1].strip('"')] = row[2].strip('"')
    return tags


def load_clall_all(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    t_buf: dict[str, list[float]] = defaultdict(list)
    z_buf: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8", errors="replace") as f:
        _ = f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tag = parts[2].strip('"')
            try:
                t = float(parts[1].strip('"'))
                z = float(parts[3].strip('"'))
            except ValueError:
                continue
            if math.isfinite(t) and math.isfinite(z):
                t_buf[tag].append(t)
                z_buf[tag].append(z)
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for tag in sorted(t_buf):
        t_arr = np.asarray(t_buf[tag], dtype=np.float64)
        z_arr = np.asarray(z_buf[tag], dtype=np.float64)
        order = np.argsort(t_arr, kind="mergesort")
        out[tag] = (t_arr[order], z_arr[order])
    return out


def usual_mask(t: np.ndarray) -> np.ndarray:
    n = len(t)
    if n == 0:
        return np.zeros(0, dtype=bool)
    g_prev = np.empty(n, dtype=np.float64)
    g_next = np.empty(n, dtype=np.float64)
    g_prev[0] = 9.0
    g_next[-1] = 9.0
    if n > 1:
        dt = np.diff(t)
        g_prev[1:] = dt
        g_next[:-1] = dt
    return (g_prev > 0.2) & (g_next > 0.2)


def extract_dive_endpoints(
    t: np.ndarray,
    z: np.ndarray,
    min_max_z: float,
    normalize: bool,
) -> list[tuple[float, float, float]]:
    """Returns list of (metric, z_first, z_last) per qualifying dive."""
    n = len(t)
    if n < 30:
        return []
    u = usual_mask(t)
    dt_all = np.diff(t)
    split_idx = np.flatnonzero(dt_all > 600.0) + 1
    starts = np.concatenate(([0], split_idx))
    ends = np.concatenate((split_idx, [n]))

    out: list[tuple[float, float, float]] = []
    for s, e in zip(starts, ends):
        if e - s < 30:
            continue
        td = t[s:e]
        if float(td[-1] - td[0]) < 300.0:
            continue
        zd = z[s:e]
        i_peak = int(np.argmax(zd))
        max_z = float(zd[i_peak])
        if max_z < min_max_z:
            continue
        ud = u[s:e]
        u_idx = np.flatnonzero(ud)
        if len(u_idx) < 2:
            continue
        i_first = int(u_idx[0])
        i_last = int(u_idx[-1])
        if not (i_first < i_peak < i_last):
            continue
        z_first = float(zd[i_first])
        z_last = float(zd[i_last])
        val = (z_last - z_first) / max_z if normalize else (z_last - z_first)
        out.append((val, z_first, z_last))
    return out


def sign_flip_p(vals: np.ndarray, n_flips: int, seed: int) -> float:
    obs = float(np.mean(vals))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_flips, len(vals)))
    flips = np.mean(signs * vals[None, :], axis=1)
    ge = int(np.sum(np.abs(flips) >= abs(obs) - 1e-15))
    return float((ge + 1) / (n_flips + 1))


def exact_sign_flip_p(vals: np.ndarray) -> float:
    k = len(vals)
    if k == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    total = 1 << k
    ge = 0
    for mask in range(total):
        s = 0.0
        for i in range(k):
            s += vals[i] if ((mask >> i) & 1) else -vals[i]
        if abs(s / k) >= obs - 1e-15:
            ge += 1
    return float(ge / total)


def bootstrap_ci(vals: np.ndarray, n_boot: int, seed: int) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975], method="linear")
    return float(lo), float(hi)


def run_spec(
    tag_data: dict[str, tuple[np.ndarray, np.ndarray]],
    listed: dict[str, str] | None,
    min_max_z: float,
    normalize: bool,
) -> dict:
    tag_means: dict[str, float] = {}
    tag_zf: dict[str, float] = {}
    tag_zl: dict[str, float] = {}
    tag_dives: dict[str, int] = {}
    reg_tags: dict[str, list[float]] = defaultdict(list)
    reg_dives: dict[str, int] = defaultdict(int)

    for tag in sorted(tag_data):
        if listed is not None and tag not in listed:
            continue
        t, z = tag_data[tag]
        rows = extract_dive_endpoints(t, z, min_max_z, normalize)
        if not rows:
            continue
        m = float(np.mean([r[0] for r in rows]))
        zf = float(np.mean([r[1] for r in rows]))
        zl = float(np.mean([r[2] for r in rows]))
        tag_means[tag] = m
        tag_zf[tag] = zf
        tag_zl[tag] = zl
        tag_dives[tag] = len(rows)
        if listed is not None:
            reg = listed[tag]
            reg_tags[reg].append(m)
            reg_dives[reg] += len(rows)

    keys = sorted(tag_means)
    t_vals = np.asarray([tag_means[k] for k in keys], dtype=np.float64)
    zf_vals = np.asarray([tag_zf[k] for k in keys], dtype=np.float64)
    zl_vals = np.asarray([tag_zl[k] for k in keys], dtype=np.float64)

    d_tag = float(np.mean(t_vals))
    p_tag = sign_flip_p(t_vals, 10000, SEED)
    ci_lo, ci_hi = bootstrap_ci(t_vals, 2000, SEED)

    out = {
        "n_tags": int(len(t_vals)),
        "n_dives": int(sum(tag_dives.values())),
        "d_tag": d_tag,
        "z_first_tag_mean": float(np.mean(zf_vals)),
        "z_last_tag_mean": float(np.mean(zl_vals)),
        "p_tag": p_tag,
        "ci95_lo": ci_lo,
        "ci95_hi": ci_hi,
        "n_pos_tags": int(np.sum(t_vals > 0.0)),
        "n_neg_tags": int(np.sum(t_vals < 0.0)),
    }
    if listed is not None:
        reg_names = sorted(reg_tags)
        r_vals = np.asarray([float(np.mean(reg_tags[r])) for r in reg_names], dtype=np.float64)
        out["n_regions"] = int(len(reg_names))
        out["d_region"] = float(np.mean(r_vals))
        out["p_region"] = exact_sign_flip_p(r_vals)
        out["n_pos_regions"] = int(np.sum(r_vals > 0.0))
        out["n_neg_regions"] = int(np.sum(r_vals < 0.0))
        regions_out = {}
        for r in reg_names:
            arr = np.asarray(reg_tags[r], dtype=np.float64)
            regions_out[r] = {
                "n_tags": int(len(arr)),
                "n_dives": int(reg_dives[r]),
                "d_tag_mean": float(np.mean(arr)),
                "n_pos_tags": int(np.sum(arr > 0.0)),
            }
        out["regions"] = regions_out
    return out


def decide_verdict(p1: dict, g1: dict, g2: dict) -> str:
    d = p1["d_tag"]
    p = p1["p_tag"]
    if p > 0.05 or abs(d) < 10.0:
        return "NOT_SUPPORTED"
    sign = 1 if d > 0 else -1
    same_reg = p1["n_pos_regions"] if sign > 0 else p1["n_neg_regions"]
    g1_ok = (g1["d_tag"] * sign > 0) and (g1["p_tag"] <= 0.025)
    g2_ok = (g2["d_tag"] * sign > 0) and (g2["p_tag"] <= 0.025)
    if abs(d) >= 25.0 and p <= 0.01 and same_reg >= 5 and g1_ok and g2_ok:
        return "ONSET_CESSATION_DEPTH_ASYMMETRIC"
    return "INCONCLUSIVE"


def self_test() -> None:
    rng = np.random.default_rng(SEED)

    def make_synth(shift_m: float) -> tuple[dict[str, tuple[np.ndarray, np.ndarray]], dict[str, str]]:
        td: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        tr: dict[str, str] = {}
        for i in range(42):
            tag = f"syn_{i:02d}"
            tr[tag] = f"R{i % 7}"
            t = np.linspace(0.0, 600.0, 60)
            z = np.concatenate((
                np.linspace(150.0 + rng.normal(0.0, 20.0), 600.0, 30),
                np.linspace(600.0, 150.0 + shift_m + rng.normal(0.0, 20.0), 30),
            ))
            td[tag] = (t, z)
        return td, tr

    td0, tr0 = make_synth(0.0)
    r0 = run_spec(td0, tr0, 200.0, False)
    assert r0["p_tag"] > 0.10, f"Symmetric failed: {r0}"

    tdp, trp = make_synth(100.0)
    rp = run_spec(tdp, trp, 200.0, False)
    assert rp["d_tag"] > 80.0 and rp["p_tag"] < 0.01, f"Deeper cessation failed: {rp}"

    tdn, trn = make_synth(-100.0)
    rn = run_spec(tdn, trn, 200.0, False)
    assert rn["d_tag"] < -80.0 and rn["p_tag"] < 0.01, f"Deeper onset failed: {rn}"

    # Verify non-usual buzz clicks at start/end are ignored
    t_b = np.concatenate(([0.0, 0.05], np.linspace(10.0, 590.0, 50), [599.95, 600.0]))
    z_b = np.concatenate(([10.0, 12.0], np.linspace(100.0, 500.0, 25), np.linspace(500.0, 250.0, 25), [15.0, 10.0]))
    rows = extract_dive_endpoints(t_b, z_b, 200.0, False)
    assert len(rows) == 1 and abs(rows[0][1] - 100.0) < 1e-9 and abs(rows[0][2] - 250.0) < 1e-9, f"Buzz filter failed: {rows}"

    print("SELF-TEST PASSED")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return 0

    if not args.data_dir:
        ap.error("--data-dir is required unless --self-test is set")

    clall_path = args.data_dir / "clall.txt"
    tags_path = args.data_dir / "ListOfTagsUsed.txt"
    got_clall = sha256_file(clall_path)
    got_tags = sha256_file(tags_path)
    if got_clall != CLALL_SHA256:
        raise ValueError(f"clall.txt SHA-256 mismatch: {got_clall}")
    if got_tags != TAGS_SHA256:
        raise ValueError(f"ListOfTagsUsed.txt SHA-256 mismatch: {got_tags}")

    listed = load_listed_tags(tags_path)
    all_data = load_clall_all(clall_path)

    p1 = run_spec(all_data, listed, 200.0, False)
    g1 = run_spec(all_data, listed, 400.0, False)
    g2 = run_spec(all_data, listed, 200.0, True)
    g3 = run_spec(all_data, None, 200.0, False)
    verdict = decide_verdict(p1, g1, g2)

    result = {
        "verdict": verdict,
        "sha256": {"clall.txt": got_clall, "ListOfTagsUsed.txt": got_tags},
        "P1_listed_200m": p1,
        "G1_listed_400m": g1,
        "G2_listed_norm": g2,
        "G3_all_tags_200m": g3,
    }

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for label, d in [("P1", p1), ("G1", g1), ("G2", g2), ("G3", g3)]:
        reg_str = f" d_region={d['d_region']:+.6f} p_region={d['p_region']:.6f} pos_reg={d['n_pos_regions']}/{d['n_regions']}" if "d_region" in d else ""
        print(
            f"{label}: n_tags={d['n_tags']} n_dives={d['n_dives']} "
            f"d_tag={d['d_tag']:+.6f} z_first={d['z_first_tag_mean']:.2f} z_last={d['z_last_tag_mean']:.2f} "
            f"p_tag={d['p_tag']:.6f} pos_tags={d['n_pos_tags']}/{d['n_tags']} "
            f"CI95=[{d['ci95_lo']:+.6f}, {d['ci95_hi']:+.6f}]{reg_str}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
