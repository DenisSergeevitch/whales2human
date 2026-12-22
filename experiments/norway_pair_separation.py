"""Physical separation and pair-validity audit across Norwegian sperm whale
paired-tag archives (2005, 2017, and 2019).

Plan: experiments/norway-pair-separation-plan.md.
All primary archives and cruise-report PDFs remain outside the repository; no
raw coordinates or third-party tables are embedded in this script. Example:

    python3 -I experiments/norway_pair_separation.py \
      --s148m "$D/Manuscript_mtab_etab.Rd" \
      --s160w "$D/Supplementary_data.Rdata" \
      --s101t-pdf "$D/TNO-2018-R10958.pdf" \
      --s164f-pdf "$D/3s2019_report.pdf" \
      --s95t-pdf "$D/teloni_et_al_2008a.pdf" \
      --s299r "$D/Supplement_data.csv" \
      --wensveen-pdf "$D/Wensveen_2025.pdf"
"""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import io
import json
import logging
import math
from pathlib import Path
import re
import sys
import tempfile
import warnings

import numpy as np
import pandas as pd
from pypdf import PdfReader
import rdata
from scipy.optimize import minimize
from scipy.special import expit

logging.getLogger("pypdf").setLevel(logging.ERROR)

SHA256 = {
    "s148m": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "s160w": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "s101t": "1a3e36322a4ab6c0104925e7a4bc829a7347bf060e8b95fb05a7310462c50889",
    "s164f": "204ab773f3a29f212563e7c801afc54b4640a433c03f39f147d762a3b3a0ec07",
    "s95t": "2ff54b9186b8a87b1600a0ccba0c48468d2ebc3167c266f7e14f37c262860d5f",
    "s299r": "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d",
    "wensveen": "79b7477fa872103c6572354977cbdf8e1d91480e5de35b80b6b72685c80d3002",
}

NMI_KM = 1.852
EARTH_RADIUS_KM = 6371.0088

PAIRS_2019 = [
    ("sw19_248a", "sw19_248b", "same_whale"),
    ("sw19_250a", "sw19_250b", "same_whale"),
    ("sw19_241a", "sw19_241b", "standard"),
    ("sw19_244a", "sw19_245a", "standard"),
    ("sw19_255b", "sw19_255c", "standard"),
    ("sw19_259a", "sw19_259b", "standard"),
    ("sw19_255b", "sw19_255d", "trio_extra"),
    ("sw19_255c", "sw19_255d", "trio_extra"),
    ("sw19_254a", "sw19_255b", "cross_exp"),
    ("sw19_254a", "sw19_255c", "cross_exp"),
    ("sw19_254a", "sw19_255d", "cross_exp"),
]


def verify_sha256(path: Path, expected: str, label: str) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"{label} SHA-256 mismatch: got {digest}, expected {expected}")
    return digest


def parse_utc(iso: str) -> float:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


def fmt_utc(sec: float) -> str:
    return datetime.fromtimestamp(float(sec), tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def fmt_hm(sec: float) -> str:
    return datetime.fromtimestamp(float(sec), tz=timezone.utc).strftime("%H:%M")


def haversine_km(lat1, lon1, lat2, lon2):
    p1 = np.radians(lat1)
    p2 = np.radians(lat2)
    dp = np.radians(lat2 - lat1)
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2.0) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(a))


def bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def load_rdata(path: Path) -> dict:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rdata.conversion.convert(rdata.parser.parse_file(path))


def parse_s95t_table1(pdf_path: Path) -> dict:
    """Extract 2005 tag-on UTC times directly from S95T (Teloni et al. 2008 Table 1)."""
    reader = PdfReader(pdf_path)
    text = "\n".join((p.extract_text() or "") for p in reader.pages[1:4])
    out = {}
    for m in re.finditer(r"\b(199[abc])\s+July\s+18\s+(\d{2}:\d{2}:\d{2})\b", text):
        out[f"sw05_{m.group(1)}"] = f"2005-07-18T{m.group(2)}Z"
    assert set(out.keys()) == {"sw05_199a", "sw05_199b", "sw05_199c"}, f"S95T parse failed: {out}"
    return out


def parse_s101t_table37(pdf_path: Path) -> dict:
    """Extract 2017 tag-on, tag-off, and recovery metadata directly from S101T Table 3.7."""
    reader = PdfReader(pdf_path)
    full = "\n".join((p.extract_text() or "") for p in reader.pages[29:33])
    out = {}
    pat = re.compile(
        r"(sw17_(?:182a|182b|186a|186b))\s+Sperm whale.*?\s+(yes|no)\s+"
        r"(\d{2}\.\d{2}\.\d{4})\s+(\d{2}:\d{4})\s+(\d{2}\.\d+)\s+(\d{2}\.\d+)\s+"
        r"(\d{2}\.\d{2}\.\d{4})\s+(\d{2}:\d{2}:\d{2})\s+[\d.]+\s+"
        r"(\d{2}\.\d{2}\.\d{4})\s+(\d{2}:\d{2}:\d{2})\s+(\d{2}\.\d+)\s+(\d{2}\.\d+)",
        re.S,
    )
    for m in pat.finditer(full):
        tid, foc, d1, t1, lat1, lon1, d2, t2, d3, t3, lat3, lon3 = m.groups()

        def to_iso(d_str: str, t_str: str) -> str:
            dd, mm, yyyy = d_str.split(".")
            if len(t_str) == 7:  # HH:MMSS compact format in Table 3.7
                t_str = f"{t_str[:2]}:{t_str[3:5]}:{t_str[5:7]}"
            return f"{yyyy}-{mm}-{dd}T{t_str}Z"

        out[tid] = {
            "focal": foc == "yes",
            "tag_on_utc": to_iso(d1, t1),
            "tag_on_lat": float(lat1),
            "tag_on_lon": float(lon1),
            "tag_off_utc": to_iso(d2, t2),
            "rec_utc": to_iso(d3, t3),
            "rec_lat": float(lat3),
            "rec_lon": float(lon3),
        }
    expected = {"sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"}
    assert set(out.keys()) == expected, f"S101T Table 3.7 parse incomplete: {sorted(out.keys())}"
    return out


def parse_s164f_table38(pdf_path: Path) -> dict:
    """Extract 2019 tag-on times and coordinates directly from S164F Table 3.8."""
    reader = PdfReader(pdf_path)
    full = "\n".join((p.extract_text() or "") for p in reader.pages[54:58])
    starts = list(re.finditer(r"(Sw19_\d+[a-z])\b", full))
    out = {}
    for idx, m in enumerate(starts):
        tid = m.group(1).lower()
        chunk = full[m.start(): starts[idx + 1].start() if idx + 1 < len(starts) else len(full)]
        dm_dt = re.search(r"(\d{2}/\d{2}/2019)\s+(\d{2}:\d{2}:\d{2})", chunk)
        coord = re.search(r"(\d{2})˚(\d{2}\.\d+)N\s+(\d{2})˚(\d{2}\.\d+)E?", chunk)
        if dm_dt and coord:
            dd, mm, yyyy = dm_dt.group(1).split("/")
            out[tid] = {
                "tag_on_utc": f"{yyyy}-{mm}-{dd}T{dm_dt.group(2)}Z",
                "lat": int(coord.group(1)) + float(coord.group(2)) / 60.0,
                "lon": int(coord.group(3)) + float(coord.group(4)) / 60.0,
            }
    needed = {t for a, b, _ in PAIRS_2019 for t in (a, b)}
    missing = needed - set(out.keys())
    assert not missing, f"S164F Table 3.8 parse missing: {sorted(missing)}"
    return out


def align_nearest(ta: np.ndarray, tb: np.ndarray, max_sec: float = 30.0):
    """Return index pairs (ia, ib, dt=tb[ib]-ta[ia]) for nearest match within max_sec."""
    idx = np.clip(np.searchsorted(tb, ta), 0, len(tb) - 1)
    idx_l = np.clip(idx - 1, 0, len(tb) - 1)
    choose_l = np.abs(tb[idx_l] - ta) < np.abs(tb[idx] - ta)
    j = np.where(choose_l, idx_l, idx)
    dt = tb[j] - ta
    ok = np.abs(dt) <= max_sec
    return np.flatnonzero(ok), j[ok], dt[ok]


def align_floor_minute(ta: np.ndarray, tb: np.ndarray):
    """Align two 60 s series by UTC floor minute (ta // 60 == tb // 60)."""
    ma = np.floor(ta / 60.0 + 1e-6).astype(np.int64)
    mb = np.floor(tb / 60.0 + 1e-6).astype(np.int64)
    b_map = {int(m): i for i, m in enumerate(mb)}
    ia, ib = [], []
    for i, m in enumerate(ma):
        j = b_map.get(int(m))
        if j is not None:
            ia.append(i)
            ib.append(j)
    return np.array(ia, dtype=int), np.array(ib, dtype=int)


