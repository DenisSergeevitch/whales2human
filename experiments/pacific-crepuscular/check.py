#!/usr/bin/env python3
"""Independent zero-shared-code pure-Python stdlib verifier for cross-ocean crepuscular test.

Uses Spencer (1971) / Duffie-Beckman solar equations (NO numpy, NO scipy, NO imports from score.py),
plus exact algebraic replay from daily_atlantic_n.csv, daily_atlantic_s.csv, and daily_mars.csv.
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

UTC = dt.timezone.utc
ATL_SITES = {
    "HZ": (41.06, -66.35), "OC": (40.23, -67.98), "NC": (39.83, -69.98), "BC": (39.19, -72.23),
    "WC": (38.37, -73.37), "NFC": (37.16, -74.47), "HAT": (35.30, -74.88), "GS": (33.67, -76.00),
    "BP": (32.11, -77.09), "BS": (30.58, -77.39), "JAX": (30.28, -80.22),
}
ATL_ORDER = list(ATL_SITES)
ATL_START = dt.datetime(2016, 5, 1, 0, 0, tzinfo=UTC).timestamp()
TOL_REL = 0.75
TOL_OR = 0.02
TOL_EXACT = 1e-9


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            ch = f.read(4 * 1024 * 1024)
            if not ch:
                break
            h.update(ch)
    return h.hexdigest()


def spencer_solar(tm_unix: float, lat_deg: float, lon_deg: float):
    d = dt.datetime.fromtimestamp(tm_unix, tz=UTC)
    doy = d.timetuple().tm_yday
    hr = d.hour + d.minute / 60.0 + d.second / 3600.0
    g = 2.0 * math.pi * (doy - 1.0 + (hr - 12.0) / 24.0) / 365.0
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.001480 * math.sin(3 * g))
    eot = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    tst_min = (hr * 60.0 + eot + 4.0 * lon_deg) % 1440.0
    ha = math.radians(tst_min / 4.0 - 180.0)
    lat = math.radians(lat_deg)
    sa = max(-1.0, min(1.0, math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)))
    return math.degrees(math.asin(sa)), tst_min / 60.0


def spencer_sr_ss(day_int: int, lat_deg: float, lon_deg: float):
    tn0 = (day_int + 0.5) * 86400.0 - lon_deg * 240.0
    d = dt.datetime.fromtimestamp(tn0, tz=UTC)
    doy = d.timetuple().tm_yday
    hr = d.hour + d.minute / 60.0
    g = 2.0 * math.pi * (doy - 1.0 + (hr - 12.0) / 24.0) / 365.0
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.001480 * math.sin(3 * g))
    eot = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    c = -math.tan(math.radians(lat_deg)) * math.tan(decl)
    if c < -1.0 or c > 1.0:
        return None, None
    ha_sec = math.degrees(math.acos(c)) * 240.0
    tn = tn0 - eot * 60.0
    return tn - ha_sec, tn + ha_sec


def rel_pct(pairs):
    ma = sum(x[0] for x in pairs) / len(pairs)
    mb = sum(x[1] for x in pairs) / len(pairs)
    return 100.0 * (ma - mb) / (0.5 * (ma + mb))


def mh_or(tables):
    sa = sb = 0.0
    for a, b, c, d in tables:
        n = a + b + c + d
        if n > 0:
            sa += a * d / n
            sb += b * c / n
    return sa / sb


def chk(lbl: str, got: float, exp: float, tol: float, fails: list):
    df = abs(got - exp)
    ok = df <= tol
    print(f"  [{'OK' if ok else 'FAIL'}] {lbl}: got={got:.6f}, exp={exp:.6f}, diff={df:.3e} (tol={tol:.3e})")
    if not ok:
        fails.append(f"{lbl}: diff={df:.3e} > {tol:.3e}")


def eval_regimes(grouped):
    daily, sun_t = [], []
    for (site, di, lat, lon), grp in sorted(grouped.items()):
        a_s = sum(1 for x in grp if x[1] > 0.0 and x[3] == 1)
        b_s = sum(1 for x in grp if x[1] > 0.0 and x[3] == 0)
        c_s = sum(1 for x in grp if x[1] <= 0.0 and x[3] == 1)
        d_s = sum(1 for x in grp if x[1] <= 0.0 and x[3] == 0)
        if (a_s + b_s) >= 4 and (c_s + d_s) >= 4:
            sun_t.append((a_s, b_s, c_s, d_s))
        t_sr, t_ss = spencer_sr_ss(di, lat, lon)
        if t_sr is None:
            continue
        tw, dw, dk, ng, md, sv, dv = [], [], [], [], [], [], []
        ov = False
        for tm, alt, y, h in grp:
            (sv if alt > 0.0 else dv).append(y)
            i_dw = abs(tm - t_sr) <= 7200.0
            i_dk = abs(tm - t_ss) <= 7200.0
            if i_dw and i_dk:
                ov = True
                break
            if i_dw:
                dw.append(y)
                tw.append(y)
            elif i_dk:
                dk.append(y)
                tw.append(y)
            elif alt <= 0.0:
                ng.append(y)
            else:
                md.append(y)
        if not ov and len(tw) >= 2 and len(ng) >= 2 and len(md) >= 2 and dw and dk:
            m_tw, m_ng, m_md = sum(tw) / len(tw), sum(ng) / len(ng), sum(md) / len(md)
            daily.append((m_tw, m_ng, m_md, 0.5 * (m_ng + m_md), sum(sv) / len(sv) if sv else None, sum(dv) / len(dv) if dv else None))
    return daily, sun_t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--atlantic-dir", type=pathlib.Path, required=True)
    ap.add_argument("--mars-dir", type=pathlib.Path, required=True)
    ap.add_argument("--sha256", type=pathlib.Path, default=pathlib.Path("experiments/pacific-crepuscular/inputs.sha256"))
    ap.add_argument("--out-dir", type=pathlib.Path, default=pathlib.Path("experiments/pacific-crepuscular"))
    args = ap.parse_args()

    fails = []
    summary = json.loads((args.out_dir / "summary.json").read_text(encoding="utf-8"))

    print("1. SHA-256 verification (7 inputs)")
    exp_h = {}
    for line in args.sha256.read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.strip().split(None, 1)
            exp_h[name.strip()] = h
    for name in exp_h:
        p = (args.mars_dir / name) if name in ("clicks_soldeg.csv", "recording_time.mat") else (args.atlantic_dir / name)
        if sha256_file(p) != exp_h[name]:
            fails.append(f"SHA mismatch {name}")
            print(f"  [FAIL] {name}")
        else:
            print(f"  [OK] {name}")

    print("2. Cohort 1 (Atlantic 11 HARPs) independent Spencer (1971) recount")
    atl_grp = defaultdict(list)
    with (args.atlantic_dir / "SpermWhale_5minBin.csv").open("r", encoding="utf-8", newline="") as f:
        rdr = csv.reader(f)
        head = next(rdr)
        cols = [x.split("_")[-1] for x in head[1:]]
        if cols != ATL_ORDER:
            fails.append(f"Header mismatch: {cols}")
        rec = [0] * 11
        pos = [0] * 11
        n_rows = 0
        for row in rdr:
            for j in range(11):
                s = row[j + 1].strip()
                if s and s.lower() != "nan":
                    rec[j] += 1
                    if float(s) > 0.0:
                        pos[j] += 1
            n_rows += 1
            if n_rows % 12 == 0:
                hi = n_rows // 12 - 1
                tm = ATL_START + hi * 3600.0 + 1800.0
                for j, site in enumerate(ATL_ORDER):
                    if rec[j] >= 6:
                        lat, lon = ATL_SITES[site]
                        alt, _ = spencer_solar(tm, lat, lon)
                        di = math.floor((tm + lon * 240.0) / 86400.0)
                        atl_grp[(site, di, lat, lon)].append((tm, alt, pos[j] / rec[j], 1 if pos[j] > 0 else 0))
                rec = [0] * 11
                pos = [0] * 11
    if n_rows != 1095 * 288:
        fails.append(f"Atlantic grid rows {n_rows} != {1095*288}")
    else:
        print(f"  [OK] grid_rows={n_rows}, header=HZ..JAX")

    atl_d, atl_st = eval_regimes(atl_grp)
    at_s = summary["atlantic"]
    chk("Atlantic Spencer C1_vs_all", rel_pct([(x[0], x[3]) for x in atl_d]), at_s["C1_vs_all"]["rel_pct"], TOL_REL, fails)
    chk("Atlantic Spencer C1a_vs_night", rel_pct([(x[0], x[1]) for x in atl_d]), at_s["C1a_vs_night"]["rel_pct"], TOL_REL, fails)
    chk("Atlantic Spencer C1b_vs_midday", rel_pct([(x[0], x[2]) for x in atl_d]), at_s["C1b_vs_midday"]["rel_pct"], TOL_REL, fails)
    chk("Atlantic Spencer C3_sun", rel_pct([(x[4], x[5]) for x in atl_d if x[4] is not None and x[5] is not None]), at_s["C3_diel_sun_vs_dark"]["rel_pct"], TOL_REL, fails)
    chk("Atlantic Spencer OR_sun", mh_or(atl_st), at_s["C3_or_sun"]["or_mh"], TOL_OR, fails)

    print("3. Cohort 2 (MARS all calendar days) independent Spencer (1971) recount")
    hour_bins = defaultdict(set)
    min_d = max_d = None
    with (args.mars_dir / "clicks_soldeg.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            dto = dt.datetime.fromisoformat(r["time"].strip().replace("Z", "+00:00"))
            if dto.tzinfo is None:
                dto = dto.replace(tzinfo=UTC)
            d = dto.date()
            if min_d is None or d < min_d:
                min_d = d
            if max_d is None or d > max_d:
                max_d = d
            hour_bins[(d, dto.hour)].add(int((dto.minute * 60 + dto.second) // 300))
    ms_grp = defaultdict(list)
    lat_m, lon_m = 36.7125, -122.1869
    d = min_d
    while d <= max_d:
        for hr in range(24):
            tm = dt.datetime(d.year, d.month, d.day, hr, 0, tzinfo=UTC).timestamp() + 1800.0
            alt, _ = spencer_solar(tm, lat_m, lon_m)
            di = math.floor((tm + lon_m * 240.0) / 86400.0)
            cb = len(hour_bins.get((d, hr), ()))
            ms_grp[("MARS", di, lat_m, lon_m)].append((tm, alt, cb / 12.0, 1 if cb > 0 else 0))
        d += dt.timedelta(days=1)
    ms_d, _ = eval_regimes(ms_grp)
    ms_all = summary["mars"]["sensitivities"]["mars_all_calendar_days"]
    chk("MARS all-days Spencer C1_vs_all", rel_pct([(x[0], x[3]) for x in ms_d]), ms_all["C1_vs_all"]["rel_pct"], TOL_REL, fails)
    chk("MARS all-days Spencer C1a_vs_night", rel_pct([(x[0], x[1]) for x in ms_d]), ms_all["C1a_vs_night"]["rel_pct"], TOL_REL, fails)
    chk("MARS all-days Spencer C1b_vs_midday", rel_pct([(x[0], x[2]) for x in ms_d]), ms_all["C1b_vs_midday"]["rel_pct"], TOL_REL, fails)

    print("4. Exact algebraic replay from exported daily CSVs")
    atl_dr = list(csv.DictReader((args.out_dir / "daily_atlantic_n.csv").open("r", encoding="utf-8", newline=""))) + \
             list(csv.DictReader((args.out_dir / "daily_atlantic_s.csv").open("r", encoding="utf-8", newline="")))
    ms_dr = list(csv.DictReader((args.out_dir / "daily_mars.csv").open("r", encoding="utf-8", newline="")))
    for lbl, dr, sblk in (("Atlantic", atl_dr, summary["atlantic"]), ("MARS", ms_dr, summary["mars"])):
        chk(f"{lbl} exact C1_vs_all", rel_pct([(float(r["mean_tw"]), float(r["mean_non_tw"])) for r in dr]), sblk["C1_vs_all"]["rel_pct"], TOL_EXACT, fails)
        chk(f"{lbl} exact C1a_vs_night", rel_pct([(float(r["mean_tw"]), float(r["mean_ng"])) for r in dr]), sblk["C1a_vs_night"]["rel_pct"], TOL_EXACT, fails)
        chk(f"{lbl} exact C1b_vs_midday", rel_pct([(float(r["mean_tw"]), float(r["mean_md"])) for r in dr]), sblk["C1b_vs_midday"]["rel_pct"], TOL_EXACT, fails)
        chk(f"{lbl} exact C2_dawn", rel_pct([(float(r["mean_dawn"]), float(r["mean_non_tw"])) for r in dr]), sblk["C2_dawn"]["rel_pct"], TOL_EXACT, fails)
        chk(f"{lbl} exact C2_dusk", rel_pct([(float(r["mean_dusk"]), float(r["mean_non_tw"])) for r in dr]), sblk["C2_dusk"]["rel_pct"], TOL_EXACT, fails)

    if fails:
        print(f"VERIFY: FAIL ({len(fails)})")
        for x in fails:
            print("  -", x)
        raise SystemExit(1)
    print("VERIFY: PASS")


if __name__ == "__main__":
    main()
