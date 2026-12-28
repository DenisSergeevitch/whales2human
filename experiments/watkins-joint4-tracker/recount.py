#!/usr/bin/env python3
"""Independent blind plan-only verification script for watkins-joint4-tracker.

Re-implements Witness v2 (Claim 1) and joint4_v6 (Claim 2) directly from
plan.md and watkins-masters/separate.py, verifies SHA-256 of all evaluation
FLACs against inputs.sha256, and reports reused_s63w, fresh_1972, and combined
evaluation cohorts separately.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from scipy.fft import ifft, irfft, next_fast_len, rfft
from scipy.signal import find_peaks, hilbert

FS = 40000
BAND = (2000, 15000)
TPRE = 0.001
TPOST = 0.003
MINTR = 5

# Witness v2 constants (from plan.md Section 2)
U_COLLIDE_TOL = 0.0008
GHOST_LAG_LO = 0.002
GHOST_LAG_HI = 0.060
WITNESS_MAXLAG = 0.065
MASK_HALF = 0.0025
Z_STACK_MIN = 7.0
COH_MIN = 0.35
F_SEP_MIN = 0.002
F_MIRROR_TOL = 0.003
D_PEAK_TOL = 0.0006
D_H_MIN = 0.06
D_Z_MIN = 5.0
PL_OFF_SHIFT = 0.008
MISMATCH_SEP_MIN = 0.003

# joint4_v6 constants (from plan.md Section 3)
J4_MAXLAG = 0.060
J4_HMIN = 0.060
J4_MAD_K = 4.0
J4_PK_DIST = 0.0008
J4_SUP_T = 1.5
J4_SUP_D = 0.0012
J4_SUP_MIN = 2
J4_LINK_TOL = 0.0015
J4_ACTIVE = 3.0
J4_NMED = 7
J4_CAP = 6.0
J4_MERGE_DT = 0.015
J4_RESCUE_MINTR = 4
J4_RESCUE_TOL = 0.0012
J4_RESCUE_H = 0.050
J4_RESCUE_Z = 3.5
J4_U_TOL = 0.0015
J4_U_DT = 0.060
J4_ECHO_D = 0.0020
J4_ECHO_LO = 0.010
J4_ECHO_HI = 0.060
J4_DROP_FRAC = 0.40

# Incommensurate shifted-null offsets (seconds)
SHIFT_C_SEC = 23.137
SHIFT_D_SEC = 47.319

# Independent RNG seed for synthetic planted generator
INDEP_SEED = 20261225
N_PLANTED_TRIALS = 15


def load_separate_module(repo_root: Path):
    """Load experiments/watkins-masters/separate.py without relying on sys.path."""
    candidates = [
        repo_root / "experiments" / "watkins-masters" / "separate.py",
        Path(__file__).resolve().parent.parent / "watkins-masters" / "separate.py",
    ]
    for cand in candidates:
        if cand.is_file():
            spec = importlib.util.spec_from_file_location("separate", str(cand))
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
    raise FileNotFoundError("Could not locate experiments/watkins-masters/separate.py")


def resolve_spec_file(repo_root: Path, filename: str) -> Path:
    candidates = [
        repo_root / "experiments" / "watkins-joint4-tracker" / filename,
        Path(__file__).resolve().parent / filename,
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    raise FileNotFoundError(f"Could not locate {filename}")


@dataclass(frozen=True)
class GroupSpec:
    role: str
    gid: str
    date: str
    tape: str
    channels: tuple[str, str, str, str]


def parse_groups(path: Path) -> list[GroupSpec]:
    groups: list[GroupSpec] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 8:
            raise ValueError(f"Malformed groups.txt line: {line}")
        groups.append(
            GroupSpec(
                role=parts[0],
                gid=parts[1],
                date=parts[2],
                tape=parts[3],
                channels=(parts[4], parts[5], parts[6], parts[7]),
            )
        )
    return groups


def parse_sha256(path: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            raise ValueError(f"Malformed inputs.sha256 line: {line}")
        mapping[parts[1]] = parts[0].lower()
    return mapping


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


def verify_evaluation_flacs(audio_dir: Path, groups: list[GroupSpec], sha_map: dict[str, str]) -> int:
    verified = 0
    for grp in groups:
        for ch in grp.channels:
            fname = f"{ch}.flac"
            fpath = audio_dir / fname
            if not fpath.is_file():
                raise FileNotFoundError(f"Missing required evaluation FLAC: {fname}")
            if fname not in sha_map:
                raise KeyError(f"FLAC not listed in inputs.sha256: {fname}")
            actual = sha256_file(fpath)
            expected = sha_map[fname]
            if actual != expected:
                raise ValueError(f"SHA-256 mismatch for {fname}: got {actual}, expected {expected}")
            verified += 1
    return verified


def load_group_audio(audio_dir: Path, grp: GroupSpec) -> list[np.ndarray]:
    xs: list[np.ndarray] = []
    for ch in grp.channels:
        fpath = audio_dir / f"{ch}.flac"
        data, _hdr_sr = sf.read(str(fpath), dtype="float32", always_2d=False)
        if data.ndim != 1:
            raise ValueError(f"Expected mono FLAC for {ch}.flac, got shape {data.shape}")
        xs.append(np.ascontiguousarray(data, dtype=np.float32))
    n = min(len(x) for x in xs)
    return [x[:n] for x in xs]


# ---------------------------------------------------------------------------
# Signal processing primitives: GCC-PHAT, coherence, mains_hum_comb
# ---------------------------------------------------------------------------

def robust_stats(arr: np.ndarray) -> tuple[float, float]:
    med = float(np.median(arr))
    mad = float(np.median(np.abs(arr - med)))
    return med, mad


def robust_z(val: float, med: float, mad: float) -> float:
    return (val - med) / (1.4826 * mad + 1e-12)


def gcc_phat_batch(
    b_ref: np.ndarray,
    b_tgt: np.ndarray,
    pks: np.ndarray,
    fs: int,
    maxlag: float,
    batch_size: int = 128,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute analytic GCC-PHAT envelopes for clicks pks.

    Returns (valid_mask, curves) where curves has shape (len(pks), 2*L + 1)
    for valid clicks (zeros for invalid boundary clicks).
    """
    pre = int(TPRE * fs)
    post = int(TPOST * fs)
    L = int(round(maxlag * fs))
    nt = pre + post
    n_fft = next_fast_len(2 * nt + 2 * L)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / fs)
    fmask = (freqs >= BAND[0]) & (freqs <= BAND[1])
    fmask_sum = float(np.sum(fmask))
    scale = n_fft / (2.0 * fmask_sum)
    win = np.hanning(nt).astype(np.float64)

    n_pks = len(pks)
    n_lags = 2 * L + 1
    out = np.zeros((n_pks, n_lags), dtype=np.float32)
    n_len = min(len(b_ref), len(b_tgt))
    valid = (pks - pre - L >= 0) & (pks + post + L < n_len)
    v_idx = np.flatnonzero(valid)

    for start in range(0, len(v_idx), batch_size):
        chunk = v_idx[start:start + batch_size]
        m = len(chunk)
        t_mat = np.empty((m, nt), dtype=np.float64)
        s_mat = np.empty((m, nt + 2 * L), dtype=np.float64)
        for row, idx in enumerate(chunk):
            p = int(pks[idx])
            t_mat[row] = b_ref[p - pre:p + post] * win
            s_mat[row] = b_tgt[p - pre - L:p + post + L]
        T = rfft(t_mat, n=n_fft, axis=-1)
        S = rfft(s_mat, n=n_fft, axis=-1)
        R = S * np.conj(T)
        mag = np.abs(R)
        R = np.where(fmask[None, :] & (mag > 0.0), R / np.maximum(mag, 1e-30), 0.0)
        Z = np.zeros((m, n_fft), dtype=np.complex128)
        Z[:, :R.shape[1]] = 2.0 * R
        env = np.abs(ifft(Z, axis=-1))[:, :n_lags] * scale
        out[chunk] = env.astype(np.float32)

    return valid, out


def gcc_phat_local_peak(
    b_ref: np.ndarray,
    b_tgt: np.ndarray,
    pk: int,
    target_lag: float,
    tol_s: float,
    fs: int,
) -> tuple[float, float] | None:
    """Compute exact GCC-PHAT peak around target_lag +- tol_s when outside +-MAXLAG."""
    pre = int(TPRE * fs)
    post = int(TPOST * fs)
    nt = pre + post
    center = pk + int(round(target_lag * fs))
    half_w = int(math.ceil(tol_s * fs)) + 2
    n_len = min(len(b_ref), len(b_tgt))
    if pk - pre < 0 or pk + post > n_len:
        return None
    if center - pre - half_w < 0 or center + post + half_w >= n_len:
        return None

    # Use same FFT grid size as WITNESS_MAXLAG so PHAT normalization matches curve
    L_ref = int(round(WITNESS_MAXLAG * fs))
    n_fft = next_fast_len(2 * nt + 2 * L_ref)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / fs)
    fmask = (freqs >= BAND[0]) & (freqs <= BAND[1])
    scale = n_fft / (2.0 * float(np.sum(fmask)))
    win = np.hanning(nt).astype(np.float64)

    tmpl = b_ref[pk - pre:pk + post].astype(np.float64) * win
    seg = b_tgt[center - pre - half_w:center + post + half_w].astype(np.float64)
    T = rfft(tmpl, n=n_fft)
    S = rfft(seg, n=n_fft)
    R = S * np.conj(T)
    mag = np.abs(R)
    R = np.where(fmask & (mag > 0.0), R / np.maximum(mag, 1e-30), 0.0)
    Z = np.zeros(n_fft, dtype=np.complex128)
    Z[:len(R)] = 2.0 * R
    env = np.abs(ifft(Z))[:2 * half_w + 1] * scale

    lags = ((center - pk) + (np.arange(2 * half_w + 1) - half_w)) / float(fs)
    in_win = np.abs(lags - target_lag) <= tol_s + 1e-12
    if not np.any(in_win):
        return None
    sub_idx = np.flatnonzero(in_win)
    best_rel = int(sub_idx[int(np.argmax(env[sub_idx]))])
    h = float(env[best_rel])
    # Parabolic interpolation when interior
    v = float(lags[best_rel])
    if 0 < best_rel < len(env) - 1:
        den = float(env[best_rel - 1] - 2.0 * env[best_rel] + env[best_rel + 1])
        if den < 0.0:
            v += 0.5 * float(env[best_rel - 1] - env[best_rel + 1]) / den / float(fs)
    return h, v


def parabolic_lag(curve: np.ndarray, idx: int, L: int, fs: int) -> float:
    if 0 < idx < len(curve) - 1:
        den = float(curve[idx - 1] - 2.0 * curve[idx] + curve[idx + 1])
        if den < 0.0:
            delta = 0.5 * float(curve[idx - 1] - curve[idx + 1]) / den
            return (idx + delta - L) / float(fs)
    return (idx - L) / float(fs)


def waveform_coherence(
    ba: np.ndarray,
    bb: np.ndarray,
    ia: int,
    ib: int,
    fs: int,
    max_shift_ms: float = 0.60,
) -> float:
    """Max analytic waveform coherence between 4 ms windows within +-max_shift_ms.

    Uses normalized complex Hilbert cross-correlation (phase-shift invariant and
    matching the +-0.6 ms peak tolerance; 95th percentile on 2-15 kHz Gaussian
    noise is ~0.344, matching the 0.35 threshold in plan.md).
    """
    pre = int(TPRE * fs)
    post = int(TPOST * fs)
    nt = pre + post
    ms = int(round(max_shift_ms * 1e-3 * fs))
    if ia - pre < 0 or ia + post > len(ba):
        return 0.0
    if ib - pre - ms < 0 or ib + post + ms > len(bb):
        return 0.0
    a = ba[ia - pre:ia + post].astype(np.float64)
    if float(np.linalg.norm(a)) < 1e-12:
        return 0.0
    seg = bb[ib - pre - ms:ib + post + ms].astype(np.float64)
    if float(np.linalg.norm(seg)) < 1e-12:
        return 0.0
    ha = hilbert(a)
    nha = float(np.linalg.norm(ha))
    if nha < 1e-12:
        return 0.0
    hseg = hilbert(seg)
    windows = np.lib.stride_tricks.sliding_window_view(hseg, nt)
    norms = np.linalg.norm(windows, axis=1)
    good = norms > 1e-12
    if not np.any(good):
        return 0.0
    dots = np.abs(windows[good] @ np.conj(ha)) / (nha * norms[good])
    return float(np.max(dots))


