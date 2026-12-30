#!/usr/bin/env python3
"""Pre-registered scorer for clan repertoire packing vs. acoustic expansion in S02.

Stdlib-only, deterministic (seed = 20261228).
Frozen plan commit: a835006a81
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import os
import random
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

EXPECTED_SHA256 = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
DEFAULT_DATA_PATH = str(
    Path(os.environ.get("WHALES2HUMAN_INPUTS", str(Path.home() / "whales2human-inputs")))
    / "S02"
    / "pacific_coda_data.csv"
)
DEFAULT_OUT_PATH = str(Path(__file__).resolve().parent / "results.json")
SEED = 20261228
MISSING_TOKENS = {"", "#N/A", "NA", "UNK"}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(val: str) -> Optional[float]:
    s = val.strip()
    if not s or s.upper() in MISSING_TOKENS:
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    if not math.isfinite(x):
        return None
    return x


def load_s02(path: str) -> Tuple[Dict[str, List[dict]], dict]:
    digest = sha256_file(path)
    if digest != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: got {digest}, expected {EXPECTED_SHA256}")

    stats = {
        "raw_rows": 0,
        "dropped_missing_meta": 0,
        "dropped_nclicks": 0,
        "dropped_year": 0,
        "dropped_ici": 0,
        "dropped_exact_dup": 0,
        "kept_rows": 0,
    }
    seen = set()
    by_clan: Dict[str, List[dict]] = defaultdict(list)

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            stats["raw_rows"] += 1
            clan = (row.get("clan_name") or "").strip()
            coda_type = (row.get("coda_type") or "").strip()
            grpvar = (row.get("grpvar") or "").strip()
            loc = (row.get("loc") or "").strip()
            date_str = (row.get("date") or "").strip()

            if (
                clan.upper() in MISSING_TOKENS
                or coda_type.upper() in MISSING_TOKENS
                or grpvar.upper() in MISSING_TOKENS
                or loc.upper() in MISSING_TOKENS
            ):
                stats["dropped_missing_meta"] += 1
                continue

            try:
                nclicks = int((row.get("nclicks") or "").strip())
            except ValueError:
                stats["dropped_nclicks"] += 1
                continue
            if nclicks < 3 or nclicks > 31:
                stats["dropped_nclicks"] += 1
                continue

            try:
                year = int((row.get("year") or "").strip())
            except ValueError:
                stats["dropped_year"] += 1
                continue
            if year < 1900 or year > 2100:
                stats["dropped_year"] += 1
                continue

            m = nclicks - 1
            icis: List[float] = []
            bad_ici = False
            for j in range(1, m + 1):
                x = parse_float(row.get(f"ICI{j}", ""))
                if x is None or x <= 0.02 or x > 3.0:
                    bad_ici = True
                    break
                icis.append(x)
            if not bad_ici:
                for j in range(m + 1, 31):
                    raw_tail = (row.get(f"ICI{j}") or "").strip()
                    if raw_tail == "":
                        continue
                    x = parse_float(raw_tail)
                    if x is None or x != 0.0:
                        bad_ici = True
                        break
            if bad_ici:
                stats["dropped_ici"] += 1
                continue

            dedup_key = (
                date_str,
                grpvar,
                clan,
                loc,
                coda_type,
                nclicks,
                tuple(round(g, 6) for g in icis),
            )
            if dedup_key in seen:
                stats["dropped_exact_dup"] += 1
                continue
            seen.add(dedup_key)

            dur = sum(icis)
            ln_dur = math.log(dur)
            rhythm = tuple(g / dur for g in icis)
            fine_grid = any(abs(round(g * 1000.0) % 10) != 0 for g in icis)

            by_clan[clan].append(
                {
                    "clan": clan,
                    "coda_type": coda_type,
                    "nclicks": nclicks,
                    "year": year,
                    "date": date_str,
                    "ln_dur": ln_dur,
                    "rhythm": rhythm,
                    "fine_grid": fine_grid,
                }
            )
            stats["kept_rows"] += 1

    return dict(by_clan), stats


def avg_ranks(xs: Sequence[float]) -> List[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def pearson(xs: Sequence[float], ys: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return float("nan")
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def spearman(xs: Sequence[float], ys: Sequence[float]) -> float:
    return pearson(avg_ranks(xs), avg_ranks(ys))


def exact_spearman_perm(xs: Sequence[float], ys: Sequence[float], direction: str) -> dict:
    """Exact permutation test over all n! permutations of ys."""
    n = len(xs)
    rx = avg_ranks(xs)
    ry = avg_ranks(ys)
    obs = pearson(rx, ry)

    mx = sum(rx) / n
    my = sum(ry) / n
    cx = [v - mx for v in rx]
    cy = [v - my for v in ry]
    dx = math.sqrt(sum(v * v for v in cx))
    dy = math.sqrt(sum(v * v for v in cy))
    denom = dx * dy

    total = 0
    ge_abs = 0
    one_sided = 0
    tol = 1e-12
    abs_obs = abs(obs)

    for perm in itertools.permutations(cy):
        total += 1
        r = 0.0 if denom == 0.0 else sum(a * b for a, b in zip(cx, perm)) / denom
        if abs(r) >= abs_obs - tol:
            ge_abs += 1
        if direction == "less":
            if r <= obs + tol:
                one_sided += 1
        elif direction == "greater":
            if r >= obs - tol:
                one_sided += 1
        else:
            raise ValueError(f"Unknown direction: {direction}")

    return {
        "n": n,
        "rho": obs,
        "n_perms": total,
        "p_two_sided": ge_abs / total,
        "p_one_sided": one_sided / total,
        "direction": direction,
    }


def quantile_linear(vals: Sequence[float], q: float) -> float:
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return float("nan")
    if n == 1:
        return s[0]
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return s[lo]
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def euclid(a: Sequence[float], b: Sequence[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def summarize_draw(rows: Sequence[dict], min_type_n: int) -> Optional[dict]:
    """Compute repertoire size K and acoustic packing/expansion metrics for one clan draw."""
    groups: Dict[Tuple[str, int], List[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["coda_type"], r["nclicks"])].append(r)

    retained_by_k: Dict[int, List[Tuple[float, Tuple[float, ...]]]] = defaultdict(list)
    all_ln_durs: List[float] = []

    for (_ctype, k), items in groups.items():
        if len(items) < min_type_n:
            continue
        cnt = len(items)
        mean_ln_dur = sum(it["ln_dur"] for it in items) / cnt
        m = k - 1
        mean_rhythm = tuple(
            sum(it["rhythm"][j] for it in items) / cnt for j in range(m)
        )
        retained_by_k[k].append((mean_ln_dur, mean_rhythm))
        all_ln_durs.append(mean_ln_dur)

    K_total = len(all_ln_durs)
    if K_total < 2:
        return None

    # Within-same-nclicks metrics (joint, rhythm-only, duration-only)
    nnd_joint_sum = 0.0
    spread_joint_sum = 0.0
    mpd_joint_sum = 0.0

    nnd_rhythm_sum = 0.0
    spread_rhythm_sum = 0.0

    nnd_dur_k_sum = 0.0
    spread_dur_k_sum = 0.0

    K_paired = 0

    for k, centroids in retained_by_k.items():
        kk = len(centroids)
        if kk < 2:
            continue
        K_paired += kk
        m = k - 1

        joint_vecs = [(c[0], *c[1]) for c in centroids]
        rhythm_vecs = [c[1] for c in centroids]
        dur_vals = [c[0] for c in centroids]

        # Stratum centers
        mu_joint = tuple(sum(v[j] for v in joint_vecs) / kk for j in range(1 + m))
        mu_rhythm = tuple(sum(v[j] for v in rhythm_vecs) / kk for j in range(m))
        mu_dur = sum(dur_vals) / kk

        for i in range(kk):
            best_j = math.inf
            best_r = math.inf
            best_d = math.inf
            pair_j_sum = 0.0
            for j in range(kk):
                if i == j:
                    continue
                dj = euclid(joint_vecs[i], joint_vecs[j])
                dr = euclid(rhythm_vecs[i], rhythm_vecs[j])
                dd = abs(dur_vals[i] - dur_vals[j])
                pair_j_sum += dj
                if dj < best_j:
                    best_j = dj
                if dr < best_r:
                    best_r = dr
                if dd < best_d:
                    best_d = dd

            nnd_joint_sum += best_j
            spread_joint_sum += euclid(joint_vecs[i], mu_joint)
            mpd_joint_sum += pair_j_sum / (kk - 1)

            nnd_rhythm_sum += best_r
            spread_rhythm_sum += euclid(rhythm_vecs[i], mu_rhythm)

            nnd_dur_k_sum += best_d
            spread_dur_k_sum += abs(dur_vals[i] - mu_dur)

    if K_paired == 0:
        return None

    # Overall 1D ln Duration spacing across all K_total retained types
    sorted_durs = sorted(all_ln_durs)
    mean_all_dur = sum(sorted_durs) / K_total
    nnd_dur_overall = 0.0
    for i in range(K_total):
        left = sorted_durs[i] - sorted_durs[i - 1] if i > 0 else math.inf
        right = sorted_durs[i + 1] - sorted_durs[i] if i + 1 < K_total else math.inf
        nnd_dur_overall += min(left, right)
    nnd_dur_overall /= K_total
    spread_dur_overall = sum(abs(x - mean_all_dur) for x in sorted_durs) / K_total
    range_dur_overall = sorted_durs[-1] - sorted_durs[0]

    return {
        "K": float(K_total),
        "K_paired": float(K_paired),
        "mean_NND": nnd_joint_sum / K_paired,
        "mean_Spread": spread_joint_sum / K_paired,
        "mean_MPD": mpd_joint_sum / K_paired,
        "NND_rhythm_only": nnd_rhythm_sum / K_paired,
        "Spread_rhythm_only": spread_rhythm_sum / K_paired,
        "NND_dur_within_k": nnd_dur_k_sum / K_paired,
        "Spread_dur_within_k": spread_dur_k_sum / K_paired,
        "NND_dur_overall": nnd_dur_overall,
        "Spread_dur_overall": spread_dur_overall,
        "Range_dur_overall": range_dur_overall,
    }


def run_rarefaction_analysis(
    by_clan: Dict[str, List[dict]],
    target_n: Optional[int],
    n_draws: int,
    min_type_n: int,
    seed: int,
    min_clan_n_gate: int = 100,
) -> dict:
    clans = sorted(c for c, rows in by_clan.items() if len(rows) >= min_clan_n_gate)
    clan_counts = {c: len(by_clan[c]) for c in clans}
    excluded_clans = {c: len(rows) for c, rows in sorted(by_clan.items()) if c not in clan_counts}

    if len(clans) < 3:
        return {
            "clans": clans,
            "excluded_clans": excluded_clans,
            "clan_counts": clan_counts,
            "error": "Fewer than 3 clans meet minimum count gate",
        }

    metric_keys = [
        "K",
        "K_paired",
        "mean_NND",
        "mean_Spread",
        "mean_MPD",
        "NND_rhythm_only",
        "Spread_rhythm_only",
        "NND_dur_within_k",
        "Spread_dur_within_k",
        "NND_dur_overall",
        "Spread_dur_overall",
        "Range_dur_overall",
    ]

    if target_n is None:
        # Full-sample (unrarefied)
        n_eff = None
        per_clan_means: Dict[str, dict] = {}
        for c in clans:
            s = summarize_draw(by_clan[c], min_type_n=min_type_n)
            if s is None:
                raise RuntimeError(f"Clan {c} had no valid paired strata in full-sample")
            s["valid_draws"] = 1
            per_clan_means[c] = s
        draw_rhos: Dict[str, List[float]] = {}
    else:
        n_eff = min(target_n, min(clan_counts.values()))
        rng = random.Random(seed)
        accum: Dict[str, Dict[str, List[float]]] = {
            c: {k: [] for k in metric_keys} for c in clans
        }
        draw_rhos = {
            "mean_NND": [],
            "mean_Spread": [],
            "mean_MPD": [],
            "NND_rhythm_only": [],
            "Spread_rhythm_only": [],
            "NND_dur_within_k": [],
            "Spread_dur_within_k": [],
            "NND_dur_overall": [],
            "Spread_dur_overall": [],
            "Range_dur_overall": [],
        }
        valid_joint_draws = 0

        for _ in range(n_draws):
            draw_res: Dict[str, Optional[dict]] = {}
            all_ok = True
            for c in clans:
                sample_rows = rng.sample(by_clan[c], n_eff)
                s = summarize_draw(sample_rows, min_type_n=min_type_n)
                draw_res[c] = s
                if s is not None:
                    for mk in metric_keys:
                        accum[c][mk].append(s[mk])
                else:
                    all_ok = False
            if all_ok:
                valid_joint_draws += 1
                ks = [draw_res[c]["K"] for c in clans]  # type: ignore[index]
                for mk in draw_rhos:
                    ys = [draw_res[c][mk] for c in clans]  # type: ignore[index]
                    draw_rhos[mk].append(spearman(ks, ys))

        per_clan_means = {}
        for c in clans:
            n_val = len(accum[c]["K"])
            if n_val == 0:
                raise RuntimeError(f"Clan {c} had 0 valid draws at N_eff={n_eff}")
            per_clan_means[c] = {
                mk: sum(accum[c][mk]) / n_val for mk in metric_keys
            }
            per_clan_means[c]["valid_draws"] = n_val

    ks_mean = [per_clan_means[c]["K"] for c in clans]

    tests_spec = [
        ("mean_NND", "less"),
        ("mean_Spread", "greater"),
        ("mean_MPD", "greater"),
        ("NND_rhythm_only", "less"),
        ("Spread_rhythm_only", "greater"),
        ("NND_dur_within_k", "less"),
        ("Spread_dur_within_k", "greater"),
        ("NND_dur_overall", "less"),
        ("Spread_dur_overall", "greater"),
        ("Range_dur_overall", "greater"),
    ]

    correlations: Dict[str, dict] = {}
    for mk, direction in tests_spec:
        ys_mean = [per_clan_means[c][mk] for c in clans]
        res = exact_spearman_perm(ks_mean, ys_mean, direction=direction)
        if mk in draw_rhos and draw_rhos[mk]:
            res["draw_rho_mean"] = sum(draw_rhos[mk]) / len(draw_rhos[mk])
            res["draw_rho_ci95"] = [
                quantile_linear(draw_rhos[mk], 0.025),
                quantile_linear(draw_rhos[mk], 0.975),
            ]
            res["valid_joint_draws"] = len(draw_rhos[mk])
        correlations[mk] = res

    # LOCO sensitivity on primary metrics (mean_NND, mean_Spread)
    loco: Dict[str, dict] = {}
    for mk, pred_sign in [("mean_NND", -1), ("mean_Spread", 1)]:
        subsets = []
        for idx, drop_clan in enumerate(clans):
            sub_k = [per_clan_means[c]["K"] for j, c in enumerate(clans) if j != idx]
            sub_y = [per_clan_means[c][mk] for j, c in enumerate(clans) if j != idx]
            r_sub = spearman(sub_k, sub_y)
            subsets.append({"dropped_clan": drop_clan, "rho": r_sub})
        rhos = [s["rho"] for s in subsets]
        same_sign = sum(1 for r in rhos if (r < 0 if pred_sign < 0 else r > 0))
        loco[mk] = {
            "subsets": subsets,
            "min_rho": min(rhos),
            "max_rho": max(rhos),
            "n_predicted_sign": same_sign,
            "n_subsets": len(subsets),
        }

    return {
        "target_n": target_n,
        "n_eff": n_eff,
        "n_draws": n_draws if target_n is not None else 1,
        "min_type_n": min_type_n,
        "seed": seed if target_n is not None else None,
        "clans": clans,
        "excluded_clans": excluded_clans,
        "clan_counts": clan_counts,
        "per_clan": per_clan_means,
        "correlations": correlations,
        "loco": loco,
    }


def evaluate_verdict(primary: dict, sens_n300: dict, sens_full: dict) -> dict:
    p_nnd = primary["correlations"]["mean_NND"]
    p_spr = primary["correlations"]["mean_Spread"]
    loco_nnd = primary["loco"]["mean_NND"]
    loco_spr = primary["loco"]["mean_Spread"]

    n300_nnd = sens_n300["correlations"]["mean_NND"]["rho"]
    n300_spr = sens_n300["correlations"]["mean_Spread"]["rho"]
    full_nnd = sens_full["correlations"]["mean_NND"]["rho"]
    full_spr = sens_full["correlations"]["mean_Spread"]["rho"]

    crowding_checks = {
        "primary_rho_le_neg075": p_nnd["rho"] <= -0.75,
        "primary_p_two_sided_le_005": p_nnd["p_two_sided"] <= 0.05,
        "n300_negative": n300_nnd < 0.0,
        "full_sample_negative": full_nnd < 0.0,
        "loco_ge_6_of_7_negative": loco_nnd["n_predicted_sign"] >= 6,
    }
    expansion_checks = {
        "primary_rho_ge_pos075": p_spr["rho"] >= 0.75,
        "primary_p_two_sided_le_005": p_spr["p_two_sided"] <= 0.05,
        "n300_positive": n300_spr > 0.0,
        "full_sample_positive": full_spr > 0.0,
        "loco_ge_6_of_7_positive": loco_spr["n_predicted_sign"] >= 6,
    }

    crowding_support = all(crowding_checks.values())
    expansion_support = all(expansion_checks.values())

    if crowding_support and not expansion_support:
        verdict = "CROWDING"
        destination = "theories/current/clan-acoustic-packing.md"
    elif expansion_support and not crowding_support:
        verdict = "EXPANSION"
        destination = "theories/current/clan-acoustic-packing.md"
    elif crowding_support and expansion_support:
        verdict = "BOTH_OR_MIXED"
        destination = "theories/current/clan-acoustic-packing.md"
    else:
        verdict = "NULL_OR_UNDERPOWERED"
        destination = "theories/failed/clan-acoustic-packing.md"

    return {
        "verdict": verdict,
        "destination": destination,
        "crowding_support": crowding_support,
        "expansion_support": expansion_support,
        "crowding_checks": crowding_checks,
        "expansion_checks": expansion_checks,
    }


def self_test() -> None:
    # 1. Exact Spearman with no ties & with ties
    r_id = spearman([1, 2, 3, 4, 5, 6, 7], [10, 20, 30, 40, 50, 60, 70])
    assert abs(r_id - 1.0) < 1e-12
    r_rev = spearman([1, 2, 3, 4, 5, 6, 7], [70, 60, 50, 40, 30, 20, 10])
    assert abs(r_rev + 1.0) < 1e-12
    perm_id = exact_spearman_perm([1, 2, 3, 4, 5, 6, 7], [10, 20, 30, 40, 50, 60, 70], "greater")
    assert perm_id["n_perms"] == 5040
    assert abs(perm_id["p_two_sided"] - 2 / 5040) < 1e-12
    assert abs(perm_id["p_one_sided"] - 1 / 5040) < 1e-12

    # 2. Toy crowding world: fixed range [0, 1], increasing K types uniformly spaced -> NND shrinks, Spread ~ constant
    toy_crowd: Dict[str, List[dict]] = {}
    for ci, K in enumerate([2, 3, 4, 5, 6, 7, 8]):
        cname = f"C{ci}"
        rows = []
        for t in range(K):
            val = t / (K - 1)
            for _ in range(20):
                rows.append(
                    {
                        "clan": cname,
                        "coda_type": f"T{t}",
                        "nclicks": 4,
                        "year": 2000,
                        "ln_dur": val,
                        "rhythm": (0.3, 0.3, 0.4),
                        "fine_grid": True,
                    }
                )
        toy_crowd[cname] = rows
    res_c = run_rarefaction_analysis(toy_crowd, target_n=None, n_draws=1, min_type_n=5, seed=SEED, min_clan_n_gate=10)
    assert abs(res_c["correlations"]["mean_NND"]["rho"] + 1.0) < 1e-12

    # 3. Toy expansion world: fixed step 0.2, increasing K -> NND constant (0.2), Spread increases monotonically
    toy_exp: Dict[str, List[dict]] = {}
    for ci, K in enumerate([2, 3, 4, 5, 6, 7, 8]):
        cname = f"E{ci}"
        rows = []
        for t in range(K):
            val = 0.2 * t
            for _ in range(20):
                rows.append(
                    {
                        "clan": cname,
                        "coda_type": f"T{t}",
                        "nclicks": 4,
                        "year": 2000,
                        "ln_dur": val,
                        "rhythm": (0.3, 0.3, 0.4),
                        "fine_grid": True,
                    }
                )
        toy_exp[cname] = rows
    res_e = run_rarefaction_analysis(toy_exp, target_n=None, n_draws=1, min_type_n=5, seed=SEED, min_clan_n_gate=10)
    assert abs(res_e["correlations"]["mean_Spread"]["rho"] - 1.0) < 1e-12
    print("SELF_TEST_PASS")


def compute_date_coverage(by_clan: Dict[str, List[dict]]) -> Dict[str, dict]:
    """Post-hoc per-clan date coverage and dominant-date concentration summary."""
    out: Dict[str, dict] = {}
    for clan in sorted(by_clan):
        rows = by_clan[clan]
        date_counts: Dict[str, int] = defaultdict(int)
        years: List[int] = []
        for r in rows:
            date_counts[r["date"]] += 1
            years.append(r["year"])
        dom_date, dom_count = min(
            date_counts.items(), key=lambda kv: (-kv[1], kv[0])
        )
        total = len(rows)
        out[clan] = {
            "eligible_codas": total,
            "unique_dates": len(date_counts),
            "year_min": min(years),
            "year_max": max(years),
            "dominant_date": dom_date,
            "dominant_date_codas": dom_count,
            "dominant_date_share": dom_count / total,
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-path", default=DEFAULT_DATA_PATH)
    ap.add_argument("--out", default=DEFAULT_OUT_PATH)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    by_clan, hygiene = load_s02(args.data_path)

    primary = run_rarefaction_analysis(by_clan, target_n=500, n_draws=200, min_type_n=5, seed=SEED)
    sens_n300 = run_rarefaction_analysis(by_clan, target_n=300, n_draws=200, min_type_n=5, seed=SEED)
    sens_min10 = run_rarefaction_analysis(by_clan, target_n=500, n_draws=200, min_type_n=10, seed=SEED)
    sens_full = run_rarefaction_analysis(by_clan, target_n=None, n_draws=1, min_type_n=5, seed=SEED)

    by_clan_post1993 = {
        c: [r for r in rows if r["year"] >= 1994] for c, rows in by_clan.items()
    }
    sens_post1993 = run_rarefaction_analysis(
        by_clan_post1993, target_n=500, n_draws=200, min_type_n=5, seed=SEED, min_clan_n_gate=100
    )

    by_clan_fine = {
        c: [r for r in rows if r["fine_grid"]] for c, rows in by_clan.items()
    }
    sens_fine_grid = run_rarefaction_analysis(
        by_clan_fine, target_n=500, n_draws=200, min_type_n=5, seed=SEED, min_clan_n_gate=100
    )

    decision = evaluate_verdict(primary, sens_n300, sens_full)

    # Post-hoc date-coverage audit & dominant-date omission sensitivity (PR #4561 review)
    date_coverage = compute_date_coverage(by_clan)
    dom_clan = "REG"
    dom_date = "2000-04-09"
    by_clan_no_reg_dom = {
        c: [r for r in rows if not (c == dom_clan and r["date"] == dom_date)]
        for c, rows in by_clan.items()
    }
    omitted_codas = len(by_clan[dom_clan]) - len(by_clan_no_reg_dom[dom_clan])
    post_hoc_omit_reg_dom = run_rarefaction_analysis(
        by_clan_no_reg_dom, target_n=500, n_draws=200, min_type_n=5, seed=SEED
    )
    post_hoc_omit_reg_dom["omitted_clan"] = dom_clan
    post_hoc_omit_reg_dom["omitted_date"] = dom_date
    post_hoc_omit_reg_dom["omitted_codas"] = omitted_codas

    payload = {
        "experiment": "clan-acoustic-packing",
        "frozen_plan_commit": "a835006a81",
        "input": {
            "source_id": "S02",
            "filename": os.path.basename(args.data_path),
            "sha256": EXPECTED_SHA256,
        },
        "hygiene": hygiene,
        "decision": decision,
        "primary_n500_min5": primary,
        "sensitivities": {
            "rarefaction_n300_min5": sens_n300,
            "rarefaction_n500_min10": sens_min10,
            "full_sample_min5": sens_full,
            "post_1993_min5": sens_post1993,
            "fine_grid_min5": sens_fine_grid,
        },
        "post_hoc": {
            "note": (
                "Post-hoc date-coverage audit and REG dominant-date (2000-04-09) omission "
                "sensitivity requested in PR #4561 review; not part of the pre-registered decision gate."
            ),
            "date_coverage": date_coverage,
            "omit_reg_dominant_date_n500_min5": post_hoc_omit_reg_dom,
        },
    }

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=True)
        f.write("\n")

    print(
        f"DONE verdict={decision['verdict']} "
        f"rho_NND={primary['correlations']['mean_NND']['rho']:.4f} "
        f"(p2={primary['correlations']['mean_NND']['p_two_sided']:.4f}) "
        f"rho_Spread={primary['correlations']['mean_Spread']['rho']:.4f} "
        f"(p2={primary['correlations']['mean_Spread']['p_two_sided']:.4f}) "
        f"post_hoc_no_REG_2000-04-09_rho_Spread={post_hoc_omit_reg_dom['correlations']['mean_Spread']['rho']:.4f}"
    )


if __name__ == "__main__":
    main()
