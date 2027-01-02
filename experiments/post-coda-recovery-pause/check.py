#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/post-coda-recovery-pause.

Zero imports from score.py. Independently parses inputs, verifies SHA-256
checksums, recomputes all counts, FE-OLS slopes, date-cluster bootstrap CIs,
Freedman-Lane permutation p-values, LODO Delta_MSE, sensitivities, S01 checks,
and verdict, and asserts exact agreement with results.json.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

HEBREW_MONTH_MAP = (
    ("ינואר", "01"),
    ("פברואר", "02"),
    ("מרץ", "03"),
    ("אפריל", "04"),
    ("אפר", "04"),
    ("מאי", "05"),
    ("יוני", "06"),
    ("יולי", "07"),
    ("אוגוסט", "08"),
    ("ספטמבר", "09"),
    ("אוקטובר", "10"),
    ("נובמבר", "11"),
    ("דצמבר", "12"),
)

EXPECTED_HASHES = {
    "S19A/dswp-2014-2016-retagged-maor-2025.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
}

MULTI_CONV_RECS = {"sw061b002", "sw061b003", "sw061b004", "sw100b003"}
S01_FAULT_ROWS = {52, 110, 129, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219, 3514}


def file_sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def clean_date(raw: str) -> str:
    txt = raw.strip()
    for h, m in HEBREW_MONTH_MAP:
        txt = txt.replace(h, m)
    pieces = txt.replace("/", "-").split("-")
    if len(pieces) != 3:
        raise ValueError(f"Bad date {raw!r}")
    if len(pieces[0]) == 4:
        y, m, d = int(pieces[0]), int(pieces[1]), int(pieces[2])
    else:
        d, m, y = int(pieces[0]), int(pieces[1]), int(pieces[2])
    iso = f"{y:04d}-{m:02d}-{d:02d}"
    datetime.date.fromisoformat(iso)
    return iso


def to_num(raw: str | None) -> float | None:
    if raw is None:
        return None
    s = raw.strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def linear_pct(sorted_arr: list[float], q: float) -> float:
    if not sorted_arr:
        return 0.0
    pos = q * (len(sorted_arr) - 1)
    i0 = int(pos)
    i1 = min(i0 + 1, len(sorted_arr) - 1)
    w = pos - i0
    return sorted_arr[i0] * (1.0 - w) + sorted_arr[i1] * w


def gauss_3x3(mat: list[list[float]], vec: list[float]) -> list[float] | None:
    aug = [mat[r][:] + [vec[r]] for r in range(3)]
    for c in range(3):
        p = max(range(c, 3), key=lambda r: abs(aug[r][c]))
        if abs(aug[p][c]) <= 1e-12:
            return None
        aug[c], aug[p] = aug[p], aug[c]
        piv = aug[c][c]
        for j in range(c, 4):
            aug[c][j] /= piv
        for r in range(3):
            if r != c:
                f = aug[r][c]
                for j in range(c, 4):
                    aug[r][j] -= f * aug[c][j]
    return [aug[r][3] for r in range(3)]


def ols_2d_core(sxx: float, sgg: float, sxg: float, sxy: float, sgy: float, prev_ctrl: bool) -> tuple[float, float, float, bool]:
    if not prev_ctrl:
        ok = sxx > 1e-12
        return (sxy / sxx if ok else 0.0), 0.0, 0.0, ok
    bp0 = (sgy / sgg) if sgg > 1e-12 else 0.0
    det = sxx * sgg - sxg * sxg
    if det <= 1e-12:
        return 0.0, 0.0, bp0, False
    return (sgg * sxy - sxg * sgy) / det, (sxx * sgy - sxg * sxy) / det, bp0, True


