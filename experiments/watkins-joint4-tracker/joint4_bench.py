#!/usr/bin/env python3
"""Watkins 4-channel physical duplicate witness (v2) and joint 4-channel 3D TDOA tracker benchmark.

Self-contained benchmark on pinned 4-channel Watkins S63W audio (39 groups, 156 FLACs, 9 dates),
importing only the baseline pairwise separator from `experiments/watkins-masters/separate.py`.

Part 1 -- Witness v2 (`classify_zero_shift_v2`):
  Fixes the faint/absent-W2 vulnerability identified in the #3021 review by masking leader p's own
  p0 arrival (+-2.5 ms) on channels C and D, testing the zero-shift leader bearing (mc_p, md_p)
  with adaptive per-click PHAT z-score + C-D waveform coherence, comparing against two symmetric
  placebos (pre-p0 mirror and off-bearing shift), and excluding residual -lag leader leakage from F.
  Calibrated adversarially on planted S2b_u_collide_4ch at 1.00x, 0.25x, AND 0.00x C-D amplitude
  plus a zero-circularity real-audio mismatched-whale bearing negative control.

Part 2 -- Joint 4-Channel 3D TDOA Separator (`joint4_v6`) vs Pairwise Baseline (`V0_base`):
  Evaluates directly on unfiltered raw 4-channel audio (zero catalog pre-cleaning) and an equal-SNR
  7-scenario planted 4-channel synthetic suite (S1a_p1_louder, S1c_ref_echo, S1d_4ch_echo,
  S2_close_2w, S2b_1.00x, S2b_0.25x, and S2b_0.00x 2-ch-only decoy test). Includes incommensurate
  shifted-null false tracks (+23.137 s, +47.319 s, non-multiples of 1/60 s and 1/50 s per #456),
  residual pairwise ghost_50 comparison, #456 leave-one-channel-out 3D bearing separation, and
  #2846-style 5-click ordinary-train continuity diagnostics against independent separate.py(ch2, ch3).

Usage:
    python3 -I joint4_bench.py AUDIO_DIR --repo-root . --role evaluation --workers 8
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf
from scipy.fft import ifft, next_fast_len, rfft
from scipy.signal import find_peaks

FS = 40000
MAXLAG_4CH = 0.065
MAXLAG_J4 = 0.060
U_TOL_COLL_S = 0.0005
U_TOL_GHOST_S = 0.0008
LAG_MIN_S = 0.0020
LAG_MAX_S = 0.0600
MASK_HW_S = 0.0025
HIT_HW_S = 0.0006
COH_MIN = 0.35
Z_LDR_MIN = 7.0
Z_CLICK_MIN = 5.0
H_CLICK_MIN = 0.06
SHIFT_C_S = 23.137   # Incommensurate with 1/60 s and 1/50 s mains periods (#456)
SHIFT_D_S = 47.319
COH_HW_J4 = int(round(0.0010 * FS))  # +-1 ms (81 samples at 40 kHz)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest_and_groups(exp_dir: Path, role: str):
    sha_map: dict[str, str] = {}
    for line in (exp_dir / "inputs.sha256").read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        sha_map[parts[1]] = parts[0].lower()

    want = (
        {"reused_s63w", "fresh_1972"}
        if role == "evaluation"
        else ({"development", "reused_s63w", "fresh_1972"} if role == "all" else {role})
    )
    groups = []
    for line in (exp_dir / "groups.txt").read_text().splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        g_role, gid, date, tape = parts[0], parts[1], parts[2], parts[3]
        if g_role not in want:
            continue
        groups.append(dict(role=g_role, gid=gid, date=date, tape=tape, stems=parts[4:8]))
    return groups, sha_map


def load_4ch_verified(audio_dir: Path, stems: list[str], sha_map: dict[str, str]) -> list[np.ndarray]:
    xs = []
    for st in stems:
        fn = f"{st}.flac"
        p = audio_dir / fn
        if not p.exists():
            raise FileNotFoundError(f"Missing pinned FLAC: {p}")
        got = sha256_file(p)
        exp = sha_map[fn]
        if got != exp:
            raise ValueError(f"SHA-256 mismatch for {fn}: expected {exp}, got {got}")
        x, _sr = sf.read(p, always_2d=True)
        # Always read at nominal 40,000 Hz (ignoring erroneous 43,900 Hz header on 90039002.flac)
        xs.append(x[:, 0].astype(np.float64) * 32768.0)
    n = min(len(x) for x in xs)
    return [x[:n] for x in xs]


# ---- Waveform Coherence, Mains-Hum Comb, & GCC-PHAT Primitives ----

def pair_coh(ba: np.ndarray, bb: np.ndarray, ta_s: float, tb_s: float, fs: int = FS) -> float:
    """Normalized max-abs cross-correlation between ba at ta_s and bb around tb_s (+-0.5 ms)."""
    pre, post, hw = int(0.001 * fs), int(0.003 * fs), int(0.0005 * fs)
    pa, pb = int(round(ta_s * fs)), int(round(tb_s * fs))
    if pa - pre < 0 or pa + post > len(ba) or pb - pre - hw < 0 or pb + post + hw > len(bb):
        return 0.0
    a = ba[pa - pre:pa + post].astype(np.float64)
    seg = bb[pb - pre - hw:pb + post + hw].astype(np.float64)
    a = a - a.mean()
    na = float(np.linalg.norm(a)) + 1e-12
    v = np.lib.stride_tricks.sliding_window_view(seg, len(a))
    v = v - v.mean(axis=1, keepdims=True)
    r = (v @ a) / (na * (np.linalg.norm(v, axis=1) + 1e-12))
    return float(np.max(np.abs(r)))


def fast_coh(ba: np.ndarray, bb: np.ndarray, ta_s: float, tb_s: float, fs: int = FS) -> float:
    """Fast normalized max-abs cross-correlation (+-0.3 ms) for joint4 track quality scoring."""
    ia = int(round(ta_s * fs))
    ib = int(round(tb_s * fs))
    hw = COH_HW_J4
    n = len(ba)
    if ia - hw < 0 or ia + hw + 1 > n or ib - hw - 12 < 0 or ib + hw + 13 > n:
        return 0.0
    xa = ba[ia - hw:ia + hw + 1]
    na = float(np.dot(xa, xa))
    if na <= 1e-18:
        return 0.0
    xb = bb[ib - hw - 12:ib + hw + 13]
    W = np.lib.stride_tricks.sliding_window_view(xb, len(xa))
    dots = W @ xa
    nb = np.einsum("ij,ij->i", W, W)
    denom = np.sqrt(na * np.maximum(nb, 1e-18))
    return float(np.max(np.abs(dots) / denom))


def mains_hum_comb(t: np.ndarray) -> np.ndarray:
    """Continuous 60 Hz mains-hum comb detector (14-18 ms period).

    Unlike pairwise S.buzz (which fires on isolated 14-18 ms whale pairs or echoes), this requires
    >= 30% of detections in a 2 s window (>= 18 detections) to have BOTH a preceding (-p) AND a
    following (+p) pulse at the same period p within +-0.15 ms (a true periodic comb).
    """
    lo, hi, tol = 0.014, 0.018, 0.00015
    bad = np.zeros(len(t), bool)
    w = (t // 2).astype(int)
    ps = np.arange(lo, hi, 5e-5)
    for k in np.unique(w):
        i = np.flatnonzero(w == k)
        if len(i) >= 18:
            ti = t[i]
            n = len(ti)
            best = 0.0
            for p in ps:
                jp = np.searchsorted(ti, ti - p)
                hp = ((jp < n) & (np.abs(ti[np.minimum(jp, n - 1)] - (ti - p)) <= tol)) | (
                    (jp > 0) & (np.abs(ti[np.maximum(jp - 1, 0)] - (ti - p)) <= tol)
                )
                jn = np.searchsorted(ti, ti + p)
                hn = ((jn < n) & (np.abs(ti[np.minimum(jn, n - 1)] - (ti + p)) <= tol)) | (
                    (jn > 0) & (np.abs(ti[np.maximum(jn - 1, 0)] - (ti + p)) <= tol)
                )
                sh = float(np.mean(hp & hn))
                if sh > best:
                    best = sh
            if best >= 0.30:
                bad[i] = True
    return bad


def gcc_curves(S, ba: np.ndarray, bb: np.ndarray, pk: np.ndarray, fs: int = FS, maxlag: float = MAXLAG_4CH):
    """Full GCC-PHAT envelope curves (n_clicks, 2*L+1) over [-maxlag, +maxlag] with ZERO masked."""
    pre, post, L = int(S.TPRE * fs), int(S.TPOST * fs), int(maxlag * fs)
    nt = pre + post
    n = next_fast_len(2 * nt + 2 * L)
    f = np.fft.rfftfreq(n, 1.0 / fs)
    mask = (f >= S.BAND[0]) & (f <= S.BAND[1])
    win = np.hanning(nt)
    scale = n / (2.0 * mask.sum())
    curves = np.zeros((len(pk), 2 * L + 1), dtype=np.float32)
    valid = (pk - pre - L >= 0) & (pk + post + L < len(ba))
    v_idx = np.flatnonzero(valid)
    off_a = np.arange(-pre, post, dtype=int)
    off_b = np.arange(-pre - L, post + L, dtype=int)
    batch = 256
    for start in range(0, len(v_idx), batch):
        sub = v_idx[start:start + batch]
        p_sub = pk[sub]
        A_seg = ba[p_sub[:, None] + off_a[None, :]] * win[None, :]
        B_seg = bb[p_sub[:, None] + off_b[None, :]]
        Tp = rfft(A_seg, n=n, axis=-1)
        Sp = rfft(B_seg, n=n, axis=-1)
        R = Sp * np.conj(Tp)
        a = np.abs(R)
        R = np.where(mask[None, :] & (a > 0), R / np.maximum(a, 1e-30), 0.0)
        Z = np.zeros((len(sub), n), dtype=np.complex128)
        Z[:, :R.shape[1]] = 2.0 * R
        curves[sub] = (np.abs(ifft(Z, axis=-1))[:, :2 * L + 1] * scale).astype(np.float32)
    z = int(round(S.ZERO * fs))
    curves[:, L - z:L + z + 1] = 0.0
    return curves, valid, L


def stacked_top1(curves: np.ndarray, valid: np.ndarray, idxs: list[int], L: int, fs: int = FS):
    use = [i for i in idxs if valid[i]]
    if len(use) < 3:
        return None
    mean_c = curves[use].mean(axis=0)
    med = float(np.median(mean_c))
    mad = float(np.median(np.abs(mean_c - med))) + 1e-6
    ix = int(np.argmax(mean_c))
    return (ix - L) / fs, float(mean_c[ix]), float((mean_c[ix] - med) / (1.4826 * mad))


# ---- Exact T-2952 Click-Table & Ghost Primitives ----

def tracks_to_table(t_arr, amp_arr, tracks, ref: int, mintr: int):
    rows = []
    sid = 0
    for q, d in tracks:
        if len(q) < mintr:
            continue
        for qi, di in zip(q, d):
            d_conv = -float(di) if ref else float(di)
            rows.append((float(t_arr[qi]), d_conv, sid, float(amp_arr[qi])))
        sid += 1
    rows.sort(key=lambda r: (r[0], r[2]))
    if not rows:
        return [], [], [], []
    return [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows], [r[3] for r in rows]


def count_u_collisions(t: list[float], d: list[float], s: list[int], sign: int, tol: float = U_TOL_COLL_S) -> int:
    n = len(t)
    if n < 2:
        return 0
    u = [t[i] + sign * d[i] for i in range(n)]
    order = sorted(range(n), key=u.__getitem__)
    u_s = [u[i] for i in order]
    hit = [False] * n
    r = 0
    for l in range(n):
        ul = u_s[l]
        while r < n and u_s[r] - ul <= tol:
            r += 1
        il = order[l]
        tl, sl = t[il], s[il]
        for k in range(l + 1, r):
            ik = order[k]
            if s[ik] != sl and LAG_MIN_S <= abs(t[ik] - tl) <= LAG_MAX_S:
                hit[il] = True
                hit[ik] = True
    return sum(hit)


def delay_rotation_control(t: list[float], d: list[float], s: list[int], sign: int) -> float:
    by_s = defaultdict(list)
    for i, si in enumerate(s):
        by_s[si].append(i)
    sids = sorted(by_s)
    m = len(sids)
    if m < 2:
        return 0.0
    med_d = [float(median(d[i] for i in by_s[si])) for si in sids]
    s_to_pos = {si: idx for idx, si in enumerate(sids)}
    tot = 0
    for k in (1, 2, 3):
        step = max(1, (k * m) // 4)
        rot_med = [med_d[(idx + step) % m] for idx in range(m)]
        d_rot = [d[i] - med_d[s_to_pos[s[i]]] + rot_med[s_to_pos[s[i]]] for i in range(len(t))]
        tot += count_u_collisions(t, d_rot, s, sign, U_TOL_COLL_S)
    return tot / 3.0


def analyze_ghosts_exact(t: list[float], d: list[float], s: list[int], lvl: list[float], sign: int):
    n = len(t)
    src_clicks = defaultdict(list)
    for i, si in enumerate(s):
        src_clicks[si].append(i)
    u = [t[i] + sign * d[i] for i in range(n)]
    order = sorted(range(n), key=u.__getitem__)
    u_s = [u[i] for i in order]
    trail_hit = [False] * n
    trail_partners = defaultdict(list)
    r = 0
    for l in range(n):
        ul = u_s[l]
        while r < n and u_s[r] - ul <= U_TOL_GHOST_S:
            r += 1
        il = order[l]
        tl, sl = t[il], s[il]
        for k in range(l + 1, r):
            ik = order[k]
            if s[ik] == sl:
                continue
            dt = t[ik] - tl
            if LAG_MIN_S <= dt <= LAG_MAX_S:
                trail_hit[ik] = True
                trail_partners[s[ik]].append((sl, dt))
            elif LAG_MIN_S <= -dt <= LAG_MAX_S:
                trail_hit[il] = True
                trail_partners[sl].append((s[ik], -dt))
    g50 = set()
    g50_meta = {}
    for sid, idxs in src_clicks.items():
        if len(idxs) < 5:
            continue
        nh = sum(trail_hit[i] for i in idxs)
        frac = nh / len(idxs)
        if frac >= 0.50:
            g50.add(sid)
            cnt = defaultdict(list)
            for psid, dt in trail_partners[sid]:
                cnt[psid].append(dt)
            best_p, dts = max(cnt.items(), key=lambda kv: (len(kv[1]), -kv[0]))
            med_lag = float(median(dts))
            med_lvl_g = float(median(lvl[i] for i in idxs))
            med_lvl_p = float(median(lvl[i] for i in src_clicks[best_p]))
            mech = "ipi" if med_lag <= 0.012 else "ref_echo"
            g50_meta[sid] = dict(
                sid=sid, leader=best_p, n=len(idxs), frac=frac,
                med_lag=med_lag, lvl_ratio=med_lvl_g / max(med_lvl_p, 1e-12), mech=mech,
            )
    return dict(n_sources=len(src_clicks), g50=g50, g50_meta=g50_meta, src_clicks=src_clicks, u=u)


def compute_trust_gate(S, ref: int, v0_res):
    t0, amp0, tracks0 = v0_res
    t, d, s, _lvl = tracks_to_table(t0, amp0, tracks0, ref, S.MINTR)
    if len(t) < 20:
        return False, dict(n_clicks=len(t), ref=ref, ref_match=False, r_asym=0.0, r_ctrl=0.0)
    dom_sign = +1 if ref == 0 else -1
    opp_sign = -dom_sign
    c_dom = count_u_collisions(t, d, s, dom_sign, U_TOL_COLL_S)
    c_opp = count_u_collisions(t, d, s, opp_sign, U_TOL_COLL_S)
    c_rot = delay_rotation_control(t, d, s, dom_sign)
    r_asym = c_dom / max(c_opp, 1.0)
    r_ctrl = c_dom / max(c_rot, 1.0)
    ref_match = (c_dom > c_opp)
    trusted = (c_dom >= 10) and ref_match and (r_asym >= 2.0) and (r_ctrl >= 2.0)
    return trusted, dict(
        n_clicks=len(t), ref=ref, c_dom=c_dom, c_opp=c_opp, c_rot=c_rot,
        ref_match=ref_match, r_asym=r_asym, r_ctrl=r_ctrl,
    )


# ---- Part 1: Witness v2 (Zero-Shift Same-3D Physical Duplicate Witness) ----

def mask_times(sig: np.ndarray, t_arrivals: list[float], hw_s: float = MASK_HW_S, fs: int = FS) -> np.ndarray:
    out = sig.copy()
    hw = int(round(hw_s * fs))
    n = len(out)
    for ta in t_arrivals:
        c = int(round(ta * fs))
        out[max(0, c - hw):min(n, c + hw + 1)] = 0.0
    return out


def classify_zero_shift_v2(
    S, B4, oidx, r_ch: int, t: list[float], gd: dict,
    curC, valC, curD, valD, L: int, g_sid: int, p_sid: int,
    test_bearing: tuple[float, float] | None = None,
    fs: int = FS,
):
    """Test whether ghost_50 track g shares leader p's exact zero-shift 3D bearing on masked C & D.

    When `test_bearing=(mc_test, md_test)` is provided (mismatched-whale negative control), leader p's
    own p0 arrival is still masked on C & D, while the zero-shift D test evaluates `test_bearing`.
    """
    src_clicks = gd["src_clicks"]
    u_dom = gd["u"]
    g_idxs = src_clicks[g_sid]
    p_idxs = src_clicks[p_sid]

    pC = stacked_top1(curC, valC, p_idxs, L, fs=fs)
    pD = stacked_top1(curD, valD, p_idxs, L, fs=fs)
    if pC is None or pD is None or pC[2] < Z_LDR_MIN or pD[2] < Z_LDR_MIN:
        return "U", False, False, 0
    mc_p, md_p = pC[0], pD[0]

    pairs = []
    for ig in g_idxs:
        best = None
        for ip in p_idxs:
            lag = t[ig] - t[ip]
            if LAG_MIN_S <= lag <= LAG_MAX_S:
                du = abs(u_dom[ig] - u_dom[ip])
                if du <= U_TOL_GHOST_S:
                    if best is None or du < best[0]:
                        best = (du, ip, lag)
        if best is not None:
            pairs.append((ig, best[1], best[2]))
    if len(pairs) < 3:
        return "U", False, False, len(pairs)

    med_lag = median(lag for _, _, lag in pairs)
    c_ch, d_ch = oidx
    Bc_m = mask_times(B4[c_ch], [t[ip] + mc_p for ip in p_idxs], MASK_HW_S, fs)
    Bd_m = mask_times(B4[d_ch], [t[ip] + md_p for ip in p_idxs], MASK_HW_S, fs)

    pk_g = np.rint(np.array([t[ig] for ig, _, _ in pairs]) * fs).astype(int)
    gC_m, vC_m, Lm = gcc_curves(S, B4[r_ch], Bc_m, pk_g, fs, MAXLAG_4CH)
    gD_m, vD_m, _ = gcc_curves(S, B4[r_ch], Bd_m, pk_g, fs, MAXLAG_4CH)

    mc_t, md_t = (mc_p, md_p) if test_bearing is None else test_bearing

    # Check F (distinct 3D bearing on masked C, D), excluding residual -lag leader leakage
    if test_bearing is None:
        idx_all = list(range(len(pairs)))
        qC = stacked_top1(gC_m, vC_m, idx_all, Lm, fs=fs)
        qD = stacked_top1(gD_m, vD_m, idx_all, Lm, fs=fs)
        if qC is not None and qD is not None and qC[2] >= Z_LDR_MIN and qD[2] >= Z_LDR_MIN:
            mc_g, md_g = qC[0], qD[0]
            is_same_bearing = (max(abs(mc_g - mc_p), abs(md_g - md_p)) <= 0.0020)
            is_leader_minus_lag = (
                abs(mc_g - (mc_p - med_lag)) <= 0.0030 and abs(md_g - (md_p - med_lag)) <= 0.0030
            )
            if not is_same_bearing and not is_leader_minus_lag:
                cohs_f = [pair_coh(Bc_m, Bd_m, t[ig] + mc_g, t[ig] + md_g, fs) for ig, _, _ in pairs[:16]]
                if cohs_f and median(cohs_f) >= COH_MIN:
                    return "F", False, False, len(pairs)

    # Check D (zero-shift same-3D bearing (mc_t, md_t) on masked C & D) with two symmetric placebos
    hw = int(round(HIT_HW_S * fs))
    h_same = h_pre = h_off = 0
    m_eval = 0
    medC_arr = np.median(gC_m, axis=1)
    madC_arr = np.median(np.abs(gC_m - medC_arr[:, None]), axis=1) * 1.4826 + 1e-9
    medD_arr = np.median(gD_m, axis=1)
    madD_arr = np.median(np.abs(gD_m - medD_arr[:, None]), axis=1) * 1.4826 + 1e-9

    for k, (ig, _ip, lag) in enumerate(pairs):
        if not (vC_m[k] and vD_m[k]):
            continue
        tc_pre, td_pre = mc_t - 2.0 * lag, md_t - 2.0 * lag
        tc_off, td_off = mc_t + 0.008, md_t - 0.008
        if max(abs(mc_t), abs(md_t), abs(tc_pre), abs(td_pre), abs(tc_off), abs(td_off)) > MAXLAG_4CH - 0.001:
            continue
        m_eval += 1
        rowC, rowD = gC_m[k], gD_m[k]
        mC, sC = float(medC_arr[k]), float(madC_arr[k])
        mD, sD = float(medD_arr[k]), float(madD_arr[k])

        def hit_z(tc: float, td: float) -> bool:
            ic, id_ = int(round(tc * fs)) + Lm, int(round(td * fs)) + Lm
            hc = float(np.max(rowC[max(0, ic - hw):min(len(rowC), ic + hw + 1)]))
            hd = float(np.max(rowD[max(0, id_ - hw):min(len(rowD), id_ + hw + 1)]))
            if (hc - mC) / sC < Z_CLICK_MIN or (hd - mD) / sD < Z_CLICK_MIN or hc < H_CLICK_MIN or hd < H_CLICK_MIN:
                return False
            return pair_coh(Bc_m, Bd_m, t[ig] + tc, t[ig] + td, fs) >= COH_MIN

        if hit_z(mc_t, md_t):
            h_same += 1
        if hit_z(tc_pre, td_pre):
            h_pre += 1
        if hit_z(tc_off, td_off):
            h_off += 1

    if m_eval >= 3:
        req = math.ceil(0.50 * m_eval)
        pl_pre = (h_pre >= req)
        pl_off = (h_off >= req)
        if h_same >= req and not pl_pre and not pl_off:
            return "D", pl_off, pl_pre, m_eval
        return "U", pl_off, pl_pre, m_eval
    return "U", False, False, m_eval


# ---- Part 2: Joint 4-Channel 3D TDOA Separator (`joint4_v6`) ----

def joint4_v6(S, B4: list[np.ndarray], fs: int = FS, maxlag: float = MAXLAG_J4, fixed_ref: int | None = None):
    Dets = [S.detect(b, fs) for b in B4]
    ref = int(np.argmax([d[2] for d in Dets])) if fixed_ref is None else fixed_ref
    others = [c for c in range(4) if c != ref]
    pk, amp, _ = Dets[ref]
    t = pk / fs
    z_all = [np.unique(d[0][mains_hum_comb(d[0] / fs)] // (2 * fs)) for d in Dets]
    ok = ~np.isin(pk // (2 * fs), np.concatenate(z_all))
    pk, amp, t = pk[ok], amp[ok], t[ok]
    if len(t) < 10:
        return dict(ref=ref, others=others, t=t, tracks=[], n_cand=len(t))

    curves, valids = [], []
    L = 0
    for c in others:
        cur, val, L = gcc_curves(S, B4[ref], B4[c], pk, fs, maxlag)
        curves.append(cur)
        valids.append(val)

    meds = [np.median(c, axis=1) for c in curves]
    mads = [np.median(np.abs(c - m[:, None]), axis=1) * 1.4826 + 1e-9 for c, m in zip(curves, meds)]
    med_amp = float(np.median(amp)) + 1e-9
    amp_norm = np.log1p(amp / med_amp)

    # Step 1: Extract top-3 GCC-PHAT peaks per non-ref channel -> all 3*3*3 = 27 3D tuples
    K = 3
    min_dist = max(1, int(0.0008 * fs))
    T_i, T_t, T_d1, T_d2, T_d3, T_h = [], [], [], [], [], []
    for i in range(len(t)):
        if not (valids[0][i] and valids[1][i] and valids[2][i]):
            continue
        ch_pks = []
        ok_ch = True
        for k in range(3):
            row = curves[k][i]
            thr = max(0.060, float(meds[k][i]) + 4.0 * float(mads[k][i]))
            pks, props = find_peaks(row, height=thr, distance=min_dist)
            if len(pks) == 0:
                ok_ch = False
                break
            order = np.argsort(-props["peak_heights"])[:K]
            ch_pks.append([((int(pks[j]) - L) / fs, float(props["peak_heights"][j])) for j in order])
        if not ok_ch:
            continue
        ti = float(t[i])
        p0, p1, p2 = ch_pks
        for d1, h1 in p0:
            for d2, h2 in p1:
                for d3, h3 in p2:
                    T_i.append(i); T_t.append(ti)
                    T_d1.append(d1); T_d2.append(d2); T_d3.append(d3)
                    T_h.append(h1 + h2 + h3)

    if not T_i:
        return dict(ref=ref, others=others, t=t, tracks=[], n_cand=len(t))

    T_i = np.asarray(T_i, dtype=int)
    T_t = np.asarray(T_t, dtype=np.float64)
    T_d1 = np.asarray(T_d1, dtype=np.float64)
    T_d2 = np.asarray(T_d2, dtype=np.float64)
    T_d3 = np.asarray(T_d3, dtype=np.float64)
    T_h = np.asarray(T_h, dtype=np.float64)

    # Exact O(N) 3D spatial-hash neighborhood confirmation (+-1.2 ms in 3D, +-1.5 s in time)
    w = 0.0012
    b1 = np.floor(T_d1 / w).astype(int)
    b2 = np.floor(T_d2 / w).astype(int)
    b3 = np.floor(T_d3 / w).astype(int)
    grid: dict[tuple[int, int, int], list[int]] = defaultdict(list)
    for k in range(len(T_i)):
        grid[(int(b1[k]), int(b2[k]), int(b3[k]))].append(k)

    by_click: dict[int, list[tuple[float, float, float, float, float]]] = {}
    offsets = [(o1, o2, o3) for o1 in (-1, 0, 1) for o2 in (-1, 0, 1) for o3 in (-1, 0, 1)]
    for cell, idxs in grid.items():
        c1, c2, c3 = cell
        nbrs = []
        for o1, o2, o3 in offsets:
            gl = grid.get((c1 + o1, c2 + o2, c3 + o3))
            if gl:
                nbrs.extend(gl)
        if len(nbrs) < 3:
            continue
        nb = np.asarray(nbrs, dtype=int)
        nb_t, nb_i = T_t[nb], T_i[nb]
        nb_d1, nb_d2, nb_d3 = T_d1[nb], T_d2[nb], T_d3[nb]
        for k in idxs:
            m = (
                (np.abs(nb_t - T_t[k]) <= 1.5)
                & (np.abs(nb_d1 - T_d1[k]) <= w)
                & (np.abs(nb_d2 - T_d2[k]) <= w)
                & (np.abs(nb_d3 - T_d3[k]) <= w)
                & (nb_i != T_i[k])
            )
            c = int(m.sum())
            if c >= 2:
                sp = float(T_h[k]) * min(c + 1, 6)
                by_click.setdefault(int(T_i[k]), []).append(
                    (sp, float(T_h[k]), float(T_d1[k]), float(T_d2[k]), float(T_d3[k]))
                )

    # Step 2: Multi-candidate 3D online linking
    active = []
    finished = []
    for i in sorted(by_click):
        ti = float(t[i])
        still = []
        for tr in active:
            if ti - tr["ts"][-1] > 3.0:
                finished.append(tr)
            else:
                still.append(tr)
        active = still
        cands = sorted(by_click[i], reverse=True)
        best_match = None
        for sp, h, d1, d2, d3 in cands:
            for k, tr in enumerate(active):
                dist = max(
                    abs(d1 - float(np.median(tr["d1s"][-5:]))),
                    abs(d2 - float(np.median(tr["d2s"][-5:]))),
                    abs(d3 - float(np.median(tr["d3s"][-5:]))),
                )
                if dist <= 0.0015:
                    key = (dist, -sp)
                    if best_match is None or key < best_match[:2]:
                        best_match = (dist, -sp, k, h, d1, d2, d3)
        if best_match is not None:
            _, _, k, h, d1, d2, d3 = best_match
            tr = active[k]
            tr["idxs"].append(i); tr["ts"].append(ti)
            tr["d1s"].append(d1); tr["d2s"].append(d2); tr["d3s"].append(d3); tr["hs"].append(h)
        else:
            _sp, h, d1, d2, d3 = cands[0]
            active.append(dict(idxs=[i], ts=[ti], d1s=[d1], d2s=[d2], d3s=[d3], hs=[h]))
    finished.extend(active)

    # Step 3: Merge same-3D multipulses within 15 ms (keeping highest combined PHAT + amplitude)
    for tr in finished:
        keep_i, keep_t, keep_d1, keep_d2, keep_d3, keep_h = [], [], [], [], [], []
        for idx, ti, d1, d2, d3, h in zip(tr["idxs"], tr["ts"], tr["d1s"], tr["d2s"], tr["d3s"], tr["hs"]):
            if keep_t and ti - keep_t[-1] < 0.015:
                if (h + 0.25 * float(amp_norm[idx])) > (keep_h[-1] + 0.25 * float(amp_norm[keep_i[-1]])):
                    keep_i[-1], keep_t[-1], keep_d1[-1], keep_d2[-1], keep_d3[-1], keep_h[-1] = idx, ti, d1, d2, d3, h
            else:
                keep_i.append(idx); keep_t.append(ti); keep_d1.append(d1); keep_d2.append(d2); keep_d3.append(d3); keep_h.append(h)
        tr["idxs"], tr["ts"], tr["d1s"], tr["d2s"], tr["d3s"], tr["hs"] = keep_i, keep_t, keep_d1, keep_d2, keep_d3, keep_h

    # Step 4: Fast 3D rescue pass for tracks with >= 4 clicks
    assigned = set()
    tracks_pre = [tr for tr in finished if len(tr["idxs"]) >= 4]
    for tr in tracks_pre:
        assigned.update(tr["idxs"])
    hw = int(round(0.0012 * fs))
    for tr in tracks_pre:
        i_lo = int(np.searchsorted(t, tr["ts"][0] - 0.5))
        i_hi = int(np.searchsorted(t, tr["ts"][-1] + 0.5))
        ts_arr = np.asarray(tr["ts"])
        d1_arr, d2_arr, d3_arr = np.asarray(tr["d1s"]), np.asarray(tr["d2s"]), np.asarray(tr["d3s"])
        added = []
        for i in range(i_lo, i_hi):
            if i in assigned or not (valids[0][i] and valids[1][i] and valids[2][i]):
                continue
            ti = float(t[i])
            if np.any(np.abs(ts_arr - ti) < 0.015):
                continue
            j_near = int(np.argmin(np.abs(ts_arr - ti)))
            if abs(ts_arr[j_near] - ti) > 2.5:
                continue
            ed1, ed2, ed3 = float(d1_arr[j_near]), float(d2_arr[j_near]), float(d3_arr[j_near])
            ok3 = True
            ds_m, hs_m = [], []
            for k, ed in enumerate((ed1, ed2, ed3)):
                row = curves[k][i]
                ic = int(round(ed * fs)) + L
                w0, w1 = max(0, ic - hw), min(len(row), ic + hw + 1)
                if w0 >= w1:
                    ok3 = False
                    break
                sub = row[w0:w1]
                km = int(np.argmax(sub))
                hv = float(sub[km])
                if hv < 0.050 or (hv - float(meds[k][i])) / float(mads[k][i]) < 3.5:
                    ok3 = False
                    break
                ds_m.append((w0 + km - L) / fs)
                hs_m.append(hv)
            if ok3:
                added.append((i, ti, ds_m[0], ds_m[1], ds_m[2], sum(hs_m)))
                assigned.add(i)
        if added:
            comb = sorted(
                list(zip(tr["idxs"], tr["ts"], tr["d1s"], tr["d2s"], tr["d3s"], tr["hs"])) + added,
                key=lambda z: z[1],
            )
            tr["idxs"], tr["ts"], tr["d1s"], tr["d2s"], tr["d3s"], tr["hs"] = map(list, zip(*comb))

    # Step 5: Descending track-level 4-ch quality ranking + union-of-kept >=2-of-3 non-ref u-collision exclusivity
    #         (+-1.5 ms, |dt| <= 60 ms) + same-3D trailing echo filter + click stripping
    o0, o1, o2 = others
    B_ref, B_o0, B_o1, B_o2 = B4[ref], B4[o0], B4[o1], B4[o2]
    tracks_min = [tr for tr in tracks_pre if len(tr["idxs"]) >= S.MINTR]
    for tr in tracks_min:
        n_tr = len(tr["ts"])
        samp = [int(p) for p in np.linspace(0, n_tr - 1, min(16, n_tr))]
        cr_vals = []
        for idx_s in samp:
            ti = tr["ts"][idx_s]
            cr_vals.append(
                fast_coh(B_ref, B_o0, ti, ti + tr["d1s"][idx_s], fs)
                + fast_coh(B_ref, B_o1, ti, ti + tr["d2s"][idx_s], fs)
                + fast_coh(B_ref, B_o2, ti, ti + tr["d3s"][idx_s], fs)
            )
        tr["qscore"] = (
            float(np.median(tr["hs"]))
            + 0.8 * float(np.median(cr_vals))
            + 0.25 * float(np.median([amp_norm[idx] for idx in tr["idxs"]]))
        )

    tracks_min.sort(key=lambda tr: (-tr["qscore"], -len(tr["idxs"]), tr["ts"][0]))
    kept = []
    for tr in tracks_min:
        ts_g = np.asarray(tr["ts"])
        u_g = [ts_g + np.asarray(tr["d1s"]), ts_g + np.asarray(tr["d2s"]), ts_g + np.asarray(tr["d3s"])]
        d_g = (float(np.median(tr["d1s"])), float(np.median(tr["d2s"])), float(np.median(tr["d3s"])))
        coll_mask = np.zeros(len(ts_g), dtype=bool)
        echo_mask = np.zeros(len(ts_g), dtype=bool)
        for prev in kept:
            ts_p = np.asarray(prev["ts"])
            if ts_p[-1] + 0.065 < ts_g[0] or ts_p[0] > ts_g[-1] + 0.065:
                continue
            u_p = [ts_p + np.asarray(prev["d1s"]), ts_p + np.asarray(prev["d2s"]), ts_p + np.asarray(prev["d3s"])]
            d_p = (float(np.median(prev["d1s"])), float(np.median(prev["d2s"])), float(np.median(prev["d3s"])))
            same_3d = max(abs(d_g[0] - d_p[0]), abs(d_g[1] - d_p[1]), abs(d_g[2] - d_p[2])) <= 0.0020
            for ig in range(len(ts_g)):
                dt = ts_g[ig] - ts_p
                if not coll_mask[ig]:
                    cand_bi = np.flatnonzero(np.abs(dt) <= 0.060)
                    for ip in cand_bi:
                        if sum(1 for k in range(3) if abs(u_g[k][ig] - u_p[k][ip]) <= 0.0015) >= 2:
                            coll_mask[ig] = True
                            break
                if same_3d and not echo_mask[ig] and np.any((dt >= 0.010) & (dt <= 0.060)):
                    echo_mask[ig] = True
        bad = coll_mask | echo_mask
        if int(bad.sum()) >= math.ceil(0.40 * len(ts_g)) or (len(ts_g) - int(bad.sum())) < S.MINTR:
            continue
        if bad.any():
            keep_idx = np.flatnonzero(~bad)
            tr = {k: [tr[k][i] for i in keep_idx] for k in ("idxs", "ts", "d1s", "d2s", "d3s", "hs")}
        kept.append(tr)
    return dict(ref=ref, others=others, t=t, tracks=kept, n_cand=len(t))


# ---- Diagnostics: #456 Leave-One-Channel-Out & #2846 5-Click Continuity ----

def loco_456_separation(j4_out: dict, tol_s: float = 0.0020):
    """Check overlapping joint4_v6 track pairs under #456 leave-each-channel-out range >= 2 ms."""
    trs = j4_out["tracks"]
    n_pairs = n_pass = 0
    for i in range(len(trs)):
        ti0, ti1 = trs[i]["ts"][0], trs[i]["ts"][-1]
        vi = [0.0, float(np.median(trs[i]["d1s"])), float(np.median(trs[i]["d2s"])), float(np.median(trs[i]["d3s"]))]
        for j in range(i + 1, len(trs)):
            tj0, tj1 = trs[j]["ts"][0], trs[j]["ts"][-1]
            if tj0 > ti1 or ti0 > tj1:
                continue
            n_pairs += 1
            vj = [0.0, float(np.median(trs[j]["d1s"])), float(np.median(trs[j]["d2s"])), float(np.median(trs[j]["d3s"]))]
            diff = [vi[c] - vj[c] for c in range(4)]
            ok_all = True
            for drop_c in range(4):
                rem = [diff[c] for c in range(4) if c != drop_c]
                if max(rem) - min(rem) < tol_s:
                    ok_all = False
                    break
            if ok_all:
                n_pass += 1
    return dict(n_overlap_pairs=n_pairs, n_loco_pass=n_pass)