def contiguous_runs(ts: np.ndarray, max_gap_sec: float = 180.0):
    """Summarize sorted Unix timestamps into contiguous runs [(start_HM, end_HM, count)]."""
    if len(ts) == 0:
        return []
    ts = np.sort(ts)
    runs = []
    start = prev = float(ts[0])
    count = 1
    for x in ts[1:]:
        xf = float(x)
        if xf - prev <= max_gap_sec:
            prev = xf
            count += 1
        else:
            runs.append({"start_hm": fmt_hm(start), "end_hm": fmt_hm(prev), "n": int(count)})
            start = prev = xf
            count = 1
    runs.append({"start_hm": fmt_hm(start), "end_hm": fmt_hm(prev), "n": int(count)})
    return runs


def lagged_depth_corr(za: np.ndarray, zb: np.ndarray, max_lag: int = 35, min_n: int = 50):
    """Return (r0, best_lag, best_r, best_pos_lag, best_pos_r) for lag in [-max_lag, max_lag].
    Positive lag means zb shifted later (zb[lag:] vs za[:-lag]), i.e., B follows A by +lag min.
    """
    v0 = np.isfinite(za) & np.isfinite(zb)
    r0 = float(np.corrcoef(za[v0], zb[v0])[0, 1]) if v0.sum() >= min_n else float("nan")
    best_lag, best_r = 0, r0
    best_pos_lag, best_pos_r = 0, r0
    for lag in range(-max_lag, max_lag + 1):
        if lag > 0:
            x, y = za[:-lag], zb[lag:]
        elif lag < 0:
            x, y = za[-lag:], zb[:lag]
        else:
            x, y = za, zb
        v = np.isfinite(x) & np.isfinite(y)
        if int(v.sum()) >= min_n and np.std(x[v]) > 0 and np.std(y[v]) > 0:
            r = float(np.corrcoef(x[v], y[v])[0, 1])
            if np.isnan(best_r) or abs(r) > abs(best_r):
                best_lag, best_r = lag, r
            if np.isnan(best_pos_r) or r > best_pos_r:
                best_pos_lag, best_pos_r = lag, r
    return r0, best_lag, best_r, best_pos_lag, best_pos_r


def audit_2005(m148: pd.DataFrame, s95t_tag_on: dict) -> dict:
    tags = {
        tid: m148[m148["Tag_ID"].astype(str) == tid].sort_values("Start_UTC").reset_index(drop=True)
        for tid in ("sw05_199a", "sw05_199b", "sw05_199c")
    }

    clock_check = {}
    upas_tsince_zero = {}
    for tid, g in tags.items():
        s95_sec = parse_utc(s95t_tag_on[tid])
        origin_sec = float(g["Start_UTC"].iloc[0] - g["sfromtot"].iloc[0])
        first_sec = float(g["Start_UTC"].iloc[0])
        clock_check[tid] = {
            "s95t_tag_on_utc": s95t_tag_on[tid],
            "s148m_origin_minus_s95t_sec": round(origin_sec - s95_sec, 1),
            "s148m_first_row_minus_s95t_sec": round(first_sec - s95_sec, 1),
            "sfromtot_first_sec": round(float(g["sfromtot"].iloc[0]), 1),
        }
        u0 = g[g["UPAS_tsince"] == 0]["Start_UTC"].to_numpy(float)
        upas_tsince_zero[tid] = {
            "n_min": int(len(u0)),
            "s148m_runs": contiguous_runs(u0, max_gap_sec=180.0),
            "s95t_utc_runs": contiguous_runs(u0 + 7200.0, max_gap_sec=180.0),
        }

    # Overlap where all three have UPAS_tsince == 0 simultaneously
    u0_sets = {
        tid: set(np.floor(g[g["UPAS_tsince"] == 0]["Start_UTC"].to_numpy(float) / 60.0 + 1e-6).astype(int))
        for tid, g in tags.items()
    }
    all3_u0 = sorted(u0_sets["sw05_199a"] & u0_sets["sw05_199b"] & u0_sets["sw05_199c"])

    tag_gaps_h = {}
    for a, b in (("sw05_199a", "sw05_199b"), ("sw05_199a", "sw05_199c"), ("sw05_199b", "sw05_199c")):
        tag_gaps_h[f"{a}/{b}"] = round((parse_utc(s95t_tag_on[b]) - parse_utc(s95t_tag_on[a])) / 3600.0, 2)

    pairs_out = []
    for a, b in (("sw05_199a", "sw05_199b"), ("sw05_199a", "sw05_199c"), ("sw05_199b", "sw05_199c")):
        ga, gb = tags[a], tags[b]
        ia, ib, dt = align_nearest(ga["Start_UTC"].to_numpy(float), gb["Start_UTC"].to_numpy(float))
        aa, bb = ga.iloc[ia].reset_index(drop=True), gb.iloc[ib].reset_index(drop=True)
        r0, blag, br, _, _ = lagged_depth_corr(
            aa["depth_first"].to_numpy(float), bb["depth_first"].to_numpy(float)
        )
        both_spl = aa["SPLmax"].notna() & bb["SPLmax"].notna()
        pairs_out.append({
            "pair": f"{a}/{b}",
            "tag_on_gap_h": tag_gaps_h[f"{a}/{b}"],
            "overlap_min": int(len(aa)),
            "dt_sec": round(float(np.median(dt)), 1),
            "depth_r0": round(r0, 4),
            "best_lag_min": int(blag),
            "best_r": round(br, 4),
            "spl_a_n": int(aa["SPLmax"].notna().sum()),
            "spl_b_n": int(bb["SPLmax"].notna().sum()),
            "spl_both_n": int(both_spl.sum()),
            "spl_both_max_a_db": round(float(aa.loc[both_spl, "SPLmax"].max()), 1) if both_spl.any() else None,
            "spl_both_max_b_db": round(float(bb.loc[both_spl, "SPLmax"].max()), 1) if both_spl.any() else None,
        })

    # Post-hoc SPLmax windows in S148M clock frame (+2h = S95T UTC)
    windows = {}
    for wname, t0_iso, t1_iso in [
        ("13:13-15:25_S148M", "2005-07-18T13:13:00Z", "2005-07-18T15:25:00Z"),
        ("18:00-18:35_S148M", "2005-07-18T18:00:00Z", "2005-07-18T18:35:00Z"),
    ]:
        t0, t1 = parse_utc(t0_iso), parse_utc(t1_iso)
        w = {}
        for tid, g in tags.items():
            sub = g[(g["Start_UTC"] >= t0) & (g["Start_UTC"] <= t1)]
            spl = sub["SPLmax"].dropna()
            w[tid] = {
                "n_rows": int(len(sub)),
                "spl_n": int(len(spl)),
                "spl_max": round(float(spl.max()), 1) if len(spl) else None,
                "spl_med": round(float(spl.median()), 1) if len(spl) else None,
            }
        windows[wname] = w

    return {
        "clock_check": clock_check,
        "upas_tsince_zero": upas_tsince_zero,
        "all_three_upas_tsince_zero_overlap": {
            "n_min": int(len(all3_u0)),
            "s148m_start_hm": fmt_hm(all3_u0[0] * 60.0) if all3_u0 else None,
            "s148m_end_hm": fmt_hm(all3_u0[-1] * 60.0) if all3_u0 else None,
            "s95t_start_hm": fmt_hm((all3_u0[0] + 120) * 60.0) if all3_u0 else None,
            "s95t_end_hm": fmt_hm((all3_u0[-1] + 120) * 60.0) if all3_u0 else None,
        },
        "pairs": pairs_out,
        "splmax_windows_s148m_clock": windows,
    }