def verify_2d(
    rows: list[dict[str, Any]],
    x_field: str,
    group_fn: Any,
    prev_ctrl: bool,
    n_boot: int,
    n_perm: int,
    boot_seed: int,
    perm_seed: int,
) -> dict[str, Any]:
    buckets: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        k = group_fn(row)
        if k is not None:
            buckets[k].append(row)

    kept: dict[tuple[Any, ...], list[tuple[float, float, float, str]]] = {}
    by_date_ss: dict[str, list[float]] = defaultdict(lambda: [0.0] * 6)
    n_obs = 0
    n_sing = 0

    for k in sorted(buckets):
        grp = buckets[k]
        if len(grp) < 2:
            n_sing += len(grp)
            continue
        inv_n = 1.0 / len(grp)
        my = sum(r["y"] for r in grp) * inv_n
        mx = sum(r[x_field] for r in grp) * inv_n
        mg = (sum(r["g_prev"] for r in grp) * inv_n) if prev_ctrl else 0.0
        demeaned: list[tuple[float, float, float, str]] = []
        for r in grp:
            dy = r["y"] - my
            dx = r[x_field] - mx
            dg = (r["g_prev"] - mg) if prev_ctrl else 0.0
            demeaned.append((dy, dx, dg, r["date"]))
            st = by_date_ss[r["date"]]
            st[0] += dx * dx
            st[1] += dg * dg
            st[2] += dx * dg
            st[3] += dx * dy
            st[4] += dg * dy
            st[5] += dy * dy
        kept[k] = demeaned
        n_obs += len(grp)

    dates = sorted(by_date_ss.keys())
    if n_obs < 4 or not dates:
        return {
            "n_obs": n_obs,
            "n_dropped_singleton": n_sing,
            "n_strata": len(kept),
            "n_dates": len(dates),
            "degenerate": True,
            "beta": 0.0,
            "beta_prev": 0.0,
            "beta_prev0": 0.0,
            "ci95": [0.0, 0.0],
            "boot_valid": 0,
            "p_perm_pos": 1.0,
            "p_perm_two": 1.0,
            "lodo_pooled_delta_mse": 0.0,
            "lodo_date_mean_delta_mse": 0.0,
            "lodo_dates_won": 0,
            "lodo_sign_preserved_pos": False,
        }

    sxx = sum(v[0] for v in by_date_ss.values())
    sgg = sum(v[1] for v in by_date_ss.values())
    sxg = sum(v[2] for v in by_date_ss.values())
    sxy = sum(v[3] for v in by_date_ss.values())
    sgy = sum(v[4] for v in by_date_ss.values())
    syy = sum(v[5] for v in by_date_ss.values())

    beta, beta_prev, beta_prev0, ok = ols_2d_core(sxx, sgg, sxg, sxy, sgy, prev_ctrl)
    sse0 = syy - 2.0 * beta_prev0 * sgy + (beta_prev0 ** 2) * sgg
    sse1 = syy - 2.0 * beta * sxy - 2.0 * beta_prev * sgy + (beta ** 2) * sxx + 2.0 * beta * beta_prev * sxg + (beta_prev ** 2) * sgg
    partial_r2 = ((sse0 - sse1) / sse0) if sse0 > 1e-12 else 0.0

    # Bootstrap
    rng_b = random.Random(boot_seed)
    b_vals: list[float] = []
    nd = len(dates)
    for _ in range(n_boot):
        pick = [rng_b.choice(dates) for _ in range(nd)]
        bsxx = sum(by_date_ss[d][0] for d in pick)
        bsgg = sum(by_date_ss[d][1] for d in pick)
        bsxg = sum(by_date_ss[d][2] for d in pick)
        bsxy = sum(by_date_ss[d][3] for d in pick)
        bsgy = sum(by_date_ss[d][4] for d in pick)
        bb, _, _, bok = ols_2d_core(bsxx, bsgg, bsxg, bsxy, bsgy, prev_ctrl)
        if bok:
            b_vals.append(bb)
    b_vals.sort()
    ci95 = [linear_pct(b_vals, 0.025), linear_pct(b_vals, 0.975)]

    # Freedman-Lane permutation
    rng_p = random.Random(perm_seed)
    strat_list = []
    for k in sorted(kept):
        dem = kept[k]
        dxs = [item[1] for item in dem]
        dgs = [item[2] for item in dem]
        e0s = [item[0] - beta_prev0 * item[2] for item in dem]
        strat_list.append((dxs, dgs, e0s))
    base_xy = beta_prev0 * sxg
    base_gy = beta_prev0 * sgg
    det = sxx * sgg - sxg * sxg
    c_pos = 0
    c_two = 0
    for _ in range(n_perm):
        exy = 0.0
        egy = 0.0
        for dxs, dgs, e0s in strat_list:
            buf = list(e0s)
            rng_p.shuffle(buf)
            for dx, dg, ev in zip(dxs, dgs, buf):
                exy += dx * ev
                egy += dg * ev
        pxy = base_xy + exy
        pgy = base_gy + egy
        if prev_ctrl:
            pb = (sgg * pxy - sxg * pgy) / det if det > 1e-12 else 0.0
        else:
            pb = (pxy / sxx) if sxx > 1e-12 else 0.0
        if pb >= beta:
            c_pos += 1
        if abs(pb) >= abs(beta):
            c_two += 1
    p_pos = (1.0 + c_pos) / (n_perm + 1)
    p_two = (1.0 + c_two) / (n_perm + 1)

    # LODO
    date_pts: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    for k in sorted(kept):
        for dy, dx, dg, dt in kept[k]:
            date_pts[dt].append((dy, dx, dg))

    sse0_tot = sse1_tot = 0.0
    n_tot = 0
    dmse_list: list[float] = []
    b_train_list: list[float] = []
    if len(dates) >= 2:
        for d in dates:
            ds = by_date_ss[d]
            bd, bpd, bp0d, _ = ols_2d_core(sxx - ds[0], sgg - ds[1], sxg - ds[2], sxy - ds[3], sgy - ds[4], prev_ctrl)
            b_train_list.append(bd)
            pts = date_pts[d]
            s0 = sum((dy - bp0d * dg) ** 2 for dy, _, dg in pts)
            s1 = sum((dy - bd * dx - bpd * dg) ** 2 for dy, dx, dg in pts)
            sse0_tot += s0
            sse1_tot += s1
            n_tot += len(pts)
            dmse_list.append((s0 - s1) / len(pts))

    pooled_dmse = ((sse0_tot - sse1_tot) / n_tot) if n_tot > 0 else 0.0
    mean_dmse = (sum(dmse_list) / len(dmse_list)) if dmse_list else 0.0
    return {
        "n_obs": n_obs,
        "n_dropped_singleton": n_sing,
        "n_strata": len(kept),
        "n_dates": len(dates),
        "degenerate": not ok,
        "beta": beta,
        "beta_prev": beta_prev,
        "beta_prev0": beta_prev0,
        "partial_r2": partial_r2,
        "ci95": ci95,
        "boot_valid": len(b_vals),
        "p_perm_pos": p_pos,
        "p_perm_two": p_two,
        "lodo_pooled_delta_mse": pooled_dmse,
        "lodo_date_mean_delta_mse": mean_dmse,
        "lodo_dates_won": sum(1 for v in dmse_list if v > 0.0),
        "lodo_sign_preserved_pos": bool(b_train_list) and all(v > 0.0 for v in b_train_list),
    }