def five_click_continuity(
    prim_tracks: list[tuple[np.ndarray, int]],
    sec_times: np.ndarray,
    sec_labels: np.ndarray,
    tol: float = 0.003,
    max_lag: float = 0.060,
    shift_s: float = 0.0,
):
    """#2846-style ordinary 5-click (0.2-2.0 s gaps) alignment from independent ch2-3 tracks into target tracks."""
    eligible = missing = ambig = unique = coherent = 0
    if len(sec_times) == 0:
        for ts, _ in prim_tracks:
            k = 0
            while k + 5 <= len(ts):
                gaps = np.diff(ts[k:k + 5])
                if np.all((gaps >= 0.2) & (gaps <= 2.0)):
                    eligible += 1
                    missing += 1
                    k += 5
                else:
                    k += 1
        return dict(eligible=eligible, missing=missing, ambig=ambig, unique=unique, coherent=coherent)

    st = sec_times + shift_s
    order = np.argsort(st)
    st = st[order]
    sl = sec_labels[order]

    for ts, _ in prim_tracks:
        k = 0
        while k + 5 <= len(ts):
            w = ts[k:k + 5]
            gaps = np.diff(w)
            if not np.all((gaps >= 0.2) & (gaps <= 2.0)):
                k += 1
                continue
            eligible += 1
            k += 5
            lo0 = int(np.searchsorted(st, w[0] - max_lag))
            hi0 = int(np.searchsorted(st, w[0] + max_lag, side="right"))
            matches = []
            for j0 in range(lo0, hi0):
                lag = st[j0] - w[0]
                labs = [int(sl[j0])]
                ok_all = True
                for m in range(1, 5):
                    target = w[m] + lag
                    a = int(np.searchsorted(st, target - tol))
                    b = int(np.searchsorted(st, target + tol, side="right"))
                    if a >= b:
                        ok_all = False
                        break
                    if b - a > 1:
                        ok_all = False
                        matches.append(None)
                        matches.append(None)
                        break
                    labs.append(int(sl[a]))
                if ok_all:
                    matches.append(labs)
                if len(matches) >= 2:
                    break
            if len(matches) == 0:
                missing += 1
            elif len(matches) > 1 or matches[0] is None:
                ambig += 1
            else:
                unique += 1
                if len(set(matches[0])) == 1:
                    coherent += 1
    return dict(eligible=eligible, missing=missing, ambig=ambig, unique=unique, coherent=coherent)