def audit_2017(m148: pd.DataFrame, s101t_t37: dict) -> dict:
    out = []
    for nf, foc in (("sw17_182a", "sw17_182b"), ("sw17_186a", "sw17_186b")):
        m_nf, m_f = s101t_t37[nf], s101t_t37[foc]
        gn = m148[m148["Tag_ID"].astype(str) == nf].sort_values("Start_UTC").reset_index(drop=True)
        gf = m148[m148["Tag_ID"].astype(str) == foc].sort_values("Start_UTC").reset_index(drop=True)

        tag_on_gap_h = (parse_utc(m_f["tag_on_utc"]) - parse_utc(m_nf["tag_on_utc"])) / 3600.0
        tag_on_km = float(haversine_km(m_nf["tag_on_lat"], m_nf["tag_on_lon"], m_f["tag_on_lat"], m_f["tag_on_lon"]))
        rec_km = float(haversine_km(m_nf["rec_lat"], m_nf["rec_lon"], m_f["rec_lat"], m_f["rec_lon"]))
        rec_time_diff_h = (parse_utc(m_nf["rec_utc"]) - parse_utc(m_f["rec_utc"])) / 3600.0
        nf_move_km = float(haversine_km(m_nf["tag_on_lat"], m_nf["tag_on_lon"], m_nf["rec_lat"], m_nf["rec_lon"]))
        f_move_km = float(haversine_km(m_f["tag_on_lat"], m_f["tag_on_lon"], m_f["rec_lat"], m_f["rec_lon"]))
        nf_brg = bearing_deg(m_nf["tag_on_lat"], m_nf["tag_on_lon"], m_nf["rec_lat"], m_nf["rec_lon"])
        f_brg = bearing_deg(m_f["tag_on_lat"], m_f["tag_on_lon"], m_f["rec_lat"], m_f["rec_lon"])
        nf_drift_h = (parse_utc(m_nf["rec_utc"]) - parse_utc(m_nf["tag_off_utc"])) / 3600.0
        f_drift_h = (parse_utc(m_f["rec_utc"]) - parse_utc(m_f["tag_off_utc"])) / 3600.0

        # Parity between S148M focal Lat/Lon and S101T Table 3.7
        gfp = gf[gf["Lat"].notna() & gf["Lon"].notna()].copy()
        first_parity_km = float(haversine_km(
            gfp["Lat"].iloc[0], gfp["Lon"].iloc[0], m_f["tag_on_lat"], m_f["tag_on_lon"]
        ))
        last_parity_km = float(haversine_km(
            gfp["Lat"].iloc[-1], gfp["Lon"].iloc[-1], m_f["rec_lat"], m_f["rec_lon"]
        ))
        gfp["d_nf_on"] = haversine_km(
            gfp["Lat"].to_numpy(float), gfp["Lon"].to_numpy(float),
            m_nf["tag_on_lat"], m_nf["tag_on_lon"],
        )
        phases = []
        for sess, sg in gfp.groupby("Session", sort=False):
            diffs = np.diff(sg["d_nf_on"].to_numpy(float))
            phases.append({
                "session": str(sess),
                "n": int(len(sg)),
                "start_utc": fmt_utc(sg["Start_UTC"].iloc[0]),
                "end_utc": fmt_utc(sg["Start_UTC"].iloc[-1]),
                "dist_to_nf_tagon_min_km": round(float(sg["d_nf_on"].min()), 2),
                "dist_to_nf_tagon_max_km": round(float(sg["d_nf_on"].max()), 2),
                "dist_to_nf_tagon_end_km": round(float(sg["d_nf_on"].iloc[-1]), 2),
                "n_step_decreases": int(np.sum(diffs < -1e-9)),
            })

        # Kinematic feasibility lower bound for 182a (min constant speed from focal pos to 182a recovery)
        kinematic_bounds = []
        if nf == "sw17_182a":
            t_off_nf = parse_utc(m_nf["tag_off_utc"])
            t_rec_nf = parse_utc(m_nf["rec_utc"])
            for label, t_iso in [
                ("early_baseline_19:00", "2017-07-01T19:00:00Z"),
                ("baseline_end_22:16", "2017-07-01T22:16:00Z"),
                ("mpas_end_01:33", "2017-07-02T01:33:00Z"),
                ("cas_end_04:01", "2017-07-02T04:01:00Z"),
                ("hpas_end_05:54", "2017-07-02T05:54:00Z"),
            ]:
                ts = parse_utc(t_iso)
                row = gfp.iloc[int(np.argmin(np.abs(gfp["Start_UTC"].to_numpy(float) - ts)))]
                d_to_rec = float(haversine_km(row["Lat"], row["Lon"], m_nf["rec_lat"], m_nf["rec_lon"]))
                h_to_off = (t_off_nf - float(row["Start_UTC"])) / 3600.0
                h_to_rec = (t_rec_nf - float(row["Start_UTC"])) / 3600.0
                kinematic_bounds.append({
                    "checkpoint": label,
                    "utc": fmt_hm(float(row["Start_UTC"])),
                    "dist_focal_to_nf_rec_km": round(d_to_rec, 2),
                    "hours_to_nf_tagoff": round(h_to_off, 2),
                    "min_speed_to_tagoff_kmh": round(d_to_rec / h_to_off, 2),
                    "min_speed_to_rec_kmh": round(d_to_rec / h_to_rec, 2),
                })

        # Simultaneous exposure SPLmax / SELmax and ambient indicators (UPAS_tsince, GMOO_tsince)
        ia, ib, dt = align_nearest(gn["Start_UTC"].to_numpy(float), gf["Start_UTC"].to_numpy(float))
        aa, bb = gn.iloc[ia].reset_index(drop=True), gf.iloc[ib].reset_index(drop=True)
        r0, blag, br, _, _ = lagged_depth_corr(
            aa["depth_first"].to_numpy(float), bb["depth_first"].to_numpy(float)
        )
        bathy_nf = float(gn["Bathy_First"].dropna().iloc[0])
        bathy_f = float(gf["Bathy_First"].dropna().iloc[0])

        upas_nf_zero = aa.loc[aa["UPAS_tsince"] == 0, "Start_UTC"].to_numpy(float)
        upas_f_zero = bb.loc[bb["UPAS_tsince"] == 0, "Start_UTC"].to_numpy(float)
        gmoo_nf_zero = aa.loc[aa["GMOO_tsince"] == 0, "Start_UTC"].to_numpy(float)
        gmoo_f_zero = bb.loc[bb["GMOO_tsince"] == 0, "Start_UTC"].to_numpy(float)

        sessions_rl = []
        for sess in ("MPAS", "CAS", "HPAS"):
            sub = (aa["Session"].astype(str) == sess) & (bb["Session"].astype(str) == sess)
            if not sub.any():
                continue
            sa, sb = aa[sub], bb[sub]
            both = sa["SPLmax"].notna() & sb["SPLmax"].notna()
            gap_spl = sb["SPLmax"][both] - sa["SPLmax"][both]
            gap_sel = sb["SELmax"][both] - sa["SELmax"][both]
            first_nf = sa[sa["SPLmax"].notna()]["Start_UTC"].iloc[0]
            first_f = sb[sb["SPLmax"].notna()]["Start_UTC"].iloc[0]
            sessions_rl.append({
                "session": sess,
                "shared_min": int(sub.sum()),
                "both_spl_n": int(both.sum()),
                "onset_diff_sec": round(float(first_f - first_nf), 1),
                "nf_max_spl": round(float(sa["SPLmax"][both].max()), 1),
                "f_max_spl": round(float(sb["SPLmax"][both].max()), 1),
                "spl_gap_med_db": round(float(gap_spl.median()), 1),
                "spl_gap_max_db": round(float(gap_spl.max()), 1),
                "nf_max_sel": round(float(sa["SELmax"][both].max()), 1),
                "f_max_sel": round(float(sb["SELmax"][both].max()), 1),
                "sel_gap_med_db": round(float(gap_sel.median()), 1),
                "sel_gap_max_db": round(float(gap_sel.max()), 1),
            })

        out.append({
            "pair": f"{nf}/{foc}",
            "tag_on_gap_h": round(tag_on_gap_h, 2),
            "tag_on_km": round(tag_on_km, 2),
            "tag_on_nmi": round(tag_on_km / NMI_KM, 1),
            "recovery_km": round(rec_km, 2),
            "recovery_nmi": round(rec_km / NMI_KM, 1),
            "recovery_time_diff_h": round(rec_time_diff_h, 2),
            "nf_move_km": round(nf_move_km, 2),
            "nf_bearing_deg": round(nf_brg, 0),
            "nf_post_detach_drift_h": round(nf_drift_h, 2),
            "f_move_km": round(f_move_km, 2),
            "f_bearing_deg": round(f_brg, 0),
            "f_post_detach_drift_h": round(f_drift_h, 2),
            "s148m_first_parity_km": round(first_parity_km, 2),
            "s148m_last_parity_km": round(last_parity_km, 2),
            "overlap_min": int(len(aa)),
            "dt_sec": round(float(np.median(dt)), 1),
            "bathy_nf_m": round(bathy_nf, 1),
            "bathy_f_m": round(bathy_f, 1),
            "bathy_diff_m": round(abs(bathy_nf - bathy_f), 1),
            "upas_active_zero_nf": int(len(upas_nf_zero)),
            "upas_active_zero_nf_runs": contiguous_runs(upas_nf_zero, max_gap_sec=180.0),
            "upas_active_zero_f": int(len(upas_f_zero)),
            "upas_finite_nf": int(aa["UPAS_tsince"].notna().sum()),
            "upas_finite_f": int(bb["UPAS_tsince"].notna().sum()),
            "gmoo_active_zero_nf": int(len(gmoo_nf_zero)),
            "gmoo_active_zero_nf_runs": contiguous_runs(gmoo_nf_zero, max_gap_sec=180.0),
            "gmoo_active_zero_f": int(len(gmoo_f_zero)),
            "gmoo_active_zero_f_runs": contiguous_runs(gmoo_f_zero, max_gap_sec=180.0),
            "depth_r0": round(r0, 4),
            "best_lag_min": int(blag),
            "best_r": round(br, 4),
            "focal_phase_distances": phases,
            "kinematic_bounds": kinematic_bounds,
            "exposure_rl_gaps": sessions_rl,
        })
    return {"pairs": out}


