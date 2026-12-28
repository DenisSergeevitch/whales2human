#!/usr/bin/env python3
"""Second implementation, checking experiments/pacific-character-displacement/results.json.

Written by the same agent as score.py, with the same seed and the same tie rule. It shows that
the numbers can be repeated. It is not an outside review of the method.

Zero imports from score.py. Reads raw S02 pacific_coda_data.csv,
verifies SHA-256, hygiene counts, primary metrics & breakdowns, within-clan
loc-label permutation tests, (clan, loc)-stratified bootstrap CIs,
year-difference-matched sensitivity, GAL-excluded sensitivity, shared
non-identity coda-type guard, and pre-registered verdict directly from plan.md.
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

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
INVALID_STR = {"", "#N/A", "NA", "UNK"}
SEED = 20261226
N_DRAWS = 999
TOL = 1e-12


def assert_close(label: str, got: float | None, exp: float | None, tol: float = TOL) -> None:
    if got is None or exp is None:
        if got != exp:
            raise AssertionError(f"{label}: got {got!r}, expected {exp!r}")
        return
    if not math.isclose(got, exp, rel_tol=tol, abs_tol=tol):
        raise AssertionError(f"{label}: got {got:.15g}, expected {exp:.15g} (diff={abs(got - exp):.3e})")


def assert_eq(label: str, got: object, exp: object) -> None:
    if got != exp:
        raise AssertionError(f"{label}: got {got!r}, expected {exp!r}")


def parse_and_filter(csv_path: Path) -> tuple[list[tuple], dict]:
    """Return list of (clan, loc, grpvar, year, date, nclicks, coda_type, tempo, rel_vec) and hygiene counts."""
    total = 0
    drop_meta = 0
    drop_nc = 0
    drop_yd = 0
    drop_ici = 0
    drop_dup = 0

    dedup: set[tuple] = set()
    gv_check: dict[str, tuple[str, str]] = {}
    kept: list[tuple] = []

    with csv_path.open("r", encoding="utf-8-sig", newline="") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            total += 1
            clan = (row.get("clan_name") or "").strip()
            loc = (row.get("loc") or "").strip()
            gv = (row.get("grpvar") or "").strip()
            if (
                clan.upper() in INVALID_STR
                or loc.upper() in INVALID_STR
                or gv.upper() in INVALID_STR
            ):
                drop_meta += 1
                continue

            try:
                nc = int((row.get("nclicks") or "").strip())
            except ValueError:
                drop_nc += 1
                continue
            if nc < 4 or nc > 8:
                drop_nc += 1
                continue

            d_raw = (row.get("date") or "").strip()
            y_raw = (row.get("year") or "").strip()
            date_ok = False
            iso_d = ""
            if len(d_raw) == 10:
                try:
                    iso_d = datetime.date.fromisoformat(d_raw).isoformat()
                    date_ok = True
                except ValueError:
                    date_ok = False
            try:
                yr = int(y_raw)
            except ValueError:
                yr = -1
            if not date_ok or yr < 1900 or yr > 2100:
                drop_yd += 1
                continue

            m = nc - 1
            vals: list[float] = []
            ok_ici = True
            for idx in range(1, m + 1):
                s = (row.get(f"ICI{idx}") or "").strip()
                try:
                    v = float(s)
                except ValueError:
                    ok_ici = False
                    break
                if not math.isfinite(v) or v <= 0.02 or v > 3.0:
                    ok_ici = False
                    break
                vals.append(v)

            if ok_ici:
                for idx in range(m + 1, 31):
                    s = (row.get(f"ICI{idx}") or "").strip()
                    if not s:
                        continue
                    try:
                        v = float(s)
                    except ValueError:
                        ok_ici = False
                        break
                    if not math.isfinite(v) or v != 0.0:
                        ok_ici = False
                        break

            if not ok_ici:
                drop_ici += 1
                continue

            ct = (row.get("coda_type") or "").strip()
            key = (iso_d, gv, clan, loc, ct, nc, tuple(round(v, 6) for v in vals))
            if key in dedup:
                drop_dup += 1
                continue
            dedup.add(key)

            prev = gv_check.get(gv)
            if prev is None:
                gv_check[gv] = (clan, loc)
            elif prev != (clan, loc):
                raise AssertionError(f"grpvar {gv} inconsistent mapping: {prev} vs {(clan, loc)}")

            s_dur = sum(vals)
            tempo = sum(math.log(v) for v in vals) / m
            rel = tuple(v / s_dur for v in vals)
            kept.append((clan, loc, gv, yr, iso_d, nc, ct, tempo, rel))

    hygiene = {
        "total_rows": total,
        "dropped_missing_clan_loc_grpvar": drop_meta,
        "dropped_nclicks_out_of_range": drop_nc,
        "dropped_invalid_year_or_date": drop_yd,
        "dropped_invalid_ici": drop_ici,
        "dropped_exact_duplicate": drop_dup,
        "eligible_codas": len(kept),
        "unique_clans": len({r[0] for r in kept}),
        "unique_locs": len({r[1] for r in kept}),
        "unique_grpvars": len({r[2] for r in kept}),
        "unique_dates": len({r[4] for r in kept}),
    }
    return kept, hygiene


def compute_grpvar_meta(records: list[tuple]) -> dict[str, tuple[str, str, float]]:
    """Return grpvar -> (clan, loc, mean_year)."""
    ys: dict[str, list[int]] = defaultdict(list)
    meta: dict[str, tuple[str, str]] = {}
    for clan, loc, gv, yr, *_ in records:
        ys[gv].append(yr)
        meta[gv] = (clan, loc)
    return {gv: (meta[gv][0], meta[gv][1], sum(vals) / len(vals)) for gv, vals in ys.items()}


def make_cells(records: list[tuple], class_idx: int, min_n: int) -> list[tuple]:
    """Return list of (gv, cls, clan, loc, mean_tempo, mean_rel) for cells with >= min_n codas."""
    buckets: dict[tuple[str, object], list[tuple]] = defaultdict(list)
    for r in records:
        buckets[(r[2], r[class_idx])].append(r)

    cells: list[tuple] = []
    for (gv, cls), items in buckets.items():
        if len(items) < min_n:
            continue
        dims = {len(x[8]) for x in items}
        if len(dims) != 1:
            raise AssertionError(f"Mixed interval counts in cell {(gv, cls)}: {dims}")
        m = next(iter(dims))
        mt = sum(x[7] for x in items) / len(items)
        mr = tuple(sum(x[8][j] for x in items) / len(items) for j in range(m))
        cells.append((gv, cls, items[0][0], items[0][1], mt, mr))
    return cells


def pair_strata(
    cells: list[tuple], gv_meta: dict[str, tuple[str, str, float]]
) -> dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]]:
    """Build inter-clan unordered cell pairs grouped by (clan_a, clan_b, cls)."""
    by_cls: dict[object, list[tuple]] = defaultdict(list)
    for c in cells:
        by_cls[c[1]].append(c)

    out: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]] = defaultdict(list)
    for cls, clist in by_cls.items():
        clist.sort(key=lambda x: x[0])
        k = len(clist)
        for i in range(k):
            g1, _, c1, _, t1, r1 = clist[i]
            y1 = gv_meta[g1][2]
            for j in range(i + 1, k):
                g2, _, c2, _, t2, r2 = clist[j]
                if c1 == c2:
                    continue
                y2 = gv_meta[g2][2]
                ca, cb = (c1, c2) if c1 < c2 else (c2, c1)
                dt = abs(t1 - t2)
                dr = math.sqrt(sum((a - b) ** 2 for a, b in zip(r1, r2)))
                dy = abs(y1 - y2)
                p1, p2 = (g1, g2) if g1 < g2 else (g2, g1)
                out[(ca, cb, cls)].append((p1, p2, dt, dr, dy))

    for sk in out:
        out[sk].sort(key=lambda x: (x[0], x[1]))
    return dict(out)


def score_unmatched(
    strata: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]],
    loc_of: dict[str, str],
) -> tuple[float, float, list[dict]]:
    rows: list[dict] = []
    for sk in sorted(strata.keys()):
        sym_t, sym_r, sym_y = [], [], []
        allo_t, allo_r, allo_y = [], [], []
        for g1, g2, dt, dr, dy in strata[sk]:
            if loc_of[g1] == loc_of[g2]:
                sym_t.append(dt)
                sym_r.append(dr)
                sym_y.append(dy)
            else:
                allo_t.append(dt)
                allo_r.append(dr)
                allo_y.append(dy)
        if not sym_t or not allo_t:
            continue
        mst = sum(sym_t) / len(sym_t)
        mat = sum(allo_t) / len(allo_t)
        msr = sum(sym_r) / len(sym_r)
        mar = sum(allo_r) / len(allo_r)
        rows.append(
            {
                "clan_a": sk[0],
                "clan_b": sk[1],
                "class": sk[2],
                "n_sym": len(sym_t),
                "n_allo": len(allo_t),
                "mean_sym_tempo": mst,
                "mean_allo_tempo": mat,
                "delta_tempo": mst - mat,
                "mean_sym_rhythm": msr,
                "mean_allo_rhythm": mar,
                "delta_rhythm": msr - mar,
                "mean_sym_dyear": sum(sym_y) / len(sym_y),
                "mean_allo_dyear": sum(allo_y) / len(allo_y),
            }
        )
    dt = sum(r["delta_tempo"] for r in rows) / len(rows)
    dr = sum(r["delta_rhythm"] for r in rows) / len(rows)
    return dt, dr, rows


def score_year_matched(
    strata: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]],
    loc_of: dict[str, str],
    tol: float = 5.0,
) -> tuple[float, float, dict]:
    per_s: list[tuple[float, float]] = []
    total_sym = 0
    matched_sym = 0
    sum_gap = 0.0
    for sk in sorted(strata.keys()):
        syms = [p for p in strata[sk] if loc_of[p[0]] == loc_of[p[1]]]
        allos = [p for p in strata[sk] if loc_of[p[0]] != loc_of[p[1]]]
        if not syms or not allos:
            continue
        total_sym += len(syms)
        dts, drs = [], []
        for _, _, dt_s, dr_s, dy_s in syms:
            best_pair = None
            best_gap = float("inf")
            for a_pair in allos:
                gap = abs(dy_s - a_pair[4])
                if gap <= tol and gap < best_gap:
                    best_gap = gap
                    best_pair = a_pair
            if best_pair is not None:
                matched_sym += 1
                sum_gap += best_gap
                dts.append(dt_s - best_pair[2])
                drs.append(dr_s - best_pair[3])
        if dts:
            per_s.append((sum(dts) / len(dts), sum(drs) / len(drs)))
    dt = sum(x[0] for x in per_s) / len(per_s)
    dr = sum(x[1] for x in per_s) / len(per_s)
    meta = {
        "n_strata": len(per_s),
        "total_sym_pairs": total_sym,
        "matched_sym_pairs": matched_sym,
        "mean_match_year_gap": sum_gap / matched_sym,
        "frac_strata_pos_tempo": sum(1 for x in per_s if x[0] > 0) / len(per_s),
        "frac_strata_pos_rhythm": sum(1 for x in per_s if x[1] > 0) / len(per_s),
    }
    return dt, dr, meta


def perm_test(
    strata: dict[tuple[str, str, object], list[tuple[str, str, float, float, float]]],
    active_gvs: set[str],
    gv_meta: dict[str, tuple[str, str, float]],
    obs_dt: float,
    obs_dr: float,
    year_matched: bool,
) -> dict:
    rng = random.Random(SEED)
    by_clan: dict[str, list[str]] = defaultdict(list)
    for gv in sorted(active_gvs):
        by_clan[gv_meta[gv][0]].append(gv)
    clans = sorted(by_clan.keys())
    orig_locs = {c: [gv_meta[g][1] for g in by_clan[c]] for c in clans}
    s_lists = [strata[k] for k in sorted(strata.keys())]

    null_t: list[float] = []
    null_r: list[float] = []
    ge_t = 0
    ge_r = 0

    for _ in range(N_DRAWS):
        ploc: dict[str, str] = {}
        for c in clans:
            locs = list(orig_locs[c])
            rng.shuffle(locs)
            for g, l in zip(by_clan[c], locs):
                ploc[g] = l
        if not year_matched:
            st_sum = 0.0
            sr_sum = 0.0
            nq = 0
            for pairs in s_lists:
                st = sr = at = ar = 0.0
                ns = na = 0
                for g1, g2, dt, dr, _ in pairs:
                    if ploc[g1] == ploc[g2]:
                        st += dt
                        sr += dr
                        ns += 1
                    else:
                        at += dt
                        ar += dr
                        na += 1
                if ns and na:
                    st_sum += (st / ns) - (at / na)
                    sr_sum += (sr / ns) - (ar / na)
                    nq += 1
            dt_v = st_sum / nq if nq else None
            dr_v = sr_sum / nq if nq else None
        else:
            st_sum = 0.0
            sr_sum = 0.0
            nq = 0
            for pairs in s_lists:
                syms = [p for p in pairs if ploc[p[0]] == ploc[p[1]]]
                allos = [p for p in pairs if ploc[p[0]] != ploc[p[1]]]
                if not syms or not allos:
                    continue
                st = sr = 0.0
                nm = 0
                for _, _, dt_s, dr_s, dy_s in syms:
                    best_gap = 6.0
                    best_dt = 0.0
                    best_dr = 0.0
                    for _, _, dt_a, dr_a, dy_a in allos:
                        gap = abs(dy_s - dy_a)
                        if gap <= 5.0 and gap < best_gap:
                            best_gap = gap
                            best_dt = dt_a
                            best_dr = dr_a
                    if best_gap <= 5.0:
                        st += dt_s - best_dt
                        sr += dr_s - best_dr
                        nm += 1
                if nm:
                    st_sum += st / nm
                    sr_sum += sr / nm
                    nq += 1
            dt_v = st_sum / nq if nq else None
            dr_v = sr_sum / nq if nq else None

        if dt_v is not None:
            null_t.append(dt_v)
            if abs(dt_v) >= abs(obs_dt) - 1e-15:
                ge_t += 1
        if dr_v is not None:
            null_r.append(dr_v)
            if abs(dr_v) >= abs(obs_dr) - 1e-15:
                ge_r += 1

    def stats_dict(vals: list[float], obs: float, ge: int) -> dict:
        sv = sorted(vals)
        mu = sum(sv) / len(sv)
        sd = statistics.stdev(sv) if len(sv) > 1 else 0.0
        return {
            "n_valid_draws": len(sv),
            "p_two_sided": (1 + ge) / (len(sv) + 1),
            "null_mean": mu,
            "null_sd": sd,
            "null_ci95": [sv[int(0.025 * (len(sv) - 1))], sv[int(0.975 * (len(sv) - 1))]],
            "z_score": (obs - mu) / sd if sd > 0 else 0.0,
        }

    return {"tempo": stats_dict(null_t, obs_dt, ge_t), "rhythm": stats_dict(null_r, obs_dr, ge_r)}


def boot_ci(
    cells: list[tuple], active_gvs: set[str], gv_meta: dict[str, tuple[str, str, float]]
) -> tuple[list[float], list[float]]:
    rng = random.Random(SEED)
    by_cl_loc: dict[tuple[str, str], list[str]] = defaultdict(list)
    for g in sorted(active_gvs):
        c, l, _ = gv_meta[g]
        by_cl_loc[(c, l)].append(g)
    keys = sorted(by_cl_loc.keys())

    g_cells: dict[str, list[tuple]] = defaultdict(list)
    for c in cells:
        g_cells[c[0]].append(c)

    b_dt: list[float] = []
    b_dr: list[float] = []
    for _ in range(N_DRAWS):
        by_cls: dict[object, list[tuple]] = defaultdict(list)
        for k in keys:
            gs = by_cl_loc[k]
            for g in rng.choices(gs, k=len(gs)):
                for cell in g_cells[g]:
                    by_cls[cell[1]].append(cell)

        acc: dict[tuple[str, str, object], list[float]] = {}
        for cls, clist in by_cls.items():
            n = len(clist)
            for i in range(n):
                _, _, c1, l1, t1, r1 = clist[i]
                for j in range(i + 1, n):
                    _, _, c2, l2, t2, r2 = clist[j]
                    if c1 == c2:
                        continue
                    ca, cb = (c1, c2) if c1 < c2 else (c2, c1)
                    sk = (ca, cb, cls)
                    slot = acc.get(sk)
                    if slot is None:
                        slot = [0.0, 0.0, 0, 0.0, 0.0, 0]
                        acc[sk] = slot
                    dt = abs(t1 - t2)
                    dr = math.sqrt(sum((a - b) ** 2 for a, b in zip(r1, r2)))
                    if l1 == l2:
                        slot[0] += dt
                        slot[1] += dr
                        slot[2] += 1
                    else:
                        slot[3] += dt
                        slot[4] += dr
                        slot[5] += 1
        sdt = sdr = 0.0
        nq = 0
        for slot in acc.values():
            if slot[2] and slot[5]:
                sdt += (slot[0] / slot[2]) - (slot[3] / slot[5])
                sdr += (slot[1] / slot[2]) - (slot[4] / slot[5])
                nq += 1
        if nq:
            b_dt.append(sdt / nq)
            b_dr.append(sdr / nq)

    b_dt.sort()
    b_dr.sort()
    lo_i = int(0.025 * (len(b_dt) - 1))
    hi_i = int(0.975 * (len(b_dt) - 1))
    return [b_dt[lo_i], b_dt[hi_i]], [b_dr[lo_i], b_dr[hi_i]]


def verify_perm(prefix: str, got: dict, exp: dict) -> None:
    for metric in ("tempo", "rhythm"):
        g = got[metric]
        e = exp[metric]
        assert_eq(f"{prefix}.{metric}.n_valid_draws", g["n_valid_draws"], e["n_valid_draws"])
        assert_close(f"{prefix}.{metric}.p_two_sided", g["p_two_sided"], e["p_two_sided"])
        assert_close(f"{prefix}.{metric}.null_mean", g["null_mean"], e["null_mean"])
        assert_close(f"{prefix}.{metric}.null_sd", g["null_sd"], e["null_sd"])
        assert_close(f"{prefix}.{metric}.null_ci95[0]", g["null_ci95"][0], e["null_ci95"][0])
        assert_close(f"{prefix}.{metric}.null_ci95[1]", g["null_ci95"][1], e["null_ci95"][1])
        assert_close(f"{prefix}.{metric}.z_score", g["z_score"], e["z_score"])


def verify_summary(prefix: str, per_s: list[dict], exp: dict) -> None:
    assert_eq(f"{prefix}.n_strata", len(per_s), exp["n_strata"])
    assert_eq(f"{prefix}.total_sym_pairs", sum(s["n_sym"] for s in per_s), exp["total_sym_pairs"])
    assert_eq(f"{prefix}.total_allo_pairs", sum(s["n_allo"] for s in per_s), exp["total_allo_pairs"])
    assert_close(f"{prefix}.mean_sym_tempo", sum(s["mean_sym_tempo"] for s in per_s) / len(per_s), exp["mean_sym_tempo"])
    assert_close(f"{prefix}.mean_allo_tempo", sum(s["mean_allo_tempo"] for s in per_s) / len(per_s), exp["mean_allo_tempo"])
    assert_close(f"{prefix}.mean_sym_rhythm", sum(s["mean_sym_rhythm"] for s in per_s) / len(per_s), exp["mean_sym_rhythm"])
    assert_close(f"{prefix}.mean_allo_rhythm", sum(s["mean_allo_rhythm"] for s in per_s) / len(per_s), exp["mean_allo_rhythm"])
    assert_close(f"{prefix}.mean_sym_dyear", sum(s["mean_sym_dyear"] for s in per_s) / len(per_s), exp["mean_sym_dyear"])
    assert_close(f"{prefix}.mean_allo_dyear", sum(s["mean_allo_dyear"] for s in per_s) / len(per_s), exp["mean_allo_dyear"])
    assert_close(
        f"{prefix}.frac_strata_pos_tempo",
        sum(1 for s in per_s if s["delta_tempo"] > 0) / len(per_s),
        exp["frac_strata_pos_tempo"],
    )
    assert_close(
        f"{prefix}.frac_strata_pos_rhythm",
        sum(1 for s in per_s if s["delta_rhythm"] > 0) / len(per_s),
        exp["frac_strata_pos_rhythm"],
    )

    by_cp: dict[tuple[str, str], list[dict]] = defaultdict(list)
    by_cls: dict[object, list[dict]] = defaultdict(list)
    for s in per_s:
        by_cp[(s["clan_a"], s["clan_b"])].append(s)
        by_cls[s["class"]].append(s)

    assert_eq(f"{prefix}.n_clan_pairs", len(by_cp), exp["n_clan_pairs"])
    eq_t = sum(sum(x["delta_tempo"] for x in v) / len(v) for v in by_cp.values()) / len(by_cp)
    eq_r = sum(sum(x["delta_rhythm"] for x in v) / len(v) for v in by_cp.values()) / len(by_cp)
    assert_close(f"{prefix}.equal_clan_pair_delta_tempo", eq_t, exp["equal_clan_pair_delta_tempo"])
    assert_close(f"{prefix}.equal_clan_pair_delta_rhythm", eq_r, exp["equal_clan_pair_delta_rhythm"])

    assert_eq(f"{prefix}.len(by_class)", len(by_cls), len(exp["by_class"]))
    for exp_row in exp["by_class"]:
        items = by_cls[exp_row["class"]]
        assert_eq(f"{prefix}.by_class[{exp_row['class']}].n_strata", len(items), exp_row["n_strata"])
        assert_eq(f"{prefix}.by_class[{exp_row['class']}].n_sym_pairs", sum(x["n_sym"] for x in items), exp_row["n_sym_pairs"])
        assert_eq(f"{prefix}.by_class[{exp_row['class']}].n_allo_pairs", sum(x["n_allo"] for x in items), exp_row["n_allo_pairs"])
        assert_close(
            f"{prefix}.by_class[{exp_row['class']}].delta_tempo",
            sum(x["delta_tempo"] for x in items) / len(items),
            exp_row["delta_tempo"],
        )
        assert_close(
            f"{prefix}.by_class[{exp_row['class']}].delta_rhythm",
            sum(x["delta_rhythm"] for x in items) / len(items),
            exp_row["delta_rhythm"],
        )

    assert_eq(f"{prefix}.len(by_clan_pair)", len(by_cp), len(exp["by_clan_pair"]))
    for exp_row in exp["by_clan_pair"]:
        a, b = exp_row["clan_pair"].split("-")
        items = by_cp[(a, b)]
        assert_eq(f"{prefix}.by_clan_pair[{exp_row['clan_pair']}].n_strata", len(items), exp_row["n_strata"])
        assert_close(
            f"{prefix}.by_clan_pair[{exp_row['clan_pair']}].delta_tempo",
            sum(x["delta_tempo"] for x in items) / len(items),
            exp_row["delta_tempo"],
        )
        assert_close(
            f"{prefix}.by_clan_pair[{exp_row['clan_pair']}].delta_rhythm",
            sum(x["delta_rhythm"] for x in items) / len(items),
            exp_row["delta_rhythm"],
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--s02",
        default=os.environ.get("S02_CSV", ""),
        help="Path to S02 pacific_coda_data.csv (or set S02_CSV env var).",
    )
    parser.add_argument(
        "--results",
        default=str(Path(__file__).resolve().parent / "results.json"),
        help="Path to results.json.",
    )
    args = parser.parse_args()
    if not args.s02:
        print("ERROR: provide --s02 /path/to/pacific_coda_data.csv or set S02_CSV", file=sys.stderr)
        return 2

    s02_path = Path(args.s02)
    res_path = Path(args.results)
    if not s02_path.is_file():
        print(f"ERROR: S02 CSV not found at {s02_path}", file=sys.stderr)
        return 2
    if not res_path.is_file():
        print(f"ERROR: results.json not found at {res_path}", file=sys.stderr)
        return 2

    res = json.loads(res_path.read_text(encoding="utf-8"))

    # 1. Verify SHA-256
    actual_sha = hashlib.sha256(s02_path.read_bytes()).hexdigest()
    assert_eq("input.sha256", actual_sha, EXPECTED_SHA)
    assert_eq("results.input.sha256", res["input"]["sha256"], EXPECTED_SHA)

    # 2. Hygiene
    records, hygiene = parse_and_filter(s02_path)
    for k, v in hygiene.items():
        assert_eq(f"hygiene.{k}", v, res["hygiene"][k])

    gv_meta = compute_grpvar_meta(records)
    loc_of = {g: info[1] for g, info in gv_meta.items()}

    # 3. Primary
    prim_cells = make_cells(records, class_idx=5, min_n=5)
    prim_active = {c[0] for c in prim_cells}
    assert_eq("primary.n_cells", len(prim_cells), res["primary"]["n_cells"])
    assert_eq("primary.n_active_grpvars", len(prim_active), res["primary"]["n_active_grpvars"])

    prim_strata = pair_strata(prim_cells, gv_meta)
    prim_dt, prim_dr, prim_per_s = score_unmatched(prim_strata, loc_of)
    assert_close("primary.delta_tempo", prim_dt, res["primary"]["delta_tempo"])
    assert_close("primary.delta_rhythm", prim_dr, res["primary"]["delta_rhythm"])
    verify_summary("primary", prim_per_s, res["primary"]["summary"])

    prim_perm = perm_test(prim_strata, prim_active, gv_meta, prim_dt, prim_dr, year_matched=False)
    verify_perm("primary.permutation", prim_perm, res["primary"]["permutation"])

    bt_ci, br_ci = boot_ci(prim_cells, prim_active, gv_meta)
    assert_close("primary.bootstrap.tempo_ci95[0]", bt_ci[0], res["primary"]["bootstrap"]["tempo_ci95"][0])
    assert_close("primary.bootstrap.tempo_ci95[1]", bt_ci[1], res["primary"]["bootstrap"]["tempo_ci95"][1])
    assert_close("primary.bootstrap.rhythm_ci95[0]", br_ci[0], res["primary"]["bootstrap"]["rhythm_ci95"][0])
    assert_close("primary.bootstrap.rhythm_ci95[1]", br_ci[1], res["primary"]["bootstrap"]["rhythm_ci95"][1])

    # 4. Year-matched sensitivity
    yr_dt, yr_dr, yr_meta = score_year_matched(prim_strata, loc_of, tol=5.0)
    assert_close("controls.year_matched.delta_tempo", yr_dt, res["controls"]["year_matched"]["delta_tempo"])
    assert_close("controls.year_matched.delta_rhythm", yr_dr, res["controls"]["year_matched"]["delta_rhythm"])
    for k in ("n_strata", "total_sym_pairs", "matched_sym_pairs"):
        assert_eq(f"controls.year_matched.meta.{k}", yr_meta[k], res["controls"]["year_matched"]["meta"][k])
    for k in ("mean_match_year_gap", "frac_strata_pos_tempo", "frac_strata_pos_rhythm"):
        assert_close(f"controls.year_matched.meta.{k}", yr_meta[k], res["controls"]["year_matched"]["meta"][k])
    yr_perm = perm_test(prim_strata, prim_active, gv_meta, yr_dt, yr_dr, year_matched=True)
    verify_perm("controls.year_matched.permutation", yr_perm, res["controls"]["year_matched"]["permutation"])

    # 5. GAL-excluded sensitivity
    ng_records = [r for r in records if r[1] != "GAL"]
    assert_eq("controls.gal_excluded.n_rows", len(ng_records), res["controls"]["gal_excluded"]["n_rows"])
    ng_meta = compute_grpvar_meta(ng_records)
    ng_loc = {g: info[1] for g, info in ng_meta.items()}
    ng_cells = make_cells(ng_records, class_idx=5, min_n=5)
    ng_active = {c[0] for c in ng_cells}
    assert_eq("controls.gal_excluded.n_cells", len(ng_cells), res["controls"]["gal_excluded"]["n_cells"])
    assert_eq("controls.gal_excluded.n_active_grpvars", len(ng_active), res["controls"]["gal_excluded"]["n_active_grpvars"])
    ng_strata = pair_strata(ng_cells, ng_meta)
    ng_dt, ng_dr, ng_per_s = score_unmatched(ng_strata, ng_loc)
    assert_close("controls.gal_excluded.delta_tempo", ng_dt, res["controls"]["gal_excluded"]["delta_tempo"])
    assert_close("controls.gal_excluded.delta_rhythm", ng_dr, res["controls"]["gal_excluded"]["delta_rhythm"])
    verify_summary("controls.gal_excluded", ng_per_s, res["controls"]["gal_excluded"]["summary"])
    ng_perm = perm_test(ng_strata, ng_active, ng_meta, ng_dt, ng_dr, year_matched=False)
    verify_perm("controls.gal_excluded.permutation", ng_perm, res["controls"]["gal_excluded"]["permutation"])

    # 6. Shared non-identity coda-type guard
    valid_ct = [
        r
        for r in records
        if r[6] and r[6].upper() not in INVALID_STR and not r[6].upper().endswith("-NOISE")
    ]
    sh_exp = res["controls"]["shared_coda_type_guard"]
    assert_eq("shared.n_valid_coda_type_rows", len(valid_ct), sh_exp["n_valid_coda_type_rows"])

    ct_clans: dict[str, Counter] = defaultdict(Counter)
    for r in valid_ct:
        ct_clans[r[6]][r[0]] += 1

    kept_cts = sorted(
        ct
        for ct, cnt in ct_clans.items()
        if sum(1 for n in cnt.values() if n >= 5) >= 2 and (max(cnt.values()) / sum(cnt.values())) <= 0.80
    )
    assert_eq("shared.n_shared_coda_types", len(kept_cts), sh_exp["n_shared_coda_types"])
    assert_eq("shared.shared_coda_types", kept_cts, sh_exp["shared_coda_types"])

    kept_ct_set = set(kept_cts)
    sh_records = [r for r in valid_ct if r[6] in kept_ct_set]
    assert_eq("shared.n_shared_rows", len(sh_records), sh_exp["n_shared_rows"])
    sh_cells = make_cells(sh_records, class_idx=6, min_n=3)
    sh_active = {c[0] for c in sh_cells}
    assert_eq("shared.n_cells", len(sh_cells), sh_exp["n_cells"])
    assert_eq("shared.n_active_grpvars", len(sh_active), sh_exp["n_active_grpvars"])
    sh_strata = pair_strata(sh_cells, gv_meta)
    sh_dt, sh_dr, sh_per_s = score_unmatched(sh_strata, loc_of)
    assert_close("shared.delta_tempo", sh_dt, sh_exp["delta_tempo"])
    assert_close("shared.delta_rhythm", sh_dr, sh_exp["delta_rhythm"])
    verify_summary("shared", sh_per_s, sh_exp["summary"])
    sh_perm = perm_test(sh_strata, sh_active, gv_meta, sh_dt, sh_dr, year_matched=False)
    verify_perm("shared.permutation", sh_perm, sh_exp["permutation"])

    # 7. Pre-registered verdict rule
    p_t = prim_perm["tempo"]["p_two_sided"]
    p_r = prim_perm["rhythm"]["p_two_sided"]

    def dir_ok(s: int) -> bool:
        t_opp = (prim_dt * s < 0) and (p_t < 0.01)
        r_opp = (prim_dr * s < 0) and (p_r < 0.01)
        t_pass = (prim_dt * s > 0) and (p_t < 0.01) and (yr_dt * s > 0) and (ng_dt * s > 0) and (sh_dt * s > 0) and not r_opp
        r_pass = (prim_dr * s > 0) and (p_r < 0.01) and (yr_dr * s > 0) and (ng_dr * s > 0) and (sh_dr * s > 0) and not t_opp
        return t_pass or r_pass

    if dir_ok(+1) and not dir_ok(-1):
        exp_verdict = "CHARACTER_DISPLACEMENT"
    elif dir_ok(-1) and not dir_ok(+1):
        exp_verdict = "LOCAL_CONVERGENCE"
    else:
        exp_verdict = "NULL_OR_MIXED"

    assert_eq("verdict.verdict", exp_verdict, res["verdict"]["verdict"])
    assert_close("verdict.primary_tempo_p", p_t, res["verdict"]["primary_tempo_p"])
    assert_close("verdict.primary_rhythm_p", p_r, res["verdict"]["primary_rhythm_p"])

    print(
        "PASS: second implementation matches results.json exactly "
        f"(eligible={hygiene['eligible_codas']}, strata={len(prim_per_s)}, "
        f"primary delta_tempo={prim_dt:+.5f} p={p_t:.3f}, "
        f"delta_rhythm={prim_dr:+.5f} p={p_r:.3f}, verdict={exp_verdict})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