# ---- Synthetic Planted Suite Helpers ----

def add_pulse(x: np.ndarray, t_s: float, w: np.ndarray, pre_s: int, scale: float, fs: int = FS) -> None:
    i0 = int(round(t_s * fs)) - pre_s
    i1 = i0 + len(w)
    if i0 < 0 or i1 > len(x):
        return
    x[i0:i1] += scale * w


def extract_templates_4ch(S, X4, fs: int = FS):
    r01 = S.separate(X4[0], X4[1], fs)
    ref = r01["ref"]
    r_c, nr_c = (0, 1) if ref == 0 else (1, 0)
    pre_s, post_s = int(0.0005 * fs), int(0.0020 * fs)
    tpls = []
    t_arr = r01["t"]
    for q, d in r01["tracks"]:
        if len(q) < 10:
            continue
        ts_k = t_arr[q]
        if np.any(np.diff(ts_k) < 0.04):
            continue
        med_d = float(np.median(d))
        wr_list, wnr_list = [], []
        for qi in q[:16]:
            ir = int(round(t_arr[qi] * fs))
            inr = int(round((t_arr[qi] + med_d) * fs))
            if ir - pre_s < 0 or ir + post_s > len(X4[r_c]) or inr - pre_s < 0 or inr + post_s > len(X4[nr_c]):
                continue
            wr_list.append(X4[r_c][ir - pre_s:ir + post_s])
            wnr_list.append(X4[nr_c][inr - pre_s:inr + post_s])
        if len(wr_list) >= 5:
            wr = np.median(wr_list, axis=0)
            wnr = np.median(wnr_list, axis=0)
            if float(np.max(np.abs(wr))) > 1e-3 and float(np.max(np.abs(wnr))) > 1e-3:
                tpls.append((wr, wnr))
        if len(tpls) >= 8:
            break
    return tpls, ref


