#!/usr/bin/env python3
"""Independent Python 3 stdlib verifier for T261227-b201 (zero imports from pipeline.py, score.py,
or build_schedule.py).

Recomputes direct-path-selected cohorts, 5-outcome partitions under exact stationary seabed
geometry in 42-digit Decimal, PR #3794 half-plane feasibility bounds (full-track AND standalone
Half-1 / Half-2 across candidate heights; dual {10, 14.5} m on PHR B + {10, 20} m sensitivity),
equal-encounter rate, week-aware permutation p-values, LOO ranges, long-window/no-ladd/signflip
subgroups, p2_both_ge2, class_counts, alt/s9 sensitivities, verdicts, non-vacuous noise controls,
direct_only_ab, frozen blocked_dates.tsv exclusions, and fail-closed Stage-B error gating.
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import random
import sys
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, getcontext

getcontext().prec = 42
D = Decimal
EPS = D("0.000001")
C = D("1500")
M = D("1.5")
Q_MIN = D("2")
Q_DIR = D("1.5")
MIN_CUTS = 16
TOL = D("0.15")
LOW = D("3.74")
EDGE_LO = D("2.24")
EDGE_HI = D("9.96")
SHIFT_TOL = D("0.50")
ENC_GAP_S = 21600.0
PERM_DRAWS = 2000
PERM_SEED = 404
ERR_MAX_FRAC = 0.05


def dec(row: dict, col: str) -> Decimal | None:
    s = row.get(col, "")
    if not s:
        return None
    v = D(s)
    return v if v.is_finite() else None


def non_edge(vals: list[Decimal]) -> bool:
    return all(EDGE_LO < v < EDGE_HI for v in vals)


def grad(lag_m: Decimal, depth_m: Decimal) -> Decimal:
    x = lag_m / (D(2) * depth_m)
    return x / (D(1) - x * x).sqrt()


def pair_bound(ld: Decimal, le: Decimal, H: Decimal, h: Decimal, T: Decimal, S: Decimal, W: Decimal, stress: bool) -> tuple[bool, bool, Decimal, Decimal] | None:
    """PR #3794 audit.py half-plane feasibility form (algebraically independent of score.py)."""
    V = D(20) if stress else D(10)
    tol = D("0.50") if stress else D("0.25")
    pad = D("2.01") if stress else D("0.01")
    a = M * (ld - tol)
    b = M * (le + tol)
    s0 = M * (S - D(1))
    s1 = M * max(D(0), S - W - D(1))
    if not (D(0) <= a < D(2) * h and D(0) <= b < D(2) * h and D(0) <= s1 <= s0 < D(2) * H):
        return None
    A, B, P, Q = grad(a, h), grad(b, h), grad(s0, H), grad(s1, H)
    U = H + h
    L = V * C * (T + pad) / (C - V)
    u = (D(1) + A * A).sqrt()
    v = (D(1) + B * B).sqrt()
    upper = (U + L * u) / (P + A)
    lo = U - b / D(2) - L * v
    med = lo - max(D(0), B - P) * upper > EPS
    near = U / (A + Q)
    far = (U - b / D(2)) / (B - Q) if B > Q else D("Infinity")
    need = max(D(0), far - near)
    rng = med or (need > L + EPS)
    return med, rng, need, L


