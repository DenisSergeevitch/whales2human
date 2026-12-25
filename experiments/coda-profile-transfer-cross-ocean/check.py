"""Independent stdlib-only verifier for cross-ocean T-2018 coda profile transfer.

Zero imports from score.py. Independently recomputes all subsets using direct
donor scans (no O(1) subtraction shortcuts) and verifies results.json.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import sys

EXPECT_S782M = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
EXPECT_S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BAD_TOKENS = {"", "NA", "#N/A", "NaN"}
TOL = 1e-9


def check_digest(path: Path, expected: str, tag: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise SystemExit(f"CHECK FAIL: {tag} digest mismatch: {got} != {expected}")


def calc_slope(icis: tuple[float, ...]) -> float:
    m = len(icis)
    logs = [math.log(v) for v in icis]
    j_bar = (m + 1) / 2.0
    num = sum((j - j_bar) * val for j, val in enumerate(logs, 1))
    den = sum((j - j_bar) ** 2 for j in range(1, m + 1))
    return num / den


def read_s782m(path: Path, min_conf: float | None) -> list[tuple[str, str, str, int, float]]:
    check_digest(path, EXPECT_S782M, "S782M")
    out: list[tuple[str, str, str, int, float]] = []
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["codacontam"].strip() != "clean":
                continue
            cmax = float(r["codamax"])
            if min_conf is not None and (not math.isfinite(cmax) or cmax < min_conf):
                continue
            y, mo, da = int(r["year"]), int(r["month"]), int(r["day"])
            dt = date(y, mo, da)
            p = r["date"].strip().split("/")
            if len(p) != 3 or date(int(p[2]), int(p[0]), int(p[1])) != dt:
                continue
            loc = r["loc"].strip()
            ctype = r["codatype"].strip()
            if loc not in ("BAL", "HEL") or ctype in BAD_TOKENS:
                continue
            n = int(r["nclicks"])
            if n < 3 or n > 10:
                continue
            icis = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any((not math.isfinite(x)) or x <= 0.0 for x in icis):
                continue
            key = (dt.isoformat(), loc, ctype, n, icis)
            if key in seen:
                continue
            seen.add(key)
            out.append((dt.isoformat(), loc, ctype, n, calc_slope(icis)))
    out.sort()
    return out


def read_s01(path: Path) -> list[tuple[str, str, str, int, float]]:
    check_digest(path, EXPECT_S01, "S01")
    out: list[tuple[str, str, str, int, float]] = []
    seen: set[tuple[str, str, str, int, tuple[float, ...]]] = set()
    with path.open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            ds = r["Date"].strip()
            sep = "/" if "/" in ds else ("-" if "-" in ds else "")
            if not sep:
                continue
            p = ds.split(sep)
            if len(p) != 3:
                continue
            dt = date(int(p[2]), int(p[1]), int(p[0]))
            clan = r["Clan"].strip()
            ctype = r["CodaType"].strip()
            if clan not in ("EC1", "EC2") or ctype in BAD_TOKENS or ctype.upper().endswith("-NOISE"):
                continue
            n = int(r["nClicks"])
            if n < 3 or n > 10:
                continue
            icis = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            if any((not math.isfinite(x)) or x <= 0.0 for x in icis):
                continue
            key = (dt.isoformat(), clan, ctype, n, icis)
            if key in seen:
                continue
            seen.add(key)
            out.append((dt.isoformat(), clan, ctype, n, calc_slope(icis)))
    out.sort()
    return out


def build_cells(recs: list[tuple[str, str, str, int, float]]) -> dict[tuple[str, str, str, int], float]:
    buckets: dict[tuple[str, str, str, int], list[float]] = defaultdict(list)
    for d, g, f, n, s in recs:
        buckets[(d, g, f, n)].append(s)
    return {k: statistics.median(v) for k, v in buckets.items()}


def direct_score(
    cells: dict[tuple[str, str, str, int], float],
    cross_group: bool,
) -> list[tuple[tuple[str, str, str, int], float, float, float]]:
    """Direct (non-subtraction) LODO/cross-group donor evaluation."""
    # Pre-index by (form, n) and by (n) just for donor iteration without subtraction
    by_fn: dict[tuple[str, int], list[tuple[str, str, float]]] = defaultdict(list)
    by_n: dict[int, list[tuple[str, str, float]]] = defaultdict(list)
    for (d, g, f, n), val in cells.items():
        by_fn[(f, n)].append((d, g, val))
        by_n[n].append((d, g, val))

    # For count_only, compute context medians per (n, d, g) once
    ctx_med: dict[int, list[tuple[str, str, float]]] = defaultdict(list)
    ctx_groups: dict[tuple[int, str, str], list[float]] = defaultdict(list)
    for (d, g, f, n), val in cells.items():
        ctx_groups[(n, d, g)].append(val)
    for (n, d, g), vs in ctx_groups.items():
        ctx_med[n].append((d, g, statistics.median(vs)))

    rows: list[tuple[tuple[str, str, str, int], float, float, float]] = []
    for key in sorted(cells):
        td, tg, tf, tn = key
        y = cells[key]

        # Exact form donor dates
        ef_dates: dict[str, list[float]] = defaultdict(list)
        for dd, dg, val in by_fn[(tf, tn)]:
            if dd == td:
                continue
            if cross_group and dg == tg:
                continue
            ef_dates[dd].append(val)
        if len(ef_dates) < 2:
            continue
        p_exact = sum(sum(vs) / len(vs) for vs in ef_dates.values()) / len(ef_dates)

        # Count only donor dates
        co_dates: dict[str, list[float]] = defaultdict(list)
        for dd, dg, val in ctx_med[tn]:
            if dd == td:
                continue
            if cross_group and dg == tg:
                continue
            co_dates[dd].append(val)
        if not co_dates:
            continue
        p_count = sum(sum(vs) / len(vs) for vs in co_dates.values()) / len(co_dates)

        rows.append((key, y, p_exact, p_count))
    return rows


def assert_close(label: str, got: float | None, exp: float | None) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > TOL:
        raise SystemExit(f"CHECK FAIL [{label}]: got={got} expected={exp}")


def verify_subset(
    name: str,
    recs: list[tuple[str, str, str, int, float]],
    cross_group: bool,
    reported: dict,
) -> None:
    cells = build_cells(recs)
    rows = direct_score(cells, cross_group=cross_group)
    if len(cells) != reported["total_cells"]:
        raise SystemExit(f"CHECK FAIL [{name}.total_cells]: {len(cells)} != {reported['total_cells']}")
    if len(rows) != reported["eligible_cells"]:
        raise SystemExit(f"CHECK FAIL [{name}.eligible_cells]: {len(rows)} != {reported['eligible_cells']}")

    by_d: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    for (d, _, _, _), y, pe, pc in rows:
        by_d[d].append((abs(y - pe), abs(y - pc), abs(y)))
    dates_sorted = sorted(by_d)
    if len(dates_sorted) != reported["eligible_dates"]:
        raise SystemExit(f"CHECK FAIL [{name}.eligible_dates]: {len(dates_sorted)} != {reported['eligible_dates']}")

    dl = {
        d: (
            sum(x[0] for x in by_d[d]) / len(by_d[d]),
            sum(x[1] for x in by_d[d]) / len(by_d[d]),
            sum(x[2] for x in by_d[d]) / len(by_d[d]),
        )
        for d in dates_sorted
    }
    mae_e = sum(dl[d][0] for d in dates_sorted) / len(dates_sorted)
    mae_c = sum(dl[d][1] for d in dates_sorted) / len(dates_sorted)
    mae_z = sum(dl[d][2] for d in dates_sorted) / len(dates_sorted)

    assert_close(f"{name}.mae_exact", mae_e, reported["loss_mae_equal_date"]["exact_form"])
    assert_close(f"{name}.mae_count", mae_c, reported["loss_mae_equal_date"]["count_only"])
    assert_close(f"{name}.mae_zero", mae_z, reported["loss_mae_equal_date"]["zero"])

    gain_c = mae_c - mae_e
    gain_z = mae_z - mae_e
    assert_close(f"{name}.gain_vs_count", gain_c, reported["paired_gain"]["count_only_minus_exact"])
    assert_close(f"{name}.gain_vs_zero", gain_z, reported["paired_gain"]["zero_minus_exact"])

    # Independent bootstrap check
    rng = random.Random(52052)
    nd = len(dates_sorted)
    gc_vec = [dl[d][1] - dl[d][0] for d in dates_sorted]
    gz_vec = [dl[d][2] - dl[d][0] for d in dates_sorted]
    bc, bz = [], []
    for _ in range(10_000):
        idx = [rng.randrange(nd) for _ in range(nd)]
        bc.append(sum(gc_vec[i] for i in idx) / nd)
        bz.append(sum(gz_vec[i] for i in idx) / nd)
    bc.sort()
    bz.sort()
    assert_close(f"{name}.ci_count_lo", bc[249], reported["date_bootstrap_ci95"]["count_only_minus_exact"][0])
    assert_close(f"{name}.ci_count_hi", bc[9749], reported["date_bootstrap_ci95"]["count_only_minus_exact"][1])
    assert_close(f"{name}.ci_zero_lo", bz[249], reported["date_bootstrap_ci95"]["zero_minus_exact"][0])
    assert_close(f"{name}.ci_zero_hi", bz[9749], reported["date_bootstrap_ci95"]["zero_minus_exact"][1])

    # Independent 199-draw permutation check
    strata: dict[tuple[str, int], list[tuple[str, str, str, int, float]]] = defaultdict(list)
    for rec in recs:
        strata[(rec[0], rec[3])].append(rec)
    skeys = sorted(strata)
    rng_p = random.Random(52053)
    exceed = 0
    for _ in range(199):
        precs: list[tuple[str, str, str, int, float]] = []
        for sk in skeys:
            chunk = strata[sk]
            flist = [x[2] for x in chunk]
            rng_p.shuffle(flist)
            for (d, g, _, n, s), nf in zip(chunk, flist):
                precs.append((d, g, nf, n, s))
        p_rows = direct_score(build_cells(precs), cross_group=cross_group)
        if not p_rows:
            continue
        p_by_d: dict[str, list[tuple[float, float]]] = defaultdict(list)
        for (d, _, _, _), y, pe, pc in p_rows:
            p_by_d[d].append((abs(y - pe), abs(y - pc)))
        p_e = sum(sum(x[0] for x in v) / len(v) for v in p_by_d.values()) / len(p_by_d)
        p_c = sum(sum(x[1] for x in v) / len(v) for v in p_by_d.values()) / len(p_by_d)
        if (p_c - p_e) >= gain_c:
            exceed += 1
    p_null = (1 + exceed) / 200.0
    assert_close(f"{name}.p_null", p_null, reported["permutation_null"]["p_null"])
    print(f"  VERIFIED {name}: cells={len(rows)} dates={len(dates_sorted)} p_null={p_null:.4f} verdict={reported['verdict']}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Independent verifier for cross-ocean T-2018 results.")
    ap.add_argument("--s782m", required=True, type=Path)
    ap.add_argument("--s01", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    rec_c80 = read_s782m(args.s782m, min_conf=0.80)
    rec_cln = read_s782m(args.s782m, min_conf=None)
    rec_s01 = read_s01(args.s01)

    verify_subset("S782M_CLEAN_CONF80", rec_c80, False, data["subsets"]["S782M_CLEAN_CONF80"])
    verify_subset("S782M_ALL_CLEAN", rec_cln, False, data["subsets"]["S782M_ALL_CLEAN"])
    verify_subset("S782M_CROSS_DIALECT", rec_cln, True, data["subsets"]["S782M_CROSS_DIALECT"])
    verify_subset("S01_ALL", rec_s01, False, data["subsets"]["S01_ALL"])
    verify_subset("S01_CROSS_CLAN", rec_s01, True, data["subsets"]["S01_CROSS_CLAN"])

    exp_overall = (
        "SUPPORTED"
        if (
            data["subsets"]["S782M_CLEAN_CONF80"]["verdict"] == "SUPPORTED"
            and data["subsets"]["S01_ALL"]["verdict"] == "SUPPORTED"
        )
        else "FAILED_NULL"
    )
    if data["overall_verdict"] != exp_overall:
        raise SystemExit(f"CHECK FAIL: overall_verdict {data['overall_verdict']} != {exp_overall}")

    print("CHECK PASS")


if __name__ == "__main__":
    main()
