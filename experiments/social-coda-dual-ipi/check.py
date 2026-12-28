#!/usr/bin/env python3
"""Independent Python 3 stdlib verifier for T04 (zero imports from pipeline.py or score.py).

Recomputes direct-path-selected cohorts, 5-outcome partitions, PR #3794 half-plane feasibility
bounds in 42-digit Decimal (dual h_bot for DCLDE {10,20} m and PHR B {10,14.5} m), week-aware
permutation p-values, encounter counts, LOO date/deployment ranges, p2_both_ge2, class_counts,
alt/s9 sensitivities, verdicts, non-vacuous noise controls, direct_only_ab, processed errors,
and Stratum C.
"""
from __future__ import annotations

import csv
import json
import pathlib
import random
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal, getcontext

getcontext().prec = 42
D = Decimal
EPS = D("0.000001")
C = D("1500")
M = D("1.5")
Q_MIN = D("2")
Q_DIR = D("1.5")
MIN_CUTS = 8
TOL = D("0.15")
LOW = D("3.74")
EDGE_LO = D("2.24")
EDGE_HI = D("9.96")
SHIFT_TOL = D("0.50")
BRIDGE_DIFF = D("0.30")
ENC_GAP_S = 21600.0
PERM_DRAWS = 2000
PERM_SEED = 404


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
        return {"abstain": True, "median": False, "range": False, "union_same_half": False}
    main = pair_bound(ld, le, H, h, T, S, W, stress)
    if main is None:
        return {"abstain": True, "median": False, "range": False, "union_same_half": False}
    med, rng, _need, L = main
    same = D(0)
    for li, qi, lj, qj in ((d1, qd1, e1, qe1), (d2, qd2, e2, qe2)):
        if li is not None and lj is not None and min(qi, qj) >= Q_MIN:
            sh = pair_bound(li, lj, H, h, T, S, W, stress)
            if sh is not None:
                same += sh[2]
    return {"abstain": False, "median": med, "range": rng, "union_same_half": rng or same > L + EPS}


def cand_heights(row: dict) -> list[Decimal]:
    src = row.get("h_bot_source", "metadata_json")
    if src == "dclde_dual_10_20m":
        return [D(10), D(20)]
    if src == "phrb_dual_10_14.5m":
        return [D(10), D("14.5")]
    return [D(row["h_bot_m"])]


def exact_seabed_e_dec(ld: Decimal, dt: Decimal, H: Decimal, h: Decimal) -> Decimal | None:
    """Independent 42-digit Decimal exact stationary seabed bounce echo lag."""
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


