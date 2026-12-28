#!/usr/bin/env python3
"""Pre-registered scorer for prospective North Pacific crepuscular peak test.

Cohort 1 (Primary, unopened): Aleutian HARPs BD & KS (S2672G, CC0, East longitude).
Cohort 2 (Secondary, cross-basin): MBARI MARS (S470O, MIT, 5-min bins/hr).

Usage:
  python3 -I experiments/pacific-crepuscular/score.py --self-test
  python3 -I experiments/pacific-crepuscular/score.py \
    --aleutians-csv /path/to/AllSites_HourlyBinaryData.csv \
    --mars-dir /path/to/pacific_sunrise_data \
    --sha256 experiments/pacific-crepuscular/inputs.sha256 \
    --out-dir experiments/pacific-crepuscular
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
from typing import Dict, List, Sequence, Tuple

import numpy as np
from scipy import stats

SEED = 20261228
N_BOOT = 10000
N_PERM = 10000
EFFECT_BAR = 10.0
SPLIT_CUTOFF = "2018-12-17"  # #1670 reserved boundary
UTC = dt.timezone.utc

# Verified East longitudes for BD & KS (correcting Posdaljian 2024 Table 1 W-header typo)
BD_DEP2_CUT = dt.datetime(2011, 5, 28, 0, 0, tzinfo=UTC)
BD_DEP1 = (52.6333, 175.6332)
BD_DEP2 = (52.0760, 175.6398)
KS_POS = (52.3168, 178.5207)
MARS_POS = (36.7125, -122.1869)


def site_pos(site: str, t_start: dt.datetime) -> Tuple[float, float]:
    if site == "BD":
        return BD_DEP1 if t_start < BD_DEP2_CUT else BD_DEP2
    if site == "KS":
        return KS_POS
    if site == "MARS":
        return MARS_POS
    raise ValueError(f"Unknown site: {site}")


def noaa_solar(unix_ts: float, lat_deg: float, lon_deg: float) -> Tuple[float, float]:
    """Return (altitude_deg_no_refraction, tst_hours_0_24) via NOAA/Meeus."""
    jd = unix_ts / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + 0.0003032 * t)) % 360.0
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = math.radians(m)
    c = (
        math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t))
        + math.sin(2.0 * mr) * (0.019993 - 0.000101 * t)
        + math.sin(3.0 * mr) * 0.000289
    )
    omega = 125.04 - 1934.136 * t
    omega_r = math.radians(omega)
    lam = (l0 + c) - 0.00569 - 0.00478 * math.sin(omega_r)
    eps0 = 23.0 + (26.0 + (21.448 - t * (46.8150 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    eps = eps0 + 0.00256 * math.cos(omega_r)
    eps_r = math.radians(eps)
    lam_r = math.radians(lam)
    l0_r = math.radians(l0)
    decl = math.asin(max(-1.0, min(1.0, math.sin(eps_r) * math.sin(lam_r))))
    y = math.tan(eps_r / 2.0) ** 2
    eot_min = 4.0 * math.degrees(
        y * math.sin(2.0 * l0_r)
        - 2.0 * e * math.sin(mr)
        + 4.0 * e * y * math.sin(mr) * math.cos(2.0 * l0_r)
        - 0.5 * y * y * math.sin(4.0 * l0_r)
        - 1.25 * e * e * math.sin(2.0 * mr)
    )
    utc_min = (unix_ts % 86400.0) / 60.0
    tst_min = (utc_min + eot_min + 4.0 * lon_deg) % 1440.0
    ha = math.radians(tst_min / 4.0 - 180.0)
    lat_r = math.radians(lat_deg)
    sin_alt = math.sin(lat_r) * math.sin(decl) + math.cos(lat_r) * math.cos(decl) * math.cos(ha)
    return math.degrees(math.asin(max(-1.0, min(1.0, sin_alt)))), tst_min / 60.0


def noaa_day_sr_ss(day_int: int, lat_deg: float, lon_deg: float) -> Tuple[float | None, float | None]:
    """Return geometric (alt=0) sunrise & sunset UTC unix timestamps for local solar day day_int."""
    # Local mean solar noon in UTC
    t_noon_approx = (day_int + 0.5) * 86400.0 - lon_deg * 240.0
    jd = t_noon_approx / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + 0.0003032 * t)) % 360.0
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = math.radians(m)
    c = (
        math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t))
        + math.sin(2.0 * mr) * (0.019993 - 0.000101 * t)
        + math.sin(3.0 * mr) * 0.000289
    )
    omega = 125.04 - 1934.136 * t
    omega_r = math.radians(omega)
    lam = (l0 + c) - 0.00569 - 0.00478 * math.sin(omega_r)
    eps0 = 23.0 + (26.0 + (21.448 - t * (46.8150 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    eps = eps0 + 0.00256 * math.cos(omega_r)
    eps_r = math.radians(eps)
    decl = math.asin(max(-1.0, min(1.0, math.sin(eps_r) * math.sin(math.radians(lam)))))
    y = math.tan(eps_r / 2.0) ** 2
    l0_r = math.radians(l0)
    eot_min = 4.0 * math.degrees(
        y * math.sin(2.0 * l0_r)
        - 2.0 * e * math.sin(mr)
        + 4.0 * e * y * math.sin(mr) * math.cos(2.0 * l0_r)
        - 0.5 * y * y * math.sin(4.0 * l0_r)
        - 1.25 * e * e * math.sin(2.0 * mr)
    )
    cos_ha = -math.tan(math.radians(lat_deg)) * math.tan(decl)
    if cos_ha < -1.0 or cos_ha > 1.0:
        return None, None
    ha_sec = math.degrees(math.acos(cos_ha)) * 240.0
    t_true_noon = t_noon_approx - eot_min * 60.0
    return t_true_noon - ha_sec, t_true_noon + ha_sec


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while ch := f.read(4 * 1024 * 1024):
            h.update(ch)
    return h.hexdigest()


def verify_sha256_map(sha_path: pathlib.Path, paths_by_name: Dict[str, pathlib.Path]) -> Dict[str, str]:
    expected: Dict[str, str] = {}
    for line in sha_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        h, name = line.split(None, 1)
        expected[name.strip()] = h
    verified = {}
    for name, p in paths_by_name.items():
        if name not in expected:
            raise ValueError(f"{name} missing from {sha_path}")
        actual = sha256_file(p)
        if actual != expected[name]:
            raise ValueError(f"SHA-256 mismatch for {name}: expected {expected[name]}, got {actual}")
        verified[name] = actual
    return verified


def parse_tbin(s: str) -> dt.datetime:
    return dt.datetime.strptime(s.strip(), "%m/%d/%Y %H:%M").replace(tzinfo=UTC)


def annotate_rows(rows: List[dict]) -> None:
    for r in rows:
        lat, lon = site_pos(r["site"], r["t_start"])
        t_mid = r["t_start"].timestamp() + 1800.0
        alt, tst = noaa_solar(t_mid, lat, lon)
        day_int = math.floor((t_mid + lon * 240.0) / 86400.0)
        d_obj = dt.datetime.fromtimestamp(day_int * 86400.0, tz=UTC)
        r["lat"] = lat
        r["lon"] = lon
        r["t_mid_unix"] = t_mid
        r["alt_deg"] = alt
        r["tst_hr"] = tst
        r["noon_half"] = 6.0 <= tst < 18.0
        r["day_int"] = day_int
        r["date"] = d_obj.strftime("%Y-%m-%d")
        r["year"] = d_obj.year


def load_aleutians(csv_path: pathlib.Path) -> Tuple[List[dict], dict]:
    counts: Dict[Tuple[str, dt.datetime], int] = defaultdict(int)
    raw = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            site = r["Site"].strip()
            if site not in ("BD", "KS"):
                continue
            t0 = parse_tbin(r["tbin"])
            counts[(site, t0)] += 1
            cb = int(r["Count_Bin"])
            cc = int(r["Count_Click"])
            eb = int(r["Effort_Bin"])
            es = int(r["Effort_Sec"])
            dep = ("BD_dep1" if t0 < BD_DEP2_CUT else "BD_dep2") if site == "BD" else "KS"
            raw.append({
                "site": site,
                "dep": dep,
                "t_start": t0,
                "count_bin": cb,
                "count_click": cc,
                "effort_bin": eb,
                "effort_sec": es,
                "y": (cb / eb) if eb > 0 else math.nan,
                "h": 1 if cb > 0 else 0,
                "c_bin": (cc / cb) if cb > 0 else math.nan,
            })
    dup_keys = {k for k, v in counts.items() if v > 1}
    n_dup_rows = 0
    for r in raw:
        is_dup = (r["site"], r["t_start"]) in dup_keys
        r["is_dup"] = is_dup
        if is_dup:
            n_dup_rows += 1
    annotate_rows(raw)
    qc = {
        "raw_rows_BD_KS": len(raw),
        "raw_rows_BD": sum(1 for r in raw if r["site"] == "BD"),
        "raw_rows_BD_dep1": sum(1 for r in raw if r["dep"] == "BD_dep1"),
        "raw_rows_BD_dep2": sum(1 for r in raw if r["dep"] == "BD_dep2"),
        "raw_rows_KS": sum(1 for r in raw if r["site"] == "KS"),
        "dup_keys": len(dup_keys),
        "dup_rows_dropped": n_dup_rows,
    }
    return raw, qc


def load_mars_effort_dates(mat_path: pathlib.Path, min_hours: float = 23.0) -> Tuple[set[dt.date], dict]:
    import scipy.io
    mat = scipy.io.loadmat(str(mat_path), simplify_cells=True)
    D = mat["D"]
    if isinstance(D, dict):
        ct = np.asarray(D["ct"], dtype=np.float64)
        dnum = np.asarray(D["time"], dtype=np.float64).ravel()
    else:
        ct = np.asarray(D[1], dtype=np.float64)
        dnum = np.asarray(D[4], dtype=np.float64).ravel()
    row43 = ct[43] if ct.ndim == 3 else ct
    tot_raw = row43.sum(axis=-1)
    med_raw = float(np.median(tot_raw[tot_raw > 0])) if np.any(tot_raw > 0) else 0.0
    scale = 720.0 if med_raw > 5000 else (12.0 if med_raw > 100 else 1.0)
    hours = tot_raw / scale
    eligible: set[dt.date] = set()
    for dn, hr in zip(dnum, hours):
        if np.isfinite(dn) and np.isfinite(hr) and hr >= min_hours:
            d_obj = dt.date.fromordinal(int(round(dn - 366.0)))
            if d_obj >= dt.date(2015, 8, 1):
                eligible.add(d_obj)
    return eligible, {"n_effort_dates": len(eligible), "first": min(eligible).isoformat(), "last": max(eligible).isoformat()}


def load_mars_hourly(clicks_csv: pathlib.Path, mat_path: pathlib.Path, bin_min: int = 5, use_effort: bool = True) -> Tuple[List[dict], dict]:
    import time as _t
    # Load click timestamps sorted
    ts_list: List[float] = []
    with clicks_csv.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            dto = dt.datetime.fromisoformat(r["time"].strip().replace("Z", "+00:00"))
            if dto.tzinfo is None:
                dto = dto.replace(tzinfo=UTC)
            ts_list.append(dto.timestamp())
    ts_arr = np.sort(np.array(ts_list, dtype=np.float64))

    if use_effort:
        elig_dates, eff_meta = load_mars_effort_dates(mat_path)
    else:
        d_first = dt.datetime.fromtimestamp(float(ts_arr[0]), tz=UTC).date()
        d_last = dt.datetime.fromtimestamp(float(ts_arr[-1]), tz=UTC).date()
        elig_dates = set()
        d = d_first
        while d <= d_last:
            elig_dates.add(d)
            d += dt.timedelta(days=1)
        eff_meta = {"n_effort_dates": len(elig_dates), "first": d_first.isoformat(), "last": d_last.isoformat()}

    n_sub = 60 // bin_min
    bin_sec = bin_min * 60.0
    rows: List[dict] = []
    for d in sorted(elig_dates):
        day0 = dt.datetime(d.year, d.month, d.day, 0, 0, tzinfo=UTC)
        day0_ts = day0.timestamp()
        i0 = int(np.searchsorted(ts_arr, day0_ts, side="left"))
        i1 = int(np.searchsorted(ts_arr, day0_ts + 86400.0, side="left"))
        sub_present = np.zeros((24, n_sub), dtype=np.int8)
        sub_counts = np.zeros(24, dtype=np.int64)
        if i1 > i0:
            offs = ts_arr[i0:i1] - day0_ts
            hrs = np.clip((offs // 3600.0).astype(np.int64), 0, 23)
            subs = np.clip(((offs % 3600.0) // bin_sec).astype(np.int64), 0, n_sub - 1)
            sub_present[hrs, subs] = 1
            np.add.at(sub_counts, hrs, 1)
        for hr in range(24):
            cb = int(sub_present[hr].sum())
            cc = int(sub_counts[hr])
            rows.append({
                "site": "MARS",
                "dep": "MARS",
                "t_start": day0 + dt.timedelta(hours=hr),
                "count_bin": cb,
                "count_click": cc,
                "effort_bin": n_sub,
                "effort_sec": 3600,
                "y": cb / n_sub,
                "h": 1 if cb > 0 else 0,
                "c_bin": (cc / cb) if cb > 0 else math.nan,
                "is_dup": False,
            })
    annotate_rows(rows)
    qc = {**eff_meta, "bin_min": bin_min, "use_effort": use_effort, "n_clicks": int(len(ts_arr)), "n_hours": len(rows)}
    return rows, qc


def block_pair_stats(
    pairs: Sequence[Tuple[str, int, float, float]],
    seed: int = SEED,
    n_boot: int = N_BOOT,
    n_perm: int = N_PERM,
) -> dict:
    """Compute rel_pct, abs_diff, 7-day block bootstrap 95% CI, and sign-flip p_block.

    Each element: (site, day_int, val_a, val_b); contrast is a - b.
    """
    n = len(pairs)
    if n == 0:
        return {"n_days": 0, "n_blocks": 0, "mean_a": None, "mean_b": None, "abs_diff": None, "rel_pct": None, "rel_ci_lo": None, "rel_ci_hi": None, "p_block": None}

    blocks: Dict[Tuple[str, int], List[Tuple[float, float]]] = defaultdict(list)
    for site, di, va, vb in pairs:
        blocks[(site, di // 7)].append((va, vb))
    b_keys = sorted(blocks)
    nb = len(b_keys)
    b_cnt = np.array([len(blocks[k]) for k in b_keys], dtype=np.float64)
    b_sa = np.array([sum(x[0] for x in blocks[k]) for k in b_keys], dtype=np.float64)
    b_sb = np.array([sum(x[1] for x in blocks[k]) for k in b_keys], dtype=np.float64)
    b_sd = b_sa - b_sb
    tot_n = float(b_cnt.sum())
    ma = float(b_sa.sum() / tot_n)
    mb = float(b_sb.sum() / tot_n)
    ad = ma - mb
    denom = 0.5 * (ma + mb)
    rp = (100.0 * ad / denom) if denom > 0 else None

    if nb < 2 or denom <= 0:
        return {"n_days": n, "n_blocks": nb, "mean_a": ma, "mean_b": mb, "abs_diff": ad, "rel_pct": rp, "rel_ci_lo": None, "rel_ci_hi": None, "p_block": None}

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, nb, size=(n_boot, nb))
    bn = b_cnt[idx].sum(axis=1)
    bsa = b_sa[idx].sum(axis=1) / bn
    bsb = b_sb[idx].sum(axis=1) / bn
    bden = 0.5 * (bsa + bsb)
    with np.errstate(divide="ignore", invalid="ignore"):
        brel = np.where(bden > 0, 100.0 * (bsa - bsb) / bden, np.nan)
    bv = brel[np.isfinite(brel)]
    lo, hi = (float(x) for x in np.percentile(bv, [2.5, 97.5])) if len(bv) else (None, None)

    obs = abs(ad)
    ge = 0
    done = 0
    while done < n_perm:
        m = min(2000, n_perm - done)
        signs = rng.choice([-1.0, 1.0], size=(m, nb))
        ge += int(np.sum(np.abs((signs @ b_sd) / tot_n) >= obs - 1e-15))
        done += m
    p_block = float((ge + 1) / (n_perm + 1))

    return {
        "n_days": n,
        "n_blocks": nb,
        "mean_a": ma,
        "mean_b": mb,
        "abs_diff": ad,
        "rel_pct": rp,
        "rel_ci_lo": lo,
        "rel_ci_hi": hi,
        "p_block": p_block,
    }


def mh_odds_ratio(tables: Sequence[Tuple[str, int, int, int, int, int]], seed: int = SEED + 5) -> dict:
    info = []
    for site, di, a, b, c, d in tables:
        n = a + b + c + d
        if n <= 0:
            continue
        ai = a * d / n
        bi = b * c / n
        if ai + bi > 0:
            info.append((site, di, ai, bi))
    sa = sum(x[2] for x in info)
    sb = sum(x[3] for x in info)
    if not info or sa <= 0 or sb <= 0:
        return {"n_informative_days": len(info), "or_mh": None, "ci4_lo": None, "ci4_hi": None, "ci7_lo": None, "ci7_hi": None}
    or_mh = sa / sb
    b4: Dict[Tuple[str, int], List[float]] = defaultdict(lambda: [0.0, 0.0])
    b7: Dict[Tuple[str, int], List[float]] = defaultdict(lambda: [0.0, 0.0])
    for site, di, ai, bi in info:
        b4[(site, di // 4)][0] += ai
        b4[(site, di // 4)][1] += bi
        b7[(site, di // 7)][0] += ai
        b7[(site, di // 7)][1] += bi
    a4 = np.array([v[0] for v in b4.values() if v[0] + v[1] > 0], dtype=np.float64)
    b4a = np.array([v[1] for v in b4.values() if v[0] + v[1] > 0], dtype=np.float64)
    k4 = len(a4)
    if k4 >= 2:
        u = a4 / a4.sum() - b4a / b4a.sum()
        se = math.sqrt(float(np.sum(u * u)) * k4 / (k4 - 1))
        w = a4 + b4a
        df = max(1.0, float((w.sum() ** 2) / np.sum(w * w) - 1.0))
        tc = float(stats.t.ppf(0.975, df))
        ci4_lo = math.exp(math.log(or_mh) - tc * se)
        ci4_hi = math.exp(math.log(or_mh) + tc * se)
    else:
        ci4_lo = ci4_hi = None
    a7 = np.array([v[0] for v in b7.values() if v[0] + v[1] > 0], dtype=np.float64)
    b7a = np.array([v[1] for v in b7.values() if v[0] + v[1] > 0], dtype=np.float64)
    k7 = len(a7)
    if k7 >= 2:
        rng = np.random.default_rng(seed)
        idx = rng.integers(0, k7, size=(N_BOOT, k7))
        sa_b = a7[idx].sum(axis=1)
        sb_b = b7a[idx].sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            bors = np.where((sa_b > 0) & (sb_b > 0), sa_b / sb_b, np.nan)
        bors = bors[np.isfinite(bors)]
        ci7_lo, ci7_hi = (float(x) for x in np.percentile(bors, [2.5, 97.5])) if len(bors) else (None, None)
    else:
        ci7_lo = ci7_hi = None
    return {"n_informative_days": len(info), "n_blocks_4d": k4, "or_mh": float(or_mh), "ci4_lo": ci4_lo, "ci4_hi": ci4_hi, "ci7_lo": ci7_lo, "ci7_hi": ci7_hi}


def assign_day_regimes(
    rows: Sequence[dict],
    half_width_h: float = 2.0,
    elev_band_deg: float | None = None,
    min_each_regime: int = 2,
    min_eff_bin: int = 6,
    min_eff_sec: int = 1500,
    metric: str = "y",
) -> Tuple[List[dict], List[Tuple[str, int, int, int, int, int]], List[Tuple[str, int, int, int, int, int]]]:
    grouped: Dict[Tuple[str, int], List[dict]] = defaultdict(list)
    for r in rows:
        if r["is_dup"]:
            continue
        if r["effort_bin"] < min_eff_bin or r["effort_sec"] < min_eff_sec:
            continue
        grouped[(r["site"], r["day_int"])].append(r)

    daily: List[dict] = []
    or_sun_t = []
    or_noon_t = []
    sr_ss_cache: Dict[Tuple[str, int, float, float], Tuple[float | None, float | None]] = {}

    for (site, di), grp in sorted(grouped.items()):
        # Standard diel OR tables
        a_s = sum(1 for r in grp if r["alt_deg"] > 0.0 and r["h"] == 1)
        b_s = sum(1 for r in grp if r["alt_deg"] > 0.0 and r["h"] == 0)
        c_s = sum(1 for r in grp if r["alt_deg"] <= 0.0 and r["h"] == 1)
        d_s = sum(1 for r in grp if r["alt_deg"] <= 0.0 and r["h"] == 0)
        if (a_s + b_s) >= 4 and (c_s + d_s) >= 4:
            or_sun_t.append((site, di, a_s, b_s, c_s, d_s))
        a_n = sum(1 for r in grp if r["noon_half"] and r["h"] == 1)
        b_n = sum(1 for r in grp if r["noon_half"] and r["h"] == 0)
        c_n = sum(1 for r in grp if (not r["noon_half"]) and r["h"] == 1)
        d_n = sum(1 for r in grp if (not r["noon_half"]) and r["h"] == 0)
        if (a_n + b_n) > 0 and (c_n + d_n) > 0:
            or_noon_t.append((site, di, a_n, b_n, c_n, d_n))

        lat, lon = grp[0]["lat"], grp[0]["lon"]
        ck = (site, di, lat, lon)
        if ck not in sr_ss_cache:
            sr_ss_cache[ck] = noaa_day_sr_ss(di, lat, lon)
        t_sr, t_ss = sr_ss_cache[ck]
        if t_sr is None or t_ss is None:
            continue

        tw, dawn, dusk, ng, md = [], [], [], [], []
        sun_v, dark_v = [], []
        overlap = False
        for r in grp:
            val = r[metric]
            if not math.isfinite(val):
                continue
            if r["alt_deg"] > 0.0:
                sun_v.append(val)
            else:
                dark_v.append(val)
            if elev_band_deg is not None:
                is_dawn = (-elev_band_deg <= r["alt_deg"] <= elev_band_deg) and r["tst_hr"] < 12.0
                is_dusk = (-elev_band_deg <= r["alt_deg"] <= elev_band_deg) and r["tst_hr"] >= 12.0
            else:
                hw = half_width_h * 3600.0
                is_dawn = abs(r["t_mid_unix"] - t_sr) <= hw
                is_dusk = abs(r["t_mid_unix"] - t_ss) <= hw
            if is_dawn and is_dusk:
                overlap = True
                break
            if is_dawn:
                dawn.append(val)
                tw.append(val)
            elif is_dusk:
                dusk.append(val)
                tw.append(val)
            elif r["alt_deg"] <= 0.0:
                ng.append(val)
            else:
                md.append(val)
        if overlap:
            continue
        if len(tw) >= min_each_regime and len(ng) >= min_each_regime and len(md) >= min_each_regime and len(dawn) >= 1 and len(dusk) >= 1:
            m_tw = sum(tw) / len(tw)
            m_ng = sum(ng) / len(ng)
            m_md = sum(md) / len(md)
            m_dw = sum(dawn) / len(dawn)
            m_dk = sum(dusk) / len(dusk)
            m_non = 0.5 * (m_ng + m_md)
            m_sun = (sum(sun_v) / len(sun_v)) if sun_v else math.nan
            m_drk = (sum(dark_v) / len(dark_v)) if dark_v else math.nan
            daily.append({
                "site": site,
                "dep": grp[0]["dep"],
                "day_int": di,
                "date": grp[0]["date"],
                "year": grp[0]["year"],
                "n_tw": len(tw),
                "n_ng": len(ng),
                "n_md": len(md),
                "n_dawn": len(dawn),
                "n_dusk": len(dusk),
                "mean_tw": m_tw,
                "mean_ng": m_ng,
                "mean_md": m_md,
                "mean_dawn": m_dw,
                "mean_dusk": m_dk,
                "mean_non_tw": m_non,
                "mean_sun": m_sun,
                "mean_dark": m_drk,
            })
    return daily, or_sun_t, or_noon_t


def same_clock_hour_centered(rows: Sequence[dict], half_width_h: float = 2.0, min_eff_bin: int = 6, min_eff_sec: int = 1500, mode: str = "tw", seed: int = SEED + 80) -> dict:
    """Within-day centered (y - day_mean_y) contrast strictly inside same (site, TST hour)."""
    filt = [r for r in rows if (not r["is_dup"]) and r["effort_bin"] >= min_eff_bin and r["effort_sec"] >= min_eff_sec]
    if not filt:
        return {"n_cells": 0, "weighted_rel_pct": None}

    sr_ss: Dict[Tuple[str, int, float, float], Tuple[float | None, float | None]] = {}
    day_ys: Dict[Tuple[str, int], List[float]] = defaultdict(list)
    for r in filt:
        day_ys[(r["site"], r["day_int"])].append(r["y"])
    day_mean = {k: sum(v) / len(v) for k, v in day_ys.items()}
    grand_mean = sum(r["y"] for r in filt) / len(filt)

    tagged = []
    cnt_a: Dict[Tuple[str, int], int] = defaultdict(int)
    cnt_b: Dict[Tuple[str, int], int] = defaultdict(int)
    for r in filt:
        lat, lon = r["lat"], r["lon"]
        ck = (r["site"], r["day_int"], lat, lon)
        if ck not in sr_ss:
            sr_ss[ck] = noaa_day_sr_ss(r["day_int"], lat, lon)
        t_sr, t_ss = sr_ss[ck]
        if t_sr is None or t_ss is None:
            continue
        if mode == "tw":
            hw = half_width_h * 3600.0
            flag = (abs(r["t_mid_unix"] - t_sr) <= hw) or (abs(r["t_mid_unix"] - t_ss) <= hw)
        else:
            flag = r["alt_deg"] > 0.0
        hr = int(math.floor(r["tst_hr"])) % 24
        key = (r["site"], hr)
        if flag:
            cnt_a[key] += 1
        else:
            cnt_b[key] += 1
        tagged.append((r["site"], r["day_int"], key, flag, r["y"] - day_mean[(r["site"], r["day_int"])]))

    qual = sorted(k for k in set(cnt_a) | set(cnt_b) if cnt_a[k] >= 15 and cnt_b[k] >= 15)
    if not qual or grand_mean <= 0:
        return {"n_cells": len(qual), "weighted_rel_pct": None}
    qset = set(qual)
    cidx = {k: i for i, k in enumerate(qual)}
    bkeys = sorted({(s, d // 7) for s, d, ck, _, _ in tagged if ck in qset})
    bidx = {k: i for i, k in enumerate(bkeys)}
    nb, nc = len(bkeys), len(qual)

    sa = np.zeros((nb, nc), dtype=np.float64)
    ca = np.zeros((nb, nc), dtype=np.float64)
    sb = np.zeros((nb, nc), dtype=np.float64)
    cb = np.zeros((nb, nc), dtype=np.float64)
    for s, d, ck, fl, yc in tagged:
        if ck not in qset:
            continue
        bi, ci = bidx[(s, d // 7)], cidx[ck]
        if fl:
            sa[bi, ci] += yc
            ca[bi, ci] += 1.0
        else:
            sb[bi, ci] += yc
            cb[bi, ci] += 1.0

    tca, tcb = ca.sum(axis=0), cb.sum(axis=0)
    w = (tca * tcb) / (tca + tcb)
    diff = (sa.sum(axis=0) / tca) - (sb.sum(axis=0) / tcb)
    obs_abs = float(np.sum(w * diff) / np.sum(w))
    obs_rel = 100.0 * obs_abs / grand_mean

    rng = np.random.default_rng(seed)
    brel = np.empty(N_BOOT, dtype=np.float64)
    valid = 0
    for _ in range(N_BOOT):
        idx = rng.integers(0, nb, size=nb)
        ca_b = ca[idx].sum(axis=0)
        cb_b = cb[idx].sum(axis=0)
        mk = (ca_b > 0) & (cb_b > 0)
        if not np.any(mk):
            continue
        w_b = (ca_b[mk] * cb_b[mk]) / (ca_b[mk] + cb_b[mk])
        d_b = (sa[idx].sum(axis=0)[mk] / ca_b[mk]) - (sb[idx].sum(axis=0)[mk] / cb_b[mk])
        brel[valid] = 100.0 * float(np.sum(w_b * d_b) / np.sum(w_b)) / grand_mean
        valid += 1
    brel = brel[:valid]
    se = float(np.std(brel, ddof=1)) if valid > 1 else None
    ci = [float(x) for x in np.percentile(brel, [2.5, 97.5])] if valid > 1 else None
    pw = float(2.0 * stats.norm.sf(abs(obs_rel) / se)) if se and se > 0 else None
    return {
        "mode": mode,
        "n_cells": nc,
        "n_blocks_7d": nb,
        "n_hours_used": int(tca.sum() + tcb.sum()),
        "weighted_abs_diff": obs_abs,
        "weighted_rel_pct": obs_rel,
        "weighted_rel_se": se,
        "weighted_rel_ci95": ci,
        "p_wald_two_sided": pw,
    }


def aligned_profile(rows: Sequence[dict], min_eff_bin: int = 6, min_eff_sec: int = 1500) -> dict:
    filt = [r for r in rows if (not r["is_dup"]) and r["effort_bin"] >= min_eff_bin and r["effort_sec"] >= min_eff_sec]
    by_site: Dict[str, List[dict]] = defaultdict(list)
    for r in filt:
        by_site[r["site"]].append(r)

    sr_y: Dict[int, List[float]] = defaultdict(list)
    ss_y: Dict[int, List[float]] = defaultdict(list)
    n_sr = n_ss = 0
    for site, srows in sorted(by_site.items()):
        srows.sort(key=lambda x: x["t_mid_unix"])
        times = np.array([x["t_mid_unix"] for x in srows], dtype=np.float64)
        ys = [x["y"] for x in srows]
        for i in range(1, len(srows)):
            if abs((srows[i]["t_mid_unix"] - srows[i - 1]["t_mid_unix"]) - 3600.0) > 1.0:
                continue
            a0, a1 = srows[i - 1]["alt_deg"], srows[i]["alt_deg"]
            if a0 <= 0.0 < a1:
                tc = srows[i - 1]["t_mid_unix"] + (-a0 / (a1 - a0)) * 3600.0
                n_sr += 1
                lo = int(np.searchsorted(times, tc - 4.0 * 3600.0, side="left"))
                hi = int(np.searchsorted(times, tc + 5.0 * 3600.0, side="left"))
                for j in range(lo, hi):
                    b = int(math.floor((times[j] - tc) / 3600.0))
                    if -4 <= b <= 4:
                        sr_y[b].append(ys[j])
            elif a0 > 0.0 >= a1:
                tc = srows[i - 1]["t_mid_unix"] + (-a0 / (a1 - a0)) * 3600.0
                n_ss += 1
                lo = int(np.searchsorted(times, tc - 4.0 * 3600.0, side="left"))
                hi = int(np.searchsorted(times, tc + 5.0 * 3600.0, side="left"))
                for j in range(lo, hi):
                    b = int(math.floor((times[j] - tc) / 3600.0))
                    if -4 <= b <= 4:
                        ss_y[b].append(ys[j])

    def fmt(d):
        return [{"rel_hour": b, "n": len(d[b]), "mean_y": (sum(d[b]) / len(d[b])) if d[b] else None} for b in range(-4, 5)]

    return {"sunrise": {"n_transitions": n_sr, "bins": fmt(sr_y)}, "sunset": {"n_transitions": n_ss, "bins": fmt(ss_y)}}


def determine_verdict(c1: dict, c1a: dict, c1b: dict, c2_dw: dict, c2_dk: dict) -> str:
    if c1["rel_ci_hi"] is None or c1a["rel_ci_hi"] is None or c1b["rel_ci_hi"] is None:
        return "INCONCLUSIVE"
    if (
        c1["rel_pct"] >= EFFECT_BAR
        and c1["rel_ci_lo"] > 0.0
        and c1["p_block"] < 0.01
        and c1a["rel_ci_lo"] > 0.0
        and c1b["rel_ci_lo"] > 0.0
        and (c2_dw["rel_pct"] or 0.0) > 0.0
        and (c2_dk["rel_pct"] or 0.0) > 0.0
    ):
        return "REPLICATED_CREPUSCULAR"
    if c1["rel_ci_hi"] < EFFECT_BAR or c1a["rel_ci_hi"] <= 0.0 or c1b["rel_ci_hi"] <= 0.0:
        return "FAIL"
    return "INCONCLUSIVE"


def score_cohort(rows: Sequence[dict], name: str, min_eff_bin: int = 6, min_eff_sec: int = 1500, seed_off: int = 0) -> Tuple[dict, dict, List[dict]]:
    daily, or_sun_t, or_noon_t = assign_day_regimes(rows, half_width_h=2.0, min_each_regime=2, min_eff_bin=min_eff_bin, min_eff_sec=min_eff_sec)
    c1 = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in daily], seed=SEED + seed_off)
    c1a = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_ng"]) for r in daily], seed=SEED + seed_off + 1)
    c1b = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_md"]) for r in daily], seed=SEED + seed_off + 2)
    c2_dw = block_pair_stats([(r["site"], r["day_int"], r["mean_dawn"], r["mean_non_tw"]) for r in daily], seed=SEED + seed_off + 3)
    c2_dk = block_pair_stats([(r["site"], r["day_int"], r["mean_dusk"], r["mean_non_tw"]) for r in daily], seed=SEED + seed_off + 4)
    c3_sun = block_pair_stats([(r["site"], r["day_int"], r["mean_sun"], r["mean_dark"]) for r in daily if math.isfinite(r["mean_sun"]) and math.isfinite(r["mean_dark"])], seed=SEED + seed_off + 5)
    or_sun = mh_odds_ratio(or_sun_t, seed=SEED + seed_off + 6)
    or_noon = mh_odds_ratio(or_noon_t, seed=SEED + seed_off + 7)
    c4_tw = same_clock_hour_centered(rows, half_width_h=2.0, min_eff_bin=min_eff_bin, min_eff_sec=min_eff_sec, mode="tw", seed=SEED + seed_off + 8)
    c4_sun = same_clock_hour_centered(rows, half_width_h=2.0, min_eff_bin=min_eff_bin, min_eff_sec=min_eff_sec, mode="sun", seed=SEED + seed_off + 9)

    sens = {}
    for lbl, kw in [
        ("hw_1p5h", dict(half_width_h=1.5)),
        ("hw_3p0h", dict(half_width_h=3.0)),
        ("elev_pm12deg", dict(elev_band_deg=12.0)),
    ]:
        sd, _, _ = assign_day_regimes(rows, min_each_regime=1, min_eff_bin=min_eff_bin, min_eff_sec=min_eff_sec, **kw)
        sens[lbl] = {
            "C1_vs_all": block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in sd], seed=SEED + seed_off + 20 + len(sens)),
            "C1a_vs_night": block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_ng"]) for r in sd], seed=SEED + seed_off + 30 + len(sens)),
            "C1b_vs_midday": block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_md"]) for r in sd], seed=SEED + seed_off + 40 + len(sens)),
        }

    # Sub-groups
    if name == "aleutians":
        for dep in ("BD_dep1", "BD_dep2", "KS"):
            sub = [r for r in daily if r["dep"] == dep]
            sens[f"sub_{dep}"] = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in sub], seed=SEED + seed_off + 50 + len(sens))
        sd_f, _, _ = assign_day_regimes(rows, half_width_h=2.0, min_each_regime=2, min_eff_bin=12, min_eff_sec=3600)
        sens["full_effort_3600"] = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in sd_f], seed=SEED + seed_off + 60)
        sd_cb, _, _ = assign_day_regimes(rows, half_width_h=2.0, min_each_regime=1, min_eff_bin=min_eff_bin, min_eff_sec=min_eff_sec, metric="c_bin")
        sens["clicks_per_active_bin"] = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in sd_cb], seed=SEED + seed_off + 61)
    else:
        pre = [r for r in daily if r["date"] < SPLIT_CUTOFF]
        post = [r for r in daily if r["date"] >= SPLIT_CUTOFF]
        sens["pre_2018_12_17"] = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in pre], seed=SEED + seed_off + 50)
        sens["post_2018_12_17"] = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in post], seed=SEED + seed_off + 51)

    verdict = determine_verdict(c1, c1a, c1b, c2_dw, c2_dk)
    res = {
        "cohort": name,
        "verdict": verdict,
        "C1_vs_all": c1,
        "C1a_vs_night": c1a,
        "C1b_vs_midday": c1b,
        "C2_dawn": c2_dw,
        "C2_dusk": c2_dk,
        "C3_diel_sun_vs_dark": c3_sun,
        "C3_or_sun": or_sun,
        "C3_or_noon": or_noon,
        "C4_same_hour_tw_centered": c4_tw,
        "C4_same_hour_sun_centered": c4_sun,
        "sensitivities": sens,
    }
    return res, aligned_profile(rows, min_eff_bin=min_eff_bin, min_eff_sec=min_eff_sec), daily


def _synthetic(mode: str) -> List[dict]:
    rng = np.random.default_rng(777)
    start = dt.datetime(2016, 1, 1, 0, 0, tzinfo=UTC)
    rows = []
    for site in ("BD", "KS"):
        for h_i in range(450 * 24):
            t0 = start + dt.timedelta(hours=h_i)
            lat, lon = site_pos(site, t0)
            tm = t0.timestamp() + 1800.0
            alt, tst = noaa_solar(tm, lat, lon)
            di = math.floor((tm + lon * 240.0) / 86400.0)
            t_sr, t_ss = noaa_day_sr_ss(di, lat, lon)
            is_dw = (t_sr is not None) and abs(tm - t_sr) <= 2.0 * 3600.0
            is_dk = (t_ss is not None) and abs(tm - t_ss) <= 2.0 * 3600.0
            p = 0.25
            if mode == "null":
                pass
            elif mode == "step_day_25":
                p = 0.285 if alt > 0.0 else 0.22
            elif mode == "crepuscular_25":
                p = 0.30 if (is_dw or is_dk) else 0.22
            elif mode == "dawn_only_25":
                p = 0.34 if is_dw else 0.22
            p = max(0.02, min(0.95, p + 0.05 * math.sin(di / 17.0)))
            cb = int(rng.binomial(12, p))
            rows.append({
                "site": site,
                "dep": site,
                "t_start": t0,
                "count_bin": cb,
                "count_click": cb * 20,
                "effort_bin": 12,
                "effort_sec": 3600,
                "y": cb / 12.0,
                "h": 1 if cb > 0 else 0,
                "c_bin": 20.0 if cb > 0 else math.nan,
                "is_dup": False,
            })
    annotate_rows(rows)
    return rows


def run_self_test() -> None:
    print("Running 4-scenario synthetic crepuscular self-test...")
    r_null, _, _ = score_cohort(_synthetic("null"), "aleutians", seed_off=0)
    assert r_null["verdict"] == "FAIL", f"null got {r_null['verdict']}: {r_null['C1_vs_all']}"
    print(f"  [PASS] null: C1={r_null['C1_vs_all']['rel_pct']:+.2f}%, verdict={r_null['verdict']}")

    r_step, _, _ = score_cohort(_synthetic("step_day_25"), "aleutians", seed_off=100)
    assert r_step["verdict"] == "FAIL", f"step_day_25 got {r_step['verdict']}: {r_step['C1_vs_all']}, C1b={r_step['C1b_vs_midday']}"
    print(f"  [PASS] step_day_25: C1={r_step['C1_vs_all']['rel_pct']:+.2f}%, C1b_vs_MD={r_step['C1b_vs_midday']['rel_pct']:+.2f}%, verdict={r_step['verdict']}")

    r_crep, _, _ = score_cohort(_synthetic("crepuscular_25"), "aleutians", seed_off=200)
    assert r_crep["verdict"] == "REPLICATED_CREPUSCULAR", f"crep got {r_crep['verdict']}: {r_crep['C1_vs_all']}"
    assert r_crep["C4_same_hour_tw_centered"]["weighted_rel_pct"] > 5.0
    print(f"  [PASS] crepuscular_25: C1={r_crep['C1_vs_all']['rel_pct']:+.2f}%, C1a={r_crep['C1a_vs_night']['rel_pct']:+.2f}%, C1b={r_crep['C1b_vs_midday']['rel_pct']:+.2f}%, C4={r_crep['C4_same_hour_tw_centered']['weighted_rel_pct']:+.2f}%, verdict={r_crep['verdict']}")

    r_dawn, _, _ = score_cohort(_synthetic("dawn_only_25"), "aleutians", seed_off=300)
    assert r_dawn["verdict"] != "REPLICATED_CREPUSCULAR", f"dawn_only should NOT replicate, got {r_dawn['verdict']}"
    print(f"  [PASS] dawn_only_25: C1={r_dawn['C1_vs_all']['rel_pct']:+.2f}%, Dawn={r_dawn['C2_dawn']['rel_pct']:+.2f}%, Dusk={r_dawn['C2_dusk']['rel_pct']:+.2f}%, verdict={r_dawn['verdict']}")
    print("SELF-TEST: ALL 4 PASSED")


def write_daily(path: pathlib.Path, daily: List[dict]) -> None:
    cols = ["site", "dep", "day_int", "date", "year", "n_tw", "n_ng", "n_md", "n_dawn", "n_dusk",
            "mean_tw", "mean_ng", "mean_md", "mean_dawn", "mean_dusk", "mean_non_tw", "mean_sun", "mean_dark"]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(daily)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--aleutians-csv", type=pathlib.Path)
    ap.add_argument("--mars-dir", type=pathlib.Path)
    ap.add_argument("--sha256", type=pathlib.Path, default=pathlib.Path("experiments/pacific-crepuscular/inputs.sha256"))
    ap.add_argument("--out-dir", type=pathlib.Path, default=pathlib.Path("experiments/pacific-crepuscular"))
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return

    clicks_csv = args.mars_dir / "clicks_soldeg.csv"
    mat_path = args.mars_dir / "recording_time.mat"
    sha_map = verify_sha256_map(args.sha256, {
        "AllSites_HourlyBinaryData.csv": args.aleutians_csv,
        "clicks_soldeg.csv": clicks_csv,
        "recording_time.mat": mat_path,
    })

    al_rows, al_qc = load_aleutians(args.aleutians_csv)
    al_res, al_prof, al_daily = score_cohort(al_rows, "aleutians", min_eff_bin=6, min_eff_sec=1500, seed_off=0)

    ms_rows, ms_qc = load_mars_hourly(clicks_csv, mat_path, bin_min=5, use_effort=True)
    ms_res, ms_prof, ms_daily = score_cohort(ms_rows, "mars", min_eff_bin=12, min_eff_sec=3600, seed_off=500)

    # Sensitivities: MARS 10-min bins and MARS all calendar days (for check.py Spencer comparison)
    ms10_rows, _ = load_mars_hourly(clicks_csv, mat_path, bin_min=10, use_effort=True)
    ms10_d, _, _ = assign_day_regimes(ms10_rows, half_width_h=2.0, min_each_regime=2, min_eff_bin=6, min_eff_sec=3600)
    ms_res["sensitivities"]["mars_10min_bins"] = block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in ms10_d], seed=SEED + 601)

    ms_all_rows, ms_all_qc = load_mars_hourly(clicks_csv, mat_path, bin_min=5, use_effort=False)
    ms_all_d, _, _ = assign_day_regimes(ms_all_rows, half_width_h=2.0, min_each_regime=2, min_eff_bin=12, min_eff_sec=3600)
    ms_res["sensitivities"]["mars_all_calendar_days"] = {
        "n_calendar_days": ms_all_qc["n_effort_dates"],
        "C1_vs_all": block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_non_tw"]) for r in ms_all_d], seed=SEED + 602),
        "C1a_vs_night": block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_ng"]) for r in ms_all_d], seed=SEED + 603),
        "C1b_vs_midday": block_pair_stats([(r["site"], r["day_int"], r["mean_tw"], r["mean_md"]) for r in ms_all_d], seed=SEED + 604),
        "C3_diel_sun_vs_dark": block_pair_stats([(r["site"], r["day_int"], r["mean_sun"], r["mean_dark"]) for r in ms_all_d if math.isfinite(r["mean_sun"]) and math.isfinite(r["mean_dark"])], seed=SEED + 605),
    }

    summary = {
        "seed": SEED,
        "effect_bar_pct": EFFECT_BAR,
        "inputs_sha256": sha_map,
        "aleutians_qc": al_qc,
        "mars_qc": ms_qc,
        "aleutians": al_res,
        "mars": ms_res,
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (args.out_dir / "profiles.json").write_text(json.dumps({"aleutians": al_prof, "mars": ms_prof}, indent=2) + "\n", encoding="utf-8")
    write_daily(args.out_dir / "daily_aleutians.csv", al_daily)
    write_daily(args.out_dir / "daily_mars.csv", ms_daily)

    for lbl, r in (("ALEUTIANS (BD+KS)", al_res), ("MONTEREY (MARS)", ms_res)):
        c1, c1a, c1b = r["C1_vs_all"], r["C1a_vs_night"], r["C1b_vs_midday"]
        print(f"=== {lbl}: {r['verdict']} ===")
        print(f"  C1_vs_all: n={c1['n_days']} d, {c1['rel_pct']:+.2f}% [{c1['rel_ci_lo']:+.2f}, {c1['rel_ci_hi']:+.2f}], p={c1['p_block']:.5f}")
        print(f"  C1a_vs_NG: {c1a['rel_pct']:+.2f}% [{c1a['rel_ci_lo']:+.2f}, {c1a['rel_ci_hi']:+.2f}], C1b_vs_MD: {c1b['rel_pct']:+.2f}% [{c1b['rel_ci_lo']:+.2f}, {c1b['rel_ci_hi']:+.2f}]")
        print(f"  Dawn: {r['C2_dawn']['rel_pct']:+.2f}%, Dusk: {r['C2_dusk']['rel_pct']:+.2f}%, C3_sun: {r['C3_diel_sun_vs_dark']['rel_pct']:+.2f}%, C4_tw: {r['C4_same_hour_tw_centered']['weighted_rel_pct']:+.2f}%")


if __name__ == "__main__":
    main()