def audit_2017_s299r(s299r_path: Path, d148: dict, s101t_t37: dict) -> dict:
    """Reproduce and extend @vezmenov's S299R 2017 onset-position reconstruction check.

    Uses S148M recording origins (Start_UTC - sfromtot), S148M etab Baseline window
    intersections, deduplicated positive-duration RC/BUZZ intervals with ExposureType
    == 'BP', and mutual-nearest onset matching (ties earlier, <= 30 s and <= 5 s),
    plus S101T Table 3.7 endpoint parity on both focal (b) and non-focal (a) tags
    and non-BP exposure-phase onset pairs.
    """
    df = pd.read_csv(s299r_path)
    m148 = d148["mtab"]
    etab = d148["etab"]

    origins = {}
    endpoint_parity = {}
    for tid in ("sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"):
        gm = m148[m148["Tag_ID"].astype(str) == tid]
        orig = float(
            pd.to_numeric(gm["Start_UTC"], errors="coerce").iloc[0]
            - pd.to_numeric(gm["sfromtot"], errors="coerce").iloc[0]
        )
        origins[tid] = orig
        gs = df[(df["ind"] == tid) & df["Lat_whale"].notna() & df["Lon_whale"].notna()].sort_values("sfromtot")
        meta = s101t_t37[tid]
        d_first = float(haversine_km(gs["Lat_whale"].iloc[0], gs["Lon_whale"].iloc[0], meta["tag_on_lat"], meta["tag_on_lon"]))
        d_last = float(haversine_km(gs["Lat_whale"].iloc[-1], gs["Lon_whale"].iloc[-1], meta["rec_lat"], meta["rec_lon"]))
        t_first = orig + float(gs["sfromtot"].iloc[0])
        t_last = orig + float(gs["sfromtot"].iloc[-1])
        endpoint_parity[tid] = {
            "n_finite": int(len(gs)),
            "n_total": int((df["ind"] == tid).sum()),
            "first_utc": fmt_utc(t_first),
            "first_after_tagon_h": round((t_first - parse_utc(meta["tag_on_utc"])) / 3600.0, 2),
            "first_dist_to_tagon_km": round(d_first, 2),
            "last_utc": fmt_utc(t_last),
            "last_before_rec_h": round((parse_utc(meta["rec_utc"]) - t_last) / 3600.0, 2),
            "last_dist_to_rec_km": round(d_last, 2),
        }

    def mutual_nearest_stats(ga: pd.DataFrame, gb: pd.DataFrame):
        if len(ga) == 0 or len(gb) == 0:
            return {"n_30s": 0, "n_5s": 0}
        ta, tb = ga["utc"].to_numpy(float), gb["utc"].to_numpy(float)
        # argmin returns first (earliest) index on exact ties
        a2b = [(int(np.argmin(np.abs(tb - t))), float(np.min(np.abs(tb - t)))) for t in ta]
        b2a = [(int(np.argmin(np.abs(ta - t))), float(np.min(np.abs(ta - t)))) for t in tb]
        d30, d5 = [], []
        for i, (j, dt) in enumerate(a2b):
            if dt <= 30.0 and b2a[j][0] == i:
                la, oa = float(ga.loc[i, "Lat_whale"]), float(ga.loc[i, "Lon_whale"])
                lb, ob = float(gb.loc[j, "Lat_whale"]), float(gb.loc[j, "Lon_whale"])
                if np.isfinite(la) and np.isfinite(oa) and np.isfinite(lb) and np.isfinite(ob):
                    dk = float(haversine_km(la, oa, lb, ob))
                    d30.append(dk)
                    if dt <= 5.0:
                        d5.append(dk)
        return {
            "n_30s": int(len(d30)),
            "min_km": round(min(d30), 2) if d30 else None,
            "med_km": round(float(np.median(d30)), 2) if d30 else None,
            "max_km": round(max(d30), 2) if d30 else None,
            "n_5s": int(len(d5)),
            "med_5s_km": round(float(np.median(d5)), 2) if d5 else None,
        }

    pairs_out = []
    for nf, foc in (("sw17_182a", "sw17_182b"), ("sw17_186a", "sw17_186b")):
        eb_a = etab[(etab["Tag_ID"].astype(str) == nf) & (etab["Session"].astype(str) == "Baseline")]
        eb_b = etab[(etab["Tag_ID"].astype(str) == foc) & (etab["Session"].astype(str) == "Baseline")]
        w0 = max(float(eb_a["Start_UTC"].iloc[0]), float(eb_b["Start_UTC"].iloc[0]))
        w1 = min(float(eb_a["End_UTC"].iloc[0]), float(eb_b["End_UTC"].iloc[0]))

        def prep(tid: str, exp_mode: str):
            sub = df[(df["ind"] == tid) & (df["label"].isin(["RC", "BUZZ"])) & (df["duration"] > 0)].copy()
            if exp_mode == "BP":
                sub = sub[sub["ExposureType"] == "BP"]
            else:
                sub = sub[sub["ExposureType"] != "BP"]
            sub["utc"] = origins[tid] + sub["sfromtot"]
            if exp_mode == "BP":
                sub = sub[(sub["utc"] >= w0) & (sub["utc"] <= w1)]
            return sub.drop_duplicates(subset=["sfromtot", "label", "duration"]).sort_values("utc").reset_index(drop=True)

        base_stats = mutual_nearest_stats(prep(nf, "BP"), prep(foc, "BP"))
        exp_stats = mutual_nearest_stats(prep(nf, "nonBP"), prep(foc, "nonBP"))
        entry = {
            "pair": f"{nf}/{foc}",
            "etab_baseline_start_utc": fmt_utc(w0),
            "etab_baseline_end_utc": fmt_utc(w1),
            "baseline_mutual_nearest": base_stats,
            "exposure_mutual_nearest": exp_stats,
        }
        if nf == "sw17_186a":
            g186a = df[(df["ind"] == nf) & df["Lat_whale"].notna() & df["Lon_whale"].notna()].copy()
            g186a["utc"] = origins[nf] + g186a["sfromtot"]
            r0 = g186a.iloc[int(np.argmin(np.abs(g186a["utc"].to_numpy(float) - w0)))]
            entry["nf_at_baseline_start"] = {
                "utc": fmt_utc(float(r0["utc"])),
                "dist_from_nf_tagon_km": round(float(haversine_km(r0["Lat_whale"], r0["Lon_whale"], s101t_t37[nf]["tag_on_lat"], s101t_t37[nf]["tag_on_lon"])), 2),
                "dist_from_f_tagon_km": round(float(haversine_km(r0["Lat_whale"], r0["Lon_whale"], s101t_t37[foc]["tag_on_lat"], s101t_t37[foc]["tag_on_lon"])), 2),
            }
        pairs_out.append(entry)

    return {"endpoint_parity_vs_s101t": endpoint_parity, "pairs": pairs_out}


def exposure_bounds_aligned(aa: pd.DataFrame, bb: pd.DataFrame):
    """Compute aligned-bin SL_hrange_min = 25 - DISTmin session summaries (nearest or floor)."""
    va = aa["SL_hrange_min"].to_numpy(float)
    vb = bb["SL_hrange_min"].to_numpy(float)
    sa = aa["SEL_max_incr"].to_numpy(float)
    sb = bb["SEL_max_incr"].to_numpy(float)
    ta = aa["datetime"].to_numpy(float)
    both = (va > 0) & (vb > 0)
    if not both.any():
        return []
    edges = np.flatnonzero(np.diff(np.r_[False, both, False].astype(int)))
    sessions = []
    for k, (i0, i1) in enumerate(zip(edges[::2], edges[1::2]), 1):
        da = 25.0 - va[i0:i1]
        db = 25.0 - vb[i0:i1]
        gap = np.abs(da - db)
        # Strict decreases excluding index 0 (initial bin has no prior value)
        strict_vals = []
        for idx in range(1, len(da)):
            if da[idx] > db[idx] and db[idx] < db[idx - 1] - 1e-9:
                strict_vals.append(float(da[idx] - db[idx]))
            elif db[idx] > da[idx] and da[idx] < da[idx - 1] - 1e-9:
                strict_vals.append(float(db[idx] - da[idx]))
        rl_a = 60.0 + sa[i0:i1]
        rl_b = 60.0 + sb[i0:i1]
        over80_a = np.flatnonzero(sa[i0:i1] > 20.0)
        over80_b = np.flatnonzero(sb[i0:i1] > 20.0)
        thr_diff = (
            int(over80_b[0] - over80_a[0]) if len(over80_a) and len(over80_b) else None
        )
        sessions.append({
            "session_idx": k,
            "start_utc": fmt_utc(ta[i0]),
            "end_utc": fmt_utc(ta[i1 - 1]),
            "n_min": int(i1 - i0),
            "a_dist_min_km": round(float(da.min()), 2),
            "a_dist_max_km": round(float(da.max()), 2),
            "b_dist_min_km": round(float(db.min()), 2),
            "b_dist_max_km": round(float(db.max()), 2),
            "gap_min_km": round(float(gap.min()), 2),
            "gap_med_km": round(float(np.median(gap)), 2),
            "gap_max_km": round(float(gap.max()), 5),
            "strict_n_excl_first": int(len(strict_vals)),
            "strict_max_km": round(max(strict_vals), 5) if strict_vals else 0.0,
            "a_max_sel_db": round(float(rl_a.max()), 1),
            "b_max_sel_db": round(float(rl_b.max()), 1),
            "peak_sel_gap_db": round(abs(float(rl_a.max()) - float(rl_b.max())), 1),
            "sel_over80_bin_diff": thr_diff,
        })
    return sessions


