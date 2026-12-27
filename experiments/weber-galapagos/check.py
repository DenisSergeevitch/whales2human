#!/usr/bin/env python3
"""Independent stdlib verification for experiments/weber-galapagos/results.json.

Zero imports from score.py. Independently verifies SHA-256, row hygiene,
connected-component rhythm clustering, LODO Gaussian NLLs (M_ms, M_pct, M_fit),
date-cluster bootstrap 95% CIs, median RMS/MAD scatter, and uneven pos_beta.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
TWO_PI = 2.0 * math.pi


def verify_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_ymd8(raw: str) -> str | None:
    s = raw.strip()
    if len(s) != 8 or not s.isdigit():
        return None
    try:
        return datetime.date(int(s[:4]), int(s[4:6]), int(s[6:8])).isoformat()
    except ValueError:
        return None


def cluster_union_find(calls_ms: list[list[float]], tol: float = 0.12) -> list[list[list[float]]]:
    """Independent Union-Find implementation of relative-ICI L_inf <= tol components."""
    n = len(calls_ms)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    rels = [[v / sum(c) for v in c] for c in calls_ms]
    for i in range(n):
        ri = rels[i]
        for j in range(i + 1, n):
            rj = rels[j]
            if max(abs(a - b) for a, b in zip(ri, rj)) <= tol:
                union(i, j)

    buckets: dict[int, list[list[float]]] = defaultdict(list)
    for i in range(n):
        buckets[find(i)].append(calls_ms[i])
    return list(buckets.values())


def load_s03_groups(path: Path, lo_nc: int, hi_nc: int, do_cluster: bool, tol: float = 0.12) -> list[dict]:
    seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    grouped: dict[tuple[str, int], list[list[float]]] = defaultdict(list)

    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.DictReader(fh)
        cols = sorted(
            (int(name[3:]), name)
            for name in (rdr.fieldnames or [])
            if name.startswith("ICI") and name[3:].isdigit()
        )
        for row in rdr:
            d = parse_ymd8(row.get("date") or "")
            if d is None:
                continue
            ks: list[int] = []
            vals: list[float] = []
            bad = False
            for k, cname in cols:
                cell = (row.get(cname) or "").strip()
                if not cell:
                    continue
                try:
                    v = float(cell)
                except ValueError:
                    bad = True
                    break
                if not math.isfinite(v) or v < 0.015:
                    bad = True
                    break
                ks.append(k)
                vals.append(v)
            if bad or not ks or ks != list(range(1, len(ks) + 1)):
                continue
            nc = len(vals) + 1
            if nc < lo_nc or nc > hi_nc:
                continue
            key = (d, nc)
            if any(max(abs(x - y) for x, y in zip(vals, prev)) <= 0.002 for prev in seen[key]):
                continue
            seen[key].append(vals)
            grouped[key].append([v * 1000.0 for v in vals])

    out: list[dict] = []
    for (d, nc), calls in sorted(grouped.items()):
        parts = cluster_union_find(calls, tol) if do_cluster else [calls]
        for part in parts:
            n = len(part)
            if n < 5:
                continue
            m = nc - 1
            means = [sum(c[k] for c in part) / n for k in range(m)]
            ratio = max(means) / min(means)
            preds: list[float] = []
            r2s: list[float] = []
            abs_r: list[float] = []
            pos_sq = [0.0] * m
            for idx, c in enumerate(part):
                others = [part[j] for j in range(n) if j != idx]
                tmpl = [sum(o[k] for o in others) / (n - 1) for k in range(m)]
                fac = sum(c) / sum(tmpl)
                for k in range(m):
                    p = fac * tmpl[k]
                    err = c[k] - p
                    r2 = (m / (m - 1)) * err * err
                    preds.append(p)
                    r2s.append(r2)
                    abs_r.append(abs(err))
                    pos_sq[k] += r2
            out.append({
                "date": d,
                "n": n,
                "means": means,
                "uneven": ratio >= 1.3,
                "rms": math.sqrt(sum(r2s) / len(r2s)),
                "mad": 1.4826 * statistics.median(abs_r),
                "pos_rms": [math.sqrt(v / n) for v in pos_sq],
                "preds": preds,
                "r2s": r2s,
            })
    return out


def mle_power(preds: list[float], r2s: list[float]) -> tuple[float, float]:
    n = len(preds)
    lu = [math.log(p / 200.0) for p in preds]
    mlu = sum(lu) / n

    def obj(b: float) -> tuple[float, float]:
        a2 = max(sum(r * math.exp(-2.0 * b * x) for x, r in zip(lu, r2s)) / n, 1e-12)
        return 0.5 * (math.log(TWO_PI) + math.log(a2) + 2.0 * b * mlu + 1.0), math.sqrt(a2)

    best_b = min((i * 0.05 for i in range(-10, 41)), key=lambda b: obj(b)[0])
    lo, hi = best_b - 0.05, best_b + 0.05
    for _ in range(45):
        m1 = lo + (hi - lo) / 3.0
        m2 = hi - (hi - lo) / 3.0
        if obj(m1)[0] < obj(m2)[0]:
            hi = m2
        else:
            lo = m1
    b_opt = 0.5 * (lo + hi)
    _, a_opt = obj(b_opt)
    return a_opt, b_opt


def _lodo_per_date(groups: list[dict]) -> tuple[list[str], dict[str, tuple[float, float, float, int]], list[float]] | None:
    by_d: dict[str, list[dict]] = defaultdict(list)
    for g in groups:
        by_d[g["date"]].append(g)
    dates = sorted(by_d)
    if len(dates) < 5:
        return None

    per_date: dict[str, tuple[float, float, float, int]] = {}
    betas: list[float] = []
    for hold in dates:
        tr_p = [p for d in dates if d != hold for g in by_d[d] for p in g["preds"]]
        tr_r = [r for d in dates if d != hold for g in by_d[d] for r in g["r2s"]]
        s2 = max(sum(tr_r) / len(tr_r), 1e-12)
        c2 = max(sum(r / (p * p) for p, r in zip(tr_p, tr_r)) / len(tr_r), 1e-12)
        a_f, b_f = mle_power(tr_p, tr_r)
        betas.append(b_f)

        te_p = [p for g in by_d[hold] for p in g["preds"]]
        te_r = [r for g in by_d[hold] for r in g["r2s"]]
        l_ms = sum(0.5 * (math.log(TWO_PI * s2) + r / s2) for r in te_r)
        l_pc = sum(0.5 * (math.log(TWO_PI * max(c2 * p * p, 1e-12)) + r / max(c2 * p * p, 1e-12)) for p, r in zip(te_p, te_r))
        l_ft = sum(
            0.5 * (math.log(TWO_PI * max(a_f * a_f * (p / 200.0) ** (2.0 * b_f), 1e-12))
                   + r / max(a_f * a_f * (p / 200.0) ** (2.0 * b_f), 1e-12))
            for p, r in zip(te_p, te_r)
        )
        per_date[hold] = (l_ms, l_pc, l_ft, len(te_p))
    return dates, per_date, betas


def evaluate(groups: list[dict]) -> dict | None:
    lodo = _lodo_per_date(groups)
    if lodo is None:
        return None
    dates, per_date, betas = lodo

    gaps = sum(v[3] for v in per_date.values())
    nll_ms = sum(v[0] for v in per_date.values()) / gaps
    nll_pct = sum(v[1] for v in per_date.values()) / gaps
    nll_fit = sum(v[2] for v in per_date.values()) / gaps
    eq_ds = [(per_date[d][1] - per_date[d][0]) / per_date[d][3] for d in dates]

    rng = random.Random(20261225)
    boots = sorted(
        (lambda picks: (sum(per_date[d][1] for d in picks) - sum(per_date[d][0] for d in picks)) / sum(per_date[d][3] for d in picks))(
            [dates[rng.randrange(len(dates))] for _ in range(len(dates))]
        )
        for _ in range(1000)
    )

    slopes = []
    for g in groups:
        if not g["uneven"]:
            continue
        xs = [math.log(v) for v in g["means"]]
        ys = [math.log(max(v, 1e-6)) for v in g["pos_rms"]]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx > 1e-12:
            slopes.append(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx)

    return {
        "dates": len(dates),
        "groups": len(groups),
        "calls": sum(g["n"] for g in groups),
        "gaps": gaps,
        "nll_ms": round(nll_ms, 5),
        "nll_pct": round(nll_pct, 5),
        "nll_fit": round(nll_fit, 5),
        "delta_nll_pct_minus_ms": round(nll_pct - nll_ms, 5),
        "boot_ci95": [round(boots[25], 5), round(boots[975], 5)],
        "equal_date_delta_nll": round(sum(eq_ds) / len(eq_ds), 5),
        "dates_favour_ms": sum(1 for v in eq_ds if v > 0),
        "median_beta_fit": round(statistics.median(betas), 4),
        "median_rms_ms": round(statistics.median(g["rms"] for g in groups), 2),
        "median_mad_ms": round(statistics.median(g["mad"] for g in groups), 2),
        "pos_beta_uneven": (None if not slopes else round(sum(slopes) / len(slopes), 4)),
    }


def evaluate_fit_vs_pct(groups: list[dict]) -> dict | None:
    lodo = _lodo_per_date(groups)
    if lodo is None:
        return None
    dates, per_date, _betas = lodo

    gaps = sum(v[3] for v in per_date.values())
    nll_pct = sum(v[1] for v in per_date.values()) / gaps
    nll_fit = sum(v[2] for v in per_date.values()) / gaps
    eq_ds = [(per_date[d][2] - per_date[d][1]) / per_date[d][3] for d in dates]

    rng = random.Random(20261225)
    boots = sorted(
        (lambda picks: (sum(per_date[d][2] for d in picks) - sum(per_date[d][1] for d in picks)) / sum(per_date[d][3] for d in picks))(
            [dates[rng.randrange(len(dates))] for _ in range(len(dates))]
        )
        for _ in range(1000)
    )

    return {
        "dates": len(dates),
        "gaps": gaps,
        "nll_fit": round(nll_fit, 5),
        "nll_pct": round(nll_pct, 5),
        "delta_nll_fit_minus_pct": round(nll_fit - nll_pct, 5),
        "boot_ci95": [round(boots[25], 5), round(boots[975], 5)],
        "equal_date_delta_nll_fit_minus_pct": round(sum(eq_ds) / len(eq_ds), 5),
        "dates_favour_fit": sum(1 for v in eq_ds if v < 0),
    }


def _assert_subset_equal(label: str, rec: dict | None, val: dict | None) -> None:
    if val is None:
        assert rec is None, f"{label}: expected None, got {rec}"
        return
    assert rec is not None, f"{label}: unexpected None"
    for field in ("dates", "groups", "calls", "gaps", "dates_favour_ms"):
        assert rec[field] == val[field], f"{label}.{field}: {rec[field]} != {val[field]}"
    for field in ("nll_ms", "nll_pct", "nll_fit", "delta_nll_pct_minus_ms", "equal_date_delta_nll", "median_beta_fit", "median_rms_ms", "median_mad_ms"):
        assert abs(rec[field] - val[field]) <= 1e-4, f"{label}.{field}: {rec[field]} != {val[field]}"
    for i in (0, 1):
        assert abs(rec["boot_ci95"][i] - val["boot_ci95"][i]) <= 1e-4, f"{label}.boot_ci95[{i}]"
    if val["pos_beta_uneven"] is None:
        assert rec["pos_beta_uneven"] is None
    else:
        assert abs(rec["pos_beta_uneven"] - val["pos_beta_uneven"]) <= 1e-4


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent check for experiments/weber-galapagos.")
    ap.add_argument("--s03", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().with_name("results.json"))
    args = ap.parse_args()

    sha = verify_sha(args.s03)
    assert sha == EXPECTED_SHA, f"SHA mismatch: {sha}"
    recorded = json.loads(args.results.read_text(encoding="utf-8"))
    assert recorded["input_sha256"] == EXPECTED_SHA

    g_all_c = load_s03_groups(args.s03, 4, 10, True)
    recomputed = {
        "ALL_4_10_CLUSTER": evaluate(g_all_c),
        "NC_5_10_CLUSTER": evaluate(load_s03_groups(args.s03, 5, 10, True)),
        "NC_4_CLUSTER": evaluate(load_s03_groups(args.s03, 4, 4, True)),
        "ALL_4_10_UNCLUSTERED": evaluate(load_s03_groups(args.s03, 4, 10, False)),
        "EVEN_CLUSTER": evaluate([g for g in g_all_c if not g["uneven"]]),
        "UNEVEN_CLUSTER": evaluate([g for g in g_all_c if g["uneven"]]),
    }

    for key, val in recomputed.items():
        _assert_subset_equal(key, recorded["subsets"][key], val)

    prim = recomputed["ALL_4_10_CLUSTER"]
    assert prim is not None
    expected_verdict = (
        "FIXED_MS" if prim["delta_nll_pct_minus_ms"] > 0.02 and prim["boot_ci95"][0] > 0.0
        else "FIXED_PCT" if prim["delta_nll_pct_minus_ms"] < -0.02 and prim["boot_ci95"][1] < 0.0
        else "MIXED_OR_TIE"
    )
    assert recorded["verdict"] == expected_verdict, f"Verdict mismatch: {recorded['verdict']} != {expected_verdict}"

    # Verify post-hoc sensitivities
    posthoc = recorded["posthoc"]
    fvp_val = evaluate_fit_vs_pct(g_all_c)
    fvp_rec = posthoc["fit_vs_pct_all_4_10_cluster"]
    assert fvp_val is not None and fvp_rec is not None
    for field in ("dates", "gaps", "dates_favour_fit"):
        assert fvp_rec[field] == fvp_val[field], f"posthoc.fit_vs_pct.{field}: {fvp_rec[field]} != {fvp_val[field]}"
    for field in ("nll_fit", "nll_pct", "delta_nll_fit_minus_pct", "equal_date_delta_nll_fit_minus_pct"):
        assert abs(fvp_rec[field] - fvp_val[field]) <= 1e-4, f"posthoc.fit_vs_pct.{field}: {fvp_rec[field]} != {fvp_val[field]}"
    for i in (0, 1):
        assert abs(fvp_rec["boot_ci95"][i] - fvp_val["boot_ci95"][i]) <= 1e-4, f"posthoc.fit_vs_pct.boot_ci95[{i}]"

    for tol in (0.06, 0.08, 0.10, 0.12, 0.15):
        tol_k = f"{tol:.2f}"
        tol_val = evaluate(load_s03_groups(args.s03, 4, 10, True, tol=tol))
        _assert_subset_equal(f"posthoc.rhythm_tol_sensitivity.{tol_k}", posthoc["rhythm_tol_sensitivity"][tol_k], tol_val)

    drop_val = evaluate([g for g in g_all_c if g["date"] != "2023-05-02"])
    _assert_subset_equal("posthoc.drop_2023_05_02", posthoc["drop_2023_05_02"], drop_val)

    print(f"CHECK PASS: all 6 subsets, verdict ({expected_verdict}), and post-hoc sensitivities independently verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