def load_blocked_dates_independent(repo_root: pathlib.Path) -> dict[str, set[str]]:
    """Pure-stdlib independent loader of prior-study +-1 day blocked dates (zero imports from build_schedule)."""
    st_path = repo_root / "experiments/who-calls-next/stretches.csv"
    if not st_path.is_file():
        return {}
    blocked: dict[str, set[str]] = {}
    stamp_re = re.compile(r"_(\d{6}|\d{8})_(\d{6})")
    short_map = {"equator": "equator_a", "kingman": "kingman_a", "kauai": "kauai_a", "saipan": "saipan_a", "tinian": "tinian_a", "wake": "wake_s", "ladd": "ladd_d"}

    def norm_dep(raw: str) -> str:
        b = raw.rsplit("/", 1)[-1].lower()
        if b.startswith("pipan_"):
            b = b[6:]
        m = re.match(r"^(equator_a|kingman_a|palmyra_ns|palmyra_wt|tinian_a|wake_s|ladd_d|phr_a|phr_b|kauai_a|saipan_a|hawaii_k)_(\d{2})", b)
        if m:
            return f"{m.group(1)}_{m.group(2)}"
        m2 = re.match(r"^(equator|kingman|kauai|saipan|tinian|wake|ladd)_(\d{2})(?:$|_)", b)
        if m2:
            return f"{short_map[m2.group(1)]}_{m2.group(2)}"
        if b.startswith("gofmx_dt08"):
            return "gofmx-dt_08"
        if b.startswith("hat04a") or b.startswith("hat_a_04"):
            return "hat-a_04"
        if b.startswith("jax11d") or b.startswith("jax_d_11"):
            return "jax-d_11"
        return ""

    def blk(dep: str, dstr: str) -> None:
        if not dep:
            return
        d0 = datetime.strptime(dstr, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        s = blocked.setdefault(dep, set())
        for dl in (-1, 0, 1):
            s.add((d0 + timedelta(days=dl)).strftime("%Y-%m-%d"))

    for rel in (
        "experiments/deep-callers/recordings.csv", "experiments/who-calls-next/recordings.csv",
        "experiments/echo-tells-who/recordings.csv", "experiments/own-clicks/recordings.csv",
        "experiments/seabed-copy/recordings.csv", "experiments/pacific-fast-start/seabed-echo.csv",
        "experiments/weber-openwhale/openwhale_5_10_even_candidates.csv",
        "experiments/pacific-fast-start/recordings.csv", "experiments/pacific-pace-hour/files.csv",
        "experiments/quake-silence/files.csv",
    ):
        with (repo_root / rel).open(newline="") as f:
            for row in csv.DictReader(f):
                fn = (row.get("file") or row.get("recording") or row.get("name") or "").strip()
                if not fn:
                    continue
                base = fn.rsplit("/", 1)[-1]
                dep = row.get("deployment", "").strip() or norm_dep(base)
                ms = stamp_re.findall(base)
                if dep and ms:
                    dp = ms[-1][0]
                    fd = dp if len(dp) == 8 else "20" + dp
                    blk(dep, f"{fd[:4]}-{fd[4:6]}-{fd[6:8]}")
    with st_path.open(newline="") as f:
        for row in csv.DictReader(f):
            dep, st = row.get("deployment", "").strip(), row.get("file", "").strip()
            if dep and len(st) >= 8 and st[:8].isdigit():
                blk(dep, f"{st[:4]}-{st[4:6]}-{st[6:8]}")
    for rel, dc, uc in (
        ("experiments/pacific-pace-hour/pieces.csv", "deployment", "utc"),
        ("experiments/pacific-pace-hour/second.csv", "deployment", "utc"),
        ("experiments/pacific-fast-start/minutes.csv", "recorder", "utc"),
        ("experiments/pacific-fast-start/calls.csv", "recorder", "utc"),
        ("experiments/pacific-fast-start/calls_weak.csv", "recorder", "utc"),
        ("experiments/pacific-fast-start/surface.csv", "recorder", "utc"),
    ):
        with (repo_root / rel).open(newline="") as f:
            for row in csv.DictReader(f):
                dep, u = norm_dep(row.get(dc, "").strip()), row.get(uc, "").strip()
                if not dep or not u:
                    continue
                ds = u[:10] if (len(u) >= 10 and u[4] == "-") else datetime.fromtimestamp(float(u), tz=timezone.utc).strftime("%Y-%m-%d")
                blk(dep, ds)
    return blocked


def check_t3794(row: dict, h_override: Decimal | None, stress: bool) -> dict:
    hs = [h_override] if h_override is not None else cand_heights(row)
    vs = [_t3794_h(row, h, stress) for h in hs]
    return {
        "abstain": any(v["abstain"] for v in vs),
        "median": all(v["median"] for v in vs),
        "range": all(v["range"] for v in vs),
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


def count_enc(rows: list[dict]) -> int:
    by_dep: dict[str, list[float]] = {}
    for r in rows:
        b = r.get("block_utc", "")
        if b and b != "unknown":
            ts = datetime.strptime(b, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() + float(r.get("track_start_s") or 0.0)
        else:
            ts = datetime.strptime(r["date_utc"], "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() + float(r.get("track_start_s") or 0.0)
        by_dep.setdefault(r["deployment"], []).append(ts)
    tot = 0
    for lst in by_dep.values():
        lst.sort()
        tot += 1 + sum(1 for i in range(1, len(lst)) if lst[i] - lst[i - 1] > ENC_GAP_S)
    return tot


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
    if len({x[0] for x in pool}) >= 2 and ne > 0:
        rng = random.Random(PERM_SEED)
        ge = valid = 0
        idxs = list(range(len(pool)))
        for _ in range(PERM_DRAWS):
            perm = idxs[:]
            rng.shuffle(perm)
            dn = dh = 0
            for i, j in enumerate(perm):
                if pool[i][0] == pool[j][0]:
                    continue
                dn += 1
                comb = (pool[i][1], pool[i][2], pool[j][3], pool[j][4])
                if max(comb) - min(comb) <= TOL:
                    dh += 1
            if dn > 0:
                valid += 1
                if dh / float(dn) >= re_ - 1e-12:
                    ge += 1
        perm_p = round((1 + ge) / float(1 + valid), 6) if valid else None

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
    t20 = [check_t3794(r, D(20), False) for r, _, _ in mt]
    ts = [check_t3794(r, None, True) for r, _, _ in mt]
    return {
        "n_direct_cohort": nd,
        "n_e_clear": ne,
        "matched_4h": nm,
        "shifted_seabed": oc["shifted_seabed"],
        "disagreed_other": oc["disagreed_other"],
        "partial_agree": oc["partial_agree"],
        "echo_unclear": oc["echo_unclear"],
        "rate_among_e_clear": round(re_, 6),
        "rate_among_all_direct": round(ra_, 6),
        "n_encounters": count_enc(ec),
        "n_dates": len({eff_date_week(r)[0] for r in ec}),
        "n_weeks": len({eff_date_week(r)[1] for r in ec}),
        "n_deployments": len({r["deployment"] for r in ec}),
        "loo_date": loo_rng("date_utc"),
        "loo_deployment": loo_rng("deployment"),
        "decoy_hit": dec_h,
        "decoy_n": dec_n,
        "decoy_rate": round(dr, 6),
        "excess_pp": round((re_ - dr) * 100.0, 2) if ne and dec_n else None,
        "perm_p": perm_p,
        "t3794_nom_median_excl": sum(1 for x in tn if x["median"]),
        "t3794_nom_range_excl": sum(1 for x in tn if x["range"]),
        "t3794_nom_union_excl": sum(1 for x in tn if x["union_same_half"]),
        "t3794_nom_abstain": sum(1 for x in tn if x["abstain"]),
        "t3794_h10_union_excl": sum(1 for x in t10 if x["union_same_half"]),
        "t3794_h20_union_excl": sum(1 for x in t20 if x["union_same_half"]),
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


def verify_verdict(st: dict, nz: dict) -> str:
    n, m = st["n_e_clear"], st["matched_4h"]
    if n < 10 or st["n_dates"] < 4:
        return "UNDERPOWERED"
    rate = st["rate_among_e_clear"]
    tf = (st["t3794_nom_union_excl"] / float(m)) if m > 0 else 0.0
    if rate < 0.50 or st["shifted_seabed"] > m or (m > 0 and tf < 0.50):
        return "REFUTED"
    nok = st["tested_4h_matched"] >= max(1, m // 2) and nz["low_match_4h"] == 0 and (nz["clear_4h"] == 0 or nz["match_4h"] / float(nz["clear_4h"]) <= 0.05)
    dok = st["decoy_n"] > 0 and st["excess_pp"] is not None and st["excess_pp"] >= 25.0 and st["perm_p"] is not None and st["perm_p"] <= 0.01
    if st["n_deployments"] >= 2 and rate >= 0.75 and dok and st["shifted_seabed"] == 0 and m > 0 and tf >= 0.75 and nok:
        return "CONFIRMED"
    return "UNDECIDED"


def verify_bridge(rows: list[dict]) -> dict:
    by_ex: dict[str, list[dict]] = {}
    for r in rows:
        by_ex.setdefault(r["exchange_id"], []).append(r)
    out = {}
    for ex_id, grp in sorted(by_ex.items()):
        ver = []
        for r in grp:
            if r.get("error"):
                continue
            di, ei = dec(r, "dir_ipi_ms"), dec(r, "echo_ipi_ms")
            dq, eq = dec(r, "dir_q") or D(0), dec(r, "echo_q") or D(0)
            if di is not None and ei is not None and min(dq, eq) >= Q_MIN and non_edge([di, ei]) and abs(di - ei) <= TOL:
                ver.append((di + ei) / D(2))
        out[ex_id] = {
            "n_calls": len(grp),
            "n_verified_dual": len(ver),
            "distinct_pairs_ge_030": sum(1 for i in range(len(ver)) for j in range(i + 1, len(ver)) if abs(ver[i] - ver[j]) >= BRIDGE_DIFF),
            "matching_pairs_le_015": sum(1 for i in range(len(ver)) for j in range(i + 1, len(ver)) if abs(ver[i] - ver[j]) <= TOL),
        }
    return out


def verify_against_summary(
    tracks_path: pathlib.Path,
    bridge_path: pathlib.Path | None,
    expected: dict,
    proc_path: pathlib.Path | None = None,
    repo_root: pathlib.Path | None = None,
) -> list[str]:
    if not tracks_path.is_file():
        raise FileNotFoundError(f"Missing tracks file: {tracks_path}")
    raw_tracks = list(csv.DictReader(tracks_path.open(newline=""), delimiter="\t"))
    blocked = load_blocked_dates_independent(repo_root if repo_root is not None else pathlib.Path(__file__).resolve().parents[2])
    tracks = []
    n_excl_blk = 0
    for r in raw_tracks:
        if r["stratum"] in ("A", "B") and blocked:
            bdate, _ = eff_date_week(r)
            if bdate in blocked.get(r["deployment"], set()):
                n_excl_blk += 1
                continue
        tracks.append(r)

    bridge = []
    if bridge_path is not None:
        if not bridge_path.is_file():
            raise FileNotFoundError(f"Missing bridge file: {bridge_path}")
        bridge = list(csv.DictReader(bridge_path.open(newline=""), delimiter="\t"))

    sa_soc = [r for r in tracks if r["stratum"] == "A" and r["track_class"] == "social"]
    sab_soc = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] == "social"]
    sab_for = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] == "foraging"]
    sab_all = [r for r in tracks if r["stratum"] in ("A", "B")]

    a_low, ab_low = verify_group(sa_soc, True), verify_group(sab_soc, True)
    nz_a, nz_ab = verify_noise(sa_soc), verify_noise(sab_soc)
    checks = {
        "stratum_a_social_low": a_low,
        "stratum_a_social_high": verify_group(sa_soc, False),
        "stratum_ab_social_low": ab_low,
        "stratum_ab_social_high": verify_group(sab_soc, False),
        "stratum_ab_foraging_high": verify_group(sab_for, False),
        "stratum_ab_foraging_low": verify_group(sab_for, True),
        "stratum_ab_all_low": verify_group(sab_all, True),
        "noise_a_social": nz_a,
        "noise_ab_social": nz_ab,
        "direct_only_ab": verify_direct_only(sab_all),
    }
    mismatches: list[str] = []
    for k, v in (
        ("n_tracks_total", len(tracks)),
        ("n_tracks_raw", len(raw_tracks)),
        ("n_excluded_block_utc_overlap", n_excl_blk),
        ("n_bridge_calls", len(bridge)),
    ):
        if v != expected.get(k):
            mismatches.append(f"{k}: check={v} score={expected.get(k)}")
    exp_cls = {f"{s}:{c}": n for (s, c), n in sorted(Counter((r["stratum"], r["track_class"]) for r in tracks).items())}
    if exp_cls != expected.get("class_counts"):
        mismatches.append(f"class_counts: check={exp_cls} score={expected.get('class_counts')}")
    if proc_path is not None:
        if not proc_path.is_file():
            raise FileNotFoundError(f"Missing processed file: {proc_path}")
        prows = list(csv.DictReader(proc_path.open(newline=""), delimiter="\t"))
        nb = sum(1 for r in prows if r.get("error"))
        nc = sum(1 for r in prows if r.get("stratum") == "C" and r.get("error"))
        if expected.get("processed_checked") is not True:
            mismatches.append(f"processed_checked: check=True score={expected.get('processed_checked')}")
        if len(prows) != expected.get("n_processed_files"):
            mismatches.append(f"n_processed_files: check={len(prows)} score={expected.get('n_processed_files')}")
        if nb != expected.get("n_stage_b_errors"):
            mismatches.append(f"n_stage_b_errors: check={nb} score={expected.get('n_stage_b_errors')}")
        if nc != expected.get("n_stratum_c_errors"):
            mismatches.append(f"n_stratum_c_errors: check={nc} score={expected.get('n_stratum_c_errors')}")
    for sec, got in checks.items():
        exp = expected[sec]
        for k, v in got.items():
            ev = exp.get(k)
            if isinstance(v, float) and isinstance(ev, float):
                if abs(v - ev) > 1e-6:
                    mismatches.append(f"{sec}.{k}: check={v} score={ev}")
            elif v != ev:
                mismatches.append(f"{sec}.{k}: check={v} score={ev}")
    for vk, gv in (("stratum_a_verdict", verify_verdict(a_low, nz_a)), ("stratum_ab_verdict", verify_verdict(ab_low, nz_ab))):
        if gv != expected.get(vk):
            mismatches.append(f"{vk}: check={gv} score={expected.get(vk)}")
    got_bridge = verify_bridge(bridge)
    exp_bridge = expected.get("stratum_c_bridge", {})
    if set(got_bridge.keys()) != set(exp_bridge.keys()):
        mismatches.append(f"bridge.keys: check={sorted(got_bridge.keys())} score={sorted(exp_bridge.keys())}")
    for ex_id, got in got_bridge.items():
        exp = exp_bridge.get(ex_id, {})
        for k, v in got.items():
            if v != exp.get(k):
                mismatches.append(f"bridge.{ex_id}.{k}: check={v} score={exp.get(k)}")
    return mismatches


def main() -> int:
    if len(sys.argv) not in (3, 4, 5):
        raise SystemExit("Usage: check.py <tracks.tsv> <score_output.json> [bridge_calls.tsv] [processed.tsv]")
    tracks_p = pathlib.Path(sys.argv[1])
    exp = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
    bridge_p = pathlib.Path(sys.argv[3]) if len(sys.argv) >= 4 else None
    proc_p = pathlib.Path(sys.argv[4]) if len(sys.argv) == 5 else None
    mm = verify_against_summary(tracks_p, bridge_p, exp, proc_p)
    if mm:
        print("CHECK FAIL:")
        for m in mm:
            print("  -", m)
        return 1
    print("CHECK PASS (0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
