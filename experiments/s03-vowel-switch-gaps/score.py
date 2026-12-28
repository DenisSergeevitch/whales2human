#!/usr/bin/env python3
"""Score within-coda vowel-switch localization across rhythm gaps in S03 Galápagos codas.

Implements the frozen plan in experiments/s03-vowel-switch-gaps/plan.md. Everything
under "added_after_scoring" in the output is not in the plan.
Standard library only (Python 3.11+). Never redistributes source rows.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

EXPECTED_SHA256 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
PLAN_COMMIT = "7ca2402b9"
MIN_ICI = 0.015
MAX_ICI = 5.0
DEDUP_TOL = 0.002
N_PERM = 999
N_BOOT = 999
SEED = 20261226


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_iso_date(raw: str) -> str | None:
    s = (raw or "").strip()
    if len(s) != 8 or not s.isdigit():
        return None
    try:
        d = datetime.date(int(s[0:4]), int(s[4:6]), int(s[6:8]))
    except ValueError:
        return None
    return d.isoformat()


def quantile(sorted_vals: list[float], q: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def mean(vals: list[float]) -> float:
    return sum(vals) / len(vals)


def load_s03(path: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: got {digest}, expected {EXPECTED_SHA256}")

    counts = {
        "total_rows": 0,
        "dropped_bad_date": 0,
        "dropped_bad_ici": 0,
        "dropped_lt3_clicks": 0,
        "dropped_bad_vowel_str": 0,
        "dropped_dedup_2ms": 0,
        "excluded_pure_a": 0,
        "excluded_pure_i": 0,
        "kept_mixed_codas": 0,
    }
    ici_cols = [f"ICI{k}" for k in range(1, 26)]
    kept_by_bucket: dict[tuple[str, int], list[tuple[float, ...]]] = defaultdict(list)
    codas: list[dict[str, Any]] = []

    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row_idx, row in enumerate(reader, start=1):
            counts["total_rows"] += 1
            iso_date = parse_iso_date(row.get("date", ""))
            if iso_date is None:
                counts["dropped_bad_date"] += 1
                continue

            icis: list[float] = []
            seen_blank = False
            bad_ici = False
            for col in ici_cols:
                raw_val = (row.get(col) or "").strip()
                if raw_val == "":
                    seen_blank = True
                    continue
                if seen_blank:
                    bad_ici = True
                    break
                try:
                    val = float(raw_val)
                except ValueError:
                    bad_ici = True
                    break
                if not math.isfinite(val) or val < MIN_ICI or val > MAX_ICI:
                    bad_ici = True
                    break
                icis.append(val)

            if bad_ici:
                counts["dropped_bad_ici"] += 1
                continue

            m = len(icis)
            if m < 2:
                counts["dropped_lt3_clicks"] += 1
                continue
            n_clicks = m + 1

            vstr = (row.get("autovpkcodastr") or "").strip().lower()
            if len(vstr) != n_clicks or any(ch not in ("a", "i") for ch in vstr):
                counts["dropped_bad_vowel_str"] += 1
                continue

            bucket_key = (iso_date, n_clicks)
            is_dup = False
            for prev in kept_by_bucket[bucket_key]:
                if max(abs(a - b) for a, b in zip(icis, prev)) <= DEDUP_TOL:
                    is_dup = True
                    break
            if is_dup:
                counts["dropped_dedup_2ms"] += 1
                continue
            kept_by_bucket[bucket_key].append(tuple(icis))

            has_a = "a" in vstr
            has_i = "i" in vstr
            if not (has_a and has_i):
                if has_a:
                    counts["excluded_pure_a"] += 1
                else:
                    counts["excluded_pure_i"] += 1
                continue

            ln_icis = [math.log(x) for x in icis]
            mean_ln = sum(ln_icis) / m
            z_full = [x - mean_ln for x in ln_icis]
            if m >= 3:
                mean_ln_nl = sum(ln_icis[:-1]) / (m - 1)
                z_nolast = [x - mean_ln_nl for x in ln_icis[:-1]]
            else:
                z_nolast = []

            codas.append({
                "row_idx": row_idx,
                "date": iso_date,
                "n_clicks": n_clicks,
                "m": m,
                "icis": icis,
                "ln_icis": ln_icis,
                "z_full": z_full,
                "z_nolast": z_nolast,
                "vstr": vstr,
                "autovbycoda": (row.get("autovbycoda") or "").strip(),
                "mismatchN": (row.get("mismatchN") or "").strip(),
            })

    codas.sort(key=lambda c: (c["date"], c["row_idx"]))
    counts["kept_mixed_codas"] = len(codas)
    counts["kept_mixed_n4plus"] = sum(1 for c in codas if c["n_clicks"] >= 4)
    counts["kept_dates"] = len({c["date"] for c in codas})
    counts["kept_dates_n4plus"] = len({c["date"] for c in codas if c["n_clicks"] >= 4})
    counts["total_gaps"] = sum(c["m"] for c in codas)
    counts["nonterminal_gaps"] = sum(c["m"] - 1 for c in codas)
    return codas, counts


def compute_metrics(
    codas: list[dict[str, Any]],
    vstrs: list[str],
    date_index: dict[str, int],
    n_dates: int,
) -> tuple[dict[str, float], dict[str, list[float | None]]]:
    sw_ln_sum = 0.0
    sw_ln_n = 0
    ns_ln_sum = 0.0
    ns_ln_n = 0

    sw_zf_sum = 0.0
    ns_zf_sum = 0.0

    sw_nl_sum = 0.0
    sw_nl_n = 0
    ns_nl_sum = 0.0
    ns_nl_n = 0

    sw_znl_sum = 0.0
    sw_znl_n = 0
    ns_znl_sum = 0.0
    ns_znl_n = 0

    edge_sw = 0
    edge_n = 0
    first_sw = 0
    first_n = 0
    last_sw = 0
    last_n = 0
    int_sw = 0
    int_n = 0

    d_sw_ln_sum = [0.0] * n_dates
    d_sw_ln_n = [0] * n_dates
    d_ns_ln_sum = [0.0] * n_dates
    d_ns_ln_n = [0] * n_dates

    d_sw_zf_sum = [0.0] * n_dates
    d_ns_zf_sum = [0.0] * n_dates

    d_sw_nl_sum = [0.0] * n_dates
    d_sw_nl_n = [0] * n_dates
    d_ns_nl_sum = [0.0] * n_dates
    d_ns_nl_n = [0] * n_dates

    d_sw_znl_sum = [0.0] * n_dates
    d_sw_znl_n = [0] * n_dates
    d_ns_znl_sum = [0.0] * n_dates
    d_ns_znl_n = [0] * n_dates

    d_edge_sw = [0] * n_dates
    d_edge_n = [0] * n_dates
    d_first_sw = [0] * n_dates
    d_first_n = [0] * n_dates
    d_last_sw = [0] * n_dates
    d_last_n = [0] * n_dates
    d_int_sw = [0] * n_dates
    d_int_n = [0] * n_dates

    for c, s in zip(codas, vstrs):
        m = c["m"]
        di = date_index[c["date"]]
        ln_icis = c["ln_icis"]
        z_full = c["z_full"]
        z_nolast = c["z_nolast"]
        last_k = m - 1

        for k in range(m):
            is_sw = s[k] != s[k + 1]
            ln_v = ln_icis[k]
            zf_v = z_full[k]
            if is_sw:
                sw_ln_sum += ln_v
                sw_ln_n += 1
                sw_zf_sum += zf_v
                d_sw_ln_sum[di] += ln_v
                d_sw_ln_n[di] += 1
                d_sw_zf_sum[di] += zf_v
            else:
                ns_ln_sum += ln_v
                ns_ln_n += 1
                ns_zf_sum += zf_v
                d_ns_ln_sum[di] += ln_v
                d_ns_ln_n[di] += 1
                d_ns_zf_sum[di] += zf_v

            if k < last_k:
                if is_sw:
                    sw_nl_sum += ln_v
                    sw_nl_n += 1
                    d_sw_nl_sum[di] += ln_v
                    d_sw_nl_n[di] += 1
                else:
                    ns_nl_sum += ln_v
                    ns_nl_n += 1
                    d_ns_nl_sum[di] += ln_v
                    d_ns_nl_n[di] += 1
                if m >= 3:
                    znl_v = z_nolast[k]
                    if is_sw:
                        sw_znl_sum += znl_v
                        sw_znl_n += 1
                        d_sw_znl_sum[di] += znl_v
                        d_sw_znl_n[di] += 1
                    else:
                        ns_znl_sum += znl_v
                        ns_znl_n += 1
                        d_ns_znl_sum[di] += znl_v
                        d_ns_znl_n[di] += 1

        if m >= 3:
            sw0 = 1 if s[0] != s[1] else 0
            swm = 1 if s[last_k] != s[m] else 0
            first_sw += sw0
            first_n += 1
            last_sw += swm
            last_n += 1
            edge_sw += sw0 + swm
            edge_n += 2
            d_first_sw[di] += sw0
            d_first_n[di] += 1
            d_last_sw[di] += swm
            d_last_n[di] += 1
            d_edge_sw[di] += sw0 + swm
            d_edge_n[di] += 2
            for k in range(1, last_k):
                swk = 1 if s[k] != s[k + 1] else 0
                int_sw += swk
                int_n += 1
                d_int_sw[di] += swk
                d_int_n[di] += 1

    per_date: dict[str, list[float | None]] = {
        "lnici_full": [],
        "centered_full": [],
        "lnici_nolast": [],
        "centered_nolast": [],
        "edge_excess": [],
        "first_excess": [],
        "last_excess": [],
    }

    for di in range(n_dates):
        if d_sw_ln_n[di] > 0 and d_ns_ln_n[di] > 0:
            per_date["lnici_full"].append(
                d_sw_ln_sum[di] / d_sw_ln_n[di] - d_ns_ln_sum[di] / d_ns_ln_n[di]
            )
            per_date["centered_full"].append(
                d_sw_zf_sum[di] / d_sw_ln_n[di] - d_ns_zf_sum[di] / d_ns_ln_n[di]
            )
        else:
            per_date["lnici_full"].append(None)
            per_date["centered_full"].append(None)

        if d_sw_nl_n[di] > 0 and d_ns_nl_n[di] > 0:
            per_date["lnici_nolast"].append(
                d_sw_nl_sum[di] / d_sw_nl_n[di] - d_ns_nl_sum[di] / d_ns_nl_n[di]
            )
        else:
            per_date["lnici_nolast"].append(None)

        if d_sw_znl_n[di] > 0 and d_ns_znl_n[di] > 0:
            per_date["centered_nolast"].append(
                d_sw_znl_sum[di] / d_sw_znl_n[di] - d_ns_znl_sum[di] / d_ns_znl_n[di]
            )
        else:
            per_date["centered_nolast"].append(None)

        if d_int_n[di] > 0:
            p_int_d = d_int_sw[di] / d_int_n[di]
            per_date["edge_excess"].append(d_edge_sw[di] / d_edge_n[di] - p_int_d)
            per_date["first_excess"].append(d_first_sw[di] / d_first_n[di] - p_int_d)
            per_date["last_excess"].append(d_last_sw[di] / d_last_n[di] - p_int_d)
        else:
            per_date["edge_excess"].append(None)
            per_date["first_excess"].append(None)
            per_date["last_excess"].append(None)

    def eq_date(vals: list[float | None]) -> float:
        valid = [v for v in vals if v is not None]
        return sum(valid) / len(valid)

    p_int = int_sw / int_n
    summary = {
        "pooled_lnici_full": sw_ln_sum / sw_ln_n - ns_ln_sum / ns_ln_n,
        "pooled_centered_full": sw_zf_sum / sw_ln_n - ns_zf_sum / ns_ln_n,
        "pooled_lnici_nolast": sw_nl_sum / sw_nl_n - ns_nl_sum / ns_nl_n,
        "pooled_centered_nolast": sw_znl_sum / sw_znl_n - ns_znl_sum / ns_znl_n,
        "pooled_edge_excess": edge_sw / edge_n - p_int,
        "pooled_first_excess": first_sw / first_n - p_int,
        "pooled_last_excess": last_sw / last_n - p_int,
        "pooled_p_edge": edge_sw / edge_n,
        "pooled_p_first": first_sw / first_n,
        "pooled_p_last": last_sw / last_n,
        "pooled_p_int": p_int,
        "equal_date_lnici_full": eq_date(per_date["lnici_full"]),
        "equal_date_centered_full": eq_date(per_date["centered_full"]),
        "equal_date_lnici_nolast": eq_date(per_date["lnici_nolast"]),
        "equal_date_centered_nolast": eq_date(per_date["centered_nolast"]),
        "equal_date_edge_excess": eq_date(per_date["edge_excess"]),
        "equal_date_first_excess": eq_date(per_date["first_excess"]),
        "equal_date_last_excess": eq_date(per_date["last_excess"]),
    }
    return summary, per_date


def bootstrap_ci(vals: list[float], n_boot: int, seed: int) -> list[float]:
    rng = random.Random(seed)
    n = len(vals)
    draws = []
    for _ in range(n_boot):
        sample = rng.choices(vals, k=n)
        draws.append(sum(sample) / n)
    draws.sort()
    return [quantile(draws, 0.025), quantile(draws, 0.975)]


def compute_diagnostics(codas: list[dict[str, Any]]) -> dict[str, Any]:
    trans_full: dict[str, list[float]] = defaultdict(list)
    trans_nl: dict[str, list[float]] = defaultdict(list)
    for c in codas:
        s = c["vstr"]
        m = c["m"]
        for k in range(m):
            key = f"{s[k]}->{s[k+1]}"
            trans_full[key].append(c["ln_icis"][k])
            if k < m - 1:
                trans_nl[key].append(c["ln_icis"][k])

    def summarize_trans(d: dict[str, list[float]]) -> dict[str, Any]:
        out = {}
        for k in ("a->a", "i->i", "a->i", "i->a"):
            vals = d.get(k, [])
            out[k] = {
                "n_gaps": len(vals),
                "mean_ln_ici": mean(vals) if vals else None,
                "geom_mean_ici_s": math.exp(mean(vals)) if vals else None,
            }
        return out

    strata_defs = [
        ("n3", lambda n: n == 3),
        ("n4_5", lambda n: 4 <= n <= 5),
        ("n6plus", lambda n: n >= 6),
    ]
    strata_out: dict[str, Any] = {}
    for label, pred in strata_defs:
        sub = [c for c in codas if pred(c["n_clicks"])]
        sw_ln = []
        ns_ln = []
        sw_nl = []
        ns_nl = []
        edge_sw = edge_n = first_sw = first_n = last_sw = last_n = int_sw = int_n = 0
        for c in sub:
            s = c["vstr"]
            m = c["m"]
            for k in range(m):
                if s[k] != s[k + 1]:
                    sw_ln.append(c["ln_icis"][k])
                    if k < m - 1:
                        sw_nl.append(c["ln_icis"][k])
                else:
                    ns_ln.append(c["ln_icis"][k])
                    if k < m - 1:
                        ns_nl.append(c["ln_icis"][k])
            if m >= 3:
                first_sw += int(s[0] != s[1])
                first_n += 1
                last_sw += int(s[m - 1] != s[m])
                last_n += 1
                edge_sw += int(s[0] != s[1]) + int(s[m - 1] != s[m])
                edge_n += 2
                for k in range(1, m - 1):
                    int_sw += int(s[k] != s[k + 1])
                    int_n += 1
        strata_out[label] = {
            "n_codas": len(sub),
            "n_dates": len({c["date"] for c in sub}),
            "n_switch_gaps": len(sw_ln),
            "n_nonswitch_gaps": len(ns_ln),
            "pooled_lnici_full": (mean(sw_ln) - mean(ns_ln)) if (sw_ln and ns_ln) else None,
            "pooled_lnici_nolast": (mean(sw_nl) - mean(ns_nl)) if (sw_nl and ns_nl) else None,
            "pooled_edge_excess": (edge_sw / edge_n - int_sw / int_n) if int_n else None,
            "pooled_first_excess": (first_sw / first_n - int_sw / int_n) if int_n else None,
            "pooled_last_excess": (last_sw / last_n - int_sw / int_n) if int_n else None,
        }

    # Terminal lengthening sanity check on mixed codas (last gap vs non-terminal gaps)
    last_lns = [c["ln_icis"][-1] for c in codas]
    nonlast_lns = [x for c in codas for x in c["ln_icis"][:-1]]
    frac_last_longest = sum(
        1 for c in codas if c["icis"][-1] == max(c["icis"])
    ) / len(codas)

    autov_counts = dict(sorted(Counter(c["autovbycoda"] for c in codas).items()))
    mismatch_counts = dict(sorted(Counter(c["mismatchN"] for c in codas).items()))

    return {
        "transitions_full": summarize_trans(trans_full),
        "transitions_nolast": summarize_trans(trans_nl),
        "length_strata": strata_out,
        "terminal_lengthening_check": {
            "mean_ln_last_gap": mean(last_lns),
            "mean_ln_nonlast_gaps": mean(nonlast_lns),
            "diff_last_minus_nonlast_ln": mean(last_lns) - mean(nonlast_lns),
            "geom_ratio_last_over_nonlast": math.exp(mean(last_lns) - mean(nonlast_lns)),
            "frac_codas_last_gap_longest": frac_last_longest,
        },
        "autovbycoda_counts": autov_counts,
        "mismatchN_counts": mismatch_counts,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score S03 vowel-switch gap localization.")
    parser.add_argument("--s03", required=True, help="Path to codasp.galapagos.20260423.csv")
    parser.add_argument("--out", required=True, help="Output JSON path")
    args = parser.parse_args()

    s03_path = Path(args.s03)
    codas, counts = load_s03(s03_path)

    dates = sorted({c["date"] for c in codas})
    date_index = {d: i for i, d in enumerate(dates)}
    n_dates = len(dates)

    obs_vstrs = [c["vstr"] for c in codas]
    obs_summary, obs_per_date = compute_metrics(codas, obs_vstrs, date_index, n_dates)

    # Added after scoring: codas with 4+ clicks, split by the count of the rarer code
    minority = [min(c["vstr"].count("a"), c["vstr"].count("i")) for c in codas]
    split_idx = {
        "one_odd_click": [j for j, c in enumerate(codas) if c["m"] >= 3 and minority[j] == 1],
        "two_or_more": [j for j, c in enumerate(codas) if c["m"] >= 3 and minority[j] >= 2],
    }

    def split_edge(idx: list[int], strings: list[str]) -> float:
        return compute_metrics(
            [codas[j] for j in idx], [strings[j] for j in idx], date_index, n_dates
        )[0]["equal_date_edge_excess"]

    split_draws: dict[str, list[float]] = {k: [] for k in split_idx}

    # Random within-coda shuffles of the vowel string (B=999, seed=20261226)
    metric_keys = [
        "pooled_lnici_full",
        "pooled_centered_full",
        "pooled_lnici_nolast",
        "pooled_centered_nolast",
        "pooled_edge_excess",
        "pooled_first_excess",
        "pooled_last_excess",
        "equal_date_lnici_full",
        "equal_date_centered_full",
        "equal_date_lnici_nolast",
        "equal_date_centered_nolast",
        "equal_date_edge_excess",
        "equal_date_first_excess",
        "equal_date_last_excess",
    ]
    perm_draws: dict[str, list[float]] = {k: [] for k in metric_keys}

    per_date_keys = list(obs_per_date.keys())
    d_perm_sum: dict[str, list[float]] = {k: [0.0] * n_dates for k in per_date_keys}
    d_perm_cnt: dict[str, list[int]] = {k: [0] * n_dates for k in per_date_keys}

    rng = random.Random(SEED)
    for _ in range(N_PERM):
        perm_vstrs: list[str] = []
        for c in codas:
            chars = list(c["vstr"])
            rng.shuffle(chars)
            perm_vstrs.append("".join(chars))
        p_sum, p_date = compute_metrics(codas, perm_vstrs, date_index, n_dates)
        for k, idx in split_idx.items():
            split_draws[k].append(split_edge(idx, perm_vstrs))
        for k in metric_keys:
            perm_draws[k].append(p_sum[k])
        for dk in per_date_keys:
            for di, val in enumerate(p_date[dk]):
                if val is not None:
                    d_perm_sum[dk][di] += val
                    d_perm_cnt[dk][di] += 1

    def perm_summary(obs_v: float, p_vals: list[float]) -> dict[str, float]:
        p_mean = mean(p_vals)
        adj = obs_v - p_mean
        exceed = sum(1 for v in p_vals if abs(v - p_mean) >= abs(adj))
        return {
            "obs": obs_v,
            "perm_mean": p_mean,
            "adj": adj,
            "p_perm": (1 + exceed) / (N_PERM + 1),
        }

    metrics_out: dict[str, Any] = {k: perm_summary(obs_summary[k], perm_draws[k]) for k in metric_keys}

    # p < .01 allows at most 8 of 999 shuffles as far out, so |adj| must beat the 9th farthest
    def needed_for_p01(k: str) -> float:
        mu = metrics_out[k]["perm_mean"]
        return sorted((abs(v - mu) for v in perm_draws[k]), reverse=True)[8]

    added = {
        "edge_excess_by_odd_clicks": {
            k: {
                "n_codas": len(idx),
                "n_dates": len({codas[j]["date"] for j in idx}),
                **perm_summary(split_edge(idx, obs_vstrs), split_draws[k]),
            }
            for k, idx in split_idx.items()
        },
        "adj_needed_for_p01": {
            k: needed_for_p01(k) for k in ("equal_date_lnici_full", "equal_date_edge_excess")
        },
        "last_gap_ratio_paired_within_coda": math.exp(
            mean([c["ln_icis"][-1] - mean(c["ln_icis"][:-1]) for c in codas])
        ),
    }

    # Date-level permutation-adjusted values & equal-date cluster bootstrap 95% CIs
    date_bootstrap: dict[str, Any] = {}
    lodo_out: dict[str, Any] = {}
    for dk in per_date_keys:
        raw_vals = []
        adj_vals = []
        valid_dates = []
        for di, d in enumerate(dates):
            ov = obs_per_date[dk][di]
            if ov is not None and d_perm_cnt[dk][di] > 0:
                pm_d = d_perm_sum[dk][di] / d_perm_cnt[dk][di]
                raw_vals.append(ov)
                adj_vals.append(ov - pm_d)
                valid_dates.append(d)

        ci_raw = bootstrap_ci(raw_vals, N_BOOT, SEED)
        ci_adj = bootstrap_ci(adj_vals, N_BOOT, SEED)

        # Leave-one-date-out sensitivity on raw and adj equal-date means
        n_v = len(raw_vals)
        sum_raw = sum(raw_vals)
        sum_adj = sum(adj_vals)
        lodo_raw = [(sum_raw - v) / (n_v - 1) for v in raw_vals]
        lodo_adj = [(sum_adj - v) / (n_v - 1) for v in adj_vals]

        date_bootstrap[dk] = {
            "n_dates": n_v,
            "raw_mean": sum_raw / n_v,
            "raw_boot_ci95": ci_raw,
            "adj_mean": sum_adj / n_v,
            "adj_boot_ci95": ci_adj,
            "dates_positive_raw": sum(1 for v in raw_vals if v > 0),
            "dates_positive_adj": sum(1 for v in adj_vals if v > 0),
        }
        lodo_out[dk] = {
            "raw_min": min(lodo_raw),
            "raw_max": max(lodo_raw),
            "adj_min": min(lodo_adj),
            "adj_max": max(lodo_adj),
        }

    codas_by_date: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in codas:
        codas_by_date[c["date"]].append(c)

    per_date_table = []
    for di, d in enumerate(dates):
        dc = codas_by_date[d]
        row_d: dict[str, Any] = {
            "date": d,
            "n_codas": len(dc),
            "n_codas_n4plus": sum(1 for c in dc if c["n_clicks"] >= 4),
            "n_gaps": sum(c["m"] for c in dc),
        }
        for dk in per_date_keys:
            ov = obs_per_date[dk][di]
            if ov is not None and d_perm_cnt[dk][di] > 0:
                pm_d = d_perm_sum[dk][di] / d_perm_cnt[dk][di]
                row_d[dk] = ov
                row_d[f"{dk}_adj"] = ov - pm_d
            else:
                row_d[dk] = None
                row_d[f"{dk}_adj"] = None
        per_date_table.append(row_d)

    # Pre-registered verdict logic
    full_m = metrics_out["equal_date_lnici_full"]
    full_ci = date_bootstrap["lnici_full"]["adj_boot_ci95"]
    nl_m = metrics_out["equal_date_lnici_nolast"]
    nl_ci = date_bootstrap["lnici_nolast"]["adj_boot_ci95"]

    full_pos = full_m["adj"] > 0 and full_m["p_perm"] < 0.01 and full_ci[0] > 0
    full_neg = full_m["adj"] < 0 and full_m["p_perm"] < 0.01 and full_ci[1] < 0
    nl_pos = nl_m["adj"] > 0 and nl_m["p_perm"] < 0.05 and nl_ci[0] > 0
    nl_neg = nl_m["adj"] < 0 and nl_m["p_perm"] < 0.05 and nl_ci[1] < 0

    if full_pos and nl_pos:
        gap_verdict = "LONGER_SWITCH_GAPS"
    elif full_neg and nl_neg:
        gap_verdict = "SHORTER_SWITCH_GAPS"
    elif full_pos or full_neg:
        gap_verdict = "TERMINAL_CONFOUNDED"
    else:
        gap_verdict = "NULL"

    edge_m = metrics_out["equal_date_edge_excess"]
    edge_ci = date_bootstrap["edge_excess"]["raw_boot_ci95"]
    first_m = metrics_out["equal_date_first_excess"]
    first_ci = date_bootstrap["first_excess"]["raw_boot_ci95"]

    edge_pass = edge_m["p_perm"] < 0.01 and (edge_ci[0] > 0 or edge_ci[1] < 0)
    first_same_sign = first_m["p_perm"] < 0.05 and (
        (edge_m["obs"] > 0 and first_ci[0] > 0) or (edge_m["obs"] < 0 and first_ci[1] < 0)
    )
    if edge_pass and first_same_sign:
        edge_verdict = "EDGE_LOCALIZED"
    elif edge_pass:
        edge_verdict = "CLOSING_EDGE_ONLY"
    else:
        edge_verdict = "NULL"

    report_dir = (
        "theories/failed/s03-vowel-switch-gaps.md"
        if (gap_verdict == "NULL" and edge_verdict == "NULL")
        else "theories/current/s03-vowel-switch-gaps.md"
    )

    result = {
        "metadata": {
            "source_id": "S03",
            "input_filename": s03_path.name,
            "sha256": EXPECTED_SHA256,
            "plan_commit": PLAN_COMMIT,
            "min_ici_s": MIN_ICI,
            "max_ici_s": MAX_ICI,
            "dedup_tol_s": DEDUP_TOL,
            "n_perm": N_PERM,
            "n_boot": N_BOOT,
            "seed": SEED,
        },
        "hygiene_counts": counts,
        "pooled_rates": {
            "p_edge": obs_summary["pooled_p_edge"],
            "p_first": obs_summary["pooled_p_first"],
            "p_last": obs_summary["pooled_p_last"],
            "p_int": obs_summary["pooled_p_int"],
        },
        "metrics": metrics_out,
        "date_bootstrap": date_bootstrap,
        "lodo": lodo_out,
        "diagnostics": compute_diagnostics(codas),
        "added_after_scoring": added,
        "verdict": {
            "gap_duration": gap_verdict,
            "edge_localization": edge_verdict,
            "report_path": report_dir,
        },
        "per_date": per_date_table,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")

    print(f"VERDICT gap_duration={gap_verdict} edge_localization={edge_verdict} -> {report_dir}")
    print(f"Kept mixed codas: {counts['kept_mixed_codas']} across {counts['kept_dates']} dates (n4+: {counts['kept_mixed_n4plus']})")
    print(
        f"equal_date_lnici_full: obs={full_m['obs']:+.6f} perm_mean={full_m['perm_mean']:+.6f} "
        f"adj={full_m['adj']:+.6f} p={full_m['p_perm']:.4f} boot_adj_ci=[{full_ci[0]:+.6f}, {full_ci[1]:+.6f}]"
    )
    print(
        f"equal_date_lnici_nolast: obs={nl_m['obs']:+.6f} perm_mean={nl_m['perm_mean']:+.6f} "
        f"adj={nl_m['adj']:+.6f} p={nl_m['p_perm']:.4f} boot_adj_ci=[{nl_ci[0]:+.6f}, {nl_ci[1]:+.6f}]"
    )
    print(
        f"equal_date_edge_excess: obs={edge_m['obs']:+.6f} p={edge_m['p_perm']:.4f} "
        f"boot_ci=[{edge_ci[0]:+.6f}, {edge_ci[1]:+.6f}]"
    )
    print(
        f"equal_date_first_excess: obs={first_m['obs']:+.6f} p={first_m['p_perm']:.4f} "
        f"boot_ci=[{first_ci[0]:+.6f}, {first_ci[1]:+.6f}]"
    )
    last_m = metrics_out["equal_date_last_excess"]
    last_ci = date_bootstrap["last_excess"]["raw_boot_ci95"]
    print(
        f"equal_date_last_excess: obs={last_m['obs']:+.6f} p={last_m['p_perm']:.4f} "
        f"boot_ci=[{last_ci[0]:+.6f}, {last_ci[1]:+.6f}]"
    )


if __name__ == "__main__":
    main()