def _t3794_h(row: dict, h: Decimal, stress: bool) -> dict:
    H, T, S, W = D(row["z_h_m"]), D(row["dur_s"]), D(row["dt_med_ms"]), D(row["dt_drift_ms"])
    d1, d2, e1, e2 = (dec(row, f"{k}_ipi_ms") for k in ("d1", "d2", "e1", "e2"))
    qd1, qd2, qe1, qe2 = (dec(row, f"{k}_q") or D(0) for k in ("d1", "d2", "e1", "e2"))
    o1 = min(qd1, qe2) if (d1 is not None and e2 is not None) else D(-1)
    o2 = min(qd2, qe1) if (d2 is not None and e1 is not None) else D(-1)
    ld, le = (d1, e2) if o1 >= o2 else (d2, e1)
    if ld is None or le is None:
        return {"abstain": True, "median": False, "range": False, "full_union": False, "union_same_half": False}
    main = pair_bound(ld, le, H, h, T, S, W, stress)
    if main is None:
        return {"abstain": True, "median": False, "range": False, "full_union": False, "union_same_half": False}
    med, rng, _need, L = main
    same = D(0)
    for li, qi, lj, qj in ((d1, qd1, e1, qe1), (d2, qd2, e2, qe2)):
        if li is not None and lj is not None and min(qi, qj) >= Q_MIN:
            sh = pair_bound(li, lj, H, h, T, S, W, stress)
            if sh is not None:
                same += sh[2]
    full_u = rng or same > L + EPS
    half_excl = False
    for hk, li, qi, lj, qj in (("h1", d1, qd1, e1, qe1), ("h2", d2, qd2, e2, qe2)):
        hd, hs, hw = dec(row, f"{hk}_dur_s"), dec(row, f"{hk}_dt_med_ms"), dec(row, f"{hk}_dt_drift_ms")
        if hd is not None and hs is not None and hw is not None and li is not None and lj is not None and min(qi, qj) >= Q_MIN:
            hb = pair_bound(li, lj, H, h, hd, hs, hw, stress)
            if hb is not None and hb[1]:
                half_excl = True
    return {"abstain": False, "median": med, "range": rng, "full_union": full_u, "union_same_half": full_u or half_excl}


def cand_heights(row: dict) -> list[Decimal]:
    src = row.get("h_bot_source", "metadata_json")
    if src == "phrb_dual_10_14.5m":
        return [D(10), D("14.5")]
    return [D(row["h_bot_m"])]


def exact_seabed_e_dec(ld: Decimal, dt: Decimal, H: Decimal, h: Decimal) -> Decimal | None:
    a, s = M * ld, M * dt
    if not (D(0) < a < D(2) * h and D(0) < s < D(2) * H):
        return None
    z = (D(2) * h * (H + h) / a - a / D(2) + s / D(2)) / (D(2) * H / s + D(2) * h / a)
    d = D(2) * H * z / s - s / D(2)
    if z <= D(0) or z >= H or d <= abs(H - z):
        return None
    r2 = d * d - (H - z) * (H - z)
    if r2 < D(0):
        return None
    e = (r2 + (H + z) * (H + z)).sqrt()
    eb = (r2 + (H + D(2) * h + z) * (H + D(2) * h + z)).sqrt()
    return (eb - e) / M


def exact_seabed_interval_dec(row: dict, ld: Decimal) -> tuple[Decimal, Decimal] | None:
    H, S = dec(row, "z_h_m"), dec(row, "dt_med_ms")
    if H is None or H <= D(0) or S is None or S <= D(0):
        bs = dec(row, "bot_shift_pred_ms")
        return (ld + bs, ld + bs) if bs is not None else None
    hs_ends = cand_heights(row)
    h_lo, h_hi = min(hs_ends), max(hs_ends)
    hs = [h_lo] if h_hi <= h_lo else [h_lo + (h_hi - h_lo) * D(i) / D(16) for i in range(17)]
    vals = [v for h in hs if (v := exact_seabed_e_dec(ld, S, H, h)) is not None]
    return (min(vals), max(vals)) if vals else None


