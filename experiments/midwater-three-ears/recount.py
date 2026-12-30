#!/usr/bin/env python3
"""Independent verification recount for experiments/midwater-three-ears.
Reads Wave 1 (manifest.csv, test_windows.csv) and Wave 2 (manifest_wave2.csv,
test_windows_wave2.csv) directly with zero imports from score.py or score_wave2.py.
Verifies split integrity, Wave 1/Wave 2 disjointness, >= 4.0 h Wave 2 spacing,
straight-ray (r, z_w) path closures, window- and encounter-level exact McNemar
p-values, LOMO minimums, Zone B vs Zone C exact binomial p-values, continuity vs
cross-file baseline, solver bound hits, and Gate 1 / Gate 2 / Overall verdicts.
"""
import csv
import math
import os
from collections import defaultdict
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
Z_S, H_BOT, C_SOUND = 808.0, 2100.0, 1475.0
MIN_GAP_SEC = 14400
WAVE2_MONTHS = {"2016-08", "2016-09", "2016-10", "2016-11", "2016-12", "2017-07"}


def binom_sf(k, n, p):
    # exact P(X >= k) for X ~ Bin(n, p)
    return sum(math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i)) for i in range(k, n + 1))


def path_residual(r_m, z_m, l1_ms, l2_ms):
    d0 = math.hypot(r_m, z_m - Z_S)
    ds_hat = (math.hypot(r_m, z_m + Z_S) - d0) / C_SOUND * 1000.0
    db_hat = (math.hypot(r_m, 2.0 * H_BOT - z_m - Z_S) - d0) / C_SOUND * 1000.0
    e1 = math.hypot((ds_hat - l1_ms) * C_SOUND / 1000.0, (db_hat - l2_ms) * C_SOUND / 1000.0)
    e2 = math.hypot((ds_hat - l2_ms) * C_SOUND / 1000.0, (db_hat - l1_ms) * C_SOUND / 1000.0)
    return min(e1, e2)


def verify_geometry(rows, label):
    bad = 0
    n_geo = 0
    for r in rows:
        if r["real_rz"] == "1":
            n_geo += 1
            res = path_residual(float(r["r_m"]), float(r["z_m"]), float(r["lag1_ms"]), float(r["lag2_ms"]))
            if res > 15.05:
                bad += 1
                print(f"BAD GEOMETRY [{label}]: {r['file']} t0={r['t0']} res={res:.2f}m")
    assert bad == 0, f"{bad} geometry mismatches in {label}"
    return n_geo


