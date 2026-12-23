#!/usr/bin/env python3
"""Independent stdlib verifier for within-coda lag-1 vs lag-2 gap coupling.

Zero imports from score.py. Independently re-parses S02 pacific_coda_data.csv
and S01 DominicaCodas.csv, verifies SHA-256 digests, recomputes all primary,
secondary (linear, even-rhythm, interior-only), group-level, date-bootstrap,
and gap-order permutation metrics, and checks them against results.json.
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
from pathlib import Path

EXPECTED_S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
EXPECTED_S01_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
INVALID_STRS = frozenset({"", "#N/A", "NA", "N/A", "UNK", "UNKNOWN"})


def verify_hash(path: Path, expected: str, label: str) -> None:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise AssertionError(f"{label} SHA-256 mismatch: got {digest}, expected {expected}")


def valid_iso(text: str) -> str | None:
    t = text.strip()
    if len(t) != 10 or t[4] != "-" or t[7] != "-":
        return None
    try:
        y, m, d = int(t[0:4]), int(t[5:7]), int(t[8:10])
        return datetime.date(y, m, d).isoformat()
    except ValueError:
        return None


def valid_dmy(text: str) -> str | None:
    t = text.strip()
    if len(t) != 10:
        return None
    if t[2] == "/" and t[5] == "/":
        sep = "/"
    elif t[2] == "-" and t[5] == "-":
        sep = "-"
    else:
        return None
    a, b, c = t.split(sep)
    if not (a.isdigit() and b.isdigit() and c.isdigit()):
        return None
    try:
        return datetime.date(int(c), int(b), int(a)).isoformat()
    except ValueError:
        return None


def parse_gaps(row: dict[str, str], n_clicks: int, max_cols: int) -> tuple[float, ...] | None:
    g = n_clicks - 1
    if g < 4 or g > max_cols:
        return None
    vals: list[float] = []
    for idx in range(1, g + 1):
        raw = (row.get(f"ICI{idx}") or "").strip()
        try:
            v = float(raw)
        except ValueError:
            return None
        if not math.isfinite(v) or not (0.02 < v <= 3.0):
            return None
        vals.append(v)
    for idx in range(g + 1, max_cols + 1):
        raw = (row.get(f"ICI{idx}") or "").strip()
        if raw in ("", "0", "0.0"):
            continue
        try:
            if float(raw) != 0.0:
                return None
        except ValueError:
            return None
    return tuple(vals)


def read_records(path: Path, corpus: str) -> tuple[list[tuple[str, str, str, int, tuple[float, ...]]], int]:
    total = 0
    seen: set[tuple] = set()
    out: list[tuple[str, str, str, int, tuple[float, ...]]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            total += 1
            if corpus == "S02":
                dt = valid_iso(row.get("date") or "")
                grp = (row.get("clan_name") or "").strip()
                ct = (row.get("coda_type") or "").strip()
                nc_raw = (row.get("nclicks") or "").strip()
                max_c = 30
            else:
                dt = valid_dmy(row.get("Date") or "")
                grp = (row.get("Unit") or "").strip()
                ct = (row.get("CodaType") or "").strip()
                nc_raw = (row.get("nClicks") or "").strip()
                max_c = 9
            if dt is None:
                continue
            if grp.upper() in INVALID_STRS or ct.upper() in INVALID_STRS or ct.lower().endswith("-noise"):
                continue
            try:
                nc = int(nc_raw)
            except ValueError:
                continue
            if nc < 5:
                continue
            gaps = parse_gaps(row, nc, max_c)
            if gaps is None:
                continue
            dedup_key = (dt, grp, ct, nc, tuple(round(x, 6) for x in gaps))
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            out.append((dt, grp, ct, nc, gaps))
    return out, total


def corr_two(a: list[float], b: list[float]) -> float | None:
    n = len(a)
    if n < 3:
        return None
    ma = math.fsum(a) / n
    mb = math.fsum(b) / n
    da = [x - ma for x in a]
    db = [y - mb for y in b]
    va = math.fsum(x * x for x in da)
    vb = math.fsum(y * y for y in db)
    if va <= 0.0 or vb <= 0.0:
        return None
    return math.fsum(x * y for x, y in zip(da, db)) / math.sqrt(va * vb)


def lag1_lag2(cols: list[list[float]]) -> tuple[float, float, float] | None:
    m = len(cols)
    if m < 4:
        return None
    c1: list[float] = []
    for j in range(m - 1):
        c = corr_two(cols[j], cols[j + 1])
        if c is None:
            return None
        c1.append(c)
    c2: list[float] = []
    for j in range(m - 2):
        c = corr_two(cols[j], cols[j + 2])
        if c is None:
            return None
        c2.append(c)
    r1 = math.fsum(c1) / len(c1)
    r2 = math.fsum(c2) / len(c2)
    return r1, r2, r1 - r2


def check_close(name: str, got: float | None, exp: float | None, tol: float = 1e-5) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > tol:
        raise AssertionError(f"{name}: got {got}, expected {exp} (tol={tol})")


def verify_corpus(label: str, path: Path, ref: dict) -> None:
    records, total_rows = read_records(path, label)
    assert total_rows == ref["load_counts"]["total_rows"], f"{label} total_rows mismatch"
    assert len(records) == ref["load_counts"]["kept_rows"], f"{label} kept_rows mismatch"

    grouped: dict[tuple[str, str, int], list[tuple[str, tuple[float, ...]]]] = {}
    for dt, grp, ct, nc, gaps in records:
        grouped.setdefault((grp, ct, nc - 1), []).append((dt, gaps))

    panels = []
    for (grp, ct, m) in sorted(grouped.keys(), key=lambda x: (x[0], x[1], x[2])):
        items = grouped[(grp, ct, m)]
        dates = {d for d, _ in items}
        if len(items) < 20 or len(dates) < 2:
            continue
        lin_cols = [[g[j] for _, g in items] for j in range(m)]
        log_cols = [[math.log(g[j]) for _, g in items] for j in range(m)]
        lg = lag1_lag2(log_cols)
        ln = lag1_lag2(lin_cols)
        if lg is None or ln is None:
            continue
        meds = [statistics.median(lin_cols[j]) for j in range(m)]
        is_even = (max(meds) / min(meds)) <= 1.5
        intr = lag1_lag2(log_cols[:-1]) if m >= 5 else None
        panels.append((grp, ct, m, items, log_cols, lg, ln, is_even, intr))

    assert len(panels) == ref["n_panels"], f"{label} n_panels: {len(panels)} != {ref['n_panels']}"
    assert sum(len(p[3]) for p in panels) == ref["n_codas_in_panels"], f"{label} n_codas mismatch"

    r1 = math.fsum(p[5][0] for p in panels) / len(panels)
    r2 = math.fsum(p[5][1] for p in panels) / len(panels)
    dr = math.fsum(p[5][2] for p in panels) / len(panels)
    dr_lin = math.fsum(p[6][2] for p in panels) / len(panels)

    check_close(f"{label}.r1", r1, ref["r1"])
    check_close(f"{label}.r2", r2, ref["r2"])
    check_close(f"{label}.delta_r", dr, ref["delta_r"])
    check_close(f"{label}.delta_r_lin", dr_lin, ref["delta_r_lin"])
    assert sum(1 for p in panels if p[5][2] > 0) == ref["n_pos_panels"], f"{label} n_pos_panels mismatch"

    even = [p for p in panels if p[7]]
    assert len(even) == ref["even_subset"]["n_panels"], f"{label} even n_panels mismatch"
    if even:
        check_close(f"{label}.even.delta_r", math.fsum(p[5][2] for p in even) / len(even), ref["even_subset"]["delta_r"])

    intr_p = [p for p in panels if p[8] is not None]
    assert len(intr_p) == ref["interior_subset"]["n_panels"], f"{label} interior n_panels mismatch"
    if intr_p:
        check_close(f"{label}.interior.delta_r_int", math.fsum(p[8][2] for p in intr_p) / len(intr_p), ref["interior_subset"]["delta_r_int"])

    # Equal-group rollup
    by_g: dict[str, list[float]] = {}
    for p in panels:
        by_g.setdefault(p[0], []).append(p[5][2])
    eq_g = math.fsum(math.fsum(v) / len(v) for v in by_g.values()) / len(by_g)
    check_close(f"{label}.equal_group_delta_r", eq_g, ref["equal_group_delta_r"])

    # Independent date-cluster bootstrap (same seed 20261223, B=1000)
    all_dates = sorted({d for p in panels for d, _ in p[3]})
    assert len(all_dates) == ref["n_dates_in_panels"], f"{label} n_dates mismatch"
    p_dmaps = []
    for p in panels:
        dm: dict[str, list[tuple[float, ...]]] = {}
        for d, g in p[3]:
            dm.setdefault(d, []).append(tuple(math.log(x) for x in g))
        p_dmaps.append((p[2], dm))
    rng = random.Random(20261223)
    b_vals: list[float] = []
    nd = len(all_dates)
    for _ in range(1000):
        mults: dict[str, int] = {}
        for _i in range(nd):
            dt = all_dates[rng.randrange(nd)]
            mults[dt] = mults.get(dt, 0) + 1
        ds: list[float] = []
        for m, dm in p_dmaps:
            cols = [[] for _ in range(m)]
            cnt = 0
            for dt, k in mults.items():
                pts = dm.get(dt)
                if not pts:
                    continue
                for pt in pts:
                    for _r in range(k):
                        for j in range(m):
                            cols[j].append(pt[j])
                    cnt += k
            if cnt < 10:
                continue
            res = lag1_lag2(cols)
            if res is not None:
                ds.append(res[2])
        if ds:
            b_vals.append(math.fsum(ds) / len(ds))
    b_vals.sort()
    check_close(f"{label}.ci95_lo", b_vals[int(0.025 * len(b_vals))], ref["delta_r_ci95"][0])
    check_close(f"{label}.ci95_hi", b_vals[int(0.975 * len(b_vals))], ref["delta_r_ci95"][1])

    # Independent gap-order permutation test (seed 20261223, B=1000)
    z_list = []
    for p in panels:
        log_cols = p[4]
        m = p[2]
        n = len(log_cols[0])
        zc = []
        for j in range(m):
            mu = math.fsum(log_cols[j]) / n
            sd = math.sqrt(math.fsum((x - mu) ** 2 for x in log_cols[j]) / n)
            zc.append([(x - mu) / sd for x in log_cols[j]])
        z_list.append([[zc[j][i] for j in range(m)] for i in range(n)])
    rng_p = random.Random(20261223)
    ge = 0
    for _ in range(1000):
        pds: list[float] = []
        for rows_z in z_list:
            m = len(rows_z[0])
            cols = [[] for _ in range(m)]
            for rz in rows_z:
                tmp = list(rz)
                rng_p.shuffle(tmp)
                for j in range(m):
                    cols[j].append(tmp[j])
            res = lag1_lag2(cols)
            if res is not None:
                pds.append(res[2])
        if abs(math.fsum(pds) / len(pds)) >= abs(dr):
            ge += 1
    p_perm = (1 + ge) / 1001
    check_close(f"{label}.p_perm", p_perm, ref["p_perm"])


def main() -> int:
    parser = argparse.ArgumentParser(description="Independently verify within-coda gap coupling results.")
    parser.add_argument("--s02", type=Path, required=True)
    parser.add_argument("--s01", type=Path, required=True)
    parser.add_argument("--results", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()

    verify_hash(args.s02, EXPECTED_S02_SHA, "S02")
    verify_hash(args.s01, EXPECTED_S01_SHA, "S01")
    ref = json.loads(args.results.read_text(encoding="utf-8"))

    verify_corpus("S02", args.s02, ref["S02"])
    verify_corpus("S01", args.s01, ref["S01"])
    print("CHECK PASS: independent verifier matched all S02 and S01 metrics, subsets, CIs, and permutation p-values.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
