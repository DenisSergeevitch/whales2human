#!/usr/bin/env python3
"""Independent stdlib-only verifier for experiments/ipi-anatomical-invariance/results.json.

ZERO imports from score.py. Independently parses S19A and tools/coda-pairs.csv,
recomputes every funnel count, fixed-effects slope (via Frisch-Waugh-Lovell
residualization for Test 2), within-(Name, Date) ANOVA, permutation p-value,
date-cluster bootstrap 95% CI, LODO range, per-whale breakdown, sensitivity arm,
and pre-registered verdict.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

PINNED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TOL = 1e-11


def find_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def locate_s19a(data_arg: str | None, data_dir_arg: str | None) -> Path:
    tries: list[Path] = []
    if data_arg:
        tries.append(Path(data_arg))
    if data_dir_arg:
        p = Path(data_dir_arg)
        tries.extend([p / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv", p / "dswp-2014-2016-retagged-maor-2025.csv"])
    for env_key in ("WHALES_S19A_CSV",):
        v = os.environ.get(env_key)
        if v:
            tries.append(Path(v))
    env_d = os.environ.get("WHALES_DATA_DIR")
    if env_d:
        p = Path(env_d)
        tries.extend([p / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv", p / "dswp-2014-2016-retagged-maor-2025.csv"])
    root = find_repo_root()
    for base in (root.parent, root.parent.parent):
        tries.append(base / "whales2human-inputs" / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
    for cand in tries:
        if cand.is_file():
            return cand
    raise FileNotFoundError("S19A CSV not found; pass --data or --data-dir or set WHALES_S19A_CSV.")


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            buf = fh.read(65536)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def normalize_date(text: str) -> str:
    t = text.strip().replace("מרץ", "03").replace("מאי", "05")
    dd, mm, yyyy = t.split("-")
    return f"{int(yyyy):04d}-{int(mm):02d}-{int(dd):02d}"


def safe_float(s: str | None) -> float | None:
    if not s:
        return None
    s = s.strip()
    if not s:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def fwl_ols_single(strata_xy: list[tuple[list[float], list[float]]]) -> tuple[float | None, float | None]:
    dx_all: list[float] = []
    dy_all: list[float] = []
    for xs, ys in strata_xy:
        n = len(ys)
        if n < 2:
            continue
        mx = sum(xs) / n
        my = sum(ys) / n
        for x, y in zip(xs, ys):
            dx_all.append(x - mx)
            dy_all.append(y - my)
    sxx = sum(a * a for a in dx_all)
    syy = sum(b * b for b in dy_all)
    sxy = sum(a * b for a, b in zip(dx_all, dy_all))
    if sxx <= 0.0 or syy <= 0.0:
        return None, None
    return sxy / sxx, (sxy * sxy) / (sxx * syy)


def fwl_ols_two_step(
    strata_x1x2y: list[tuple[list[float], list[float], list[float]]]
) -> tuple[float | None, float | None, float | None, float | None]:
    """Independent Frisch-Waugh-Lovell residualization for beta_2 (x2 | x1, FE)."""
    d1: list[float] = []
    d2: list[float] = []
    dy: list[float] = []
    for x1s, x2s, ys in strata_x1x2y:
        n = len(ys)
        if n < 2:
            continue
        m1 = sum(x1s) / n
        m2 = sum(x2s) / n
        my = sum(ys) / n
        for a, b, c in zip(x1s, x2s, ys):
            d1.append(a - m1)
            d2.append(b - m2)
            dy.append(c - my)
    s11 = sum(a * a for a in d1)
    syy = sum(c * c for c in dy)
    if s11 <= 0.0 or syy <= 0.0:
        return None, None, None, None
    # Regress d2 on d1 and dy on d1
    g_21 = sum(a * b for a, b in zip(d1, d2)) / s11
    g_y1 = sum(a * c for a, c in zip(d1, dy)) / s11
    r2 = [b - g_21 * a for a, b in zip(d1, d2)]
    ry = [c - g_y1 * a for a, c in zip(d1, dy)]
    sr22 = sum(u * u for u in r2)
    sryy = sum(v * v for v in ry)
    if sr22 <= 1e-18:
        return None, None, None, None
    sr2y = sum(u * v for u, v in zip(r2, ry))
    beta2 = sr2y / sr22
    beta1 = g_y1 - beta2 * g_21
    resid_full = [v - beta2 * u for u, v in zip(r2, ry)]
    sse = sum(e * e for e in resid_full)
    r2_joint = max(0.0, min(1.0, 1.0 - sse / syy))
    partial_r2 = (sr2y * sr2y) / (sr22 * sryy) if sryy > 1e-18 else None
    return beta2, beta1, r2_joint, partial_r2


def anova_within_strata(
    strata_ty: list[tuple[list[str], list[float]]]
) -> tuple[float | None, float | None, float | None, int, int, int]:
    sst = 0.0
    sse = 0.0
    df0 = 0
    dft = 0
    dfr = 0
    for ts, ys in strata_ty:
        n = len(ys)
        if n < 3:
            continue
        groups: dict[str, list[float]] = defaultdict(list)
        for t, y in zip(ts, ys):
            groups[t].append(y)
        if len(groups) < 2:
            continue
        my = sum(ys) / n
        sst += sum((y - my) ** 2 for y in ys)
        for vals in groups.values():
            mg = sum(vals) / len(vals)
            sse += sum((y - mg) ** 2 for y in vals)
        df0 += n - 1
        dft += len(groups) - 1
        dfr += n - len(groups)
    if sst <= 0.0 or dft <= 0 or dfr <= 0 or df0 <= 0:
        return None, None, None, dft, dfr, df0
    ss_between = max(0.0, sst - sse)
    r2 = ss_between / sst
    r2_adj = 1.0 - (sse / dfr) / (sst / df0)
    f_val = (ss_between / dft) / (sse / dfr) if sse > 0.0 else float("inf")
    return r2, r2_adj, f_val, dft, dfr, df0


def interp_quantile(sorted_xs: list[float], q: float) -> float:
    m = len(sorted_xs)
    pos = q * (m - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_xs[lo]
    w = pos - lo
    return sorted_xs[lo] * (1.0 - w) + sorted_xs[hi] * w


def compare_recursive(label: str, expected: Any, observed: Any, diffs: list[float], errors: list[str]) -> None:
    if expected is None or observed is None:
        if expected is not observed:
            errors.append(f"{label}: expected {expected!r}, got {observed!r}")
        return
    if isinstance(expected, bool) or isinstance(observed, bool):
        if expected != observed:
            errors.append(f"{label}: expected {expected!r}, got {observed!r}")
        return
    if isinstance(expected, int) and isinstance(observed, int):
        if expected != observed:
            errors.append(f"{label}: expected {expected}, got {observed}")
        return
    if isinstance(expected, (int, float)) and isinstance(observed, (int, float)):
        d = abs(float(expected) - float(observed))
        diffs.append(d)
        if d > TOL:
            errors.append(f"{label}: expected {expected:.15g}, got {observed:.15g} (diff={d:.3e})")
        return
    if isinstance(expected, str) and isinstance(observed, str):
        if expected != observed:
            errors.append(f"{label}: expected {expected!r}, got {observed!r}")
        return
    if isinstance(expected, list) and isinstance(observed, list):
        if len(expected) != len(observed):
            errors.append(f"{label}: list length mismatch {len(expected)} vs {len(observed)}")
            return
        for idx, (e, o) in enumerate(zip(expected, observed)):
            compare_recursive(f"{label}[{idx}]", e, o, diffs, errors)
        return
    if isinstance(expected, dict) and isinstance(observed, dict):
        if set(expected.keys()) != set(observed.keys()):
            errors.append(f"{label}: key mismatch {sorted(expected.keys())} vs {sorted(observed.keys())}")
            return
        for k in expected:
            compare_recursive(f"{label}.{k}", expected[k], observed[k], diffs, errors)
        return
    errors.append(f"{label}: type mismatch {type(expected)} vs {type(observed)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Independent verifier for ipi-anatomical-invariance.")
    parser.add_argument("--data", type=str, default=None)
    parser.add_argument("--data-dir", type=str, default=None)
    parser.add_argument("--coda-pairs", type=str, default=None)
    parser.add_argument(
        "--results",
        type=str,
        default=str(Path(__file__).resolve().with_name("results.json")),
    )
    args = parser.parse_args()

    res_path = Path(args.results)
    recorded = json.loads(res_path.read_text(encoding="utf-8"))

    data_path = locate_s19a(args.data, args.data_dir)
    pairs_path = Path(args.coda_pairs) if args.coda_pairs else (find_repo_root() / "tools" / "coda-pairs.csv")

    sha = compute_sha256(data_path)
    if sha != PINNED_SHA256:
        sys.exit(f"CHECK_FAIL: SHA-256 mismatch {sha} != {PINNED_SHA256}")

    # Load coda-pairs.csv
    drop_cross: set[int] = set()
    s19a_pairs: list[tuple[int, int]] = []
    with pairs_path.open("r", encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["table"] != "S19A":
                continue
            a = int(row["line"])
            b = int(row["other_line"])
            ct = int(row["click_twice"]) if row["click_twice"].strip() else 0
            drop_cross.add(ct if ct else max(a, b))
            s19a_pairs.append((a, b))

    # Parse S19A
    all_rows: list[dict[str, Any]] = []
    line_focal: dict[int, int | None] = {}
    sentinels_raw = 0
    with data_path.open("r", encoding="utf-8-sig", newline="") as fh:
        for lno, r in enumerate(csv.DictReader(fh), start=2):
            f_str = (r.get("Focal") or "").strip()
            focal = 1 if f_str in ("1", "1.0") else (0 if f_str in ("0", "0.0") else None)
            line_focal[lno] = focal
            nc_f = safe_float(r.get("nClicks"))
            nc = int(nc_f) if nc_f is not None else 0
            dur = safe_float(r.get("Duration"))
            tsto = safe_float(r.get("TsTo"))
            icis = []
            for k in range(1, min(max(nc - 1, 0), 40) + 1):
                v = safe_float(r.get(f"ICI{k}"))
                icis.append(v if (v is not None and 0.005 <= v <= 5.0) else None)
            ipis = []
            row_sent = 0
            for k in range(1, min(max(nc, 0), 40) + 1):
                v = safe_float(r.get(f"IPI{k}"))
                if v is None:
                    continue
                if abs(v - 65535.0) < 1e-6:
                    row_sent += 1
                    sentinels_raw += 1
                    continue
                if 0.5 <= v <= 15.0:
                    ipis.append(v)
            ct_raw = (r.get("guy_coda_type") or "").strip()
            ctype = None if (not ct_raw or ct_raw.lower() in {"na", "nan", "none"}) else ct_raw
            ov = (r.get("overlap_pair") or "").strip().lower() not in {"", "[]", "nan", "none"}
            rov = (r.get("reverse_overlap_pair") or "").strip().lower() not in {"", "[]", "nan", "none"}
            all_rows.append({
                "line": lno,
                "tag": (r.get("Tag") or "").strip(),
                "date": normalize_date(r["Date"]),
                "name": (r.get("Name") or "").strip(),
                "focal": focal,
                "n_clicks": nc,
                "tsto": tsto,
                "duration": dur,
                "ln_dur": math.log(dur) if (dur is not None and dur > 0.0) else None,
                "coda_type": ctype,
                "is_overlap": ov,
                "is_any_overlap": ov or rov,
                "icis": icis,
                "n_valid_ipi": len(ipis),
                "n_sentinels": row_sent,
                "mean_ipi": (sum(ipis) / len(ipis)) if ipis else None,
                "median_ipi": statistics.median(ipis) if ipis else None,
            })

    dual_focal_lines: set[int] = set()
    n_dual_focal = 0
    for a, b in s19a_pairs:
        if line_focal.get(a) == 1 and line_focal.get(b) == 1:
            dual_focal_lines.add(a)
            dual_focal_lines.add(b)
            n_dual_focal += 1

    post_cross = [r for r in all_rows if r["line"] not in drop_cross]

    # Single-tag dedup
    tag_buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in post_cross:
        tag_buckets[r["tag"]].append(r)
    drop_single: set[int] = set()
    for tag, rows_t in tag_buckets.items():
        rows_t.sort(key=lambda x: (x["tsto"] if x["tsto"] is not None else float("inf"), x["line"]))
        seen: list[dict[str, Any]] = []
        for cur in rows_t:
            dup = False
            if cur["tsto"] is not None:
                for prev in reversed(seen):
                    if prev["tsto"] is None or cur["tsto"] - prev["tsto"] > 0.05:
                        break
                    if prev["n_clicks"] != cur["n_clicks"]:
                        continue
                    pairs_ici = [(u, v) for u, v in zip(prev["icis"], cur["icis"]) if u is not None and v is not None]
                    m_ici = len(pairs_ici) >= 2 and all(abs(u - v) <= 0.005 for u, v in pairs_ici)
                    m_dur = (
                        prev["duration"] is not None
                        and cur["duration"] is not None
                        and abs(prev["duration"] - cur["duration"]) <= 0.020
                    )
                    if m_ici or m_dur:
                        dup = True
                        break
            if dup:
                drop_single.add(cur["line"])
            else:
                seen.append(cur)

    dedup = [r for r in post_cross if r["line"] not in drop_single]
    for r in dedup:
        r["dual_focal"] = r["line"] in dual_focal_lines

    def build_arm(
        focal_val: int,
        named: bool,
        no_ov: bool = False,
        no_any_ov: bool = False,
        no_dual: bool = False,
        source_rows: list[dict[str, Any]] | None = None,
    ) -> tuple[list[dict[str, Any]], dict[str, int]]:
        src = dedup if source_rows is None else source_rows
        c = {
            "input_dedup": len(src),
            "focal_match": 0,
            "excluded_unid_or_empty_name": 0,
            "excluded_overlap": 0,
            "excluded_dual_focal": 0,
            "excluded_clicks_or_ipi": 0,
            "excluded_duration": 0,
            "excluded_singleton_stratum": 0,
            "eligible_codas": 0,
        }
        tmp = []
        for r in src:
            if r["focal"] != focal_val:
                continue
            c["focal_match"] += 1
            if named:
                if not r["name"] or r["name"].upper() == "UNID":
                    c["excluded_unid_or_empty_name"] += 1
                    continue
            else:
                if not r["tag"]:
                    c["excluded_unid_or_empty_name"] += 1
                    continue
            if no_any_ov and r["is_any_overlap"]:
                c["excluded_overlap"] += 1
                continue
            if no_ov and r["is_overlap"]:
                c["excluded_overlap"] += 1
                continue
            if no_dual and r["dual_focal"]:
                c["excluded_dual_focal"] += 1
                continue
            if r["n_clicks"] < 3 or r["n_valid_ipi"] < 3 or r["mean_ipi"] is None:
                c["excluded_clicks_or_ipi"] += 1
                continue
            if r["ln_dur"] is None:
                c["excluded_duration"] += 1
                continue
            st = (r["name"], r["date"]) if named else (r["tag"], r["date"])
            tmp.append({**r, "stratum": st})
        by_st: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in tmp:
            by_st[r["stratum"]].append(r)
        out = []
        for st in sorted(by_st):
            sr = sorted(by_st[st], key=lambda x: x["line"])
            if len(sr) < 2:
                c["excluded_singleton_stratum"] += len(sr)
                continue
            out.extend(sr)
        c["eligible_codas"] = len(out)
        return out, c

    def check_arm(
        rows: list[dict[str, Any]],
        outcome: str,
        *,
        lodo: bool = False,
        whales: bool = False,
        min_cell: int = 1,
    ) -> dict[str, Any]:
        by_st: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in rows:
            by_st[r["stratum"]].append(r)
        grouped = [(st, sorted(by_st[st], key=lambda x: x["line"])) for st in sorted(by_st)]
        s1 = [([float(r["n_clicks"]) for r in sr], [float(r[outcome]) for r in sr]) for _, sr in grouped]
        s2 = [
            ([float(r["n_clicks"]) for r in sr], [float(r["ln_dur"]) for r in sr], [float(r[outcome]) for r in sr])
            for _, sr in grouped
        ]

        # Type subset
        trows = [r for r in rows if r["coda_type"] is not None]
        if min_cell > 1:
            cc: dict[tuple[Any, str], int] = defaultdict(int)
            for r in trows:
                cc[(r["stratum"], r["coda_type"])] += 1
            trows = [r for r in trows if cc[(r["stratum"], r["coda_type"])] >= min_cell]
        by_st3: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for r in trows:
            by_st3[r["stratum"]].append(r)
        grouped3 = []
        trows_kept = []
        for st in sorted(by_st3):
            sr = sorted(by_st3[st], key=lambda x: x["line"])
            if len(sr) >= 3 and len({r["coda_type"] for r in sr}) >= 2:
                grouped3.append((st, sr))
                trows_kept.extend(sr)
        s3 = [([str(r["coda_type"]) for r in sr], [float(r[outcome]) for r in sr]) for _, sr in grouped3]

        b1, r2_1 = fwl_ols_single(s1)
        b2, b1_j, r2_j, pr2_2 = fwl_ols_two_step(s2)
        r2_3, r2_3_adj, f3, dft, dfr, df0 = anova_within_strata(s3)

        # Permutations
        rng1 = random.Random(202612281)
        ge1 = 0
        for _ in range(1999):
            ps = []
            for xs, ys in s1:
                yc = list(ys)
                rng1.shuffle(yc)
                ps.append((xs, yc))
            bp, _ = fwl_ols_single(ps)
            if bp is not None and b1 is not None and abs(bp) >= abs(b1) - 1e-15:
                ge1 += 1
        p1 = (1 + ge1) / 2000.0

        rng2 = random.Random(202612282)
        ge2 = 0
        for _ in range(1999):
            ps2 = []
            for x1s, x2s, ys in s2:
                yc = list(ys)
                rng2.shuffle(yc)
                ps2.append((x1s, x2s, yc))
            bp2, _, _, _ = fwl_ols_two_step(ps2)
            if bp2 is not None and b2 is not None and abs(bp2) >= abs(b2) - 1e-15:
                ge2 += 1
        p2 = (1 + ge2) / 2000.0

        rng3 = random.Random(202612283)
        ge3 = 0
        pr2_vals = []
        for _ in range(1999):
            ps3 = []
            for ts, ys in s3:
                yc = list(ys)
                rng3.shuffle(yc)
                ps3.append((ts, yc))
            rp, _, _, _, _, _ = anova_within_strata(ps3)
            if rp is not None and r2_3 is not None:
                pr2_vals.append(rp)
                if rp >= r2_3 - 1e-15:
                    ge3 += 1
        p3 = (1 + ge3) / 2000.0 if r2_3 is not None else None
        p3_null = sum(pr2_vals) / len(pr2_vals) if pr2_vals else None
        p3_exc = (r2_3 - p3_null) if (r2_3 is not None and p3_null is not None) else None

        # Bootstrap
        d12: dict[str, list[tuple[list[float], list[float], list[float]]]] = defaultdict(list)
        for (_, dt), sr in grouped:
            d12[dt].append(([float(r["n_clicks"]) for r in sr], [float(r["ln_dur"]) for r in sr], [float(r[outcome]) for r in sr]))
        d3: dict[str, list[tuple[list[str], list[float]]]] = defaultdict(list)
        for (_, dt), sr in grouped3:
            d3[dt].append(([str(r["coda_type"]) for r in sr], [float(r[outcome]) for r in sr]))
        dates = sorted(d12)
        rngb = random.Random(202612284)
        bb1, bb2, br2, br2a = [], [], [], []
        for _ in range(1999):
            pick = [dates[rngb.randrange(len(dates))] for _ in range(len(dates))]
            bt1 = [(a, c) for dt in pick for a, _, c in d12[dt]]
            bt2 = [(a, b, c) for dt in pick for a, b, c in d12[dt]]
            bt3 = [(t, c) for dt in pick for t, c in d3.get(dt, ())]
            v1, _ = fwl_ols_single(bt1)
            if v1 is not None:
                bb1.append(v1)
            v2, _, _, _ = fwl_ols_two_step(bt2)
            if v2 is not None:
                bb2.append(v2)
            v3, v3a, _, _, _, _ = anova_within_strata(bt3)
            if v3 is not None and v3a is not None:
                br2.append(v3)
                br2a.append(v3a)
        bb1.sort()
        bb2.sort()
        br2.sort()
        br2a.sort()

        ys_all = [float(r[outcome]) for r in rows]
        out: dict[str, Any] = {
            "outcome": outcome,
            "n_codas": len(rows),
            "n_strata": len(grouped),
            "n_dates": len(dates),
            "n_entities": len({st[0] for st, _ in grouped}),
            "ipi_mean_ms": sum(ys_all) / len(ys_all),
            "ipi_sd_ms": statistics.stdev(ys_all),
            "test1_nclicks": {
                "beta_ms_per_click": b1,
                "r2_within": r2_1,
                "p_perm_two_sided": p1,
                "boot_ci95": [interp_quantile(bb1, 0.025), interp_quantile(bb1, 0.975)],
                "boot_valid_draws": len(bb1),
            },
            "test2_lndur_given_nclicks": {
                "beta_ms_per_lndur": b2,
                "beta_ms_per_doubling": b2 * math.log(2.0) if b2 is not None else None,
                "beta_nclicks_joint": b1_j,
                "r2_joint_within": r2_j,
                "partial_r2_lndur": pr2_2,
                "p_perm_two_sided": p2,
                "boot_ci95": [interp_quantile(bb2, 0.025), interp_quantile(bb2, 0.975)],
                "boot_valid_draws": len(bb2),
            },
            "test3_coda_type": {
                "n_codas": len(trows_kept),
                "n_strata": len(grouped3),
                "n_dates": len(d3),
                "n_unique_types": len({r["coda_type"] for r in trows_kept}),
                "df_0": df0,
                "df_type": dft,
                "df_resid": dfr,
                "r2_type": r2_3,
                "r2_type_adj": r2_3_adj,
                "f_type": f3,
                "perm_null_mean_r2_type": p3_null,
                "excess_r2_type": p3_exc,
                "p_perm_one_sided": p3,
                "boot_ci95_r2_type": [interp_quantile(br2, 0.025), interp_quantile(br2, 0.975)],
                "boot_ci95_r2_type_adj": [interp_quantile(br2a, 0.025), interp_quantile(br2a, 0.975)],
                "boot_valid_draws": len(br2a),
            },
        }
        if lodo:
            lp = []
            for dd in dates:
                lb1, _ = fwl_ols_single([(a, c) for dt in dates if dt != dd for a, _, c in d12[dt]])
                lb2, _, _, _ = fwl_ols_two_step([(a, b, c) for dt in dates if dt != dd for a, b, c in d12[dt]])
                lr2, lr2a, lf3, _, _, _ = anova_within_strata([(t, c) for dt in d3 if dt != dd for t, c in d3[dt]])
                lp.append({
                    "dropped_date": dd,
                    "beta_nclicks": lb1,
                    "beta_lndur_given_nclicks": lb2,
                    "r2_type": lr2,
                    "r2_type_adj": lr2a,
                    "f_type": lf3,
                })
            out["lodo"] = {
                "per_date": lp,
                "beta_nclicks_min": min(x["beta_nclicks"] for x in lp),
                "beta_nclicks_max": max(x["beta_nclicks"] for x in lp),
                "beta_lndur_min": min(x["beta_lndur_given_nclicks"] for x in lp),
                "beta_lndur_max": max(x["beta_lndur_given_nclicks"] for x in lp),
                "r2_type_min": min(x["r2_type"] for x in lp),
                "r2_type_max": max(x["r2_type"] for x in lp),
                "r2_type_adj_min": min(x["r2_type_adj"] for x in lp),
                "r2_type_adj_max": max(x["r2_type_adj"] for x in lp),
            }
        if whales:
            bw: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for r in rows:
                bw[r["name"]].append(r)
            wl = []
            for nm in sorted(bw):
                wr = bw[nm]
                if len(wr) < 10:
                    continue
                ws: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
                for r in wr:
                    ws[r["stratum"]].append(r)
                wg = [(st, sorted(ws[st], key=lambda x: x["line"])) for st in sorted(ws)]
                wb1, _ = fwl_ols_single([([float(r["n_clicks"]) for r in sr], [float(r[outcome]) for r in sr]) for _, sr in wg])
                wb2, _, _, _ = fwl_ols_two_step([
                    ([float(r["n_clicks"]) for r in sr], [float(r["ln_dur"]) for r in sr], [float(r[outcome]) for r in sr])
                    for _, sr in wg
                ])
                wt = [r for r in wr if r["coda_type"] is not None]
                wts: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
                for r in wt:
                    wts[r["stratum"]].append(r)
                wtg = []
                wt_n = 0
                for st in sorted(wts):
                    sr = sorted(wts[st], key=lambda x: x["line"])
                    if len(sr) >= 3 and len({r["coda_type"] for r in sr}) >= 2:
                        wtg.append(([str(r["coda_type"]) for r in sr], [float(r[outcome]) for r in sr]))
                        wt_n += len(sr)
                wr2, wr2a, _, _, _, _ = anova_within_strata(wtg)
                wy = [float(r[outcome]) for r in wr]
                wl.append({
                    "name": nm,
                    "n_codas": len(wr),
                    "n_dates": len({r["date"] for r in wr}),
                    "ipi_mean_ms": sum(wy) / len(wy),
                    "ipi_sd_ms": statistics.stdev(wy),
                    "beta_nclicks": wb1,
                    "beta_lndur_given_nclicks": wb2,
                    "r2_type": wr2,
                    "r2_type_adj": wr2a,
                    "n_type_codas": wt_n,
                })
            out["per_whale"] = wl
        return out

    p_rows, p_fun = build_arm(1, True)
    s2_rows, s2_fun = build_arm(1, True, no_ov=True)
    s2s_rows, s2s_fun = build_arm(1, True, no_any_ov=True)
    s3_rows, s3_fun = build_arm(0, False)
    s4_rows, s4_fun = build_arm(1, True, no_dual=True)

    recomp_funnel = {
        "global": {
            "sha256": sha,
            "raw_rows": len(all_rows),
            "cross_tag_pairs_in_list": len(s19a_pairs),
            "dropped_cross_tag_coda_pairs": len(all_rows) - len(post_cross),
            "dropped_single_tag_duplicates": len(drop_single),
            "after_dedup_rows": len(dedup),
            "dual_focal_pairs_in_list": n_dual_focal,
            "sentinels_65535_stripped_raw": sentinels_raw,
            "sentinels_65535_stripped_dedup": sum(r["n_sentinels"] for r in dedup),
        },
        "primary_focal1": p_fun,
        "s2_non_overlap": s2_fun,
        "s2_strict_non_overlap": s2s_fun,
        "s3_focal0": s3_fun,
        "s4_drop_dual_focal": s4_fun,
    }

    recomp_primary = check_arm(p_rows, "mean_ipi", lodo=True, whales=True)
    recomp_s1 = check_arm(p_rows, "median_ipi", lodo=True, whales=False)
    recomp_s2 = check_arm(s2_rows, "mean_ipi")
    recomp_s2s = check_arm(s2s_rows, "mean_ipi")
    recomp_s3 = check_arm(s3_rows, "mean_ipi")
    recomp_s4 = check_arm(s4_rows, "mean_ipi")
    recomp_s5 = check_arm(p_rows, "mean_ipi", min_cell=3)["test3_coda_type"]

    # Independent verdict evaluation
    def eval_verdict_indep(
        prim: dict[str, Any], s1_arm: dict[str, Any], s2_arm: dict[str, Any]
    ) -> dict[str, Any]:
        def excl0(lo: float, hi: float) -> bool:
            return (lo > 0 and hi > 0) or (lo < 0 and hi < 0)

        def surv(obs: float, alt: float) -> bool:
            return (obs * alt > 0) and (abs(alt) >= 0.5 * abs(obs))

        t1 = prim["test1_nclicks"]
        t2 = prim["test2_lndur_given_nclicks"]
        t3 = prim["test3_coda_type"]
        ld = prim["lodo"]

        t1_d = t1["p_perm_two_sided"] < 0.01 and excl0(*t1["boot_ci95"]) and excl0(ld["beta_nclicks_min"], ld["beta_nclicks_max"]) and abs(t1["beta_ms_per_click"]) >= 0.005
        t2_d = t2["p_perm_two_sided"] < 0.01 and excl0(*t2["boot_ci95"]) and excl0(ld["beta_lndur_min"], ld["beta_lndur_max"]) and abs(t2["beta_ms_per_lndur"]) >= 0.020
        t3_d = t3["p_perm_one_sided"] < 0.01 and t3["r2_type_adj"] >= 0.020 and t3["boot_ci95_r2_type_adj"][0] > 0.0 and ld["r2_type_adj_min"] > 0.0

        t1_b = (not t1_d) and t1["p_perm_two_sided"] < 0.05 and excl0(*t1["boot_ci95"])
        t2_b = (not t2_d) and t2["p_perm_two_sided"] < 0.05 and excl0(*t2["boot_ci95"])
        t3_b = (not t3_d) and t3["p_perm_one_sided"] < 0.05 and t3["boot_ci95_r2_type_adj"][0] > 0.0

        t1_s1 = s1_arm["test1_nclicks"]["p_perm_two_sided"] < 0.01 and surv(t1["beta_ms_per_click"], s1_arm["test1_nclicks"]["beta_ms_per_click"])
        t1_s2 = s2_arm["test1_nclicks"]["p_perm_two_sided"] < 0.01 and surv(t1["beta_ms_per_click"], s2_arm["test1_nclicks"]["beta_ms_per_click"])
        t2_s1 = s1_arm["test2_lndur_given_nclicks"]["p_perm_two_sided"] < 0.01 and surv(t2["beta_ms_per_lndur"], s1_arm["test2_lndur_given_nclicks"]["beta_ms_per_lndur"])
        t2_s2 = s2_arm["test2_lndur_given_nclicks"]["p_perm_two_sided"] < 0.01 and surv(t2["beta_ms_per_lndur"], s2_arm["test2_lndur_given_nclicks"]["beta_ms_per_lndur"])
        t3_s1 = s1_arm["test3_coda_type"]["p_perm_one_sided"] < 0.01 and surv(t3["r2_type_adj"], s1_arm["test3_coda_type"]["r2_type_adj"])
        t3_s2 = s2_arm["test3_coda_type"]["p_perm_one_sided"] < 0.01 and surv(t3["r2_type_adj"], s2_arm["test3_coda_type"]["r2_type_adj"])

        any_sb = (t1_d and t1_s1 and t1_s2) or (t2_d and t2_s1 and t2_s2) or (t3_d and t3_s1 and t3_s2)
        if any_sb:
            verdict, dest = "COVARIES_WITH_STRUCTURE", "theories/current/ipi-anatomical-invariance.md"
        elif t1_d or t2_d or t3_d or t1_b or t2_b or t3_b:
            verdict, dest = "MIXED_OR_OVERLAP_ARTIFACT", "theories/current/ipi-anatomical-invariance.md"
        else:
            verdict, dest = "INVARIANT_WITHIN_WHALE", "theories/failed/ipi-anatomical-invariance.md"

        return {
            "verdict": verdict,
            "destination": dest,
            "per_test": {
                "test1_nclicks": {"detected": t1_d, "borderline": t1_b, "survives_s1_median": t1_s1, "survives_s2_non_overlap": t1_s2, "survives_both": t1_d and t1_s1 and t1_s2},
                "test2_lndur_given_nclicks": {"detected": t2_d, "borderline": t2_b, "survives_s1_median": t2_s1, "survives_s2_non_overlap": t2_s2, "survives_both": t2_d and t2_s1 and t2_s2},
                "test3_coda_type": {"detected": t3_d, "borderline": t3_b, "survives_s1_median": t3_s1, "survives_s2_non_overlap": t3_s2, "survives_both": t3_d and t3_s1 and t3_s2},
            },
        }

    recomp_decision = eval_verdict_indep(recomp_primary, recomp_s1, recomp_s2)
    verdict = recomp_decision["verdict"]

    # Independent post-hoc attachment-cutoff sensitivity (tools/s06.py:31 END)
    s06_path = find_repo_root() / "tools" / "s06.py"
    spec_s06 = importlib.util.spec_from_file_location("_s06_check", s06_path)
    if spec_s06 is None or spec_s06.loader is None:
        sys.exit(f"CHECK_FAIL: could not load {s06_path}")
    mod_s06 = importlib.util.module_from_spec(spec_s06)
    spec_s06.loader.exec_module(mod_s06)
    s06_end = {str(k): float(v) for k, v in mod_s06.END.items()}

    att_dedup: list[dict[str, Any]] = []
    att_trig: dict[str, dict[str, Any]] = {}
    for r in dedup:
        tag = r["tag"]
        s06_k = f"sw{r['date'][2:4]}_{tag[2:]}" if (tag.startswith("sw") and "_" not in tag) else tag
        cut = s06_end.get(s06_k)
        if cut is not None and r["tsto"] is not None and r["tsto"] >= cut:
            ent = att_trig.setdefault(
                s06_k,
                {
                    "s19a_tag": tag,
                    "cutoff_s": cut,
                    "excluded_dedup_total": 0,
                    "excluded_focal1": 0,
                    "excluded_focal0": 0,
                    "excluded_focal1_lines": [],
                },
            )
            ent["excluded_dedup_total"] += 1
            if r["focal"] == 1:
                ent["excluded_focal1"] += 1
                ent["excluded_focal1_lines"].append(r["line"])
            elif r["focal"] == 0:
                ent["excluded_focal0"] += 1
            continue
        att_dedup.append(r)
    for ent in att_trig.values():
        ent["excluded_focal1_lines"].sort()
    att_trig_sorted = {k: att_trig[k] for k in sorted(att_trig)}

    ap_rows, ap_fun = build_arm(1, True, source_rows=att_dedup)
    as2_rows, as2_fun = build_arm(1, True, no_ov=True, source_rows=att_dedup)
    as2s_rows, as2s_fun = build_arm(1, True, no_any_ov=True, source_rows=att_dedup)
    as3_rows, as3_fun = build_arm(0, False, source_rows=att_dedup)
    as4_rows, as4_fun = build_arm(1, True, no_dual=True, source_rows=att_dedup)

    recomp_att_primary = check_arm(ap_rows, "mean_ipi", lodo=True, whales=True)
    recomp_att_s1 = check_arm(ap_rows, "median_ipi", lodo=True, whales=False)
    recomp_att_s2 = check_arm(as2_rows, "mean_ipi")
    recomp_att_s2s = check_arm(as2s_rows, "mean_ipi")
    recomp_att_s3 = check_arm(as3_rows, "mean_ipi")
    recomp_att_s4 = check_arm(as4_rows, "mean_ipi")
    recomp_att_s5 = check_arm(ap_rows, "mean_ipi", min_cell=3)["test3_coda_type"]
    recomp_att_decision = eval_verdict_indep(recomp_att_primary, recomp_att_s1, recomp_att_s2)

    diffs: list[float] = []
    errors: list[str] = []
    compare_recursive("funnel", recomp_funnel, recorded["funnel"], diffs, errors)
    compare_recursive("primary_focal1_mean_ipi", recomp_primary, recorded["primary_focal1_mean_ipi"], diffs, errors)
    compare_recursive(
        "sensitivities",
        {
            "s1_focal1_median_ipi": recomp_s1,
            "s2_focal1_non_overlap": recomp_s2,
            "s2_focal1_strict_non_overlap": recomp_s2s,
            "s3_focal0_mean_ipi": recomp_s3,
            "s4_focal1_drop_dual_focal": recomp_s4,
            "s5_focal1_type_min_cell_3": recomp_s5,
        },
        recorded["sensitivities"],
        diffs,
        errors,
    )
    compare_recursive("decision", recomp_decision, recorded["decision"], diffs, errors)

    rec_att = recorded.get("post_hoc_attachment_screen")
    if not isinstance(rec_att, dict):
        errors.append("post_hoc_attachment_screen: missing from results.json")
    else:
        compare_recursive("post_hoc_attachment_screen.cutoff_source", "tools/s06.py:31", rec_att.get("cutoff_source"), diffs, errors)
        compare_recursive("post_hoc_attachment_screen.excluded_dedup_rows_total", len(dedup) - len(att_dedup), rec_att.get("excluded_dedup_rows_total"), diffs, errors)
        compare_recursive("post_hoc_attachment_screen.cutoffs_triggered", att_trig_sorted, rec_att.get("cutoffs_triggered"), diffs, errors)
        compare_recursive(
            "post_hoc_attachment_screen.funnel",
            {
                "primary_focal1": ap_fun,
                "s2_non_overlap": as2_fun,
                "s2_strict_non_overlap": as2s_fun,
                "s3_focal0": as3_fun,
                "s4_drop_dual_focal": as4_fun,
            },
            rec_att.get("funnel"),
            diffs,
            errors,
        )
        compare_recursive("post_hoc_attachment_screen.primary_focal1_mean_ipi", recomp_att_primary, rec_att.get("primary_focal1_mean_ipi"), diffs, errors)
        compare_recursive(
            "post_hoc_attachment_screen.sensitivities",
            {
                "s1_focal1_median_ipi": recomp_att_s1,
                "s2_focal1_non_overlap": recomp_att_s2,
                "s2_focal1_strict_non_overlap": recomp_att_s2s,
                "s3_focal0_mean_ipi": recomp_att_s3,
                "s4_focal1_drop_dual_focal": recomp_att_s4,
                "s5_focal1_type_min_cell_3": recomp_att_s5,
            },
            rec_att.get("sensitivities"),
            diffs,
            errors,
        )
        compare_recursive("post_hoc_attachment_screen.decision", recomp_att_decision, rec_att.get("decision"), diffs, errors)

    if errors:
        print(f"CHECK_FAIL ({len(errors)} mismatches):")
        for e in errors[:20]:
            print("  -", e)
        sys.exit(1)

    max_diff = max(diffs) if diffs else 0.0
    print(
        f"CHECK_PASS verified_floats={len(diffs)} max_diff={max_diff:.3e} "
        f"verdict={verdict} attachment_screen_verdict={recomp_att_decision['verdict']}"
    )


if __name__ == "__main__":
    main()