def mains_hum_comb(t: np.ndarray) -> np.ndarray:
    """True continuous 14-18 ms 60 Hz mains comb detector (plan.md Section 3).

    Requires BOTH -p and +p neighbors within 0.15 ms in >= 30% of >= 18 detections
    per 2 s window so isolated 14-18 ms whale pairs/echoes are preserved.
    """
    lo, hi, tol, least, share = 0.014, 0.018, 0.00015, 18, 0.30
    bad = np.zeros(len(t), dtype=bool)
    if len(t) < least:
        return bad
    w = (t // 2.0).astype(int)
    periods = np.arange(lo, hi, 5e-5)
    for k in np.unique(w):
        idx = np.flatnonzero(w == k)
        m = len(idx)
        if m < least:
            continue
        tk = np.sort(t[idx])
        for p in periods:
            # Check +p neighbor via binary search (exact O(m log m))
            ip = np.searchsorted(tk, tk + p)
            ip_r = np.minimum(ip, m - 1)
            ip_l = np.maximum(ip - 1, 0)
            has_plus = (np.abs(tk[ip_r] - (tk + p)) <= tol) | (np.abs(tk[ip_l] - (tk + p)) <= tol)
            # Check -p neighbor via binary search
            im = np.searchsorted(tk, tk - p)
            im_r = np.minimum(im, m - 1)
            im_l = np.maximum(im - 1, 0)
            has_minus = (np.abs(tk[im_r] - (tk - p)) <= tol) | (np.abs(tk[im_l] - (tk - p)) <= tol)
            if float(np.mean(has_plus & has_minus)) >= share:
                bad[idx] = True
                break
    return bad


# ---------------------------------------------------------------------------
# V0_base, #2952 pairwise trust gate, and ghost_50
# ---------------------------------------------------------------------------

def run_v0_base(sep_mod: Any, x0: np.ndarray, x1: np.ndarray, fs: int) -> dict[str, Any]:
    res = sep_mod.separate(x0, x1, fs)
    tracks = [(q, d) for q, d in res["tracks"] if len(q) >= MINTR]
    return dict(
        ref=int(res["ref"]),
        snr=list(res["snr"]),
        t=np.asarray(res["t"], dtype=np.float64),
        amp=np.asarray(res["amp"], dtype=np.float64),
        tracks=tracks,
    )


def trust_gate_2952(t: np.ndarray, tracks: list[tuple[np.ndarray, np.ndarray]]) -> dict[str, Any]:
    """Plan-only approximation to the #2952 pairwise trust gate (c_dom >= 10, c_dom > c_opp, R_asym >= 2.0, R_ctrl >= 2.0).

    Evaluates cross-track click pairs (i, j) with dt = t_j - t_i in [2, 60] ms:
    - dom: physical non-ref u-collision |(t_j + d_j) - (t_i + d_i)| <= 0.8 ms
    - opp: opposite-sign mirror |(t_j - d_j) - (t_i - d_i)| <= 0.8 ms
    - ctrl: off-zero du sideband 2.0 ms <= |(t_j + d_j) - (t_i + d_i)| <= 10.0 ms,
            normalized to the 1.6 ms zero-window width (factor 1.6 / 16.0 = 0.1).
    Counts unique colliding trailing clicks (and also tracks pair counts for audit).
    """
    if len(tracks) < 2:
        return dict(c_dom=0, c_opp=0, c_ctrl=0.0, R_asym=0.0, R_ctrl=0.0, trusted=False)

    # Flatten track clicks sorted by t
    all_t: list[np.ndarray] = []
    all_d: list[np.ndarray] = []
    all_tr: list[np.ndarray] = []
    for tid, (q, d) in enumerate(tracks):
        all_t.append(t[q])
        all_d.append(d)
        all_tr.append(np.full(len(q), tid, dtype=np.int32))
    tt = np.concatenate(all_t)
    dd = np.concatenate(all_d)
    tr = np.concatenate(all_tr)
    order = np.argsort(tt)
    tt = tt[order]
    dd = dd[order]
    tr = tr[order]
    uu = tt + dd
    vv = tt - dd

    n = len(tt)
    dom_hit = np.zeros(n, dtype=bool)
    opp_hit = np.zeros(n, dtype=bool)
    sideband_centers = np.array(
        [-0.0092, -0.0076, -0.0060, -0.0044, -0.0028, 0.0028, 0.0044, 0.0060, 0.0076, 0.0092],
        dtype=np.float64,
    )
    ctrl_hits = np.zeros((len(sideband_centers), n), dtype=bool)
    dom_pairs = 0
    opp_pairs = 0

    # Two-pointer scan for dt = tt[j] - tt[i] in [2, 60] ms
    lo_ptr = 0
    hi_ptr = 0
    for j in range(n):
        tj = tt[j]
        while lo_ptr < j and tj - tt[lo_ptr] > GHOST_LAG_HI:
            lo_ptr += 1
        while hi_ptr < j and tj - tt[hi_ptr] >= GHOST_LAG_LO:
            hi_ptr += 1
        if hi_ptr <= lo_ptr:
            continue
        sl = slice(lo_ptr, hi_ptr)
        diff_tr = tr[sl] != tr[j]
        if not np.any(diff_tr):
            continue
        du_signed = uu[j] - uu[sl][diff_tr]
        du = np.abs(du_signed)
        dv = np.abs(vv[j] - vv[sl][diff_tr])
        nd = int(np.sum(du <= U_COLLIDE_TOL))
        no = int(np.sum(dv <= U_COLLIDE_TOL))
        if nd > 0:
            dom_hit[j] = True
            dom_pairs += nd
        if no > 0:
            opp_hit[j] = True
            opp_pairs += no
        # Evaluate 10 non-overlapping 1.6 ms off-zero sideband bins using same click-hit unit
        for sb_i, sc in enumerate(sideband_centers):
            if np.any(np.abs(du_signed - sc) <= U_COLLIDE_TOL):
                ctrl_hits[sb_i, j] = True

    c_dom = int(np.sum(dom_hit))
    c_opp = int(np.sum(opp_hit))
    c_ctrl = float(np.mean(np.sum(ctrl_hits, axis=1)))
    r_asym = float(c_dom) / max(float(c_opp), 1.0)
    r_ctrl = float(c_dom) / max(c_ctrl, 1.0)
    trusted = (c_dom >= 10) and (c_dom > c_opp) and (r_asym >= 2.0) and (r_ctrl >= 2.0)
    return dict(
        c_dom=c_dom,
        c_opp=c_opp,
        c_ctrl=c_ctrl,
        dom_pairs=dom_pairs,
        opp_pairs=opp_pairs,
        R_asym=r_asym,
        R_ctrl=r_ctrl,
        trusted=bool(trusted),
    )


def find_ghost_50(
    t: np.ndarray,
    tracks: list[tuple[np.ndarray, np.ndarray]],
    mode: str = "single",
) -> list[dict[str, Any]]:
    """Find ghost_50 tracks paired with their dominant leader p.

    mode='single': >= 50% of g's clicks collide in u = t + d (within 0.8 ms,
        lag in [2, 60] ms) with the single dominant leader track p.
    mode='union': >= 50% of g's clicks collide across the union of all other
        tracks p != g, then g is paired with its dominant leader p = argmax_p.
    """
    n_tr = len(tracks)
    if n_tr < 2:
        return []
    tr_t = [t[q] for q, _ in tracks]
    tr_u = [t[q] + d for q, d in tracks]

    ghosts: list[dict[str, Any]] = []
    for g in range(n_tr):
        qg, _ = tracks[g]
        ng = len(qg)
        if ng < MINTR:
            continue
        tg = tr_t[g]
        ug = tr_u[g]
        hit_any = np.zeros(ng, dtype=bool)
        best_p = -1
        best_matches: list[tuple[int, int, float]] = []
        best_med_uerr = 999.0

        for p in range(n_tr):
            if p == g:
                continue
            tp = tr_t[p]
            up = tr_u[p]
            if tp[0] > tg[-1] - GHOST_LAG_LO or tp[-1] < tg[0] - GHOST_LAG_HI:
                continue
            matches: list[tuple[int, int, float]] = []
            uerrs: list[float] = []
            for kg in range(ng):
                tk = tg[kg]
                lo = int(np.searchsorted(tp, tk - GHOST_LAG_HI, side="left"))
                hi = int(np.searchsorted(tp, tk - GHOST_LAG_LO, side="right"))
                if hi <= lo:
                    continue
                errs = np.abs(ug[kg] - up[lo:hi])
                bi = int(np.argmin(errs))
                if errs[bi] <= U_COLLIDE_TOL:
                    jp = lo + bi
                    matches.append((kg, jp, float(tk - tp[jp])))
                    uerrs.append(float(errs[bi]))
                    hit_any[kg] = True
            if len(matches) > len(best_matches) or (
                len(matches) == len(best_matches)
                and len(matches) > 0
                and float(np.median(uerrs)) < best_med_uerr
            ):
                best_p = p
                best_matches = matches
                best_med_uerr = float(np.median(uerrs)) if uerrs else 999.0

        qualifies = (
            (len(best_matches) >= 0.5 * ng)
            if mode == "single"
            else (float(np.mean(hit_any)) >= 0.50)
        )
        if best_p >= 0 and qualifies:
            lags = np.array([m[2] for m in best_matches], dtype=np.float64)
            ghosts.append(
                dict(
                    g=g,
                    p=best_p,
                    n_g=ng,
                    n_match=len(best_matches),
                    frac=(len(best_matches) / float(ng)) if mode == "single" else float(np.mean(hit_any)),
                    med_lag=float(np.median(lags)),
                    matches=best_matches,
                )
            )
    return ghosts


# ---------------------------------------------------------------------------
# Claim 1: Witness v2
# ---------------------------------------------------------------------------

def estimate_track_cd_bearing(
    b_ref: np.ndarray,
    bc: np.ndarray,
    bd: np.ndarray,
    pks: np.ndarray,
    fs: int,
) -> dict[str, Any]:
    """Step 1: stacked GCC-PHAT lags (mc, md) on channels C and D."""
    L = int(round(WITNESS_MAXLAG * fs))
    vc, rc = gcc_phat_batch(b_ref, bc, pks, fs, WITNESS_MAXLAG)
    vd, rd = gcc_phat_batch(b_ref, bd, pks, fs, WITNESS_MAXLAG)
    v = vc & vd
    if int(np.sum(v)) < 3:
        return dict(valid=False, mc=0.0, md=0.0, zc=0.0, zd=0.0)
    sc = np.mean(rc[v], axis=0)
    sd = np.mean(rd[v], axis=0)
    ic = int(np.argmax(sc))
    id_ = int(np.argmax(sd))
    mc = parabolic_lag(sc, ic, L, fs)
    md = parabolic_lag(sd, id_, L, fs)
    med_c, mad_c = robust_stats(sc)
    med_d, mad_d = robust_stats(sd)
    zc = robust_z(float(sc[ic]), med_c, mad_c)
    zd = robust_z(float(sd[id_]), med_d, mad_d)
    return dict(
        valid=bool(zc >= Z_STACK_MIN and zd >= Z_STACK_MIN),
        mc=float(mc),
        md=float(md),
        zc=float(zc),
        zd=float(zd),
    )


def eval_zero_shift_target_on_masked(
    b_ref: np.ndarray,
    bc_m: np.ndarray,
    bd_m: np.ndarray,
    g_pks: np.ndarray,
    lags: np.ndarray,
    rc: np.ndarray,
    rd: np.ndarray,
    valid: np.ndarray,
    target_c: float,
    target_d: float,
    fs: int,
) -> dict[str, Any]:
    """Step 5 per-click test at (target_c, target_d) plus pl_pre and pl_off placebos."""
    L = int(round(WITNESS_MAXLAG * fs))
    tol_samps = int(round(D_PEAK_TOL * fs))
    n_lags = 2 * L + 1

    def check_one(
        pk: int,
        c_curve: np.ndarray,
        d_curve: np.ndarray,
        med_c: float,
        mad_c: float,
        med_d: float,
        mad_d: float,
        tc: float,
        td: float,
    ) -> bool:
        # C channel
        if abs(tc) + D_PEAK_TOL <= WITNESS_MAXLAG:
            ic0 = int(round(tc * fs)) + L
            lo_c = max(0, ic0 - tol_samps)
            hi_c = min(n_lags, ic0 + tol_samps + 1)
            sub_c = c_curve[lo_c:hi_c]
            bi_c = lo_c + int(np.argmax(sub_c))
            hc = float(c_curve[bi_c])
            lc = parabolic_lag(c_curve, bi_c, L, fs)
        else:
            res_c = gcc_phat_local_peak(b_ref, bc_m, pk, tc, D_PEAK_TOL, fs)
            if res_c is None:
                return False
            hc, lc = res_c
        if hc < D_H_MIN or robust_z(hc, med_c, mad_c) < D_Z_MIN:
            return False

        # D channel
        if abs(td) + D_PEAK_TOL <= WITNESS_MAXLAG:
            id0 = int(round(td * fs)) + L
            lo_d = max(0, id0 - tol_samps)
            hi_d = min(n_lags, id0 + tol_samps + 1)
            sub_d = d_curve[lo_d:hi_d]
            bi_d = lo_d + int(np.argmax(sub_d))
            hd = float(d_curve[bi_d])
            ld = parabolic_lag(d_curve, bi_d, L, fs)
        else:
            res_d = gcc_phat_local_peak(b_ref, bd_m, pk, td, D_PEAK_TOL, fs)
            if res_d is None:
                return False
            hd, ld = res_d
        if hd < D_H_MIN or robust_z(hd, med_d, mad_d) < D_Z_MIN:
            return False

        coh = waveform_coherence(
            bc_m,
            bd_m,
            int(round(pk + lc * fs)),
            int(round(pk + ld * fs)),
            fs,
        )
        return coh >= COH_MIN

    m_eval = 0
    n_main = 0
    n_pre = 0
    n_off = 0
    for idx in range(len(g_pks)):
        if not valid[idx]:
            continue
        m_eval += 1
        pk = int(g_pks[idx])
        lag = float(lags[idx])
        c_curve = rc[idx]
        d_curve = rd[idx]
        med_c, mad_c = robust_stats(c_curve)
        med_d, mad_d = robust_stats(d_curve)

        if check_one(pk, c_curve, d_curve, med_c, mad_c, med_d, mad_d, target_c, target_d):
            n_main += 1
        if check_one(
            pk, c_curve, d_curve, med_c, mad_c, med_d, mad_d,
            target_c - 2.0 * lag, target_d - 2.0 * lag,
        ):
            n_pre += 1
        if check_one(
            pk, c_curve, d_curve, med_c, mad_c, med_d, mad_d,
            target_c + PL_OFF_SHIFT, target_d - PL_OFF_SHIFT,
        ):
            n_off += 1

    main_pass = (m_eval >= 3) and (n_main >= 0.5 * m_eval)
    pre_pass = (m_eval >= 3) and (n_pre >= 0.5 * m_eval)
    off_pass = (m_eval >= 3) and (n_off >= 0.5 * m_eval)
    is_d = bool(main_pass and (not pre_pass) and (not off_pass))
    return dict(
        m_eval=m_eval,
        n_main=n_main,
        n_pre=n_pre,
        n_off=n_off,
        main_pass=main_pass,
        pl_pre=pre_pass,
        pl_off=off_pass,
        is_d=is_d,
    )


def evaluate_witness_v2_on_tracks(
    b_ref: np.ndarray,
    bc: np.ndarray,
    bd: np.ndarray,
    t: np.ndarray,
    tracks: list[tuple[np.ndarray, np.ndarray]],
    ghosts: list[dict[str, Any]],
    fs: int,
    run_mismatch_ctrl: bool = True,
) -> dict[str, Any]:
    """Run Witness v2 on all ghost_50 tracks in one recording."""
    if not ghosts:
        return dict(records=[], mismatch_n=0, mismatch_false_d=0)

    L = int(round(WITNESS_MAXLAG * fs))
    mask_half = int(round(MASK_HALF * fs))
    n_len = min(len(b_ref), len(bc), len(bd))

    # Precompute track C/D bearings for leaders (and all tracks if mismatch control requested)
    bearings: dict[int, dict[str, Any]] = {}
    needed = set(range(len(tracks))) if run_mismatch_ctrl else {gh["p"] for gh in ghosts}
    for tid in needed:
        q, _ = tracks[tid]
        pks = np.round(t[q] * fs).astype(np.int64)
        bearings[tid] = estimate_track_cd_bearing(b_ref, bc, bd, pks, fs)

    valid_other_ids = [tid for tid, info in bearings.items() if info["valid"]]

    # Work on writable copies of C and D, masking and restoring slices per ghost
    bc_m = np.array(bc[:n_len], dtype=np.float32, copy=True)
    bd_m = np.array(bd[:n_len], dtype=np.float32, copy=True)

    records: list[dict[str, Any]] = []
    mismatch_n = 0
    mismatch_false_d = 0

    for gh_idx, gh in enumerate(ghosts):
        g_id = gh["g"]
        p_id = gh["p"]
        med_lag = gh["med_lag"]
        lb = bearings[p_id]

        if not lb["valid"]:
            records.append(
                dict(
                    g=g_id, p=p_id, med_lag=med_lag, label="U",
                    pl_pre=False, pl_off=False, leader_valid=False,
                )
            )
            continue

        mc_p = lb["mc"]
        md_p = lb["md"]

        # Step 2: Mask leader p's own p0 arrival (+-2.5 ms) on C and D
        qp, _ = tracks[p_id]
        p_pks = np.round(t[qp] * fs).astype(np.int64)
        saved_c: list[tuple[int, int, np.ndarray]] = []
        saved_d: list[tuple[int, int, np.ndarray]] = []
        for pk_p in p_pks:
            ic = int(round(pk_p + mc_p * fs))
            a_c, b_c = max(0, ic - mask_half), min(n_len, ic + mask_half + 1)
            if b_c > a_c:
                saved_c.append((a_c, b_c, bc_m[a_c:b_c].copy()))
                bc_m[a_c:b_c] = 0.0
            id_ = int(round(pk_p + md_p * fs))
            a_d, b_d = max(0, id_ - mask_half), min(n_len, id_ + mask_half + 1)
            if b_d > a_d:
                saved_d.append((a_d, b_d, bd_m[a_d:b_d].copy()))
                bd_m[a_d:b_d] = 0.0

        try:
            qg, _ = tracks[g_id]
            all_g_pks = np.round(t[qg] * fs).astype(np.int64)

            # Step 3: GCC-PHAT curves from B_ref at g's clicks to masked Bc_m, Bd_m
            vc_all, rc_all = gcc_phat_batch(b_ref, bc_m, all_g_pks, fs, WITNESS_MAXLAG)
            vd_all, rd_all = gcc_phat_batch(b_ref, bd_m, all_g_pks, fs, WITNESS_MAXLAG)
            v_all = vc_all & vd_all

            # Step 4: Distinct-3D (F) check on masked stacked top-1
            is_f = False
            if int(np.sum(v_all)) >= 3:
                sc_g = np.mean(rc_all[v_all], axis=0)
                sd_g = np.mean(rd_all[v_all], axis=0)
                ic_g = int(np.argmax(sc_g))
                id_g = int(np.argmax(sd_g))
                mc_g = parabolic_lag(sc_g, ic_g, L, fs)
                md_g = parabolic_lag(sd_g, id_g, L, fs)
                med_cg, mad_cg = robust_stats(sc_g)
                med_dg, mad_dg = robust_stats(sd_g)
                zc_g = robust_z(float(sc_g[ic_g]), med_cg, mad_cg)
                zd_g = robust_z(float(sd_g[id_g]), med_dg, mad_dg)

                if zc_g >= Z_STACK_MIN and zd_g >= Z_STACK_MIN:
                    cohs = [
                        waveform_coherence(
                            bc_m, bd_m,
                            int(round(int(all_g_pks[k]) + mc_g * fs)),
                            int(round(int(all_g_pks[k]) + md_g * fs)),
                            fs,
                        )
                        for k in np.flatnonzero(v_all)
                    ]
                    med_coh = float(np.median(cohs)) if cohs else 0.0
                    sep_p = max(abs(mc_g - mc_p), abs(md_g - md_p))
                    near_mirror = (
                        abs(mc_g - (mc_p - med_lag)) <= F_MIRROR_TOL
                        and abs(md_g - (md_p - med_lag)) <= F_MIRROR_TOL
                    )
                    if med_coh >= COH_MIN and sep_p > F_SEP_MIN and (not near_mirror):
                        is_f = True

            # Step 5: Per-click D check + placebos on matched clicks of g
            m_k_idx = np.array([m[0] for m in gh["matches"]], dtype=np.int64)
            m_lags = np.array([m[2] for m in gh["matches"]], dtype=np.float64)
            m_pks = all_g_pks[m_k_idx]
            m_rc = rc_all[m_k_idx]
            m_rd = rd_all[m_k_idx]
            m_valid = v_all[m_k_idx]

            d_res = eval_zero_shift_target_on_masked(
                b_ref, bc_m, bd_m, m_pks, m_lags, m_rc, m_rd, m_valid, mc_p, md_p, fs
            )
            if is_f:
                label = "F"
            elif d_res["is_d"]:
                label = "D"
            else:
                label = "U"

            records.append(
                dict(
                    g=g_id,
                    p=p_id,
                    med_lag=med_lag,
                    label=label,
                    pl_pre=bool(d_res["pl_pre"]),
                    pl_off=bool(d_res["pl_off"]),
                    leader_valid=True,
                )
            )

            # Step 6: Zero-circularity real-audio mismatched-whale bearing control
            if run_mismatch_ctrl:
                cands = [
                    oid for oid in valid_other_ids
                    if oid != g_id and oid != p_id
                    and max(abs(bearings[oid]["mc"] - mc_p), abs(bearings[oid]["md"] - md_p)) > MISMATCH_SEP_MIN
                ]
                if cands:
                    # Deterministic selection independent of g's own C/D bearing
                    chosen = cands[(gh_idx * 7 + g_id * 13) % len(cands)]
                    ob = bearings[chosen]
                    mm_res = eval_zero_shift_target_on_masked(
                        b_ref, bc_m, bd_m, m_pks, m_lags, m_rc, m_rd, m_valid,
                        ob["mc"], ob["md"], fs,
                    )
                    if mm_res["m_eval"] >= 3:
                        mismatch_n += 1
                        if mm_res["is_d"]:
                            mismatch_false_d += 1
        finally:
            for a_c, b_c, orig in reversed(saved_c):
                bc_m[a_c:b_c] = orig
            for a_d, b_d, orig in reversed(saved_d):
                bd_m[a_d:b_d] = orig

    return dict(
        records=records,
        mismatch_n=mismatch_n,
        mismatch_false_d=mismatch_false_d,
    )


# ---------------------------------------------------------------------------
# Claim 2: joint4_v6 3D TDOA tracker
# ---------------------------------------------------------------------------

def run_joint4_v6(
    sep_mod: Any,
    xs: list[np.ndarray],
    fs: int,
    band_cache: list[np.ndarray] | None = None,
    det_cache: list[tuple[np.ndarray, np.ndarray, float]] | None = None,
) -> dict[str, Any]:
    """Independent implementation of joint4_v6 directly from plan.md Section 3."""
    B = band_cache if band_cache is not None else [sep_mod.band(x, fs) for x in xs]
    D = det_cache if det_cache is not None else [sep_mod.detect(b, fs) for b in B]

    # Reference channel: better click-to-floor ratio of pair (ch0, ch1), matching V0_base
    r = int(D[1][2] > D[0][2])
    non_refs = [1 - r, 2, 3]
    b_ref = B[r]
    b_nrs = [B[c] for c in non_refs]

    # Screen true continuous 14-18 ms 60 Hz mains combs via mains_hum_comb
    bad_wins = [np.unique(d[0][mains_hum_comb(d[0] / float(fs))] // (2 * fs)) for d in D]
    bad_union = np.concatenate(bad_wins) if any(len(z) for z in bad_wins) else np.array([], dtype=np.int64)

    pk, amp, _ = D[r]
    if len(bad_union) > 0:
        ok = ~np.isin(pk // (2 * fs), bad_union)
        pk = pk[ok]
        amp = amp[ok]
    t = pk / float(fs)
    n_clicks = len(pk)
    if n_clicks == 0:
        return dict(ref=r, t=t, amp=amp, tracks=[])

    med_amp = float(np.median(amp)) + 1e-12
    L = int(round(J4_MAXLAG * fs))
    pk_dist = int(round(J4_PK_DIST * fs))

    # Step 1: Extract top-3 PHAT peaks per non-ref channel + cache rescue peaks
    top3_per_ch: list[list[list[tuple[float, float]]]] = [[], [], []]
    rescue_per_ch: list[list[list[tuple[float, float, float]]]] = [[], [], []]

    for ch_idx, b_nr in enumerate(b_nrs):
        valid, curves = gcc_phat_batch(b_ref, b_nr, pk, fs, J4_MAXLAG)
        t3_list: list[list[tuple[float, float]]] = []
        res_list: list[list[tuple[float, float, float]]] = []
        for i in range(n_clicks):
            if not valid[i]:
                t3_list.append([])
                res_list.append([])
                continue
            c = curves[i]
            med, mad = robust_stats(c)
            thr_top = max(J4_HMIN, med + J4_MAD_K * mad)
            loc, _ = find_peaks(c, height=J4_RESCUE_H, distance=pk_dist)
            if len(loc) == 0:
                t3_list.append([])
                res_list.append([])
                continue
            ord_idx = loc[np.argsort(c[loc])[::-1][:12]]
            t3: list[tuple[float, float]] = []
            rp: list[tuple[float, float, float]] = []
            for idx_pk in ord_idx:
                h_val = float(c[idx_pk])
                z_val = robust_z(h_val, med, mad)
                v_lag = parabolic_lag(c, int(idx_pk), L, fs)
                if h_val >= J4_RESCUE_H and z_val >= J4_RESCUE_Z:
                    rp.append((v_lag, h_val, z_val))
                if h_val >= thr_top and len(t3) < 3:
                    t3.append((v_lag, h_val))
            t3_list.append(t3)
            res_list.append(rp)
        top3_per_ch[ch_idx] = t3_list
        rescue_per_ch[ch_idx] = res_list

    # Form all up to 3x3x3 = 27 3D tuples (d1, d2, d3, h)
    tup_i: list[int] = []
    tup_d1: list[float] = []
    tup_d2: list[float] = []
    tup_d3: list[float] = []
    tup_h: list[float] = []

    for i in range(n_clicks):
        p1, p2, p3 = top3_per_ch[0][i], top3_per_ch[1][i], top3_per_ch[2][i]
        if not (p1 and p2 and p3):
            continue
        for d1, h1 in p1:
            for d2, h2 in p2:
                for d3, h3 in p3:
                    tup_i.append(i)
                    tup_d1.append(d1)
                    tup_d2.append(d2)
                    tup_d3.append(d3)
                    tup_h.append(h1 + h2 + h3)

    if not tup_i:
        return dict(ref=r, t=t, amp=amp, tracks=[])

    arr_i = np.asarray(tup_i, dtype=np.int32)
    arr_t = t[arr_i]
    arr_d1 = np.asarray(tup_d1, dtype=np.float64)
    arr_d2 = np.asarray(tup_d2, dtype=np.float64)
    arr_d3 = np.asarray(tup_d3, dtype=np.float64)
    arr_h = np.asarray(tup_h, dtype=np.float64)
    n_tup = len(arr_i)

    # Exact O(N) 3D spatial-hash support (>= 2 other clicks within +-1.5 s and +-1.2 ms)
    cell = J4_SUP_D
    bx = np.floor(arr_d1 / cell).astype(np.int32)
    by = np.floor(arr_d2 / cell).astype(np.int32)
    bz = np.floor(arr_d3 / cell).astype(np.int32)

    buckets: dict[tuple[int, int, int], list[int]] = {}
    for k in range(n_tup):
        key = (int(bx[k]), int(by[k]), int(bz[k]))
        buckets.setdefault(key, []).append(k)

    # Convert buckets to arrays for fast cell-level neighborhood lookup
    bucket_arrs: dict[tuple[int, int, int], np.ndarray] = {
        key: np.asarray(idxs, dtype=np.int32) for key, idxs in buckets.items()
    }

    sup_cnt = np.zeros(n_tup, dtype=np.int32)
    for key, cell_idxs in bucket_arrs.items():
        cx, cy, cz = key
        nbr_lists: list[np.ndarray] = []
        tot_nbr = 0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    na = bucket_arrs.get((cx + dx, cy + dy, cz + dz))
                    if na is not None:
                        nbr_lists.append(na)
                        tot_nbr += len(na)
        # Cannot have >= 2 other clicks if total tuples in 27-neighborhood < 3
        if tot_nbr < 3:
            continue
        nbr_all = nbr_lists[0] if len(nbr_lists) == 1 else np.concatenate(nbr_lists)
        ord_n = np.argsort(arr_t[nbr_all])
        nbr_all = nbr_all[ord_n]
        nt_arr = arr_t[nbr_all]
        ni_arr = arr_i[nbr_all]
        nd1_arr = arr_d1[nbr_all]
        nd2_arr = arr_d2[nbr_all]
        nd3_arr = arr_d3[nbr_all]

        for k in cell_idxs:
            tk = arr_t[k]
            lo = int(np.searchsorted(nt_arr, tk - J4_SUP_T, side="left"))
            hi = int(np.searchsorted(nt_arr, tk + J4_SUP_T, side="right"))
            if hi - lo < 3:
                continue
            ik = arr_i[k]
            m = (
                (ni_arr[lo:hi] != ik)
                & (np.abs(nd1_arr[lo:hi] - arr_d1[k]) <= J4_SUP_D)
                & (np.abs(nd2_arr[lo:hi] - arr_d2[k]) <= J4_SUP_D)
                & (np.abs(nd3_arr[lo:hi] - arr_d3[k]) <= J4_SUP_D)
            )
            if np.any(m):
                sup_cnt[k] = len(np.unique(ni_arr[lo:hi][m]))

    # Group supported tuples by click index
    by_click: dict[int, list[int]] = {}
    for k in range(n_tup):
        if sup_cnt[k] >= J4_SUP_MIN:
            by_click.setdefault(int(arr_i[k]), []).append(k)

    # Step 2: Multi-candidate 3D online linking (maintain active track list + cached medians)
    raw_tracks: list[dict[str, Any]] = []
    active_ids: list[int] = []
    for i in range(n_clicks):
        ks = by_click.get(i)
        if not ks:
            continue
        ti = float(t[i])
        # Prune inactive tracks once per click
        if active_ids:
            active_ids = [j for j in active_ids if ti - raw_tracks[j]["last_t"] <= J4_ACTIVE]
        # Rank candidates descending by 3D neighborhood support score h * min(c + 1, 6)
        ks.sort(key=lambda k: -float(arr_h[k]) * min(float(sup_cnt[k]) + 1.0, J4_CAP))
        chosen: tuple[int, int] | None = None
        for k in ks:
            d1k, d2k, d3k = float(arr_d1[k]), float(arr_d2[k]), float(arr_d3[k])
            best_dist = J4_LINK_TOL + 1.0
            best_tr = -1
            for j in active_ids:
                m1, m2, m3 = raw_tracks[j]["med"]
                dist = max(abs(d1k - m1), abs(d2k - m2), abs(d3k - m3))
                if dist <= J4_LINK_TOL and dist < best_dist:
                    best_dist = dist
                    best_tr = j
            if best_tr >= 0:
                chosen = (best_tr, k)
                break
        if chosen is None:
            k0 = ks[0]
            d10, d20, d30 = float(arr_d1[k0]), float(arr_d2[k0]), float(arr_d3[k0])
            raw_tracks.append(
                dict(
                    i=[i],
                    d1=[d10],
                    d2=[d20],
                    d3=[d30],
                    h=[float(arr_h[k0])],
                    last_t=ti,
                    med=(d10, d20, d30),
                )
            )
            active_ids.append(len(raw_tracks) - 1)
        else:
            j, k = chosen
            tr = raw_tracks[j]
            tr["i"].append(i)
            tr["d1"].append(float(arr_d1[k]))
            tr["d2"].append(float(arr_d2[k]))
            tr["d3"].append(float(arr_d3[k]))
            tr["h"].append(float(arr_h[k]))
            tr["last_t"] = ti
            tr["med"] = (
                float(np.median(tr["d1"][-J4_NMED:])),
                float(np.median(tr["d2"][-J4_NMED:])),
                float(np.median(tr["d3"][-J4_NMED:])),
            )

    def merge_15ms(tr_list: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Step 3: Same-3D multipulse merge (15 ms), keeping highest h + 0.25*log1p(amp/med_amp)."""
        out_list: list[dict[str, Any]] = []
        for tr in tr_list:
            q = np.asarray(tr["i"], dtype=np.int32)
            d1 = np.asarray(tr["d1"], dtype=np.float64)
            d2 = np.asarray(tr["d2"], dtype=np.float64)
            d3 = np.asarray(tr["d3"], dtype=np.float64)
            hv = np.asarray(tr["h"], dtype=np.float64)
            scores = hv + 0.25 * np.log1p(amp[q] / med_amp)
            dead = np.zeros(len(q), dtype=bool)
            for idx_m in np.argsort(-scores):
                if dead[idx_m]:
                    continue
                near = np.abs(t[q] - t[q[idx_m]]) < J4_MERGE_DT
                near[idx_m] = False
                dead |= near
            keep = ~dead
            out_list.append(
                dict(
                    i=q[keep],
                    d1=d1[keep],
                    d2=d2[keep],
                    d3=d3[keep],
                    h=hv[keep],
                )
            )
        return out_list

    merged_tracks = merge_15ms(raw_tracks)

    # Step 4: Fast 3D rescue pass (>= 4 clicks)
    big = [tr for tr in merged_tracks if len(tr["i"]) >= J4_RESCUE_MINTR]
    used = np.zeros(n_clicks, dtype=bool)
    for tr in big:
        used[tr["i"]] = True
    free = np.flatnonzero(~used)

    # Best rescue assignment per free click: (max_err, -h_sum, track_idx, d1, d2, d3, h_sum)
    best_rescue: dict[int, tuple[float, float, int, float, float, float, float]] = {}
    t_free = t[free]
    for j, tr in enumerate(big):
        q = tr["i"]
        tq = t[q]
        a = int(np.searchsorted(t_free, tq[0] - J4_ACTIVE, side="left"))
        b = int(np.searchsorted(t_free, tq[-1] + J4_ACTIVE, side="right"))
        for idx_f in free[a:b]:
            ti = float(t[idx_f])
            pos = int(np.searchsorted(tq, ti))
            w = slice(max(pos - 4, 0), min(pos + 4, len(q)))
            min_dt = float(np.min(np.abs(tq[w] - ti)))
            # Must be within active window and not a merged < 15 ms multipulse
            if min_dt > J4_ACTIVE or min_dt < J4_MERGE_DT:
                continue
            m1 = float(np.median(tr["d1"][w]))
            m2 = float(np.median(tr["d2"][w]))
            m3 = float(np.median(tr["d3"][w]))

            matched_vals: list[tuple[float, float, float]] = []
            ok_all = True
            for ch_idx, m_val in enumerate((m1, m2, m3)):
                cands = rescue_per_ch[ch_idx][int(idx_f)]
                best_c: tuple[float, float, float] | None = None
                for v_lag, h_val, _z_val in cands:
                    err = abs(v_lag - m_val)
                    if err <= J4_RESCUE_TOL:
                        if best_c is None or err < best_c[0]:
                            best_c = (err, v_lag, h_val)
                if best_c is None:
                    ok_all = False
                    break
                matched_vals.append(best_c)
            if not ok_all:
                continue
            max_err = max(x[0] for x in matched_vals)
            h_sum = sum(x[2] for x in matched_vals)
            key = (max_err, -h_sum)
            prev = best_rescue.get(int(idx_f))
            if prev is None or key < (prev[0], prev[1]):
                best_rescue[int(idx_f)] = (
                    max_err,
                    -h_sum,
                    j,
                    matched_vals[0][1],
                    matched_vals[1][1],
                    matched_vals[2][1],
                    h_sum,
                )

    add_per_tr: list[list[tuple[int, float, float, float, float]]] = [[] for _ in big]
    for ci, entry in best_rescue.items():
        add_per_tr[entry[2]].append((ci, entry[3], entry[4], entry[5], entry[6]))

    rescued_tracks: list[dict[str, Any]] = []
    for tr, adds in zip(big, add_per_tr):
        if adds:
            q2 = np.concatenate([tr["i"], np.array([x[0] for x in adds], dtype=np.int32)])
            d12 = np.concatenate([tr["d1"], np.array([x[1] for x in adds], dtype=np.float64)])
            d22 = np.concatenate([tr["d2"], np.array([x[2] for x in adds], dtype=np.float64)])
            d32 = np.concatenate([tr["d3"], np.array([x[3] for x in adds], dtype=np.float64)])
            h2 = np.concatenate([tr["h"], np.array([x[4] for x in adds], dtype=np.float64)])
            o = np.argsort(q2)
            rescued_tracks.append(dict(i=q2[o], d1=d12[o], d2=d22[o], d3=d32[o], h=h2[o]))
        else:
            rescued_tracks.append(tr)

    # Re-apply 15 ms merge in case two rescued clicks were < 15 ms apart
    rescued_tracks = merge_15ms(rescued_tracks)

    # Step 5: Keep >= 5 clicks, rank descending by 4-ch quality score,
    # apply union-of-kept >=2-of-3 u-collision exclusivity + same-3D trailing echo drop
    cand_tracks = [tr for tr in rescued_tracks if len(tr["i"]) >= MINTR]
    scored: list[tuple[float, dict[str, Any]]] = []
    for tr in cand_tracks:
        q = tr["i"]
        d1, d2, d3, hv = tr["d1"], tr["d2"], tr["d3"], tr["h"]
        cr_sums = np.empty(len(q), dtype=np.float64)
        for idx_m in range(len(q)):
            pk_m = int(pk[q[idx_m]])
            c0 = waveform_coherence(b_ref, b_nrs[0], pk_m, int(round(pk_m + d1[idx_m] * fs)), fs)
            c1 = waveform_coherence(b_ref, b_nrs[1], pk_m, int(round(pk_m + d2[idx_m] * fs)), fs)
            c2 = waveform_coherence(b_ref, b_nrs[2], pk_m, int(round(pk_m + d3[idx_m] * fs)), fs)
            cr_sums[idx_m] = c0 + c1 + c2
        q_score = (
            float(np.median(hv))
            + 0.8 * float(np.median(cr_sums))
            + 0.25 * float(np.median(np.log1p(amp[q] / med_amp)))
        )
        tr["score"] = q_score
        scored.append((q_score, tr))

    scored.sort(key=lambda x: -x[0])

    kept: list[dict[str, Any]] = []
    # Maintain kept clicks for fast vectorized union-of-kept lookup
    kept_t_list: list[np.ndarray] = []
    kept_u1_list: list[np.ndarray] = []
    kept_u2_list: list[np.ndarray] = []
    kept_u3_list: list[np.ndarray] = []
    kept_d1_list: list[np.ndarray] = []
    kept_d2_list: list[np.ndarray] = []
    kept_d3_list: list[np.ndarray] = []

    for _score, tr in scored:
        q = tr["i"]
        tq = t[q]
        d1, d2, d3 = tr["d1"], tr["d2"], tr["d3"]
        u1 = tq + d1
        u2 = tq + d2
        u3 = tq + d3

        n_m = len(q)
        marked = np.zeros(n_m, dtype=bool)
        if kept:
            for kt, ku1, ku2, ku3, kd1, kd2, kd3 in zip(
                kept_t_list, kept_u1_list, kept_u2_list, kept_u3_list,
                kept_d1_list, kept_d2_list, kept_d3_list,
            ):
                if kt[0] > tq[-1] + J4_U_DT or kt[-1] < tq[0] - J4_U_DT:
                    continue
                for m_idx in range(n_m):
                    if marked[m_idx]:
                        continue
                    tm = tq[m_idx]
                    lo = int(np.searchsorted(kt, tm - J4_U_DT, side="left"))
                    hi = int(np.searchsorted(kt, tm + J4_U_DT, side="right"))
                    if hi <= lo:
                        continue
                    # Condition 1: >= 2 of 3 non-ref u-collisions within +-1.5 ms at |dt| <= 60 ms
                    c1 = (np.abs(u1[m_idx] - ku1[lo:hi]) <= J4_U_TOL).astype(np.int32)
                    c2 = (np.abs(u2[m_idx] - ku2[lo:hi]) <= J4_U_TOL).astype(np.int32)
                    c3 = (np.abs(u3[m_idx] - ku3[lo:hi]) <= J4_U_TOL).astype(np.int32)
                    if np.any((c1 + c2 + c3) >= 2):
                        marked[m_idx] = True
                        continue
                    # Condition 2: same 3D bearing (<= 2.0 ms on all 3 lags) trailing by [10, 60] ms
                    dt_trail = tm - kt[lo:hi]
                    in_echo = (dt_trail >= J4_ECHO_LO) & (dt_trail <= J4_ECHO_HI)
                    if np.any(in_echo):
                        same_3d_k = (
                            (np.abs(d1[m_idx] - kd1[lo:hi]) <= J4_ECHO_D)
                            & (np.abs(d2[m_idx] - kd2[lo:hi]) <= J4_ECHO_D)
                            & (np.abs(d3[m_idx] - kd3[lo:hi]) <= J4_ECHO_D)
                        )
                        if np.any(in_echo & same_3d_k):
                            marked[m_idx] = True

        n_clean = int(np.sum(~marked))
        if (float(np.sum(marked)) / float(n_m)) >= J4_DROP_FRAC or n_clean < MINTR:
            continue

        clean = ~marked
        clean_tr = dict(
            i=q[clean],
            d1=d1[clean],
            d2=d2[clean],
            d3=d3[clean],
            h=tr["h"][clean],
            score=tr["score"],
        )
        kept.append(clean_tr)
        tc = t[clean_tr["i"]]
        kept_t_list.append(tc)
        kept_u1_list.append(tc + clean_tr["d1"])
        kept_u2_list.append(tc + clean_tr["d2"])
        kept_u3_list.append(tc + clean_tr["d3"])
        kept_d1_list.append(clean_tr["d1"])
        kept_d2_list.append(clean_tr["d2"])
        kept_d3_list.append(clean_tr["d3"])

    return dict(ref=r, t=t, amp=amp, tracks=kept)


# ---------------------------------------------------------------------------
# Secondary real-audio diagnostics: #456 LOCO and #2846 5-click continuity
# ---------------------------------------------------------------------------

def compute_loco_456(t: np.ndarray, tracks: list[dict[str, Any]], sep_s: float = 0.002) -> tuple[int, int]:
    """#456 leave-one-channel-out (LOCO) >= 2.0 ms 3D separation on overlapping track pairs."""
    n = len(tracks)
    if n < 2:
        return 0, 0
    spans = [(float(t[tr["i"][0]]), float(t[tr["i"][-1]])) for tr in tracks]
    meds = [
        (0.0, float(np.median(tr["d1"])), float(np.median(tr["d2"])), float(np.median(tr["d3"])))
        for tr in tracks
    ]
    n_pairs = 0
    n_sep = 0
    for a in range(n):
        sa0, sa1 = spans[a]
        ma = meds[a]
        for b in range(a + 1, n):
            sb0, sb1 = spans[b]
            if max(sa0, sb0) > min(sa1, sb1):
                continue
            n_pairs += 1
            mb = meds[b]
            delta = [ma[c] - mb[c] for c in range(4)]
            # For each dropped channel k in 0..3, max pairwise diff among remaining 3 is max - min
            min_subset_sep = min(
                max(delta[j] for j in range(4) if j != k)
                - min(delta[j] for j in range(4) if j != k)
                for k in range(4)
            )
            if min_subset_sep >= sep_s:
                n_sep += 1
    return n_sep, n_pairs


def extract_ordinary_5click_trains(
    t: np.ndarray,
    tracks: list[tuple[np.ndarray, np.ndarray]],
    ici_lo: float = 0.2,
    ici_hi: float = 2.0,
    min_clicks: int = 5,
) -> list[np.ndarray]:
    trains: list[np.ndarray] = []
    for q, _ in tracks:
        tq = t[q]
        if len(tq) < min_clicks:
            continue
        dt = np.diff(tq)
        cuts = np.flatnonzero((dt < ici_lo) | (dt > ici_hi)) + 1
        for seg in np.split(tq, cuts):
            if len(seg) >= min_clicks:
                trains.append(seg)
    return trains


def align_trains_2846(
    src_trains: list[np.ndarray],
    tgt_t: np.ndarray,
    tgt_tracks: list[tuple[np.ndarray, Any]],
    shift_s: float = 0.0,
    max_lag: float = 0.060,
    tol: float = 0.0015,
) -> dict[str, int]:
    """Align independent ch2-3 5-click ordinary trains into target tracks."""
    if not src_trains or not tgt_tracks:
        return dict(n_trains=len(src_trains), n_unique=0, n_single=0)

    # Pool all target track clicks with their track label
    pts_t: list[np.ndarray] = []
    pts_lbl: list[np.ndarray] = []
    for tid, tr in enumerate(tgt_tracks):
        q = tr[0] if isinstance(tr, tuple) else tr["i"]
        pts_t.append(tgt_t[q] + shift_s)
        pts_lbl.append(np.full(len(q), tid, dtype=np.int32))
    tt = np.concatenate(pts_t)
    ll = np.concatenate(pts_lbl)
    o = np.argsort(tt)
    tt = tt[o]
    ll = ll[o]

    n_unique = 0
    n_single = 0
    for seg in src_trains:
        # Collect all candidate lags (target - source) within [-max_lag, +max_lag]
        cand_lags: list[float] = []
        per_click_cands: list[tuple[np.ndarray, np.ndarray]] = []
        for ts in seg:
            lo = int(np.searchsorted(tt, ts - max_lag, side="left"))
            hi = int(np.searchsorted(tt, ts + max_lag, side="right"))
            if hi > lo:
                diffs = tt[lo:hi] - ts
                lbls = ll[lo:hi]
                per_click_cands.append((diffs, lbls))
                cand_lags.extend(diffs.tolist())
            else:
                per_click_cands.append((np.empty(0), np.empty(0, dtype=np.int32)))

        if len(cand_lags) < 5:
            continue
        # Cluster candidate lags on a 0.1 ms grid (4 decimal places in seconds)
        grid = np.unique(np.round(np.asarray(cand_lags, dtype=np.float64), 4))
        best_cnt = 0
        best_lag = 0.0
        best_lbls: list[int] = []
        counts_at: list[tuple[int, float]] = []
        for g_lag in grid:
            cnt = 0
            matched_lbls: list[int] = []
            for diffs, lbls in per_click_cands:
                if len(diffs) == 0:
                    continue
                errs = np.abs(diffs - g_lag)
                bi = int(np.argmin(errs))
                if errs[bi] <= tol:
                    cnt += 1
                    matched_lbls.append(int(lbls[bi]))
            counts_at.append((cnt, float(g_lag)))
            if cnt > best_cnt:
                best_cnt = cnt
                best_lag = float(g_lag)
                best_lbls = matched_lbls

        min_req = max(5, int(math.ceil(0.5 * len(seg))))
        if best_cnt < min_req:
            continue
        # Uniqueness: no distinct lag (> 3 ms away) achieves within 1 click of best_cnt
        second_cnt = max(
            (cnt for cnt, gl in counts_at if abs(gl - best_lag) > 0.003),
            default=0,
        )
        if best_cnt >= second_cnt + 2:
            n_unique += 1
            if len(set(best_lbls)) == 1:
                n_single += 1

    return dict(n_trains=len(src_trains), n_unique=n_unique, n_single=n_single)


# ---------------------------------------------------------------------------
# Independent Equal-SNR Planted 4-Channel Synthetic Suite
# ---------------------------------------------------------------------------

def extract_click_templates(
    b_ref: np.ndarray,
    pk: np.ndarray,
    amp: np.ndarray,
    fs: int,
    rng: np.random.Generator,
    n_templates: int = 24,
) -> list[np.ndarray]:
    """Extract realistic normalized 4 ms sperm whale click waveforms from the group."""
    pre = int(TPRE * fs)
    post = int(TPOST * fs)
    nt = pre + post
    win = np.hanning(nt).astype(np.float64)
    templates: list[np.ndarray] = []

    if len(pk) > 0:
        order = np.argsort(-amp)
        for idx in order:
            p = int(pk[idx])
            if p - pre < 0 or p + post > len(b_ref):
                continue
            seg = b_ref[p - pre:p + post].astype(np.float64) * win
            peak = float(np.max(np.abs(seg)))
            if peak > 1e-9:
                templates.append((seg / peak).astype(np.float32))
            if len(templates) >= n_templates:
                break

    # Fallback damped broadband click if recording had very few clicks
    if not templates:
        tt = np.arange(nt, dtype=np.float64) / float(fs) - TPRE
        env = np.exp(-0.5 * ((tt - 0.0003) / 0.00035) ** 2)
        for f0 in (4500.0, 6200.0, 8100.0, 10200.0):
            w = env * np.sin(2.0 * np.pi * f0 * tt + rng.uniform(0, 2 * np.pi))
            templates.append((w / (np.max(np.abs(w)) + 1e-12)).astype(np.float32))
    return templates


def build_clean_noise_4ch(
    B: list[np.ndarray],
    fs: int,
    total_samples: int,
    rng: np.random.Generator,
) -> tuple[list[np.ndarray], list[float]]:
    """Build spectral-matched Watkins 4-channel noise with zero background whales.

    Estimates each hydrophone's quiet-floor Welch amplitude spectrum (lower 50% RMS blocks)
    and synthesizes independent phase-randomized Gaussian tape noise scaled to the exact
    original band MAD of each channel (preserving true 0.4x-3.0x MAD variation).
    """
    mads = [float(np.median(np.abs(b - np.median(b)))) + 1e-12 for b in B]
    blk = 4096
    n_fft = next_fast_len(total_samples)
    f_blk = np.fft.rfftfreq(blk, 1.0 / fs)
    f_out = np.fft.rfftfreq(n_fft, 1.0 / fs)
    out: list[np.ndarray] = []
    for c in range(4):
        nb = len(B[c]) // blk
        if nb >= 4:
            blocks = B[c][:nb * blk].reshape(nb, blk).astype(np.float64)
            rms = np.sqrt(np.mean(blocks ** 2, axis=1))
            q_blocks = blocks[rms <= np.median(rms)]
            psd = np.sqrt(np.mean(np.abs(rfft(q_blocks, axis=1)) ** 2, axis=0))
            amp_spec = np.interp(f_out, f_blk, psd)
        else:
            amp_spec = ((f_out >= BAND[0]) & (f_out <= BAND[1])).astype(np.float64)
        ph = rng.uniform(0.0, 2.0 * np.pi, len(f_out))
        ph[0] = 0.0
        if n_fft % 2 == 0:
            ph[-1] = 0.0
        y = irfft(amp_spec * np.exp(1j * ph), n=n_fft)[:total_samples].astype(np.float32)
        ymad = float(np.median(np.abs(y - np.median(y)))) + 1e-12
        y *= np.float32(mads[c] / ymad)
        out.append(y)
    return out, mads


def add_pulse_frac(buf: np.ndarray, t_sec: float, tmpl: np.ndarray, gain: float, fs: int) -> None:
    """Add a 4 ms template centered at t_sec (with pre = 1 ms offset) into buf."""
    pre = int(TPRE * fs)
    idx0 = int(round(t_sec * fs)) - pre
    idx1 = idx0 + len(tmpl)
    if idx0 < 0 or idx1 > len(buf):
        return
    buf[idx0:idx1] += (gain * tmpl).astype(np.float32)


def sample_bearing(rng: np.random.Generator, lo: float = 0.004, hi: float = 0.032) -> tuple[float, float, float]:
    vals = []
    for _ in range(3):
        mag = float(rng.uniform(lo, hi))
        sgn = -1.0 if rng.random() < 0.5 else 1.0
        vals.append(sgn * mag)
    return vals[0], vals[1], vals[2]


def score_planted_output(
    t_out: np.ndarray,
    ref_ch: int,
    tracks_out: list[tuple[np.ndarray, Any]],
    gt_whales: list[dict[str, Any]],
    decoy_clicks: list[tuple[np.ndarray, np.ndarray]] | None = None,
    tol: float = 0.0020,
) -> dict[str, Any]:
    """Score tracker output against planted ground-truth whales in ref_ch clock."""
    ev_key = "events_ch1" if ref_ch == 1 else "events_ch0"
    n_whales = len(gt_whales)
    n_tracks = len(tracks_out)
    whale_best_rec = np.zeros(n_whales, dtype=np.int32)
    whale_tot = np.array([len(w[ev_key]) for w in gt_whales], dtype=np.int32)
    whale_recovered = np.zeros(n_whales, dtype=bool)
    false_joins = 0

    for _tid, tr in enumerate(tracks_out):
        q = tr[0] if isinstance(tr, tuple) else tr["i"]
        tq = t_out[q]
        w_hits: list[tuple[int, int]] = []
        for wid, w in enumerate(gt_whales):
            if tq[-1] < w["t_min"] - 0.1 or tq[0] > w["t_max"] + 0.1:
                continue
            hits = 0
            for ev_times in w[ev_key]:
                if any(np.any(np.abs(tq - et) <= tol) for et in ev_times):
                    hits += 1
            if hits > 0:
                w_hits.append((hits, wid))
        if not w_hits:
            continue
        w_hits.sort(reverse=True)
        top_hits, top_wid = w_hits[0]
        if top_hits >= 3:
            if top_hits > whale_best_rec[top_wid]:
                whale_best_rec[top_wid] = top_hits
            if top_hits >= 5 or top_hits >= 0.5 * whale_tot[top_wid]:
                whale_recovered[top_wid] = True
        if len(w_hits) >= 2 and w_hits[1][0] >= 3:
            false_joins += 1

    decoy_hijack = 0
    if decoy_clicks is not None:
        for dec_pair in decoy_clicks:
            dec_t = dec_pair[1] if ref_ch == 1 else dec_pair[0]
            hijacked = False
            for _tid, tr in enumerate(tracks_out):
                q = tr[0] if isinstance(tr, tuple) else tr["i"]
                tq = t_out[q]
                if tq[-1] < dec_t[0] - 0.1 or tq[0] > dec_t[-1] + 0.1:
                    continue
                dhits = sum(1 for dt_c in dec_t if np.any(np.abs(tq - dt_c) <= tol))
                if dhits >= 3:
                    hijacked = True
                    break
            if hijacked:
                decoy_hijack += 1

    n_rec = int(np.sum(whale_recovered))
    excess = max(0, n_tracks - n_rec)
    recall = float(np.sum(whale_best_rec)) / max(float(np.sum(whale_tot)), 1.0)
    return dict(
        n_whales=n_whales,
        n_rec=n_rec,
        matched_clicks=int(np.sum(whale_best_rec)),
        total_clicks=int(np.sum(whale_tot)),
        recall=recall,
        n_tracks=n_tracks,
        excess=excess,
        false_joins=false_joins,
        decoy_hijack=decoy_hijack,
    )


def run_planted_suite_for_group(
    sep_mod: Any,
    B_real: list[np.ndarray],
    D_real: list[tuple[np.ndarray, np.ndarray, float]],
    gid: str,
    fs: int,
    n_trials: int = N_PLANTED_TRIALS,
) -> dict[str, Any]:
    """Run independent equal-SNR planted 4-ch suite + Witness v2 adversarial S2b calibration."""
    g_hash = int(hashlib.sha256(f"{INDEP_SEED}:{gid}".encode("utf-8")).hexdigest()[:8], 16)
    rng = np.random.default_rng(g_hash)

    r_real = int(D_real[1][2] > D_real[0][2])
    pk_r, amp_r, _ = D_real[r_real]
    templates = extract_click_templates(B_real[r_real], pk_r, amp_r, fs, rng)

    trial_dur = 5.2
    gap_dur = 3.3  # > ACTIVE (3.0 s) so adjacent trials cannot link
    stride = trial_dur + gap_dur
    total_dur = n_trials * stride + 2.0
    total_samps = int(round(total_dur * fs))

    # Build spectral-matched Watkins noise canvas once per group
    noise_base, mads = build_clean_noise_4ch(B_real, fs, total_samps, rng)
    mad_src = mads[0]
    # Equal-SNR channel scaling from plan.md: clip(MAD_ch / MAD_src, 0.5, 4.0)
    # Give ch0 a 1.60x ref margin so unmodified separate() naturally picks ch0 as ref
    # while ch1, ch2, ch3 receive identical equal-SNR scaling.
    ch_scale = [
        1.60,
        float(np.clip(mads[1] / mad_src, 0.5, 4.0)),
        float(np.clip(mads[2] / mad_src, 0.5, 4.0)),
        float(np.clip(mads[3] / mad_src, 0.5, 4.0)),
    ]

    # Pre-generate trial geometries with realistic Watkins click peak/MAD SNR (20-32x)
    trials_meta: list[dict[str, Any]] = []
    for tr_idx in range(n_trials):
        t0 = 1.0 + tr_idx * stride
        n_cl = int(rng.integers(14, 18))
        ici = float(rng.uniform(0.26, 0.34))
        w1_t = t0 + np.cumsum(np.concatenate([[0.0], rng.uniform(0.85 * ici, 1.15 * ici, n_cl - 1)]))
        w1_t = w1_t[w1_t < t0 + trial_dur - 0.25]
        d1, d2, d3 = sample_bearing(rng, 0.005, 0.030)
        snr1 = float(rng.uniform(20.0, 32.0))
        i_t1 = int(rng.integers(0, len(templates)))
        i_t2 = (i_t1 + 1 + int(rng.integers(0, max(1, len(templates) - 1)))) % len(templates)
        tmpl1 = templates[i_t1]
        tmpl2 = templates[i_t2]
        ipi = float(rng.uniform(0.0045, 0.0090))
        if abs(d1 - ipi) < 0.002:
            d1 = -d1
        echo_lag = float(rng.uniform(0.016, 0.038))
        if abs(d1 - echo_lag) < 0.002:
            echo_lag += 0.004

        # S2b collision lag and distinct W2 C/D bearing
        s2b_lag = float(rng.uniform(0.006, 0.022))
        d1_w2 = d1 - s2b_lag
        if abs(d1_w2) < 0.002:
            s2b_lag = float(rng.uniform(0.010, 0.020))
            d1 = abs(d1) + 0.008
            d1_w2 = d1 - s2b_lag
        while True:
            _, d2_w2, d3_w2 = sample_bearing(rng, 0.004, 0.036)
            if (
                max(abs(d2_w2 - d2), abs(d3_w2 - d3)) >= 0.008
                and max(abs(d2_w2 - (d2 - s2b_lag)), abs(d3_w2 - (d3 - s2b_lag))) >= 0.008
            ):
                break

        # S2_close_2w: close on ch0-ch1 (0.7-1.6 ms), well-separated on C & D
        delta1_close = float(rng.uniform(0.0007, 0.0016)) * (-1.0 if rng.random() < 0.5 else 1.0)
        n_cl2 = int(rng.integers(14, 18))
        ici2 = float(rng.uniform(0.26, 0.34))
        w2_indep_t = (
            t0 + float(rng.uniform(0.06, 0.22))
            + np.cumsum(np.concatenate([[0.0], rng.uniform(0.85 * ici2, 1.15 * ici2, n_cl2 - 1)]))
        )
        w2_indep_t = w2_indep_t[w2_indep_t < t0 + trial_dur - 0.25]

        trials_meta.append(
            dict(
                w1_t=w1_t,
                d1=d1, d2=d2, d3=d3,
                snr1=snr1,
                tmpl1=tmpl1,
                tmpl2=tmpl2,
                ipi=ipi,
                echo_lag=echo_lag,
                echo_d_jit=rng.uniform(-0.0017, 0.0017, 3),
                s2b_lag=s2b_lag,
                d1_w2=d1_w2,
                d2_w2=d2_w2,
                d3_w2=d3_w2,
                delta1_close=delta1_close,
                w2_indep_t=w2_indep_t,
                s2b_w2_ratio=float(rng.uniform(1.05, 1.25)),
                echo_amp_ratio=float(rng.uniform(0.55, 0.85)),
                ref_echo_ratio=float(rng.uniform(0.55, 0.85)),
            )
        )

    def make_canvas() -> list[np.ndarray]:
        return [b.copy() for b in noise_base]

    def eval_pair_and_j4(
        xs_syn: list[np.ndarray],
        gt_whales: list[dict[str, Any]],
        decoy_clicks: list[tuple[np.ndarray, np.ndarray]] | None = None,
    ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
        v0 = run_v0_base(sep_mod, xs_syn[0], xs_syn[1], fs)
        j4 = run_joint4_v6(sep_mod, xs_syn, fs, band_cache=xs_syn)
        s_v0 = score_planted_output(v0["t"], v0["ref"], v0["tracks"], gt_whales, decoy_clicks=decoy_clicks)
        s_j4 = score_planted_output(j4["t"], j4["ref"], j4["tracks"], gt_whales, decoy_clicks=decoy_clicks)
        return s_v0, s_j4, v0

    planted_results: dict[str, Any] = {}

    # 1. S1a_p1_louder (off-axis multipulse click: p1 louder on ref ch0, p0 stronger on ch1)
    xs = make_canvas()
    gt: list[dict[str, Any]] = []
    for tm in trials_meta:
        a0 = tm["snr1"] * mad_src
        p0_ch = (1.00, 1.35, 1.05, 1.05)
        p1_ch = (1.38, 0.65, 0.95, 0.95)
        ds = (0.0, tm["d1"], tm["d2"], tm["d3"])
        ev0, ev1 = [], []
        for tk in tm["w1_t"]:
            ev0.append([float(tk), float(tk + tm["ipi"])])
            ev1.append([float(tk + tm["d1"]), float(tk + tm["ipi"] + tm["d1"])])
            for c in range(4):
                add_pulse_frac(xs[c], float(tk + ds[c]), tm["tmpl1"], a0 * p0_ch[c] * ch_scale[c], fs)
                add_pulse_frac(xs[c], float(tk + tm["ipi"] + ds[c]), tm["tmpl1"], a0 * p1_ch[c] * ch_scale[c], fs)
        gt.append(dict(
            events_ch0=ev0, events_ch1=ev1,
            t_min=float(tm["w1_t"][0]) - 0.05, t_max=float(tm["w1_t"][-1] + tm["ipi"]) + 0.05,
        ))
    s_v0, s_j4, _ = eval_pair_and_j4(xs, gt)
    planted_results["S1a_p1_louder"] = dict(v0=s_v0, j4=s_j4)

    # 2. S1c_ref_echo
    xs = make_canvas()
    gt = []
    for tm in trials_meta:
        a0 = tm["snr1"] * mad_src
        ae = tm["ref_echo_ratio"] * a0
        ds = (0.0, tm["d1"], tm["d2"], tm["d3"])
        ev0, ev1 = [], []
        for tk in tm["w1_t"]:
            ev0.append([float(tk)])
            ev1.append([float(tk + tm["d1"])])
            for c in range(4):
                add_pulse_frac(xs[c], float(tk + ds[c]), tm["tmpl1"], a0 * ch_scale[c], fs)
            add_pulse_frac(xs[0], float(tk + tm["echo_lag"]), tm["tmpl1"], ae * ch_scale[0], fs)
        gt.append(dict(
            events_ch0=ev0, events_ch1=ev1,
            t_min=float(tm["w1_t"][0]) - 0.05, t_max=float(tm["w1_t"][-1]) + 0.05,
        ))
    s_v0, s_j4, _ = eval_pair_and_j4(xs, gt)
    planted_results["S1c_ref_echo"] = dict(v0=s_v0, j4=s_j4)

    # 3. S1d_4ch_echo
    xs = make_canvas()
    gt = []
    for tm in trials_meta:
        a0 = tm["snr1"] * mad_src
        ae = tm["echo_amp_ratio"] * a0
        ds = (0.0, tm["d1"], tm["d2"], tm["d3"])
        jit = tm["echo_d_jit"]
        ds_e = (0.0, tm["d1"] + float(jit[0]), tm["d2"] + float(jit[1]), tm["d3"] + float(jit[2]))
        ev0, ev1 = [], []
        for tk in tm["w1_t"]:
            ev0.append([float(tk)])
            ev1.append([float(tk + tm["d1"])])
            for c in range(4):
                add_pulse_frac(xs[c], float(tk + ds[c]), tm["tmpl1"], a0 * ch_scale[c], fs)
                add_pulse_frac(xs[c], float(tk + tm["echo_lag"] + ds_e[c]), tm["tmpl1"], ae * ch_scale[c], fs)
        gt.append(dict(
            events_ch0=ev0, events_ch1=ev1,
            t_min=float(tm["w1_t"][0]) - 0.05, t_max=float(tm["w1_t"][-1]) + 0.05,
        ))
    s_v0, s_j4, _ = eval_pair_and_j4(xs, gt)
    planted_results["S1d_4ch_echo"] = dict(v0=s_v0, j4=s_j4)

    # 4. S2_close_2w
    xs = make_canvas()
    gt = []
    for tm in trials_meta:
        a0 = tm["snr1"] * mad_src
        ds1 = (0.0, tm["d1"], tm["d2"], tm["d3"])
        ds2 = (0.0, tm["d1"] + tm["delta1_close"], tm["d2_w2"], tm["d3_w2"])
        ev1_0 = [[float(tk)] for tk in tm["w1_t"]]
        ev1_1 = [[float(tk + ds1[1])] for tk in tm["w1_t"]]
        ev2_0 = [[float(tk)] for tk in tm["w2_indep_t"]]
        ev2_1 = [[float(tk + ds2[1])] for tk in tm["w2_indep_t"]]
        for tk in tm["w1_t"]:
            for c in range(4):
                add_pulse_frac(xs[c], float(tk + ds1[c]), tm["tmpl1"], a0 * ch_scale[c], fs)
        for tk in tm["w2_indep_t"]:
            for c in range(4):
                add_pulse_frac(xs[c], float(tk + ds2[c]), tm["tmpl2"], a0 * ch_scale[c], fs)
        gt.append(dict(
            events_ch0=ev1_0, events_ch1=ev1_1,
            t_min=float(tm["w1_t"][0]) - 0.05, t_max=float(tm["w1_t"][-1]) + 0.05,
        ))
        gt.append(dict(
            events_ch0=ev2_0, events_ch1=ev2_1,
            t_min=float(tm["w2_indep_t"][0]) - 0.05, t_max=float(tm["w2_indep_t"][-1]) + 0.05,
        ))
    s_v0, s_j4, _ = eval_pair_and_j4(xs, gt)
    planted_results["S2_close_2w"] = dict(v0=s_v0, j4=s_j4)

    # 5-7. S2b_u_collide at 1.00x, 0.25x, 0.00x C-D gains
    xs_s2b_base = make_canvas()
    gt_2w: list[dict[str, Any]] = []
    gt_1w: list[dict[str, Any]] = []
    decoy_list: list[tuple[np.ndarray, np.ndarray]] = []
    for tm in trials_meta:
        a1 = tm["snr1"] * mad_src
        a2 = tm["s2b_w2_ratio"] * a1
        w2_t = tm["w1_t"] + tm["s2b_lag"]
        ds1 = (0.0, tm["d1"], tm["d2"], tm["d3"])
        for tk in tm["w1_t"]:
            for c in range(4):
                add_pulse_frac(xs_s2b_base[c], float(tk + ds1[c]), tm["tmpl1"], a1 * ch_scale[c], fs)
        for tk in w2_t:
            add_pulse_frac(xs_s2b_base[0], float(tk), tm["tmpl2"], a2 * ch_scale[0], fs)
            add_pulse_frac(xs_s2b_base[1], float(tk + tm["d1_w2"]), tm["tmpl2"], a2 * ch_scale[1], fs)
        ev1_0 = [[float(tk)] for tk in tm["w1_t"]]
        ev1_1 = [[float(tk + tm["d1"])] for tk in tm["w1_t"]]
        ev2_0 = [[float(tk)] for tk in w2_t]
        ev2_1 = [[float(tk + tm["d1_w2"])] for tk in w2_t]
        w1_entry = dict(
            events_ch0=ev1_0, events_ch1=ev1_1,
            t_min=float(tm["w1_t"][0]) - 0.05, t_max=float(tm["w1_t"][-1]) + 0.05,
        )
        w2_entry = dict(
            events_ch0=ev2_0, events_ch1=ev2_1,
            t_min=float(w2_t[0]) - 0.05, t_max=float(w2_t[-1]) + 0.05,
        )
        gt_2w.append(w1_entry)
        gt_2w.append(w2_entry)
        gt_1w.append(w1_entry)
        decoy_list.append((w2_t, w2_t + tm["d1_w2"]))

    # Run unmodified V0_base ONCE on (ch0, ch1) for S2b
    v0_s2b = run_v0_base(sep_mod, xs_s2b_base[0], xs_s2b_base[1], fs)
    b_ref_s2b = xs_s2b_base[1] if v0_s2b["ref"] == 1 else xs_s2b_base[0]
    ghosts_s2b = find_ghost_50(v0_s2b["t"], v0_s2b["tracks"], mode="single")

    s2b_witness: dict[str, dict[str, int]] = {}
    for gain_tag, gain_cd in (("1.00x", 1.00), ("0.25x", 0.25), ("0.00x", 0.00)):
        xs_g = [xs_s2b_base[0], xs_s2b_base[1], xs_s2b_base[2].copy(), xs_s2b_base[3].copy()]
        if gain_cd > 0.0:
            for tm in trials_meta:
                a1 = tm["snr1"] * mad_src
                a2 = tm["s2b_w2_ratio"] * a1 * gain_cd
                w2_t = tm["w1_t"] + tm["s2b_lag"]
                for tk in w2_t:
                    add_pulse_frac(xs_g[2], float(tk + tm["d2_w2"]), tm["tmpl2"], a2 * ch_scale[2], fs)
                    add_pulse_frac(xs_g[3], float(tk + tm["d3_w2"]), tm["tmpl2"], a2 * ch_scale[3], fs)

        w_res = evaluate_witness_v2_on_tracks(
            b_ref_s2b, xs_g[2], xs_g[3], v0_s2b["t"], v0_s2b["tracks"], ghosts_s2b, fs,
            run_mismatch_ctrl=False,
        )
        recs = w_res["records"]
        s2b_witness[gain_tag] = dict(
            n=len(recs),
            D=sum(1 for r in recs if r["label"] == "D"),
            F=sum(1 for r in recs if r["label"] == "F"),
            U=sum(1 for r in recs if r["label"] == "U"),
            pl_off=sum(1 for r in recs if r["pl_off"]),
            pl_pre=sum(1 for r in recs if r["pl_pre"]),
        )

        j4_g = run_joint4_v6(sep_mod, xs_g, fs, band_cache=xs_g)
        if gain_tag == "0.00x":
            s_v0_g = score_planted_output(v0_s2b["t"], v0_s2b["ref"], v0_s2b["tracks"], gt_1w, decoy_clicks=decoy_list)
            s_j4_g = score_planted_output(j4_g["t"], j4_g["ref"], j4_g["tracks"], gt_1w, decoy_clicks=decoy_list)
        else:
            s_v0_g = score_planted_output(v0_s2b["t"], v0_s2b["ref"], v0_s2b["tracks"], gt_2w)
            s_j4_g = score_planted_output(j4_g["t"], j4_g["ref"], j4_g["tracks"], gt_2w)
        planted_results[f"S2b_{gain_tag}"] = dict(v0=s_v0_g, j4=s_j4_g)

    return dict(planted=planted_results, s2b_witness=s2b_witness)


# ---------------------------------------------------------------------------
# Per-group worker
# ---------------------------------------------------------------------------

def process_group(args_tuple: tuple[GroupSpec, str, str]) -> dict[str, Any]:
    grp, audio_dir_str, repo_root_str = args_tuple
    t_start = time.monotonic()
    audio_dir = Path(audio_dir_str)
    repo_root = Path(repo_root_str)
    sep_mod = load_separate_module(repo_root)

    xs = load_group_audio(audio_dir, grp)
    dur_s = len(xs[0]) / float(FS)

    # Precompute bandpass and detections once for real audio
    B = [sep_mod.band(x, FS) for x in xs]
    D = [sep_mod.detect(b, FS) for b in B]

    # 1. V0_base on (ch0, ch1)
    v0 = run_v0_base(sep_mod, xs[0], xs[1], FS)
    gate = trust_gate_2952(v0["t"], v0["tracks"])
    v0_ghosts = find_ghost_50(v0["t"], v0["tracks"], mode="single")
    v0_ghosts_union = find_ghost_50(v0["t"], v0["tracks"], mode="union")

    # 2. Witness v2 on real ghost_50 tracks (both single-leader primary and union-of-leaders sensitivity)
    b_ref = B[v0["ref"]]
    w_real = evaluate_witness_v2_on_tracks(
        b_ref, B[2], B[3], v0["t"], v0["tracks"], v0_ghosts, FS, run_mismatch_ctrl=True
    )
    w_real_union = evaluate_witness_v2_on_tracks(
        b_ref, B[2], B[3], v0["t"], v0["tracks"], v0_ghosts_union, FS, run_mismatch_ctrl=True
    )

    # 3. joint4_v6 on raw unfiltered real audio
    j4 = run_joint4_v6(sep_mod, xs, FS, band_cache=B, det_cache=D)
    j4_pair12 = [(tr["i"], tr["d1"]) for tr in j4["tracks"]]
    j4_ghosts = find_ghost_50(j4["t"], j4_pair12, mode="single")
    j4_ghosts_union = find_ghost_50(j4["t"], j4_pair12, mode="union")

    # 4. Incommensurate shifted null (+23.137 s on C, +47.319 s on D)
    shift_c = int(round(SHIFT_C_SEC * FS)) % len(xs[2])
    shift_d = int(round(SHIFT_D_SEC * FS)) % len(xs[3])
    b_shift = [B[0], B[1], np.roll(B[2], shift_c), np.roll(B[3], shift_d)]
    d_shift = [D[0], D[1], sep_mod.detect(b_shift[2], FS), sep_mod.detect(b_shift[3], FS)]
    j4_null = run_joint4_v6(sep_mod, xs, FS, band_cache=b_shift, det_cache=d_shift)

    # 5. #456 LOCO >= 2.0 ms 3D separation
    loco_sep, loco_pairs = compute_loco_456(j4["t"], j4["tracks"], sep_s=0.002)

    # 6. #2846-style 5-click continuity from independent separate.py(ch2, ch3)
    v0_23 = run_v0_base(sep_mod, xs[2], xs[3], FS)
    trains_23 = extract_ordinary_5click_trains(v0_23["t"], v0_23["tracks"])
    cont_v0 = align_trains_2846(trains_23, v0["t"], v0["tracks"], shift_s=0.0)
    cont_j4 = align_trains_2846(trains_23, j4["t"], j4["tracks"], shift_s=0.0)
    cont_j4_sh = align_trains_2846(trains_23, j4["t"], j4["tracks"], shift_s=SHIFT_C_SEC)

    # 7. Equal-SNR planted 4-ch synthetic suite (run on all groups; aggregate by trusted and all)
    planted = run_planted_suite_for_group(sep_mod, B, D, grp.gid, FS, n_trials=N_PLANTED_TRIALS)

    elapsed = time.monotonic() - t_start
    return dict(
        role=grp.role,
        gid=grp.gid,
        date=grp.date,
        tape=grp.tape,
        dur_s=dur_s,
        elapsed_s=elapsed,
        gate=gate,
        v0_n_tracks=len(v0["tracks"]),
        v0_n_clicks=int(sum(len(q) for q, _ in v0["tracks"])),
        v0_n_ghost50=len(v0_ghosts),
        v0_n_ghost50_union=len(v0_ghosts_union),
        w_real=w_real,
        w_real_union=w_real_union,
        j4_n_tracks=len(j4["tracks"]),
        j4_n_clicks=int(sum(len(tr["i"]) for tr in j4["tracks"])),
        j4_n_ghost50=len(j4_ghosts),
        j4_n_ghost50_union=len(j4_ghosts_union),
        j4_null_tracks=len(j4_null["tracks"]),
        loco_sep=loco_sep,
        loco_pairs=loco_pairs,
        cont_v0=cont_v0,
        cont_j4=cont_j4,
        cont_j4_sh=cont_j4_sh,
        planted=planted,
    )


# ---------------------------------------------------------------------------
# Cohort aggregation and gate evaluation
# ---------------------------------------------------------------------------

def pct(num: float, den: float) -> float:
    return (100.0 * num / den) if den > 0 else 0.0


def aggregate_cohort(label: str, results: list[dict[str, Any]]) -> dict[str, Any]:
    dates_all = sorted({r["date"] for r in results})
    trusted = [r for r in results if r["gate"]["trusted"]]
    # Witness v2 primary: trusted groups (also compute all-groups sensitivity)
    def summarize_witness(sub: list[dict[str, Any]], w_key: str = "w_real") -> dict[str, Any]:
        recs = [rec for r in sub for rec in r[w_key]["records"]]
        n = len(recs)
        d_cnt = sum(1 for x in recs if x["label"] == "D")
        f_cnt = sum(1 for x in recs if x["label"] == "F")
        u_cnt = sum(1 for x in recs if x["label"] == "U")
        pl_off = sum(1 for x in recs if x["pl_off"])
        pl_pre = sum(1 for x in recs if x["pl_pre"])
        max_pl = max(pl_off, pl_pre)
        net_pooled = pct(d_cnt - max_pl, n)
        pl_ceil = pct(max_pl, n)

        by_date: dict[str, list[dict[str, Any]]] = {}
        for r in sub:
            for rec in r[w_key]["records"]:
                by_date.setdefault(r["date"], []).append(rec)
        date_nets: list[tuple[str, int, int, int, float]] = []
        for dt_str in sorted(by_date):
            d_recs = by_date[dt_str]
            dn = len(d_recs)
            dd = sum(1 for x in d_recs if x["label"] == "D")
            dpl = max(
                sum(1 for x in d_recs if x["pl_off"]),
                sum(1 for x in d_recs if x["pl_pre"]),
            )
            date_nets.append((dt_str, dn, dd, dpl, pct(dd - dpl, dn)))
        net_date_eq = float(np.mean([x[4] for x in date_nets])) if date_nets else 0.0
        pos_dates = sum(1 for x in date_nets if x[4] > 0.0)

        # Mechanism split across 10 ms, 12 ms (primary), 15 ms cutoffs
        mechs: dict[str, dict[str, tuple[int, int]]] = {}
        for cut_ms in (10, 12, 15):
            cut_s = cut_ms * 1e-3
            ipi_recs = [x for x in recs if x["med_lag"] <= cut_s]
            echo_recs = [x for x in recs if x["med_lag"] > cut_s]
            mechs[f"{cut_ms}ms"] = dict(
                ipi=(sum(1 for x in ipi_recs if x["label"] == "D"), len(ipi_recs)),
                ref_echo=(sum(1 for x in echo_recs if x["label"] == "D"), len(echo_recs)),
            )

        mm_n = sum(r[w_key]["mismatch_n"] for r in sub)
        mm_fd = sum(r[w_key]["mismatch_false_d"] for r in sub)

        # Adversarial S2b Witness v2
        s2b_w: dict[str, dict[str, int]] = {}
        for gtag in ("1.00x", "0.25x", "0.00x"):
            s2b_w[gtag] = dict(
                n=sum(r["planted"]["s2b_witness"][gtag]["n"] for r in sub),
                D=sum(r["planted"]["s2b_witness"][gtag]["D"] for r in sub),
                F=sum(r["planted"]["s2b_witness"][gtag]["F"] for r in sub),
                U=sum(r["planted"]["s2b_witness"][gtag]["U"] for r in sub),
                pl_off=sum(r["planted"]["s2b_witness"][gtag]["pl_off"] for r in sub),
                pl_pre=sum(r["planted"]["s2b_witness"][gtag]["pl_pre"] for r in sub),
            )

        return dict(
            n_groups=len(sub),
            n=n, D=d_cnt, F=f_cnt, U=u_cnt,
            pl_off=pl_off, pl_pre=pl_pre, max_pl=max_pl,
            pl_ceil_pct=pl_ceil,
            net_pooled_pp=net_pooled,
            net_date_eq_pp=net_date_eq,
            pos_dates=pos_dates,
            n_elig_dates=len(date_nets),
            date_nets=date_nets,
            mechs=mechs,
            mm_n=mm_n,
            mm_fd=mm_fd,
            mm_rate_pct=pct(mm_fd, mm_n),
            s2b_w=s2b_w,
        )

    w_trusted = summarize_witness(trusted, "w_real")
    w_all = summarize_witness(results, "w_real")
    w_trusted_union = summarize_witness(trusted, "w_real_union")

    # Claim 1 gates (evaluated on trusted groups; fallback noted if 0 trusted groups)
    c1_g1 = (
        w_trusted["s2b_w"]["1.00x"]["n"] > 0
        and pct(w_trusted["s2b_w"]["1.00x"]["D"], w_trusted["s2b_w"]["1.00x"]["n"]) <= 5.0
        and pct(w_trusted["s2b_w"]["0.25x"]["D"], w_trusted["s2b_w"]["0.25x"]["n"]) <= 5.0
        and pct(w_trusted["s2b_w"]["0.00x"]["D"], w_trusted["s2b_w"]["0.00x"]["n"]) <= 5.0
        and pct(w_trusted["s2b_w"]["0.00x"]["F"], w_trusted["s2b_w"]["0.00x"]["n"]) <= 5.0
    )
    c1_g2 = (w_trusted["mm_n"] > 0) and (w_trusted["mm_rate_pct"] <= 5.0)
    c1_g3 = (w_trusted["n"] > 0) and (w_trusted["pl_ceil_pct"] <= 5.0)
    c1_g4 = (
        w_trusted["n"] > 0
        and w_trusted["net_pooled_pp"] >= 20.0
        and w_trusted["net_date_eq_pp"] >= 20.0
        and w_trusted["pos_dates"] > (w_trusted["n_elig_dates"] / 2.0)
    )
    c1_pass = bool(c1_g1 and c1_g2 and c1_g3 and c1_g4)

    # Claim 2 real unfiltered audio (all groups in cohort)
    v0_tr = sum(r["v0_n_tracks"] for r in results)
    v0_cl = sum(r["v0_n_clicks"] for r in results)
    v0_gh = sum(r["v0_n_ghost50"] for r in results)
    v0_gh_u = sum(r["v0_n_ghost50_union"] for r in results)
    j4_tr = sum(r["j4_n_tracks"] for r in results)
    j4_cl = sum(r["j4_n_clicks"] for r in results)
    j4_gh = sum(r["j4_n_ghost50"] for r in results)
    j4_gh_u = sum(r["j4_n_ghost50_union"] for r in results)
    j4_null = sum(r["j4_null_tracks"] for r in results)

    v0_gh_share = pct(v0_gh, v0_tr)
    j4_gh_share = pct(j4_gh, j4_tr)
    gh_ratio = (j4_gh_share / v0_gh_share) if v0_gh_share > 0 else 0.0
    v0_gh_u_share = pct(v0_gh_u, v0_tr)
    j4_gh_u_share = pct(j4_gh_u, j4_tr)
    gh_u_ratio = (j4_gh_u_share / v0_gh_u_share) if v0_gh_u_share > 0 else 0.0
    null_rate = pct(j4_null, j4_tr)

    loco_sep = sum(r["loco_sep"] for r in results)
    loco_pairs = sum(r["loco_pairs"] for r in results)

    cont_n = sum(r["cont_v0"]["n_trains"] for r in results)
    cont_v0_u = sum(r["cont_v0"]["n_unique"] for r in results)
    cont_v0_s = sum(r["cont_v0"]["n_single"] for r in results)
    cont_j4_u = sum(r["cont_j4"]["n_unique"] for r in results)
    cont_j4_s = sum(r["cont_j4"]["n_single"] for r in results)
    cont_j4_sh = sum(r["cont_j4_sh"]["n_unique"] for r in results)

    # Claim 2 planted suite (aggregate on trusted groups; also fallback to all if 0 trusted)
    planted_src = trusted if trusted else results
    scen_names = (
        "S1a_p1_louder",
        "S1c_ref_echo",
        "S1d_4ch_echo",
        "S2_close_2w",
        "S2b_1.00x",
        "S2b_0.25x",
        "S2b_0.00x",
    )
    pl_agg: dict[str, dict[str, Any]] = {}
    for sc in scen_names:
        out_sc: dict[str, Any] = {}
        for mkey in ("v0", "j4"):
            nw = sum(r["planted"]["planted"][sc][mkey]["n_whales"] for r in planted_src)
            nr = sum(r["planted"]["planted"][sc][mkey]["n_rec"] for r in planted_src)
            mc = sum(r["planted"]["planted"][sc][mkey]["matched_clicks"] for r in planted_src)
            tc = sum(r["planted"]["planted"][sc][mkey]["total_clicks"] for r in planted_src)
            nt = sum(r["planted"]["planted"][sc][mkey]["n_tracks"] for r in planted_src)
            ex = sum(r["planted"]["planted"][sc][mkey]["excess"] for r in planted_src)
            fj = sum(r["planted"]["planted"][sc][mkey]["false_joins"] for r in planted_src)
            dh = sum(r["planted"]["planted"][sc][mkey]["decoy_hijack"] for r in planted_src)
            out_sc[mkey] = dict(
                n_whales=nw,
                n_rec=nr,
                matched_clicks=mc,
                total_clicks=tc,
                recall_pct=pct(mc, tc),
                n_tracks=nt,
                excess=ex,
                false_joins=fj,
                fj_pct=pct(fj, nw),
                decoy_hijack=dh,
                dh_pct=pct(dh, nw),
            )
        pl_agg[sc] = out_sc

    # Claim 2 gates (plan.md Section 3)
    c2_g1 = (j4_tr >= 50) and (null_rate <= 1.0)
    c2_g2 = (v0_gh_share > 0) and (gh_ratio <= 0.25)
    c2_g3 = (
        pl_agg["S1a_p1_louder"]["j4"]["excess"] <= 0.50 * pl_agg["S1a_p1_louder"]["v0"]["excess"]
        and pl_agg["S1c_ref_echo"]["j4"]["excess"] <= pl_agg["S1c_ref_echo"]["v0"]["excess"]
        and pl_agg["S1d_4ch_echo"]["j4"]["excess"] <= pl_agg["S1d_4ch_echo"]["v0"]["excess"]
        and pl_agg["S2b_1.00x"]["j4"]["excess"] <= pl_agg["S2b_1.00x"]["v0"]["excess"]
    )
    recall_gating = ("S1a_p1_louder", "S1c_ref_echo", "S1d_4ch_echo", "S2_close_2w", "S2b_1.00x")
    c2_g4 = (
        all(
            (pl_agg[sc]["j4"]["recall_pct"] - pl_agg[sc]["v0"]["recall_pct"]) >= -15.0
            for sc in recall_gating
        )
        and (pl_agg["S1d_4ch_echo"]["j4"]["recall_pct"] >= pl_agg["S1d_4ch_echo"]["v0"]["recall_pct"])
    )
    c2_g5 = (
        pl_agg["S2_close_2w"]["j4"]["fj_pct"] <= 5.0
        and pl_agg["S2b_1.00x"]["j4"]["fj_pct"] <= 5.0
    )
    c2_pass = bool(c2_g1 and c2_g2 and c2_g3 and c2_g4 and c2_g5)

    return dict(
        label=label,
        n_groups=len(results),
        n_dates=len(dates_all),
        dates=dates_all,
        n_trusted=len(trusted),
        trusted_dates=sorted({r["date"] for r in trusted}),
        w_trusted=w_trusted,
        w_all=w_all,
        w_trusted_union=w_trusted_union,
        c1_gates=dict(g1_s2b=c1_g1, g2_mismatch=c1_g2, g3_placebo=c1_g3, g4_net=c1_g4, passed=c1_pass),
        real=dict(
            v0_tr=v0_tr, v0_cl=v0_cl, v0_gh=v0_gh, v0_gh_share=v0_gh_share,
            v0_gh_u=v0_gh_u, v0_gh_u_share=v0_gh_u_share,
            j4_tr=j4_tr, j4_cl=j4_cl, j4_gh=j4_gh, j4_gh_share=j4_gh_share,
            j4_gh_u=j4_gh_u, j4_gh_u_share=j4_gh_u_share,
            gh_ratio=gh_ratio, gh_u_ratio=gh_u_ratio,
            j4_null=j4_null, null_rate=null_rate,
            loco_sep=loco_sep, loco_pairs=loco_pairs, loco_pct=pct(loco_sep, loco_pairs),
            cont_n=cont_n,
            cont_v0_u=cont_v0_u, cont_v0_s=cont_v0_s,
            cont_j4_u=cont_j4_u, cont_j4_s=cont_j4_s,
            cont_j4_sh=cont_j4_sh,
        ),
        planted_n_groups=len(planted_src),
        planted_used_fallback=(len(trusted) == 0),
        planted=pl_agg,
        c2_gates=dict(
            g1_null=c2_g1, g2_ghost=c2_g2, g3_excess=c2_g3,
            g4_recall=c2_g4, g5_fj=c2_g5, passed=c2_pass,
        ),
    )


def format_cohort_report(agg: dict[str, Any]) -> list[str]:
    lines: list[str] = []
    lines.append("=" * 84)
    lines.append(
        f"COHORT: {agg['label']} ({agg['n_groups']} groups, {agg['n_dates']} dates; "
        f"{agg['n_trusted']} p12-trusted across {len(agg['trusted_dates'])} dates)"
    )
    lines.append("=" * 84)

    # Claim 1
    wt = agg["w_trusted"]
    wa = agg["w_all"]
    c1 = agg["c1_gates"]
    lines.append("")
    lines.append(f"CLAIM 1 (Witness v2) -- {'PASS' if c1['passed'] else 'FAIL'} "
                 f"[G1_s2b={c1['g1_s2b']}, G2_mismatch={c1['g2_mismatch']}, "
                 f"G3_placebo={c1['g3_placebo']}, G4_net={c1['g4_net']}]")
    lines.append(f"  Trusted groups evaluated: {wt['n_groups']}/{agg['n_groups']}")
    for gtag in ("1.00x", "0.25x", "0.00x"):
        s = wt["s2b_w"][gtag]
        lines.append(
            f"  Adversarial S2b_{gtag}: D={s['D']}/{s['n']} ({pct(s['D'], s['n']):.2f}%), "
            f"F={s['F']}/{s['n']} ({pct(s['F'], s['n']):.2f}%), "
            f"U={s['U']}, pl_off={s['pl_off']}, pl_pre={s['pl_pre']}"
        )
    lines.append(
        f"  Real mismatched-whale bearing control: false_D={wt['mm_fd']}/{wt['mm_n']} ({wt['mm_rate_pct']:.2f}%)"
    )
    lines.append(
        f"  Real ghost_50 (p12-trusted): N={wt['n']}, D={wt['D']} ({pct(wt['D'], wt['n']):.1f}%), "
        f"F={wt['F']} ({pct(wt['F'], wt['n']):.1f}%), U={wt['U']}, "
        f"pl_off={wt['pl_off']}, pl_pre={wt['pl_pre']} (max_pl={wt['pl_ceil_pct']:.2f}%)"
    )
    lines.append(
        f"  Real ghost_50 net confirmed: pooled={wt['net_pooled_pp']:+.2f} pp, "
        f"date-equal={wt['net_date_eq_pp']:+.2f} pp, "
        f"pos_dates={wt['pos_dates']}/{wt['n_elig_dates']}"
    )
    for dt_str, dn, dd, dpl, dnet in wt["date_nets"]:
        lines.append(f"    date {dt_str}: N={dn}, D={dd}, max_pl={dpl}, net={dnet:+.2f} pp")
    for cut_key in ("12ms", "10ms", "15ms"):
        tag = "primary" if cut_key == "12ms" else "sens"
        di, ni = wt["mechs"][cut_key]["ipi"]
        de, ne = wt["mechs"][cut_key]["ref_echo"]
        lines.append(
            f"  Mechanism split (<= {cut_key}, {tag}): "
            f"mech=ipi {di}/{ni} ({pct(di, ni):.1f}%), "
            f"mech=ref_echo {de}/{ne} ({pct(de, ne):.1f}%)"
        )
    wtu = agg["w_trusted_union"]
    lines.append(
        f"  [Sensitivity: union-of-leaders ghost_50 on p12-trusted] "
        f"N={wtu['n']}, D={wtu['D']} ({pct(wtu['D'], wtu['n']):.1f}%), "
        f"F={wtu['F']} ({pct(wtu['F'], wtu['n']):.1f}%), U={wtu['U']}, "
        f"pl_off={wtu['pl_off']}, pl_pre={wtu['pl_pre']} (max_pl={wtu['pl_ceil_pct']:.2f}%), "
        f"net_pooled={wtu['net_pooled_pp']:+.2f} pp, net_date_eq={wtu['net_date_eq_pp']:+.2f} pp, "
        f"pos_dates={wtu['pos_dates']}/{wtu['n_elig_dates']}, "
        f"mismatch={wtu['mm_fd']}/{wtu['mm_n']} ({wtu['mm_rate_pct']:.2f}%)"
    )
    if wa["n"] != wt["n"]:
        lines.append(
            f"  [Sensitivity: all {wa['n_groups']} groups ignoring #2952 gate] "
            f"N={wa['n']}, D={wa['D']} ({pct(wa['D'], wa['n']):.1f}%), "
            f"F={wa['F']}, U={wa['U']}, pl_off={wa['pl_off']}, pl_pre={wa['pl_pre']}, "
            f"net_pooled={wa['net_pooled_pp']:+.2f} pp, net_date_eq={wa['net_date_eq_pp']:+.2f} pp"
        )

    # Claim 2
    rl = agg["real"]
    c2 = agg["c2_gates"]
    lines.append("")
    lines.append(f"CLAIM 2 (joint4_v6 vs V0_base) -- {'PASS' if c2['passed'] else 'FAIL'} "
                 f"[G1_null={c2['g1_null']}, G2_ghost={c2['g2_ghost']}, "
                 f"G3_excess={c2['g3_excess']}, G4_recall={c2['g4_recall']}, G5_fj={c2['g5_fj']}]")
    rel_red = (1.0 - rl["gh_ratio"]) * 100.0 if rl["v0_gh_share"] > 0 else 0.0
    rel_red_u = (1.0 - rl["gh_u_ratio"]) * 100.0 if rl["v0_gh_u_share"] > 0 else 0.0
    lines.append(
        f"  Real unfiltered ({agg['n_groups']} groups, single-leader ghost_50): "
        f"V0_base {rl['v0_tr']} tracks ({rl['v0_cl']} clicks, ghost_50={rl['v0_gh']} = {rl['v0_gh_share']:.2f}%) vs "
        f"joint4_v6 {rl['j4_tr']} tracks ({rl['j4_cl']} clicks, ghost_50={rl['j4_gh']} = {rl['j4_gh_share']:.2f}%, "
        f"ratio={rl['gh_ratio']:.3f}x, rel_change={-rel_red:+.1f}%)"
    )
    lines.append(
        f"  Real unfiltered (union-of-leaders ghost_50 sensitivity): "
        f"V0_base ghost_50={rl['v0_gh_u']} ({rl['v0_gh_u_share']:.2f}%) vs "
        f"joint4_v6 ghost_50={rl['j4_gh_u']} ({rl['j4_gh_u_share']:.2f}%, "
        f"ratio={rl['gh_u_ratio']:.3f}x, rel_change={-rel_red_u:+.1f}%)"
    )
    lines.append(
        f"  Incommensurate shifted null (+{SHIFT_C_SEC}s, +{SHIFT_D_SEC}s): "
        f"{rl['j4_null']}/{rl['j4_tr']} ({rl['null_rate']:.2f}%)"
    )
    lines.append(
        f"  #456 LOCO >= 2.0 ms 3D separation: {rl['loco_sep']}/{rl['loco_pairs']} ({rl['loco_pct']:.1f}%)"
    )
    lines.append(
        f"  #2846-style 5-click continuity (ch2-3 -> target, N_trains={rl['cont_n']}): "
        f"V0_base {rl['cont_v0_u']}/{rl['cont_n']} ({pct(rl['cont_v0_u'], rl['cont_n']):.1f}%) unique, "
        f"{rl['cont_v0_s']}/{rl['cont_v0_u']} ({pct(rl['cont_v0_s'], rl['cont_v0_u']):.1f}%) single-label vs "
        f"joint4_v6 {rl['cont_j4_u']}/{rl['cont_n']} ({pct(rl['cont_j4_u'], rl['cont_n']):.1f}%) unique, "
        f"{rl['cont_j4_s']}/{rl['cont_j4_u']} ({pct(rl['cont_j4_s'], rl['cont_j4_u']):.1f}%) single-label "
        f"(shifted={rl['cont_j4_sh']})"
    )
    fb_note = " (fallback: all groups, 0 p12-trusted)" if agg["planted_used_fallback"] else " (p12-trusted groups)"
    lines.append(
        f"  Independent equal-SNR planted 4-ch suite ({agg['planted_n_groups']} groups{fb_note}, "
        f"seed={INDEP_SEED}, {N_PLANTED_TRIALS} trials/group):"
    )
    for sc in ("S1a_p1_louder", "S1c_ref_echo", "S1d_4ch_echo", "S2_close_2w", "S2b_1.00x", "S2b_0.25x", "S2b_0.00x"):
        v0s = agg["planted"][sc]["v0"]
        j4s = agg["planted"][sc]["j4"]
        drec = j4s["recall_pct"] - v0s["recall_pct"]
        extra = ""
        if sc == "S2b_0.00x":
            extra = f", decoy_hijack={j4s['decoy_hijack']}/{j4s['n_whales']} ({j4s['dh_pct']:.1f}%)"
        lines.append(
            f"    {sc:14s}: "
            f"V0 {v0s['recall_pct']:5.1f}% ({v0s['n_rec']}/{v0s['n_whales']}, ex={v0s['excess']}, fj={v0s['false_joins']}) -> "
            f"J4v6 {j4s['recall_pct']:5.1f}% ({j4s['n_rec']}/{j4s['n_whales']}, ex={j4s['excess']}, fj={j4s['false_joins']}) "
            f"[d_recall={drec:+.1f} pp{extra}]"
        )
    lines.append("")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Independent blind plan-only verifier for watkins-joint4-tracker."
    )
    parser.add_argument("audio_dir", help="Directory containing evaluation FLAC files")
    parser.add_argument("--repo-root", default=".", help="Path to repository root")
    parser.add_argument("--workers", type=int, default=4, help="Number of worker processes")
    parser.add_argument("--out-txt", default="recount.txt", help="Output report text file")
    args = parser.parse_args()

    t0 = time.monotonic()
    audio_dir = Path(args.audio_dir).resolve()
    repo_root = Path(args.repo_root).resolve()
    out_txt = Path(args.out_txt)

    groups_path = resolve_spec_file(repo_root, "groups.txt")
    sha_path = resolve_spec_file(repo_root, "inputs.sha256")
    all_groups = parse_groups(groups_path)
    sha_map = parse_sha256(sha_path)

    eval_groups = [g for g in all_groups if g.role in ("reused_s63w", "fresh_1972")]
    n_reused = sum(1 for g in eval_groups if g.role == "reused_s63w")
    n_fresh = sum(1 for g in eval_groups if g.role == "fresh_1972")
    if n_reused != 23 or n_fresh != 2:
        raise ValueError(f"Expected 23 reused_s63w + 2 fresh_1972 groups, got {n_reused} + {n_fresh}")

    n_verified = verify_evaluation_flacs(audio_dir, eval_groups, sha_map)

    work_items = [(grp, str(audio_dir), str(repo_root)) for grp in eval_groups]
    results_by_gid: dict[str, dict[str, Any]] = {}
    workers = max(1, min(args.workers, len(work_items)))

    done = 0
    if workers == 1:
        for item in work_items:
            res = process_group(item)
            results_by_gid[res["gid"]] = res
            done += 1
            print(
                f"[{done:2d}/{len(work_items)}] {res['gid']} ({res['role']}) "
                f"{res['elapsed_s']:.1f}s V0={res['v0_n_tracks']} J4={res['j4_n_tracks']}",
                file=sys.stderr, flush=True,
            )
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(process_group, item): item[0].gid for item in work_items}
            for fut in as_completed(futs):
                res = fut.result()
                results_by_gid[res["gid"]] = res
                done += 1
                print(
                    f"[{done:2d}/{len(work_items)}] {res['gid']} ({res['role']}) "
                    f"{res['elapsed_s']:.1f}s V0={res['v0_n_tracks']} J4={res['j4_n_tracks']}",
                    file=sys.stderr, flush=True,
                )

    ordered_results = [results_by_gid[g.gid] for g in eval_groups]
    reused_res = [r for r in ordered_results if r["role"] == "reused_s63w"]
    fresh_res = [r for r in ordered_results if r["role"] == "fresh_1972"]

    agg_reused = aggregate_cohort("reused_s63w", reused_res)
    agg_fresh = aggregate_cohort("fresh_1972", fresh_res)
    agg_comb = aggregate_cohort("evaluation (combined)", ordered_results)

    elapsed_total = time.monotonic() - t0

    report: list[str] = []
    report.append("INDEPENDENT BLIND PLAN-ONLY RECOUNT: watkins-joint4-tracker")
    report.append(f"SHA-256 verification: {n_verified}/100 evaluation FLACs verified OK (nominal FS={FS} Hz)")
    report.append(
        f"Groups: reused_s63w={len(reused_res)} (6 dates), fresh_1972={len(fresh_res)} (1 date), "
        f"combined={len(ordered_results)} (7 dates)"
    )
    report.append(f"Workers: {workers}, elapsed: {elapsed_total:.1f} s, planted seed: {INDEP_SEED}")
    report.append("")
    report.append("PER-GROUP SUMMARY TABLE")
    report.append(
        f"{'role':11s} {'gid':8s} {'date':11s} {'dur_s':6s} "
        f"{'c_dom':5s} {'c_opp':5s} {'R_asy':5s} {'R_ctl':5s} {'trst':4s} "
        f"{'V0_tr':5s} {'V0_gh':5s} {'J4_tr':5s} {'J4_gh':5s} {'null':4s}"
    )
    for r in ordered_results:
        g = r["gate"]
        report.append(
            f"{r['role']:11s} {r['gid']:8s} {r['date']:11s} {r['dur_s']:6.1f} "
            f"{g['c_dom']:5d} {g['c_opp']:5d} {g['R_asym']:5.1f} {g['R_ctrl']:5.1f} "
            f"{'YES' if g['trusted'] else 'no':4s} "
            f"{r['v0_n_tracks']:5d} {r['v0_n_ghost50']:5d} "
            f"{r['j4_n_tracks']:5d} {r['j4_n_ghost50']:5d} {r['j4_null_tracks']:4d}"
        )
    report.append("")

    for agg in (agg_reused, agg_fresh, agg_comb):
        report.extend(format_cohort_report(agg))

    text = "\n".join(line.rstrip() for line in report).rstrip() + "\n"
    out_txt.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