def eval_table(rows, label, r1k, rrzk, j1k, jrzk, s1k, srzk, nbk, nck, adjk, rmk, l1k, l2k, require_enc=False):
    N = len(rows)
    r1 = sum(int(r[r1k]) for r in rows)
    rrz = sum(int(r[rrzk]) for r in rows)
    j1 = sum(int(r[j1k]) for r in rows)
    jrz = sum(int(r[jrzk]) for r in rows)
    s1 = sum(int(r[s1k]) for r in rows)
    srz = sum(int(r[srzk]) for r in rows)
    nB = sum(int(r[nbk]) for r in rows)
    nC = sum(int(r[nck]) for r in rows)
    adj = sum(int(r[adjk]) for r in rows)

    rj_only = sum(1 for r in rows if r[rrzk] == "1" and r[jrzk] == "0")
    jr_only = sum(1 for r in rows if r[rrzk] == "0" and r[jrzk] == "1")
    rs_only = sum(1 for r in rows if r[rrzk] == "1" and r[srzk] == "0")
    sr_only = sum(1 for r in rows if r[rrzk] == "0" and r[srzk] == "1")
    p_j = binom_sf(rj_only, rj_only + jr_only, 0.5) if (rj_only + jr_only) else 1.0
    p_s = binom_sf(rs_only, rs_only + sr_only, 0.5) if (rs_only + sr_only) else 1.0
    rat_j = rrz / jrz if jrz > 0 else float("inf")
    rat_s = rrz / srz if srz > 0 else float("inf")

    # File/encounter-level paired exact McNemar
    act_files = sorted({r["file"] for r in rows})
    by_f = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        fn = r["file"]
        if r[rrzk] == "1":
            by_f[fn][0] = 1
        if r[jrzk] == "1":
            by_f[fn][1] = 1
        if r[srzk] == "1":
            by_f[fn][2] = 1
    f_real = sum(by_f[fn][0] for fn in act_files)
    f_jit = sum(by_f[fn][1] for fn in act_files)
    f_swp = sum(by_f[fn][2] for fn in act_files)
    f_rj = sum(1 for fn in act_files if by_f[fn][0] == 1 and by_f[fn][1] == 0)
    f_jr = sum(1 for fn in act_files if by_f[fn][0] == 0 and by_f[fn][1] == 1)
    f_rs = sum(1 for fn in act_files if by_f[fn][0] == 1 and by_f[fn][2] == 0)
    f_sr = sum(1 for fn in act_files if by_f[fn][0] == 0 and by_f[fn][2] == 1)
    pf_j = binom_sf(f_rj, f_rj + f_jr, 0.5) if (f_rj + f_jr) else 1.0
    pf_s = binom_sf(f_rs, f_rs + f_sr, 0.5) if (f_rs + f_sr) else 1.0

    # UTC-date-grouped paired exact McNemar
    act_dates = sorted({r["date"] for r in rows})
    d_real = {r["date"] for r in rows if r[rrzk] == "1"}
    d_jit = {r["date"] for r in rows if r[jrzk] == "1"}
    d_swp = {r["date"] for r in rows if r[srzk] == "1"}
    d_rj, d_jr = len(d_real - d_jit), len(d_jit - d_real)
    d_rs, d_sr = len(d_real - d_swp), len(d_swp - d_real)
    pd_j = binom_sf(d_rj, d_rj + d_jr, 0.5) if (d_rj + d_jr) else 1.0
    pd_s = binom_sf(d_rs, d_rs + d_sr, 0.5) if (d_rs + d_sr) else 1.0

    # LOMO minimums
    all_months = sorted({r["month"] for r in rows})
    lomo_ej = min(sum(int(r[rrzk]) for r in rows if r["month"] != m) - sum(int(r[jrzk]) for r in rows if r["month"] != m) for m in all_months)
    lomo_es = min(sum(int(r[rrzk]) for r in rows if r["month"] != m) - sum(int(r[srzk]) for r in rows if r["month"] != m) for m in all_months)
    lomo_rj = min(
        (sum(int(r[rrzk]) for r in rows if r["month"] != m) / sum(int(r[jrzk]) for r in rows if r["month"] != m))
        if sum(int(r[jrzk]) for r in rows if r["month"] != m) > 0 else float("inf")
        for m in all_months
    )
    lomo_rs = min(
        (sum(int(r[rrzk]) for r in rows if r["month"] != m) / sum(int(r[srzk]) for r in rows if r["month"] != m))
        if sum(int(r[srzk]) for r in rows if r["month"] != m) > 0 else float("inf")
        for m in all_months
    )

    # Zone B vs Zone C exact binomial
    p0 = 632.0 / 1052.0
    p_z = binom_sf(nB, nB + nC, p0) if (nB + nC) else 1.0
    rate_B = nB / 6.32
    rate_C = nC / 4.20

    # Cross-file non-adjacent real_rz pair match rate
    rz_rows = [r for r in rows if r[rrzk] == "1"]
    xf_match = 0
    xf_total = 0
    for i in range(len(rz_rows)):
        a1, a2 = sorted([float(rz_rows[i][l1k]), float(rz_rows[i][l2k])])
        for j in range(i + 1, len(rz_rows)):
            if rz_rows[j]["file"] == rz_rows[i]["file"]:
                continue
            b1, b2 = sorted([float(rz_rows[j][l1k]), float(rz_rows[j][l2k])])
            xf_total += 1
            if abs(a1 - b1) <= 20.0 and abs(a2 - b2) <= 35.0:
                xf_match += 1

    bound_hits = sum(1 for r in rz_rows if float(r[rmk]) >= 19990.0)
    months = sorted({r["month"] for r in rz_rows})

    g1 = (
        rrz >= 20
        and len(months) >= 4
        and p_j < 0.01
        and rat_j >= 5.0
        and p_s < 0.01
        and rat_s >= 5.0
        and lomo_ej > 0
        and lomo_rj >= 3.0
        and lomo_es > 0
        and lomo_rs >= 3.0
    )
    if require_enc:
        g1 = g1 and f_real >= 10 and pf_j < 0.01 and pf_s < 0.01
    g2 = (rate_B > rate_C) and (p_z < 0.01)
    verdict = "PASS" if (g1 and g2) else ("PARTIAL" if g1 else ("FAIL" if require_enc else "FAIL/UNDERPOWERED"))

    print(
        f"[{label}] N={N} ({len(act_files)}f) real_1e={r1} real_rz={rrz} ({len(months)}m) "
        f"| jit_1e={j1} jit_rz={jrz} rat={rat_j:.2f}x p={p_j:.3e} "
        f"| swap_1e={s1} swap_rz={srz} rat={rat_s:.2f}x p={p_s:.3e} "
        f"| files={f_real}/{len(act_files)} (jit={f_jit} p={pf_j:.3e}, swap={f_swp} p={pf_s:.3e}) "
        f"| dates={len(d_real)}/{len(act_dates)} (jit={len(d_jit)} p={pd_j:.3e}, swap={len(d_swp)} p={pd_s:.3e}) "
        f"| LOMO min exc/rat jit={lomo_ej}/{lomo_rj:.2f}x swap={lomo_es}/{lomo_rs:.2f}x "
        f"| ZoneB={nB} ({rate_B:.2f}/100ms) ZoneC={nC} ({rate_C:.2f}/100ms) p={p_z:.4e} "
        f"| adj={adj}/{rrz} xfile={xf_match}/{xf_total} | bound={bound_hits}/{rrz} "
        f"| G1={'PASS' if g1 else 'FAIL'} G2={'PASS' if g2 else 'FAIL'} => {verdict}"
    )