def score_tracks_1to1(
    track_list: list[tuple[np.ndarray, np.ndarray]],
    planted: list[dict],
    tol_t: float = 0.0020,
    tol_d: float = 0.0015,
    decoy_list: list[dict] | None = None,
):
    cands = []
    for wi, w in enumerate(planted):
        ts0 = np.asarray(w["t_p0"])
        ipi = float(w["ipi"])
        d_true = float(w["d12"])
        t0, t1 = float(ts0[0]) - 0.02, float(ts0[-1]) + 0.03
        for ti, (tq, dq) in enumerate(track_list):
            in_w = (tq >= t0) & (tq <= t1)
            if in_w.sum() < 3:
                continue
            if abs(float(np.median(dq[in_w])) - d_true) > tol_d:
                continue
            hits = sum(
                1 for x in ts0
                if np.any(np.abs(tq - x) <= tol_t) or (ipi > 0 and np.any(np.abs(tq - (x + ipi)) <= tol_t))
            )
            if hits >= 3:
                cands.append((hits, wi, ti))
    cands.sort(key=lambda z: (-z[0], z[1], z[2]))
    used_w, used_t = set(), set()
    matched_map = {}
    rec_clk = intact = 0
    for hits, wi, ti in cands:
        if wi not in used_w and ti not in used_t:
            used_w.add(wi); used_t.add(ti); matched_map[wi] = ti
            rec_clk += hits
            if hits >= math.ceil(0.80 * len(planted[wi]["t_p0"])):
                intact += 1

    false_join_tracks = 0
    if len(planted) >= 2:
        for wi, ti in matched_map.items():
            tq, _ = track_list[ti]
            ts_own = np.asarray(planted[wi]["t_p0"])
            for wj, w_other in enumerate(planted):
                if wj == wi:
                    continue
                ts_oth = np.asarray(w_other["t_p0"])
                if float(ts_oth[-1]) < float(ts_own[0]) - 0.5 or float(ts_oth[0]) > float(ts_own[-1]) + 0.5:
                    continue
                fj = sum(
                    1 for x in ts_oth
                    if np.any(np.abs(tq - x) <= tol_t) and not np.any(np.abs(ts_own - x) <= tol_t)
                )
                if fj >= 3:
                    false_join_tracks += 1
                    break

    tot_clk = sum(len(w["t_p0"]) for w in planted)
    excess = 0
    for ti, (tq, _) in enumerate(track_list):
        if ti in used_t:
            continue
        for w in planted:
            ts0 = np.asarray(w["t_p0"])
            ipi = float(w["ipi"])
            in_w = (tq >= float(ts0[0]) - 0.02) & (tq <= float(ts0[-1]) + 0.04)
            nw = int(in_w.sum())
            if nw < 3:
                continue
            hits = sum(
                1 for x in tq[in_w]
                if np.any(np.abs(ts0 - x) <= 0.0025) or (ipi > 0 and np.any(np.abs((ts0 + ipi) - x) <= 0.0025))
            )
            if hits >= max(3, math.ceil(0.50 * nw)):
                excess += 1
                break

    decoy_hijack = 0
    n_decoys = len(decoy_list) if decoy_list else 0
    if decoy_list:
        for w in decoy_list:
            ts0 = np.asarray(w["t_p0"])
            t0, t1 = float(ts0[0]) - 0.02, float(ts0[-1]) + 0.03
            for ti, (tq, _) in enumerate(track_list):
                if ti in used_t:
                    continue
                in_w = (tq >= t0) & (tq <= t1)
                if in_w.sum() < 3:
                    continue
                hits = sum(1 for x in ts0 if np.any(np.abs(tq - x) <= 0.0025))
                if hits >= 3:
                    decoy_hijack += 1
                    break

    return dict(
        tot=tot_clk, rec=rec_clk, intact=intact, n_w=len(planted),
        excess=excess, false_joins=false_join_tracks,
        decoy_hijack=decoy_hijack, n_decoys=n_decoys,
    )


