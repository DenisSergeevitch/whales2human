#!/usr/bin/env python3
"""Score fixed-ms vs fixed-% click-timing tolerance on S03 (2023 Galapagos).

Standard-library only. Implements the frozen plan in
experiments/weber-galapagos/plan.md (cross-ocean follow-up to T-1427, T-1843, and T-2124).
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import re
import statistics
import sys
from collections import defaultdict, deque
from pathlib import Path

S03_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
COMPACT_YMD_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})$")
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
RHYTHM_TOL = 0.12
MIN_GROUP_CALLS = 5
EVEN_RATIO = 1.3
BOOT_B = 1000
SEED = 20261225
LOG_2PI = math.log(2.0 * math.pi)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def parse_compact_ymd(s: str | None) -> str | None:
    m = COMPACT_YMD_RE.match((s or "").strip())
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def connected_components_rhythm(calls_ms: list[list[float]], tol: float = RHYTHM_TOL) -> list[list[list[float]]]:
    """Order-invariant connected components on relative ICI vectors (L_inf <= tol)."""
    n = len(calls_ms)
    rels = []
    for g in calls_ms:
        s = sum(g)
        rels.append([v / s for v in g])

    visited = [False] * n
    comps: list[list[list[float]]] = []
    for i in range(n):
        if visited[i]:
            continue
        visited[i] = True
        q = deque([i])
        members = [i]
        while q:
            u = q.popleft()
            ru = rels[u]
            for v in range(n):
                if not visited[v]:
                    if max(abs(a - b) for a, b in zip(ru, rels[v])) <= tol:
                        visited[v] = True
                        q.append(v)
                        members.append(v)
        comps.append([calls_ms[idx] for idx in members])
    return comps


def build_group_record(date: str, nc: int, cluster_id: int, calls: list[list[float]]) -> dict:
    n = len(calls)
    m = nc - 1
    df_scale = m / (m - 1)
    col_sums = [sum(c[k] for c in calls) for k in range(m)]
    mean_gaps = [s / n for s in col_sums]
    ratio = max(mean_gaps) / min(mean_gaps)
    is_even = ratio < EVEN_RATIO

    preds: list[float] = []
    r2s: list[float] = []
    abs_rs: list[float] = []
    pos_sq = [0.0] * m
    for c in calls:
        loo = [(col_sums[k] - c[k]) / (n - 1) for k in range(m)]
        scale = sum(c) / sum(loo)
        for k in range(m):
            p = scale * loo[k]
            res = c[k] - p
            preds.append(p)
            r2 = df_scale * res * res
            r2s.append(r2)
            abs_rs.append(abs(res))
            pos_sq[k] += r2

    rms_ms = math.sqrt(sum(r2s) / len(r2s))
    mad_ms = 1.4826 * statistics.median(abs_rs)
    pos_rms_ms = [math.sqrt(pos_sq[k] / n) for k in range(m)]

    return {
        "date": date,
        "nc": nc,
        "cluster_id": cluster_id,
        "n": n,
        "m": m,
        "mean_gap": sum(mean_gaps) / m,
        "mean_gaps": mean_gaps,
        "ratio": ratio,
        "is_even": is_even,
        "rms_ms": rms_ms,
        "mad_ms": mad_ms,
        "pos_rms_ms": pos_rms_ms,
        "preds": preds,
        "r2s": r2s,
    }


def load_groups(
    path: Path, min_nc: int, max_nc: int, clustered: bool, tol: float = RHYTHM_TOL
) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S03_SHA:
        raise ValueError("S03 SHA-256 mismatch")

    stats = defaultdict(int)
    seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    by_date_nc: dict[tuple[str, int], list[list[float]]] = defaultdict(list)

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        ici_cols = sorted(
            (int(c[3:]), c) for c in fields if c.startswith("ICI") and c[3:].isdigit()
        )
        for r in reader:
            stats["total_rows"] += 1
            iso = parse_compact_ymd(r.get("date"))
            if iso is None:
                stats["drop_bad_date"] += 1
                continue

            non_empty_ks: list[int] = []
            raw_vals: list[str] = []
            for k, col in ici_cols:
                s = (r.get(col) or "").strip()
                if s != "":
                    non_empty_ks.append(k)
                    raw_vals.append(s)
            if not non_empty_ks or non_empty_ks != list(range(1, len(non_empty_ks) + 1)):
                stats["drop_bad_gap"] += 1
                continue

            nc = len(non_empty_ks) + 1
            if nc < min_nc or nc > max_nc:
                stats["drop_nc_range"] += 1
                continue

            gaps_s: list[float] = []
            ok = True
            for s in raw_vals:
                v = parse_float(s)
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps_s.append(v)
            if not ok:
                stats["drop_bad_gap"] += 1
                continue

            dkey = (iso, nc)
            if any(max(abs(a - b) for a, b in zip(gaps_s, prev)) <= DUP_TOL_S for prev in seen[dkey]):
                stats["drop_dup"] += 1
                continue
            seen[dkey].append(gaps_s)
            by_date_nc[dkey].append([g * 1000.0 for g in gaps_s])
            stats["eligible_calls"] += 1

    groups: list[dict] = []
    for (iso, nc), calls in sorted(by_date_nc.items()):
        parts = connected_components_rhythm(calls, tol) if clustered else [calls]
        for cid, part in enumerate(parts):
            if len(part) < MIN_GROUP_CALLS:
                stats["small_group_calls"] += len(part)
                continue
            groups.append(build_group_record(iso, nc, cid, part))
            stats["kept_groups"] += 1
            stats["kept_calls"] += len(part)

    return groups, dict(stats)


def fit_power_law(preds: list[float], r2s: list[float]) -> tuple[float, float]:
    n = len(preds)
    log_u = [math.log(p / 200.0) for p in preds]
    mean_lu = sum(log_u) / n

    def nll_for_beta(beta: float) -> tuple[float, float]:
        two_b = 2.0 * beta
        s = sum(r2 * math.exp(-two_b * lu) for lu, r2 in zip(log_u, r2s))
        a2 = max(s / n, 1e-12)
        return 0.5 * (LOG_2PI + math.log(a2) + two_b * mean_lu + 1.0), math.sqrt(a2)

    best_b = 0.0
    best_v = float("inf")
    for i in range(-10, 41):
        b = i * 0.05
        v, _ = nll_for_beta(b)
        if v < best_v:
            best_v, best_b = v, b

    lo, hi = best_b - 0.05, best_b + 0.05
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc, _ = nll_for_beta(c)
    fd, _ = nll_for_beta(d)
    for _ in range(35):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc, _ = nll_for_beta(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd, _ = nll_for_beta(d)
    beta = 0.5 * (lo + hi)
    _, a = nll_for_beta(beta)
    return a, beta


def pos_slope_uneven(groups: list[dict]) -> float | None:
    slopes: list[float] = []
    for g in groups:
        if g["is_even"]:
            continue
        xs = [math.log(v) for v in g["mean_gaps"]]
        ys = [math.log(max(v, 1e-6)) for v in g["pos_rms_ms"]]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx <= 1e-12:
            continue
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        slopes.append(sxy / sxx)
    return sum(slopes) / len(slopes) if slopes else None


def _lodo_date_nlls(
    groups: list[dict],
) -> tuple[list[str], dict[str, tuple[float, float, float, int]], list[float]] | None:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for g in groups:
        by_date[g["date"]].append(g)
    dates = sorted(by_date)
    if len(dates) < 5:
        return None

    date_nlls: dict[str, tuple[float, float, float, int]] = {}
    betas: list[float] = []

    for d_hold in dates:
        tr_p: list[float] = []
        tr_r2: list[float] = []
        for d, gs in by_date.items():
            if d == d_hold:
                continue
            for g in gs:
                tr_p.extend(g["preds"])
                tr_r2.extend(g["r2s"])
        n_tr = len(tr_p)
        sig_ms2 = max(sum(tr_r2) / n_tr, 1e-12)
        c_pct2 = max(sum(r2 / (p * p) for p, r2 in zip(tr_p, tr_r2)) / n_tr, 1e-12)
        a_fit, b_fit = fit_power_law(tr_p, tr_r2)
        betas.append(b_fit)

        te_p: list[float] = []
        te_r2: list[float] = []
        for g in by_date[d_hold]:
            te_p.extend(g["preds"])
            te_r2.extend(g["r2s"])

        s_ms = s_pct = s_fit = 0.0
        log_ms = math.log(sig_ms2)
        log_c = math.log(c_pct2)
        a_fit2 = max(a_fit * a_fit, 1e-12)
        for p, r2 in zip(te_p, te_r2):
            s_ms += 0.5 * (LOG_2PI + log_ms + r2 / sig_ms2)
            v_pct = max(c_pct2 * p * p, 1e-12)
            s_pct += 0.5 * (LOG_2PI + log_c + 2.0 * math.log(p) + r2 / v_pct)
            v_fit = max(a_fit2 * ((p / 200.0) ** (2.0 * b_fit)), 1e-12)
            s_fit += 0.5 * (LOG_2PI + math.log(v_fit) + r2 / v_fit)

        date_nlls[d_hold] = (s_ms, s_pct, s_fit, len(te_p))

    return dates, date_nlls, betas


def eval_subset(groups: list[dict]) -> dict | None:
    lodo = _lodo_date_nlls(groups)
    if lodo is None:
        return None
    dates, date_nlls, betas = lodo

    tot_ms = sum(v[0] for v in date_nlls.values())
    tot_pct = sum(v[1] for v in date_nlls.values())
    tot_fit = sum(v[2] for v in date_nlls.values())
    tot_gaps = sum(v[3] for v in date_nlls.values())

    nll_ms = tot_ms / tot_gaps
    nll_pct = tot_pct / tot_gaps
    nll_fit = tot_fit / tot_gaps
    delta = nll_pct - nll_ms

    eq_deltas = [(date_nlls[d][1] - date_nlls[d][0]) / date_nlls[d][3] for d in dates]
    eq_mean = sum(eq_deltas) / len(eq_deltas)
    dates_favour_ms = sum(1 for v in eq_deltas if v > 0)

    rng = random.Random(SEED)
    boots: list[float] = []
    nd = len(dates)
    for _ in range(BOOT_B):
        b_ms = b_pct = 0.0
        b_g = 0
        for _ in range(nd):
            d = dates[rng.randrange(nd)]
            sm, sp, _sf, ng = date_nlls[d]
            b_ms += sm
            b_pct += sp
            b_g += ng
        boots.append((b_pct - b_ms) / b_g)
    boots.sort()
    ci_lo = boots[int(0.025 * BOOT_B)]
    ci_hi = boots[int(0.975 * BOOT_B)]

    return {
        "dates": nd,
        "groups": len(groups),
        "calls": sum(g["n"] for g in groups),
        "gaps": tot_gaps,
        "nll_ms": round(nll_ms, 5),
        "nll_pct": round(nll_pct, 5),
        "nll_fit": round(nll_fit, 5),
        "delta_nll_pct_minus_ms": round(delta, 5),
        "boot_ci95": [round(ci_lo, 5), round(ci_hi, 5)],
        "equal_date_delta_nll": round(eq_mean, 5),
        "dates_favour_ms": dates_favour_ms,
        "median_beta_fit": round(statistics.median(betas), 4),
        "median_rms_ms": round(statistics.median(g["rms_ms"] for g in groups), 2),
        "median_mad_ms": round(statistics.median(g["mad_ms"] for g in groups), 2),
        "pos_beta_uneven": (None if (pb := pos_slope_uneven(groups)) is None else round(pb, 4)),
    }


def eval_fit_vs_pct(groups: list[dict]) -> dict | None:
    """Post-hoc LODO NLL difference (M_fit - M_pct) and 95% date-cluster bootstrap CI."""
    lodo = _lodo_date_nlls(groups)
    if lodo is None:
        return None
    dates, date_nlls, _betas = lodo

    tot_pct = sum(v[1] for v in date_nlls.values())
    tot_fit = sum(v[2] for v in date_nlls.values())
    tot_gaps = sum(v[3] for v in date_nlls.values())
    nll_pct = tot_pct / tot_gaps
    nll_fit = tot_fit / tot_gaps
    delta = nll_fit - nll_pct

    eq_deltas = [(date_nlls[d][2] - date_nlls[d][1]) / date_nlls[d][3] for d in dates]
    eq_mean = sum(eq_deltas) / len(eq_deltas)
    dates_favour_fit = sum(1 for v in eq_deltas if v < 0)

    rng = random.Random(SEED)
    boots: list[float] = []
    nd = len(dates)
    for _ in range(BOOT_B):
        b_pct = b_fit = 0.0
        b_g = 0
        for _ in range(nd):
            d = dates[rng.randrange(nd)]
            _sm, sp, sf, ng = date_nlls[d]
            b_pct += sp
            b_fit += sf
            b_g += ng
        boots.append((b_fit - b_pct) / b_g)
    boots.sort()
    ci_lo = boots[int(0.025 * BOOT_B)]
    ci_hi = boots[int(0.975 * BOOT_B)]

    return {
        "dates": nd,
        "gaps": tot_gaps,
        "nll_fit": round(nll_fit, 5),
        "nll_pct": round(nll_pct, 5),
        "delta_nll_fit_minus_pct": round(delta, 5),
        "boot_ci95": [round(ci_lo, 5), round(ci_hi, 5)],
        "equal_date_delta_nll_fit_minus_pct": round(eq_mean, 5),
        "dates_favour_fit": dates_favour_fit,
    }


POSTHOC_TOLS = (0.06, 0.08, 0.10, 0.12, 0.15)


def main() -> int:
    ap = argparse.ArgumentParser(description="Score Weber's law on S03 (2023 Galapagos).")
    ap.add_argument("--s03", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    g_all_c, stats_all_c = load_groups(args.s03, 4, 10, clustered=True)
    g_5_10_c, _ = load_groups(args.s03, 5, 10, clustered=True)
    g_4_c, _ = load_groups(args.s03, 4, 4, clustered=True)
    g_all_u, stats_all_u = load_groups(args.s03, 4, 10, clustered=False)

    subsets = {
        "ALL_4_10_CLUSTER": eval_subset(g_all_c),
        "NC_5_10_CLUSTER": eval_subset(g_5_10_c),
        "NC_4_CLUSTER": eval_subset(g_4_c),
        "ALL_4_10_UNCLUSTERED": eval_subset(g_all_u),
        "EVEN_CLUSTER": eval_subset([g for g in g_all_c if g["is_even"]]),
        "UNEVEN_CLUSTER": eval_subset([g for g in g_all_c if not g["is_even"]]),
    }

    prim = subsets["ALL_4_10_CLUSTER"]
    if prim is None:
        verdict = "INSUFFICIENT_DATES"
    else:
        d = prim["delta_nll_pct_minus_ms"]
        lo, hi = prim["boot_ci95"]
        if d > 0.02 and lo > 0.0:
            verdict = "FIXED_MS"
        elif d < -0.02 and hi < 0.0:
            verdict = "FIXED_PCT"
        else:
            verdict = "MIXED_OR_TIE"

    rhythm_tol_sensitivity: dict[str, dict | None] = {}
    for tol in POSTHOC_TOLS:
        g_tol, _ = load_groups(args.s03, 4, 10, clustered=True, tol=tol)
        rhythm_tol_sensitivity[f"{tol:.2f}"] = eval_subset(g_tol)

    posthoc = {
        "fit_vs_pct_all_4_10_cluster": eval_fit_vs_pct(g_all_c),
        "rhythm_tol_sensitivity": rhythm_tol_sensitivity,
        "drop_2023_05_02": eval_subset([g for g in g_all_c if g["date"] != "2023-05-02"]),
    }

    out = {
        "input_sha256": S03_SHA,
        "verdict": verdict,
        "hygiene_clustered": stats_all_c,
        "hygiene_unclustered": stats_all_u,
        "subsets": subsets,
        "posthoc": posthoc,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Verdict: {verdict}")
    for name, res in subsets.items():
        if res is None:
            print(f"  {name}: insufficient dates (< 5)")
        else:
            print(
                f"  {name}: dates={res['dates']} groups={res['groups']} calls={res['calls']} "
                f"gaps={res['gaps']} dNLL={res['delta_nll_pct_minus_ms']:+.5f} "
                f"CI={res['boot_ci95']} beta={res['median_beta_fit']} pos_beta={res['pos_beta_uneven']}"
            )
    fvp = posthoc["fit_vs_pct_all_4_10_cluster"]
    if fvp is not None:
        print(
            f"  [posthoc] M_fit - M_pct (ALL_4_10_CLUSTER): "
            f"{fvp['delta_nll_fit_minus_pct']:+.5f} CI={fvp['boot_ci95']}"
        )
    for tol_k, res in rhythm_tol_sensitivity.items():
        if res is not None:
            print(
                f"  [posthoc] tol={tol_k}: dates={res['dates']} groups={res['groups']} "
                f"calls={res['calls']} dNLL={res['delta_nll_pct_minus_ms']:+.5f} CI={res['boot_ci95']}"
            )
    d_drop = posthoc["drop_2023_05_02"]
    if d_drop is not None:
        print(
            f"  [posthoc] drop_2023_05_02: dates={d_drop['dates']} groups={d_drop['groups']} "
            f"calls={d_drop['calls']} dNLL={d_drop['delta_nll_pct_minus_ms']:+.5f} CI={d_drop['boot_ci95']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
