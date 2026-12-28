#!/usr/bin/env python3
"""Score raw closing-gap scaling with disjoint opening tempo on S782M & S03.

Standard-library only. Implements the frozen plan in
experiments/opening-tempo-cross-ocean/plan.md (follow-up to T-1291).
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
from collections import defaultdict
from pathlib import Path

S782M_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
S03_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
BAD_TOKENS = {"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"}
COMPACT_YMD_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})$")
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
MIN_CELL_CALLS = 10
MIN_CELL_DATES = 3
BOOT_B = 1000
NULL_B = 199
SEED = 20261225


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


def load_s782m(path: Path) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S782M_SHA:
        raise ValueError("S782M SHA-256 mismatch")
    stats = defaultdict(int)
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    rows: list[dict] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            stats["total_rows"] += 1
            if (r.get("codacontam") or "").strip().lower() != "clean":
                stats["drop_contam"] += 1
                continue
            try:
                y = int(float((r.get("year") or "").strip()))
                mo = int(float((r.get("month") or "").strip()))
                d = int(float((r.get("day") or "").strip()))
                iso = datetime.date(y, mo, d).isoformat()
            except (ValueError, TypeError):
                stats["drop_bad_date"] += 1
                continue
            loc = (r.get("loc") or "").strip().upper()
            ctype = (r.get("codatype") or "").strip()
            if loc in BAD_TOKENS or ctype.upper() in BAD_TOKENS:
                stats["drop_bad_label"] += 1
                continue
            nc_f = parse_float(r.get("nclicks"))
            if nc_f is None or int(nc_f) != nc_f:
                stats["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_f)
            if nc < 4 or nc > 10:
                stats["drop_nc_range"] += 1
                continue
            m = nc - 1
            gaps: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps.append(v)
            if not ok:
                stats["drop_bad_gap"] += 1
                continue
            dkey = (iso, loc, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[dkey]):
                stats["drop_dup"] += 1
                continue
            seen[dkey].append(gaps)
            x_open = math.log(sum(gaps[: m - 2]) / (m - 2))
            y_close = math.log(gaps[m - 1])
            rows.append({"date": iso, "loc": loc, "ctype": ctype, "nc": nc, "x": x_open, "y": y_close})
            stats["eligible_calls"] += 1
    return rows, dict(stats)


def load_s03(path: Path) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S03_SHA:
        raise ValueError("S03 SHA-256 mismatch")
    stats = defaultdict(int)
    seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    rows: list[dict] = []

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        ici_cols = sorted(
            (int(c[3:]), c) for c in fields if c.startswith("ICI") and c[3:].isdigit()
        )
        for r in reader:
            stats["total_rows"] += 1
            m_re = COMPACT_YMD_RE.match((r.get("date") or "").strip())
            if not m_re:
                stats["drop_bad_date"] += 1
                continue
            try:
                iso = datetime.date(int(m_re.group(1)), int(m_re.group(2)), int(m_re.group(3))).isoformat()
            except ValueError:
                stats["drop_bad_date"] += 1
                continue
            ks: list[int] = []
            raw_vals: list[str] = []
            for k, col in ici_cols:
                s = (r.get(col) or "").strip()
                if s != "":
                    ks.append(k)
                    raw_vals.append(s)
            if not ks or ks != list(range(1, len(ks) + 1)):
                stats["drop_bad_gap"] += 1
                continue
            nc = len(ks) + 1
            if nc < 4 or nc > 10:
                stats["drop_nc_range"] += 1
                continue
            gaps: list[float] = []
            ok = True
            for s in raw_vals:
                v = parse_float(s)
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps.append(v)
            if not ok:
                stats["drop_bad_gap"] += 1
                continue
            dkey = (iso, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[dkey]):
                stats["drop_dup"] += 1
                continue
            seen[dkey].append(gaps)
            m = nc - 1
            x_open = math.log(sum(gaps[: m - 2]) / (m - 2))
            y_close = math.log(gaps[m - 1])
            rows.append({"date": iso, "nc": nc, "x": x_open, "y": y_close})
            stats["eligible_calls"] += 1
    return rows, dict(stats)


def filter_cells(rows: list[dict], cell_fn) -> list[tuple[str, str, float, float]]:
    by_cell: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_cell[cell_fn(r)].append(r)
    kept: list[tuple[str, str, float, float]] = []
    for cell, items in sorted(by_cell.items()):
        if len(items) < MIN_CELL_CALLS or len({it["date"] for it in items}) < MIN_CELL_DATES:
            continue
        for it in items:
            kept.append((it["date"], cell, it["x"], it["y"]))
    return kept


def lodo_score(records: list[tuple[str, str, float, float]]) -> tuple[float, float, list[float], list[float], float, float]:
    """Return (eq_gain, pooled_gain, per_date_gains, betas, eq_mae0, eq_mae1)."""
    by_date: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for d, c, x, y in records:
        by_date[d].append((c, x, y))
    dates = sorted(by_date)

    # Precompute totals across all dates for O(N) LODO subtraction
    tot_n = len(records)
    tot_y = sum(y for _, _, _, y in records)
    cell_n: dict[str, int] = defaultdict(int)
    cell_x: dict[str, float] = defaultdict(float)
    cell_y: dict[str, float] = defaultdict(float)
    for _, c, x, y in records:
        cell_n[c] += 1
        cell_x[c] += x
        cell_y[c] += y

    date_gains: list[float] = []
    date_mae0: list[float] = []
    date_mae1: list[float] = []
    betas: list[float] = []
    sum_e0 = sum_e1 = 0.0

    for d_hold in dates:
        held = by_date[d_hold]
        h_n = len(held)
        h_y = sum(y for _, _, y in held)
        h_cn: dict[str, int] = defaultdict(int)
        h_cx: dict[str, float] = defaultdict(float)
        h_cy: dict[str, float] = defaultdict(float)
        for c, x, y in held:
            h_cn[c] += 1
            h_cx[c] += x
            h_cy[c] += y

        tr_n = tot_n - h_n
        glob_y = (tot_y - h_y) / tr_n
        mean_x: dict[str, float] = {}
        mean_y: dict[str, float] = {}
        for c in cell_n:
            cn = cell_n[c] - h_cn.get(c, 0)
            if cn > 0:
                mean_x[c] = (cell_x[c] - h_cx.get(c, 0.0)) / cn
                mean_y[c] = (cell_y[c] - h_cy.get(c, 0.0)) / cn

        sxx = sxy = 0.0
        for d, items in by_date.items():
            if d == d_hold:
                continue
            for c, x, y in items:
                dx = x - mean_x[c]
                sxx += dx * dx
                sxy += dx * (y - mean_y[c])
        beta = sxy / sxx if sxx > 1e-12 else 0.0
        betas.append(beta)

        e0 = e1 = 0.0
        for c, x, y in held:
            if c in mean_y:
                p0 = mean_y[c]
                p1 = p0 + beta * (x - mean_x[c])
            else:
                p0 = glob_y
                p1 = glob_y
            e0 += abs(y - p0)
            e1 += abs(y - p1)
        m0 = e0 / h_n
        m1 = e1 / h_n
        date_mae0.append(m0)
        date_mae1.append(m1)
        date_gains.append(m0 - m1)
        sum_e0 += e0
        sum_e1 += e1

    eq_gain = sum(date_gains) / len(date_gains)
    pooled_gain = (sum_e0 - sum_e1) / tot_n
    return eq_gain, pooled_gain, date_gains, betas, sum(date_mae0) / len(date_mae0), sum(date_mae1) / len(date_mae1)


def _bootstrap_within_cell_ols(
    dates: list[str],
    by_date: dict[str, list[tuple[str, float, float]]],
    idxs_list: list[list[int]],
) -> list[float]:
    """Refit pooled within-cell OLS slope on each date-cluster bootstrap draw."""
    d_stats: list[list[tuple[str, int, float, float, float, float]]] = []
    for d in dates:
        st: dict[str, list[float]] = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0])
        for c, x, y in by_date[d]:
            s = st[c]
            s[0] += 1
            s[1] += x
            s[2] += y
            s[3] += x * x
            s[4] += x * y
        d_stats.append([(c, int(v[0]), v[1], v[2], v[3], v[4]) for c, v in st.items()])

    b_betas: list[float] = []
    for idxs in idxs_list:
        mults: dict[int, int] = defaultdict(int)
        for i in idxs:
            mults[i] += 1
        agg: dict[str, list[float]] = defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0])
        for i, m in mults.items():
            for c, n, sx, sy, sxx_d, sxy_d in d_stats[i]:
                a = agg[c]
                a[0] += m * n
                a[1] += m * sx
                a[2] += m * sy
                a[3] += m * sxx_d
                a[4] += m * sxy_d
        tsxx = tsxy = 0.0
        for n_c, sx_c, sy_c, sxx_c, sxy_c in agg.values():
            tsxx += sxx_c - (sx_c * sx_c) / n_c
            tsxy += sxy_c - (sx_c * sy_c) / n_c
        b_betas.append(tsxy / tsxx if tsxx > 1e-12 else 0.0)
    return b_betas


def eval_per_cell_slopes(records: list[tuple[str, str, float, float]]) -> list[dict]:
    """Compute per-cell OLS slope and date-cluster refit bootstrap 95% CI."""
    by_cell: dict[str, list[tuple[str, str, float, float]]] = defaultdict(list)
    for rec in records:
        by_cell[rec[1]].append(rec)

    out: list[dict] = []
    for cell in sorted(by_cell, key=lambda c: (-len(by_cell[c]), c)):
        crecs = by_cell[cell]
        by_date: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
        for d, c, x, y in crecs:
            by_date[d].append((c, x, y))
        dates = sorted(by_date)
        nd = len(dates)

        mx = sum(r[2] for r in crecs) / len(crecs)
        my = sum(r[3] for r in crecs) / len(crecs)
        sxx = sum((r[2] - mx) ** 2 for r in crecs)
        sxy = sum((r[2] - mx) * (r[3] - my) for r in crecs)
        beta = sxy / sxx if sxx > 1e-12 else 0.0

        rng_b = random.Random(SEED)
        idxs_list = [[rng_b.randrange(nd) for _ in range(nd)] for _ in range(BOOT_B)]
        b_betas = _bootstrap_within_cell_ols(dates, by_date, idxs_list)
        b_betas.sort()

        ctype, nc_s = cell.split("|", 1)
        out.append({
            "cell": cell,
            "codatype": ctype,
            "nclicks": int(nc_s),
            "dates": nd,
            "calls": len(crecs),
            "beta": round(beta, 4),
            "boot_ci95_beta": [
                round(b_betas[int(0.025 * BOOT_B)], 4),
                round(b_betas[int(0.975 * BOOT_B)], 4),
            ],
        })
    return out


def eval_subset(records: list[tuple[str, str, float, float]]) -> dict:
    by_date: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for d, c, x, y in records:
        by_date[d].append((c, x, y))
    dates = sorted(by_date)
    cells = sorted({c for _, c, _, _ in records})
    eq_gain, pooled_gain, d_gains, betas, eq_m0, eq_m1 = lodo_score(records)

    # 95% date-cluster bootstrap CI for equal-date gain and refitted pooled within-cell OLS beta
    rng_b = random.Random(SEED)
    nd = len(dates)
    idxs_list = [[rng_b.randrange(nd) for _ in range(nd)] for _ in range(BOOT_B)]
    b_gains = [sum(d_gains[i] for i in idxs) / nd for idxs in idxs_list]
    b_betas = _bootstrap_within_cell_ols(dates, by_date, idxs_list)
    b_gains.sort()
    b_betas.sort()

    # Within-(date, cell) last-gap shuffle null
    strata: dict[tuple[str, str], list[int]] = defaultdict(list)
    for idx, (d, c, _x, _y) in enumerate(records):
        strata[(d, c)].append(idx)
    strata_list = sorted(strata.items())

    rng_n = random.Random(SEED)
    null_gains: list[float] = []
    for _ in range(NULL_B):
        shuf = list(records)
        for _key, idxs in strata_list:
            if len(idxs) <= 1:
                continue
            ys = [records[i][3] for i in idxs]
            rng_n.shuffle(ys)
            for i, new_y in zip(idxs, ys):
                d, c, x, _ = records[i]
                shuf[i] = (d, c, x, new_y)
        ng, _, _, _, _, _ = lodo_score(shuf)
        null_gains.append(ng)
    null_gains.sort()
    p_null = (1 + sum(1 for g in null_gains if g >= eq_gain)) / (NULL_B + 1)

    return {
        "dates": nd,
        "cells": len(cells),
        "calls": len(records),
        "eq_mae_m0": round(eq_m0, 5),
        "eq_mae_m1": round(eq_m1, 5),
        "eq_date_mae_gain": round(eq_gain, 5),
        "boot_ci95_gain": [round(b_gains[int(0.025 * BOOT_B)], 5), round(b_gains[int(0.975 * BOOT_B)], 5)],
        "pooled_mae_gain": round(pooled_gain, 5),
        "dates_positive": sum(1 for g in d_gains if g > 0),
        "median_beta": round(statistics.median(betas), 4),
        "boot_ci95_beta": [round(b_betas[int(0.025 * BOOT_B)], 4), round(b_betas[int(0.975 * BOOT_B)], 4)],
        "null_mean_gain": round(sum(null_gains) / len(null_gains), 5),
        "null_p95_gain": round(null_gains[int(0.95 * NULL_B)], 5),
        "p_null": round(p_null, 4),
    }


def passes_gates(s: dict) -> bool:
    return s["eq_date_mae_gain"] > 0.01 and s["boot_ci95_gain"][0] > 0.0 and s["p_null"] <= 0.05


def main() -> int:
    ap = argparse.ArgumentParser(description="Score raw closing-gap scaling on S782M and S03.")
    ap.add_argument("--s782m", type=Path, required=True)
    ap.add_argument("--s03", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    s782m_rows, h782 = load_s782m(args.s782m)
    s03_rows, h03 = load_s03(args.s03)

    s782m_by_type_recs = filter_cells(s782m_rows, lambda r: f"{r['ctype']}|{r['nc']}")
    subsets = {
        "S782M_BY_TYPE": eval_subset(s782m_by_type_recs),
        "S782M_BAL_BY_TYPE": eval_subset(filter_cells([r for r in s782m_rows if r["loc"] == "BAL"], lambda r: f"{r['ctype']}|{r['nc']}")),
        "S782M_HEL_BY_TYPE": eval_subset(filter_cells([r for r in s782m_rows if r["loc"] == "HEL"], lambda r: f"{r['ctype']}|{r['nc']}")),
        "S782M_BY_NC": eval_subset(filter_cells(s782m_rows, lambda r: str(r["nc"]))),
        "S03_BY_NC": eval_subset(filter_cells(s03_rows, lambda r: str(r["nc"]))),
    }
    s782m_by_type_cells = eval_per_cell_slopes(s782m_by_type_recs)

    p1 = passes_gates(subsets["S782M_BY_TYPE"])
    p2 = passes_gates(subsets["S03_BY_NC"])
    verdict = "REPLICATED_BOTH" if (p1 and p2) else ("PARTIAL_ONE_BASIN" if (p1 or p2) else "NULL_BOTH")

    out = {
        "input_sha256": {"s782m": S782M_SHA, "s03": S03_SHA},
        "verdict": verdict,
        "hygiene": {"s782m": h782, "s03": h03},
        "subsets": subsets,
        "s782m_by_type_cells": s782m_by_type_cells,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Verdict: {verdict}")
    for name, s in subsets.items():
        print(
            f"  {name}: dates={s['dates']} cells={s['cells']} calls={s['calls']} "
            f"gain={s['eq_date_mae_gain']:+.5f} CI={s['boot_ci95_gain']} "
            f"beta={s['median_beta']:+.4f} beta_CI={s['boot_ci95_beta']} "
            f"null_p95={s['null_p95_gain']:+.5f} p_null={s['p_null']:.4f}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