def worker(task):
    g, sha_map, audio_dir_str, repo_root_str = task
    sys.path.insert(0, str(Path(repo_root_str) / "experiments/watkins-masters"))
    import separate as S

    audio_dir = Path(audio_dir_str)
    gid, date, role, stems = g["gid"], g["date"], g["role"], g["stems"]
    X4 = load_4ch_verified(audio_dir, stems, sha_map)
    B4 = [S.band(x, FS) for x in X4]
    dur = len(X4[0]) / FS

    R12 = S.separate(X4[0], X4[1], FS)
    ref12 = R12["ref"]
    tr12, trust_info = compute_trust_gate(S, ref12, (R12["t"], R12["amp"], R12["tracks"]))

    R34 = S.separate(X4[2], X4[3], FS)
    prim34_tracks = [(R34["t"][q], idx) for idx, (q, _) in enumerate(R34["tracks"]) if len(q) >= S.MINTR]

    j4 = joint4_v6(S, B4, FS)
    n_len = len(B4[0])
    B4_sh = [
        B4[0], B4[1],
        np.roll(B4[2], int(round(SHIFT_C_S * FS)) % n_len),
        np.roll(B4[3], int(round(SHIFT_D_S * FS)) % n_len),
    ]
    j4_sh = joint4_v6(S, B4_sh, FS)

    t_v0, d_v0, s_v0, lvl_v0 = tracks_to_table(R12["t"], R12["amp"], R12["tracks"], ref12, S.MINTR)
    gd_v0 = analyze_ghosts_exact(t_v0, d_v0, s_v0, lvl_v0, +1 if ref12 == 0 else -1)

    jt, jd, js, jlvl = [], [], [], []
    j_ref = j4["ref"]
    j_k12 = j4["others"].index(1 - j_ref) if (j_ref in (0, 1)) else 0
    dkey_j = ("d1s", "d2s", "d3s")[j_k12]
    for sid, tr in enumerate(j4["tracks"]):
        for ti, d1 in zip(tr["ts"], tr[dkey_j]):
            jt.append(ti); jd.append(d1); js.append(sid); jlvl.append(1.0)
    ord_j = sorted(range(len(jt)), key=lambda i: (jt[i], js[i]))
    jt = [jt[i] for i in ord_j]; jd = [jd[i] for i in ord_j]
    js = [js[i] for i in ord_j]; jlvl = [jlvl[i] for i in ord_j]
    gd_j4 = analyze_ghosts_exact(jt, jd, js, jlvl, +1) if len(jt) >= 10 else dict(g50=set(), n_sources=len(j4["tracks"]))

    loco = loco_456_separation(j4)

    sec_v0_t = np.asarray(t_v0, float); sec_v0_s = np.asarray(s_v0, int)
    sec_j4_t = np.asarray(jt, float); sec_j4_s = np.asarray(js, int)
    cont_v0 = five_click_continuity(prim34_tracks, sec_v0_t, sec_v0_s)
    cont_v0_sh = five_click_continuity(prim34_tracks, sec_v0_t, sec_v0_s, shift_s=SHIFT_C_S)
    cont_j4 = five_click_continuity(prim34_tracks, sec_j4_t, sec_j4_s)
    cont_j4_sh = five_click_continuity(prim34_tracks, sec_j4_t, sec_j4_s, shift_s=SHIFT_C_S)

    out = dict(
        role=role, gid=gid, date=date, dur_s=dur, tr12=tr12, trust=trust_info,
        j4_real=dict(
            n_tracks=len(j4["tracks"]), n_clk=sum(len(tr["idxs"]) for tr in j4["tracks"]),
            g50=len(gd_j4["g50"]), v0_tr=gd_v0["n_sources"], v0_clk=len(t_v0), v0_g50=len(gd_v0["g50"]),
        ),
        j4_shift=dict(n_tracks=len(j4_sh["tracks"]), n_clk=sum(len(tr["idxs"]) for tr in j4_sh["tracks"])),
        loco=loco,
        cont=dict(v0=cont_v0, v0_sh=cont_v0_sh, j4=cont_j4, j4_sh=cont_j4_sh),
        witness_real=[],
        witness_mismatch=[],
        witness_s2b={},
        syn={},
    )

    if not tr12:
        print(f"  [{role}] {gid} ({date}) tr12=False j4_tr={len(j4['tracks'])} sh_tr={len(j4_sh['tracks'])}", flush=True)
        return out

    # ---- Part 1A: Witness v2 on REAL V0_base ghost_50 tracks + mismatched-whale bearing control ----
    r_ch = 0 if ref12 == 0 else 1
    oidx = (2, 3)
    pk_v0 = np.rint(np.asarray(t_v0) * FS).astype(int)
    curC, valC, L4 = gcc_curves(S, B4[r_ch], B4[oidx[0]], pk_v0, FS, MAXLAG_4CH)
    curD, valD, _ = gcc_curves(S, B4[r_ch], B4[oidx[1]], pk_v0, FS, MAXLAG_4CH)

    bearings = {}
    for sid, idxs in gd_v0["src_clicks"].items():
        pC = stacked_top1(curC, valC, idxs, L4, fs=FS)
        pD = stacked_top1(curD, valD, idxs, L4, fs=FS)
        if pC is not None and pD is not None and pC[2] >= Z_LDR_MIN and pD[2] >= Z_LDR_MIN:
            bearings[sid] = (pC[0], pD[0])
    sids_b = sorted(bearings)

    for g_sid, meta in sorted(gd_v0["g50_meta"].items()):
        p_sid = meta["leader"]
        verdict, pl_off, pl_pre, m_ev = classify_zero_shift_v2(
            S, B4, oidx, r_ch, t_v0, gd_v0, curC, valC, curD, valD, L4,
            g_sid, p_sid, test_bearing=None, fs=FS,
        )
        out["witness_real"].append(dict(
            gid=gid, date=date, g_sid=g_sid, leader=p_sid,
            mech=meta["mech"], med_lag=meta["med_lag"], n=meta["n"],
            verdict=verdict, pl_off=pl_off, pl_pre=pl_pre, m_ev=m_ev,
        ))
        # Zero-circularity mismatched-whale bearing control: same real g clicks & masked leader p0,
        # tested at an unrelated real track's 3D bearing (> 3 ms away on C or D) in the same group
        if p_sid in bearings:
            mc_p, md_p = bearings[p_sid]
            others_b = [s for s in sids_b if max(abs(bearings[s][0] - mc_p), abs(bearings[s][1] - md_p)) > 0.0030]
            if others_b:
                mc_o, md_o = bearings[others_b[g_sid % len(others_b)]]
                mv, mpo, mpp, mme = classify_zero_shift_v2(
                    S, B4, oidx, r_ch, t_v0, gd_v0, curC, valC, curD, valD, L4,
                    g_sid, p_sid, test_bearing=(mc_o, md_o), fs=FS,
                )
                if mme >= 3:
                    out["witness_mismatch"].append(dict(verdict=mv, pl_off=mpo, pl_pre=mpp, m_ev=mme))

    # ---- Part 1B + Part 2B: Equal-SNR Planted 4-Channel Synthetic Suite ----
    tpls, ref_tpl = extract_templates_4ch(S, X4, FS)
    if len(tpls) >= 2:
        gid_seed = int(hashlib.sha256(gid.encode()).hexdigest()[:8], 16) % 100000
        t0_a, d0_a = np.asarray(t_v0, float), np.asarray(d_v0, float)
        r_c, nr_c = (0, 1) if ref_tpl == 0 else (1, 0)
        # Equal-SNR channel normalization factors so planted sources have matched SNR across all 4 channels
        mads_b = [float(np.median(np.abs(b - np.median(b)))) + 1e-6 for b in B4]
        gC_eq = float(np.clip(mads_b[2] / mads_b[r_c], 0.5, 4.0))
        gD_eq = float(np.clip(mads_b[3] / mads_b[nr_c], 0.5, 4.0))
        pre_s = int(0.0005 * FS)

        def eval_both(sc_key: str, Y4_in, planted_list, decoy_list=None):
            B4_y = [S.band(x, FS) for x in Y4_in]
            j4_y = joint4_v6(S, B4_y, FS, fixed_ref=r_c)
            k_nr = j4_y["others"].index(nr_c)
            dk = ("d1s", "d2s", "d3s")[k_nr]
            j4_tr = [(np.asarray(tr["ts"]), np.asarray(tr[dk])) for tr in j4_y["tracks"]]
            out["syn"][sc_key + "_J4"] = score_tracks_1to1(j4_tr, planted_list, decoy_list=decoy_list)

            Ry = S.separate(Y4_in[0], Y4_in[1], FS, r=ref_tpl)
            v0_tr = [(Ry["t"][q], d_arr) for q, d_arr in Ry["tracks"] if len(q) >= S.MINTR]
            out["syn"][sc_key + "_V0"] = score_tracks_1to1(v0_tr, planted_list, decoy_list=decoy_list)
            return B4_y, Ry

        # 1. Adversarial S2b_u_collide at 1.00x, 0.25x, 0.00x
        for gain in (1.0, 0.25, 0.0):
            rng = np.random.default_rng(gid_seed + 9091)
            Y4 = [x.copy() for x in X4]
            planted, decoys, pairs_w = [], [], []
            for wi, st0 in enumerate(np.arange(2.0, dur - 3.0, 4.5)):
                i1 = int(rng.integers(len(tpls)))
                i2 = (i1 + 1 + int(rng.integers(len(tpls) - 1))) % len(tpls)
                wr1, wnr1 = tpls[i1]; wr2, wnr2 = tpls[i2]
                sc = float(rng.uniform(1.1, 1.5))
                pace = float(rng.uniform(0.065, 0.105))
                ts1 = st0 + np.concatenate([[0.0], np.cumsum(pace * (1.0 + 0.04 * rng.standard_normal(11)))])
                lag = float(rng.uniform(0.006, 0.018))
                if wi % 2 == 0:
                    ts2 = ts1 + lag + np.linspace(-0.00065, 0.00065, len(ts1)); g1, g2 = 1.5, 1.0
                else:
                    ts2 = ts1 + lag + rng.uniform(-0.0003, 0.0003, size=len(ts1)); g1, g2 = 1.0, 1.25
                bg_d = d0_a[(t0_a >= st0 - 2.0) & (t0_a <= st0 + 3.0)]
                d12_1 = None
                for _ in range(30):
                    cand_d = float(rng.uniform(-0.025, 0.025))
                    cand_d2 = cand_d - lag
                    s_c1, s_c2 = (-cand_d if ref_tpl else cand_d), (-cand_d2 if ref_tpl else cand_d2)
                    if abs(cand_d) < 0.002 or abs(cand_d2) < 0.002 or abs(cand_d2) > 0.045:
                        continue
                    if len(bg_d) == 0 or (np.min(np.abs(bg_d - s_c1)) > 0.003 and np.min(np.abs(bg_d - s_c2)) > 0.003):
                        d12_1 = cand_d
                        break
                if d12_1 is None:
                    continue
                d12_2 = d12_1 - lag
                dC_1 = float(rng.uniform(-0.020, 0.010))
                dD_1 = dC_1 + float(rng.uniform(-0.012, 0.012))
                dC_2 = dC_1 + (0.012 if dC_1 < 0 else -0.012)
                dD_2 = dC_2 + (dD_1 - dC_1) + (0.010 if (dD_1 - dC_1) < 0 else -0.010)
                for ti in ts1:
                    add_pulse(Y4[r_c], ti, wr1, pre_s, sc * g1, FS)
                    add_pulse(Y4[nr_c], ti + d12_1, wnr1, pre_s, sc * g1, FS)
                    add_pulse(Y4[2], ti + dC_1, wr1, pre_s, sc * g1 * gC_eq, FS)
                    add_pulse(Y4[3], ti + dD_1, wnr1, pre_s, sc * g1 * gD_eq, FS)
                for ti in ts2:
                    add_pulse(Y4[r_c], ti, wr2, pre_s, sc * g2, FS)
                    add_pulse(Y4[nr_c], ti + d12_2, wnr2, pre_s, sc * g2, FS)
                    if gain > 0.0:
                        add_pulse(Y4[2], ti + dC_2, wr2, pre_s, sc * g2 * gain * gC_eq, FS)
                        add_pulse(Y4[3], ti + dD_2, wnr2, pre_s, sc * g2 * gain * gD_eq, FS)
                w1 = dict(t_p0=ts1, ipi=0.0, d12=d12_1)
                w2 = dict(t_p0=ts2, ipi=0.0, d12=d12_2)
                planted.append(w1)
                if gain > 0.0:
                    planted.append(w2)
                else:
                    decoys.append(w2)
                pairs_w.append((w1, w2))

            sc_key = f"S2b_{gain:.2f}x"
            B4_y, Ry = eval_both(sc_key, Y4, planted, decoy_list=decoys if decoys else None)

            ty, dy, sy, lvly = tracks_to_table(Ry["t"], Ry["amp"], Ry["tracks"], ref_tpl, S.MINTR)
            gdy = analyze_ghosts_exact(ty, dy, sy, lvly, +1 if ref_tpl == 0 else -1)
            pky = np.rint(np.asarray(ty) * FS).astype(int)
            cCy, vCy, Ly = gcc_curves(S, B4_y[r_c], B4_y[2], pky, FS, MAXLAG_4CH)
            cDy, vDy, _ = gcc_curves(S, B4_y[r_c], B4_y[3], pky, FS, MAXLAG_4CH)
            w2_rows = []
            for g_sid, meta in sorted(gdy["g50_meta"].items()):
                ts_g = np.asarray([ty[i] for i in gdy["src_clicks"][g_sid]])
                is_planted_w2 = any(
                    sum(1 for x in w2["t_p0"] if np.any(np.abs(ts_g - x) <= 0.0025)) >= 5
                    for _, w2 in pairs_w
                )
                if not is_planted_w2:
                    continue
                verdict, pl_off, pl_pre, m_ev = classify_zero_shift_v2(
                    S, B4_y, (2, 3), r_c, ty, gdy, cCy, vCy, cDy, vDy, Ly,
                    g_sid, meta["leader"], test_bearing=None, fs=FS,
                )
                w2_rows.append(dict(verdict=verdict, pl_off=pl_off, pl_pre=pl_pre, m_ev=m_ev))
            out["witness_s2b"][sc_key] = w2_rows

        # 2. S1a_p1_louder, S1c_ref_echo, S1d_4ch_echo, S2_close_2w
        for sc_name, seed_off in (("S1a_p1_louder", 313), ("S1c_ref_echo", 367), ("S1d_4ch_echo", 419), ("S2_close_2w", 521)):
            rng = np.random.default_rng(gid_seed + seed_off)
            Y4 = [x.copy() for x in X4]
            planted = []
            for st0 in np.arange(2.0, dur - 3.0, 4.5):
                wr, wnr = tpls[int(rng.integers(len(tpls)))]
                sc = float(rng.uniform(1.1, 1.5))
                pace = float(rng.uniform(0.065, 0.105))
                ts = st0 + np.concatenate([[0.0], np.cumsum(pace * (1.0 + 0.04 * rng.standard_normal(11)))])
                d12 = float(rng.uniform(-0.020, 0.020))
                dC = float(rng.uniform(-0.020, 0.020))
                dD = float(rng.uniform(-0.020, 0.020))
                if sc_name == "S1a_p1_louder":
                    ipi = float(rng.uniform(0.0038, 0.0068))
                    for ti in ts:
                        for ch, dj, wv, ge in ((r_c, 0.0, wr, 1.0), (nr_c, d12, wnr, 1.0), (2, dC, wr, gC_eq), (3, dD, wnr, gD_eq)):
                            add_pulse(Y4[ch], ti + dj, wv, pre_s, sc * ge * 0.70, FS)
                            add_pulse(Y4[ch], ti + dj + ipi, wv, pre_s, sc * ge * 1.15, FS)
                    planted.append(dict(t_p0=ts, ipi=ipi, d12=d12))
                elif sc_name == "S1c_ref_echo":
                    elag = float(rng.uniform(0.010, 0.030))
                    for ti in ts:
                        for ch, dj, wv, ge in ((r_c, 0.0, wr, 1.0), (nr_c, d12, wnr, 1.0), (2, dC, wr, gC_eq), (3, dD, wnr, gD_eq)):
                            add_pulse(Y4[ch], ti + dj, wv, pre_s, sc * ge, FS)
                        add_pulse(Y4[r_c], ti + elag, wr, pre_s, sc * 0.90, FS)
                    planted.append(dict(t_p0=ts, ipi=0.0, d12=d12))
                elif sc_name == "S1d_4ch_echo":
                    elag = float(rng.uniform(0.012, 0.032))
                    for ti in ts:
                        for ch, dj, wv, ge in ((r_c, 0.0, wr, 1.0), (nr_c, d12, wnr, 1.0), (2, dC, wr, gC_eq), (3, dD, wnr, gD_eq)):
                            add_pulse(Y4[ch], ti + dj, wv, pre_s, sc * ge, FS)
                            add_pulse(Y4[ch], ti + dj + elag, wv, pre_s, sc * ge * 0.65, FS)
                    planted.append(dict(t_p0=ts, ipi=0.0, d12=d12))
                elif sc_name == "S2_close_2w":
                    wr2, wnr2 = tpls[(int(rng.integers(len(tpls))) + 1) % len(tpls)]
                    dt2 = float(rng.uniform(0.004, 0.010))
                    ts2 = ts + dt2 + rng.uniform(-0.001, 0.001, size=len(ts))
                    d12_2 = d12 + (0.010 if d12 < 0 else -0.010)
                    dC_2 = dC + (0.012 if dC < 0 else -0.012)
                    dD_2 = dD + (0.012 if dD < 0 else -0.012)
                    for ti in ts:
                        for ch, dj, wv, ge in ((r_c, 0.0, wr, 1.0), (nr_c, d12, wnr, 1.0), (2, dC, wr, gC_eq), (3, dD, wnr, gD_eq)):
                            add_pulse(Y4[ch], ti + dj, wv, pre_s, sc * ge, FS)
                    for ti in ts2:
                        for ch, dj, wv, ge in ((r_c, 0.0, wr2, 1.0), (nr_c, d12_2, wnr2, 1.0), (2, dC_2, wr2, gC_eq), (3, dD_2, wnr2, gD_eq)):
                            add_pulse(Y4[ch], ti + dj, wv, pre_s, sc * ge, FS)
                    planted.append(dict(t_p0=ts, ipi=0.0, d12=d12))
                    planted.append(dict(t_p0=ts2, ipi=0.0, d12=d12_2))
            eval_both(sc_name, Y4, planted)

    print(f"  [{role}] {gid} ({date}) tr12=True j4_tr={len(j4['tracks'])} sh_tr={len(j4_sh['tracks'])} g50={len(gd_v0['g50'])}->{len(gd_j4['g50'])}", flush=True)
    return out


