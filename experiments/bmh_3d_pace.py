#!/usr/bin/env python3
"""BMH-7 3D TDOA Localization & 35-Date Blind Stage-4 Pace-Coupling Pipeline.

Frozen pre-registered primary scorer for experiments/bmh-3d-pace-plan.md.
Uses WhaleSonic S09 Bottom Hydrophones (7ch, 200 kHz, 4.1 km x 246 m aperture)
with piecewise-linear SoundTrap clock-residual correction from
bottom_hydrophones.yaml.

Modes:
  --test                  Run self-contained synthetic unit tests (no data needed).
  --calibrate             Reproduce 3-site GPS speaker ground truth (2023-12-28),
                          11-sensor cross-array buoy check (2023-12-24), and dev checks.
  --stream-clean          Stream reserved FLACs from ETH Zurich, verify SHA-256
                          against experiments/bmh-3d-pace.sha256, cache click times,
                          immediately delete each 300 MB FLAC, and score the blind set.
  --score-cache           Deterministic replay and full scoring from cached click .npz files.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import itertools
import json
import math
import os
import queue
import sys
import threading
import time
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import soundfile as sf
import yaml
from scipy.ndimage import uniform_filter, uniform_filter1d
from scipy.signal import butter, find_peaks, sosfilt

# ---------------------------------------------------------------------------
# Frozen constants & schedule (matching experiments/bmh-3d-pace-plan.md)
# ---------------------------------------------------------------------------
HIDS = ["A1", "A2", "A3", "C", "B1", "B2", "B3"]
C_DEFAULT = 1471.0
C_SPEAKER_NOMINAL = 1469.1
ETHZ_FLAC_BASE = (
    "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/"
    "BottomHydrophones/flac/"
)

DEV_CAL_FILES = [
    "2023-12-19--22-00-00.flac",
    "2023-12-24--23-10-00.flac",
    "2023-12-28--17-10-00.flac",
    "2023-12-28--17-40-00.flac",
    "2023-12-28--18-00-00.flac",
]

COHORT_A_DATES = {
    "2023-11-30", "2023-12-01", "2023-12-03", "2023-12-07", "2023-12-10",
    "2023-12-11", "2023-12-14", "2023-12-15", "2023-12-18", "2023-12-22",
    "2023-12-29", "2024-01-01", "2024-01-02", "2024-01-04", "2024-01-05",
    "2024-01-08", "2024-01-11",
}

PRIOR_PR_DATES = {
    "2023-12-01", "2023-12-07", "2023-12-15", "2023-12-16", "2023-12-17",
    "2023-12-18", "2023-12-19", "2023-12-20", "2023-12-21", "2023-12-22",
    "2023-12-24", "2023-12-28", "2023-12-29", "2024-01-01", "2024-01-04",
    "2024-01-11",
}

# Published GPS speaker ground-truth emissions from 2023-12-28--17-08-10--01-16-10.hdf5
SPEAKER_GT_CASES = [
    {
        "site": "C",
        "flac": "2023-12-28--17-10-00.flac",
        "utc_iso": "2023-12-28T17:15:27",
        "seek_s": 324,
        "dur_s": 30,
        "ref_ch": 3,  # C
        "true_xyz": [5898.5018, -1395.4993, -4.9182],
        "x0": [5800.0, -1400.0, -50.0],
        "min_cc": 0.05,
        "exclude_ch": [],
    },
    {
        "site": "A",
        "flac": "2023-12-28--17-40-00.flac",
        "utc_iso": "2023-12-28T17:40:02",
        "seek_s": 0,
        "dur_s": 30,
        "ref_ch": 0,  # A1
        "true_xyz": [3951.43, -2106.03, -5.11],
        "x0": [4000.0, -2100.0, -30.0],
        "min_cc": 0.05,
        "exclude_ch": [],
    },
    {
        "site": "B",
        "flac": "2023-12-28--18-00-00.flac",
        "utc_iso": "2023-12-28T18:05:02",
        "seek_s": 300,
        "dur_s": 30,
        "ref_ch": 4,  # B1
        "true_xyz": [7594.44, -426.23, -5.30],
        "x0": [7550.0, -450.0, -30.0],
        "min_cc": 0.05,
        "exclude_ch": [3],  # C dominated by +25 ms multipath reflection at Site B
    },
]

# ---------------------------------------------------------------------------
# Manifest & SHA-256 utilities
# ---------------------------------------------------------------------------
def load_manifest(manifest_path: Path) -> Dict[str, str]:
    hashes: Dict[str, str] = {}
    with manifest_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) == 2:
                hashes[parts[1]] = parts[0].lower()
    return hashes


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().lower()


def reserved_flacs_from_manifest(manifest: Dict[str, str]) -> List[str]:
    dev_set = set(DEV_CAL_FILES)
    return sorted(
        k for k in manifest.keys() if k.endswith(".flac") and k not in dev_set
    )


def flac_midpoint_utc(filename: str) -> str:
    # Format: YYYY-MM-DD--HH-MM-SS.flac -> midpoint is +5 minutes
    stem = Path(filename).stem
    t0 = dt.datetime.strptime(stem, "%Y-%m-%d--%H-%M-%S")
    t_mid = t0 + dt.timedelta(minutes=5)
    return t_mid.strftime("%Y-%m-%dT%H:%M:%S")


# ---------------------------------------------------------------------------
# Geometry & SoundTrap piecewise-linear clock-residual correction
# ---------------------------------------------------------------------------
def parse_iso_utc(s: str) -> float:
    return dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()


def load_bmh_geometry(meta_dir: Path, manifest: Optional[Dict[str, str]] = None) -> Tuple[dict, np.ndarray]:
    yp = meta_dir / "bottom_hydrophones.yaml"
    cp = meta_dir / "channels.yaml"
    if manifest is not None:
        for name, p in [("bottom_hydrophones.yaml", yp), ("channels.yaml", cp)]:
            if name in manifest and p.exists():
                actual = sha256_file(p)
                if actual != manifest[name]:
                    raise ValueError(f"SHA-256 mismatch for {name}: got {actual}, expected {manifest[name]}")
    with yp.open("r", encoding="utf-8") as f:
        meta = yaml.safe_load(f)
    pos = np.array(
        [[meta["hydrophones"][h]["position"][k] for k in ("x_m", "y_m", "z_m")] for h in HIDS],
        dtype=np.float64,
    )
    return meta, pos


def get_clock_corrs(meta: dict, utc_iso: str) -> np.ndarray:
    ts = parse_iso_utc(utc_iso)
    corrs = np.zeros(7, dtype=np.float64)
    for i, h in enumerate(HIDS):
        tm = meta["hydrophones"][h]["time_mapping"]
        ref_ts = parse_iso_utc(tm["reference_time"])
        c2, c1, c0 = tm["polynomial_coefficients"]
        u_ts = np.array([parse_iso_utc(s) for s in tm["measurement_utc_times"]], dtype=np.float64)
        s_ts = np.array([parse_iso_utc(s) for s in tm["measurement_sampling_times"]], dtype=np.float64)
        ds = s_ts - ref_ts
        res_u = u_ts - (ref_ts + c2 * ds * ds + c1 * ds + c0)
        corrs[i] = float(np.interp(ts, u_ts, res_u))
    return corrs


# ---------------------------------------------------------------------------
# Fast 7-channel 200 kHz -> 50 kHz click detector
# ---------------------------------------------------------------------------
def detect_clicks_7ch(flac_path: Path) -> List[np.ndarray]:
    sos = butter(4, [2000.0, 18000.0], btype="bandpass", fs=50000.0, output="sos").astype(np.float32)
    zi = np.zeros((sos.shape[0], 2, 7), dtype=np.float32)
    chunk_frames = 2_000_000  # 10 s at 200 kHz
    peaks_all: List[List[np.ndarray]] = [[] for _ in range(7)]

    with sf.SoundFile(str(flac_path)) as f:
        if f.samplerate != 200000 or f.channels != 7:
            raise ValueError(f"Unexpected FLAC format {flac_path.name}: sr={f.samplerate}, ch={f.channels}")
        frame_offset = 0
        while True:
            x = f.read(chunk_frames, dtype="float32")
            if len(x) == 0:
                break
            n4 = (len(x) // 4) * 4
            if n4 < 400:
                break
            b50 = x[:n4].reshape(-1, 4, 7).mean(axis=1)
            y, zi = sosfilt(sos, b50, axis=0, zi=zi)
            env50 = uniform_filter1d(y * y, size=100, axis=0)
            n5 = (len(env50) // 5) * 5
            env10 = env50[:n5:5]
            t_off = frame_offset / 200000.0

            for ci in range(7):
                e10 = env10[:, ci]
                med = float(np.median(e10))
                mad = float(np.median(np.abs(e10 - med)))
                thr = max(med + 8.0 * max(mad, 1e-12), 1e-9)
                pks, _ = find_peaks(e10, height=thr, distance=300)
                if len(pks) > 0:
                    e50_c = env50[:, ci]
                    n_e50 = len(e50_c)
                    refined = np.empty(len(pks), dtype=np.float64)
                    for j, pk in enumerate(pks):
                        c50 = int(pk) * 5
                        lo = max(0, c50 - 5)
                        hi = min(n_e50, c50 + 6)
                        best_k = lo + int(np.argmax(e50_c[lo:hi]))
                        refined[j] = t_off + best_k / 50000.0
                    peaks_all[ci].append(refined)
            frame_offset += len(x)

    out: List[np.ndarray] = []
    for ci in range(7):
        if peaks_all[ci]:
            arr = np.sort(np.concatenate(peaks_all[ci]))
            # Enforce global 30 ms refractory across chunk boundaries
            keep = [arr[0]]
            for v in arr[1:]:
                if v - keep[-1] >= 0.030:
                    keep.append(v)
            out.append(np.array(keep, dtype=np.float64))
        else:
            out.append(np.zeros(0, dtype=np.float64))
    return out


def save_clicks_npz(npz_path: Path, clicks: List[np.ndarray], flac_sha: str) -> None:
    npz_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {f"t{i}": clicks[i] for i in range(7)}
    payload["flac_sha256"] = np.array(flac_sha)
    np.savez_compressed(str(npz_path), **payload)


def load_clicks_npz(npz_path: Path) -> Tuple[List[np.ndarray], str]:
    d = np.load(str(npz_path), allow_pickle=False)
    clicks = [np.asarray(d[f"t{i}"], dtype=np.float64) for i in range(7)]
    sha = str(d["flac_sha256"]) if "flac_sha256" in d else ""
    return clicks, sha


# ---------------------------------------------------------------------------
# 3D TDOA Solver (coarse grid + damped Gauss-Newton)
# ---------------------------------------------------------------------------
class TDOASolver3D:
    def __init__(self, pos: np.ndarray, c_sound: float = C_DEFAULT):
        self.pos = np.asarray(pos, dtype=np.float64)
        self.c = float(c_sound)
        self.dist_mat = np.linalg.norm(self.pos[:, None, :] - self.pos[None, :, :], axis=2)
        self.max_lag = self.dist_mat / self.c + 0.012

        gx = np.linspace(-3000.0, 15000.0, 31)
        gy = np.linspace(-10000.0, 12000.0, 37)
        X, Y = np.meshgrid(gx, gy, indexing="ij")
        self.grid = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, -150.0)])
        self.d_grid = np.linalg.norm(self.grid[:, None, :] - self.pos[None, :, :], axis=2)

    def solve_gn(
        self,
        indices: Sequence[int],
        times: Sequence[float],
        x0: np.ndarray,
        z_hi: float = -5.0,
        max_iter: int = 25,
    ) -> Tuple[np.ndarray, float, float]:
        P = self.pos[list(indices)]
        t_obs = np.asarray(times, dtype=np.float64)
        dt_obs = t_obs[1:] - t_obs[0]
        xyz = np.asarray(x0, dtype=np.float64).copy()
        lo = np.array([-6000.0, -14000.0, -450.0], dtype=np.float64)
        hi = np.array([18000.0, 16000.0, z_hi], dtype=np.float64)
        lam = 1e-5
        for _ in range(max_iter):
            diff = xyz[None, :] - P
            d = np.linalg.norm(diff, axis=1) + 1e-9
            r = (d[1:] - d[0]) / self.c - dt_obs
            u = diff / d[:, None]
            J = (u[1:] - u[0:1]) / self.c
            H = J.T @ J
            g = J.T @ r
            try:
                step = np.linalg.solve(H + lam * (np.diag(np.diag(H)) + 1e-12 * np.eye(3)), -g)
            except np.linalg.LinAlgError:
                break
            xyz_n = np.clip(xyz + step, lo, hi)
            dn = np.linalg.norm(xyz_n[None, :] - P, axis=1) + 1e-9
            rn = (dn[1:] - dn[0]) / self.c - dt_obs
            if float(np.dot(rn, rn)) < float(np.dot(r, r)):
                xyz = xyz_n
                lam = max(lam * 0.3, 1e-10)
                if float(np.linalg.norm(step)) < 0.05:
                    break
            else:
                lam = min(lam * 5.0, 1e2)
        d = np.linalg.norm(xyz[None, :] - P, axis=1)
        r = (d[1:] - d[0]) / self.c - dt_obs
        return xyz, float(np.sqrt(np.mean(r * r)) * 1000.0), float(np.max(np.abs(r)) * 1000.0)

    def solve_global(self, indices: Sequence[int], times: Sequence[float]) -> Tuple[np.ndarray, float, float]:
        idx_l = list(indices)
        dt_obs = np.asarray(times, dtype=np.float64) - float(times[0])
        dt_g = (self.d_grid[:, idx_l] - self.d_grid[:, idx_l[0] : idx_l[0] + 1]) / self.c
        err = np.mean((dt_g - dt_obs[None, :]) ** 2, axis=1)
        x0 = self.grid[int(np.argmin(err))]
        return self.solve_gn(idx_l, times, x0)


# ---------------------------------------------------------------------------
# Frozen BMH-7 v5.2 Multi-Whale 3D Tracker
# ---------------------------------------------------------------------------
def extract_local_bearing_tracks(
    t_arrs: Sequence[np.ndarray], ch_ids: Tuple[int, int, int], max_lag: np.ndarray
) -> List[dict]:
    c0, c1, c2 = ch_ids
    t0, t1, t2 = t_arrs[c0], t_arrs[c1], t_arrs[c2]
    l01, l02, l12 = float(max_lag[c0, c1]), float(max_lag[c0, c2]), float(max_lag[c1, c2])
    nodes = []
    for w in range(0, 571, 15):
        lo0, hi0 = int(np.searchsorted(t0, w)), int(np.searchsorted(t0, w + 30))
        tw0 = t0[lo0:hi0]
        if len(tw0) < 9:
            continue
        pts = []
        for x in tw0:
            a1, b1 = int(np.searchsorted(t1, x - l01)), int(np.searchsorted(t1, x + l01))
            a2, b2 = int(np.searchsorted(t2, x - l02)), int(np.searchsorted(t2, x + l02))
            for k1 in range(a1, b1):
                for k2 in range(a2, b2):
                    if abs(t2[k2] - t1[k1]) <= l12:
                        pts.append((float(x), float(t1[k1] - x), float(t2[k2] - x)))
        if len(pts) < 9:
            continue
        pts_a = np.array(pts, dtype=np.float64)
        bins1 = np.arange(-l01, l01 + 0.006, 0.006)
        bins2 = np.arange(-l02, l02 + 0.006, 0.006)
        H, e1, e2 = np.histogram2d(pts_a[:, 1], pts_a[:, 2], bins=[bins1, bins2])
        Hs = uniform_filter(H, size=3, mode="constant") * 9.0
        flat = np.argsort(Hs.ravel())[::-1]
        win_modes = []
        for fi in flat[:100]:
            if Hs.ravel()[fi] < 8.5:
                break
            i1, i2 = np.unravel_index(fi, Hs.shape)
            m1 = 0.5 * (e1[i1] + e1[i1 + 1])
            m2 = 0.5 * (e2[i2] + e2[i2 + 1])
            if any(max(abs(m1 - wm[0]), abs(m2 - wm[1])) < 0.018 for wm in win_modes):
                continue
            sel = (np.abs(pts_a[:, 1] - m1) <= 0.008) & (np.abs(pts_a[:, 2] - m2) <= 0.008)
            ts_sel = np.unique(pts_a[sel, 0])
            if len(ts_sel) < 8:
                continue
            rm1 = float(np.median(pts_a[sel, 1]))
            rm2 = float(np.median(pts_a[sel, 2]))
            win_modes.append((rm1, rm2, len(ts_sel)))
            nodes.append((w + 15.0, rm1, rm2, len(ts_sel)))
            if len(win_modes) >= 6:
                break

    nodes.sort(key=lambda r: r[0])
    b_tracks: List[List[Tuple[float, float, float, int]]] = []
    for nd in nodes:
        tw, m1, m2, cnt = nd
        best_i, best_e = None, 1e9
        for i, tr in enumerate(b_tracks):
            dt_w = tw - tr[-1][0]
            if dt_w < 10.0 or dt_w > 45.0:
                continue
            e = max(abs(m1 - tr[-1][1]), abs(m2 - tr[-1][2])) * 1000.0
            if e <= 10.0 + 0.5 * dt_w and e < best_e:
                best_e = e
                best_i = i
        if best_i is not None:
            b_tracks[best_i].append(nd)
        else:
            b_tracks.append([nd])

    results = []
    for tr in b_tracks:
        if len(tr) < 2:
            continue
        tws = np.array([n[0] for n in tr], dtype=np.float64)
        m1s = np.array([n[1] for n in tr], dtype=np.float64)
        m2s = np.array([n[2] for n in tr], dtype=np.float64)
        t_lo, t_hi = max(0.0, float(tws[0]) - 18.0), min(600.0, float(tws[-1]) + 18.0)
        lo0, hi0 = int(np.searchsorted(t0, t_lo)), int(np.searchsorted(t0, t_hi))
        clks = []
        for x in t0[lo0:hi0]:
            em1 = float(np.interp(x, tws, m1s))
            em2 = float(np.interp(x, tws, m2s))
            k1 = int(np.searchsorted(t1, x + em1))
            d1, v1 = 99.0, 0.0
            for kk in (k1 - 1, k1):
                if 0 <= kk < len(t1):
                    dd = abs((t1[kk] - x) - em1)
                    if dd < d1:
                        d1, v1 = dd, float(t1[kk] - x)
            k2 = int(np.searchsorted(t2, x + em2))
            d2, v2 = 99.0, 0.0
            for kk in (k2 - 1, k2):
                if 0 <= kk < len(t2):
                    dd = abs((t2[kk] - x) - em2)
                    if dd < d2:
                        d2, v2 = dd, float(t2[kk] - x)
            if d1 <= 0.006 and d2 <= 0.006:
                clks.append((float(x), v1, v2))
        if len(clks) >= 20:
            arr = np.array(clks, dtype=np.float64)
            icis = np.diff(arr[:, 0])
            reg = icis[(icis >= 0.15) & (icis <= 3.0)]
            if len(reg) >= 15:
                med_ici = float(np.median(reg))
                if 0.35 <= med_ici <= 2.20:
                    results.append({"ch_ids": ch_ids, "nodes": tr, "clks": arr, "med_ici": med_ici})
    return results


def match_train_to_channel(t_ref: np.ndarray, t_target: np.ndarray, max_lag_s: float) -> Optional[dict]:
    if len(t_ref) < 12 or len(t_target) < 12:
        return None
    t_mid = 0.5 * (float(t_ref[0]) + float(t_ref[-1]))
    pairs_t, pairs_lag = [], []
    for tr in t_ref:
        lo = int(np.searchsorted(t_target, tr - max_lag_s))
        hi = int(np.searchsorted(t_target, tr + max_lag_s))
        for k in range(lo, hi):
            pairs_t.append(tr - t_mid)
            pairs_lag.append(t_target[k] - tr)
    if len(pairs_lag) < 12:
        return None
    pairs_t_a = np.array(pairs_t, dtype=np.float64)
    pairs_lag_a = np.array(pairs_lag, dtype=np.float64)
    bins = np.arange(-max_lag_s, max_lag_s + 0.008, 0.008)
    if len(bins) < 4:
        return None
    best = (0.0, 0.0, 0.0, 0)
    for slope in (-0.002, -0.001, 0.0, 0.001, 0.002):
        adj = pairs_lag_a - slope * pairs_t_a
        h, e = np.histogram(adj, bins=bins)
        h3 = h[:-2] + h[1:-1] + h[2:]
        bi = int(np.argmax(h3)) + 1
        cnt = int(h3[bi - 1])
        bg = len(adj) / len(bins) * 3.0
        z = (cnt - bg) / math.sqrt(max(bg, 1.0))
        if z > best[0]:
            best = (z, float(0.5 * (e[bi] + e[bi + 1])), slope, cnt)
    z_c, lag_mid, slope, cnt_c = best
    if z_c < 5.5 or cnt_c < 12:
        return None
    m_ref, m_tgt = [], []
    for tr in t_ref:
        pred = tr + lag_mid + slope * (tr - t_mid)
        k = int(np.searchsorted(t_target, pred))
        bd, bk = 99.0, -1
        for kk in (k - 1, k):
            if 0 <= kk < len(t_target):
                dd = abs(t_target[kk] - pred)
                if dd < bd:
                    bd, bk = dd, kk
        if bd <= 0.007:
            m_ref.append(float(tr))
            m_tgt.append(float(t_target[bk]))
    if len(m_ref) < 12:
        return None
    m_ref_a = np.array(m_ref, dtype=np.float64)
    m_tgt_a = np.array(m_tgt, dtype=np.float64)
    t_anc = float(np.median(m_ref_a))
    dt_anc = m_ref_a - t_anc
    if float(np.ptp(dt_anc)) > 10.0:
        p = np.polyfit(dt_anc, m_tgt_a - m_ref_a, 1)
        slp = float(np.clip(p[0], -0.003, 0.003))
        lag_anc = float(p[1])
    else:
        slp = 0.0
        lag_anc = float(np.median(m_tgt_a - m_ref_a))
    d_ref, d_tgt = np.diff(m_ref_a), np.diff(m_tgt_a)
    short = (d_ref <= 3.0) & (d_tgt <= 3.0)
    if int(short.sum()) < 10:
        return None
    med_gap_err = float(np.median(np.abs(d_tgt[short] - d_ref[short])) * 1000.0)
    if float(np.std(d_ref[short])) > 0.005 and float(np.std(d_tgt[short])) > 0.005:
        r_ici = float(np.corrcoef(d_ref[short], d_tgt[short])[0, 1])
    else:
        r_ici = 0.0
    return {
        "lag_anc": lag_anc,
        "slope": slp,
        "t_anc": t_anc,
        "t_min": float(m_ref_a[0]),
        "t_max": float(m_ref_a[-1]),
        "n": len(m_ref_a),
        "frac": len(m_ref_a) / len(t_ref),
        "z": float(z_c),
        "med_gap_err": med_gap_err,
        "r_ici": r_ici,
    }


def solve_best_subset(
    tr: dict, base_chs: Tuple[int, int, int], other_info: Dict[int, dict], solver: TDOASolver3D
) -> Optional[Tuple[int, float, np.ndarray, List[int], float]]:
    c0, c1, c2 = base_chs
    tw_loc = np.array([n[0] for n in tr["nodes"]], dtype=np.float64)
    m1_loc = np.array([n[1] for n in tr["nodes"]], dtype=np.float64)
    m2_loc = np.array([n[2] for n in tr["nodes"]], dtype=np.float64)
    rem_chs = sorted(other_info.keys())
    best = None
    for k in range(len(rem_chs), 0, -1):
        if best is not None and (3 + k) < best[0]:
            break
        for comb in itertools.combinations(rem_chs, k):
            if k == 1:
                if comb != (3,):
                    continue
                rc = other_info[3]
                if not (rc["z"] >= 8.0 and (rc["frac"] >= 0.25 or rc["n"] >= 30) and rc["r_ici"] >= 0.97):
                    continue
            t_lo = max(other_info[ci]["t_min"] for ci in comb)
            t_hi = min(other_info[ci]["t_max"] for ci in comb)
            if t_hi < t_lo - 40.0:
                continue
            t_eval = float(
                np.clip(np.median([other_info[ci]["t_anc"] for ci in comb]), t_lo - 20.0, t_hi + 20.0)
            )
            m1 = float(np.interp(t_eval, tw_loc, m1_loc))
            m2 = float(np.interp(t_eval, tw_loc, m2_loc))
            rem_lags = {
                ci: other_info[ci]["lag_anc"] + other_info[ci]["slope"] * (t_eval - other_info[ci]["t_anc"])
                for ci in comb
            }
            ok_lc = True
            for i_a in range(len(comb)):
                for i_b in range(i_a + 1, len(comb)):
                    ca, cb = comb[i_a], comb[i_b]
                    if abs(rem_lags[ca] - rem_lags[cb]) > float(solver.max_lag[ca, cb]):
                        ok_lc = False
                        break
                if not ok_lc:
                    break
            if not ok_lc:
                continue
            matches = {c0: 0.0, c1: m1, c2: m2}
            matches.update(rem_lags)
            idxs = sorted(matches.keys())
            lags = [matches[ci] for ci in idxs]
            xyz, rms_3d, _ = solver.solve_global(idxs, lags)
            if rms_3d <= 5.5 and abs(float(xyz[0])) <= 16000.0 and abs(float(xyz[1])) <= 13000.0:
                cand = (len(idxs), -rms_3d, xyz, idxs, rms_3d)
                if best is None or (cand[0], cand[1]) > (best[0], best[1]):
                    best = cand
    return best


def are_same_or_echo_raw(w1: dict, w2: dict, max_lag: np.ndarray) -> bool:
    t1, c1 = w1["t_base"], w1["c0"]
    t2, c2 = w2["t_base"], w2["c0"]
    ml = (0.0 if c1 == c2 else float(max_lag[c1, c2])) + 1.5
    if t1[-1] < t2[0] - ml or t2[-1] < t1[0] - ml:
        return False
    if c1 == c2:
        k = np.searchsorted(t2, t1)
        dl = np.where(k > 0, np.abs(t1 - t2[np.maximum(k - 1, 0)]), 99.0)
        dr = np.where(k < len(t2), np.abs(t1 - t2[np.minimum(k, len(t2) - 1)]), 99.0)
        if float(np.mean(np.minimum(dl, dr) < 0.020)) > 0.15:
            return True
    ref, tgt = (t1, t2) if len(t1) <= len(t2) else (t2, t1)
    res = match_train_to_channel(ref, tgt, ml)
    if res is not None and res["r_ici"] >= 0.85 and res["med_gap_err"] <= 5.0 and res["n"] >= 10:
        return True
    return False


def localize_whales(
    clicks_raw: Sequence[np.ndarray],
    corrs: np.ndarray,
    solver: TDOASolver3D,
    decoy: bool = False,
    min_channels: int = 4,
) -> List[dict]:
    t_adj = [np.sort(np.asarray(clicks_raw[i], dtype=np.float64) + float(corrs[i])) for i in range(7)]
    if decoy:
        for ci in (0, 1, 2):
            t_adj[ci] = np.sort((t_adj[ci] + 7.3) % 600.0)
        t_adj[3] = np.sort((t_adj[3] + 19.1) % 600.0)
        for ci in (4, 5, 6):
            t_adj[ci] = np.sort((t_adj[ci] + 13.7) % 600.0)

    trA = extract_local_bearing_tracks(t_adj, (0, 1, 2), solver.max_lag)
    trB = extract_local_bearing_tracks(t_adj, (4, 5, 6), solver.max_lag)

    whales = []
    for cl_name, tr_list, base_chs, other_chs in [
        ("A", trA, (0, 1, 2), (3, 4, 5, 6)),
        ("B", trB, (4, 5, 6), (3, 0, 1, 2)),
    ]:
        c0 = base_chs[0]
        for idx, tr in enumerate(tr_list):
            t_base = tr["clks"][:, 0]
            other_info = {}
            for ci in other_chs:
                res = match_train_to_channel(t_base, t_adj[ci], float(solver.max_lag[c0, ci]))
                if (
                    res is not None
                    and res["n"] >= 15
                    and res["z"] >= 6.5
                    and res["r_ici"] >= 0.96
                    and res["med_gap_err"] <= 5.0
                    and (res["frac"] >= 0.15 or res["n"] >= 25)
                ):
                    other_info[ci] = res
            if not other_info:
                continue
            best = solve_best_subset(tr, base_chs, other_info, solver)
            if best is None:
                continue
            n_ch, _, xyz, idxs, rms_3d = best
            if n_ch < min_channels:
                continue
            d_c0 = float(np.linalg.norm(xyz - solver.pos[c0]))
            t_emit = t_base - d_c0 / solver.c
            whales.append(
                {
                    "src": f"{cl_name}#{idx}",
                    "c0": c0,
                    "t_base": t_base,
                    "t_emit": t_emit,
                    "xyz": xyz,
                    "n_ch": n_ch,
                    "chs": [HIDS[c] for c in idxs],
                    "rms_3d": rms_3d,
                    "med_ici": tr["med_ici"],
                }
            )

    whales.sort(key=lambda w: (-w["n_ch"], -len(w["t_emit"]), w["rms_3d"]))
    uniq: List[dict] = []
    for w in whales:
        if any(are_same_or_echo_raw(w, u, solver.max_lag) for u in uniq):
            continue
        uniq.append(w)
    return uniq


# ---------------------------------------------------------------------------
# Causal 10-second Window Extraction & Secondary Pause Extraction
# ---------------------------------------------------------------------------
def bin_ici_stats(t_arr: np.ndarray, lo: float, hi: float) -> Optional[Tuple[float, float]]:
    i0 = int(np.searchsorted(t_arr, lo, side="left"))
    i1 = int(np.searchsorted(t_arr, hi, side="left"))
    sub = t_arr[i0:i1]
    if len(sub) < 4:
        return None
    g = np.diff(sub)
    reg = g[(g >= 0.25) & (g <= 2.50)]
    if len(reg) < 3:
        return None
    med = float(np.median(reg))
    q75, q25 = np.percentile(reg, [75.0, 25.0])
    iqr_ratio = float((q75 - q25) / med)
    return med, iqr_ratio


def extract_windows_from_whales(
    whales: Sequence[dict],
    date_str: str,
    file_name: str,
    c_sound: float = C_DEFAULT,
    zero_travel: bool = False,
    selector: str = "closest",
) -> Tuple[List[dict], List[dict]]:
    rows: List[dict] = []
    pause_rows: List[dict] = []

    for ib, wB in enumerate(whales):
        tB = wB["t_emit"]
        if len(tB) < 12:
            continue
        t_start = max(20, int(math.ceil(float(tB[0]) / 10.0) * 10) + 20)
        t_end = min(580, int(math.floor(float(tB[-1]) / 10.0) * 10) - 12)
        for t0w in range(t_start, t_end + 1, 10):
            sb0 = bin_ici_stats(tB, t0w - 20.0, t0w - 10.0)
            sb1 = bin_ici_stats(tB, t0w - 10.0, float(t0w))
            sb2 = bin_ici_stats(tB, t0w + 2.0, t0w + 12.0)
            if sb0 is None or sb1 is None or sb2 is None:
                continue

            cands = []
            for ia, wA in enumerate(whales):
                if ia == ib:
                    continue
                d_ab = float(np.linalg.norm(wB["xyz"] - wA["xyz"]))
                if d_ab < 400.0:
                    continue
                tA_h = wA["t_emit"] if zero_travel else (wA["t_emit"] + d_ab / c_sound)
                sa0 = bin_ici_stats(tA_h, t0w - 20.0, t0w - 10.0)
                sa1 = bin_ici_stats(tA_h, t0w - 10.0, float(t0w))
                if sa0 is None or sa1 is None:
                    continue
                sa_f0 = bin_ici_stats(tA_h, t0w + 12.0, t0w + 22.0)
                sa_f1 = bin_ici_stats(tA_h, t0w + 22.0, t0w + 32.0)
                da_fut = (
                    float(np.clip(math.log(sa_f1[0] / sa_f0[0]), -0.5, 0.5))
                    if (sa_f0 is not None and sa_f1 is not None)
                    else float("nan")
                )
                cands.append((d_ab, -len(wA["t_emit"]), ia, wA, sa0[0], sa1[0], da_fut))

            if not cands:
                continue
            if selector == "most_clicks":
                cands.sort(key=lambda r: (r[1], r[0]))
            else:
                cands.sort(key=lambda r: (r[0], r[1]))
            d_ab, _, ia, wA, a0, a1, da_fut = cands[0]

            y = float(np.clip(math.log(sb2[0] / sb1[0]), -0.5, 0.5))
            db_prev = float(np.clip(math.log(sb1[0] / sb0[0]), -0.5, 0.5))
            log_ici_b = float(math.log(sb1[0]))
            iqr_b = float(sb1[1])
            da = float(np.clip(math.log(a1 / a0), -0.5, 0.5))

            rows.append(
                {
                    "date": date_str,
                    "file": file_name,
                    "t0": int(t0w),
                    "b_src": wB["src"],
                    "a_src": wA["src"],
                    "b_nch": int(wB["n_ch"]),
                    "a_nch": int(wA["n_ch"]),
                    "d_ab": d_ab,
                    "y": y,
                    "db_prev": db_prev,
                    "log_ici_b": log_ici_b,
                    "iqr_b": iqr_b,
                    "da": da,
                    "da_fut": da_fut,
                }
            )

        # Secondary: Pause/Halt coupling (t0 on 10s grid with t0 + 18 <= 600)
        p_start = max(20, int(math.ceil(float(tB[0]) / 10.0) * 10) + 10)
        p_end = min(580, int(math.floor(float(tB[-1]) / 10.0) * 10))
        for t0w in range(p_start, p_end + 1, 10):
            if t0w + 18 > 600:
                continue
            nb_pre = int(((tB >= t0w - 10.0) & (tB < float(t0w))).sum())
            if nb_pre < 6:
                continue
            b_halt = 1 if int(((tB >= t0w + 2.0) & (tB < t0w + 15.0)).sum()) == 0 else 0
            best_a = None
            for ia, wA in enumerate(whales):
                if ia == ib:
                    continue
                d_ab = float(np.linalg.norm(wB["xyz"] - wA["xyz"]))
                if d_ab < 400.0:
                    continue
                tA_h = wA["t_emit"] if zero_travel else (wA["t_emit"] + d_ab / c_sound)
                na_pre = int(((tA_h >= t0w - 10.0) & (tA_h < float(t0w))).sum())
                if na_pre < 8:
                    continue
                na_post = int(((tA_h >= float(t0w)) & (tA_h < t0w + 8.0)).sum())
                if na_post == 0:
                    a_state = 1
                elif na_post >= 4:
                    a_state = 0
                else:
                    continue
                if best_a is None or d_ab < best_a[0]:
                    best_a = (d_ab, a_state)
            if best_a is not None:
                pause_rows.append(
                    {
                        "date": date_str,
                        "file": file_name,
                        "t0": int(t0w),
                        "d_ab": best_a[0],
                        "a_halt": int(best_a[1]),
                        "b_halt": int(b_halt),
                    }
                )
    return rows, pause_rows


# ---------------------------------------------------------------------------
# LODO Equal-Date Ridge Evaluation, Controls & Power Calibration
# ---------------------------------------------------------------------------
def fit_predict_ridge(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float) -> np.ndarray:
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    Z_tr = (X_tr - mu) / sd
    Z_te = (X_te - mu) / sd
    y_mu = float(y_tr.mean())
    yc = y_tr - y_mu
    p = Z_tr.shape[1]
    A = Z_tr.T @ Z_tr + lam * np.eye(p, dtype=np.float64)
    w = np.linalg.solve(A, Z_tr.T @ yc)
    return y_mu + Z_te @ w


def lodo_eval(
    dates: np.ndarray,
    X0: np.ndarray,
    da: np.ndarray,
    y: np.ndarray,
    lam: float = 10.0,
) -> dict:
    uniq_dates = sorted(set(dates.tolist()))
    n = len(y)
    yhat0 = np.zeros(n, dtype=np.float64)
    yhat1 = np.zeros(n, dtype=np.float64)
    X1 = np.column_stack([X0, da])

    for d in uniq_dates:
        te = dates == d
        tr = ~te
        if int(tr.sum()) < 5:
            yhat0[te] = 0.0
            yhat1[te] = 0.0
        else:
            yhat0[te] = fit_predict_ridge(X0[tr], y[tr], X0[te], lam)
            yhat1[te] = fit_predict_ridge(X1[tr], y[tr], X1[te], lam)

    e_zero = y * y
    e0 = (y - yhat0) ** 2
    e1 = (y - yhat1) ** 2
    e_fix = (y - 0.10 * da) ** 2
    e_opp = (y + 0.10 * da) ** 2

    per_date = {}
    for d in uniq_dates:
        m = dates == d
        per_date[d] = {
            "n": int(m.sum()),
            "mse_zero": float(np.mean(e_zero[m])),
            "mse_m0": float(np.mean(e0[m])),
            "mse_m1": float(np.mean(e1[m])),
            "mse_fixed": float(np.mean(e_fix[m])),
            "mse_opp": float(np.mean(e_opp[m])),
            "gain_lodo": float(np.mean(e0[m]) - np.mean(e1[m])),
        }

    eq_zero = float(np.mean([v["mse_zero"] for v in per_date.values()]))
    eq_m0 = float(np.mean([v["mse_m0"] for v in per_date.values()]))
    eq_m1 = float(np.mean([v["mse_m1"] for v in per_date.values()]))
    eq_fix = float(np.mean([v["mse_fixed"] for v in per_date.values()]))
    eq_opp = float(np.mean([v["mse_opp"] for v in per_date.values()]))
    gain = eq_m0 - eq_m1
    rel_saving = gain / eq_m0 if eq_m0 > 0 else 0.0

    # Partial correlation r(da, y | M0) using LODO residuals
    res0 = y - yhat0
    r_part = (
        float(np.corrcoef(da, res0)[0, 1])
        if (len(da) >= 3 and float(np.std(da)) > 1e-12 and float(np.std(res0)) > 1e-12)
        else 0.0
    )

    return {
        "n_windows": int(n),
        "n_dates": len(uniq_dates),
        "n_dates_ge5": sum(1 for v in per_date.values() if v["n"] >= 5),
        "eq_mse_zero": eq_zero,
        "eq_mse_m0": eq_m0,
        "eq_mse_m1": eq_m1,
        "eq_mse_fixed": eq_fix,
        "eq_mse_opp": eq_opp,
        "gain_lodo": gain,
        "rel_saving": rel_saving,
        "pooled_mse_m0": float(np.mean(e0)),
        "pooled_mse_m1": float(np.mean(e1)),
        "pooled_gain": float(np.mean(e0) - np.mean(e1)),
        "r_partial": r_part,
        "yhat0": yhat0,
        "yhat1": yhat1,
        "per_date": per_date,
    }


def score_full_suite(
    rows: Sequence[dict],
    decoy_windows: int,
    lam: float = 10.0,
    n_perm: int = 999,
    n_boot: int = 2000,
    n_power_mc: int = 50,
    seed: int = 20261222,
    run_power: bool = True,
) -> dict:
    if not rows:
        return {"n_windows": 0, "n_dates": 0, "verdict": "INCONCLUSIVE (underpowered: 0 windows)"}

    dates = np.array([r["date"] for r in rows])
    X0 = np.array([[r["db_prev"], r["log_ici_b"], r["iqr_b"]] for r in rows], dtype=np.float64)
    da = np.array([r["da"] for r in rows], dtype=np.float64)
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    da_fut = np.array([r["da_fut"] for r in rows], dtype=np.float64)
    d_ab = np.array([r["d_ab"] for r in rows], dtype=np.float64)

    base = lodo_eval(dates, X0, da, y, lam=lam)
    uniq_dates = sorted(base["per_date"].keys())
    date_indices = [np.where(dates == d)[0] for d in uniq_dates]

    # 1. Reverse-time future-A placebo on matched subset where da_fut is finite
    fmask = np.isfinite(da_fut)
    if int(fmask.sum()) >= 10 and len(set(dates[fmask].tolist())) >= 2:
        past_matched = lodo_eval(dates[fmask], X0[fmask], da[fmask], y[fmask], lam=lam)
        fut_matched = lodo_eval(dates[fmask], X0[fmask], da_fut[fmask], y[fmask], lam=lam)
        future_placebo = {
            "n_windows": int(fmask.sum()),
            "n_dates": int(past_matched["n_dates"]),
            "gain_past_matched": past_matched["gain_lodo"],
            "gain_future_matched": fut_matched["gain_lodo"],
            "past_beats_future": bool(past_matched["gain_lodo"] > fut_matched["gain_lodo"]),
            "r_past_matched": past_matched["r_partial"],
            "r_future_matched": fut_matched["r_partial"],
        }
    else:
        future_placebo = {
            "n_windows": int(fmask.sum()),
            "n_dates": len(set(dates[fmask].tolist())) if int(fmask.sum()) > 0 else 0,
            "gain_past_matched": float("nan"),
            "gain_future_matched": float("nan"),
            "past_beats_future": False,
        }

    # 2. Within-date circular-shift permutation (999 draws, +1 upper tail)
    rng = np.random.default_rng(seed)
    ge_cnt = 0
    perm_gains = np.empty(n_perm, dtype=np.float64)
    for it in range(n_perm):
        da_rot = da.copy()
        for idxs in date_indices:
            if len(idxs) >= 2:
                sh = int(rng.integers(1, len(idxs)))
                da_rot[idxs] = np.roll(da[idxs], sh)
        pg = lodo_eval(dates, X0, da_rot, y, lam=lam)["gain_lodo"]
        perm_gains[it] = pg
        if pg >= base["gain_lodo"]:
            ge_cnt += 1
    p_shift = float((ge_cnt + 1) / (n_perm + 1))

    # 3. Date-level cluster bootstrap (2,000 draws) & leave-one-date-out jackknife
    gains_by_d = np.array([base["per_date"][d]["gain_lodo"] for d in uniq_dates], dtype=np.float64)
    m0_by_d = np.array([base["per_date"][d]["mse_m0"] for d in uniq_dates], dtype=np.float64)
    D = len(uniq_dates)
    boot_rng = np.random.default_rng(seed + 1)
    boot_idx = boot_rng.integers(0, D, size=(n_boot, D))
    boot_gains = gains_by_d[boot_idx].mean(axis=1)
    boot_rel = boot_gains / np.maximum(m0_by_d[boot_idx].mean(axis=1), 1e-12)
    ci_gain = [float(np.percentile(boot_gains, 2.5)), float(np.percentile(boot_gains, 97.5))]
    ci_rel = [float(np.percentile(boot_rel, 2.5)), float(np.percentile(boot_rel, 97.5))]

    if D >= 2:
        jack = [float(np.delete(gains_by_d, i).mean()) for i in range(D)]
        jack_min, jack_max = float(min(jack)), float(max(jack))
    else:
        jack_min = jack_max = float(base["gain_lodo"])

    ge5_dates = [d for d in uniq_dates if base["per_date"][d]["n"] >= 5]
    ge5_pos = sum(1 for d in ge5_dates if base["per_date"][d]["gain_lodo"] > 0.0)

    # 4. Synthetic Positive Control Power Calibration (beta in {0.10, 0.20, 0.30})
    power_cal = {}
    if run_power and D >= 3 and len(y) >= 20:
        pow_rng = np.random.default_rng(seed + 2)
        res_real = y - base["yhat0"]
        for beta in (0.10, 0.20, 0.30):
            passes = 0
            mean_g = []
            for _ in range(n_power_mc):
                eps = res_real.copy()
                for idxs in date_indices:
                    if len(idxs) >= 2:
                        eps[idxs] = eps[idxs[pow_rng.permutation(len(idxs))]]
                y_syn = np.clip(base["yhat0"] + eps + beta * da, -0.5, 0.5)
                ev = lodo_eval(dates, X0, da, y_syn, lam=lam)
                g_d = np.array([ev["per_date"][d]["gain_lodo"] for d in uniq_dates])
                # Quick 200-draw date bootstrap for power check
                bi = pow_rng.integers(0, D, size=(200, D))
                ci_lo = float(np.percentile(g_d[bi].mean(axis=1), 2.5))
                # Quick 39-draw shift test (p < 0.025 requires beating all 39)
                sh_ge = 0
                for _s in range(39):
                    dr = da.copy()
                    for idxs in date_indices:
                        if len(idxs) >= 2:
                            dr[idxs] = np.roll(da[idxs], int(pow_rng.integers(1, len(idxs))))
                    if lodo_eval(dates, X0, dr, y_syn, lam=lam)["gain_lodo"] >= ev["gain_lodo"]:
                        sh_ge += 1
                        break
                mean_g.append(ev["gain_lodo"])
                if ev["gain_lodo"] > 0 and ev["eq_mse_m1"] < ev["eq_mse_zero"] and ci_lo > 0 and sh_ge == 0:
                    passes += 1
            power_cal[f"beta_{beta:.2f}"] = {
                "power": float(passes / n_power_mc),
                "mean_gain": float(np.mean(mean_g)),
                "n_mc": n_power_mc,
            }

    # 5. Distance stratification (Secondary 1: <= 3.0 km vs > 3.0 km)
    dist_splits = {}
    for label, mask in [("near_le_3km", d_ab <= 3000.0), ("far_gt_3km", d_ab > 3000.0)]:
        if int(mask.sum()) >= 5 and len(set(dates[mask].tolist())) >= 2:
            ev = lodo_eval(dates[mask], X0[mask], da[mask], y[mask], lam=lam)
            dist_splits[label] = {
                "n_windows": ev["n_windows"],
                "n_dates": ev["n_dates"],
                "eq_mse_m0": ev["eq_mse_m0"],
                "eq_mse_m1": ev["eq_mse_m1"],
                "gain_lodo": ev["gain_lodo"],
                "rel_saving": ev["rel_saving"],
                "r_partial": ev["r_partial"],
            }
        else:
            dist_splits[label] = {"n_windows": int(mask.sum()), "n_dates": len(set(dates[mask].tolist()))}

    # 6. Pre-registered Verdict Logic (Section 6 of bmh-3d-pace-plan.md)
    pow_020 = power_cal.get("beta_0.20", {}).get("power", 0.0)
    power_floor_met = (
        base["n_windows"] >= 100
        and base["n_dates"] >= 10
        and base["n_dates_ge5"] >= 6
        and (pow_020 >= 0.80 if run_power else True)
    )
    decoy_ok = decoy_windows < 0.05 * max(base["n_windows"], 1)
    checks = {
        "power_floor_met": bool(power_floor_met),
        "c1_gain_and_beats_persist": bool(base["gain_lodo"] > 0.0 and base["eq_mse_m1"] < base["eq_mse_zero"]),
        "c2_ci_pos_and_maj_ge5": bool(ci_gain[0] > 0.0 and (len(ge5_dates) > 0 and ge5_pos > len(ge5_dates) / 2.0)),
        "c3_p_shift_lt_0025": bool(p_shift < 0.025),
        "c4_beats_future_placebo": bool(future_placebo.get("past_beats_future", False)),
        "c5_decoy_lt_5pct": bool(decoy_ok),
        "c6_jackknife_min_pos": bool(jack_min > 0.0),
    }

    if not power_floor_met:
        verdict = "INCONCLUSIVE (underpowered)"
    elif all(checks.values()):
        verdict = "PASS (held on blind multi-date sample)"
    else:
        verdict = "RETIRED / NULL (adequately powered negative result)"

    base_clean = {k: v for k, v in base.items() if k not in ("yhat0", "yhat1")}
    return {
        **base_clean,
        "decoy_windows": int(decoy_windows),
        "ge5_dates_positive": f"{ge5_pos}/{len(ge5_dates)}",
        "p_shift": p_shift,
        "boot_95ci_gain": ci_gain,
        "boot_95ci_rel_saving": ci_rel,
        "jackknife_min_gain": jack_min,
        "jackknife_max_gain": jack_max,
        "future_placebo": future_placebo,
        "power_calibration": power_cal,
        "distance_splits": dist_splits,
        "checks": checks,
        "verdict": verdict,
    }


def score_pause_secondary(pause_rows: Sequence[dict]) -> dict:
    if not pause_rows:
        return {"n_total": 0}
    h1 = [r["b_halt"] for r in pause_rows if r["a_halt"] == 1]
    h0 = [r["b_halt"] for r in pause_rows if r["a_halt"] == 0]
    return {
        "n_total": len(pause_rows),
        "n_dates": len(set(r["date"] for r in pause_rows)),
        "n_a_halt": len(h1),
        "b_halt_after_a_halt": int(sum(h1)),
        "rate_after_a_halt": float(np.mean(h1)) if h1 else float("nan"),
        "n_a_cont": len(h0),
        "b_halt_after_a_cont": int(sum(h0)),
        "rate_after_a_cont": float(np.mean(h0)) if h0 else float("nan"),
    }


# ---------------------------------------------------------------------------
# Calibration mode: 3-site GPS speaker GT + 11-sensor cross-array + dev check
# ---------------------------------------------------------------------------
def run_calibrate(meta_dir: Path, dev_dir: Path, manifest: Dict[str, str]) -> dict:
    meta, pos = load_bmh_geometry(meta_dir, manifest)
    solver_spk = TDOASolver3D(pos, c_sound=C_SPEAKER_NOMINAL)
    solver_whl = TDOASolver3D(pos, c_sound=C_DEFAULT)

    print("=== 1. 3-Site GPS Speaker Ground-Truth Calibration (2023-12-28) ===", flush=True)
    spk_results = []
    sos_spk = butter(4, [1000.0, 10000.0], btype="bandpass", fs=50000.0, output="sos").astype(np.float32)

    for case in SPEAKER_GT_CASES:
        fp = dev_dir / case["flac"]
        if not fp.exists():
            raise FileNotFoundError(f"Missing calibration FLAC: {fp}")
        sha_actual = sha256_file(fp)
        if case["flac"] in manifest and sha_actual != manifest[case["flac"]]:
            raise ValueError(f"SHA-256 mismatch on {case['flac']}")

        corrs = get_clock_corrs(meta, case["utc_iso"])
        with sf.SoundFile(str(fp)) as f:
            f.seek(int(case["seek_s"]) * 200000)
            x = f.read(int(case["dur_s"]) * 200000, dtype="float32")
        b50 = x.reshape(-1, 4, 7).mean(axis=1)
        y = sosfilt(sos_spk, b50, axis=0)
        rc = int(case["ref_ch"])
        ref = y[:, rc]
        ref = (ref - ref.mean()) / (float(np.linalg.norm(ref)) + 1e-12)
        nfft = 1 << (2 * len(ref) - 1).bit_length()
        R = np.fft.rfft(ref, nfft)
        obs_dt = np.zeros(7, dtype=np.float64)
        ccs = np.zeros(7, dtype=np.float64)
        ml = 150000  # +-3 s at 50 kHz
        for ci in range(7):
            sig = y[:, ci]
            sig = (sig - sig.mean()) / (float(np.linalg.norm(sig)) + 1e-12)
            cc = np.fft.irfft(np.fft.rfft(sig, nfft) * np.conj(R), nfft)
            cw = np.concatenate([cc[-ml:], cc[: ml + 1]])
            k = int(np.argmax(cw))
            obs_dt[ci] = (k - ml) / 50000.0
            ccs[ci] = float(cw[k])

        dc = corrs - corrs[rc]
        true_xyz = np.array(case["true_xyz"], dtype=np.float64)
        valid = [i for i in range(7) if ccs[i] >= case["min_cc"] and i not in case["exclude_ch"]]

        est_raw, rms_raw, _ = solver_spk.solve_gn(valid, obs_dt[valid], np.array(case["x0"]), z_hi=-1.0, max_iter=30)
        est_cor, rms_cor, _ = solver_spk.solve_gn(
            valid, (obs_dt + dc)[valid], np.array(case["x0"]), z_hi=-1.0, max_iter=30
        )
        e_raw = est_raw - true_xyz
        e_cor = est_cor - true_xyz
        rec = {
            "site": case["site"],
            "utc_iso": case["utc_iso"],
            "n_ch": len(valid),
            "raw_2d_m": float(np.hypot(e_raw[0], e_raw[1])),
            "raw_3d_m": float(np.linalg.norm(e_raw)),
            "raw_rms_ms": rms_raw,
            "corr_2d_m": float(np.hypot(e_cor[0], e_cor[1])),
            "corr_3d_m": float(np.linalg.norm(e_cor)),
            "corr_rms_ms": rms_cor,
        }
        spk_results.append(rec)
        print(
            f"  Site {case['site']} ({len(valid)}ch): RAW 3D={rec['raw_3d_m']:5.1f}m (2D={rec['raw_2d_m']:4.1f}m, rms={rms_raw:.2f}ms)"
            f" -> +CORR 3D={rec['corr_3d_m']:4.1f}m (2D={rec['corr_2d_m']:4.1f}m, rms={rms_cor:.2f}ms)",
            flush=True,
        )

    print("\n=== 2. Excluded Development Files: REAL vs DECOY ===", flush=True)
    dev_results = []
    for fn in ["2023-12-19--22-00-00.flac", "2023-12-24--23-10-00.flac"]:
        npz_p = dev_dir / f"{Path(fn).stem}_clicks.npz"
        if npz_p.exists():
            clicks, _ = load_clicks_npz(npz_p)
        else:
            fp = dev_dir / fn
            sha_actual = sha256_file(fp)
            if fn in manifest and sha_actual != manifest[fn]:
                raise ValueError(f"SHA-256 mismatch on {fn}")
            clicks = detect_clicks_7ch(fp)
            save_clicks_npz(npz_p, clicks, sha_actual)
        corrs = get_clock_corrs(meta, flac_midpoint_utc(fn))
        w_real = localize_whales(clicks, corrs, solver_whl, decoy=False)
        w_dec = localize_whales(clicks, corrs, solver_whl, decoy=True)
        r_real, _ = extract_windows_from_whales(w_real, fn[:10], fn, c_sound=C_DEFAULT)
        r_dec, _ = extract_windows_from_whales(w_dec, fn[:10], fn, c_sound=C_DEFAULT)
        dev_results.append(
            {
                "file": fn,
                "real_whales": len(w_real),
                "real_windows": len(r_real),
                "decoy_whales": len(w_dec),
                "decoy_windows": len(r_dec),
            }
        )
        print(
            f"  {fn}: REAL whales={len(w_real)}, windows={len(r_real)} | DECOY whales={len(w_dec)}, windows={len(r_dec)}",
            flush=True,
        )

    return {"speaker_gt": spk_results, "dev_checks": dev_results}


# ---------------------------------------------------------------------------
# Streaming download + SHA-256 verify + click cache + immediate delete
# ---------------------------------------------------------------------------
def download_flac_verified(fn: str, expected_sha: str, tmp_dir: Path, retries: int = 3) -> Path:
    tmp_dir.mkdir(parents=True, exist_ok=True)
    dst = tmp_dir / fn
    url = ETHZ_FLAC_BASE + fn
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "whales2human-bmh3d/1.0"})
            h = hashlib.sha256()
            with urllib.request.urlopen(req, timeout=180) as resp, dst.open("wb") as out:
                while True:
                    buf = resp.read(1 << 20)
                    if not buf:
                        break
                    out.write(buf)
                    h.update(buf)
            got = h.hexdigest().lower()
            if got != expected_sha:
                dst.unlink(missing_ok=True)
                raise ValueError(f"SHA-256 mismatch for {fn}: got {got}, expected {expected_sha}")
            return dst
        except Exception as exc:
            last_err = exc
            dst.unlink(missing_ok=True)
            if attempt < retries:
                time.sleep(3 * attempt)
    raise RuntimeError(f"Failed downloading {fn} after {retries} attempts: {last_err}")


def stream_and_cache_reserved(
    reserved_files: Sequence[str],
    manifest: Dict[str, str],
    cache_dir: Path,
    tmp_dir: Path,
) -> None:
    cache_dir.mkdir(parents=True, exist_ok=True)
    todo = [fn for fn in reserved_files if not (cache_dir / f"{Path(fn).stem}_clicks.npz").exists()]
    print(
        f"Streaming reserved FLACs: {len(reserved_files) - len(todo)} cached, {len(todo)} to stream & verify.",
        flush=True,
    )
    if not todo:
        return

    q: "queue.Queue[Optional[Tuple[str, Path, str, float]]]" = queue.Queue(maxsize=1)
    dl_err: List[BaseException] = []

    def producer() -> None:
        try:
            for fn in todo:
                t0 = time.time()
                p = download_flac_verified(fn, manifest[fn], tmp_dir)
                q.put((fn, p, manifest[fn], time.time() - t0))
        except BaseException as exc:
            dl_err.append(exc)
        finally:
            q.put(None)

    th = threading.Thread(target=producer, daemon=True)
    th.start()

    done_cnt = len(reserved_files) - len(todo)
    t_all = time.time()
    while True:
        item = q.get()
        if item is None:
            break
        fn, p, exp_sha, t_dl = item
        t_dsp0 = time.time()
        try:
            clicks = detect_clicks_7ch(p)
            save_clicks_npz(cache_dir / f"{Path(fn).stem}_clicks.npz", clicks, exp_sha)
        finally:
            p.unlink(missing_ok=True)
        t_dsp = time.time() - t_dsp0
        done_cnt += 1
        n_clk = sum(len(c) for c in clicks)
        elapsed = time.time() - t_all
        print(
            f"  [{done_cnt:2d}/{len(reserved_files)}] {fn}: sha256=OK, clicks={n_clk:5d}, "
            f"dl={t_dl:4.1f}s, dsp={t_dsp:4.1f}s, elapsed={elapsed/60:4.1f}m",
            flush=True,
        )

    th.join()
    if dl_err:
        raise RuntimeError(f"Download thread failed: {dl_err[0]}") from dl_err[0]


# ---------------------------------------------------------------------------
# Full Blind Scoring & Sensitivity Suite on Cached Reserved Clicks
# ---------------------------------------------------------------------------
def evaluate_reserved_cache(
    meta_dir: Path,
    cache_dir: Path,
    manifest: Dict[str, str],
    out_json: Optional[Path] = None,
) -> dict:
    meta, pos = load_bmh_geometry(meta_dir, manifest)
    reserved = reserved_flacs_from_manifest(manifest)

    # Verify all 70 cached files exist and match pinned FLAC SHA-256
    cached_data: List[Tuple[str, str, List[np.ndarray], np.ndarray]] = []
    for fn in reserved:
        npz_p = cache_dir / f"{Path(fn).stem}_clicks.npz"
        if not npz_p.exists():
            raise FileNotFoundError(f"Missing cached clicks file: {npz_p}")
        clicks, sha = load_clicks_npz(npz_p)
        if sha and sha != manifest[fn]:
            raise ValueError(f"Cached SHA-256 mismatch for {fn}: {sha} != {manifest[fn]}")
        corrs = get_clock_corrs(meta, flac_midpoint_utc(fn))
        cached_data.append((fn[:10], fn, clicks, corrs))

    # Primary run (c = 1471.0 m/s, min_ch = 4, closest caller) + Shifted-Cluster Decoy on ALL 70 files
    solver_primary = TDOASolver3D(pos, c_sound=C_DEFAULT)
    rows_real: List[dict] = []
    pause_real: List[dict] = []
    rows_decoy: List[dict] = []
    file_stats: List[dict] = []
    whale_records: List[dict] = []
    total_real_whales = 0
    total_decoy_whales = 0

    t0 = time.time()
    for date_str, fn, clicks, corrs in cached_data:
        w_real = localize_whales(clicks, corrs, solver_primary, decoy=False, min_channels=4)
        w_dec = localize_whales(clicks, corrs, solver_primary, decoy=True, min_channels=4)
        r_r, p_r = extract_windows_from_whales(w_real, date_str, fn, c_sound=C_DEFAULT, zero_travel=False, selector="closest")
        r_d, _ = extract_windows_from_whales(w_dec, date_str, fn, c_sound=C_DEFAULT, zero_travel=False, selector="closest")
        rows_real.extend(r_r)
        pause_real.extend(p_r)
        rows_decoy.extend(r_d)
        total_real_whales += len(w_real)
        total_decoy_whales += len(w_dec)
        file_stats.append(
            {
                "date": date_str,
                "file": fn,
                "cohort": "A" if date_str in COHORT_A_DATES else "B",
                "novel": date_str not in PRIOR_PR_DATES,
                "n_clicks_sum": int(sum(len(c) for c in clicks)),
                "real_whales": len(w_real),
                "real_windows": len(r_r),
                "decoy_whales": len(w_dec),
                "decoy_windows": len(r_d),
            }
        )
        for w in w_real:
            whale_records.append(
                {
                    "date": date_str,
                    "file": fn,
                    "src": w["src"],
                    "n_ch": w["n_ch"],
                    "chs": "".join(w["chs"]),
                    "n_clicks": len(w["t_emit"]),
                    "rms_3d_ms": round(w["rms_3d"], 3),
                    "med_ici_s": round(w["med_ici"], 3),
                    "xyz": [round(float(v), 1) for v in w["xyz"]],
                }
            )

    t_track = time.time() - t0
    print(
        f"\nTracked {len(cached_data)} reserved files in {t_track:.1f}s: "
        f"REAL whales={total_real_whales}, windows={len(rows_real)} | "
        f"DECOY whales={total_decoy_whales}, windows={len(rows_decoy)}",
        flush=True,
    )

    primary = score_full_suite(rows_real, decoy_windows=len(rows_decoy), lam=10.0, run_power=True)
    pause_sec = score_pause_secondary(pause_real)

    # Pre-registered Sensitivity Suite (run_power=False for fast secondary checks)
    sens: Dict[str, dict] = {}
    for lam_v in (1.0, 100.0):
        sens[f"ridge_lam_{int(lam_v)}"] = score_full_suite(
            rows_real, decoy_windows=len(rows_decoy), lam=lam_v, n_perm=999, n_boot=1000, run_power=False
        )

    # Cohort / Novelty subsets (from exact same extracted windows)
    for label, pred in [
        ("novel_26_dates", lambda r: r["date"] not in PRIOR_PR_DATES),
        ("cohort_A_sw_logged", lambda r: r["date"] in COHORT_A_DATES),
        ("cohort_B_calendar_blind", lambda r: r["date"] not in COHORT_A_DATES),
        ("overdetermined_ge5ch", lambda r: r["a_nch"] >= 5 and r["b_nch"] >= 5),
    ]:
        sub = [r for r in rows_real if pred(r)]
        sens[label] = score_full_suite(sub, decoy_windows=0, lam=10.0, n_perm=999, n_boot=1000, run_power=False)

    # Physical propagation & caller-selection sensitivities
    rows_z0: List[dict] = []
    rows_mc: List[dict] = []
    for date_str, fn, clicks, corrs in cached_data:
        w_real = localize_whales(clicks, corrs, solver_primary, decoy=False, min_channels=4)
        rz, _ = extract_windows_from_whales(w_real, date_str, fn, c_sound=C_DEFAULT, zero_travel=True, selector="closest")
        rm, _ = extract_windows_from_whales(w_real, date_str, fn, c_sound=C_DEFAULT, zero_travel=False, selector="most_clicks")
        rows_z0.extend(rz)
        rows_mc.extend(rm)
    sens["zero_travel_time"] = score_full_suite(rows_z0, decoy_windows=0, lam=10.0, n_perm=499, n_boot=1000, run_power=False)
    sens["selector_most_clicks"] = score_full_suite(rows_mc, decoy_windows=0, lam=10.0, n_perm=499, n_boot=1000, run_power=False)

    for c_alt in (1469.1, 1474.0):
        slv = TDOASolver3D(pos, c_sound=c_alt)
        r_alt: List[dict] = []
        for date_str, fn, clicks, corrs in cached_data:
            w_r = localize_whales(clicks, corrs, slv, decoy=False, min_channels=4)
            rr, _ = extract_windows_from_whales(w_r, date_str, fn, c_sound=c_alt)
            r_alt.extend(rr)
        sens[f"c_sound_{c_alt:.1f}"] = score_full_suite(r_alt, decoy_windows=0, lam=10.0, n_perm=499, n_boot=1000, run_power=False)

    summary = {
        "n_files": len(cached_data),
        "n_dates_total": len(set(x[0] for x in cached_data)),
        "total_real_whales": total_real_whales,
        "total_decoy_whales": total_decoy_whales,
        "total_real_windows": len(rows_real),
        "total_decoy_windows": len(rows_decoy),
        "primary": primary,
        "secondary_pause": pause_sec,
        "sensitivities": {
            k: {
                "n_windows": v.get("n_windows", 0),
                "n_dates": v.get("n_dates", 0),
                "eq_mse_m0": v.get("eq_mse_m0"),
                "eq_mse_m1": v.get("eq_mse_m1"),
                "gain_lodo": v.get("gain_lodo"),
                "rel_saving": v.get("rel_saving"),
                "p_shift": v.get("p_shift"),
                "r_partial": v.get("r_partial"),
            }
            for k, v in sens.items()
        },
        "file_stats": file_stats,
        "windows": rows_real,
        "whales": whale_records,
    }

    if out_json is not None:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        with out_json.open("w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2)
        print(f"Saved full results JSON to {out_json}", flush=True)

    print("\n================ PRIMARY BLIND RESULT ================", flush=True)
    print(f"  Verdict             : {primary.get('verdict')}", flush=True)
    print(f"  Windows / Dates     : {primary.get('n_windows')} windows across {primary.get('n_dates')} dates ({primary.get('n_dates_ge5')} with >=5 windows)", flush=True)
    print(f"  Decoy Control       : {total_decoy_whales} whales, {len(rows_decoy)} windows (across 70 files)", flush=True)
    if primary.get("n_windows", 0) > 0:
        print(f"  Equal-date MSE M0   : {primary['eq_mse_m0']:.6f} | M1: {primary['eq_mse_m1']:.6f} | Persist: {primary['eq_mse_zero']:.6f}", flush=True)
        print(f"  Fixed +0.10 / -0.10 : {primary['eq_mse_fixed']:.6f} / {primary['eq_mse_opp']:.6f}", flush=True)
        print(f"  Gain (M0 - M1)      : {primary['gain_lodo']:+.6f} ({primary['rel_saving']*100:+.2f}%), 95% CI [{primary['boot_95ci_gain'][0]:+.6f}, {primary['boot_95ci_gain'][1]:+.6f}]", flush=True)
        print(f"  Circular-shift p    : {primary['p_shift']:.4f} | r_partial={primary['r_partial']:+.4f} | Jackknife [{primary['jackknife_min_gain']:+.6f}, {primary['jackknife_max_gain']:+.6f}]", flush=True)
        fp = primary["future_placebo"]
        print(f"  Future-A Placebo    : matched n={fp['n_windows']} ({fp['n_dates']}d) | past={fp['gain_past_matched']:+.6f} vs future={fp['gain_future_matched']:+.6f}", flush=True)
        print(f"  Power Calibration   : {primary['power_calibration']}", flush=True)
        print(f"  Distance Splits     : {primary['distance_splits']}", flush=True)
        print(f"  Secondary Pause     : {pause_sec}", flush=True)
    return summary


# ---------------------------------------------------------------------------
# Self-Contained Synthetic Unit Tests (--test)
# ---------------------------------------------------------------------------
def run_synthetic_tests() -> None:
    print("Running BMH-7 3D TDOA & LODO synthetic self-tests...", flush=True)
    # Realistic BMH-7 geometry matching bottom_hydrophones.yaml
    pos = np.array(
        [
            [3924.3, -2061.0, -42.6],
            [4108.6, -2271.3, -65.8],
            [3849.8, -2300.2, -45.5],
            [5766.3, -1510.9, -288.5],
            [7499.9, -356.8, -83.5],
            [7717.1, -413.0, -77.6],
            [7633.0, -625.5, -101.3],
        ],
        dtype=np.float64,
    )
    solver = TDOASolver3D(pos, c_sound=C_DEFAULT)

    # Test 1: Clock-residual linear interpolation
    fake_meta = {"hydrophones": {}}
    for i, h in enumerate(HIDS):
        fake_meta["hydrophones"][h] = {
            "time_mapping": {
                "reference_time": "2023-11-20T00:00:00",
                "polynomial_coefficients": [0.0, 1.0, 0.0],
                "measurement_utc_times": ["2023-11-20T00:00:00", "2023-11-30T00:00:00"],
                "measurement_sampling_times": ["2023-11-20T00:00:00", f"2023-11-29T23:59:59.{990000 - i*1000:06d}"],
            }
        }
    c_mid = get_clock_corrs(fake_meta, "2023-11-25T00:00:00")
    expected_mid = np.array([(0.010 + i * 0.001) * 0.5 for i in range(7)])
    assert np.allclose(c_mid, expected_mid, atol=1e-6), f"Clock corr test failed: {c_mid} vs {expected_mid}"
    print("  [PASS] Test 1: Piecewise-linear clock-residual interpolation exact.", flush=True)

    # Test 2 & 3: Synthetic 2-whale 7-channel 3D recovery + Decoy=0 + Echo rejection
    rng = np.random.default_rng(42)
    xyz_a = np.array([5400.0, 1800.0, -220.0])
    xyz_b = np.array([7200.0, -2600.0, -180.0])
    # Non-periodic sperm whale click trains (jittered ICI)
    t_em_a = np.cumsum(rng.uniform(0.55, 0.95, size=220)) + 20.0
    t_em_b = np.cumsum(rng.uniform(0.65, 1.15, size=180)) + 25.0
    t_em_a = t_em_a[t_em_a < 570.0]
    t_em_b = t_em_b[t_em_b < 570.0]

    da_ch = np.linalg.norm(pos - xyz_a[None, :], axis=1) / C_DEFAULT
    db_ch = np.linalg.norm(pos - xyz_b[None, :], axis=1) / C_DEFAULT
    clicks_syn = []
    for ci in range(7):
        noise = rng.normal(0.0, 0.0002, size=len(t_em_a))
        noise_b = rng.normal(0.0, 0.0002, size=len(t_em_b))
        # Also inject a +0.42s multipath echo of Whale A!
        echo_a = t_em_a + da_ch[ci] + 0.42
        arr = np.sort(np.concatenate([t_em_a + da_ch[ci] + noise, t_em_b + db_ch[ci] + noise_b, echo_a]))
        clicks_syn.append(arr)

    whales_real = localize_whales(clicks_syn, np.zeros(7), solver, decoy=False)
    whales_decoy = localize_whales(clicks_syn, np.zeros(7), solver, decoy=True)
    assert len(whales_real) == 2, f"Expected 2 unique whales (echo vetoed), got {len(whales_real)}"
    errs_3d = sorted(
        min(float(np.linalg.norm(w["xyz"] - xyz_a)), float(np.linalg.norm(w["xyz"] - xyz_b)))
        for w in whales_real
    )
    errs_2d = sorted(
        min(float(np.linalg.norm(w["xyz"][:2] - xyz_a[:2])), float(np.linalg.norm(w["xyz"][:2] - xyz_b[:2])))
        for w in whales_real
    )
    assert max(errs_2d) < 5.0 and max(errs_3d) < 15.0, f"Synthetic localization error too high: 2D={errs_2d}, 3D={errs_3d}"
    assert len(whales_decoy) == 0, f"Expected 0 decoy whales, got {len(whales_decoy)}"
    print(f"  [PASS] Test 2 & 3: 2D={errs_2d[0]:.2f}m/{errs_2d[1]:.2f}m, 3D={errs_3d[0]:.2f}m/{errs_3d[1]:.2f}m (echo vetoed); Decoy=0.", flush=True)

    # Test 4: Synthetic coupled 14-date LODO recovery + future-A failure + shift p < 0.025
    syn_rows = []
    rng4 = np.random.default_rng(123)
    for d_i in range(14):
        d_str = f"2023-12-{d_i+1:02d}"
        for k in range(15):
            db_prev = float(rng4.normal(0, 0.08))
            log_ici = float(rng4.normal(-0.2, 0.25))
            iqr_b = float(rng4.uniform(0.03, 0.15))
            da_v = float(np.clip(rng4.normal(0, 0.14), -0.5, 0.5))
            da_f = float(np.clip(rng4.normal(0, 0.14), -0.5, 0.5))
            y_v = float(np.clip(-0.25 * db_prev + 0.30 * da_v + rng4.normal(0, 0.05), -0.5, 0.5))
            syn_rows.append(
                {
                    "date": d_str,
                    "file": f"{d_str}--01-00-00.flac",
                    "t0": 20 + 10 * k,
                    "b_src": "A#0",
                    "a_src": "B#0",
                    "b_nch": 6,
                    "a_nch": 6,
                    "d_ab": 1800.0,
                    "y": y_v,
                    "db_prev": db_prev,
                    "log_ici_b": log_ici,
                    "iqr_b": iqr_b,
                    "da": da_v,
                    "da_fut": da_f,
                }
            )
    res_syn = score_full_suite(syn_rows, decoy_windows=0, lam=10.0, n_perm=199, n_boot=500, n_power_mc=20)
    assert res_syn["verdict"].startswith("PASS"), f"Synthetic positive control failed: {res_syn['verdict']} {res_syn['checks']}"
    print(
        f"  [PASS] Test 4: Synthetic 14-date coupled control PASSED (gain={res_syn['gain_lodo']:+.5f}, "
        f"p_shift={res_syn['p_shift']:.4f}, future={res_syn['future_placebo']['gain_future_matched']:+.5f}).",
        flush=True,
    )
    print("ALL SYNTHETIC SELF-TESTS PASSED.", flush=True)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="BMH-7 3D TDOA & 35-date blind pace-coupling pipeline.")
    ap.add_argument("--test", action="store_true", help="Run synthetic self-tests.")
    ap.add_argument("--calibrate", action="store_true", help="Run 3-site GPS speaker GT & dev checks.")
    ap.add_argument("--stream-clean", action="store_true", help="Stream, verify, cache, delete FLACs, and score.")
    ap.add_argument("--score-cache", action="store_true", help="Score cached reserved click files deterministically.")
    ap.add_argument("--meta-dir", type=Path, help="Directory with bottom_hydrophones.yaml & channels.yaml.")
    ap.add_argument("--dev-dir", type=Path, help="Directory with excluded dev/calibration FLACs.")
    ap.add_argument("--cache-dir", type=Path, help="Directory for compact click .npz caches.")
    ap.add_argument("--tmp-dir", type=Path, help="Temporary directory for streamed FLACs (deleted per file).")
    ap.add_argument("--out-json", type=Path, help="Optional path to write full JSON output.")
    ap.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parent / "bmh-3d-pace.sha256",
        help="Path to pinned SHA-256 manifest.",
    )
    args = ap.parse_args()

    if args.test:
        run_synthetic_tests()
        return

    manifest = load_manifest(args.manifest)

    if args.calibrate:
        if not args.meta_dir or not args.dev_dir:
            ap.error("--calibrate requires --meta-dir and --dev-dir")
        cal = run_calibrate(args.meta_dir, args.dev_dir, manifest)
        if args.out_json:
            args.out_json.parent.mkdir(parents=True, exist_ok=True)
            args.out_json.write_text(json.dumps(cal, indent=2), encoding="utf-8")
        return

    if args.stream_clean:
        if not args.meta_dir or not args.cache_dir:
            ap.error("--stream-clean requires --meta-dir and --cache-dir")
        tmp_dir = args.tmp_dir or (args.cache_dir / "_tmp_flac")
        reserved = reserved_flacs_from_manifest(manifest)
        stream_and_cache_reserved(reserved, manifest, args.cache_dir, tmp_dir)
        evaluate_reserved_cache(args.meta_dir, args.cache_dir, manifest, out_json=args.out_json)
        return

    if args.score_cache:
        if not args.meta_dir or not args.cache_dir:
            ap.error("--score-cache requires --meta-dir and --cache-dir")
        evaluate_reserved_cache(args.meta_dir, args.cache_dir, manifest, out_json=args.out_json)
        return

    ap.print_help()


if __name__ == "__main__":
    main()
