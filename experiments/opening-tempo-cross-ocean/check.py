#!/usr/bin/env python3
"""Independent stdlib verification for experiments/opening-tempo-cross-ocean/results.json.

Zero imports from score.py. Independently verifies SHA-256 digests, row hygiene,
cell filtering, LODO MAE gains, date-bootstrap CIs, LODO elasticities, and the
199-draw within-(date, cell) last-gap shuffle null.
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
from collections import defaultdict
from pathlib import Path

EXPECTED_S782M_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
EXPECTED_S03_SHA = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
INVALID_STRS = {"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"}


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_s782m(path: Path) -> list[dict]:
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    out: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if (row.get("codacontam") or "").strip().lower() != "clean":
                continue
            try:
                iso = datetime.date(
                    int(float(row["year"])),
                    int(float(row["month"])),
                    int(float(row["day"])),
                ).isoformat()
            except Exception:
                continue
            loc = (row.get("loc") or "").strip().upper()
            ctype = (row.get("codatype") or "").strip()
            if loc in INVALID_STRS or ctype.upper() in INVALID_STRS:
                continue
            try:
                nc_f = float(row["nclicks"])
            except Exception:
                continue
            if not math.isfinite(nc_f) or int(nc_f) != nc_f:
                continue
            nc = int(nc_f)
            if not (4 <= nc <= 10):
                continue
            m = nc - 1
            gaps: list[float] = []
            bad = False
            for k in range(1, m + 1):
                try:
                    v = float(row[f"ICI{k}"])
                except Exception:
                    bad = True
                    break
                if not math.isfinite(v) or v < 0.015:
                    bad = True
                    break
                gaps.append(v)
            if bad:
                continue
            key = (iso, loc, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= 0.002 for prev in seen[key]):
                continue
            seen[key].append(gaps)
            out.append({
                "date": iso,
                "loc": loc,
                "ctype": ctype,
                "nc": nc,
                "x": math.log(sum(gaps[: m - 2]) / (m - 2)),
                "y": math.log(gaps[m - 1]),
            })
    return out


def parse_s03(path: Path) -> list[dict]:
    seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    out: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.DictReader(fh)
        cols = sorted(
            (int(c[3:]), c)
            for c in (rdr.fieldnames or [])
            if c.startswith("ICI") and c[3:].isdigit()
        )
        for row in rdr:
            ds = (row.get("date") or "").strip()
            if len(ds) != 8 or not ds.isdigit():
                continue
            try:
                iso = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8])).isoformat()
            except ValueError:
                continue
            ks: list[int] = []
            gaps: list[float] = []
            bad = False
            for k, cname in cols:
                s = (row.get(cname) or "").strip()
                if not s:
                    continue
                try:
                    v = float(s)
                except ValueError:
                    bad = True
                    break
                if not math.isfinite(v) or v < 0.015:
                    bad = True
                    break
                ks.append(k)
                gaps.append(v)
            if bad or not ks or ks != list(range(1, len(ks) + 1)):
                continue
            nc = len(gaps) + 1
            if not (4 <= nc <= 10):
                continue
            key = (iso, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= 0.002 for prev in seen[key]):
                continue
            seen[key].append(gaps)
            m = nc - 1
            out.append({
                "date": iso,
                "nc": nc,
                "x": math.log(sum(gaps[: m - 2]) / (m - 2)),
                "y": math.log(gaps[m - 1]),
            })
    return out


def keep_cells(rows: list[dict], key_fn) -> list[tuple[str, str, float, float]]:
    buckets: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        buckets[key_fn(r)].append(r)
    out: list[tuple[str, str, float, float]] = []
    for k in sorted(buckets):
        items = buckets[k]
        if len(items) >= 10 and len({it["date"] for it in items}) >= 3:
            for it in items:
                out.append((it["date"], k, it["x"], it["y"]))
    return out


def lodo_direct(recs: list[tuple[str, str, float, float]]) -> tuple[float, float, list[float], list[float], float, float]:
    """Direct per-fold implementation without precomputed subtraction."""
    by_d: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for d, c, x, y in recs:
        by_d[d].append((c, x, y))
    dates = sorted(by_d)

    dgains: list[float] = []
    dm0: list[float] = []
    dm1: list[float] = []
    betas: list[float] = []
    tot_e0 = tot_e1 = 0.0

    for hold in dates:
        tr = [(c, x, y) for d in dates if d != hold for c, x, y in by_d[d]]
        glob_y = sum(y for _, _, y in tr) / len(tr)
        cx: dict[str, list[float]] = defaultdict(list)
        cy: dict[str, list[float]] = defaultdict(list)
        for c, x, y in tr:
            cx[c].append(x)
            cy[c].append(y)
        mx = {c: sum(vs) / len(vs) for c, vs in cx.items()}
        my = {c: sum(vs) / len(vs) for c, vs in cy.items()}
        sxx = sum((x - mx[c]) ** 2 for c, x, _ in tr)
        sxy = sum((x - mx[c]) * (y - my[c]) for c, x, y in tr)
        beta = sxy / sxx if sxx > 1e-12 else 0.0
        betas.append(beta)

        te = by_d[hold]
        e0 = sum(abs(y - my.get(c, glob_y)) for c, _x, y in te)
        e1 = sum(
            abs(y - (my[c] + beta * (x - mx[c]) if c in my else glob_y))
            for c, x, y in te
        )
        m0 = e0 / len(te)
        m1 = e1 / len(te)
        dm0.append(m0)
        dm1.append(m1)
        dgains.append(m0 - m1)
        tot_e0 += e0
        tot_e1 += e1

    return (
        sum(dgains) / len(dgains),
        (tot_e0 - tot_e1) / len(recs),
        dgains,
        betas,
        sum(dm0) / len(dm0),
        sum(dm1) / len(dm1),
    )


def refit_ols_direct(
    dates: list[str],
    by_d: dict[str, list[tuple[str, float, float]]],
    idxs: list[int],
) -> float:
    """Direct two-pass pooled within-cell OLS slope on a date-cluster bootstrap draw."""
    counts: dict[int, int] = defaultdict(int)
    for i in idxs:
        counts[i] += 1
    cn: dict[str, int] = defaultdict(int)
    cx: dict[str, float] = defaultdict(float)
    cy: dict[str, float] = defaultdict(float)
    for i, w in counts.items():
        for c, x, y in by_d[dates[i]]:
            cn[c] += w
            cx[c] += w * x
            cy[c] += w * y
    mx = {c: cx[c] / cn[c] for c in cn}
    my = {c: cy[c] / cn[c] for c in cn}
    sxx = sxy = 0.0
    for i, w in counts.items():
        for c, x, y in by_d[dates[i]]:
            dx = x - mx[c]
            sxx += w * dx * dx
            sxy += w * dx * (y - my[c])
    return sxy / sxx if sxx > 1e-12 else 0.0


def verify_subset(name: str, recs: list[tuple[str, str, float, float]], rec: dict) -> None:
    by_d: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
    for d, c, x, y in recs:
        by_d[d].append((c, x, y))
    dates = sorted(by_d)
    cells = sorted({c for _, c, _, _ in recs})
    assert rec["dates"] == len(dates), f"{name}.dates"
    assert rec["cells"] == len(cells), f"{name}.cells"
    assert rec["calls"] == len(recs), f"{name}.calls"

    eq_g, pool_g, dgains, betas, m0, m1 = lodo_direct(recs)
    assert abs(rec["eq_mae_m0"] - round(m0, 5)) <= 1e-4, f"{name}.eq_mae_m0"
    assert abs(rec["eq_mae_m1"] - round(m1, 5)) <= 1e-4, f"{name}.eq_mae_m1"
    assert abs(rec["eq_date_mae_gain"] - round(eq_g, 5)) <= 1e-4, f"{name}.eq_date_mae_gain"
    assert abs(rec["pooled_mae_gain"] - round(pool_g, 5)) <= 1e-4, f"{name}.pooled_mae_gain"
    assert rec["dates_positive"] == sum(1 for g in dgains if g > 0), f"{name}.dates_positive"
    assert abs(rec["median_beta"] - round(statistics.median(betas), 4)) <= 1e-3, f"{name}.median_beta"

    rng_b = random.Random(20261225)
    nd = len(dates)
    bg: list[float] = []
    bb: list[float] = []
    for _ in range(1000):
        idxs = [rng_b.randrange(nd) for _ in range(nd)]
        bg.append(sum(dgains[i] for i in idxs) / nd)
        bb.append(refit_ols_direct(dates, by_d, idxs))
    bg.sort()
    bb.sort()
    assert abs(rec["boot_ci95_gain"][0] - round(bg[25], 5)) <= 1e-4, f"{name}.boot_ci95_gain[0]"
    assert abs(rec["boot_ci95_gain"][1] - round(bg[975], 5)) <= 1e-4, f"{name}.boot_ci95_gain[1]"
    assert abs(rec["boot_ci95_beta"][0] - round(bb[25], 4)) <= 1e-3, f"{name}.boot_ci95_beta[0]"
    assert abs(rec["boot_ci95_beta"][1] - round(bb[975], 4)) <= 1e-3, f"{name}.boot_ci95_beta[1]"

    strata: dict[tuple[str, str], list[int]] = defaultdict(list)
    for idx, (d, c, _, _) in enumerate(recs):
        strata[(d, c)].append(idx)
    strata_items = sorted(strata.items())

    rng_n = random.Random(20261225)
    ngains: list[float] = []
    for _ in range(199):
        shuf = list(recs)
        for _k, idxs in strata_items:
            if len(idxs) <= 1:
                continue
            ys = [recs[i][3] for i in idxs]
            rng_n.shuffle(ys)
            for i, ny in zip(idxs, ys):
                d, c, x, _ = recs[i]
                shuf[i] = (d, c, x, ny)
        ng, _, _, _, _, _ = lodo_direct(shuf)
        ngains.append(ng)
    ngains.sort()
    p_null = (1 + sum(1 for g in ngains if g >= eq_g)) / 200.0
    assert abs(rec["null_mean_gain"] - round(sum(ngains) / 199.0, 5)) <= 1e-4
    assert abs(rec["null_p95_gain"] - round(ngains[int(0.95 * 199)], 5)) <= 1e-4
    assert abs(rec["p_null"] - round(p_null, 4)) <= 1e-4


def verify_per_cell_slopes(recs: list[tuple[str, str, float, float]], recorded_cells: list[dict]) -> None:
    by_cell: dict[str, list[tuple[str, str, float, float]]] = defaultdict(list)
    for r in recs:
        by_cell[r[1]].append(r)
    assert len(recorded_cells) == len(by_cell), "s782m_by_type_cells count mismatch"
    rec_map = {item["cell"]: item for item in recorded_cells}
    for cell, crecs in by_cell.items():
        assert cell in rec_map, f"Missing cell {cell}"
        item = rec_map[cell]
        by_d: dict[str, list[tuple[str, float, float]]] = defaultdict(list)
        for d, c, x, y in crecs:
            by_d[d].append((c, x, y))
        dates = sorted(by_d)
        nd = len(dates)
        ctype, nc_s = cell.split("|", 1)
        assert item["codatype"] == ctype, f"{cell}.codatype"
        assert item["nclicks"] == int(nc_s), f"{cell}.nclicks"
        assert item["dates"] == nd, f"{cell}.dates"
        assert item["calls"] == len(crecs), f"{cell}.calls"

        full_beta = refit_ols_direct(dates, by_d, list(range(nd)))
        assert abs(item["beta"] - round(full_beta, 4)) <= 1e-3, f"{cell}.beta"

        rng_b = random.Random(20261225)
        bb: list[float] = []
        for _ in range(1000):
            idxs = [rng_b.randrange(nd) for _ in range(nd)]
            bb.append(refit_ols_direct(dates, by_d, idxs))
        bb.sort()
        assert abs(item["boot_ci95_beta"][0] - round(bb[25], 4)) <= 1e-3, f"{cell}.boot_ci95_beta[0]"
        assert abs(item["boot_ci95_beta"][1] - round(bb[975], 4)) <= 1e-3, f"{cell}.boot_ci95_beta[1]"


def main() -> int:
    ap = argparse.ArgumentParser(description="Independent check for opening-tempo-cross-ocean.")
    ap.add_argument("--s782m", type=Path, required=True)
    ap.add_argument("--s03", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path(__file__).resolve().with_name("results.json"))
    args = ap.parse_args()

    assert file_sha(args.s782m) == EXPECTED_S782M_SHA, "S782M SHA mismatch"
    assert file_sha(args.s03) == EXPECTED_S03_SHA, "S03 SHA mismatch"
    recorded = json.loads(args.results.read_text(encoding="utf-8"))
    assert recorded["input_sha256"]["s782m"] == EXPECTED_S782M_SHA
    assert recorded["input_sha256"]["s03"] == EXPECTED_S03_SHA

    r782 = parse_s782m(args.s782m)
    r03 = parse_s03(args.s03)

    s782m_by_type = keep_cells(r782, lambda r: f"{r['ctype']}|{r['nc']}")
    datasets = {
        "S782M_BY_TYPE": s782m_by_type,
        "S782M_BAL_BY_TYPE": keep_cells([r for r in r782 if r["loc"] == "BAL"], lambda r: f"{r['ctype']}|{r['nc']}"),
        "S782M_HEL_BY_TYPE": keep_cells([r for r in r782 if r["loc"] == "HEL"], lambda r: f"{r['ctype']}|{r['nc']}"),
        "S782M_BY_NC": keep_cells(r782, lambda r: str(r["nc"])),
        "S03_BY_NC": keep_cells(r03, lambda r: str(r["nc"])),
    }
    for name, recs in datasets.items():
        verify_subset(name, recs, recorded["subsets"][name])
    verify_per_cell_slopes(s782m_by_type, recorded["s782m_by_type_cells"])

    def ok(s: dict) -> bool:
        return s["eq_date_mae_gain"] > 0.01 and s["boot_ci95_gain"][0] > 0.0 and s["p_null"] <= 0.05

    p1 = ok(recorded["subsets"]["S782M_BY_TYPE"])
    p2 = ok(recorded["subsets"]["S03_BY_NC"])
    expected_v = "REPLICATED_BOTH" if (p1 and p2) else ("PARTIAL_ONE_BASIN" if (p1 or p2) else "NULL_BOTH")
    assert recorded["verdict"] == expected_v, f"Verdict mismatch: {recorded['verdict']} != {expected_v}"
    print(
        f"CHECK PASS: all 5 subsets, {len(recorded['s782m_by_type_cells'])} per-type cells, "
        f"refitted date-bootstrap beta CIs, 199-draw shuffle nulls, and verdict ({expected_v}) independently verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