def summarize_cohort(title: str, rows: list[dict], lines: list[str]) -> dict:
    ok = [r for r in rows if r["tr12"]]
    dates = sorted({r["date"] for r in ok})
    lines.append(f"\n================ {title} ================")
    lines.append(f"Groups total={len(rows)}, p12-trusted={len(ok)} across {len(dates)} dates ({', '.join(dates) if dates else 'none'})")

    lines.append("\n[PART 1] Witness v2 (Zero-Shift Same-3D Physical Duplicate Witness)")
    for gain_k in ("S2b_1.00x", "S2b_0.25x", "S2b_0.00x"):
        ws = [x for r in ok for x in r["witness_s2b"].get(gain_k, [])]
        n = len(ws)
        nD = sum(x["verdict"] == "D" for x in ws)
        nF = sum(x["verdict"] == "F" for x in ws)
        nU = sum(x["verdict"] == "U" for x in ws)
        nPo = sum(x["pl_off"] for x in ws)
        nPp = sum(x["pl_pre"] for x in ws)
        lines.append(
            f"  Adversarial {gain_k:9s}: N={n:3d}  D={nD:3d} ({100*nD/max(1,n):5.1f}%)  "
            f"F={nF:3d} ({100*nF/max(1,n):5.1f}%)  U={nU:3d}  pl_off={nPo}  pl_pre={nPp}"
        )
    mm = [x for r in ok for x in r["witness_mismatch"]]
    nm = len(mm)
    mD = sum(x["verdict"] == "D" for x in mm)
    lines.append(f"  Real mismatched-whale ctrl: N={nm:3d}  false_D={mD:3d} ({100*mD/max(1,nm):5.2f}%)")

    real_w = [x for r in ok for x in r["witness_real"]]
    nr = len(real_w)
    rD = sum(x["verdict"] == "D" for x in real_w)
    rF = sum(x["verdict"] == "F" for x in real_w)
    rU = sum(x["verdict"] == "U" for x in real_w)
    rPo = sum(x["pl_off"] for x in real_w)
    rPp = sum(x["pl_pre"] for x in real_w)
    net_pool = 100.0 * (rD - max(rPo, rPp)) / max(1, nr)

    by_d = defaultdict(list)
    for x in real_w:
        by_d[x["date"]].append(x)
    d_nets = []
    pos_dates = 0
    for d_str in sorted(by_d):
        xs = by_d[d_str]
        dd = sum(x["verdict"] == "D" for x in xs)
        df = sum(x["verdict"] == "F" for x in xs)
        du = sum(x["verdict"] == "U" for x in xs)
        dp = max(sum(x["pl_off"] for x in xs), sum(x["pl_pre"] for x in xs))
        dn = 100.0 * (dd - dp) / len(xs)
        d_nets.append(dn)
        if dn > 0:
            pos_dates += 1
        lines.append(f"    date {d_str}: N={len(xs):3d} D={dd:3d} F={df:3d} U={du:3d} max_pl={dp:2d} net={dn:+5.1f} pp")
    net_deq = sum(d_nets) / len(d_nets) if d_nets else 0.0
    lines.append(
        f"  Real ghost_50 pooled   : N={nr:3d}  D={rD:3d} ({100*rD/max(1,nr):5.1f}%)  "
        f"F={rF:3d} ({100*rF/max(1,nr):5.1f}%)  U={rU:3d}  pl_off={rPo}  pl_pre={rPp}  "
        f"net_pool={net_pool:+5.1f} pp  net_deq={net_deq:+5.1f} pp ({pos_dates}/{len(d_nets)} dates > 0)"
    )
    for mech in ("ipi", "ref_echo"):
        ms = [x for x in real_w if x["mech"] == mech]
        nmk = len(ms)
        mkD = sum(x["verdict"] == "D" for x in ms)
        mkF = sum(x["verdict"] == "F" for x in ms)
        mkU = sum(x["verdict"] == "U" for x in ms)
        mkP = max(sum(x["pl_off"] for x in ms), sum(x["pl_pre"] for x in ms))
        lines.append(
            f"    mech={mech:8s}         : N={nmk:3d}  D={mkD:3d} ({100*mkD/max(1,nmk):5.1f}%)  "
            f"F={mkF:3d}  U={mkU:3d}  max_pl={mkP}"
        )

    v0_tr = sum(r["j4_real"]["v0_tr"] for r in rows)
    v0_clk = sum(r["j4_real"]["v0_clk"] for r in rows)
    v0_g = sum(r["j4_real"]["v0_g50"] for r in rows)
    j4_tr = sum(r["j4_real"]["n_tracks"] for r in rows)
    j4_clk = sum(r["j4_real"]["n_clk"] for r in rows)
    j4_g = sum(r["j4_real"]["g50"] for r in rows)
    sh_tr = sum(r["j4_shift"]["n_tracks"] for r in rows)
    sh_clk = sum(r["j4_shift"]["n_clk"] for r in rows)
    loco_tot = sum(r["loco"]["n_overlap_pairs"] for r in rows)
    loco_ok = sum(r["loco"]["n_loco_pass"] for r in rows)

    lines.append("\n[PART 2A] Real Unfiltered Audio: V0_base vs joint4_v6 (ALL groups in cohort)")
    lines.append(f"  V0_base (pairwise 1-2): tracks={v0_tr:4d}, clicks={v0_clk:6d}, ghost_50={v0_g:3d} ({100*v0_g/max(1,v0_tr):5.1f}%)")
    lines.append(f"  joint4_v6 (4-ch 3D)   : tracks={j4_tr:4d}, clicks={j4_clk:6d}, ghost_50={j4_g:3d} ({100*j4_g/max(1,j4_tr):5.1f}%)")
    lines.append(f"  joint4_v6 SHIFT NULL  : tracks={sh_tr:4d}, clicks={sh_clk:6d} (false track rate = {100*sh_tr/max(1,j4_tr):.2f}%)")
    lines.append(f"  #456 LOCO >=2ms 3D sep: {loco_ok}/{loco_tot} ({100*loco_ok/max(1,loco_tot):.1f}%) overlapping joint4_v6 pairs")

    def agg_c(k):
        return {f: sum(r["cont"][k][f] for r in rows) for f in ("eligible", "missing", "ambig", "unique", "coherent")}
    cv0, cv0s, cj4, cj4s = agg_c("v0"), agg_c("v0_sh"), agg_c("j4"), agg_c("j4_sh")
    lines.append("  #2846-style 5-click ordinary continuity from independent ch2-3 (diagnostic):")
    lines.append(
        f"    ch2-3 -> V0_base(0,1): elig={cv0['eligible']:4d} uniq={cv0['unique']:3d} ({100*cv0['unique']/max(1,cv0['eligible']):4.1f}%) "
        f"1-label={cv0['coherent']:3d}/{cv0['unique']:3d} ({100*cv0['coherent']/max(1,cv0['unique']):5.1f}%) shift_uniq={cv0s['unique']}"
    )
    lines.append(
        f"    ch2-3 -> joint4_v6   : elig={cj4['eligible']:4d} uniq={cj4['unique']:3d} ({100*cj4['unique']/max(1,cj4['eligible']):4.1f}%) "
        f"1-label={cj4['coherent']:3d}/{cj4['unique']:3d} ({100*cj4['coherent']/max(1,cj4['unique']):5.1f}%) shift_uniq={cj4s['unique']}"
    )

    lines.append("\n[PART 2B] Head-to-Head Equal-SNR Planted 4-Ch Synthetic Suite (p12-trusted groups)")
    lines.append(f"  {'Scenario':14s} | {'V0_base recall (intact, ex, fj)':33s} | {'joint4_v6 recall (intact, ex, fj)':33s} | {'Delta J4 vs V0'}")
    syn_summary = {}
    for sc in ("S1a_p1_louder", "S1c_ref_echo", "S1d_4ch_echo", "S2_close_2w", "S2b_1.00x", "S2b_0.25x", "S2b_0.00x"):
        def agg_s(key):
            tc = sum(r["syn"][key]["tot"] for r in ok if key in r["syn"])
            rc = sum(r["syn"][key]["rec"] for r in ok if key in r["syn"])
            iw = sum(r["syn"][key]["intact"] for r in ok if key in r["syn"])
            nw = sum(r["syn"][key]["n_w"] for r in ok if key in r["syn"])
            ex = sum(r["syn"][key]["excess"] for r in ok if key in r["syn"])
            fj = sum(r["syn"][key]["false_joins"] for r in ok if key in r["syn"])
            dh = sum(r["syn"][key]["decoy_hijack"] for r in ok if key in r["syn"])
            nd = sum(r["syn"][key]["n_decoys"] for r in ok if key in r["syn"])
            return dict(tc=tc, rc=rc, pct=100.0 * rc / max(1, tc), iw=iw, nw=nw, ex=ex, fj=fj, dh=dh, nd=nd)
        v0 = agg_s(sc + "_V0")
        j4s = agg_s(sc + "_J4")
        syn_summary[sc] = dict(V0=v0, J4=j4s)
        extra = f" decoy_hijack J4={j4s['dh']}/{j4s['nd']} ({100*j4s['dh']/max(1,j4s['nd']):.1f}%)" if sc == "S2b_0.00x" else ""
        lines.append(
            f"  {sc:14s} | {v0['pct']:5.1f}% ({v0['iw']:3d}/{v0['nw']:3d}, ex={v0['ex']:3d}, fj={v0['fj']:2d}) | "
            f"{j4s['pct']:5.1f}% ({j4s['iw']:3d}/{j4s['nw']:3d}, ex={j4s['ex']:3d}, fj={j4s['fj']:2d}) | "
            f"rec {j4s['pct']-v0['pct']:+5.1f} pp, ex {v0['ex']}->{j4s['ex']}{extra}"
        )

    return dict(
        n_groups=len(rows), n_trusted=len(ok), n_dates=len(dates),
        witness_s2b={
            k: dict(
                n=len([x for r in ok for x in r["witness_s2b"].get(k, [])]),
                d=sum(x["verdict"] == "D" for r in ok for x in r["witness_s2b"].get(k, [])),
                f=sum(x["verdict"] == "F" for r in ok for x in r["witness_s2b"].get(k, [])),
                pl_off=sum(x["pl_off"] for r in ok for x in r["witness_s2b"].get(k, [])),
                pl_pre=sum(x["pl_pre"] for r in ok for x in r["witness_s2b"].get(k, [])),
            )
            for k in ("S2b_1.00x", "S2b_0.25x", "S2b_0.00x")
        },
        witness_mismatch=dict(n=nm, d=mD),
        witness_real=dict(n=nr, d=rD, f=rF, u=rU, pl_off=rPo, pl_pre=rPp, net_pool=net_pool, net_deq=net_deq, pos_dates=pos_dates, n_d=len(d_nets)),
        real_j4=dict(v0_tr=v0_tr, v0_g=v0_g, j4_tr=j4_tr, j4_g=j4_g, sh_tr=sh_tr, loco_ok=loco_ok, loco_tot=loco_tot),
        cont=dict(v0=cv0, j4=cj4, v0_sh=cv0s, j4_sh=cj4s),
        syn=syn_summary,
    )


