#!/usr/bin/env python3
"""Primary scorer for T-kalman-slow-click-3d (S-AEONL 2022+2024).

Disposable, strictly causal 3D Micro-Kalman tracker (TRIZ P26 + P27 + P34):
- Streams 125-s 4-ch slices into RAM via ffmpeg (zero raw audio saved).
- Exact lander.py 3D click detection & azel projection (numpy + scipy only).
- Zero listeners.csv peeking, zero post-onset lookahead, zero backward smoothing.
- Compares BOUT vs strictly disjoint within-recording bout-free CTRL windows.

Usage:
    python3 experiments/kalman-slow-click-3d/score.py --verify-pins
    python3 experiments/kalman-slow-click-3d/score.py --run --out <scratch_dir> --workers 6
    python3 experiments/kalman-slow-click-3d/score.py --score-jsonl <slices.jsonl>
"""
import argparse
import csv
import hashlib
import json
import math
import os
import subprocess
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

BASE_URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS = 16000
EDGE = 0.589
C = 1500.0
VERT = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float) * EDGE / (2 * np.sqrt(2))
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
DELTA = np.array([VERT[j] - VERT[i] for i, j in PAIRS])
PINV = np.linalg.pinv(DELTA)
SOS = butter(4, [2000, 7600], "band", fs=FS, output="sos").astype(np.float64)

# Frozen constants calibrated ONLY on quarantined 2023 DEV (AMAR700)
PRE_WIN = 55.0
PRE_GUARD = 0.5
POST_START = 2.0
POST_WIN = 55.0
PROMPT_WIN = 30.0
AWAY_MIN, AWAY_MAX = 15.0, 165.0
MULTIPATH_DT = 0.15
SELF_DESTRUCT_GAP = 20.0
R_AZ = 0.806
R_EL = 0.310
Q_A = 0.0015 ** 2
GATE_SIGMA = 4.0
BOOT_REPS = 4000
ALPHA_BONF = 0.025