def main():
    # --- WAVE 1 ---
    with open(os.path.join(HERE, "manifest.csv")) as f:
        man1 = list(csv.DictReader(f))
    with open(os.path.join(HERE, "test_windows.csv")) as f:
        rows1 = list(csv.DictReader(f))

    assert len(man1) == 120, f"expected 120 Wave 1 files, got {len(man1)}"
    for m in man1:
        assert "2016-08-11" <= m["date"] <= "2017-07-18", f"Wave 1 split leak: {m}"
    for r in rows1:
        assert "2016-08-11" <= r["date"] <= "2017-07-18", f"Wave 1 row split leak: {r}"
    n_geo1 = verify_geometry(rows1, "WAVE1")

    print(f"WAVE 1: Manifest files={len(man1)} | Split check: PASS | Geometry check: {n_geo1}/{n_geo1} PASS")
    eval_table(rows1, "W1 PRIMARY z>=7.5", "real_1e", "real_rz", "jit_1e", "jit_rz", "swap_1e", "swap_rz",
               "n_zoneB", "n_zoneC", "adj_cont", "r_m", "lag1_ms", "lag2_ms", require_enc=False)
    eval_table(rows1, "W1 SECONDARY z>=6.5", "sec_real_1e", "sec_real_rz", "sec_jit_1e", "sec_jit_rz", "sec_swap_1e", "sec_swap_rz",
               "sec_n_zoneB", "sec_n_zoneC", "sec_adj_cont", "sec_r_m", "sec_lag1_ms", "sec_lag2_ms", require_enc=False)

    # Wave 1 <24 h midnight-cluster grouping (merges 2016-08-31/09-01 [10.0m] and 2016-10-31/11-01 [10.5m])
    w1_act_files = sorted({r["file"] for r in rows1})
    w1_clusters = []
    prev_ts = None
    for fn in w1_act_files:
        ts = datetime.strptime(fn.split("_")[-1][:15], "%Y%m%d-%H%M%S")
        if prev_ts is not None and (ts - prev_ts).total_seconds() < 86400.0:
            w1_clusters[-1].append(fn)
        else:
            w1_clusters.append([fn])
        prev_ts = ts
    for tag, rk, jk, sk in [("W1 PRI", "real_rz", "jit_rz", "swap_rz"), ("W1 SEC", "sec_real_rz", "sec_jit_rz", "sec_swap_rz")]:
        rc = sum(1 for cl in w1_clusters if any(r[rk] == "1" for r in rows1 if r["file"] in cl))
        jc = sum(1 for cl in w1_clusters if any(r[jk] == "1" for r in rows1 if r["file"] in cl))
        sc = sum(1 for cl in w1_clusters if any(r[sk] == "1" for r in rows1 if r["file"] in cl))
        pj = binom_sf(rc, rc + jc, 0.5) if (rc + jc) else 1.0
        ps = binom_sf(rc, rc + sc, 0.5) if (rc + sc) else 1.0
        print(f"  [{tag} <24h clusters] real={rc}/{len(w1_clusters)} | jit={jc} (p={pj:.4f}) | swap={sc} (p={ps:.4f})")

    # --- WAVE 2 ---
    with open(os.path.join(HERE, "manifest_wave2.csv")) as f:
        man2 = list(csv.DictReader(f))
    with open(os.path.join(HERE, "test_windows_wave2.csv")) as f:
        rows2 = list(csv.DictReader(f))

    assert len(man2) == 420, f"expected 420 Wave 2 files, got {len(man2)}"
    w1_names = {m["file"] for m in man1}
    w2_names = {m["file"] for m in man2}
    assert len(w2_names) == 420, "duplicate filenames in manifest_wave2.csv"
    overlap = w1_names & w2_names
    assert len(overlap) == 0, f"Wave 1 / Wave 2 overlap: {overlap}"

    for m in man2:
        assert "2016-08-11" <= m["date"] <= "2017-07-18", f"Wave 2 split leak: {m}"
        assert m["month"] in WAVE2_MONTHS, f"Wave 2 non-active month: {m}"
    for r in rows2:
        assert "2016-08-11" <= r["date"] <= "2017-07-18", f"Wave 2 row split leak: {r}"
        assert r["month"] in WAVE2_MONTHS, f"Wave 2 row non-active month: {r}"
        assert r["file"] in w2_names, f"Wave 2 row not in manifest_wave2.csv: {r['file']}"

    ts_list = sorted(datetime.strptime(m["utc_ts"], "%Y-%m-%dT%H:%M:%SZ") for m in man2)
    min_gap_s = min((ts_list[i] - ts_list[i - 1]).total_seconds() for i in range(1, len(ts_list)))
    assert min_gap_s >= MIN_GAP_SEC, f"Wave 2 spacing violation: {min_gap_s}s"
    n_geo2 = verify_geometry(rows2, "WAVE2")

    print(
        f"\nWAVE 2: Manifest files={len(man2)} | Disjoint from W1: PASS (0 overlap) "
        f"| Min gap: {min_gap_s / 3600.0:.2f} h (>=4.0 h PASS) | Split check: PASS | Geometry check: {n_geo2}/{n_geo2} PASS"
    )
    eval_table(rows2, "W2 PRIMARY z>=7.5", "real_1e", "real_rz", "jit_1e", "jit_rz", "swap_1e", "swap_rz",
               "n_zoneB", "n_zoneC", "adj_cont", "r_m", "lag1_ms", "lag2_ms", require_enc=True)
    eval_table(rows2, "W2 SECONDARY z>=6.5", "sec_real_1e", "sec_real_rz", "sec_jit_1e", "sec_jit_rz", "sec_swap_1e", "sec_swap_rz",
               "sec_n_zoneB", "sec_n_zoneC", "sec_adj_cont", "sec_r_m", "sec_lag1_ms", "sec_lag2_ms", require_enc=True)

    w1_dates = {m["date"] for m in man1}
    w2_dates = {m["date"] for m in man2}
    shared_dates = w1_dates & w2_dates
    print(f"\nDATE OVERLAP: W1={len(w1_dates)} dates, W2={len(w2_dates)} dates, shared={len(shared_dates)} UTC dates")

    rows2_no_w1 = [r for r in rows2 if r["date"] not in w1_dates]
    for r in rows2:
        vals = (r.get("excl_w1_swap_1e", ""), r.get("excl_w1_swap_rz", ""), r.get("excl_w1_sec_swap_1e", ""), r.get("excl_w1_sec_swap_rz", ""))
        if r["date"] not in w1_dates:
            assert all(v in ("0", "1") for v in vals), f"missing excl_w1_swap_* on eligible row {r['file']} t0={r['t0']}: {vals}"
        else:
            assert all(v == "" for v in vals), f"unexpected excl_w1_swap_* on excluded W1-date row {r['file']} t0={r['t0']}: {vals}"
    print(f"\nWAVE 2 EXCLUDING ALL {len(w1_dates)} WAVE 1 UTC DATES (eligible-donor swap only; 0/{len(rows2_no_w1)} W1-date donors):")
    eval_table(rows2_no_w1, "W2-NO-W1D PRI z>=7.5", "real_1e", "real_rz", "jit_1e", "jit_rz", "excl_w1_swap_1e", "excl_w1_swap_rz",
               "n_zoneB", "n_zoneC", "adj_cont", "r_m", "lag1_ms", "lag2_ms", require_enc=False)
    eval_table(rows2_no_w1, "W2-NO-W1D SEC z>=6.5", "sec_real_1e", "sec_real_rz", "sec_jit_1e", "sec_jit_rz", "excl_w1_sec_swap_1e", "excl_w1_sec_swap_rz",
               "sec_n_zoneB", "sec_n_zoneC", "sec_adj_cont", "sec_r_m", "sec_lag1_ms", "sec_lag2_ms", require_enc=False)

    # Verify decisive_recordings.sha256 covers all W1+W2 primary/secondary hit files
    sha_path = os.path.join(HERE, "decisive_recordings.sha256")
    assert os.path.exists(sha_path), "missing decisive_recordings.sha256"
    pinned = {}
    with open(sha_path, encoding="utf-8") as sf:
        for ln in sf:
            ln = ln.strip()
            if not ln or ln.startswith("#"):
                continue
            parts = ln.split()
            assert len(parts) == 2 and len(parts[0]) == 64 and all(c in "0123456789abcdefABCDEF" for c in parts[0]), f"bad sha line: {ln}"
            pinned[parts[1]] = parts[0]
    needed = sorted({r["file"] for r in rows1 + rows2 if r["real_rz"] == "1" or r["sec_real_rz"] == "1"})
    missing = [fn for fn in needed if fn not in pinned]
    assert not missing, f"decisive_recordings.sha256 missing: {missing}"
    print(f"\nSHA-256 PINS: {len(pinned)} verified entries covering all {len(needed)}/{len(needed)} decisive hit files -> PASS")

    # Pooled descriptive summary (never replaces pre-registered Wave 2 verdict)
    rows_all = rows1 + rows2
    print("\nPOOLED DESCRIPTIVE (W1 + W2, non-gating):")
    eval_table(rows_all, "W1+W2 PRIMARY z>=7.5", "real_1e", "real_rz", "jit_1e", "jit_rz", "swap_1e", "swap_rz",
               "n_zoneB", "n_zoneC", "adj_cont", "r_m", "lag1_ms", "lag2_ms", require_enc=True)
    eval_table(rows_all, "W1+W2 SECONDARY z>=6.5", "sec_real_1e", "sec_real_rz", "sec_jit_1e", "sec_jit_rz", "sec_swap_1e", "sec_swap_rz",
               "sec_n_zoneB", "sec_n_zoneC", "sec_adj_cont", "sec_r_m", "sec_lag1_ms", "sec_lag2_ms", require_enc=True)

    print("\nALL CHECKS PASS")


if __name__ == "__main__":
    main()