def evaluate_frozen_gates(summary: dict, lines: list[str]) -> dict:
    """Evaluate pre-registered Claim 1 and Claim 2 engineering gates (defined in plan.md)."""
    lines.append("\n================ FROZEN ENGINEERING GATES ================")
    w_s2b = summary["witness_s2b"]
    c1_s2b_ok = all(
        (w_s2b[k]["n"] > 0 and (w_s2b[k]["d"] / w_s2b[k]["n"]) <= 0.05)
        for k in ("S2b_1.00x", "S2b_0.25x", "S2b_0.00x")
    ) and (w_s2b["S2b_0.00x"]["n"] > 0 and (w_s2b["S2b_0.00x"]["f"] / w_s2b["S2b_0.00x"]["n"]) <= 0.05)
    c1_mm_ok = summary["witness_mismatch"]["n"] > 0 and (summary["witness_mismatch"]["d"] / summary["witness_mismatch"]["n"]) <= 0.05
    wr = summary["witness_real"]
    c1_pl_ok = wr["n"] > 0 and (max(wr["pl_off"], wr["pl_pre"]) / wr["n"]) <= 0.05
    c1_net_ok = (wr["net_pool"] >= 20.0) and (wr["net_deq"] >= 20.0) and (wr["pos_dates"] > wr["n_d"] / 2.0)
    c1_pass = c1_s2b_ok and c1_mm_ok and c1_pl_ok and c1_net_ok
    lines.append(
        f"  CLAIM 1 (Witness v2 calibration + duplicate confirmation): {'PASS' if c1_pass else 'FAIL'} "
        f"[s2b_all3_D&0xF<=5%={c1_s2b_ok}, mismatch<=5%={c1_mm_ok}, pl<=5%={c1_pl_ok}, net>=20pp&maj={c1_net_ok}]"
    )

    rj = summary["real_j4"]
    syn = summary["syn"]
    sh_rate = 100.0 * rj["sh_tr"] / max(1, rj["j4_tr"])
    v0_g_rate = 100.0 * rj["v0_g"] / max(1, rj["v0_tr"])
    j4_g_rate = 100.0 * rj["j4_g"] / max(1, rj["j4_tr"])
    c2_shift_ok = (rj["j4_tr"] >= 50) and (sh_rate <= 1.0)
    c2_ghost_ok = (j4_g_rate <= 0.25 * v0_g_rate)
    c2_ex_ok = (
        syn["S1a_p1_louder"]["J4"]["ex"] <= 0.50 * syn["S1a_p1_louder"]["V0"]["ex"]
        and syn["S1c_ref_echo"]["J4"]["ex"] <= syn["S1c_ref_echo"]["V0"]["ex"]
        and syn["S1d_4ch_echo"]["J4"]["ex"] <= syn["S1d_4ch_echo"]["V0"]["ex"]
        and syn["S2b_1.00x"]["J4"]["ex"] <= syn["S2b_1.00x"]["V0"]["ex"]
    )
    c2_recall_ok = all(
        syn[sc]["J4"]["pct"] >= syn[sc]["V0"]["pct"] - 15.0
        for sc in ("S1a_p1_louder", "S1c_ref_echo", "S1d_4ch_echo", "S2_close_2w", "S2b_1.00x")
    ) and (syn["S1d_4ch_echo"]["J4"]["pct"] >= syn["S1d_4ch_echo"]["V0"]["pct"])
    c2_fj_ok = all(
        syn[sc]["J4"]["nw"] > 0 and (syn[sc]["J4"]["fj"] / syn[sc]["J4"]["nw"]) <= 0.05
        for sc in ("S2_close_2w", "S2b_1.00x")
    )
    c2_pass = c2_shift_ok and c2_ghost_ok and c2_ex_ok and c2_recall_ok and c2_fj_ok
    lines.append(
        f"  CLAIM 2 (joint4_v6 4-ch tracker vs V0_base): {'PASS' if c2_pass else 'FAIL'} "
        f"[shift<=1%={c2_shift_ok} ({sh_rate:.2f}%), ghost<=0.25xV0={c2_ghost_ok} ({j4_g_rate:.1f}% vs {v0_g_rate:.1f}%), "
        f"excess_red={c2_ex_ok}, recall_guard={c2_recall_ok}, false_join<=5%={c2_fj_ok}]"
    )
    return dict(claim1_pass=c1_pass, claim2_pass=c2_pass)


