#!/usr/bin/env python3
"""Pre-registered scorer for Gulf of Alaska HARP solar diel test (S2672G).

Usage:
  python3 -I experiments/alaska-diel-solar/score.py --self-test
  python3 -I experiments/alaska-diel-solar/score.py \
    --data-dir experiments/killer-whale-visits/hourly \
    --sha256 experiments/alaska-diel-solar/inputs.sha256 \
    --out-json experiments/alaska-diel-solar/summary.json \
    --out-profiles experiments/alaska-diel-solar/profiles.json \
    --out-daily-csv experiments/alaska-diel-solar/daily.csv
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

SEED = 20261225
N_BOOT = 10000
N_PERM = 10000
EFFECT_BAR = 10.0

# Table 1 of Posdaljian et al. 2024 (PLOS ONE 19(7): e0285068)
SITES: Dict[str, Tuple[float, float, str]] = {
    "CB": (58.670, -148.025, "858-1000 m"),
    "PT": (56.243, -142.757, "987-989 m"),
    "QN": (56.341, -145.185, "900-994 m"),
    "AB": (57.514, -146.501, "1200 m"),
    "KOA": (57.224, -150.528, "1000 m"),
}
FILE_TO_SITE = {
    "CB-1.csv": "CB",
    "CB-2.csv": "CB",
    "PT.csv": "PT",
    "QN.csv": "QN",
    "AB.csv": "AB",
    "KOA.csv": "KOA",
}

UTC = dt.timezone.utc


def noaa_solar(unix_ts: float, lat_deg: float, lon_deg: float) -> Tuple[float, float]:
    """Return (altitude_deg_no_refraction, true_solar_time_hours_0_24) via NOAA/Meeus."""
    jd = unix_ts / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0

    l0 = (280.46646 + t * (36000.76983 + 0.0003032 * t)) % 360.0
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)

    m_rad = math.radians(m)
    c = (
        math.sin(m_rad) * (1.914602 - t * (0.004817 + 0.000014 * t))
        + math.sin(2.0 * m_rad) * (0.019993 - 0.000101 * t)
        + math.sin(3.0 * m_rad) * 0.000289
    )
    true_lon = l0 + c
    omega = 125.04 - 1934.136 * t
    omega_rad = math.radians(omega)
    lam = true_lon - 0.00569 - 0.00478 * math.sin(omega_rad)

    eps0 = 23.0 + (26.0 + (21.448 - t * (46.8150 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    eps = eps0 + 0.00256 * math.cos(omega_rad)
    eps_rad = math.radians(eps)
    lam_rad = math.radians(lam)
    l0_rad = math.radians(l0)

    decl_rad = math.asin(max(-1.0, min(1.0, math.sin(eps_rad) * math.sin(lam_rad))))

    y = math.tan(eps_rad / 2.0) ** 2
    eq_time_min = 4.0 * math.degrees(
        y * math.sin(2.0 * l0_rad)
        - 2.0 * e * math.sin(m_rad)
        + 4.0 * e * y * math.sin(m_rad) * math.cos(2.0 * l0_rad)
        - 0.5 * y * y * math.sin(4.0 * l0_rad)
        - 1.25 * e * e * math.sin(2.0 * m_rad)
    )

    utc_min = (unix_ts % 86400.0) / 60.0
    tst_min = (utc_min + eq_time_min + 4.0 * lon_deg) % 1440.0
    ha_deg = tst_min / 4.0 - 180.0

    lat_rad = math.radians(lat_deg)
    ha_rad = math.radians(ha_deg)
    sin_alt = math.sin(lat_rad) * math.sin(decl_rad) + math.cos(lat_rad) * math.cos(decl_rad) * math.cos(ha_rad)
    alt_deg = math.degrees(math.asin(max(-1.0, min(1.0, sin_alt))))
    return alt_deg, tst_min / 60.0


def solar_day_info(unix_mid: float, lon_deg: float) -> Tuple[int, int, int, str]:
    """Return (solar_day_int, year, month, season_quarter)."""
    local_sec = unix_mid + lon_deg * 240.0
    day_int = math.floor(local_sec / 86400.0)
    d = dt.datetime.fromtimestamp(day_int * 86400.0, tz=UTC)
    m = d.month
    if m in (12, 1, 2):
        q = "DJF"
    elif m in (3, 4, 5):
        q = "MAM"
    elif m in (6, 7, 8):
        q = "JJA"
    else:
        q = "SON"
    return day_int, d.year, m, q


def parse_tbin(s: str) -> dt.datetime:
    # Format M/D/YYYY H:MM
    return dt.datetime.strptime(s.strip(), "%m/%d/%Y %H:%M").replace(tzinfo=UTC)


def verify_sha256(sha_path: pathlib.Path) -> Dict[str, str]:
    out = {}
    for line in sha_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split(None, 1)
        rel = rel.strip()
        p = pathlib.Path(rel)
        if not p.exists():
            raise FileNotFoundError(f"Missing input file: {rel}")
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch for {rel}: expected {expected}, got {actual}")
        out[rel] = actual
    return out


def load_rows(data_dir: pathlib.Path) -> Tuple[List[dict], Dict[str, int]]:
    raw_rows: List[dict] = []
    counts_by_key: Dict[Tuple[str, dt.datetime], int] = defaultdict(int)
    file_counts: Dict[str, int] = {}

    for fname in sorted(FILE_TO_SITE):
        site = FILE_TO_SITE[fname]
        fpath = data_dir / fname
        n = 0
        with fpath.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                t_start = parse_tbin(r["tbin"])
                cb = int(r["Count_Bin"])
                cc = int(r["Count_Click"])
                eb = int(r["Effort_Bin"])
                es = int(r["Effort_Sec"])
                key = (site, t_start)
                counts_by_key[key] += 1
                raw_rows.append(
                    {
                        "site": site,
                        "t_start": t_start,
                        "t_mid_unix": t_start.timestamp() + 1800.0,
                        "count_bin": cb,
                        "count_click": cc,
                        "effort_bin": eb,
                        "effort_sec": es,
                    }
                )
                n += 1
        file_counts[fname] = n

    dup_keys = {k for k, v in counts_by_key.items() if v > 1}
    n_dup_rows = sum(1 for r in raw_rows if (r["site"], r["t_start"]) in dup_keys)

    for r in raw_rows:
        lat, lon, _ = SITES[r["site"]]
        alt_deg, tst_hr = noaa_solar(r["t_mid_unix"], lat, lon)
        day_int, yr, mo, q = solar_day_info(r["t_mid_unix"], lon)
        r["is_dup"] = (r["site"], r["t_start"]) in dup_keys
        r["alt_deg"] = alt_deg
        r["tst_hr"] = tst_hr
        r["noon_half"] = 6.0 <= tst_hr < 18.0
        r["day_int"] = day_int
        r["year"] = yr
        r["month"] = mo
        r["quarter"] = q
        r["y"] = (r["count_bin"] / r["effort_bin"]) if r["effort_bin"] > 0 else math.nan
        r["h"] = 1 if r["count_bin"] > 0 else 0
        r["c_hr"] = (r["count_click"] / (r["effort_sec"] / 3600.0)) if r["effort_sec"] > 0 else math.nan
        r["c_bin"] = (r["count_click"] / r["count_bin"]) if r["count_bin"] > 0 else math.nan

    qc = {
        "raw_rows": len(raw_rows),
        "duplicate_site_tbin_keys": len(dup_keys),
        "duplicate_rows_dropped": n_dup_rows,
        "file_row_counts": file_counts,
    }
    return raw_rows, qc


def block_contrast_stats(
    records: Sequence[dict],
    seed: int = SEED,
    n_boot: int = N_BOOT,
    n_perm: int = N_PERM,
) -> dict:
    """Compute rel_pct, abs_diff, 7-day block bootstrap 95% CI, and sign-flip p_block."""
    n = len(records)
    if n == 0:
        return {"n_days": 0, "n_blocks": 0, "mean_sun": None, "mean_dark": None, "abs_diff": None, "rel_pct": None}

    blocks: Dict[Tuple[str, int], List[Tuple[float, float]]] = defaultdict(list)
    for rec in records:
        blocks[(rec["site"], rec["day_int"] // 7)].append((rec["mean_sun"], rec["mean_dark"]))

    b_keys = sorted(blocks)
    nb = len(b_keys)
    b_cnt = np.array([len(blocks[k]) for k in b_keys], dtype=np.float64)
    b_sum_s = np.array([sum(x[0] for x in blocks[k]) for k in b_keys], dtype=np.float64)
    b_sum_d = np.array([sum(x[1] for x in blocks[k]) for k in b_keys], dtype=np.float64)
    b_sum_diff = b_sum_s - b_sum_d

    tot_n = float(b_cnt.sum())
    mean_s = float(b_sum_s.sum() / tot_n)
    mean_d = float(b_sum_d.sum() / tot_n)
    abs_diff = mean_s - mean_d
    denom = 0.5 * (mean_s + mean_d)
    rel_pct = (100.0 * abs_diff / denom) if denom > 0 else None

    if nb < 2 or denom <= 0:
        return {
            "n_days": n,
            "n_blocks": nb,
            "mean_sun": mean_s,
            "mean_dark": mean_d,
            "abs_diff": abs_diff,
            "rel_pct": rel_pct,
            "rel_ci_lo": None,
            "rel_ci_hi": None,
            "abs_ci_lo": None,
            "abs_ci_hi": None,
            "p_block": None,
        }

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, nb, size=(n_boot, nb))
    bn = b_cnt[idx].sum(axis=1)
    bs = b_sum_s[idx].sum(axis=1) / bn
    bd = b_sum_d[idx].sum(axis=1) / bn
    b_abs = bs - bd
    b_denom = 0.5 * (bs + bd)
    with np.errstate(divide="ignore", invalid="ignore"):
        b_rel = np.where(b_denom > 0, 100.0 * b_abs / b_denom, np.nan)
    b_rel_valid = b_rel[np.isfinite(b_rel)]
    rel_lo, rel_hi = np.percentile(b_rel_valid, [2.5, 97.5]) if len(b_rel_valid) else (math.nan, math.nan)
    abs_lo, abs_hi = np.percentile(b_abs, [2.5, 97.5])

    # Two-sided whole-block sign-flip permutation on abs_diff (centered at 0)
    # Chunked for memory efficiency
    obs_abs = abs(abs_diff)
    ge = 0
    chunk = 2000
    done = 0
    while done < n_perm:
        m = min(chunk, n_perm - done)
        signs = rng.choice([-1.0, 1.0], size=(m, nb))
        perm_vals = np.abs((signs @ b_sum_diff) / tot_n)
        ge += int(np.sum(perm_vals >= obs_abs - 1e-15))
        done += m
    p_block = float((ge + 1) / (n_perm + 1))

    return {
        "n_days": n,
        "n_blocks": nb,
        "mean_sun": mean_s,
        "mean_dark": mean_d,
        "abs_diff": abs_diff,
        "abs_ci_lo": float(abs_lo),
        "abs_ci_hi": float(abs_hi),
        "rel_pct": rel_pct,
        "rel_ci_lo": float(rel_lo),
        "rel_ci_hi": float(rel_hi),
        "p_block": p_block,
    }


def mh_odds_ratio(
    day_tables: Sequence[Tuple[str, int, int, int, int, int]],
    seed: int = SEED + 1,
    n_boot: int = N_BOOT,
) -> dict:
    """Mantel-Haenszel OR matching T-2918 (4-day block Student-t CI) + 7-day block bootstrap CI.

    Each tuple: (site, day_int, a, b, c, d) where
      a = heard in exposed, b = not heard in exposed
      c = heard in unexposed, d = not heard in unexposed
    """
    informative = []
    tot_a = tot_b = tot_c = tot_d = 0
    for site, day_int, a, b, c, d in day_tables:
        n = a + b + c + d
        if n <= 0:
            continue
        ai = a * d / n
        bi = b * c / n
        tot_a += a
        tot_b += b
        tot_c += c
        tot_d += d
        if ai + bi > 0:
            informative.append((site, day_int, ai, bi))

    sum_a = sum(x[2] for x in informative)
    sum_b = sum(x[3] for x in informative)
    if not informative or sum_a <= 0 or sum_b <= 0:
        return {
            "n_informative_days": len(informative),
            "n_blocks_4d": 0,
            "n_blocks_7d": 0,
            "or_mh": None,
            "ci4_lo": None,
            "ci4_hi": None,
            "p4_two_sided": None,
            "ci7_lo": None,
            "ci7_hi": None,
            "totals": {"a": tot_a, "b": tot_b, "c": tot_c, "d": tot_d},
        }

    or_mh = sum_a / sum_b

    # 4-day block Student-t CI (exact T-2918 formula)
    b4: Dict[Tuple[str, int], List[float]] = defaultdict(lambda: [0.0, 0.0])
    for site, day_int, ai, bi in informative:
        b4[(site, day_int // 4)][0] += ai
        b4[(site, day_int // 4)][1] += bi
    a4 = np.array([v[0] for v in b4.values() if v[0] + v[1] > 0], dtype=np.float64)
    b4_arr = np.array([v[1] for v in b4.values() if v[0] + v[1] > 0], dtype=np.float64)
    k4 = len(a4)
    if k4 >= 2:
        u = a4 / a4.sum() - b4_arr / b4_arr.sum()
        se_log = float(math.sqrt(float(np.sum(u * u)) * k4 / (k4 - 1)))
        w = a4 + b4_arr
        df = float((w.sum() ** 2) / np.sum(w * w) - 1.0)
        df = max(df, 1.0)
        t_crit = float(stats.t.ppf(0.975, df))
        log_or = math.log(or_mh)
        ci4_lo = math.exp(log_or - t_crit * se_log)
        ci4_hi = math.exp(log_or + t_crit * se_log)
        t_stat = abs(log_or) / se_log if se_log > 0 else float("inf")
        p4 = float(2.0 * stats.t.sf(t_stat, df))
    else:
        ci4_lo = ci4_hi = p4 = df = se_log = None

    # 7-day block bootstrap CI
    b7: Dict[Tuple[str, int], List[float]] = defaultdict(lambda: [0.0, 0.0])
    for site, day_int, ai, bi in informative:
        b7[(site, day_int // 7)][0] += ai
        b7[(site, day_int // 7)][1] += bi
    a7 = np.array([v[0] for v in b7.values() if v[0] + v[1] > 0], dtype=np.float64)
    b7_arr = np.array([v[1] for v in b7.values() if v[0] + v[1] > 0], dtype=np.float64)
    k7 = len(a7)
    if k7 >= 2:
        rng = np.random.default_rng(seed)
        idx = rng.integers(0, k7, size=(n_boot, k7))
        sa = a7[idx].sum(axis=1)
        sb = b7_arr[idx].sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            bors = np.where((sa > 0) & (sb > 0), sa / sb, np.nan)
        bors = bors[np.isfinite(bors)]
        ci7_lo, ci7_hi = (float(x) for x in np.percentile(bors, [2.5, 97.5])) if len(bors) else (None, None)
    else:
        ci7_lo = ci7_hi = None

    return {
        "n_informative_days": len(informative),
        "n_blocks_4d": k4,
        "n_blocks_7d": k7,
        "sum_A": float(sum_a),
        "sum_B": float(sum_b),
        "or_mh": float(or_mh),
        "se_log_or_4d": se_log if k4 >= 2 else None,
        "df_4d": df if k4 >= 2 else None,
        "ci4_lo": ci4_lo,
        "ci4_hi": ci4_hi,
        "p4_two_sided": p4,
        "ci7_lo": ci7_lo,
        "ci7_hi": ci7_hi,
        "totals": {"a": tot_a, "b": tot_b, "c": tot_c, "d": tot_d},
    }


def build_daily_records(
    rows: Sequence[dict],
    alt_thresh: float = 0.0,
    min_each: int = 4,
    metric: str = "y",
    drop_dups: bool = True,
    full_effort: bool = False,
) -> Tuple[List[dict], List[Tuple[str, int, int, int, int, int]], List[Tuple[str, int, int, int, int, int]]]:
    """Group filtered rows by (site, day_int) and build P1 daily records + OR tables."""
    grouped: Dict[Tuple[str, int], List[dict]] = defaultdict(list)
    for r in rows:
        if drop_dups and r["is_dup"]:
            continue
        if full_effort:
            if not (r["effort_bin"] == 12 and r["effort_sec"] == 3600):
                continue
        else:
            if not (r["effort_bin"] > 0 and r["effort_sec"] >= 1800):
                continue
        grouped[(r["site"], r["day_int"])].append(r)

    daily_recs: List[dict] = []
    or_sun_tables: List[Tuple[str, int, int, int, int, int]] = []
    or_noon_tables: List[Tuple[str, int, int, int, int, int]] = []

    for (site, day_int), grp in sorted(grouped.items()):
        sun_vals = []
        dark_vals = []
        a_s = b_s = c_s = d_s = 0
        a_n = b_n = c_n = d_n = 0
        for r in grp:
            is_sun = r["alt_deg"] > alt_thresh
            val = r[metric]
            if math.isfinite(val):
                if is_sun:
                    sun_vals.append(val)
                else:
                    dark_vals.append(val)
            if is_sun:
                if r["h"] == 1:
                    a_s += 1
                else:
                    b_s += 1
            else:
                if r["h"] == 1:
                    c_s += 1
                else:
                    d_s += 1
            if r["noon_half"]:
                if r["h"] == 1:
                    a_n += 1
                else:
                    b_n += 1
            else:
                if r["h"] == 1:
                    c_n += 1
                else:
                    d_n += 1

        # Qualifying mixed-light day check on standard binary presence counts
        n_sun_all = a_s + b_s
        n_dark_all = c_s + d_s
        if n_sun_all >= min_each and n_dark_all >= min_each:
            or_sun_tables.append((site, day_int, a_s, b_s, c_s, d_s))
            if sun_vals and dark_vals:
                ms = sum(sun_vals) / len(sun_vals)
                md = sum(dark_vals) / len(dark_vals)
                d_obj = dt.datetime.fromtimestamp(day_int * 86400.0, tz=UTC)
                yr = d_obj.year
                mo = d_obj.month
                q = "DJF" if mo in (12, 1, 2) else "MAM" if mo in (3, 4, 5) else "JJA" if mo in (6, 7, 8) else "SON"
                daily_recs.append(
                    {
                        "site": site,
                        "day_int": day_int,
                        "date": d_obj.strftime("%Y-%m-%d"),
                        "year": yr,
                        "month": mo,
                        "quarter": q,
                        "n_sun": len(sun_vals),
                        "n_dark": len(dark_vals),
                        "mean_sun": ms,
                        "mean_dark": md,
                        "diff": ms - md,
                        "a_s": a_s,
                        "b_s": b_s,
                        "c_s": c_s,
                        "d_s": d_s,
                    }
                )
        # Noon vs midnight half table uses all days recorded in both halves
        if (a_n + b_n) > 0 and (c_n + d_n) > 0:
            or_noon_tables.append((site, day_int, a_n, b_n, c_n, d_n))

    return daily_recs, or_sun_tables, or_noon_tables


def build_discordant_records(rows: Sequence[dict], alt_thresh: float = 0.0) -> Tuple[List[dict], List[dict]]:
    """P2: within fixed 12-hour solar clock halves, compare sunlit vs dark hours."""
    grouped: Dict[Tuple[str, int], List[dict]] = defaultdict(list)
    for r in rows:
        if r["is_dup"]:
            continue
        if not (r["effort_bin"] > 0 and r["effort_sec"] >= 1800):
            continue
        grouped[(r["site"], r["day_int"])].append(r)

    summer_mid_recs: List[dict] = []
    winter_noon_recs: List[dict] = []
    for (site, day_int), grp in sorted(grouped.items()):
        # Midnight half (TST not in [6, 18))
        sm_sun = [r["y"] for r in grp if (not r["noon_half"]) and r["alt_deg"] > alt_thresh]
        sm_dark = [r["y"] for r in grp if (not r["noon_half"]) and r["alt_deg"] <= alt_thresh]
        if sm_sun and sm_dark:
            summer_mid_recs.append(
                {
                    "site": site,
                    "day_int": day_int,
                    "regime": "summer_midnight_half",
                    "mean_sun": sum(sm_sun) / len(sm_sun),
                    "mean_dark": sum(sm_dark) / len(sm_dark),
                }
            )
        # Noon half (TST in [6, 18))
        wn_sun = [r["y"] for r in grp if r["noon_half"] and r["alt_deg"] > alt_thresh]
        wn_dark = [r["y"] for r in grp if r["noon_half"] and r["alt_deg"] <= alt_thresh]
        if wn_sun and wn_dark:
            winter_noon_recs.append(
                {
                    "site": site,
                    "day_int": day_int,
                    "regime": "winter_noon_half",
                    "mean_sun": sum(wn_sun) / len(wn_sun),
                    "mean_dark": sum(wn_dark) / len(wn_dark),
                }
            )
    return summer_mid_recs, winter_noon_recs


def build_profiles(rows: Sequence[dict]) -> dict:
    """P4: 24-h TST profiles (Summer May-Jul vs Winter Nov-Jan) and sunrise/sunset aligned profiles."""
    filt = [r for r in rows if (not r["is_dup"]) and r["effort_bin"] > 0 and r["effort_sec"] >= 1800]

    # 24-hour TST profiles
    tst_out = {}
    for label, months in (("summer_MJJ", {5, 6, 7}), ("winter_NDJ", {11, 12, 1}), ("all_months", set(range(1, 13)))):
        bins_y: List[List[float]] = [[] for _ in range(24)]
        bins_h: List[List[int]] = [[] for _ in range(24)]
        bins_alt: List[List[float]] = [[] for _ in range(24)]
        for r in filt:
            if r["month"] not in months:
                continue
            hr = int(math.floor(r["tst_hr"])) % 24
            bins_y[hr].append(r["y"])
            bins_h[hr].append(r["h"])
            bins_alt[hr].append(r["alt_deg"])
        tst_out[label] = [
            {
                "hour": hr,
                "n": len(bins_y[hr]),
                "mean_y": (sum(bins_y[hr]) / len(bins_y[hr])) if bins_y[hr] else None,
                "mean_h": (sum(bins_h[hr]) / len(bins_h[hr])) if bins_h[hr] else None,
                "mean_alt": (sum(bins_alt[hr]) / len(bins_alt[hr])) if bins_alt[hr] else None,
            }
            for hr in range(24)
        ]

    # Sunrise / sunset aligned profiles using linear interpolation of consecutive hourly midpoints
    by_site: Dict[str, List[dict]] = defaultdict(list)
    for r in filt:
        by_site[r["site"]].append(r)

    sr_bins_y: Dict[int, List[float]] = defaultdict(list)
    sr_bins_h: Dict[int, List[int]] = defaultdict(list)
    ss_bins_y: Dict[int, List[float]] = defaultdict(list)
    ss_bins_h: Dict[int, List[int]] = defaultdict(list)
    n_sr = 0
    n_ss = 0
    # Midnight UTC sanity check (consecutive 1-hour transitions)
    utc_mid_dy: List[float] = []
    utc_mid_dc: List[float] = []
    utc_oth_dy: List[float] = []
    utc_oth_dc: List[float] = []

    for site, srows in sorted(by_site.items()):
        srows.sort(key=lambda r: r["t_mid_unix"])
        times = np.array([r["t_mid_unix"] for r in srows], dtype=np.float64)
        ys = [r["y"] for r in srows]
        hs = [r["h"] for r in srows]

        for i in range(1, len(srows)):
            dt_sec = srows[i]["t_mid_unix"] - srows[i - 1]["t_mid_unix"]
            if abs(dt_sec - 3600.0) > 1.0:
                continue
            dy = srows[i]["y"] - srows[i - 1]["y"]
            dc = srows[i]["count_click"] - srows[i - 1]["count_click"]
            if srows[i - 1]["t_start"].hour == 23 and srows[i]["t_start"].hour == 0:
                utc_mid_dy.append(dy)
                utc_mid_dc.append(dc)
            else:
                utc_oth_dy.append(dy)
                utc_oth_dc.append(dc)

            a0 = srows[i - 1]["alt_deg"]
            a1 = srows[i]["alt_deg"]
            if a0 <= 0.0 < a1:
                frac = (0.0 - a0) / (a1 - a0)
                t_cross = srows[i - 1]["t_mid_unix"] + frac * 3600.0
                n_sr += 1
                lo = int(np.searchsorted(times, t_cross - 4.0 * 3600.0, side="left"))
                hi = int(np.searchsorted(times, t_cross + 5.0 * 3600.0, side="left"))
                for j in range(lo, hi):
                    b = int(math.floor((times[j] - t_cross) / 3600.0))
                    if -4 <= b <= 4:
                        sr_bins_y[b].append(ys[j])
                        sr_bins_h[b].append(hs[j])
            elif a0 > 0.0 >= a1:
                frac = (0.0 - a0) / (a1 - a0)
                t_cross = srows[i - 1]["t_mid_unix"] + frac * 3600.0
                n_ss += 1
                lo = int(np.searchsorted(times, t_cross - 4.0 * 3600.0, side="left"))
                hi = int(np.searchsorted(times, t_cross + 5.0 * 3600.0, side="left"))
                for j in range(lo, hi):
                    b = int(math.floor((times[j] - t_cross) / 3600.0))
                    if -4 <= b <= 4:
                        ss_bins_y[b].append(ys[j])
                        ss_bins_h[b].append(hs[j])

    def fmt_bins(by_y, by_h):
        return [
            {
                "rel_hour": b,
                "n": len(by_y[b]),
                "mean_y": (sum(by_y[b]) / len(by_y[b])) if by_y[b] else None,
                "mean_h": (sum(by_h[b]) / len(by_h[b])) if by_h[b] else None,
            }
            for b in range(-4, 5)
        ]

    sr_prof = fmt_bins(sr_bins_y, sr_bins_h)
    ss_prof = fmt_bins(ss_bins_y, ss_bins_h)

    def pre_event_contrast(prof):
        m = {x["rel_hour"]: x["mean_y"] for x in prof}
        if any(m[b] is None for b in (-4, -3, -2, -1, 0, 1)):
            return None
        pre = 0.5 * (m[-2] + m[-1])
        before = 0.5 * (m[-4] + m[-3])
        after = 0.5 * (m[0] + m[1])
        mid = 0.5 * (before + after)
        return {
            "before_m4_m2": before,
            "pre_m2_0": pre,
            "after_0_p2": after,
            "vs_mid_pct": (100.0 * (pre - mid) / mid) if mid > 0 else None,
            "vs_before_pct": (100.0 * (pre - before) / before) if before > 0 else None,
        }

    return {
        "tst_24h": tst_out,
        "sunrise": {"n_transitions": n_sr, "bins": sr_prof, "pre_sunrise_contrast": pre_event_contrast(sr_prof)},
        "sunset": {"n_transitions": n_ss, "bins": ss_prof, "pre_sunset_contrast": pre_event_contrast(ss_prof)},
        "midnight_utc_check": {
            "n_midnight_transitions": len(utc_mid_dy),
            "mean_dy_midnight": float(np.mean(utc_mid_dy)) if utc_mid_dy else None,
            "mean_abs_dy_midnight": float(np.mean(np.abs(utc_mid_dy))) if utc_mid_dy else None,
            "mean_dc_midnight": float(np.mean(utc_mid_dc)) if utc_mid_dc else None,
            "n_other_transitions": len(utc_oth_dy),
            "mean_dy_other": float(np.mean(utc_oth_dy)) if utc_oth_dy else None,
            "mean_abs_dy_other": float(np.mean(np.abs(utc_oth_dy))) if utc_oth_dy else None,
            "mean_dc_other": float(np.mean(utc_oth_dc)) if utc_oth_dc else None,
        },
    }


def determine_verdict(p1: dict, or_sun: dict, or_noon: dict, per_site: dict, no_cb: dict, loyo: dict) -> str:
    rel = p1.get("rel_pct")
    lo = p1.get("rel_ci_lo")
    hi = p1.get("rel_ci_hi")
    pb = p1.get("p_block")
    if rel is None or lo is None or hi is None or pb is None:
        return "INCONCLUSIVE"

    # Strict FAIL: 95% CI lies strictly inside (-10%, +10%)
    if lo > -EFFECT_BAR and hi < EFFECT_BAR:
        return "FAIL"

    def check_dir(sign: int) -> bool:
        if sign * rel < EFFECT_BAR:
            return False
        if not ((lo > 0) if sign > 0 else (hi < 0)):
            return False
        if pb >= 0.01:
            return False
        # Site robustness: same sign without CB OR >= 4/5 sites with >= 30 days
        no_cb_ok = (no_cb.get("rel_pct") is not None) and (sign * no_cb["rel_pct"] > 0)
        elig_sites = [v for v in per_site.values() if v.get("n_days", 0) >= 30 and v.get("rel_pct") is not None]
        n_agree = sum(1 for v in elig_sites if sign * v["rel_pct"] > 0)
        sites_ok = no_cb_ok or (len(elig_sites) >= 4 and n_agree >= 4)
        if not sites_ok:
            return False
        # LOYO: every year drop preserves sign
        for v in loyo.values():
            if v.get("rel_pct") is None or sign * v["rel_pct"] <= 0:
                return False
        # T-2918-matched OR_MH: both sun-up/down and noon/midnight match sign with both 4d and 7d CIs excluding 1
        for o in (or_sun, or_noon):
            ov = o.get("or_mh")
            if ov is None or o.get("ci4_lo") is None or o.get("ci7_lo") is None:
                return False
            if sign > 0:
                if not (ov > 1.0 and o["ci4_lo"] > 1.0 and o["ci7_lo"] > 1.0):
                    return False
            else:
                if not (ov < 1.0 and o["ci4_hi"] < 1.0 and o["ci7_hi"] < 1.0):
                    return False
        return True

    if check_dir(+1):
        return "SUPPORTED_DIURNAL"
    if check_dir(-1):
        return "SUPPORTED_NOCTURNAL"
    return "INCONCLUSIVE"


def score_all(rows: Sequence[dict], qc: dict, sha_map: Dict[str, str] | None = None) -> Tuple[dict, dict, List[dict]]:
    daily, or_sun_t, or_noon_t = build_daily_records(rows, alt_thresh=0.0, min_each=4, metric="y", drop_dups=True, full_effort=False)
    p1 = block_contrast_stats(daily, seed=SEED)
    or_sun = mh_odds_ratio(or_sun_t, seed=SEED + 1)
    or_noon = mh_odds_ratio(or_noon_t, seed=SEED + 2)

    # P2 discordant-hour solar test
    sm_recs, wn_recs = build_discordant_records(rows, alt_thresh=0.0)
    p2 = {
        "summer_midnight_half": block_contrast_stats(sm_recs, seed=SEED + 10),
        "winter_noon_half": block_contrast_stats(wn_recs, seed=SEED + 11),
        "combined_discordant": block_contrast_stats(sm_recs + wn_recs, seed=SEED + 12),
    }

    # P3 per-site, equal-site mean, without CB, LOYO
    per_site = {}
    for s in sorted(SITES):
        sd = [r for r in daily if r["site"] == s]
        st = [t for t in or_sun_t if t[0] == s]
        nt = [t for t in or_noon_t if t[0] == s]
        res = block_contrast_stats(sd, seed=SEED + 20 + list(sorted(SITES)).index(s))
        res["or_sun"] = mh_odds_ratio(st, seed=SEED + 30 + list(sorted(SITES)).index(s))
        res["or_noon"] = mh_odds_ratio(nt, seed=SEED + 40 + list(sorted(SITES)).index(s))
        per_site[s] = res

    elig_eq = [v["rel_pct"] for v in per_site.values() if v.get("n_days", 0) >= 30 and v.get("rel_pct") is not None]
    equal_site_rel_pct = float(np.mean(elig_eq)) if elig_eq else None

    no_cb_daily = [r for r in daily if r["site"] != "CB"]
    no_cb = block_contrast_stats(no_cb_daily, seed=SEED + 50)
    no_cb["or_sun"] = mh_odds_ratio([t for t in or_sun_t if t[0] != "CB"], seed=SEED + 51)
    no_cb["or_noon"] = mh_odds_ratio([t for t in or_noon_t if t[0] != "CB"], seed=SEED + 52)

    years = sorted({r["year"] for r in daily})
    loyo = {}
    for i, yr in enumerate(years):
        sub = [r for r in daily if r["year"] != yr]
        loyo[str(yr)] = block_contrast_stats(sub, seed=SEED + 60 + i)

    # P4 profiles + sensitivities
    profiles = build_profiles(rows)

    sens = {}
    for name, kw in [
        ("refraction_m0p833", dict(alt_thresh=-0.833, metric="y", drop_dups=True, full_effort=False)),
        ("civil_twilight_m6", dict(alt_thresh=-6.0, metric="y", drop_dups=True, full_effort=False)),
        ("full_effort_12_3600", dict(alt_thresh=0.0, metric="y", drop_dups=True, full_effort=True)),
        ("keep_duplicate_hours", dict(alt_thresh=0.0, metric="y", drop_dups=False, full_effort=False)),
        ("clicks_per_hour", dict(alt_thresh=0.0, metric="c_hr", drop_dups=True, full_effort=False)),
        ("clicks_per_active_bin", dict(alt_thresh=0.0, metric="c_bin", drop_dups=True, full_effort=False)),
    ]:
        sd, os_t, _ = build_daily_records(rows, min_each=4, **kw)
        s_res = block_contrast_stats(sd, seed=SEED + 100 + len(sens))
        if name in ("refraction_m0p833", "civil_twilight_m6", "full_effort_12_3600", "keep_duplicate_hours"):
            s_res["or_sun"] = mh_odds_ratio(os_t, seed=SEED + 120 + len(sens))
        sens[name] = s_res

    # Quarters
    quarters = {}
    for i, q in enumerate(("DJF", "MAM", "JJA", "SON")):
        qd = [r for r in daily if r["quarter"] == q]
        quarters[q] = block_contrast_stats(qd, seed=SEED + 140 + i)
    sens["quarters"] = quarters

    # Active-days-only descriptive count (zero-click days drop out arithmetically)
    active_days = [r for r in daily if (r["mean_sun"] + r["mean_dark"]) > 0]
    sens["active_days_descriptive_only"] = {
        "note": "Zero-click days drop out arithmetically; count only, not an independent check.",
        **block_contrast_stats(active_days, seed=SEED + 150),
    }

    verdict = determine_verdict(p1, or_sun, or_noon, per_site, no_cb, loyo)
    summary = {
        "seed": SEED,
        "effect_bar_pct": EFFECT_BAR,
        "verdict": verdict,
        "qc": qc,
        "inputs_sha256": sha_map or {},
        "P1_primary": p1,
        "P1_or_sun_vs_dark": or_sun,
        "P1_or_noon_vs_midnight": or_noon,
        "P2_discordant_solar": p2,
        "P3_per_site": per_site,
        "P3_equal_site_rel_pct": equal_site_rel_pct,
        "P3_without_CB": no_cb,
        "P3_loyo": loyo,
        "P4_sunrise_summary": {
            "n_transitions": profiles["sunrise"]["n_transitions"],
            "pre_sunrise_contrast": profiles["sunrise"]["pre_sunrise_contrast"],
        },
        "P4_sunset_summary": {
            "n_transitions": profiles["sunset"]["n_transitions"],
            "pre_sunset_contrast": profiles["sunset"]["pre_sunset_contrast"],
        },
        "P4_midnight_utc_check": profiles["midnight_utc_check"],
        "sensitivities": sens,
    }
    return summary, profiles, daily


def _make_synthetic_rows(mode: str) -> List[dict]:
    """Generate 2 full years across 5 sites for self-testing."""
    rng = np.random.default_rng(12345)
    start = dt.datetime(2016, 1, 1, 0, 0, tzinfo=UTC)
    rows = []
    for site in sorted(SITES):
        lat, lon, _ = SITES[site]
        for h_idx in range(365 * 2 * 24):
            t_start = start + dt.timedelta(hours=h_idx)
            t_mid_unix = t_start.timestamp() + 1800.0
            alt_deg, tst_hr = noaa_solar(t_mid_unix, lat, lon)
            noon_half = 6.0 <= tst_hr < 18.0
            day_int, yr, mo, q = solar_day_info(t_mid_unix, lon)

            base_p = 0.25
            if mode == "null":
                p = base_p
            elif mode == "diurnal_25":
                p = base_p * (1.135 if alt_deg > 0.0 else 0.88)
            elif mode == "nocturnal_30":
                p = base_p * (0.83 if alt_deg > 0.0 else 1.13)
            elif mode == "fixed_clock_25":
                p = base_p * (1.135 if noon_half else 0.88)
            else:
                raise ValueError(mode)

            # Day-level drift to exercise blocking
            p = max(0.01, min(0.95, p + 0.08 * math.sin(day_int / 19.0)))
            cb = int(rng.binomial(12, p))
            cc = cb * 20
            rows.append(
                {
                    "site": site,
                    "t_start": t_start,
                    "t_mid_unix": t_mid_unix,
                    "count_bin": cb,
                    "count_click": cc,
                    "effort_bin": 12,
                    "effort_sec": 3600,
                    "is_dup": False,
                    "alt_deg": alt_deg,
                    "tst_hr": tst_hr,
                    "noon_half": noon_half,
                    "day_int": day_int,
                    "year": yr,
                    "month": mo,
                    "quarter": q,
                    "y": cb / 12.0,
                    "h": 1 if cb > 0 else 0,
                    "c_hr": float(cc),
                    "c_bin": (cc / cb) if cb > 0 else math.nan,
                }
            )
    return rows


def run_self_test() -> None:
    print("Running 4-scenario synthetic self-test...")
    qc_dummy = {"raw_rows": 0, "duplicate_site_tbin_keys": 0, "duplicate_rows_dropped": 0}

    s_null, _, _ = score_all(_make_synthetic_rows("null"), qc_dummy)
    assert s_null["verdict"] == "FAIL", f"Expected FAIL on null, got {s_null['verdict']} ({s_null['P1_primary']})"
    print(f"  [PASS] null: rel_pct={s_null['P1_primary']['rel_pct']:+.2f}%, CI=[{s_null['P1_primary']['rel_ci_lo']:+.2f}, {s_null['P1_primary']['rel_ci_hi']:+.2f}], verdict={s_null['verdict']}")

    s_diu, _, _ = score_all(_make_synthetic_rows("diurnal_25"), qc_dummy)
    assert s_diu["verdict"] == "SUPPORTED_DIURNAL", f"Expected SUPPORTED_DIURNAL, got {s_diu['verdict']} ({s_diu['P1_primary']})"
    assert s_diu["P2_discordant_solar"]["combined_discordant"]["rel_pct"] > 10.0
    print(f"  [PASS] diurnal_25: P1={s_diu['P1_primary']['rel_pct']:+.2f}%, P2_disc={s_diu['P2_discordant_solar']['combined_discordant']['rel_pct']:+.2f}%, OR_sun={s_diu['P1_or_sun_vs_dark']['or_mh']:.3f}, verdict={s_diu['verdict']}")

    s_noc, _, _ = score_all(_make_synthetic_rows("nocturnal_30"), qc_dummy)
    assert s_noc["verdict"] == "SUPPORTED_NOCTURNAL", f"Expected SUPPORTED_NOCTURNAL, got {s_noc['verdict']} ({s_noc['P1_primary']})"
    assert s_noc["P2_discordant_solar"]["combined_discordant"]["rel_pct"] < -10.0
    print(f"  [PASS] nocturnal_30: P1={s_noc['P1_primary']['rel_pct']:+.2f}%, P2_disc={s_noc['P2_discordant_solar']['combined_discordant']['rel_pct']:+.2f}%, OR_sun={s_noc['P1_or_sun_vs_dark']['or_mh']:.3f}, verdict={s_noc['verdict']}")

    s_clk, _, _ = score_all(_make_synthetic_rows("fixed_clock_25"), qc_dummy)
    assert abs(s_clk["P2_discordant_solar"]["combined_discordant"]["rel_pct"]) < 6.0, (
        f"Fixed clock should give ~0 on P2 discordant solar test, got {s_clk['P2_discordant_solar']['combined_discordant']}"
    )
    print(f"  [PASS] fixed_clock_25: P1={s_clk['P1_primary']['rel_pct']:+.2f}%, P2_disc={s_clk['P2_discordant_solar']['combined_discordant']['rel_pct']:+.2f}% (near 0!), OR_noon={s_clk['P1_or_noon_vs_midnight']['or_mh']:.3f}, verdict={s_clk['verdict']}")
    print("SELF-TEST: ALL 4 PASSED")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=pathlib.Path, default=pathlib.Path("experiments/killer-whale-visits/hourly"))
    ap.add_argument("--sha256", type=pathlib.Path, default=pathlib.Path("experiments/alaska-diel-solar/inputs.sha256"))
    ap.add_argument("--out-json", type=pathlib.Path, default=pathlib.Path("experiments/alaska-diel-solar/summary.json"))
    ap.add_argument("--out-profiles", type=pathlib.Path, default=pathlib.Path("experiments/alaska-diel-solar/profiles.json"))
    ap.add_argument("--out-daily-csv", type=pathlib.Path, default=pathlib.Path("experiments/alaska-diel-solar/daily.csv"))
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return

    sha_map = verify_sha256(args.sha256)
    rows, qc = load_rows(args.data_dir)
    summary, profiles, daily = score_all(rows, qc, sha_map)

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    args.out_profiles.write_text(json.dumps(profiles, indent=2) + "\n", encoding="utf-8")

    with args.out_daily_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["site", "day_int", "date", "year", "month", "quarter", "n_sun", "n_dark", "mean_sun", "mean_dark", "diff", "a_s", "b_s", "c_s", "d_s"],
            lineterminator="\n",
        )
        w.writeheader()
        w.writerows(daily)

    p1 = summary["P1_primary"]
    p2c = summary["P2_discordant_solar"]["combined_discordant"]
    print(f"VERDICT: {summary['verdict']}")
    print(f"P1: n_days={p1['n_days']}, n_blocks={p1['n_blocks']}, mean_sun={p1['mean_sun']:.5f}, mean_dark={p1['mean_dark']:.5f}, rel_pct={p1['rel_pct']:+.2f}% [{p1['rel_ci_lo']:+.2f}, {p1['rel_ci_hi']:+.2f}], p_block={p1['p_block']:.5f}")
    print(f"OR_sun: {summary['P1_or_sun_vs_dark']['or_mh']:.4f} (4d t-CI [{summary['P1_or_sun_vs_dark']['ci4_lo']:.4f}, {summary['P1_or_sun_vs_dark']['ci4_hi']:.4f}])")
    print(f"OR_noon: {summary['P1_or_noon_vs_midnight']['or_mh']:.4f} (4d t-CI [{summary['P1_or_noon_vs_midnight']['ci4_lo']:.4f}, {summary['P1_or_noon_vs_midnight']['ci4_hi']:.4f}])")
    print(f"P2 combined discordant: n_days={p2c['n_days']}, rel_pct={p2c['rel_pct']:+.2f}% [{p2c['rel_ci_lo']:+.2f}, {p2c['rel_ci_hi']:+.2f}], p_block={p2c['p_block']:.5f}")


if __name__ == "__main__":
    main()
