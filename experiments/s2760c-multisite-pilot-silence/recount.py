#!/usr/bin/env python3
"""Zero-shared-code independent verifier for S2760C multi-site pilot-whale silence results.

Uses Python standard library and NumPy only; imports nothing from multisite_pilot.py.

Usage:
  python3 -I experiments/s2760c-multisite-pilot-silence/recount.py \
    experiments/s2760c-multisite-pilot-silence/results

Optional raw-input checksum check:
  python3 -I experiments/s2760c-multisite-pilot-silence/recount.py \
    experiments/s2760c-multisite-pilot-silence/results \
    --data-dir "$DATA" \
    --sha-file experiments/s2760c-multisite-pilot-silence/inputs.sha256
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


BOOT_DRAWS = 4000
STRETCH = 1.25
INDEP_SEED = 77771
FLOAT_TOL = 1e-3


def sha256_path(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def verify_raw_checksums(data_dir: Path, sha_file: Path) -> int:
    checked = 0
    for raw_line in sha_file.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        expected_hex, filename = line.split()
        target = data_dir / filename
        if not target.exists():
            raise SystemExit(f"FAIL: missing raw file {target}")
        got_hex = sha256_path(target)
        if got_hex != expected_hex:
            raise SystemExit(
                f"FAIL: SHA-256 mismatch for {filename}: got {got_hex}, expected {expected_hex}"
            )
        checked += 1
    return checked


def read_rows(path: Path) -> list[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(newline="") as fh:
        return list(csv.DictReader(fh))


def ab_ratio(o_aft: float, e_aft: float, o_bef: float, e_bef: float) -> float:
    return (1.0 - o_aft / e_aft) - (1.0 - o_bef / e_bef)


def ab_ratio_vec(mat: np.ndarray) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return (1.0 - mat[:, 0] / mat[:, 1]) - (1.0 - mat[:, 2] / mat[:, 3])


def compute_match_weights(pilot_rows: list[dict], dolphin_rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    if not pilot_rows or not dolphin_rows:
        return np.ones(len(pilot_rows), float), np.ones(len(dolphin_rows), float)
    p_len = np.array([int(r["len_bins"]) for r in pilot_rows], float)
    p_loud = np.array([float(r["loudness"]) for r in pilot_rows], float)
    q_len = np.array([int(r["len_bins"]) for r in dolphin_rows], float)
    q_loud = np.array([float(r["loudness"]) for r in dolphin_rows], float)

    len_cuts = np.percentile(p_len, [100.0 / 3.0, 200.0 / 3.0])
    loud_cuts = np.percentile(p_loud, [25.0, 50.0, 75.0])

    def cell_id(lv: np.ndarray, sv: np.ndarray) -> np.ndarray:
        return 4 * np.searchsorted(len_cuts, lv, side="left") + np.searchsorted(loud_cuts, sv, side="left")

    pc = cell_id(p_len, p_loud)
    qc = cell_id(q_len, q_loud)
    cnt_p = np.zeros(12, float)
    cnt_q = np.zeros(12, float)
    for idx in pc:
        cnt_p[idx] += 1.0
    for idx in qc:
        cnt_q[idx] += 1.0
    denom = np.maximum(cnt_p + cnt_q, 1.0)
    wp = np.array([cnt_q[i] / denom[i] for i in pc], float)
    wq = np.array([cnt_p[i] / denom[i] for i in qc], float)
    return wp, wq


def sum_four(rows: list[dict], weights: np.ndarray) -> tuple[float, float, float, float]:
    oa = ea = ob = eb = 0.0
    for r, wt in zip(rows, weights):
        oa += float(r["o_aft"]) * wt
        ea += float(r["exp_aft"]) * wt
        ob += float(r["o_bef"]) * wt
        eb += float(r["exp_bef"]) * wt
    return oa, ea, ob, eb


def check_close(label: str, got: float, exp: float, tol: float = FLOAT_TOL) -> None:
    if got is None or exp is None:
        if got != exp:
            raise AssertionError(f"{label}: got={got}, expected={exp}")
        return
    diff = abs(got - exp)
    if not math.isfinite(diff) or diff > tol:
        raise AssertionError(f"{label}: got={got:.6f}, expected={exp:.6f}, diff={diff:.6f} > {tol}")


def check_exact(label: str, got, exp) -> None:
    if got != exp:
        raise AssertionError(f"{label}: got={got!r}, expected={exp!r}")


def verify_arm(
    name: str,
    reported: dict,
    pilot_rows: list[dict],
    dolphin_rows: list[dict],
    spatial_rows: list[dict] | None,
    no_bound: float,
    require_lospo: bool,
    require_spatial: bool,
    rng: np.random.Generator,
) -> list[str]:
    lines = [f"\n=== {name} ==="]

    # Exact counts
    check_exact(f"{name}.n_pilot", len(pilot_rows), reported["n_pilot"])
    check_exact(f"{name}.n_dolphin", len(dolphin_rows), reported["n_dolphin"])
    sp_n = len(spatial_rows) if spatial_rows is not None else 0
    check_exact(f"{name}.n_spatial_placebo", sp_n, reported["n_spatial_placebo"])

    all_weeks = {int(r["week"]) for r in pilot_rows} | {int(r["week"]) for r in dolphin_rows}
    if spatial_rows:
        all_weeks |= {int(r["week"]) for r in spatial_rows}
    week_list = sorted(all_weeks)
    week_pos = {w: i for i, w in enumerate(week_list)}
    sites_set = sorted({r["site"] for r in pilot_rows})
    check_exact(f"{name}.n_weeks", len(week_list), reported["n_weeks"])
    check_exact(f"{name}.n_sites", len(sites_set), reported["n_sites"])

    # Point estimates
    ones_p = np.ones(len(pilot_rows), float)
    wp, wq = compute_match_weights(pilot_rows, dolphin_rows)

    tp = sum_four(pilot_rows, ones_p)
    tpw = sum_four(pilot_rows, wp)
    tqw = sum_four(dolphin_rows, wq)
    d_p = ab_ratio(*tp)
    d_pw = ab_ratio(*tpw)
    d_qw = ab_ratio(*tqw)
    diff_pd = d_pw - d_qw

    check_close(f"{name}.d_ab_pilot", d_p, reported["d_ab_pilot"])
    check_close(f"{name}.d_ab_pilot_w", d_pw, reported["d_ab_pilot_w"])
    check_close(f"{name}.d_ab_dolphin_w", d_qw, reported["d_ab_dolphin_w"])
    check_close(f"{name}.pilot_minus_dolphin_w", diff_pd, reported["pilot_minus_dolphin_w"])

    loss_ap = 1.0 - tp[0] / tp[1] if tp[1] > 0 else None
    loss_bp = 1.0 - tp[2] / tp[3] if tp[3] > 0 else None
    loss_ad = 1.0 - tqw[0] / tqw[1] if tqw[1] > 0 else None
    loss_bd = 1.0 - tqw[2] / tqw[3] if tqw[3] > 0 else None
    check_close(f"{name}.loss_after_pilot", loss_ap, reported["loss_after_pilot"])
    check_close(f"{name}.loss_before_pilot", loss_bp, reported["loss_before_pilot"])
    check_close(f"{name}.loss_after_dolphin_w", loss_ad, reported["loss_after_dolphin_w"])
    check_close(f"{name}.loss_before_dolphin_w", loss_bd, reported["loss_before_dolphin_w"])

    d_sp = None
    if spatial_rows:
        tsp = sum_four(spatial_rows, np.ones(len(spatial_rows), float))
        d_sp = ab_ratio(*tsp)
        check_close(f"{name}.d_ab_spatial", d_sp, reported["d_ab_spatial"])
    elif reported["d_ab_spatial"] is not None:
        raise AssertionError(f"{name}.d_ab_spatial expected None, got {reported['d_ab_spatial']}")

    # Leave-one-site-out
    loso_calc = {}
    for st in sites_set:
        sub = [r for r in pilot_rows if r["site"] != st]
        if sub:
            loso_calc[st] = ab_ratio(*sum_four(sub, np.ones(len(sub), float)))
    check_exact(f"{name}.loso_keys", sorted(loso_calc.keys()), sorted(reported["loso"].keys()))
    for st, val in loso_calc.items():
        check_close(f"{name}.loso.{st}", val, reported["loso"][st])
    min_loso = min(loso_calc.values()) if loso_calc else None
    check_close(f"{name}.min_loso", min_loso, reported["min_loso"])

    # Leave-one-species-out
    min_lospo = None
    if require_lospo:
        spp_set = sorted({r["species"] for r in pilot_rows})
        lospo_calc = {}
        for sp in spp_set:
            sub = [r for r in pilot_rows if r["species"] != sp]
            if sub:
                lospo_calc[sp] = ab_ratio(*sum_four(sub, np.ones(len(sub), float)))
        check_exact(f"{name}.lospo_keys", sorted(lospo_calc.keys()), sorted(reported["lospo"].keys()))
        for sp, val in lospo_calc.items():
            check_close(f"{name}.lospo.{sp}", val, reported["lospo"][sp])
        min_lospo = min(lospo_calc.values()) if lospo_calc else None
        check_close(f"{name}.min_lospo", min_lospo, reported["min_lospo"])

    # Re-evaluate verdict gates against reported CIs
    ci_p = reported["ci95_pilot"]
    ci_qw = reported["ci95_dolphin_w"]
    ci_sp = reported["ci95_spatial"]
    pd_p5 = reported["pilot_minus_dolphin_p5_p95"][0]
    sp_diff_p5 = reported["own_minus_spatial_p5"]

    spatial_ok = True
    if require_spatial:
        if d_sp is None or ci_sp is None or not math.isfinite(d_sp):
            spatial_ok = False
        else:
            spatial_ok = (sp_diff_p5 > 0.0) or ((ci_sp[0] <= 0.0 <= ci_sp[1]) and (d_sp < d_p / 2.0))
    check_exact(f"{name}.spatial_ok", spatial_ok, reported["spatial_ok"])

    support_ok = (len(pilot_rows) >= 500) and (len(sites_set) >= 5)
    check_exact(f"{name}.support_ok", support_ok, reported["support_ok"])

    base_ok = (
        support_ok
        and (d_p >= 0.10)
        and (ci_p[0] > 0.0)
        and (min_loso is not None and min_loso >= 0.05)
        and ((not require_lospo) or (min_lospo is not None and min_lospo >= 0.05))
        and spatial_ok
    )
    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif base_ok and pd_p5 > 0.0:
        verdict = "QUIET AFTER PILOT WHALES"
    elif base_ok and d_qw >= 0.10 and ci_qw[0] > 0.0:
        verdict = "QUIET AFTER BOTH"
    elif ci_p[0] > -no_bound and ci_p[1] < no_bound:
        verdict = f"NO SILENCE >= {int(round(no_bound * 100))}%"
    else:
        verdict = "UNDECIDED"
    check_exact(f"{name}.verdict", verdict, reported["verdict"])

    # Independent stretched whole-week bootstrap (different seed: 77771)
    nw = len(week_list)
    mat_p = np.zeros((nw, 4), float)
    mat_pw = np.zeros((nw, 4), float)
    mat_qw = np.zeros((nw, 4), float)
    mat_sp = np.zeros((nw, 4), float)
    for r in pilot_rows:
        wi = week_pos[int(r["week"])]
        mat_p[wi] += [float(r["o_aft"]), float(r["exp_aft"]), float(r["o_bef"]), float(r["exp_bef"])]
    for r, wt in zip(pilot_rows, wp):
        wi = week_pos[int(r["week"])]
        mat_pw[wi] += wt * np.array([float(r["o_aft"]), float(r["exp_aft"]), float(r["o_bef"]), float(r["exp_bef"])])
    for r, wt in zip(dolphin_rows, wq):
        wi = week_pos[int(r["week"])]
        mat_qw[wi] += wt * np.array([float(r["o_aft"]), float(r["exp_aft"]), float(r["o_bef"]), float(r["exp_bef"])])
    if spatial_rows:
        for r in spatial_rows:
            wi = week_pos[int(r["week"])]
            mat_sp[wi] += [float(r["o_aft"]), float(r["exp_aft"]), float(r["o_bef"]), float(r["exp_bef"])]

    idx_draws = rng.integers(0, nw, size=(BOOT_DRAWS, nw))
    counts = np.zeros((BOOT_DRAWS, nw), float)
    row_idx = np.repeat(np.arange(BOOT_DRAWS), nw)
    np.add.at(counts, (row_idx, idx_draws.ravel()), 1.0)

    bs_p = d_p + STRETCH * (ab_ratio_vec(counts @ mat_p) - d_p)
    bs_pw = d_pw + STRETCH * (ab_ratio_vec(counts @ mat_pw) - d_pw)
    bs_qw = d_qw + STRETCH * (ab_ratio_vec(counts @ mat_qw) - d_qw)
    ind_ci_p = [float(x) for x in np.nanpercentile(bs_p, [2.5, 97.5])]
    ind_ci_pw = [float(x) for x in np.nanpercentile(bs_pw, [2.5, 97.5])]
    ind_ci_qw = [float(x) for x in np.nanpercentile(bs_qw, [2.5, 97.5])]
    ind_pd_p5, ind_pd_p95 = [float(x) for x in np.nanpercentile(bs_pw - bs_qw, [5.0, 95.0])]

    lines.append(
        f"counts: n_pilot={len(pilot_rows)} n_dolphin={len(dolphin_rows)} "
        f"n_spatial={sp_n} n_weeks={nw} n_sites={len(sites_set)} [EXACT MATCH]"
    )
    lines.append(
        f"d_ab_pilot={d_p:+.4f} (reported {reported['d_ab_pilot']:+.4f}) "
        f"CI95_rep={ci_p} CI95_indep(seed={INDEP_SEED})=[{ind_ci_p[0]:+.4f}, {ind_ci_p[1]:+.4f}]"
    )
    lines.append(
        f"d_ab_pilot_w={d_pw:+.4f} CI95_indep=[{ind_ci_pw[0]:+.4f}, {ind_ci_pw[1]:+.4f}] | "
        f"d_ab_dolphin_w={d_qw:+.4f} CI95_indep=[{ind_ci_qw[0]:+.4f}, {ind_ci_qw[1]:+.4f}]"
    )
    lines.append(
        f"pilot_minus_dolphin_w={diff_pd:+.4f} p5_p95_rep={reported['pilot_minus_dolphin_p5_p95']} "
        f"p5_p95_indep=[{ind_pd_p5:+.4f}, {ind_pd_p95:+.4f}]"
    )
    if spatial_rows:
        bs_sp = d_sp + STRETCH * (ab_ratio_vec(counts @ mat_sp) - d_sp)
        ind_ci_sp = [float(x) for x in np.nanpercentile(bs_sp, [2.5, 97.5])]
        ind_sp_p5 = float(np.nanpercentile(bs_p - bs_sp, 5.0))
        lines.append(
            f"d_ab_spatial={d_sp:+.4f} CI95_rep={ci_sp} CI95_indep=[{ind_ci_sp[0]:+.4f}, {ind_ci_sp[1]:+.4f}] | "
            f"own_minus_spatial_p5_rep={sp_diff_p5:+.4f} indep={ind_sp_p5:+.4f} spatial_ok={spatial_ok}"
        )
    lines.append(
        f"loss_pilot after={loss_ap:+.4f} before={loss_bp:+.4f} | "
        f"loss_dolphin_w after={loss_ad:+.4f} before={loss_bd:+.4f}"
    )
    lines.append(
        f"min_loso={min_loso:+.4f}" + (f" min_lospo={min_lospo:+.4f}" if require_lospo else "")
        + f" | verdict={verdict} [MATCH]"
    )
    return lines


def verify_strata(
    strata_rows: list[dict],
    arm1_p: list[dict],
    arm1_d: list[dict],
    arm2_p: list[dict],
    arm2_d: list[dict],
) -> str:
    by_key_p = defaultdict(list)
    by_key_d = defaultdict(list)
    for r in arm1_p:
        by_key_p[("arm1_beaked", r["site"], r["species"])].append(r)
    for r in arm1_d:
        by_key_d[("arm1_beaked", r["site"], r["species"])].append(r)
    for r in arm2_p:
        by_key_p[("arm2_sperm", r["site"], r["species"])].append(r)
    for r in arm2_d:
        by_key_d[("arm2_sperm", r["site"], r["species"])].append(r)

    checked = 0
    for sr in strata_rows:
        key = (sr["arm"], sr["site"], sr["species"])
        pr = by_key_p[key]
        dr = by_key_d[key]
        check_exact(f"strata.{key}.n_ab_pilot", len(pr), int(sr["n_ab_pilot"]))
        check_exact(f"strata.{key}.n_ab_dolphin", len(dr), int(sr["n_ab_dolphin"]))
        if pr:
            val_p = ab_ratio(*sum_four(pr, np.ones(len(pr), float)))
            check_close(f"strata.{key}.d_ab_pilot", val_p, float(sr["d_ab_pilot"]))
        else:
            check_exact(f"strata.{key}.d_ab_pilot", "", sr["d_ab_pilot"])
        if dr:
            val_d = ab_ratio(*sum_four(dr, np.ones(len(dr), float)))
            check_close(f"strata.{key}.d_ab_dolphin", val_d, float(sr["d_ab_dolphin"]))
        else:
            check_exact(f"strata.{key}.d_ab_dolphin", "", sr["d_ab_dolphin"])
        checked += 1
    return f"strata.csv: {checked}/{len(strata_rows)} rows matched [EXACT counts, tol={FLOAT_TOL}]"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir", type=Path)
    ap.add_argument("--data-dir", type=Path, default=None)
    ap.add_argument("--sha-file", type=Path, default=None)
    args = ap.parse_args()

    res_dir = args.results_dir
    out_lines = [f"Independent recount of {res_dir.name} (zero imports from multisite_pilot.py)"]

    if args.data_dir and args.sha_file:
        n_chk = verify_raw_checksums(args.data_dir, args.sha_file)
        out_lines.append(f"raw SHA-256 verification: {n_chk}/{n_chk} files matched")

    summary = json.loads((res_dir / "summary.json").read_text())
    arm1_p = read_rows(res_dir / "arm1_pilot.csv")
    arm1_d = read_rows(res_dir / "arm1_dolphin.csv")
    arm3_sp = read_rows(res_dir / "arm3_spatial.csv")
    arm2_p = read_rows(res_dir / "arm2_pilot.csv")
    arm2_d = read_rows(res_dir / "arm2_dolphin.csv")
    strata_rows = read_rows(res_dir / "strata.csv")

    rng = np.random.default_rng(INDEP_SEED)
    out_lines.extend(
        verify_arm(
            "arm1_beaked_direct_ab",
            summary["arm1_beaked_direct_ab"],
            arm1_p,
            arm1_d,
            arm3_sp,
            no_bound=0.25,
            require_lospo=True,
            require_spatial=True,
            rng=rng,
        )
    )
    out_lines.extend(
        verify_arm(
            "arm2_sperm_direct_ab",
            summary["arm2_sperm_direct_ab"],
            arm2_p,
            arm2_d,
            None,
            no_bound=0.15,
            require_lospo=False,
            require_spatial=False,
            rng=rng,
        )
    )
    out_lines.append("\n" + verify_strata(strata_rows, arm1_p, arm1_d, arm2_p, arm2_d))
    out_lines.append("\nRECOUNT: PASS")
    print("\n".join(out_lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
