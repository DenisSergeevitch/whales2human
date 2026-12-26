#!/usr/bin/env python3
"""Score sympatric vs. allopatric acoustic character displacement across Pacific clans (S02).

Standard-library only. Implements the frozen pre-registered plan in
experiments/pacific-character-displacement/plan.md (commit 512fea232).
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
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

S02_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
PLAN_COMMIT_SHA = "512fea23267512adaf9c43e700f6aa3b060671d1"

BAD_TOKENS = {"", "#N/A", "NA", "UNK"}
NCLICKS_SET = {4, 5, 6, 7, 8}
MIN_YEAR = 1900
MAX_YEAR = 2100
MIN_ICI = 0.02
MAX_ICI = 3.0
MIN_CELL_CODAS = 5
MIN_SHARED_CLANS = 2
MIN_SHARED_CLAN_CODAS = 5
MAX_SHARED_CLAN_SHARE = 0.80
MIN_SHARED_CELL_CODAS = 3
YEAR_MATCH_TOL = 5.0
PERM_B = 999
BOOT_B = 999
SEED = 20261226


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_bad_token(val: str) -> bool:
    return val.strip().upper() in BAD_TOKENS


def is_valid_coda_type(val: str) -> bool:
    s = val.strip()
    if not s or s.upper() in BAD_TOKENS:
        return False
    if s.upper().endswith("-NOISE"):
        return False
    return True


def parse_iso_date(raw: str) -> str | None:
    s = raw.strip()
    if len(s) != 10:
        return None
    try:
        d = datetime.date.fromisoformat(s)
    except ValueError:
        return None
    return d.isoformat()


def load_s02(path: Path) -> tuple[list[dict], dict]:
    counts = {
        "total_rows": 0,
        "dropped_missing_clan_loc_grpvar": 0,
        "dropped_nclicks_out_of_range": 0,
        "dropped_invalid_year_or_date": 0,
        "dropped_invalid_ici": 0,
        "dropped_exact_duplicate": 0,
        "eligible_codas": 0,
    }
    rows: list[dict] = []
    seen: set[tuple] = set()
    grpvar_meta: dict[str, tuple[str, str]] = {}

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for rec in reader:
            counts["total_rows"] += 1
            clan = rec["clan_name"].strip()
            loc = rec["loc"].strip()
            grpvar = rec["grpvar"].strip()
            if is_bad_token(clan) or is_bad_token(loc) or is_bad_token(grpvar):
                counts["dropped_missing_clan_loc_grpvar"] += 1
                continue

            nc_raw = rec["nclicks"].strip()
            try:
                nclicks = int(nc_raw)
            except ValueError:
                counts["dropped_nclicks_out_of_range"] += 1
                continue
            if nclicks not in NCLICKS_SET:
                counts["dropped_nclicks_out_of_range"] += 1
                continue

            yr_raw = rec["year"].strip()
            iso_date = parse_iso_date(rec["date"])
            try:
                year = int(yr_raw)
            except ValueError:
                year = -1
            if iso_date is None or not (MIN_YEAR <= year <= MAX_YEAR):
                counts["dropped_invalid_year_or_date"] += 1
                continue

            m = nclicks - 1
            icis: list[float] = []
            valid_ici = True
            for j in range(1, m + 1):
                raw_g = rec.get(f"ICI{j}", "").strip()
                try:
                    g = float(raw_g)
                except ValueError:
                    valid_ici = False
                    break
                if not math.isfinite(g) or not (MIN_ICI < g <= MAX_ICI):
                    valid_ici = False
                    break
                icis.append(g)

            if valid_ici:
                for j in range(m + 1, 31):
                    raw_t = rec.get(f"ICI{j}", "").strip()
                    if raw_t == "":
                        continue
                    try:
                        t = float(raw_t)
                    except ValueError:
                        valid_ici = False
                        break
                    if not math.isfinite(t) or t != 0.0:
                        valid_ici = False
                        break

            if not valid_ici:
                counts["dropped_invalid_ici"] += 1
                continue

            coda_type = rec["coda_type"].strip()
            dedup_key = (
                iso_date,
                grpvar,
                clan,
                loc,
                coda_type,
                nclicks,
                tuple(round(g, 6) for g in icis),
            )
            if dedup_key in seen:
                counts["dropped_exact_duplicate"] += 1
                continue
            seen.add(dedup_key)

            if grpvar in grpvar_meta:
                if grpvar_meta[grpvar] != (clan, loc):
                    raise ValueError(
                        f"grpvar {grpvar} has inconsistent (clan, loc): "
                        f"{grpvar_meta[grpvar]} vs {(clan, loc)}"
                    )
            else:
                grpvar_meta[grpvar] = (clan, loc)

            total_dur = sum(icis)
            tempo = sum(math.log(g) for g in icis) / m
            rel_vec = tuple(g / total_dur for g in icis)

            rows.append(
                {
                    "clan": clan,
                    "loc": loc,
                    "grpvar": grpvar,
                    "year": year,
                    "date": iso_date,
                    "nclicks": nclicks,
                    "coda_type": coda_type,
                    "tempo": tempo,
                    "rel_vec": rel_vec,
                }
            )

    counts["eligible_codas"] = len(rows)
    counts["unique_clans"] = len({r["clan"] for r in rows})
    counts["unique_locs"] = len({r["loc"] for r in rows})
    counts["unique_grpvars"] = len({r["grpvar"] for r in rows})
    counts["unique_dates"] = len({r["date"] for r in rows})
    return rows, counts


def build_grpvar_info(rows: list[dict]) -> dict[str, dict]:
    by_g: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_g[r["grpvar"]].append(r)
    info: dict[str, dict] = {}
    for g, items in by_g.items():
        info[g] = {
            "clan": items[0]["clan"],
            "loc": items[0]["loc"],
            "year": sum(x["year"] for x in items) / len(items),
            "n_codas": len(items),
        }
    return info


def build_cells(
    rows: list[dict], class_key: str, min_codas: int
) -> dict[tuple[str, object], dict]:
    grouped: dict[tuple[str, object], list[dict]] = defaultdict(list)
    for r in rows:
        grouped[(r["grpvar"], r[class_key])].append(r)

    cells: dict[tuple[str, object], dict] = {}
    for (g, cls), items in grouped.items():
        if len(items) < min_codas:
            continue
        m = len(items[0]["rel_vec"])
        mean_tempo = sum(x["tempo"] for x in items) / len(items)
        mean_rel = tuple(
            sum(x["rel_vec"][j] for x in items) / len(items) for j in range(m)
        )
        cells[(g, cls)] = {
            "grpvar": g,
            "class": cls,
            "clan": items[0]["clan"],
            "loc": items[0]["loc"],
            "n_codas": len(items),
            "tempo": mean_tempo,
            "rel_vec": mean_rel,
        }
    return cells


def l2_dist(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def build_strata_pairs(
    cells: dict[tuple[str, object], dict], grpvar_info: dict[str, dict]
) -> dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]]:
    """Return dict[(clan_a, clan_b, cls)] -> list of (g1, g2, d_tempo, d_rhythm, d_year)."""
    by_cls: dict[object, list[dict]] = defaultdict(list)
    for cell in cells.values():
        by_cls[cell["class"]].append(cell)

    strata: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]] = defaultdict(list)
    for cls, clist in by_cls.items():
        clist.sort(key=lambda c: c["grpvar"])
        n = len(clist)
        for i in range(n):
            c1 = clist[i]
            g1 = c1["grpvar"]
            cl1 = c1["clan"]
            y1 = grpvar_info[g1]["year"]
            for j in range(i + 1, n):
                c2 = clist[j]
                cl2 = c2["clan"]
                if cl1 == cl2:
                    continue
                g2 = c2["grpvar"]
                y2 = grpvar_info[g2]["year"]
                a, b = (cl1, cl2) if cl1 < cl2 else (cl2, cl1)
                dt = abs(c1["tempo"] - c2["tempo"])
                dr = l2_dist(c1["rel_vec"], c2["rel_vec"])
                dy = abs(y1 - y2)
                pair_g1, pair_g2 = (g1, g2) if g1 < g2 else (g2, g1)
                strata[(a, b, cls)].append((pair_g1, pair_g2, dt, dr, dy))

    for k in strata:
        strata[k].sort(key=lambda x: (x[0], x[1]))
    return dict(strata)


def evaluate_strata(
    strata: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]],
    loc_map: dict[str, str],
) -> tuple[float | None, float | None, list[dict]]:
    per_stratum: list[dict] = []
    for key in sorted(strata.keys()):
        pairs = strata[key]
        sym_t: list[float] = []
        sym_r: list[float] = []
        sym_y: list[float] = []
        allo_t: list[float] = []
        allo_r: list[float] = []
        allo_y: list[float] = []
        for g1, g2, dt, dr, dy in pairs:
            if loc_map[g1] == loc_map[g2]:
                sym_t.append(dt)
                sym_r.append(dr)
                sym_y.append(dy)
            else:
                allo_t.append(dt)
                allo_r.append(dr)
                allo_y.append(dy)
        if not sym_t or not allo_t:
            continue
        m_sym_t = sum(sym_t) / len(sym_t)
        m_allo_t = sum(allo_t) / len(allo_t)
        m_sym_r = sum(sym_r) / len(sym_r)
        m_allo_r = sum(allo_r) / len(allo_r)
        per_stratum.append(
            {
                "clan_a": key[0],
                "clan_b": key[1],
                "class": key[2],
                "n_sym": len(sym_t),
                "n_allo": len(allo_t),
                "mean_sym_tempo": m_sym_t,
                "mean_allo_tempo": m_allo_t,
                "delta_tempo": m_sym_t - m_allo_t,
                "mean_sym_rhythm": m_sym_r,
                "mean_allo_rhythm": m_allo_r,
                "delta_rhythm": m_sym_r - m_allo_r,
                "mean_sym_dyear": sum(sym_y) / len(sym_y),
                "mean_allo_dyear": sum(allo_y) / len(allo_y),
            }
        )
    if not per_stratum:
        return None, None, []
    dt_mean = sum(s["delta_tempo"] for s in per_stratum) / len(per_stratum)
    dr_mean = sum(s["delta_rhythm"] for s in per_stratum) / len(per_stratum)
    return dt_mean, dr_mean, per_stratum


def evaluate_strata_fast(
    strata_list: list[list[tuple[str, str, float, float, float]]],
    loc_map: dict[str, str],
) -> tuple[float | None, float | None]:
    sum_dt = 0.0
    sum_dr = 0.0
    n_qual = 0
    for pairs in strata_list:
        st = 0.0
        sr = 0.0
        ns = 0
        at = 0.0
        ar = 0.0
        na = 0
        for g1, g2, dt, dr, _ in pairs:
            if loc_map[g1] == loc_map[g2]:
                st += dt
                sr += dr
                ns += 1
            else:
                at += dt
                ar += dr
                na += 1
        if ns and na:
            sum_dt += (st / ns) - (at / na)
            sum_dr += (sr / ns) - (ar / na)
            n_qual += 1
    if n_qual == 0:
        return None, None
    return sum_dt / n_qual, sum_dr / n_qual


def evaluate_year_matched(
    strata: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]],
    loc_map: dict[str, str],
    tol: float = YEAR_MATCH_TOL,
) -> tuple[float | None, float | None, dict]:
    per_stratum: list[dict] = []
    total_sym_pairs = 0
    matched_sym_pairs = 0
    sum_abs_yr_diff = 0.0
    for key in sorted(strata.keys()):
        pairs = strata[key]
        sym_pairs = []
        allo_pairs = []
        for p in pairs:
            if loc_map[p[0]] == loc_map[p[1]]:
                sym_pairs.append(p)
            else:
                allo_pairs.append(p)
        if not sym_pairs or not allo_pairs:
            continue
        total_sym_pairs += len(sym_pairs)
        diffs_t: list[float] = []
        diffs_r: list[float] = []
        for g1, g2, dt_s, dr_s, dy_s in sym_pairs:
            best = None
            best_gap = float("inf")
            for a1, a2, dt_a, dr_a, dy_a in allo_pairs:
                gap = abs(dy_s - dy_a)
                if gap <= tol:
                    if gap < best_gap:
                        best_gap = gap
                        best = (dt_a, dr_a)
            if best is not None:
                matched_sym_pairs += 1
                sum_abs_yr_diff += best_gap
                diffs_t.append(dt_s - best[0])
                diffs_r.append(dr_s - best[1])
        if diffs_t:
            per_stratum.append(
                {
                    "clan_a": key[0],
                    "clan_b": key[1],
                    "class": key[2],
                    "n_matched": len(diffs_t),
                    "delta_tempo": sum(diffs_t) / len(diffs_t),
                    "delta_rhythm": sum(diffs_r) / len(diffs_r),
                }
            )
    if not per_stratum:
        return None, None, {
            "n_strata": 0,
            "total_sym_pairs": total_sym_pairs,
            "matched_sym_pairs": matched_sym_pairs,
            "mean_match_year_gap": None,
        }
    dt_mean = sum(s["delta_tempo"] for s in per_stratum) / len(per_stratum)
    dr_mean = sum(s["delta_rhythm"] for s in per_stratum) / len(per_stratum)
    return dt_mean, dr_mean, {
        "n_strata": len(per_stratum),
        "total_sym_pairs": total_sym_pairs,
        "matched_sym_pairs": matched_sym_pairs,
        "mean_match_year_gap": sum_abs_yr_diff / matched_sym_pairs if matched_sym_pairs else None,
        "frac_strata_pos_tempo": sum(1 for s in per_stratum if s["delta_tempo"] > 0) / len(per_stratum),
        "frac_strata_pos_rhythm": sum(1 for s in per_stratum if s["delta_rhythm"] > 0) / len(per_stratum),
    }


def evaluate_year_matched_fast(
    strata_list: list[list[tuple[str, str, float, float, float]]],
    loc_map: dict[str, str],
    tol: float = YEAR_MATCH_TOL,
) -> tuple[float | None, float | None]:
    sum_dt = 0.0
    sum_dr = 0.0
    n_qual = 0
    for pairs in strata_list:
        sym_pairs = []
        allo_pairs = []
        for p in pairs:
            if loc_map[p[0]] == loc_map[p[1]]:
                sym_pairs.append(p)
            else:
                allo_pairs.append(p)
        if not sym_pairs or not allo_pairs:
            continue
        st = 0.0
        sr = 0.0
        nm = 0
        for _, _, dt_s, dr_s, dy_s in sym_pairs:
            best_dt = 0.0
            best_dr = 0.0
            best_gap = tol + 1.0
            for _, _, dt_a, dr_a, dy_a in allo_pairs:
                gap = abs(dy_s - dy_a)
                if gap <= tol and gap < best_gap:
                    best_gap = gap
                    best_dt = dt_a
                    best_dr = dr_a
            if best_gap <= tol:
                st += dt_s - best_dt
                sr += dr_s - best_dr
                nm += 1
        if nm:
            sum_dt += st / nm
            sum_dr += sr / nm
            n_qual += 1
    if n_qual == 0:
        return None, None
    return sum_dt / n_qual, sum_dr / n_qual


def run_permutation_test(
    strata: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]],
    active_grpvars: set[str],
    grpvar_info: dict[str, dict],
    obs_dt: float,
    obs_dr: float,
    year_matched: bool = False,
    n_draws: int = PERM_B,
    seed: int = SEED,
) -> dict:
    rng = random.Random(seed)
    clan_to_gs: dict[str, list[str]] = defaultdict(list)
    for g in sorted(active_grpvars):
        clan_to_gs[grpvar_info[g]["clan"]].append(g)
    clans_sorted = sorted(clan_to_gs.keys())
    clan_orig_locs = {
        c: [grpvar_info[g]["loc"] for g in clan_to_gs[c]] for c in clans_sorted
    }
    strata_list = [strata[k] for k in sorted(strata.keys())]

    null_dt: list[float] = []
    null_dr: list[float] = []
    ge_dt = 0
    ge_dr = 0
    eval_fn = evaluate_year_matched_fast if year_matched else evaluate_strata_fast

    for _ in range(n_draws):
        perm_loc: dict[str, str] = {}
        for c in clans_sorted:
            locs = list(clan_orig_locs[c])
            rng.shuffle(locs)
            for g, l in zip(clan_to_gs[c], locs):
                perm_loc[g] = l
        dt, dr = eval_fn(strata_list, perm_loc)
        if dt is not None:
            null_dt.append(dt)
            if abs(dt) >= abs(obs_dt) - 1e-15:
                ge_dt += 1
        if dr is not None:
            null_dr.append(dr)
            if abs(dr) >= abs(obs_dr) - 1e-15:
                ge_dr += 1

    def summarize(vals: list[float], obs: float, ge: int) -> dict:
        if not vals:
            return {"n_valid_draws": 0, "p_two_sided": None}
        svals = sorted(vals)
        mean_v = sum(svals) / len(svals)
        sd_v = statistics.stdev(svals) if len(svals) > 1 else 0.0
        lo = svals[int(0.025 * (len(svals) - 1))]
        hi = svals[int(0.975 * (len(svals) - 1))]
        z = (obs - mean_v) / sd_v if sd_v > 0 else 0.0
        return {
            "n_valid_draws": len(svals),
            "p_two_sided": (1 + ge) / (len(svals) + 1),
            "null_mean": mean_v,
            "null_sd": sd_v,
            "null_ci95": [lo, hi],
            "z_score": z,
        }

    return {
        "n_draws": n_draws,
        "seed": seed,
        "tempo": summarize(null_dt, obs_dt, ge_dt),
        "rhythm": summarize(null_dr, obs_dr, ge_dr),
    }


def run_bootstrap_ci(
    cells: dict[tuple[str, object], dict],
    active_grpvars: set[str],
    grpvar_info: dict[str, dict],
    n_draws: int = BOOT_B,
    seed: int = SEED,
) -> dict:
    """(clan, loc)-stratified grpvar bootstrap for 95% percentile CIs."""
    rng = random.Random(seed)
    by_cl_loc: dict[tuple[str, str], list[str]] = defaultdict(list)
    for g in sorted(active_grpvars):
        info = grpvar_info[g]
        by_cl_loc[(info["clan"], info["loc"])].append(g)
    cl_loc_keys = sorted(by_cl_loc.keys())

    # Index cells by grpvar for fast lookup
    g_cells: dict[str, list[dict]] = defaultdict(list)
    for cell in cells.values():
        g_cells[cell["grpvar"]].append(cell)

    boot_dt: list[float] = []
    boot_dr: list[float] = []

    for _ in range(n_draws):
        # Resample grpvar instances within each (clan, loc)
        by_cls: dict[object, list[tuple[int, dict]]] = defaultdict(list)
        inst_id = 0
        for key in cl_loc_keys:
            gs = by_cl_loc[key]
            drawn = rng.choices(gs, k=len(gs))
            for g in drawn:
                for cell in g_cells[g]:
                    by_cls[cell["class"]].append((inst_id, cell))
                inst_id += 1

        strata_sums: dict[tuple[str, str, object], list[float]] = {}
        # Accumulate [sym_t, sym_r, sym_n, allo_t, allo_r, allo_n]
        for cls, items in by_cls.items():
            n = len(items)
            for i in range(n):
                _, c1 = items[i]
                cl1 = c1["clan"]
                l1 = c1["loc"]
                t1 = c1["tempo"]
                r1 = c1["rel_vec"]
                for j in range(i + 1, n):
                    _, c2 = items[j]
                    cl2 = c2["clan"]
                    if cl1 == cl2:
                        continue
                    a, b = (cl1, cl2) if cl1 < cl2 else (cl2, cl1)
                    skey = (a, b, cls)
                    acc = strata_sums.get(skey)
                    if acc is None:
                        acc = [0.0, 0.0, 0, 0.0, 0.0, 0]
                        strata_sums[skey] = acc
                    dt = abs(t1 - c2["tempo"])
                    dr = l2_dist(r1, c2["rel_vec"])
                    if l1 == c2["loc"]:
                        acc[0] += dt
                        acc[1] += dr
                        acc[2] += 1
                    else:
                        acc[3] += dt
                        acc[4] += dr
                        acc[5] += 1

        sdt = 0.0
        sdr = 0.0
        nq = 0
        for acc in strata_sums.values():
            if acc[2] and acc[5]:
                sdt += (acc[0] / acc[2]) - (acc[3] / acc[5])
                sdr += (acc[1] / acc[2]) - (acc[4] / acc[5])
                nq += 1
        if nq:
            boot_dt.append(sdt / nq)
            boot_dr.append(sdr / nq)

    def ci95(vals: list[float]) -> list[float] | None:
        if not vals:
            return None
        s = sorted(vals)
        return [s[int(0.025 * (len(s) - 1))], s[int(0.975 * (len(s) - 1))]]

    return {
        "n_draws": n_draws,
        "seed": seed,
        "n_valid_draws": len(boot_dt),
        "tempo_ci95": ci95(boot_dt),
        "rhythm_ci95": ci95(boot_dr),
    }


def summarize_breakdowns(per_stratum: list[dict]) -> dict:
    # Equal-clan-pair rollup
    by_cp: dict[tuple[str, str], list[dict]] = defaultdict(list)
    by_cls: dict[object, list[dict]] = defaultdict(list)
    for s in per_stratum:
        by_cp[(s["clan_a"], s["clan_b"])].append(s)
        by_cls[s["class"]].append(s)

    cp_rows = []
    for (a, b), items in sorted(by_cp.items()):
        cp_rows.append(
            {
                "clan_pair": f"{a}-{b}",
                "n_strata": len(items),
                "n_sym_pairs": sum(x["n_sym"] for x in items),
                "n_allo_pairs": sum(x["n_allo"] for x in items),
                "delta_tempo": sum(x["delta_tempo"] for x in items) / len(items),
                "delta_rhythm": sum(x["delta_rhythm"] for x in items) / len(items),
            }
        )

    cls_rows = []
    for cls, items in sorted(by_cls.items(), key=lambda kv: str(kv[0])):
        cls_rows.append(
            {
                "class": cls,
                "n_strata": len(items),
                "n_sym_pairs": sum(x["n_sym"] for x in items),
                "n_allo_pairs": sum(x["n_allo"] for x in items),
                "delta_tempo": sum(x["delta_tempo"] for x in items) / len(items),
                "delta_rhythm": sum(x["delta_rhythm"] for x in items) / len(items),
                "frac_pos_tempo": sum(1 for x in items if x["delta_tempo"] > 0) / len(items),
                "frac_pos_rhythm": sum(1 for x in items if x["delta_rhythm"] > 0) / len(items),
            }
        )

    eq_cp_tempo = sum(r["delta_tempo"] for r in cp_rows) / len(cp_rows) if cp_rows else None
    eq_cp_rhythm = sum(r["delta_rhythm"] for r in cp_rows) / len(cp_rows) if cp_rows else None

    return {
        "n_strata": len(per_stratum),
        "n_clan_pairs": len(cp_rows),
        "total_sym_pairs": sum(s["n_sym"] for s in per_stratum),
        "total_allo_pairs": sum(s["n_allo"] for s in per_stratum),
        "mean_sym_tempo": sum(s["mean_sym_tempo"] for s in per_stratum) / len(per_stratum),
        "mean_allo_tempo": sum(s["mean_allo_tempo"] for s in per_stratum) / len(per_stratum),
        "mean_sym_rhythm": sum(s["mean_sym_rhythm"] for s in per_stratum) / len(per_stratum),
        "mean_allo_rhythm": sum(s["mean_allo_rhythm"] for s in per_stratum) / len(per_stratum),
        "mean_sym_dyear": sum(s["mean_sym_dyear"] for s in per_stratum) / len(per_stratum),
        "mean_allo_dyear": sum(s["mean_allo_dyear"] for s in per_stratum) / len(per_stratum),
        "frac_strata_pos_tempo": sum(1 for s in per_stratum if s["delta_tempo"] > 0) / len(per_stratum),
        "frac_strata_pos_rhythm": sum(1 for s in per_stratum if s["delta_rhythm"] > 0) / len(per_stratum),
        "equal_clan_pair_delta_tempo": eq_cp_tempo,
        "equal_clan_pair_delta_rhythm": eq_cp_rhythm,
        "by_class": cls_rows,
        "by_clan_pair": cp_rows,
    }


def run_shared_coda_type_guard(rows: list[dict], grpvar_info: dict[str, dict]) -> dict:
    valid_rows = [r for r in rows if is_valid_coda_type(r["coda_type"])]
    ct_clans: dict[str, Counter] = defaultdict(Counter)
    for r in valid_rows:
        ct_clans[r["coda_type"]][r["clan"]] += 1

    kept_types: list[str] = []
    type_meta: dict[str, dict] = {}
    for ct, cnt in sorted(ct_clans.items()):
        total = sum(cnt.values())
        qual_clans = [c for c, n in cnt.items() if n >= MIN_SHARED_CLAN_CODAS]
        max_share = max(cnt.values()) / total
        if len(qual_clans) >= MIN_SHARED_CLANS and max_share <= MAX_SHARED_CLAN_SHARE:
            kept_types.append(ct)
            type_meta[ct] = {
                "total_codas": total,
                "n_clans_ge5": len(qual_clans),
                "max_clan_share": max_share,
            }

    kept_set = set(kept_types)
    shared_rows = [r for r in valid_rows if r["coda_type"] in kept_set]
    cells = build_cells(shared_rows, "coda_type", MIN_SHARED_CELL_CODAS)
    strata = build_strata_pairs(cells, grpvar_info)
    loc_map = {g: info["loc"] for g, info in grpvar_info.items()}
    dt, dr, per_stratum = evaluate_strata(strata, loc_map)
    active_gs = {c["grpvar"] for c in cells.values()}
    perm = (
        run_permutation_test(strata, active_gs, grpvar_info, dt, dr, year_matched=False)
        if dt is not None and dr is not None
        else None
    )
    summary = summarize_breakdowns(per_stratum) if per_stratum else None
    return {
        "n_valid_coda_type_rows": len(valid_rows),
        "n_shared_coda_types": len(kept_types),
        "shared_coda_types": kept_types,
        "n_shared_rows": len(shared_rows),
        "n_cells": len(cells),
        "n_active_grpvars": len(active_gs),
        "delta_tempo": dt,
        "delta_rhythm": dr,
        "summary": summary,
        "permutation": perm,
    }


def evaluate_verdict(
    prim_dt: float,
    prim_dr: float,
    prim_perm: dict,
    yr_dt: float | None,
    yr_dr: float | None,
    gal_dt: float | None,
    gal_dr: float | None,
    sh_dt: float | None,
    sh_dr: float | None,
) -> dict:
    p_t = prim_perm["tempo"]["p_two_sided"]
    p_r = prim_perm["rhythm"]["p_two_sided"]

    def check_direction(sign: int) -> tuple[bool, list[str]]:
        reasons: list[str] = []
        t_sig_same = (prim_dt * sign > 0) and (p_t is not None and p_t < 0.01)
        r_sig_same = (prim_dr * sign > 0) and (p_r is not None and p_r < 0.01)
        t_sig_opp = (prim_dt * sign < 0) and (p_t is not None and p_t < 0.01)
        r_sig_opp = (prim_dr * sign < 0) and (p_r is not None and p_r < 0.01)

        t_ok = (
            t_sig_same
            and (yr_dt is not None and yr_dt * sign > 0)
            and (gal_dt is not None and gal_dt * sign > 0)
            and (sh_dt is not None and sh_dt * sign > 0)
            and not r_sig_opp
        )
        r_ok = (
            r_sig_same
            and (yr_dr is not None and yr_dr * sign > 0)
            and (gal_dr is not None and gal_dr * sign > 0)
            and (sh_dr is not None and sh_dr * sign > 0)
            and not t_sig_opp
        )
        if t_ok:
            reasons.append("tempo")
        if r_ok:
            reasons.append("rhythm")
        return (t_ok or r_ok), reasons

    disp_ok, disp_metrics = check_direction(+1)
    conv_ok, conv_metrics = check_direction(-1)

    if disp_ok and not conv_ok:
        verdict = "CHARACTER_DISPLACEMENT"
        supporting = disp_metrics
    elif conv_ok and not disp_ok:
        verdict = "LOCAL_CONVERGENCE"
        supporting = conv_metrics
    else:
        verdict = "NULL_OR_MIXED"
        supporting = []

    return {
        "verdict": verdict,
        "supporting_metrics": supporting,
        "primary_tempo_p": p_t,
        "primary_rhythm_p": p_r,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--s02",
        default=os.environ.get("S02_CSV", ""),
        help="Path to S02 pacific_coda_data.csv (or set S02_CSV env var).",
    )
    parser.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parent / "results.json"),
        help="Output JSON path.",
    )
    args = parser.parse_args()
    if not args.s02:
        print("ERROR: provide --s02 /path/to/pacific_coda_data.csv or set S02_CSV", file=sys.stderr)
        return 2

    s02_path = Path(args.s02)
    actual_sha = sha256_file(s02_path)
    if actual_sha != S02_SHA256:
        print(f"ERROR: SHA-256 mismatch: expected {S02_SHA256}, got {actual_sha}", file=sys.stderr)
        return 1

    rows, hygiene = load_s02(s02_path)
    grpvar_info = build_grpvar_info(rows)
    loc_map = {g: info["loc"] for g, info in grpvar_info.items()}

    # 1. Primary analysis
    cells = build_cells(rows, "nclicks", MIN_CELL_CODAS)
    strata = build_strata_pairs(cells, grpvar_info)
    prim_dt, prim_dr, prim_per_stratum = evaluate_strata(strata, loc_map)
    active_gs = {c["grpvar"] for c in cells.values()}
    prim_summary = summarize_breakdowns(prim_per_stratum)
    prim_perm = run_permutation_test(strata, active_gs, grpvar_info, prim_dt, prim_dr, year_matched=False)
    prim_boot = run_bootstrap_ci(cells, active_gs, grpvar_info)

    # Extremes / counterexamples
    sorted_t = sorted(prim_per_stratum, key=lambda x: x["delta_tempo"])
    sorted_r = sorted(prim_per_stratum, key=lambda x: x["delta_rhythm"])
    extremes = {
        "most_convergent_tempo": sorted_t[:5],
        "most_displaced_tempo": sorted_t[-5:][::-1],
        "most_convergent_rhythm": sorted_r[:5],
        "most_displaced_rhythm": sorted_r[-5:][::-1],
    }

    # 2. Year-difference-matched sensitivity
    yr_dt, yr_dr, yr_meta = evaluate_year_matched(strata, loc_map, tol=YEAR_MATCH_TOL)
    yr_perm = (
        run_permutation_test(strata, active_gs, grpvar_info, yr_dt, yr_dr, year_matched=True)
        if yr_dt is not None and yr_dr is not None
        else None
    )

    # 3. GAL-excluded sensitivity
    non_gal_rows = [r for r in rows if r["loc"] != "GAL"]
    non_gal_info = build_grpvar_info(non_gal_rows)
    non_gal_loc = {g: info["loc"] for g, info in non_gal_info.items()}
    non_gal_cells = build_cells(non_gal_rows, "nclicks", MIN_CELL_CODAS)
    non_gal_strata = build_strata_pairs(non_gal_cells, non_gal_info)
    gal_dt, gal_dr, gal_per_stratum = evaluate_strata(non_gal_strata, non_gal_loc)
    non_gal_active = {c["grpvar"] for c in non_gal_cells.values()}
    gal_summary = summarize_breakdowns(gal_per_stratum) if gal_per_stratum else None
    gal_perm = (
        run_permutation_test(non_gal_strata, non_gal_active, non_gal_info, gal_dt, gal_dr, year_matched=False)
        if gal_dt is not None and gal_dr is not None
        else None
    )

    # 4. Shared non-identity coda-type guard (T-2419)
    shared_guard = run_shared_coda_type_guard(rows, grpvar_info)

    verdict_info = evaluate_verdict(
        prim_dt=prim_dt,
        prim_dr=prim_dr,
        prim_perm=prim_perm,
        yr_dt=yr_dt,
        yr_dr=yr_dr,
        gal_dt=gal_dt,
        gal_dr=gal_dr,
        sh_dt=shared_guard["delta_tempo"],
        sh_dr=shared_guard["delta_rhythm"],
    )

    out = {
        "experiment": "pacific-character-displacement",
        "plan_commit_sha": PLAN_COMMIT_SHA,
        "input": {
            "source_id": "S02",
            "filename": s02_path.name,
            "sha256": actual_sha,
        },
        "parameters": {
            "nclicks_range": [4, 8],
            "min_ici": MIN_ICI,
            "max_ici": MAX_ICI,
            "min_cell_codas": MIN_CELL_CODAS,
            "year_match_tol": YEAR_MATCH_TOL,
            "shared_min_clans": MIN_SHARED_CLANS,
            "shared_min_clan_codas": MIN_SHARED_CLAN_CODAS,
            "shared_max_clan_share": MAX_SHARED_CLAN_SHARE,
            "shared_min_cell_codas": MIN_SHARED_CELL_CODAS,
            "perm_draws": PERM_B,
            "boot_draws": BOOT_B,
            "seed": SEED,
        },
        "hygiene": hygiene,
        "primary": {
            "n_cells": len(cells),
            "n_active_grpvars": len(active_gs),
            "delta_tempo": prim_dt,
            "delta_rhythm": prim_dr,
            "summary": prim_summary,
            "permutation": prim_perm,
            "bootstrap": prim_boot,
            "extremes": extremes,
        },
        "controls": {
            "year_matched": {
                "delta_tempo": yr_dt,
                "delta_rhythm": yr_dr,
                "meta": yr_meta,
                "permutation": yr_perm,
            },
            "gal_excluded": {
                "n_rows": len(non_gal_rows),
                "n_cells": len(non_gal_cells),
                "n_active_grpvars": len(non_gal_active),
                "delta_tempo": gal_dt,
                "delta_rhythm": gal_dr,
                "summary": gal_summary,
                "permutation": gal_perm,
            },
            "shared_coda_type_guard": shared_guard,
        },
        "verdict": verdict_info,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, sort_keys=False)
        f.write("\n")

    print(f"Verdict: {verdict_info['verdict']} (supporting: {verdict_info['supporting_metrics']})")
    print(
        f"Primary: delta_tempo={prim_dt:+.5f} (p={prim_perm['tempo']['p_two_sided']:.4f}), "
        f"delta_rhythm={prim_dr:+.5f} (p={prim_perm['rhythm']['p_two_sided']:.4f}), "
        f"strata={prim_summary['n_strata']}"
    )
    print(
        f"Year-matched: delta_tempo={yr_dt:+.5f} (p={yr_perm['tempo']['p_two_sided']:.4f}), "
        f"delta_rhythm={yr_dr:+.5f} (p={yr_perm['rhythm']['p_two_sided']:.4f}), "
        f"matched={yr_meta['matched_sym_pairs']}/{yr_meta['total_sym_pairs']}"
    )
    print(
        f"GAL-excluded: delta_tempo={gal_dt:+.5f} (p={gal_perm['tempo']['p_two_sided']:.4f}), "
        f"delta_rhythm={gal_dr:+.5f} (p={gal_perm['rhythm']['p_two_sided']:.4f}), "
        f"strata={gal_summary['n_strata']}"
    )
    sh_p_t = shared_guard["permutation"]["tempo"]["p_two_sided"]
    sh_p_r = shared_guard["permutation"]["rhythm"]["p_two_sided"]
    print(
        f"Shared coda-type guard: delta_tempo={shared_guard['delta_tempo']:+.5f} (p={sh_p_t:.4f}), "
        f"delta_rhythm={shared_guard['delta_rhythm']:+.5f} (p={sh_p_r:.4f}), "
        f"types={shared_guard['n_shared_coda_types']}, strata={shared_guard['summary']['n_strata']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