def eff_date_week(row: dict) -> tuple[str, str]:
    b = row.get("block_utc", "")
    if b and b != "unknown" and len(b) >= 10:
        try:
            dt = datetime.strptime(b[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
            iy, iw, _ = dt.isocalendar()
            return b[:10], f"{iy}-W{iw:02d}"
        except ValueError:
            pass
    return row["date_utc"], row["iso_week"]


BLOCKED_DATES_SHA256 = "fbf8a2d6e73426a2bdd5450f0805c2b49f23f53497d800b9c9a3ca53ca57c470"


def load_blocked(path: pathlib.Path, verify_sha256: bool = True) -> dict[str, set[str]]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing frozen blocked_dates manifest: {path}")
    if verify_sha256:
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != BLOCKED_DATES_SHA256:
            raise ValueError(f"blocked_dates.tsv SHA-256 mismatch: got {got}, expected {BLOCKED_DATES_SHA256}")
    blocked: dict[str, set[str]] = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if not reader.fieldnames or not {"deployment", "date_utc"}.issubset(set(reader.fieldnames)):
            raise ValueError(f"Invalid blocked_dates header in {path}: {reader.fieldnames}")
        for row in reader:
            dep = row.get("deployment", "").strip()
            ds = row.get("date_utc", "").strip()
            if dep and ds:
                blocked.setdefault(dep, set()).add(ds)
    if not blocked:
        raise ValueError(f"Empty blocked_dates manifest: {path}")
    return blocked


def check_t3794(row: dict, h_override: Decimal | list[Decimal] | None, stress: bool) -> dict:
    if isinstance(h_override, list):
        hs = h_override
    elif h_override is not None:
        hs = [h_override]
    else:
        hs = cand_heights(row)
    vs = [_t3794_h(row, h, stress) for h in hs]
    return {
        "abstain": any(v["abstain"] for v in vs),
        "median": all(v["median"] for v in vs),
        "range": all(v["range"] for v in vs),
        "full_union": all(v["full_union"] for v in vs),
        "union_same_half": all(v["union_same_half"] for v in vs),
    }


def outcome(row: dict, d1: Decimal, d2: Decimal) -> str:
    e1, e2 = dec(row, "e1_ipi_ms"), dec(row, "e2_ipi_ms")
    c1 = e1 is not None and (dec(row, "e1_q") or D(0)) >= Q_MIN and non_edge([e1])
    c2 = e2 is not None and (dec(row, "e2_q") or D(0)) >= Q_MIN and non_edge([e2])
    if c1 and c2:
        vals = [d1, d2, e1, e2]
        if max(vals) - min(vals) <= TOL:
            return "matched_4h"
    iv1 = exact_seabed_interval_dec(row, d1)
    iv2 = exact_seabed_interval_dec(row, d2)
    if c1 and iv1 is not None and abs(e1 - d1) > TOL and (iv1[0] - SHIFT_TOL <= e1 <= iv1[1] + SHIFT_TOL):
        return "shifted_seabed"
    if c2 and iv2 is not None and abs(e2 - d2) > TOL and (iv2[0] - SHIFT_TOL <= e2 <= iv2[1] + SHIFT_TOL):
        return "shifted_seabed"
    if iv1 is not None and (iv1[1] - d1) > SHIFT_TOL and (dec(row, "e1_shift_d1_q") or D(0)) >= Q_MIN and (e1 is None or abs(e1 - d1) > TOL):
        return "shifted_seabed"
    if iv2 is not None and (iv2[1] - d2) > SHIFT_TOL and (dec(row, "e2_shift_d2_q") or D(0)) >= Q_MIN and (e2 is None or abs(e2 - d2) > TOL):
        return "shifted_seabed"
    if c1 or c2:
        vals = [d1, d2] + ([e1] if c1 else []) + ([e2] if c2 else [])
        return "disagreed_other" if (max(vals) - min(vals) > TOL) else "partial_agree"
    return "echo_unclear"


def enc_stats(pairs: list[tuple[dict, str]]) -> tuple[int, float]:
    if not pairs:
        return 0, 0.0
    by_dep: dict[str, list[tuple[float, str]]] = {}
    for r, o in pairs:
        b = r.get("block_utc", "")
        if b and b != "unknown":
            ts = datetime.strptime(b, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() + float(r.get("track_start_s") or 0.0)
        else:
            ts = datetime.strptime(r["date_utc"], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() + float(r.get("track_start_s") or 0.0)
        by_dep.setdefault(r["deployment"], []).append((ts, o))
    rates = []
    for lst in by_dep.values():
        lst.sort(key=lambda x: x[0])
        grp = [lst[0][1]]
        for i in range(1, len(lst)):
            if lst[i][0] - lst[i - 1][0] > ENC_GAP_S:
                rates.append(sum(1 for x in grp if x == "matched_4h") / float(len(grp)))
                grp = []
            grp.append(lst[i][1])
        rates.append(sum(1 for x in grp if x == "matched_4h") / float(len(grp)))
    return len(rates), sum(rates) / float(len(rates))


def sens_ok(row: dict, tag: str) -> bool:
    vs = [dec(row, f"{k}_{tag}_ms") for k in ("d1", "d2", "e1", "e2")]
    qs = [dec(row, f"{k}_{tag}_q") or D(0) for k in ("d1", "d2", "e1", "e2")]
    if any(v is None for v in vs) or min(qs) < Q_MIN:
        return False
    dvs = [v for v in vs if v is not None]
    return non_edge(dvs) and max(dvs) - min(dvs) <= TOL


def verify_group(rows: list[dict], low_only: bool) -> dict:
    coh = []
    for r in rows:
        d1, d2 = dec(r, "d1_ipi_ms"), dec(r, "d2_ipi_ms")
        qd1, qd2 = dec(r, "d1_q") or D(0), dec(r, "d2_q") or D(0)
        if d1 is None or d2 is None or min(qd1, qd2) < Q_MIN or not non_edge([d1, d2]) or abs(d1 - d2) > TOL:
            continue
        if (low_only and max(d1, d2) >= LOW) or ((not low_only) and max(d1, d2) < LOW):
            continue
        coh.append((r, d1, d2, outcome(r, d1, d2)))
    oc = Counter(o for _, _, _, o in coh)
    mt = [(r, d1, d2) for r, d1, d2, o in coh if o == "matched_4h"]
    ec_pairs = [(r, o) for r, _, _, o in coh if o not in ("echo_unclear", "partial_agree")]
    ec = [r for r, _ in ec_pairs]
    nd, ne, nm = len(coh), len(ec), len(mt)
    re_ = (nm / float(ne)) if ne else 0.0
    ra_ = (nm / float(nd)) if nd else 0.0
    n_enc, eq_enc = enc_stats(ec_pairs)

    def loo_rng(key: str) -> list[float] | None:
        kfn = (lambda r: eff_date_week(r)[0]) if key == "date_utc" else (lambda r: r[key])
        grps = sorted({kfn(r) for r in ec})
        if len(grps) < 2:
            return None
        rs = []
        for g in grps:
            sub = [o for r, o in ec_pairs if kfn(r) != g]
            if sub:
                rs.append(sum(1 for o in sub if o == "matched_4h") / float(len(sub)))
        return [round(min(rs), 4), round(max(rs), 4)]

    p2_ok = sum(
        1 for r, _, _ in mt
        if max(dec(r, "d1_p2_ratio") or D(0), dec(r, "d2_p2_ratio") or D(0)) >= Q_MIN
        and max(dec(r, "e1_p2_ratio") or D(0), dec(r, "e2_p2_ratio") or D(0)) >= Q_MIN
    )
    tst_m = sum(
        1 for r, _, _ in mt
        if min(int(float(r.get(f"noise_{k}_n") or 0)) for k in ("d1", "d2", "e1", "e2")) >= MIN_CUTS
    )

    pool = []
    for r, d1, d2, _ in coh:
        e1, e2 = dec(r, "e1_ipi_ms"), dec(r, "e2_ipi_ms")
        if e1 is not None and e2 is not None and min(dec(r, "e1_q") or D(0), dec(r, "e2_q") or D(0)) >= Q_MIN and non_edge([e1, e2]):
            pool.append((eff_date_week(r)[1], d1, d2, e1, e2))
    dec_n = dec_h = 0
    for w1, d1, d2, _, _ in pool:
        for w2, _, _, e1, e2 in pool:
            if w1 == w2:
                continue
            dec_n += 1
            if max(d1, d2, e1, e2) - min(d1, d2, e1, e2) <= TOL:
                dec_h += 1
    dr = (dec_h / float(dec_n)) if dec_n else 0.0

    perm_p = None
    if len(pool) >= 4 and len({x[0] for x in pool}) >= 2 and ne > 0:
        rng = random.Random(PERM_SEED)
        ge = 0
        idxs = list(range(len(pool)))
        for _ in range(PERM_DRAWS):
            perm = idxs[:]
            rng.shuffle(perm)
            dh = 0
            for i, j in enumerate(perm):
                comb = (pool[i][1], pool[i][2], pool[j][3], pool[j][4])
                if max(comb) - min(comb) <= TOL:
                    dh += 1
            if dh / float(len(pool)) >= re_ - 1e-12:
                ge += 1
        perm_p = round((1 + ge) / float(1 + PERM_DRAWS), 6)

    c2_n = c2_h = 0
    for r in rows:
        offers = []
        for dk, ek in (("d1", "e2"), ("d2", "e1")):
            dv, ev = dec(r, f"{dk}_ipi_ms"), dec(r, f"{ek}_ipi_ms")
            if dv is not None and ev is not None:
                offers.append((min(dec(r, f"{dk}_q") or D(0), dec(r, f"{ek}_q") or D(0)), dv, ev))
        if not offers:
            continue
        qb, dv, ev = max(offers, key=lambda x: x[0])
        if qb < Q_MIN or not non_edge([dv, ev]):
            continue
        if (low_only and max(dv, ev) >= LOW) or ((not low_only) and max(dv, ev) < LOW):
            continue
        c2_n += 1
        if abs(dv - ev) <= TOL:
            c2_h += 1

    tn = [check_t3794(r, None, False) for r, _, _ in mt]
    t10 = [check_t3794(r, D(10), False) for r, _, _ in mt]
    t14 = [check_t3794(r, D("14.5"), False) for r, _, _ in mt]
    t20 = [check_t3794(r, D(20), False) for r, _, _ in mt]
    td1020 = [check_t3794(r, [D(10), D(20)], False) for r, _, _ in mt]
    ts = [check_t3794(r, None, True) for r, _, _ in mt]

    by_dep = {
        dep: {
            "n_e_clear": sum(1 for r, _ in ec_pairs if r["deployment"] == dep),
            "matched_4h": sum(1 for r, o in ec_pairs if r["deployment"] == dep and o == "matched_4h"),
            "shifted_seabed": sum(1 for r, o in ec_pairs if r["deployment"] == dep and o == "shifted_seabed"),
            "n_dates": len({eff_date_week(r)[0] for r, _ in ec_pairs if r["deployment"] == dep}),
        }
        for dep in sorted({r["deployment"] for r in ec})
    }
    return {
        "n_direct_cohort": nd,
        "n_e_clear": ne,
        "matched_4h": nm,
        "shifted_seabed": oc["shifted_seabed"],
        "disagreed_other": oc["disagreed_other"],
        "partial_agree": oc["partial_agree"],
        "echo_unclear": oc["echo_unclear"],
        "rate_among_e_clear": round(re_, 6),
        "equal_encounter_rate": round(eq_enc, 6),
        "rate_among_all_direct": round(ra_, 6),
        "n_encounters": n_enc,
        "n_dates": len({eff_date_week(r)[0] for r in ec}),
        "n_weeks": len({eff_date_week(r)[1] for r in ec}),
        "n_deployments": len({r["deployment"] for r in ec}),
        "by_deployment": by_dep,
        "loo_date": loo_rng("date_utc"),
        "loo_deployment": loo_rng("deployment"),
        "decoy_hit": dec_h,
        "decoy_n": dec_n,
        "decoy_rate": round(dr, 6),
        "excess_pp": round((re_ - dr) * 100.0, 2) if ne and dec_n else None,
        "perm_p": perm_p,
        "t3794_nom_median_excl": sum(1 for x in tn if x["median"]),
        "t3794_nom_range_excl": sum(1 for x in tn if x["range"]),
        "t3794_full_union_excl": sum(1 for x in tn if x["full_union"]),
        "t3794_nom_union_excl": sum(1 for x in tn if x["union_same_half"]),
        "t3794_nom_abstain": sum(1 for x in tn if x["abstain"]),
        "t3794_h10_union_excl": sum(1 for x in t10 if x["union_same_half"]),
        "t3794_h14_5_union_excl": sum(1 for x in t14 if x["union_same_half"]),
        "t3794_h20_union_excl": sum(1 for x in t20 if x["union_same_half"]),
        "t3794_dual_10_20_union_excl": sum(1 for x in td1020 if x["union_same_half"]),
        "t3794_stress_union_excl": sum(1 for x in ts if x["union_same_half"]),
        "p2_both_ge2": p2_ok,
        "tested_4h_matched": tst_m,
        "alt_match_4h": sum(1 for r, _, _ in mt if sens_ok(r, "alt")),
        "s9_match_4h": sum(1 for r, _, _ in mt if sens_ok(r, "s9")),
        "compat_2h_clear": c2_n,
        "compat_2h_match": c2_h,
    }


def verify_noise(rows: list[dict]) -> dict:
    tst = clr = mt = low_mt = 0
    for r in rows:
        ns = [int(float(r.get(f"noise_{k}_n") or 0)) for k in ("d1", "d2", "e1", "e2")]
        if min(ns) >= MIN_CUTS:
            tst += 1
        vs = [dec(r, f"noise_{k}_ms") for k in ("d1", "d2", "e1", "e2")]
        qs = [dec(r, f"noise_{k}_q") or D(0) for k in ("d1", "d2", "e1", "e2")]
        if any(v is None for v in vs) or min(qs) < Q_MIN:
            continue
        dvs = [v for v in vs if v is not None]
        if not non_edge(dvs):
            continue
        clr += 1
        if max(dvs) - min(dvs) <= TOL:
            mt += 1
            if max(dvs) < LOW:
                low_mt += 1
    return {"tested_4h": tst, "clear_4h": clr, "match_4h": mt, "low_match_4h": low_mt}


def verify_direct_only(rows: list[dict]) -> dict:
    p = ec = ea = es = 0
    for r in rows:
        d1, d2 = dec(r, "d1_ipi_ms"), dec(r, "d2_ipi_ms")
        if d1 is None or d2 is None or min(dec(r, "d1_q") or D(0), dec(r, "d2_q") or D(0)) < Q_DIR:
            continue
        if max(d1, d2) >= LOW or not non_edge([d1, d2]) or abs(d1 - d2) > TOL:
            continue
        p += 1
        dm = (d1 + d2) / D(2)
        iv = exact_seabed_interval_dec(r, dm)
        clr = [v for k in ("e1", "e2") if (v := dec(r, f"{k}_ipi_ms")) is not None and (dec(r, f"{k}_q") or D(0)) >= Q_DIR]
        if clr:
            ec += 1
            if any(abs(v - dm) <= TOL for v in clr):
                ea += 1
            elif iv is not None and any(iv[0] - SHIFT_TOL <= v <= iv[1] + SHIFT_TOL for v in clr):
                es += 1
    return {"direct_low_pairs": p, "with_clear_echo": ec, "echo_agrees": ea, "echo_shifted": es}


def verify_verdict(st: dict, nz: dict, failed_closed: bool = False) -> str:
    if failed_closed:
        return "FAILED_CLOSED"
    n, m = st["n_e_clear"], st["matched_4h"]
    if n < 10 or st["n_dates"] < 4 or st["n_encounters"] < 4:
        return "UNDERPOWERED"
    rate = st["rate_among_e_clear"]
    if rate < 0.50 or st["shifted_seabed"] > m:
        return "REFUTED"
    tf = (st["t3794_nom_union_excl"] / float(m)) if m > 0 else 0.0
    nok = st["tested_4h_matched"] >= max(1, m // 2) and nz["low_match_4h"] == 0 and (nz["clear_4h"] == 0 or nz["match_4h"] / float(nz["clear_4h"]) <= 0.05)
    dok = st["decoy_n"] > 0 and st["excess_pp"] is not None and st["excess_pp"] >= 25.0 and st["perm_p"] is not None and st["perm_p"] <= 0.01
    if st["n_deployments"] >= 2 and rate >= 0.75 and st["equal_encounter_rate"] >= 0.75 and dok and st["shifted_seabed"] == 0 and m > 0 and tf >= 0.75 and nok:
        return "CONFIRMED"
    return "UNDECIDED"


def verify_against_summary(
    tracks_path: pathlib.Path,
    expected: dict,
    proc_path: pathlib.Path | None = None,
    blocked_path: pathlib.Path | None = None,
) -> list[str]:
    if not tracks_path.is_file():
        raise FileNotFoundError(f"Missing tracks file: {tracks_path}")
    with tracks_path.open(encoding="utf-8", newline="") as f:
        raw_tracks = list(csv.DictReader(f, delimiter="\t"))
    blk_p = blocked_path if blocked_path is not None else (pathlib.Path(__file__).resolve().parent / "blocked_dates.tsv")
    blocked = load_blocked(blk_p, verify_sha256=(blocked_path is None))
    tracks = []
    n_excl_blk = 0
    for r in raw_tracks:
        if r["stratum"] in ("A", "B"):
            bdate, _ = eff_date_week(r)
            if bdate in blocked.get(r["deployment"], set()):
                n_excl_blk += 1
                continue
        tracks.append(r)

    failed_closed = False
    mismatches: list[str] = []
    if proc_path is not None:
        if not proc_path.is_file():
            raise FileNotFoundError(f"Missing processed file: {proc_path}")
        with proc_path.open(encoding="utf-8", newline="") as f:
            prows = list(csv.DictReader(f, delimiter="\t"))
        nb = sum(1 for r in prows if r.get("error"))
        pkeys = [(r.get("stratum", ""), r.get("deployment", ""), r.get("file_name", "")) for r in prows]
        sum_trk = sum(int(r.get("n_tracks") or 0) for r in prows)
        failed_closed = (
            len(prows) == 0
            or (nb / float(len(prows)) > ERR_MAX_FRAC)
            or len(set(pkeys)) != len(prows)
            or sum_trk != len(raw_tracks)
        )
        screen_p = proc_path.parent / "screen.tsv"
        if not failed_closed and screen_p.is_file():
            with screen_p.open(encoding="utf-8", newline="") as f:
                srows = list(csv.DictReader(f, delimiter="\t"))
            serr = sum(1 for r in srows if r.get("screen_err"))
            if not srows or (serr / float(len(srows)) > ERR_MAX_FRAC):
                failed_closed = True
            else:
                hset = {
                    (r.get("stratum", ""), r.get("deployment", ""), r.get("file_name", ""))
                    for r in srows
                    if not r.get("screen_err") and int(r.get("screen_pass") or 0) == 1
                }
                if not set(pkeys).issubset(hset):
                    failed_closed = True
                for st in ("A", "B"):
                    dh = Counter(dep for s, dep, _ in hset if s == st)
                    if sum(1 for s, _, _ in pkeys if s == st) != min(90, sum(min(30, c) for c in dh.values())):
                        failed_closed = True
        for k, v in (
            ("processed_checked", True),
            ("n_processed_files", len(prows)),
            ("n_stage_b_errors", nb),
            ("stage_b_failed_closed", failed_closed),
        ):
            if v != expected.get(k):
                mismatches.append(f"{k}: check={v} score={expected.get(k)}")

    sa_fm = [r for r in tracks if r["stratum"] == "A" and r["track_class"] in ("foraging", "mixed")]
    sab_fm = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] in ("foraging", "mixed")]
    sab_for = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] == "foraging"]
    sab_mix = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] == "mixed"]
    sab_all = [r for r in tracks if r["stratum"] in ("A", "B")]

    a_low, ab_low = verify_group(sa_fm, True), verify_group(sab_fm, True)
    nz_a, nz_ab = verify_noise(sa_fm), verify_noise(sab_fm)
    checks = {
        "stratum_a_fm_low": a_low,
        "stratum_a_fm_high": verify_group(sa_fm, False),
        "stratum_ab_fm_low": ab_low,
        "stratum_ab_fm_high": verify_group(sab_fm, False),
        "stratum_ab_fm_low_long120": verify_group([r for r in sab_fm if (dec(r, "dur_s") or D(0)) >= D(120)], True),
        "stratum_ab_fm_low_long180": verify_group([r for r in sab_fm if (dec(r, "dur_s") or D(0)) >= D(180)], True),
        "stratum_ab_fm_low_npairs80": verify_group([r for r in sab_fm if int(float(r.get("n_pairs") or 0)) >= 80], True),
        "stratum_ab_fm_low_no_ladd": verify_group([r for r in sab_fm if r["deployment"] != "ladd_d_03"], True),
        "stratum_ab_fm_low_signflip": verify_group([r for r in sab_fm if int(float(r.get("dsnr_sign_flip") or 0)) == 1], True),
        "stratum_ab_foraging_low": verify_group(sab_for, True),
        "stratum_ab_mixed_low": verify_group(sab_mix, True),
        "stratum_ab_all_low": verify_group(sab_all, True),
        "noise_a_fm": nz_a,
        "noise_ab_fm": nz_ab,
        "direct_only_ab": verify_direct_only(sab_fm),
    }
    for k, v in (
        ("n_tracks_total", len(tracks)),
        ("n_tracks_raw", len(raw_tracks)),
        ("n_excluded_block_utc_overlap", n_excl_blk),
    ):
        if v != expected.get(k):
            mismatches.append(f"{k}: check={v} score={expected.get(k)}")
    exp_cls = {f"{s}:{c}": n for (s, c), n in sorted(Counter((r["stratum"], r["track_class"]) for r in tracks).items())}
    if exp_cls != expected.get("class_counts"):
        mismatches.append(f"class_counts: check={exp_cls} score={expected.get('class_counts')}")
    for sec, got in checks.items():
        exp = expected[sec]
        for k, v in got.items():
            ev = exp.get(k)
            if isinstance(v, float) and isinstance(ev, float):
                if abs(v - ev) > 1e-6:
                    mismatches.append(f"{sec}.{k}: check={v} score={ev}")
            elif v != ev:
                mismatches.append(f"{sec}.{k}: check={v} score={ev}")
    for vk, gv in (
        ("stratum_a_verdict", verify_verdict(a_low, nz_a, failed_closed)),
        ("stratum_ab_verdict", verify_verdict(ab_low, nz_ab, failed_closed)),
    ):
        if gv != expected.get(vk):
            mismatches.append(f"{vk}: check={gv} score={expected.get(vk)}")
    return mismatches


def main() -> int:
    if len(sys.argv) not in (3, 4):
        raise SystemExit("Usage: check.py <tracks.tsv> <score_output.json> [processed.tsv]")
    tracks_p = pathlib.Path(sys.argv[1])
    exp = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
    proc_p = pathlib.Path(sys.argv[3]) if len(sys.argv) == 4 else None
    mm = verify_against_summary(tracks_p, exp, proc_p)
    if mm:
        print("CHECK FAIL:")
        for m in mm:
            print("  -", m)
        return 1
    if exp.get("stage_b_failed_closed"):
        print("CHECK FAIL: stage_b_failed_closed (0 parity mismatches)")
        return 1
    print("CHECK PASS (0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