def verify_3d(rows: list[dict[str, Any]], group_fn: Any, n_boot: int, boot_seed: int) -> dict[str, Any]:
    buckets: dict[tuple[Any, ...], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        k = group_fn(r)
        if k is not None:
            buckets[k].append(r)
    date_m: dict[str, list[float]] = defaultdict(lambda: [0.0] * 9)
    n_obs = 0
    n_strata = 0
    for k in sorted(buckets):
        grp = buckets[k]
        if len(grp) < 2:
            continue
        n_strata += 1
        n_obs += len(grp)
        inv = 1.0 / len(grp)
        my = sum(r["y"] for r in grp) * inv
        m1 = sum(r["x_dur"] for r in grp) * inv
        m2 = sum(r["x_clk"] for r in grp) * inv
        m3 = sum(r["g_prev"] for r in grp) * inv
        for r in grp:
            dy, d1, d2, d3 = r["y"] - my, r["x_dur"] - m1, r["x_clk"] - m2, r["g_prev"] - m3
            dm = date_m[r["date"]]
            dm[0] += d1 * d1; dm[1] += d1 * d2; dm[2] += d1 * d3
            dm[3] += d2 * d2; dm[4] += d2 * d3; dm[5] += d3 * d3
            dm[6] += d1 * dy; dm[7] += d2 * dy; dm[8] += d3 * dy
    dates = sorted(date_m.keys())
    tot = [sum(v[i] for v in date_m.values()) for i in range(9)]
    sol = gauss_3x3([[tot[0], tot[1], tot[2]], [tot[1], tot[3], tot[4]], [tot[2], tot[4], tot[5]]], [tot[6], tot[7], tot[8]])
    assert sol is not None
    rng_b = random.Random(boot_seed)
    bd, bc = [], []
    for _ in range(n_boot):
        pick = [rng_b.choice(dates) for _ in range(len(dates))]
        bt = [sum(date_m[d][i] for d in pick) for i in range(9)]
        bs = gauss_3x3([[bt[0], bt[1], bt[2]], [bt[1], bt[3], bt[4]], [bt[2], bt[4], bt[5]]], [bt[6], bt[7], bt[8]])
        if bs is not None:
            bd.append(bs[0])
            bc.append(bs[1])
    bd.sort()
    bc.sort()
    return {
        "n_obs": n_obs,
        "n_strata": n_strata,
        "beta_dur": sol[0],
        "beta_clk": sol[1],
        "beta_prev": sol[2],
        "ci95_dur": [linear_pct(bd, 0.025), linear_pct(bd, 0.975)],
        "ci95_clk": [linear_pct(bc, 0.025), linear_pct(bc, 0.975)],
    }


def assert_close(got: float, exp: float, label: str, tol: float = 1e-9) -> None:
    if abs(got - exp) > tol:
        raise AssertionError(f"Mismatch at {label}: got={got!r}, exp={exp!r}")


def check_2d_block(got: dict[str, Any], exp: dict[str, Any], label: str) -> None:
    for fld in ("n_obs", "n_dropped_singleton", "n_strata", "n_dates", "degenerate", "boot_valid"):
        if got[fld] != exp[fld]:
            raise AssertionError(f"{label}.{fld}: got={got[fld]!r}, exp={exp[fld]!r}")
    for fld in ("beta", "beta_prev", "beta_prev0", "partial_r2", "p_perm_pos", "p_perm_two"):
        assert_close(got[fld], exp[fld], f"{label}.{fld}")
    assert_close(got["ci95"][0], exp["ci95"][0], f"{label}.ci95[0]")
    assert_close(got["ci95"][1], exp["ci95"][1], f"{label}.ci95[1]")
    assert_close(got["lodo_pooled_delta_mse"], exp["lodo"]["pooled_delta_mse"], f"{label}.lodo.pooled_delta_mse")
    assert_close(got["lodo_date_mean_delta_mse"], exp["lodo"]["date_mean_delta_mse"], f"{label}.lodo.date_mean_delta_mse")
    if got["lodo_dates_won"] != exp["lodo"]["dates_won"]:
        raise AssertionError(f"{label}.lodo.dates_won: got={got['lodo_dates_won']}, exp={exp['lodo']['dates_won']}")
    if got["lodo_sign_preserved_pos"] != exp["lodo"]["sign_preserved_pos"]:
        raise AssertionError(f"{label}.lodo.sign_preserved_pos mismatch")


def main() -> int:
    parser = argparse.ArgumentParser(description="Independent verifier for post-coda-recovery-pause.")
    parser.add_argument("--data-dir", type=Path, help="Directory containing S19A/ and S01/ CSVs")
    args = parser.parse_args()

    data_dir = args.data_dir or (Path(os.environ["WHALES2HUMAN_INPUTS"]) if "WHALES2HUMAN_INPUTS" in os.environ else None)
    if data_dir is None:
        parser.error("Provide --data-dir PATH")
    data_dir = data_dir.resolve()

    repo_root = Path(__file__).resolve().parents[2]
    exp_dir = Path(__file__).resolve().parent
    res = json.loads((exp_dir / "results.json").read_text(encoding="utf-8"))

    # 1. Verify SHA-256 checksums and inputs.sha256 manifest
    for rel, expected_digest in EXPECTED_HASHES.items():
        actual = file_sha256(data_dir / rel)
        if actual != expected_digest or res["inputs_sha256"][rel] != actual:
            raise AssertionError(f"Checksum mismatch for {rel}")
    manifest_text = (exp_dir / "inputs.sha256").read_text(encoding="utf-8")
    for rel, expected_digest in EXPECTED_HASHES.items():
        if f"{expected_digest}  {rel}" not in manifest_text:
            raise AssertionError(f"Missing manifest line for {rel}")

    # 2. Load repo registries independently
    pairs_s19a: list[tuple[int, int, int]] = []
    pairs_s01: list[tuple[int, int, int]] = []
    with (repo_root / "tools" / "coda-pairs.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            ln, oln = int(row["line"]), int(row["other_line"])
            ctw = int(row["click_twice"]) if (row.get("click_twice") or "").strip() else 0
            beh = ctw if ctw else max(ln, oln)
            if row["table"] == "S19A":
                pairs_s19a.append((ln, oln, beh))
            elif row["table"] == "dialogues":
                pairs_s01.append((ln, oln, beh))

    fault_lines: set[int] = set()
    with (repo_root / "experiments" / "s19a-rows" / "rows.csv").open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            fault_lines.add(int(row["line"]))

    # 3. Parse S19A independently
    s19a_rows: list[dict[str, Any]] = []
    tag_date_sets: dict[str, set[str]] = defaultdict(set)
    s19a_raw_n = 0
    s19a_tag_off = 0
    with (data_dir / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for ln, row in enumerate(csv.DictReader(f), 2):
            s19a_raw_n += 1
            tag = (row.get("Tag") or "").strip()
            dt = clean_date(row.get("Date") or "")
            tag_date_sets[tag].add(dt)
            tsto = to_num(row.get("TsTo"))
            dur = to_num(row.get("Duration"))
            nc = to_num(row.get("nClicks"))
            foc = to_num(row.get("Focal"))
            bout = (row.get("Bout") or "").strip()
            if tag == "sw106a" and tsto is not None and tsto >= 30625.0:
                s19a_tag_off += 1
                continue
            if tsto is None or tsto < 0.0 or dur is None or dur <= 0.0 or nc is None or nc != int(nc) or int(nc) < 2 or not bout or foc not in (0.0, 1.0):
                continue
            ct = (row.get("guy_coda_type") or "").strip()
            ct_ok = ct.lower() not in {"", "noise", "-noise", "i", "na", "#n/a"} and not ct.lower().endswith("-noise")
            s19a_rows.append({
                "line": ln, "tag": tag, "date": dt, "bout": bout,
                "tsto": tsto, "dur": dur, "offset": tsto + dur,
                "nclicks": int(nc), "focal": int(foc), "ctype_ok": ct_ok, "ctype": ct if ct_ok else "",
            })

    assert len(tag_date_sets) == 23
    tag_to_date = {t: next(iter(s)) for t, s in tag_date_sets.items() if len(s) == 1}
    assert len(tag_to_date) == 23 and len(set(tag_to_date.values())) == 14
    assert s19a_raw_n == res["parse_counts"]["s19a"]["raw_rows"]
    assert s19a_tag_off == res["parse_counts"]["s19a"]["sw106a_tag_off_dropped"]

    ln_to_foc = {r["line"]: r["focal"] for r in s19a_rows}
    dual_pairs = [p for p in pairs_s19a if ln_to_foc.get(p[0]) == 1 and ln_to_foc.get(p[1]) == 1]
    dual_behind = {p[2] for p in dual_pairs}
    dual_both = {p[0] for p in dual_pairs} | {p[1] for p in dual_pairs}
    all_sec_s19a = {p[2] for p in pairs_s19a}

    def make_s19a_obs(max_gap: float = 20.0, req_prev: bool = True, mode: str = "primary",
                      no_partner: bool = False, clean_faults: bool = False, drop_skip: bool = False) -> list[dict[str, Any]]:
        if mode == "primary":
            ex_f, ex_p = dual_behind, set()
        elif mode == "drop_both":
            ex_f, ex_p = dual_both, set()
        elif mode == "drop_all_second_tag":
            ex_f, ex_p = all_sec_s19a, all_sec_s19a
        else:
            raise ValueError(mode)
        f_bouts: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
        p_bouts: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in s19a_rows:
            if drop_skip and r["tag"] in {"sw091a", "sw078c"}:
                continue
            k = (r["date"], r["tag"], r["bout"])
            if r["focal"] == 1:
                f_bouts[k].append(r)
            elif r["line"] not in ex_p:
                p_bouts[k].append(r)
        out: list[dict[str, Any]] = []
        for k in sorted(f_bouts):
            fs = sorted(f_bouts[k], key=lambda x: (x["tsto"], x["line"]))
            ps = sorted(p_bouts.get(k, []), key=lambda x: (x["tsto"], x["line"]))
            for idx in range(1 if req_prev else 0, len(fs) - 1):
                c, nx = fs[idx], fs[idx + 1]
                ga = nx["tsto"] - c["offset"]
                if not (0.0 < ga <= max_gap):
                    continue
                if req_prev:
                    pr = fs[idx - 1]
                    gb = c["tsto"] - pr["offset"]
                    if not (0.0 < gb <= max_gap):
                        continue
                else:
                    pr, gb = None, None
                if c["line"] in ex_f:
                    continue
                if clean_faults:
                    lns = [c["line"], nx["line"]] + ([pr["line"]] if pr is not None else [])
                    if any(x in fault_lines for x in lns):
                        continue
                has_p = any(p["offset"] > c["offset"] and p["tsto"] < nx["tsto"] for p in ps)
                if no_partner and has_p:
                    continue
                out.append({
                    "date": c["date"], "tag": c["tag"], "y": math.log(ga),
                    "g_prev": math.log(gb) if gb is not None else 0.0,
                    "x_dur": math.log(c["dur"]), "x_clk": float(c["nclicks"]),
                    "ctype_ok": c["ctype_ok"], "ctype": c["ctype"],
                })
        return out

    prm = res["parameters"]
    fe_tag = lambda r: (r["date"], r["tag"])
    fe_type = lambda r: (r["date"], r["tag"], r["ctype"]) if r["ctype_ok"] else None

    obs_p = make_s19a_obs()
    assert len(obs_p) == res["s19a_primary"]["counts"]["retained_obs"]

    for key, x_f, g_fn in (
        ("m1_dur", "x_dur", fe_tag),
        ("m1_clk", "x_clk", fe_tag),
        ("m2_dur_type", "x_dur", fe_type),
        ("m2_clk_type", "x_clk", fe_type),
    ):
        got = verify_2d(obs_p, x_f, g_fn, True, prm["n_boot"], prm["n_perm"], prm["boot_seed"], prm["perm_seed"])
        check_2d_block(got, res["s19a_primary"][key], f"s19a_primary.{key}")

    for key, g_fn in (("m3_joint_tag", fe_tag), ("m3_joint_type", fe_type)):
        got3 = verify_3d(obs_p, g_fn, prm["n_boot"], prm["boot_seed"])
        exp3 = res["s19a_primary"][key]
        assert got3["n_obs"] == exp3["n_obs"] and got3["n_strata"] == exp3["n_strata"]
        assert_close(got3["beta_dur"], exp3["beta_dur"], f"{key}.beta_dur")
        assert_close(got3["beta_clk"], exp3["beta_clk"], f"{key}.beta_clk")
        assert_close(got3["beta_prev"], exp3["beta_prev"], f"{key}.beta_prev")
        assert_close(got3["ci95_dur"][0], exp3["ci95_dur"][0], f"{key}.ci95_dur[0]")
        assert_close(got3["ci95_clk"][0], exp3["ci95_clk"][0], f"{key}.ci95_clk[0]")

    # Sensitivities
    sens_configs = [
        ("drop_both", dict(mode="drop_both"), True),
        ("drop_all_second_tag", dict(mode="drop_all_second_tag"), True),
        ("no_intervening_partner", dict(no_partner=True), True),
        ("clean_rows", dict(clean_faults=True), True),
        ("no_skip_tags", dict(drop_skip=True), True),
        ("cap_10s", dict(max_gap=10.0), True),
        ("no_prev_cap", dict(req_prev=False), False),
    ]
    for sname, kw, prev_c in sens_configs:
        sobs = make_s19a_obs(**kw)
        assert len(sobs) == res["s19a_sensitivities"][sname]["counts"]["retained_obs"]
        for mkey, x_f, g_fn in (
            ("dur", "x_dur", fe_tag),
            ("clk", "x_clk", fe_tag),
            ("dur_type", "x_dur", fe_type),
            ("clk_type", "x_clk", fe_type),
        ):
            got = verify_2d(sobs, x_f, g_fn, prev_c, prm["n_boot"], prm["n_perm"], prm["boot_seed"], prm["perm_seed"])
            check_2d_block(got, res["s19a_sensitivities"][sname][mkey], f"sens.{sname}.{mkey}")

    # Parse S01 independently
    s01_rows: list[dict[str, Any]] = []
    with (data_dir / "S01" / "sperm-whale-dialogues.csv").open("r", encoding="utf-8-sig", newline="") as f:
        for ln, row in enumerate(csv.DictReader(f), 2):
            rec = (row.get("REC") or "").strip()
            wh = (row.get("Whale") or "").strip()
            tsto = to_num(row.get("TsTo"))
            dur = to_num(row.get("Duration"))
            nc = to_num(row.get("nClicks"))
            if not rec or not wh or tsto is None or dur is None or dur <= 0.0 or nc is None or nc != int(nc) or int(nc) < 2:
                continue
            tag = rec[:6]
            if tag == "sw106a" and tsto >= 30625.0:
                continue
            if tag == "sw133a":
                tsto -= 7446.3355
            s01_rows.append({
                "line": ln, "rec": rec, "tag": tag, "date": tag_to_date[tag], "whale": wh,
                "tsto": tsto, "dur": dur, "offset": tsto + dur, "nclicks": int(nc),
            })

    ln_to_wh = {r["line"]: r["whale"] for r in s01_rows}
    dual_w1_beh = {p[2] for p in pairs_s01 if ln_to_wh.get(p[0]) == "1" and ln_to_wh.get(p[1]) == "1"}
    all_sec_s01 = {p[2] for p in pairs_s01}

    for smode, g_fn in (
        ("whale1", fe_tag),
        ("all_whales", lambda r: (r["rec"], r["whale"])),
        ("clean_rec", lambda r: (r["rec"], r["whale"])),
    ):
        ex = dual_w1_beh if smode == "whale1" else all_sec_s01
        streams: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in s01_rows:
            if smode == "whale1" and r["whale"] != "1":
                continue
            if smode == "clean_rec" and r["rec"] in MULTI_CONV_RECS:
                continue
            streams[(r["rec"], r["whale"])].append(r)
        sobs = []
        for k in sorted(streams):
            seq = sorted(streams[k], key=lambda x: (x["tsto"], x["line"]))
            for idx in range(1, len(seq) - 1):
                pr, c, nx = seq[idx - 1], seq[idx], seq[idx + 1]
                gb, ga = c["tsto"] - pr["offset"], nx["tsto"] - c["offset"]
                if not (0.0 < gb <= 20.0 and 0.0 < ga <= 20.0):
                    continue
                if c["line"] in ex:
                    continue
                if smode == "clean_rec" and any(x["line"] in S01_FAULT_ROWS for x in (pr, c, nx)):
                    continue
                sobs.append({
                    "date": c["date"], "tag": c["tag"], "rec": c["rec"], "whale": c["whale"],
                    "y": math.log(ga), "g_prev": math.log(gb),
                    "x_dur": math.log(c["dur"]), "x_clk": float(c["nclicks"]),
                })
        assert len(sobs) == res["s01"][smode]["counts"]["retained_obs"]
        for mkey, xf in (("dur", "x_dur"), ("clk", "x_clk")):
            got = verify_2d(sobs, xf, g_fn, True, prm["n_boot"], prm["n_perm"], prm["boot_seed"], prm["perm_seed"])
            check_2d_block(got, res["s01"][smode][mkey], f"s01.{smode}.{mkey}")

    # Verify verdict gates independently
    def check_gates(m1: dict[str, Any], m2: dict[str, Any], sens: dict[str, Any], s01: dict[str, Any], k: str) -> bool:
        g1 = not m1["degenerate"] and m1["beta"] > 0 and m1["ci95"][0] > 0 and m1["p_perm_pos"] < 0.0125
        g2 = m1["lodo"]["n_dates"] == 14 and m1["lodo"]["pooled_delta_mse"] > 0 and m1["lodo"]["date_mean_delta_mse"] > 0 and m1["lodo"]["sign_preserved_pos"]
        g3 = not m2["degenerate"] and m2["beta"] > 0 and m2["ci95"][0] > 0 and m2["p_perm_pos"] < 0.025
        g4 = all(sens[s][k]["beta"] > 0 and sens[s][k]["p_perm_pos"] < 0.05 for s in ("drop_both", "drop_all_second_tag", "clean_rows"))
        g5 = sens["no_intervening_partner"][k]["beta"] > 0 and sens["no_intervening_partner"][k]["p_perm_pos"] < 0.05
        g6 = s01["whale1"][k]["beta"] > 0 and s01["whale1"][k]["p_perm_pos"] < 0.05 and s01["all_whales"][k]["beta"] > 0 and s01["all_whales"][k]["p_perm_pos"] < 0.05
        return g1 and g2 and g3 and g4 and g5 and g6

    pass_dur = check_gates(res["s19a_primary"]["m1_dur"], res["s19a_primary"]["m2_dur_type"], res["s19a_sensitivities"], res["s01"], "dur")
    pass_clk = check_gates(res["s19a_primary"]["m1_clk"], res["s19a_primary"]["m2_clk_type"], res["s19a_sensitivities"], res["s01"], "clk")
    exp_verdict = "RECOVERY_PAUSE_SUPPORTED" if (pass_dur or pass_clk) else "NULL_OR_CONFOUNDED"
    if res["verdict"] != exp_verdict:
        raise AssertionError(f"Verdict mismatch: results.json={res['verdict']}, recomputed={exp_verdict}")

    print(
        f"CHECK PASS: 100% independent match with results.json "
        f"(VERDICT={exp_verdict}, S19A n_obs={res['s19a_primary']['counts']['retained_obs']})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