def exposure_bounds_window_guaranteed(ga: pd.DataFrame, gb: pd.DataFrame, a_name: str, b_name: str):
    """Exact window-inclusion triangle-inequality lower bounds.

    When the nearer tag strictly decreases its running-minimum distance at bin j
    (j >= 1, excluding the initial bin), the closer approach occurred inside bin j.
    Pairing with the first bin k on the farther tag satisfying t_far[k] >= t_near[j]
    (within 90 s) guarantees that the instant s* lies inside the farther tag's
    cumulative-minimum window up to t_far[k]. On both same-whale controls (248a/b
    and 250a/b) this yields 0 positive gaps.
    """
    ta, tb = ga["datetime"].to_numpy(float), gb["datetime"].to_numpy(float)
    va, vb = ga["SL_hrange_min"].to_numpy(float), gb["SL_hrange_min"].to_numpy(float)
    da, db = 25.0 - va, 25.0 - vb
    by_sess = {}
    for near_name, tn, vn, dn, tf, vf, df in [
        (a_name, ta, va, da, tb, vb, db),
        (b_name, tb, vb, db, ta, va, da),
    ]:
        pos = vn > 0
        edges = np.flatnonzero(np.diff(np.r_[False, pos, False].astype(int)))
        for i0, i1 in zip(edges[::2], edges[1::2]):
            for j in range(i0 + 1, i1):
                if dn[j] < dn[j - 1] - 1e-9:
                    k = int(np.searchsorted(tf, tn[j], side="left"))
                    if k < len(tf) and (tf[k] - tn[j]) <= 90.0 and vf[k] > 0 and df[k] > dn[j]:
                        key = (near_name, fmt_utc(tn[i0]))
                        by_sess.setdefault(key, []).append(
                            (float(df[k] - dn[j]), fmt_utc(tn[j]), fmt_utc(tf[k]))
                        )
    out = []
    for (near_name, s_start), items in sorted(by_sess.items(), key=lambda kv: kv[0][1]):
        gaps = [x[0] for x in items]
        best = max(items, key=lambda x: x[0])
        out.append({
            "nearer_tag": near_name,
            "session_start_utc": s_start,
            "n_strict_bins": int(len(items)),
            "lb_min_km": round(min(gaps), 3),
            "lb_max_km": round(best[0], 5),
            "max_near_utc": best[1],
            "max_far_utc": best[2],
        })
    return out