PINS = {
    "experiments/slow-listeners/2022-bouts.csv": "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
    "experiments/slow-listeners/2024-bouts.csv": "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
    "experiments/slow-listeners/2022-recordings.csv": "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    "experiments/slow-listeners/2024-recordings.csv": "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
    "experiments/slow-listeners/sha256.csv": "4647af2fae44f05e04865f53831bd24008cd661a8fb8f6930593e328e3438468",
    "experiments/slow-listeners/array.json": "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_pins():
    for rel, expected in PINS.items():
        got = sha256_file(os.path.join(REPO, rel))
        if got != expected:
            raise RuntimeError(f"SHA-256 mismatch for {rel}: got {got}, expected {expected}")
    msha_path = os.path.join(HERE, "manifest_pin.txt")
    if os.path.exists(msha_path):
        expected_m = open(msha_path, encoding="utf-8").read().strip().split()[0]
        got_m = sha256_file(os.path.join(HERE, "manifest.csv"))
        if got_m != expected_m:
            raise RuntimeError(f"SHA-256 mismatch for manifest.csv: got {got_m}, expected {expected_m}")
    else:
        raise RuntimeError("Missing manifest_pin.txt")


def turn(x):
    return (x + 180.0) % 360.0 - 180.0


def detect_clicks(x, t_offset, cal):
    """Exact lander.py detect() + usable() + directions(snr=11.8) + azel()."""
    y = np.stack([sosfilt(SOS, x[c].astype(np.float64)).astype(np.float32) for c in range(4)])
    p = (y ** 2).sum(axis=0)
    e = np.convolve(p, np.ones(8, np.float32) / 8.0, mode="same")
    nb = len(e) // FS + 1
    nf = np.array([np.median(e[k * FS:(k + 1) * FS][::8]) if len(e[k * FS:(k + 1) * FS]) > 100 else np.inf for k in range(nb)])
    nf[nf <= 0] = np.inf

    thr = 15.0
    mind = int(0.008 * FS)
    h, maxlag = 48, 9
    cand = np.flatnonzero((e[1:-1] > thr * nf[np.arange(1, len(e) - 1) // FS]) & (e[1:-1] >= e[:-2]) & (e[1:-1] > e[2:])) + 1
    pk = []
    last = -10**9
    lastv = 0.0
    for idx in cand:
        v = float(e[idx])
        if idx - last < mind:
            if v > lastv:
                pk[-1] = idx
                last = idx
                lastv = v
        else:
            pk.append(idx)
            last = idx
            lastv = v
    pk = np.array(pk, dtype=np.int64)
    pk = pk[(pk > h + maxlag + 2) & (pk <= y.shape[1] - 3 * h // 2)]
    if len(pk) == 0:
        return np.zeros((0, 5), dtype=np.float32)

    n = 2 * h
    seg = y[:, pk[:, None] + np.arange(-h // 2, n - h // 2)[None]] * np.hanning(n).astype("f4")[None, None]
    nfft = 256
    spec = np.fft.rfft(seg, nfft, axis=2)
    en = np.sqrt((seg ** 2).sum(2))
    tau = np.zeros((len(pk), 6))
    cc = np.zeros((len(pk), 6))
    ang = np.arange(spec.shape[2]) * 2 * np.pi / nfft
    off = np.arange(-16, 17) / 16
    wgt = np.full(len(ang), 2.0)
    wgt[0] = wgt[-1] = 1
    row = np.arange(len(pk))
    for k, (i, j) in enumerate(PAIRS):
        cross = spec[j] * np.conj(spec[i])
        r = np.fft.irfft(cross, nfft, axis=1)
        r = np.concatenate([r[:, -maxlag:], r[:, :maxlag + 1]], 1)
        m0 = r.argmax(1) - maxlag
        rr = (cross * np.exp(1j * ang[None] * m0[:, None]) * wgt[None]) @ np.exp(1j * np.outer(ang, off))
        rr = rr.real / nfft
        m = rr.argmax(1)
        q = np.clip(m, 1, len(off) - 2)
        a, b, d = rr[row, q - 1], rr[row, q], rr[row, q + 1]
        den = a - 2 * b + d
        dl = np.where(np.abs(den) > 1e-20, 0.5 * (a - d) / np.where(den == 0, 1, den), 0).clip(-1, 1)
        tau[:, k] = m0 + off[q] + dl / 16
        cc[:, k] = rr[row, m] / (en[i] * en[j] + 1e-30)

    s = -(tau / FS) @ PINV.T
    res = np.sqrt(((tau / FS + s @ DELTA.T) ** 2).mean(1)) * FS
    snr = 10.0 * np.log10(e[pk] / nf[pk // FS])
    cc_min = cc.min(1)
    pw = (np.abs(spec) ** 2).sum(0)
    fq = np.fft.rfftfreq(nfft, 1 / FS)
    g_fq = (fq >= 2000) & (fq <= 7600)
    pw, fq = pw[:, g_fq], fq[g_fq]
    low = pw[:, fq < 4000].sum(1) / (pw.sum(1) + 1e-30)

    s_vec = s * C
    m_u = np.linalg.norm(s_vec, axis=1)
    ok_u = (res < 0.5) & (m_u > 0.4) & (m_u < 1.6) & (cc_min > 0.35)
    s_vec, snr, pk, cc_min, low = s_vec[ok_u], snr[ok_u], pk[ok_u], cc_min[ok_u], low[ok_u]
    if len(s_vec) == 0:
        return np.zeros((0, 5), dtype=np.float32)

    v = s_vec.astype(float) @ cal["T"].T
    nv = np.linalg.norm(v, axis=1)
    ok_d = (np.abs(nv - 1.0) < 0.12) & (snr > 11.8) & (cc_min > 0.4)
    if not ok_d.any():
        return np.zeros((0, 5), dtype=np.float32)
    u = v[ok_d] / nv[ok_d, None]

    up = cal["up"]
    a_ax = np.cross(up, [1, 0, 0]) if abs(up[0]) < 0.9 else np.cross(up, [0, 1, 0])
    a_ax /= np.linalg.norm(a_ax)
    b_ax = np.cross(up, a_ax)
    az = np.degrees(np.arctan2(u @ b_ax, u @ a_ax))
    el = np.degrees(np.arcsin(np.clip(u @ up, -1.0, 1.0)))
    t_abs = t_offset + pk[ok_d] / FS
    return np.column_stack([t_abs, az, el, snr[ok_d], low[ok_d]]).astype(np.float32)


def collapse_multipath(ts, azs, els, snrs, min_dt=MULTIPATH_DT):
    """Keep highest-SNR click within min_dt so immediate echoes don't contaminate velocity."""
    if len(ts) <= 1:
        return ts, azs, els, snrs
    order = np.argsort(ts)
    ts, azs, els, snrs = ts[order], azs[order], els[order], snrs[order]
    keep = [0]
    for i in range(1, len(ts)):
        if ts[i] - ts[keep[-1]] < min_dt:
            if snrs[i] > snrs[keep[-1]]:
                keep[-1] = i
        else:
            keep.append(i)
    k = np.array(keep, dtype=np.int64)
    return ts[k], azs[k], els[k], snrs[k]


def modal_elevation(els, half_width=6.0):
    if len(els) == 0:
        return 0.0
    g = np.arange(-90.0, 91.0, 1.0)
    c = (np.abs(els[:, None] - g[None, :]) < half_width).sum(axis=0)
    el_c = float(g[c.argmax()])
    sel = np.abs(els - el_c) < half_width
    return float(np.median(els[sel]))


def cv_kf_run(ts, zs, R, q_a=Q_A, gate_sigma=GATE_SIGMA, x_init=None, P_init=None, t_init=None):
    """Strictly forward 2-state constant-velocity Kalman filter (pos, vel in deg/s)."""
    n = len(ts)
    if n == 0:
        return t_init, x_init, P_init, np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0), np.zeros(0)
    if x_init is None:
        t_cur = float(ts[0])
        x = np.array([float(zs[0]), 0.0], dtype=float)
        P = np.array([[max(R * 4.0, 4.0), 0.0], [0.0, (2.0 / 60.0) ** 2]], dtype=float)
        start_i = 1
        t_out, z_out, nu_out, S_out, zn_out = [t_cur], [float(zs[0])], [0.0], [R], [0.0]
    else:
        t_cur = float(t_init)
        x = x_init.copy()
        P = P_init.copy()
        start_i = 0
        t_out, z_out, nu_out, S_out, zn_out = [], [], [], [], []

    for i in range(start_i, n):
        dt = float(ts[i]) - t_cur
        if dt < 0.0:
            continue
        F = np.array([[1.0, dt], [0.0, 1.0]])
        Q = q_a * np.array([[0.25 * dt**4, 0.5 * dt**3], [0.5 * dt**3, dt**2]])
        x_p = F @ x
        P_p = F @ P @ F.T + Q
        S = float(P_p[0, 0] + R)
        nu = float(zs[i] - x_p[0])
        zn = nu / math.sqrt(S)
        if abs(zn) > gate_sigma:
            continue
        K = P_p[:, 0] / S
        t_out.append(float(ts[i]))
        z_out.append(float(zs[i]))
        nu_out.append(nu)
        S_out.append(S)
        zn_out.append(zn)
        x = x_p + K * nu
        P = (np.eye(2) - np.outer(K, [1.0, 0.0])) @ P_p
        t_cur = float(ts[i])

    return (
        t_cur, x, P,
        np.array(t_out), np.array(z_out), np.array(nu_out), np.array(S_out), np.array(zn_out),
    )


def discover_pre_listeners(t, az, el, snr, t_anchor, caller_az):
    """Strictly causal discovery on [t_anchor-PRE_WIN, t_anchor-PRE_GUARD] ONLY."""
    m = (t >= t_anchor - PRE_WIN) & (t <= t_anchor - PRE_GUARD)
    m &= (np.abs(turn(az - caller_az)) >= AWAY_MIN) & (np.abs(turn(az - caller_az)) <= AWAY_MAX)
    tp, azp, elp, snrp = t[m], az[m], el[m], snr[m]
    if len(tp) < 12:
        return []
    g = np.arange(-180.0, 180.0, 1.0)
    counts = (np.abs(turn(azp[:, None] - g[None, :])) < 6.0).sum(axis=0)
    streams = []
    while counts.max() >= 12:
        c = float(g[counts.argmax()])
        sel = np.abs(turn(azp - c)) < 6.0
        ts, azs, els, snrs = tp[sel], azp[sel], elp[sel], snrp[sel]
        el0 = modal_elevation(els, half_width=6.0)
        me = np.abs(els - el0) < 6.0
        ts, azs, els, snrs = ts[me], azs[me], els[me], snrs[me]
        ts, azs, els, snrs = collapse_multipath(ts, azs, els, snrs, MULTIPATH_DT)

        d = np.diff(ts) if len(ts) > 1 else np.zeros(0)
        reg = int(((d > 0.25) & (d < 1.6)).sum())
        max_gap = float(d.max()) if len(d) else 999.0
        med_ici = float(np.median(d)) if len(d) else 0.0
        if len(ts) >= 12 and reg >= 8 and med_ici >= 0.20 and max_gap <= 20.0:
            az0 = c + float(np.median(turn(azs - c)))
            streams.append({
                "az_center": az0,
                "el_center": el0,
                "t_pre": ts,
                "az_pre": az0 + turn(azs - az0),
                "el_pre": els,
                "snr_pre": snrs,
                "med_ici": med_ici,
            })
        counts[np.abs(turn(g - c)) < 13.0] = 0
    return streams


def freeze_pre_state(st, R_az=R_AZ, R_el=R_EL, q_a=Q_A):
    """Fit strictly causal pre-onset KF state; returns None if <10 gated clicks."""
    t_f, x_az, P_az, tk_p, zk_p, _, _, _ = cv_kf_run(st["t_pre"], st["az_pre"], R_az, q_a)
    t_fe, x_el, P_el, tk_pe, zk_pe, _, _, _ = cv_kf_run(st["t_pre"], st["el_pre"], R_el, q_a)
    if len(tk_p) < 10 or len(tk_pe) < 10:
        return None
    return {
        "t_f": t_f, "x_az": x_az, "P_az": P_az,
        "t_fe": t_fe, "x_el": x_el, "P_el": P_el,
        "n_pre": int(len(tk_p)),
    }


def track_one_listener(t, az, el, snr, t_anchor, caller_az, st, R_az=R_AZ, R_el=R_EL, q_a=Q_A):
    """Run disposable forward-only 3D micro-Kalman tracker for one pre-onset stream."""
    pre = freeze_pre_state(st, R_az=R_az, R_el=R_el, q_a=q_a)
    if pre is None:
        return None
    t_f, x_az, P_az = pre["t_f"], pre["x_az"], pre["P_az"]
    t_fe, x_el, P_el = pre["t_fe"], pre["x_el"], pre["P_el"]
    az0 = st["az_center"]
    d_az_caller = float(turn(caller_az - az0))
    side = 1.0 if d_az_caller > 0 else -1.0

    # Strictly forward post-onset slice
    mp = (t >= t_anchor + POST_START) & (t <= t_anchor + POST_WIN)
    order = np.argsort(t[mp])
    tp = t[mp][order]
    azp = az0 + turn(az[mp][order] - az0)
    elp = el[mp][order]
    snrp = snr[mp][order]

    az_ext = x_az[0] + x_az[1] * (tp - t_f)
    el_ext = x_el[0] + x_el[1] * (tp - t_fe)
    near = (np.abs(azp - az_ext) < 8.0) & (np.abs(elp - el_ext) < 6.0)
    tp, azp, elp, snrp = tp[near], azp[near], elp[near], snrp[near]
    tp, azp, elp, snrp = collapse_multipath(tp, azp, elp, snrp, MULTIPATH_DT)

    # P34 self-destruct on gap > SELF_DESTRUCT_GAP
    kept_t, kept_az, kept_el = [], [], []
    last_t = t_f
    destructed = False
    for ti, ai, ei in zip(tp, azp, elp):
        if ti - last_t > SELF_DESTRUCT_GAP:
            destructed = True
            break
        kept_t.append(float(ti))
        kept_az.append(float(ai))
        kept_el.append(float(ei))
        last_t = float(ti)
    kept_t = np.array(kept_t)
    kept_az = np.array(kept_az)
    kept_el = np.array(kept_el)

    base = {
        "az0": round(az0, 2),
        "el0": round(st["el_center"], 2),
        "abs_daz": round(abs(d_az_caller), 2),
        "side": int(side),
        "n_pre": pre["n_pre"],
        "n_post": int(len(kept_t)),
        "destructed": int(destructed),
        "active": 0,
        "has_pr30": 0,
        "dv_el_kf": float("nan"),
        "dv_el_ol": float("nan"),
        "z_pr30": float("nan"),
        "dv_az_kf": float("nan"),
        "dv_az_ol": float("nan"),
        "v_pre_az": round(float(x_az[1] * 60.0), 4),
        "v_pre_el": round(float(x_el[1] * 60.0), 4),
        "med_ici": round(st["med_ici"], 4),
    }
    if len(kept_t) < 5:
        return base

    _, x_az_post, _, t_cl, z_cl, _, _, zn_cl = cv_kf_run(
        kept_t, kept_az, R_az, q_a, GATE_SIGMA, x_init=x_az, P_init=P_az, t_init=t_f
    )
    _, x_el_post, _, t_cle, z_cle, _, _, _ = cv_kf_run(
        kept_t, kept_el, R_el, q_a, GATE_SIGMA, x_init=x_el, P_init=P_el, t_init=t_fe
    )
    if len(t_cl) < 5 or len(t_cle) < 5:
        base["destructed"] = 1
        base["n_post"] = int(min(len(t_cl), len(t_cle)))
        return base

    tau_m = np.maximum(t_cl - t_anchor, 0.0) / 60.0
    res_az_ol = z_cl - (x_az[0] + x_az[1] * (t_cl - t_f))
    dv_az_ol = float((tau_m @ res_az_ol) / max(float(tau_m @ tau_m), 1e-9)) * side
    dv_az_kf = float((x_az_post[1] - x_az[1]) * 60.0) * side

    tau_e = np.maximum(t_cle - t_anchor, 0.0) / 60.0
    res_el_ol = z_cle - (x_el[0] + x_el[1] * (t_cle - t_fe))
    dv_el_ol = float((tau_e @ res_el_ol) / max(float(tau_e @ tau_e), 1e-9))
    dv_el_kf = float((x_el_post[1] - x_el[1]) * 60.0)

    pr_m = (t_cl >= t_anchor + POST_START) & (t_cl <= t_anchor + PROMPT_WIN)
    has_pr = int(pr_m.sum() >= 3)
    z_pr30 = float(np.mean(zn_cl[pr_m])) * side if has_pr else float("nan")

    base.update({
        "n_post": int(len(t_cl)),
        "active": 1,
        "has_pr30": has_pr,
        "dv_el_kf": dv_el_kf,
        "dv_el_ol": dv_el_ol,
        "z_pr30": z_pr30,
        "dv_az_kf": dv_az_kf,
        "dv_az_ol": dv_az_ol,
    })
    return base


def analyze_slice(clicks, t_anchor, caller_az):
    """Run full disposable causal 3D tracker on an array (N, 5): [t, az, el, snr, low]."""
    if len(clicks) == 0:
        return []
    t = clicks[:, 0].astype(float)
    az = clicks[:, 1].astype(float)
    el = clicks[:, 2].astype(float)
    snr = clicks[:, 3].astype(float)
    streams = discover_pre_listeners(t, az, el, snr, float(t_anchor), float(caller_az))
    out = []
    for st in streams:
        r = track_one_listener(t, az, el, snr, float(t_anchor), float(caller_az), st)
        if r is not None:
            out.append(r)
    return out


def fetch_and_detect(row, cal, retries=3):
    url = BASE_URL + row["gcs_path"]
    cmd = [
        "ffmpeg", "-v", "error",
        "-ss", row["slice_start"],
        "-t", row["slice_dur"],
        "-i", url,
        "-f", "f32le", "-acodec", "pcm_f32le", "-",
    ]
    last_err = None
    for attempt in range(retries):
        try:
            raw = subprocess.check_output(cmd, timeout=150)
            x = np.frombuffer(raw, dtype=np.float32)
            n4 = (len(x) // 4) * 4
            if n4 < 4 * FS * 60:
                raise RuntimeError(f"Short decode: {n4 // 4} frames")
            x = x[:n4].reshape(-1, 4).T
            clicks = detect_clicks(x, float(row["slice_start"]), cal)
            return clicks
        except Exception as e:
            last_err = e
            time.sleep(2 ** attempt)
    raise last_err


def week_bootstrap_contrast(tracks, key, reps=BOOT_REPS, seed=20261229, alpha=ALPHA_BONF):
    """ISO-week cluster bootstrap for mean(key | BOUT) - mean(key | CTRL)."""
    bout = [r for r in tracks if r["kind"] == "BOUT" and math.isfinite(r[key])]
    ctrl = [r for r in tracks if r["kind"] == "CTRL" and math.isfinite(r[key])]
    if len(bout) == 0 or len(ctrl) == 0:
        return {"n_bout": len(bout), "n_ctrl": len(ctrl), "n_weeks": 0, "diff": float("nan"), "ci_lo": float("nan"), "ci_hi": float("nan"), "p": float("nan")}
    weeks = sorted({r["iso_week"] for r in bout} | {r["iso_week"] for r in ctrl})
    widx = {w: i for i, w in enumerate(weeks)}
    nw = len(weeks)
    sb = np.zeros(nw)
    nb = np.zeros(nw)
    sc = np.zeros(nw)
    nc = np.zeros(nw)
    for r in bout:
        i = widx[r["iso_week"]]
        sb[i] += r[key]
        nb[i] += 1.0
    for r in ctrl:
        i = widx[r["iso_week"]]
        sc[i] += r[key]
        nc[i] += 1.0

    mb_obs = sb.sum() / nb.sum()
    mc_obs = sc.sum() / nc.sum()
    diff_obs = float(mb_obs - mc_obs)

    rng = np.random.default_rng(seed)
    idx = rng.integers(0, nw, size=(reps, nw))
    b_nb = nb[idx].sum(axis=1)
    b_nc = nc[idx].sum(axis=1)
    ok = (b_nb > 0) & (b_nc > 0)
    diffs = (sb[idx].sum(axis=1)[ok] / b_nb[ok]) - (sc[idx].sum(axis=1)[ok] / b_nc[ok])

    lo_q = 100.0 * (alpha / 2.0)
    hi_q = 100.0 * (1.0 - alpha / 2.0)
    ci_lo, ci_hi = np.percentile(diffs, [lo_q, hi_q])
    p_lo = (1.0 + np.sum(diffs <= 0.0)) / (1.0 + len(diffs))
    p_hi = (1.0 + np.sum(diffs >= 0.0)) / (1.0 + len(diffs))
    p_two = float(min(1.0, 2.0 * min(p_lo, p_hi)))

    # Equal-week mean (secondary S3)
    both = (nb > 0) & (nc > 0)
    eq_wk = float(np.mean((sb[both] / nb[both]) - (sc[both] / nc[both]))) if both.any() else float("nan")
    return {
        "n_bout": len(bout),
        "n_ctrl": len(ctrl),
        "n_weeks": nw,
        "n_paired_weeks": int(both.sum()),
        "mean_bout": float(mb_obs),
        "mean_ctrl": float(mc_obs),
        "diff": diff_obs,
        "ci_lo": float(ci_lo),
        "ci_hi": float(ci_hi),
        "p": p_two,
        "eq_week_diff": eq_wk,
    }


def evaluate_manifest_results(tracks):
    act = [r for r in tracks if r["active"] == 1]
    pr = [r for r in act if r["has_pr30"] == 1]

    q1 = week_bootstrap_contrast(act, "dv_el_kf")
    q1_22 = week_bootstrap_contrast([r for r in act if r["season"] == "2022"], "dv_el_kf", reps=1000, seed=22)
    q1_24 = week_bootstrap_contrast([r for r in act if r["season"] == "2024"], "dv_el_kf", reps=1000, seed=24)

    q2 = week_bootstrap_contrast(pr, "z_pr30")
    q2_22 = week_bootstrap_contrast([r for r in pr if r["season"] == "2022"], "z_pr30", reps=1000, seed=122)
    q2_24 = week_bootstrap_contrast([r for r in pr if r["season"] == "2024"], "z_pr30", reps=1000, seed=124)

    # Verdicts
    if q1["n_bout"] < 120 or q1["n_ctrl"] < 100 or q1["n_weeks"] < 25:
        v_q1 = "UNDERPOWERED"
    elif (
        abs(q1["diff"]) >= 0.25
        and (q1["ci_lo"] > 0.0 or q1["ci_hi"] < 0.0)
        and q1["p"] <= ALPHA_BONF
        and math.isfinite(q1_22["diff"]) and math.isfinite(q1_24["diff"])
        and (q1_22["diff"] * q1_24["diff"] > 0.0)
    ):
        v_q1 = "HELD"
    else:
        v_q1 = "NOT_HELD"

    if q2["n_bout"] < 120 or q2["n_ctrl"] < 100 or q2["n_weeks"] < 25:
        v_q2 = "UNDERPOWERED"
    elif (
        (q2["ci_lo"] > 0.0 or q2["ci_hi"] < 0.0)
        and q2["p"] <= ALPHA_BONF
        and math.isfinite(q2_22["diff"]) and math.isfinite(q2_24["diff"])
        and (q2_22["diff"] * q2_24["diff"] > 0.0)
    ):
        v_q2 = "HELD"
    else:
        v_q2 = "NOT_HELD"

    # Secondary metrics
    s1_el_ol = week_bootstrap_contrast(act, "dv_el_ol", reps=2000, seed=301)
    s1_az_ol = week_bootstrap_contrast(act, "dv_az_ol", reps=2000, seed=302)
    s1_az_kf = week_bootstrap_contrast(act, "dv_az_kf", reps=2000, seed=303)
    s2_sil = week_bootstrap_contrast([dict(r, sil=1.0 - r["active"]) for r in tracks], "sil", reps=2000, seed=304)
    s2_dest = week_bootstrap_contrast([dict(r, dest=float(r["destructed"])) for r in tracks], "dest", reps=2000, seed=305)
    clear_act = [r for r in act if r["kind"] == "CTRL" or (r["bout_scatter"] < 0.05 and r["bout_clicks"] >= 7)]
    s3_q1_clear = week_bootstrap_contrast(clear_act, "dv_el_kf", reps=2000, seed=306)
    close_pr = [r for r in pr if r["abs_daz"] <= 60.0]
    s3_q2_close = week_bootstrap_contrast(close_pr, "z_pr30", reps=2000, seed=307)

    return {
        "verdicts": {"Q1": v_q1, "Q2": v_q2},
        "Q1_dv_el_kf": q1, "Q1_2022": q1_22, "Q1_2024": q1_24,
        "Q2_z_pr30": q2, "Q2_2022": q2_22, "Q2_2024": q2_24,
        "S1_dv_el_ol": s1_el_ol, "S1_dv_az_ol": s1_az_ol, "S1_dv_az_kf": s1_az_kf,
        "S2_silence_rate": s2_sil, "S2_destruct_rate": s2_dest,
        "S3_Q1_clear_bouts": s3_q1_clear, "S3_Q2_close_15_60": s3_q2_close,
    }


def write_outputs(summary, tracks):
    with open(os.path.join(HERE, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    fields = [
        "row_id", "season", "recording", "iso_week", "kind", "t_anchor", "caller_az",
        "bout_clicks", "bout_scatter", "az0", "el0", "abs_daz", "side",
        "n_pre", "n_post", "destructed", "active", "has_pr30",
        "dv_el_kf", "dv_el_ol", "z_pr30", "dv_az_kf", "dv_az_ol", "v_pre_az", "v_pre_el", "med_ici",
    ]
    with open(os.path.join(HERE, "tracks.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in tracks:
            row = {}
            for k in fields:
                v = r.get(k, "")
                if isinstance(v, float) and math.isfinite(v):
                    row[k] = f"{v:.6f}"
                elif isinstance(v, float):
                    row[k] = "nan"
                else:
                    row[k] = v
            w.writerow(row)

    q1, q2 = summary["Q1_dv_el_kf"], summary["Q2_z_pr30"]
    lines = [
        "=== T-kalman-slow-click-3d (S-AEONL 2022+2024) ===",
        f"Total pre-onset causal streams: {len(tracks)} (active={sum(r['active'] for r in tracks)}, prompt={sum(r['has_pr30'] for r in tracks)})",
        f"Q1 (dV_el_kf, deg/min): {summary['verdicts']['Q1']} | diff={q1['diff']:+.4f} 97.5% CI [{q1['ci_lo']:+.4f}, {q1['ci_hi']:+.4f}] p={q1['p']:.4f} | BOUT={q1['n_bout']} ({q1['mean_bout']:+.4f}), CTRL={q1['n_ctrl']} ({q1['mean_ctrl']:+.4f}), wks={q1['n_weeks']}",
        f"  2022: diff={summary['Q1_2022']['diff']:+.4f} (nB={summary['Q1_2022']['n_bout']}, nC={summary['Q1_2022']['n_ctrl']}) | 2024: diff={summary['Q1_2024']['diff']:+.4f} (nB={summary['Q1_2024']['n_bout']}, nC={summary['Q1_2024']['n_ctrl']})",
        f"Q2 (Z_pr30, signed):    {summary['verdicts']['Q2']} | diff={q2['diff']:+.4f} 97.5% CI [{q2['ci_lo']:+.4f}, {q2['ci_hi']:+.4f}] p={q2['p']:.4f} | BOUT={q2['n_bout']} ({q2['mean_bout']:+.4f}), CTRL={q2['n_ctrl']} ({q2['mean_ctrl']:+.4f}), wks={q2['n_weeks']}",
        f"  2022: diff={summary['Q2_2022']['diff']:+.4f} (nB={summary['Q2_2022']['n_bout']}, nC={summary['Q2_2022']['n_ctrl']}) | 2024: diff={summary['Q2_2024']['diff']:+.4f} (nB={summary['Q2_2024']['n_bout']}, nC={summary['Q2_2024']['n_ctrl']})",
        f"S1 dV_el_ol: {summary['S1_dv_el_ol']['diff']:+.4f} (p={summary['S1_dv_el_ol']['p']:.4f}) | dV_az_ol: {summary['S1_dv_az_ol']['diff']:+.4f} | dV_az_kf: {summary['S1_dv_az_kf']['diff']:+.4f}",
        f"S2 silence: {summary['S2_silence_rate']['diff']:+.4f} (p={summary['S2_silence_rate']['p']:.4f}) | destruct: {summary['S2_destruct_rate']['diff']:+.4f} (p={summary['S2_destruct_rate']['p']:.4f})",
        f"S3 Q1 clear bouts: {summary['S3_Q1_clear_bouts']['diff']:+.4f} (p={summary['S3_Q1_clear_bouts']['p']:.4f}) | Q2 close 15-60 deg: {summary['S3_Q2_close_15_60']['diff']:+.4f} (p={summary['S3_Q2_close_15_60']['p']:.4f})",
    ]
    txt = "\n".join(lines) + "\n"
    with open(os.path.join(HERE, "results.txt"), "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt)


def score_from_jsonl(jsonl_path):
    tracks = []
    n_rows = 0
    n_fail = 0
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            n_rows += 1
            if not rec.get("ok"):
                n_fail += 1
                continue
            for tr in rec["tracks"]:
                tr.update({
                    "row_id": rec["row_id"],
                    "season": rec["season"],
                    "recording": rec["recording"],
                    "iso_week": rec["iso_week"],
                    "kind": rec["kind"],
                    "t_anchor": float(rec["t_anchor"]),
                    "caller_az": float(rec["caller_az"]),
                    "bout_clicks": int(rec["bout_clicks"]),
                    "bout_scatter": float(rec["bout_scatter"]) if rec["bout_scatter"] != "nan" else float("nan"),
                })
                tracks.append(tr)
    print(f"Loaded {n_rows} manifest rows ({n_fail} failed), {len(tracks)} causal pre-onset streams")
    summary = evaluate_manifest_results(tracks)
    summary["manifest_rows_done"] = n_rows
    summary["manifest_rows_failed"] = n_fail
    write_outputs(summary, tracks)


def run_stream(out_dir, workers):
    verify_pins()
    os.makedirs(out_dir, exist_ok=True)
    jsonl_path = os.path.join(out_dir, "slices.jsonl")
    done_ids = set()
    if os.path.exists(jsonl_path):
        with open(jsonl_path, encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                if rec.get("ok"):
                    done_ids.add(rec["row_id"])

    with open(os.path.join(HERE, "manifest.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    todo = [r for r in rows if r["row_id"] not in done_ids]
    print(f"Manifest: {len(rows)} rows total, {len(done_ids)} already OK, {len(todo)} remaining (workers={workers})")

    cal_all = json.load(open(os.path.join(REPO, "experiments/slow-listeners/array.json"), encoding="utf-8"))
    cals = {yr: {k: np.array(v, dtype=float) for k, v in cal_all[yr].items()} for yr in ("2022", "2024")}

    t_start = time.time()
    n_done = len(done_ids)
    n_fail = 0
    with open(jsonl_path, "a", encoding="utf-8") as fout:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(fetch_and_detect, r, cals[r["season"]]): r for r in todo}
            for fut in as_completed(futs):
                r = futs[fut]
                n_done += 1
                try:
                    clicks = fut.result()
                    trs = analyze_slice(clicks, float(r["t_anchor"]), float(r["caller_az"]))
                    out_obj = {
                        "ok": True,
                        "row_id": r["row_id"],
                        "season": r["season"],
                        "recording": r["recording"],
                        "iso_week": r["iso_week"],
                        "kind": r["kind"],
                        "t_anchor": r["t_anchor"],
                        "caller_az": r["caller_az"],
                        "bout_clicks": r["bout_clicks"],
                        "bout_scatter": r["bout_scatter"],
                        "n_clicks": int(len(clicks)),
                        "tracks": trs,
                    }
                except Exception as e:
                    n_fail += 1
                    out_obj = {"ok": False, "row_id": r["row_id"], "err": str(e)}
                fout.write(json.dumps(out_obj) + "\n")
                fout.flush()
                if n_done % 25 == 0 or n_done == len(rows):
                    el = time.time() - t_start
                    rate = (n_done - len(done_ids)) / max(el, 1e-6)
                    print(f"  [{n_done:3d}/{len(rows)}] fails={n_fail} elapsed={el:.1f}s ({rate:.2f} slices/s)", flush=True)

    score_from_jsonl(jsonl_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify-pins", action="store_true")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--out", default="")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--score-jsonl", default="")
    args = ap.parse_args()

    if args.verify_pins:
        verify_pins()
        print("ALL PINS VERIFIED")
    elif args.run:
        if not args.out:
            raise ValueError("--out is required with --run")
        run_stream(args.out, args.workers)
    elif args.score_jsonl:
        score_from_jsonl(args.score_jsonl)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