def main() -> int:
    ap = argparse.ArgumentParser(description="Watkins 4-channel Witness v2 and joint4_v6 tracker benchmark.")
    ap.add_argument("audio_dir", type=Path)
    ap.add_argument("--repo-root", type=Path, default=Path("."))
    ap.add_argument("--role", default="evaluation", choices=["development", "reused_s63w", "fresh_1972", "evaluation", "all"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out-txt", type=Path, default=None)
    ap.add_argument("--out-json", type=Path, default=None)
    args = ap.parse_args()

    t0 = time.time()
    exp_dir = args.repo_root / "experiments/watkins-joint4-tracker"
    groups, sha_map = load_manifest_and_groups(exp_dir, args.role)
    print(f"Running watkins-joint4-tracker role={args.role} on {len(groups)} groups (workers={args.workers})...", flush=True)

    tasks = [(g, sha_map, str(args.audio_dir.resolve()), str(args.repo_root.resolve())) for g in groups]
    if args.workers <= 1:
        results = [worker(tk) for tk in tasks]
    else:
        order = sorted(
            range(len(groups)),
            key=lambda i: -sum(
                (args.audio_dir / f"{st}.flac").stat().st_size
                for st in groups[i]["stems"]
                if (args.audio_dir / f"{st}.flac").exists()
            ),
        )
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            ordered_res = list(ex.map(worker, [tasks[i] for i in order]))
        results = [None] * len(groups)
        for idx, res in zip(order, ordered_res):
            results[idx] = res

    lines = [
        f"WATKINS JOINT 4-CHANNEL TRACKER & WITNESS V2 BENCHMARK (role={args.role})",
        f"Shifts: C=+{SHIFT_C_S}s, D=+{SHIFT_D_S}s (incommensurate with 1/60s & 1/50s per #456)",
    ]
    summaries = {}
    if args.role in ("evaluation", "all"):
        for sub_role, label in (
            ("development", "DEVELOPMENT COHORT (14 groups, 2 dates -- SPENT)"),
            ("reused_s63w", "REUSED S63W BENCHMARK (23 groups, 6 dates -- REUSED FROM #3021, NOT FRESH BLIND)"),
            ("fresh_1972", "FRESH 1972 TRANSFER CHECK (2 groups, 1 date -- UNTOUCHED PRIOR TO FREEZE, SMALL SUPPORT)"),
        ):
            sub_rows = [r for r in results if r["role"] == sub_role]
            if sub_rows:
                summaries[sub_role] = summarize_cohort(label, sub_rows, lines)
        eval_rows = [r for r in results if r["role"] in ("reused_s63w", "fresh_1972")]
        if eval_rows:
            summaries["evaluation"] = summarize_cohort("COMBINED EVALUATION (reused_s63w + fresh_1972)", eval_rows, lines)
            if "reused_s63w" in summaries:
                lines.append("\n--- Gates evaluated on REUSED S63W benchmark (23 groups, 6 dates) ---")
                summaries["gates_reused_s63w"] = evaluate_frozen_gates(summaries["reused_s63w"], lines)
            if "evaluation" in summaries:
                lines.append("\n--- Gates evaluated on COMBINED EVALUATION (25 groups, 7 dates) ---")
                summaries["gates_evaluation"] = evaluate_frozen_gates(summaries["evaluation"], lines)
    else:
        summaries[args.role] = summarize_cohort(f"COHORT: {args.role}", results, lines)
        summaries[f"gates_{args.role}"] = evaluate_frozen_gates(summaries[args.role], lines)

    lines.append(f"\nElapsed: {time.time() - t0:.1f}s")
    report = "\n".join(lines) + "\n"
    print(report)
    if args.out_txt:
        args.out_txt.write_text(report)
    if args.out_json:
        args.out_json.write_text(json.dumps(dict(role=args.role, summaries=summaries, groups=results), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