def _cross_day_surrogates(tags: dict, exclude: set) -> dict:
    uniq_tags = [k for k in sorted(tags.keys()) if k not in exclude]
    surrogates = []
    for i in range(len(uniq_tags)):
        for j in range(i + 1, len(uniq_tags)):
            ta_name, tb_name = uniq_tags[i], uniq_tags[j]
            ga, gb = tags[ta_name], tags[tb_name]
            day_a = int(ga["datetime"].iloc[0] // 86400)
            day_b = int(gb["datetime"].iloc[0] // 86400)
            if abs(day_a - day_b) < 2:
                continue
            shift_days = round(
                ((gb["datetime"].iloc[0] + gb["datetime"].iloc[-1])
                 - (ga["datetime"].iloc[0] + ga["datetime"].iloc[-1])) / 2.0 / 86400.0
            )
            ia, ib, _ = align_nearest(ga["datetime"].to_numpy(float) + shift_days * 86400.0, gb["datetime"].to_numpy(float))
            if len(ia) < 240:
                continue
            za = ga["depth_first"].to_numpy(float)[ia]
            zb = gb["depth_first"].to_numpy(float)[ib]
            r0, _, _, bplag, bpr = lagged_depth_corr(za, zb, max_lag=35, min_n=120)
            if np.isfinite(bpr):
                surrogates.append({
                    "pair": f"{ta_name}/{tb_name}",
                    "overlap_min": int(len(ia)),
                    "r0": round(r0, 4),
                    "best_pos_lag": int(bplag),
                    "best_pos_r": round(bpr, 4),
                })
    arr = np.array([s["best_pos_r"] for s in surrogates], float)
    return {
        "n_pairs": int(len(surrogates)),
        "max_pos_r": round(float(arr.max()), 4) if len(arr) else None,
        "q95_pos_r": round(float(np.quantile(arr, 0.95)), 4) if len(arr) else None,
        "med_pos_r": round(float(np.median(arr)), 4) if len(arr) else None,
        "ge_080_count": int(np.sum(arr >= 0.80)) if len(arr) else 0,
        "top_pair": max(surrogates, key=lambda x: x["best_pos_r"]) if surrogates else None,
    }


def audit_2019(d160: dict, s164f_t38: dict) -> dict:
    m = d160["mtab"].copy()
    tags = {str(ind): g.sort_values("datetime").reset_index(drop=True) for ind, g in m.groupby("ind")}

    pos_sl = m[m["SL_hrange_min"] > 0]
    min_sl_row = pos_sl.loc[pos_sl["SL_hrange_min"].idxmin()]
    max_sl_row = pos_sl.loc[pos_sl["SL_hrange_min"].idxmax()]

    pairs_out = []
    for a, b, category in PAIRS_2019:
        ga, gb = tags[a], tags[b]
        ia, ib, dt = align_nearest(ga["datetime"].to_numpy(float), gb["datetime"].to_numpy(float))
        aa, bb = ga.iloc[ia].reset_index(drop=True), gb.iloc[ib].reset_index(drop=True)

        ma, mb = s164f_t38[a], s164f_t38[b]
        tag_on_gap_h = (parse_utc(mb["tag_on_utc"]) - parse_utc(ma["tag_on_utc"])) / 3600.0
        tag_on_km = float(haversine_km(ma["lat"], ma["lon"], mb["lat"], mb["lon"]))

        za = aa["depth_first"].to_numpy(float)
        zb = bb["depth_first"].to_numpy(float)
        r0, blag, br, bplag, bpr = lagged_depth_corr(za, zb)
        med_dgap = float(np.nanmedian(np.abs(za - zb)))

        bz_ok = aa["BUZZ_pres"].notna() & bb["BUZZ_pres"].notna()
        bz_r = (
            float(np.corrcoef(aa["BUZZ_pres"][bz_ok], bb["BUZZ_pres"][bz_ok])[0, 1])
            if int(bz_ok.sum()) >= 30 and aa["BUZZ_pres"][bz_ok].std() > 0 and bb["BUZZ_pres"][bz_ok].std() > 0
            else float("nan")
        )

        sess_nearest = exposure_bounds_aligned(aa, bb)
        fa, fb = align_floor_minute(ga["datetime"].to_numpy(float), gb["datetime"].to_numpy(float))
        sess_floor = exposure_bounds_aligned(ga.iloc[fa].reset_index(drop=True), gb.iloc[fb].reset_index(drop=True))
        sess_guaranteed = exposure_bounds_window_guaranteed(ga, gb, a, b)

        pairs_out.append({
            "pair": f"{a}/{b}",
            "category": category,
            "tag_on_gap_h": round(tag_on_gap_h, 2),
            "tag_on_km": round(tag_on_km, 2),
            "tag_on_nmi": round(tag_on_km / NMI_KM, 1),
            "overlap_min": int(len(aa)),
            "dt_sec": round(float(np.median(dt)), 1),
            "bathy_a_m": round(float(ga["Bathy_First"].dropna().iloc[0]), 1),
            "bathy_b_m": round(float(gb["Bathy_First"].dropna().iloc[0]), 1),
            "bathy_diff_m": round(abs(float(ga["Bathy_First"].dropna().iloc[0]) - float(gb["Bathy_First"].dropna().iloc[0])), 1),
            "depth_r0": round(r0, 4),
            "best_lag_min": int(blag),
            "best_r": round(br, 4),
            "best_pos_lag_min": int(bplag),
            "best_pos_r": round(bpr, 4),
            "med_depth_gap_m": round(med_dgap, 1),
            "buzz_r": round(bz_r, 4) if np.isfinite(bz_r) else None,
            "buzz_na_a_in_overlap": int(aa["BUZZ_pres"].isna().sum()),
            "buzz_na_b_in_overlap": int(bb["BUZZ_pres"].isna().sum()),
            "dw2h_a": int(aa["DW_2h"].sum()),
            "dw2h_b": int(bb["DW_2h"].sum()),
            "dw2h_agree": round(float((aa["DW_2h"] == bb["DW_2h"]).mean()), 3),
            "upas2h_a": int(aa["UPAS_2h"].sum()),
            "upas2h_b": int(bb["UPAS_2h"].sum()),
            "upas2h_agree": round(float((aa["UPAS_2h"] == bb["UPAS_2h"]).mean()), 3),
            "exposure_bounds_guaranteed": sess_guaranteed,
            "exposure_sessions_nearest": sess_nearest,
            "exposure_sessions_floor": sess_floor,
        })

    # Specific 259a/b DW_2h timeline check (auxiliary note; not treated as proof of separation)
    g259a, g259b = tags["sw19_259a"], tags["sw19_259b"]
    ia, ib, _ = align_nearest(g259a["datetime"].to_numpy(float), g259b["datetime"].to_numpy(float))
    a259, b259 = g259a.iloc[ia].reset_index(drop=True), g259b.iloc[ib].reset_index(drop=True)
    only_a = (a259["DW_2h"] == 1) & (b259["DW_2h"] == 0)
    both_dw = (a259["DW_2h"] == 1) & (b259["DW_2h"] == 1)
    dw_259_detail = {
        "overlap_start_utc": fmt_utc(a259["datetime"].iloc[0]),
        "overlap_end_utc": fmt_utc(a259["datetime"].iloc[-1]),
        "only_259a_n": int(only_a.sum()),
        "only_259a_start_utc": fmt_utc(a259["datetime"][only_a].iloc[0]),
        "only_259a_end_utc": fmt_utc(a259["datetime"][only_a].iloc[-1]),
        "both_n": int(both_dw.sum()),
        "both_start_utc": fmt_utc(a259["datetime"][both_dw].iloc[0]),
        "both_end_utc": fmt_utc(a259["datetime"][both_dw].iloc[-1]),
    }

    # First positive SL_hrange_min timestamps on 255b/c for Table 3.4 comparison
    first_pos_255 = {}
    for tid in ("sw19_255b", "sw19_255c"):
        sub = tags[tid][tags[tid]["SL_hrange_min"] > 0]
        first_pos_255[tid] = {
            "first_pos_utc": fmt_utc(sub["datetime"].iloc[0]),
            "first_sel_db": round(60.0 + float(sub["SEL_max_incr"].iloc[0]), 2),
        }

    periods = {}
    for tid in ("sw19_255b", "sw19_255c", "sw19_254a", "sw19_241a", "sw19_241b"):
        z = tags[tid]["depth_first"].to_numpy(float)
        best_p, best_acf = 0, -1.0
        for p in range(40, 81):
            if len(z) > p + 60:
                r = float(np.corrcoef(z[:-p], z[p:])[0, 1])
                if r > best_acf:
                    best_p, best_acf = p, r
        periods[tid] = {"period_min": int(best_p), "acf": round(best_acf, 4)}

    return {
        "sl_hrange_range": {
            "min_pos_value": round(float(min_sl_row["SL_hrange_min"]), 6),
            "min_pos_tag": str(min_sl_row["ind"]),
            "max_distmin_km": round(25.0 - float(min_sl_row["SL_hrange_min"]), 3),
            "max_pos_value": round(float(max_sl_row["SL_hrange_min"]), 6),
            "max_pos_tag": str(max_sl_row["ind"]),
            "min_distmin_km": round(25.0 - float(max_sl_row["SL_hrange_min"]), 3),
        },
        "pairs": pairs_out,
        "dw_259_detail": dw_259_detail,
        "first_pos_sl_255": first_pos_255,
        "dive_periods": periods,
        "cross_day_surrogates_unique_whales": _cross_day_surrogates(
            tags, exclude={"sw19_248a", "sw19_250b", "sw19_253b"}
        ),
        "cross_day_surrogates_all_non_double": _cross_day_surrogates(
            tags, exclude={"sw19_248a", "sw19_250b"}
        ),
    }


# --- Self-contained exact replay of merged T-174 (experiments/gulf_ascent.py) ---

@dataclass
class _T174Tag:
    tag: str
    time: np.ndarray
    source: np.ndarray
    depth: np.ndarray
    buzz: np.ndarray
    exposure: np.ndarray
    ok: np.ndarray
    sl_pos: np.ndarray


@dataclass
class _T174Case:
    a: str
    b: str
    id: int
    x: list
    mark: bool
    y: int
    clean: bool
    b_sl_pos: bool


def _t174_movement(d: np.ndarray) -> list:
    return [d[-1] / 500] + [(d[-1] - d[-1 - k]) / 100 for k in (1, 2, 5)] + [abs(d[-1] - d[-2]) / 100]


def _t174_cases(tags):
    out = []
    minute_ms = 60000
    for b in tags:
        for i, t in enumerate(b.time):
            if i < 5 or i + 4 >= len(b.time):
                continue
            window = slice(i - 5, i + 5)
            if not (b.ok[window].all() and np.isfinite(b.depth[window]).all()
                    and np.isin(b.buzz[i - 5:i], [0, 1]).all()):
                continue
            db = b.depth[i - 5:i + 1]
            if db[-1] < 300 or min(db) < 200:
                continue
            if db[-2] - db[-1] > 40 or db[-3] - db[-1] > 60:
                continue
            for a in tags:
                if a is b:
                    continue
                j = np.searchsorted(a.time, t, side="right") - 1
                if j < 5 or t - a.time[j] >= minute_ms:
                    continue
                past = slice(j - 5, j + 1)
                da, cue = a.depth[past], a.buzz[j - 5:j - 2]
                if not (a.ok[past].all() and np.isfinite(da).all()
                        and min(da) >= 200 and np.isin(cue, [0, 1]).all()):
                    continue
                x = [1, *_t174_movement(db), *_t174_movement(da), abs(db[-1] - da[-1]) / 200,
                     b.buzz[i - 5:i - 2].any(), b.buzz[i - 2:i].any(), b.exposure[i]]
                clean = not (b.exposure[window].any() or a.exposure[past].any())
                out.append(_T174Case(a.tag, b.tag, int(b.source[i]), x, bool(cue.any()),
                                     int(db[-1] - b.depth[i + 4] >= 150), clean, bool(b.sl_pos[i])))
    return out


def _t174_fit(rows):
    x = np.array([c.x for c in rows], dtype=float)
    y = np.array([c.y for c in rows], dtype=float)

    def cost(w):
        s = x @ w
        return (
            float(np.sum(np.logaddexp(0, s) - s * y) + w[1:] @ w[1:] / 2),
            x.T @ (expit(s) - y) + np.r_[0.0, w[1:]],
        )

    res = minimize(cost, np.zeros(x.shape[1]), method="L-BFGS-B", jac=True,
                   options={"ftol": 1e-14, "gtol": 1e-8, "maxiter": 1000})
    assert np.max(np.abs(res.jac)) < 1e-4, res.message
    return res.x


def _t174_score(rows, w, rng):
    recipients = defaultdict(list)
    directions = defaultdict(list)
    for i, c in enumerate(rows):
        recipients[c.b, c.id].append(i)
        directions[c.a, c.b].append(i)
    a = np.array([c.mark for c in rows], dtype=float)
    s = np.array([c.x for c in rows], dtype=float) @ w
    base = expit(s)
    effect = expit(s - 0.4) - base
    b = np.array([key[0] for key in recipients])
    y = np.array([rows[lst[0]].y for lst in recipients.values()])
    index = np.empty(len(rows), dtype=int)
    for j, (_, lst) in enumerate(recipients.items()):
        index[lst] = j
    n = np.bincount(index)

    def pool(v):
        return np.bincount(index, weights=v) / n

    p = pool(base)
    q = p + pool(effect * a)
    values = []
    weight = np.zeros(len(y))
    per_dir = {}
    for name in sorted(set(b)):
        use = b == name
        weight[use] = 1.0 / use.sum()
        u = float(np.mean((y[use] - p[use]) ** 2))
        v = float(np.mean((y[use] - q[use]) ** 2))
        values.append([u, v])
        per_dir[name] = {
            "n": int(use.sum()),
            "pos": int(y[use].sum()),
            "brier0": round(u, 6),
            "brier1": round(v, 6),
            "gain": round(u - v, 6),
        }
    loss = np.mean(values, axis=0)
    weight /= weight.sum()
    rotated = np.empty_like(a)
    shifts = []
    for _ in range(999):
        for lst in directions.values():
            k = int(rng.integers(1, len(lst))) if len(lst) > 1 else 0
            rotated[lst] = np.roll(a[lst], k)
        shifts.append(float(weight @ ((y - p) ** 2 - (y - p - pool(effect * rotated)) ** 2)))
    return loss, shifts, per_dir


def audit_t174_sensitivity(d160: dict) -> dict:
    m = d160["mtab"].copy()
    m["row"] = np.arange(1, len(m) + 1)
    m["exp"] = np.asarray(d160["fitBool_exposures"], bool) & ~np.asarray(d160["fitBool_baseline"], bool)
    m["ok"] = np.asarray(d160["fitBool_baseline"], bool) | np.asarray(d160["fitBool_exposures"], bool)
    minute_ms = 60000

    pair_defs = [("241", ("241a", "241b")), ("244", ("244a", "245a")),
                 ("255", ("255b", "255c")), ("259", ("259a", "259b"))]
    nor = {}
    coverage = {}
    for key, names in pair_defs:
        grp = []
        for nm in names:
            f = m[m["ind"].astype(str) == "sw19_" + nm].sort_values("datetime")
            t = np.rint(f["datetime"].to_numpy(float) * 1000).astype(np.int64)
            assert len(t) and np.all(np.diff(t) == minute_ms)
            d, y = f[["depth_first", "BUZZ_pres"]].to_numpy(dtype=float, na_value=np.nan).T
            sl_pos = f["SL_hrange_min"].to_numpy(float) > 0
            grp.append(_T174Tag(nm, t, f["row"].to_numpy(), d, y, f["exp"].to_numpy(bool), f["ok"].to_numpy(bool), sl_pos))
        cases = _t174_cases(grp)
        nor[key] = cases
        coverage[key] = {
            "n_cases": int(len(cases)),
            "clean_cases": int(sum(c.clean for c in cases)),
            "recipient_sl_pos_cases": int(sum(c.b_sl_pos for c in cases)),
        }

    subsets = [
        ("all_4_pairs", ["241", "244", "255", "259"]),
        ("omit_244", ["241", "255", "259"]),
        ("omit_259", ["241", "244", "255"]),
        ("omit_241", ["244", "255", "259"]),
        ("omit_255", ["241", "244", "259"]),
        ("non_divergent_241_259", ["241", "259"]),
    ]
    results = {"coverage": coverage, "subsets": {}}
    for label, keys in subsets:
        rng = np.random.default_rng(254)
        losses, nulls, per_pair = [], [], {}
        for k in keys:
            w = _t174_fit([r for j in keys if j != k for r in nor[j]])
            loss, shifts, per_dir = _t174_score(nor[k], w, rng)
            losses.append(loss)
            nulls.append(shifts)
            per_pair[k] = {
                "n_cases": int(len(nor[k])),
                "brier0": round(float(loss[0]), 6),
                "brier1": round(float(loss[1]), 6),
                "gain": round(float(loss[0] - loss[1]), 6),
                "recipients": per_dir,
            }
        pooled = np.mean(losses, axis=0)
        gain = float(pooled[0] - pooled[1])
        tail = float((1 + np.sum(np.mean(nulls, axis=0) >= gain - 1e-14)) / 1000.0)
        results["subsets"][label] = {
            "pairs": keys,
            "total_cases": int(sum(len(nor[k]) for k in keys)),
            "brier0": round(float(pooled[0]), 6),
            "brier1": round(float(pooled[1]), 6),
            "mean_gain": round(gain, 6),
            "shift_tail": round(tail, 4),
            "per_pair": per_pair,
        }
    return results


def audit_t179_sensitivity(s148m_path: Path, s160w_path: Path, d160: dict) -> dict:
    """Directly invoke merged experiments/repeated_buzz.py to verify full LOO sensitivity."""
    exp_dir = Path(__file__).resolve().parent
    if str(exp_dir) not in sys.path:
        sys.path.insert(0, str(exp_dir))
    import repeated_buzz as rb  # type: ignore

    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        (tdir / "Manuscript_mtab_etab.Rd").symlink_to(s148m_path.resolve())
        (tdir / "Supplementary_data.Rdata").symlink_to(s160w_path.resolve())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            buf = io.StringIO()
            old_stdout = sys.stdout
            try:
                sys.stdout = buf
                tr_tags = rb.load(tdir, False)
                train = rb.cases(tr_tags, rb.TRAIN)
                x = np.stack(train.X)
                y = train.y.to_numpy()
                models = rb.fit(x[:, :10], y), rb.fit(x, y), rb.fit(x, train.repeat.to_numpy())
                te_tags = rb.load(tdir, True)
                df = rb.cases(te_tags, rb.TEST)
                rb.predict(df, models)
            finally:
                sys.stdout = old_stdout

    # Check SL_hrange_min > 0 coverage on T-179 recipient rows (T-179 tests fitBool_baseline)
    m160 = d160["mtab"]
    test_sl_cov = {}
    for gname in ("19-1", "19-3", "19-8", "19-9"):
        sub = df[df["group"] == gname]
        n_pos = int((m160.loc[sub["row"].to_numpy(), "SL_hrange_min"].to_numpy(float) > 0).sum())
        test_sl_cov[gname] = {"n_cases": int(len(sub)), "recipient_sl_pos_cases": n_pos}

    train_groups = {k: int((train["group"] == k).sum()) for k in sorted(rb.TRAIN.keys())}

    per_group = {}
    for key, g in df.groupby("group"):
        w = rb.weights(g)
        per_group[str(key)] = {
            "n_cases": int(len(g)),
            "context_loss": round(float(w @ g["loss_C"]), 6),
            "full_loss": round(float(w @ g["loss_F"]), 6),
            "gain_c_minus_f": round(float(w @ g["gain"]), 6),
        }

    def summarize(groups):
        sub = df[df["group"].isin(groups)]
        w = rb.weights(sub)
        return {
            "groups": list(groups),
            "n_cases": int(len(sub)),
            "context_loss": round(float(w @ sub["loss_C"]), 6),
            "full_loss": round(float(w @ sub["loss_F"]), 6),
            "gain_c_minus_f": round(float(w @ sub["gain"]), 6),
        }

    n_train_2017 = train_groups.get("17-182", 0) + train_groups.get("17-186", 0)
    return {
        "train_total": int(len(train)),
        "train_groups": train_groups,
        "train_2017_baseline_share": round(n_train_2017 / len(train), 4),
        "test_sl_coverage": test_sl_cov,
        "test_per_group": per_group,
        "subsets": {
            "all_4_pairs": summarize(("19-1", "19-3", "19-8", "19-9")),
            "omit_244": summarize(("19-1", "19-8", "19-9")),
            "omit_259": summarize(("19-1", "19-3", "19-8")),
            "omit_241": summarize(("19-3", "19-8", "19-9")),
            "omit_255": summarize(("19-1", "19-3", "19-9")),
            "non_divergent_241_259": summarize(("19-1", "19-9")),
        },
    }


def _self_verify(res: dict) -> None:
    """Assert key invariants against merged benchmarks and same-whale controls."""
    t174_all = res["t174_sensitivity"]["subsets"]["all_4_pairs"]
    assert t174_all["brier0"] == 0.156799 and t174_all["brier1"] == 0.153353, t174_all
    t179_all = res["t179_sensitivity"]["subsets"]["all_4_pairs"]
    assert t179_all["context_loss"] == 0.372745 and t179_all["full_loss"] == 0.374465, t179_all
    for p in res["audit_2019"]["pairs"]:
        if p["category"] == "same_whale":
            assert p["exposure_bounds_guaranteed"] == [], f"Same-whale control violated: {p['pair']}"


def print_summary(res: dict, details: bool) -> None:
    print("=== SHA-256 VERIFICATION ===")
    for k, v in res["sha256_verified"].items():
        print(f"  {k}: OK ({v[:16]}...)")

    print("\n=== 2005 TRIO (S148M / S95T) ===")
    cc = res["audit_2005"]["clock_check"]
    print(
        f"  S148M clock check: origin minus S95T = {cc['sw05_199a']['s148m_origin_minus_s95t_sec']} s, "
        f"first row minus S95T = {cc['sw05_199a']['s148m_first_row_minus_s95t_sec']} s"
    )
    for tid, info in res["audit_2005"]["upas_tsince_zero"].items():
        r_s148 = ", ".join(f"{r['start_hm']}-{r['end_hm']}({r['n']})" for r in info["s148m_runs"])
        print(f"  {tid} UPAS_tsince==0: n={info['n_min']} S148M=[{r_s148}]")
    ov3 = res["audit_2005"]["all_three_upas_tsince_zero_overlap"]
    print(f"  All 3 UPAS_tsince==0 overlap: {ov3['n_min']} min ({ov3['s148m_start_hm']}-{ov3['s148m_end_hm']} S148M / {ov3['s95t_start_hm']}-{ov3['s95t_end_hm']} S95T UTC)")
    for p in res["audit_2005"]["pairs"]:
        print(
            f"  {p['pair']}: gap=+{p['tag_on_gap_h']:.2f}h, ov={p['overlap_min']}m, "
            f"r0={p['depth_r0']:+.4f}, best={p['best_r']:+.4f}@{p['best_lag_min']:+d}m, "
            f"SPLboth={p['spl_both_n']}"
        )
    for wname, w in res["audit_2005"]["splmax_windows_s148m_clock"].items():
        parts = [f"{k}:{v['spl_n']}/{v['n_rows']}(max={v['spl_max']})" for k, v in w.items()]
        print(f"  SPLmax window {wname}: " + ", ".join(parts))

    print("\n=== 2017 PAIRS (S148M / S101T) ===")
    for p in res["audit_2017"]["pairs"]:
        print(
            f"  {p['pair']}: tag_on=+{p['tag_on_gap_h']:.2f}h / {p['tag_on_km']:.2f} km ({p['tag_on_nmi']:.1f} nmi), "
            f"rec={p['recovery_km']:.2f} km ({p['recovery_nmi']:.1f} nmi, rec_dt={p['recovery_time_diff_h']:+.2f}h), "
            f"bathy_diff={p['bathy_diff_m']:.0f} m, UPAS==0={p['upas_active_zero_nf']} vs {p['upas_active_zero_f']} "
            f"(finite {p['upas_finite_nf']} vs {p['upas_finite_f']}), "
            f"GMOO==0={p['gmoo_active_zero_nf']} vs {p['gmoo_active_zero_f']}"
        )
        for s in p["exposure_rl_gaps"]:
            print(
                f"    {s['session']}: n={s['both_spl_n']}, onset_dt={s['onset_diff_sec']:+.1f}s, "
                f"SPL={s['nf_max_spl']} vs {s['f_max_spl']} dB (med {s['spl_gap_med_db']:+.1f}, max {s['spl_gap_max_db']:+.1f}), "
                f"SEL max gap={s['sel_gap_max_db']:+.1f} dB"
            )
        if details:
            for ph in p["focal_phase_distances"]:
                print(
                    f"    phase {ph['session']:8s} ({ph['start_utc'][11:16]}-{ph['end_utc'][11:16]}): "
                    f"{ph['dist_to_nf_tagon_min_km']:.2f}-{ph['dist_to_nf_tagon_max_km']:.2f} km "
                    f"(dec={ph['n_step_decreases']})"
                )
            for kb in p["kinematic_bounds"]:
                print(
                    f"    kinematic {kb['checkpoint']} ({kb['utc']}): d_to_rec={kb['dist_focal_to_nf_rec_km']:.2f} km, "
                    f"min_speed={kb['min_speed_to_tagoff_kmh']:.2f} km/h (to tagoff) / {kb['min_speed_to_rec_kmh']:.2f} km/h (to rec)"
                )

    if "audit_2017_s299r" in res:
        print("\n=== 2017 S299R RECONSTRUCTED ONSET-POSITION CHECK ===")
        for tid, ep in res["audit_2017_s299r"]["endpoint_parity_vs_s101t"].items():
            print(
                f"  parity {tid}: first={ep['first_dist_to_tagon_km']:.2f} km (+{ep['first_after_tagon_h']:.2f}h after tag-on), "
                f"last={ep['last_dist_to_rec_km']:.2f} km (-{ep['last_before_rec_h']:.2f}h before rec)"
            )
        for p in res["audit_2017_s299r"]["pairs"]:
            b = p["baseline_mutual_nearest"]
            e = p["exposure_mutual_nearest"]
            print(
                f"  {p['pair']} Baseline: n={b['n_30s']} ({b['min_km']:.2f} / {b['med_km']:.2f} / {b['max_km']:.2f} km; "
                f"<=5s n={b['n_5s']}, med={b['med_5s_km']:.2f} km); "
                f"non-BP: n={e['n_30s']} ({e['min_km']:.2f} / {e['med_km']:.2f} / {e['max_km']:.2f} km)"
            )

    print("\n=== 2019 PAIRS (S160W / S164F) ===")
    for p in res["audit_2019"]["pairs"]:
        g_lbs = "/".join(f"{s['lb_max_km']:.2f}" for s in p["exposure_bounds_guaranteed"]) or "none"
        n_lbs = "/".join(f"{s['gap_max_km']:.2f}" for s in p["exposure_sessions_nearest"]) or "none"
        f_lbs = "/".join(f"{s['gap_max_km']:.2f}" for s in p["exposure_sessions_floor"]) or "none"
        print(
            f"  [{p['category']:10s}] {p['pair']}: gap={p['tag_on_gap_h']:+.2f}h, "
            f"d_on={p['tag_on_km']:.2f} km ({p['tag_on_nmi']:.1f} nmi), ov={p['overlap_min']}m, "
            f"r0={p['depth_r0']:+.4f}, best+={p['best_pos_r']:+.4f}@{p['best_pos_lag_min']:+d}m, "
            f"SL_LB(guar/near/flr)={g_lbs} / {n_lbs} / {f_lbs}"
        )
    su = res["audit_2019"]["cross_day_surrogates_unique_whales"]
    sa = res["audit_2019"]["cross_day_surrogates_all_non_double"]
    print(
        f"  Cross-day surrogates (unique whales, n={su['n_pairs']}): "
        f">=0.80: {su['ge_080_count']}, q95={su['q95_pos_r']:+.4f}, max={su['max_pos_r']:+.4f}"
    )
    print(
        f"  Cross-day surrogates (all non-double, n={sa['n_pairs']}): "
        f">=0.80: {sa['ge_080_count']}, q95={sa['q95_pos_r']:+.4f}, max={sa['max_pos_r']:+.4f}"
    )

    print("\n=== MERGED T-174 (gulf_ascent.py) FULL LOO SENSITIVITY ===")
    c174 = res["t174_sensitivity"]["coverage"]["244"]
    print(
        f"  244a/245a coverage: {c174['n_cases']} cases, {c174['clean_cases']} clean, "
        f"{c174['recipient_sl_pos_cases']}/{c174['n_cases']} with recipient SL_hrange_min > 0"
    )
    for k, v in res["t174_sensitivity"]["subsets"].items():
        print(
            f"  {k:22s}: n={v['total_cases']:3d}, brier {v['brier0']:.6f}->{v['brier1']:.6f}, "
            f"gain={v['mean_gain']:+.6f}, shift_tail={v['shift_tail']:.4f}"
        )

    print("\n=== MERGED T-179 (repeated_buzz.py) FULL LOO SENSITIVITY ===")
    t179 = res["t179_sensitivity"]
    print(
        f"  Train: {t179['train_groups']} (2017 baseline share = {t179['train_2017_baseline_share']*100:.1f}%); "
        f"244a/245a test SL>0 = {t179['test_sl_coverage']['19-3']['recipient_sl_pos_cases']}/{t179['test_sl_coverage']['19-3']['n_cases']}"
    )
    for k, v in t179["subsets"].items():
        print(
            f"  {k:22s}: n={v['n_cases']:3d}, C={v['context_loss']:.6f}, F={v['full_loss']:.6f}, "
            f"gain(C-F)={v['gain_c_minus_f']:+.6f}"
        )


def main():
    ap = argparse.ArgumentParser(description="Audit physical separation across Norwegian sperm whale paired tags (2005-2019).")
    ap.add_argument("--s148m", type=Path, required=True, help="Path to S148M Manuscript_mtab_etab.Rd")
    ap.add_argument("--s160w", type=Path, required=True, help="Path to S160W Supplementary_data.Rdata")
    ap.add_argument("--s101t-pdf", type=Path, required=True, help="Path to S101T TNO-2018-R10958.pdf")
    ap.add_argument("--s164f-pdf", type=Path, required=True, help="Path to S164F 3s2019_report.pdf")
    ap.add_argument("--s95t-pdf", type=Path, required=True, help="Path to S95T teloni_et_al_2008a.pdf")
    ap.add_argument("--s299r", type=Path, default=None, help="Optional path to S299R Supplement_data.csv for 2017 reconstructed onset positions")
    ap.add_argument("--wensveen-pdf", type=Path, default=None, help="Optional path to Wensveen et al. 2025 PDF for SHA-256 verification")
    ap.add_argument("--json", type=Path, default=None, help="Write strict JSON results to this path")
    ap.add_argument("--details", action="store_true", help="Print phase-by-phase and kinematic breakdowns")
    args = ap.parse_args()

    sha_ok = {
        "s148m": verify_sha256(args.s148m, SHA256["s148m"], "S148M"),
        "s160w": verify_sha256(args.s160w, SHA256["s160w"], "S160W"),
        "s101t": verify_sha256(args.s101t_pdf, SHA256["s101t"], "S101T"),
        "s164f": verify_sha256(args.s164f_pdf, SHA256["s164f"], "S164F"),
        "s95t": verify_sha256(args.s95t_pdf, SHA256["s95t"], "S95T"),
    }
    if args.s299r is not None:
        sha_ok["s299r"] = verify_sha256(args.s299r, SHA256["s299r"], "S299R")
    if args.wensveen_pdf is not None:
        sha_ok["wensveen"] = verify_sha256(args.wensveen_pdf, SHA256["wensveen"], "Wensveen_2025")

    s95t_tag_on = parse_s95t_table1(args.s95t_pdf)
    s101t_t37 = parse_s101t_table37(args.s101t_pdf)
    s164f_t38 = parse_s164f_table38(args.s164f_pdf)

    d148 = load_rdata(args.s148m)
    m148 = d148["mtab"].copy()
    for col in ("Start_UTC", "sfromtot", "depth_first", "SPLmax", "SELmax", "Lat", "Lon", "Bathy_First", "UPAS_tsince", "GMOO_tsince"):
        if col in m148.columns:
            m148[col] = pd.to_numeric(m148[col], errors="coerce")

    d160 = load_rdata(args.s160w)

    res = {
        "sha256_verified": sha_ok,
        "audit_2005": audit_2005(m148, s95t_tag_on),
        "audit_2017": audit_2017(m148, s101t_t37),
        "audit_2019": audit_2019(d160, s164f_t38),
        "t174_sensitivity": audit_t174_sensitivity(d160),
        "t179_sensitivity": audit_t179_sensitivity(args.s148m, args.s160w, d160),
    }
    if args.s299r is not None:
        res["audit_2017_s299r"] = audit_2017_s299r(args.s299r, d148, s101t_t37)

    _self_verify(res)
    print_summary(res, args.details)

    if args.json is not None:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(res, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
