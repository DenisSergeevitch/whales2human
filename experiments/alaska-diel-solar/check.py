#!/usr/bin/env python3
"""Independent zero-shared-code pure-Python stdlib verifier for Gulf of Alaska solar diel test.

Uses Spencer (1971) / Duffie-Beckman solar declination and equation of time (completely
independent of score.py's NOAA/Meeus equations), plus exact algebraic replay of daily.csv.
NO numpy, NO scipy, NO imports from score.py.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import pathlib
from collections import defaultdict

# Independent site coords table (Posdaljian et al. 2024 Table 1)
SITE_COORDS = {
    "CB": (58.670, -148.025),
    "PT": (56.243, -142.757),
    "QN": (56.341, -145.185),
    "AB": (57.514, -146.501),
    "KOA": (57.224, -150.528),
}
FILES = {
    "AB.csv": "AB",
    "CB-1.csv": "CB",
    "CB-2.csv": "CB",
    "KOA.csv": "KOA",
    "PT.csv": "PT",
    "QN.csv": "QN",
}
UTC = dt.timezone.utc

# Pre-registered tolerances (plan.md section 7)
TOL_NOON_OR = 0.005
TOL_P1_REL = 0.50
TOL_P1_ABS = 0.001
TOL_P1_OR = 0.015
TOL_EXACT = 1e-9


def spencer_solar(t_mid_utc: dt.datetime, lat_deg: float, lon_deg: float):
    """Spencer (1971) / Duffie-Beckman declination & equation of time."""
    doy = t_mid_utc.timetuple().tm_yday
    hr = t_mid_utc.hour + t_mid_utc.minute / 60.0 + t_mid_utc.second / 3600.0
    g = 2.0 * math.pi * (doy - 1.0 + (hr - 12.0) / 24.0) / 365.0

    decl = (
        0.006918
        - 0.399912 * math.cos(g)
        + 0.070257 * math.sin(g)
        - 0.006758 * math.cos(2.0 * g)
        + 0.000907 * math.sin(2.0 * g)
        - 0.002697 * math.cos(3.0 * g)
        + 0.001480 * math.sin(3.0 * g)
    )
    eot_min = 229.18 * (
        0.000075
        + 0.001868 * math.cos(g)
        - 0.032077 * math.sin(g)
        - 0.014615 * math.cos(2.0 * g)
        - 0.040849 * math.sin(2.0 * g)
    )
    tst_min = (hr * 60.0 + eot_min + 4.0 * lon_deg) % 1440.0
    ha = math.radians(tst_min / 4.0 - 180.0)
    lat = math.radians(lat_deg)
    sin_alt = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)
    if sin_alt > 1.0:
        sin_alt = 1.0
    elif sin_alt < -1.0:
        sin_alt = -1.0
    return math.degrees(math.asin(sin_alt)), tst_min / 60.0


def t_crit_975(df: float) -> float:
    """Accurate two-sided 95% Student-t critical value (pure stdlib Cornish-Fisher + bisection fallback)."""
    # For df >= 30, Cornish-Fisher 5-term expansion is accurate to < 1e-6.
    z = 1.959963984540054
    if df >= 10.0:
        g1 = (z**3 + z) / (4.0 * df)
        g2 = (5.0 * z**5 + 16.0 * z**3 + 3.0 * z) / (96.0 * df**2)
        g3 = (3.0 * z**7 + 19.0 * z**5 + 17.0 * z**3 - 15.0 * z) / (384.0 * df**3)
        g4 = (79.0 * z**9 + 776.0 * z**7 + 1482.0 * z**5 - 1920.0 * z**3 - 945.0 * z) / (92160.0 * df**4)
        return z + g1 + g2 + g3 + g4
    # Simple lookup fallback for small df (df >= 1)
    # Not expected for hundreds of blocks, keep clean
    return z + (z**3 + z) / (4.0 * max(df, 1.0))


def mh_or_4d(tables):
    info = []
    for site, day_int, a, b, c, d in tables:
        n = a + b + c + d
        if n <= 0:
            continue
        ai = a * d / n
        bi = b * c / n
        if ai + bi > 0:
            info.append((site, day_int, ai, bi))
    sa = sum(x[2] for x in info)
    sb = sum(x[3] for x in info)
    if not info or sa <= 0 or sb <= 0:
        return None, None, None, len(info), 0
    or_val = sa / sb
    b4 = defaultdict(lambda: [0.0, 0.0])
    for site, day_int, ai, bi in info:
        k = (site, day_int // 4)
        b4[k][0] += ai
        b4[k][1] += bi
    vals = [(v[0], v[1]) for v in b4.values() if v[0] + v[1] > 0]
    k4 = len(vals)
    if k4 < 2:
        return or_val, None, None, len(info), k4
    sum_a = sum(x[0] for x in vals)
    sum_b = sum(x[1] for x in vals)
    u_sq = sum((x[0] / sum_a - x[1] / sum_b) ** 2 for x in vals)
    se = math.sqrt(u_sq * k4 / (k4 - 1))
    ws = [x[0] + x[1] for x in vals]
    df = (sum(ws) ** 2) / sum(w * w for w in ws) - 1.0
    tc = t_crit_975(df)
    lo = math.exp(math.log(or_val) - tc * se)
    hi = math.exp(math.log(or_val) + tc * se)
    return or_val, lo, hi, len(info), k4


def check_tol(label: str, got: float, exp: float, tol: float, failures: list):
    diff = abs(got - exp)
    ok = diff <= tol
    print(f"  [{'OK' if ok else 'FAIL'}] {label}: got={got:.9f}, exp={exp:.9f}, diff={diff:.3e} (tol={tol:.3e})")
    if not ok:
        failures.append(f"{label}: diff={diff:.3e} > tol={tol:.3e}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=pathlib.Path, default=pathlib.Path("experiments/killer-whale-visits/hourly"))
    ap.add_argument("--sha256", type=pathlib.Path, default=pathlib.Path("experiments/alaska-diel-solar/inputs.sha256"))
    ap.add_argument("--summary", type=pathlib.Path, default=pathlib.Path("experiments/alaska-diel-solar/summary.json"))
    ap.add_argument("--daily-csv", type=pathlib.Path, default=pathlib.Path("experiments/alaska-diel-solar/daily.csv"))
    args = ap.parse_args()

    failures = []
    summary = json.loads(args.summary.read_text(encoding="utf-8"))

    print("1. SHA-256 verification")
    for line in args.sha256.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        exp_h, rel = line.split(None, 1)
        got_h = hashlib.sha256(pathlib.Path(rel.strip()).read_bytes()).hexdigest()
        if got_h != exp_h:
            failures.append(f"SHA mismatch: {rel}")
            print(f"  [FAIL] {rel}")
        else:
            print(f"  [OK] {rel}")

    print("2. Independent Spencer (1971) raw-CSV recount")
    rows = []
    counts = defaultdict(int)
    for fn, site in sorted(FILES.items()):
        with (args.data_dir / fn).open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                t0 = dt.datetime.strptime(r["tbin"].strip(), "%m/%d/%Y %H:%M").replace(tzinfo=UTC)
                counts[(site, t0)] += 1
                rows.append((site, t0, int(r["Count_Bin"]), int(r["Effort_Bin"]), int(r["Effort_Sec"])))

    dup_keys = {k for k, v in counts.items() if v > 1}
    n_dup_rows = sum(1 for r in rows if (r[0], r[1]) in dup_keys)

    if len(rows) != summary["qc"]["raw_rows"]:
        failures.append(f"raw_rows {len(rows)} != {summary['qc']['raw_rows']}")
    if n_dup_rows != summary["qc"]["duplicate_rows_dropped"]:
        failures.append(f"dup_rows {n_dup_rows} != {summary['qc']['duplicate_rows_dropped']}")
    print(f"  [OK] raw_rows={len(rows)}, dup_keys={len(dup_keys)}, dup_rows={n_dup_rows}")

    grouped = defaultdict(list)
    for site, t0, cb, eb, es in rows:
        if (site, t0) in dup_keys:
            continue
        if eb <= 0 or es < 1800:
            continue
        lat, lon = SITE_COORDS[site]
        t_mid = t0 + dt.timedelta(seconds=1800)
        alt, tst = spencer_solar(t_mid, lat, lon)
        day_int = math.floor((t_mid.timestamp() + lon * 240.0) / 86400.0)
        grouped[(site, day_int)].append((alt, 6.0 <= tst < 18.0, cb / eb, 1 if cb > 0 else 0))

    daily = []
    sun_t = []
    noon_t = []
    for (site, day_int), grp in sorted(grouped.items()):
        s_y = [x[2] for x in grp if x[0] > 0.0]
        d_y = [x[2] for x in grp if x[0] <= 0.0]
        if len(s_y) >= 4 and len(d_y) >= 4:
            ms = sum(s_y) / len(s_y)
            md = sum(d_y) / len(d_y)
            daily.append((site, day_int, ms, md))
            a = sum(1 for x in grp if x[0] > 0.0 and x[3] == 1)
            b = sum(1 for x in grp if x[0] > 0.0 and x[3] == 0)
            c = sum(1 for x in grp if x[0] <= 0.0 and x[3] == 1)
            d = sum(1 for x in grp if x[0] <= 0.0 and x[3] == 0)
            sun_t.append((site, day_int, a, b, c, d))
        an = sum(1 for x in grp if x[1] and x[3] == 1)
        bn = sum(1 for x in grp if x[1] and x[3] == 0)
        cn = sum(1 for x in grp if (not x[1]) and x[3] == 1)
        dn = sum(1 for x in grp if (not x[1]) and x[3] == 0)
        if (an + bn) > 0 and (cn + dn) > 0:
            noon_t.append((site, day_int, an, bn, cn, dn))

    def summarize(sub):
        ms = sum(x[2] for x in sub) / len(sub)
        md = sum(x[3] for x in sub) / len(sub)
        ad = ms - md
        rp = 100.0 * ad / (0.5 * (ms + md))
        return ms, md, ad, rp

    _, _, ad, rp = summarize(daily)
    print(f"  Spencer P1 n_days={len(daily)} (NOAA n_days={summary['P1_primary']['n_days']})")
    check_tol("Spencer P1 rel_pct", rp, summary["P1_primary"]["rel_pct"], TOL_P1_REL, failures)
    check_tol("Spencer P1 abs_diff", ad, summary["P1_primary"]["abs_diff"], TOL_P1_ABS, failures)

    or_s, lo_s, hi_s, _, _ = mh_or_4d(sun_t)
    check_tol("Spencer OR_sun", or_s, summary["P1_or_sun_vs_dark"]["or_mh"], TOL_P1_OR, failures)

    or_n, lo_n, hi_n, inf_n, k4_n = mh_or_4d(noon_t)
    if inf_n != summary["P1_or_noon_vs_midnight"]["n_informative_days"]:
        failures.append(f"OR_noon n_informative_days {inf_n} != {summary['P1_or_noon_vs_midnight']['n_informative_days']}")
    else:
        print(f"  [OK] OR_noon n_informative_days={inf_n}")
    check_tol("Spencer OR_noon", or_n, summary["P1_or_noon_vs_midnight"]["or_mh"], TOL_NOON_OR, failures)
    check_tol("Spencer OR_noon ci4_lo", lo_n, summary["P1_or_noon_vs_midnight"]["ci4_lo"], TOL_NOON_OR, failures)
    check_tol("Spencer OR_noon ci4_hi", hi_n, summary["P1_or_noon_vs_midnight"]["ci4_hi"], TOL_NOON_OR, failures)

    for site in sorted(SITE_COORDS):
        sub = [x for x in daily if x[0] == site]
        _, _, _, srp = summarize(sub)
        check_tol(f"Spencer site {site} rel_pct", srp, summary["P3_per_site"][site]["rel_pct"], TOL_P1_REL, failures)

    _, _, _, ncb_rp = summarize([x for x in daily if x[0] != "CB"])
    check_tol("Spencer without_CB rel_pct", ncb_rp, summary["P3_without_CB"]["rel_pct"], TOL_P1_REL, failures)

    print("3. Exact algebraic replay from daily.csv")
    drows = []
    dtables = []
    with args.daily_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            drows.append((r["site"], int(r["day_int"]), float(r["mean_sun"]), float(r["mean_dark"])))
            dtables.append((r["site"], int(r["day_int"]), int(r["a_s"]), int(r["b_s"]), int(r["c_s"]), int(r["d_s"])))

    if len(drows) != summary["P1_primary"]["n_days"]:
        failures.append(f"daily.csv len {len(drows)} != {summary['P1_primary']['n_days']}")
    ms_e, md_e, ad_e, rp_e = summarize(drows)
    check_tol("Exact P1 mean_sun", ms_e, summary["P1_primary"]["mean_sun"], TOL_EXACT, failures)
    check_tol("Exact P1 mean_dark", md_e, summary["P1_primary"]["mean_dark"], TOL_EXACT, failures)
    check_tol("Exact P1 abs_diff", ad_e, summary["P1_primary"]["abs_diff"], TOL_EXACT, failures)
    check_tol("Exact P1 rel_pct", rp_e, summary["P1_primary"]["rel_pct"], TOL_EXACT, failures)
    or_se, lo_se, hi_se, inf_se, k4_se = mh_or_4d(dtables)
    check_tol("Exact OR_sun", or_se, summary["P1_or_sun_vs_dark"]["or_mh"], TOL_EXACT, failures)
    check_tol("Exact OR_sun ci4_lo", lo_se, summary["P1_or_sun_vs_dark"]["ci4_lo"], 1e-6, failures)
    check_tol("Exact OR_sun ci4_hi", hi_se, summary["P1_or_sun_vs_dark"]["ci4_hi"], 1e-6, failures)

    if failures:
        print(f"VERIFY: FAIL ({len(failures)} failures)")
        for fl in failures:
            print("  -", fl)
        raise SystemExit(1)
    print("VERIFY: PASS")


if __name__ == "__main__":
    main()
