"""Pre-registered 4-channel S63W waveform validation of T-2952 and separator-fix benchmark.

Self-contained audit script for 4-channel 40 kHz synchronized Dominica recordings from the
public Watkins S63W set (37 groups = 148 FLACs; 14 development groups, 23 held-out scoring
groups; zero tape overlap with the 22 master tapes in #2762).

Three pre-registered parts:
  Part 1: Physical 4-channel waveform validation of T-2952 (ghost_50) on the unseen orthogonal
          hydrophone pair (C, D) via symmetric 3D d_CD-conservation (D / F / U partition),
          strict LOO leader delay estimation, symmetric -lag / 0 / +lag windows, direct C->D
          waveform coherence, matched real distinct-3D 2-whale control, and 4-ch adversarial
          S2b_u_collide_4ch control.
  Part 2: Non-circular fixed independent cross-pair catalog benchmark on real 4-ch audio
          comparing V0..V4 on identical denominators (Coverage, Excess/100, Dual-source).
  Part 3: Controlled 1-to-1 synthetic suite (S0_bg_only, S1a_p1_louder, S1b_p0_louder,
          S1c_ref_echo, S1d_2ch_echo, S2_close_2w, S2b_u_collide_2w, S3_mixed_2w).

Single confirmatory separator candidate: V3_uwave_echo.
Negative control: V4_refract12 (blind 12 ms detector refractory period).

Usage:
  python3 -I experiments/watkins-s63w-waveform-validation/audit.py <AUDIO_DIR> \
      --repo-root <REPO_ROOT> --role <development|scoring> [--workers 4] [--out-json out.json]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

# Pin BLAS/OpenMP threads per worker for deterministic multiprocessing scaling
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import soundfile as sf
from scipy.fft import ifft, next_fast_len, rfft

# ---- Frozen constants ----
FS = 40000
U_TOL_COLL_S = 0.0006
U_TOL_GHOST_S = 0.0008
LAG_MIN_S = 0.002
LAG_MAX_S = 0.060
MAXLAG_4CH = 0.080
SYM_LO_S = 0.00025
SYM_HI_S = 0.079
COH_MIN = 0.25
Z_LDR_MIN = 6.0
Z_F_MIN = 8.0
HC_F_MIN = 0.075
DCD_DIFF_S = 0.0015
MASK_HW_S = 0.0018
HIT_HW_S = 0.0010
H_CLICK_MIN = 0.12
PRE_THR = 0.45
PRE_SNR = 4.0

VARIANTS = [
    "V0_base",
    "V1_u_earlier",
    "V1_u_louder",
    "V1_u_waveform",
    "V2_echo_noamp",
    "V3_uwave_echo",
    "V4_refract12",
]
CONFIRMATORY_VARIANT = "V3_uwave_echo"

SCEN_SEEDS = {
    "S0_bg_only": 7,
    "S1a_p1_louder": 11,
    "S1b_p0_louder": 23,
    "S1c_ref_echo": 37,
    "S1d_2ch_echo": 43,
    "S2_close_2w": 53,
    "S2b_u_collide_2w": 61,
    "S3_mixed_2w": 71,
}

# Dates in S63W scoring split that also appear in #2762 (on different master tapes 84015 & 84017)
SHARED_DATES_WITH_2762 = {"20-Mar-1984", "21-Mar-1984"}
NOISY_1995_DATE = "27-Apr-1995"


# ---- Pinned I/O & Signal Helpers ----

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_groups_and_hashes(repo_root: Path, role: str):
    groups_path = repo_root / "experiments/w01-watkins-gap/groups.txt"
    sha_path = repo_root / "experiments/watkins-s63w-waveform-validation/inputs.sha256"
    sha_map = {}
    for line in open(sha_path, encoding="utf-8"):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if len(parts) >= 2:
            sha_map[parts[1]] = parts[0]

    groups = []
    for line in open(groups_path, encoding="utf-8"):
        parts = line.split()
        if not parts:
            continue
        gid, date, tape = parts[0], parts[1], parts[2]
        stems = parts[4:8]
        is_score = gid.startswith("s")
        is_dev = gid.startswith(("d", "o"))
        if not (is_score or is_dev):
            raise ValueError(f"Unexpected group ID: {gid}")
        if role == "development" and not is_dev:
            continue
        if role == "scoring" and not is_score:
            continue
        groups.append(dict(gid=gid, date=date, tape=tape, stems=stems))
    return groups, sha_map


def load_4ch_verified(audio_dir: Path, stems: list[str], sha_map: dict[str, str]) -> list[np.ndarray]:
    xs = []
    for st in stems:
        fn = f"{st}.flac"
        p = audio_dir / fn
        if not p.exists():
            raise FileNotFoundError(f"Missing pinned FLAC: {fn}")
        got = sha256_file(p)
        exp = sha_map[fn]
        if got != exp:
            raise ValueError(f"SHA-256 mismatch for {fn}: expected {exp}, got {got}")
        x, _hdr_sr = sf.read(p, always_2d=True)
        # Always read at nominal 40,000 Hz (ignoring erroneous 43,900 Hz header on 90039002.flac)
        xs.append(x[:, 0].astype(np.float64) * 32768.0)
    n = min(len(x) for x in xs)
    return [x[:n] for x in xs]


def compute_env(b: np.ndarray, fs: int = FS) -> np.ndarray:
    psi = np.sqrt(np.clip(b[1:-1].astype(float) ** 2 - b[:-2].astype(float) * b[2:], 0.0, None))
    w = max(1, int(0.0005 * fs))
    return np.convolve(np.concatenate([[0.0], psi, [0.0]]), np.ones(w) / w, "same")


def pair_coh(ba: np.ndarray, bb: np.ndarray, ta_s: float, tb_s: float, fs: int = FS) -> float:
    """Direct normalized waveform cross-correlation magnitude between ba at ta_s and bb around tb_s (+-0.5 ms)."""
    pre, post, hw = int(0.001 * fs), int(0.003 * fs), int(0.0005 * fs)
    pa, pb = int(round(ta_s * fs)), int(round(tb_s * fs))
    if pa - pre < 0 or pa + post > len(ba) or pb - pre - hw < 0 or pb + post + hw > len(bb):
        return 0.0
    a = ba[pa - pre:pa + post].astype(float)
    seg = bb[pb - pre - hw:pb + post + hw].astype(float)
    a = a - a.mean()
    na = float(np.linalg.norm(a)) + 1e-12
    v = np.lib.stride_tricks.sliding_window_view(seg, len(a))
    v = v - v.mean(axis=1, keepdims=True)
    r = (v @ a) / (na * (np.linalg.norm(v, axis=1) + 1e-12))
    return float(np.max(np.abs(r)))


def gcc_curves(S, ba: np.ndarray, bb: np.ndarray, pk: np.ndarray, fs: int = FS, maxlag: float = MAXLAG_4CH):
    """Full GCC-PHAT envelope curves (n_clicks, 2*L+1) over [-maxlag, +maxlag] with electrical ZERO masked."""
    pre, post, L = int(S.TPRE * fs), int(S.TPOST * fs), int(maxlag * fs)
    nt = pre + post
    n = next_fast_len(2 * nt + 2 * L)
    f = np.fft.rfftfreq(n, 1.0 / fs)
    mask = (f >= S.BAND[0]) & (f <= S.BAND[1])
    win = np.hanning(nt)
    scale = n / (2.0 * mask.sum())
    curves = np.zeros((len(pk), 2 * L + 1), dtype=np.float32)
    valid = np.zeros(len(pk), dtype=bool)
    for k, p in enumerate(pk):
        if p - pre - L < 0 or p + post + L >= len(ba):
            continue
        Sp = rfft(bb[p - pre - L:p + post + L].astype(float), n)
        Tp = rfft(ba[p - pre:p + post] * win, n)
        R = Sp * np.conj(Tp)
        a = np.abs(R)
        R = np.where(mask & (a > 0), R / np.maximum(a, 1e-30), 0.0)
        Z = np.zeros(n, complex)
        Z[:len(R)] = 2.0 * R
        curves[k] = np.abs(ifft(Z))[:2 * L + 1] * scale
        valid[k] = True
    z = int(round(S.ZERO * fs))
    curves[:, L - z:L + z + 1] = 0.0
    return curves, valid, L


def stacked_top1(curves: np.ndarray, valid: np.ndarray, idxs: list[int], L: int,
                 mask_lags_per_idx: dict[int, list[float]] | None = None,
                 mask_hw_s: float = MASK_HW_S, fs: int = FS):
    """Return (lag_s, mean_height, robust_z) of the single dominant peak of the click-averaged GCC curve."""
    use = [i for i in idxs if valid[i]]
    if len(use) < 3:
        return None
    sub = curves[use].copy()
    if mask_lags_per_idx is not None:
        hw = int(round(mask_hw_s * fs))
        for row, i in enumerate(use):
            for ml in mask_lags_per_idx.get(i, ()):
                c = int(round(ml * fs)) + L
                sub[row, max(0, c - hw):min(sub.shape[1], c + hw + 1)] = 0.0
    mean_c = sub.mean(axis=0)
    med = float(np.median(mean_c))
    mad = float(np.median(np.abs(mean_c - med))) + 1e-6
    ix = int(np.argmax(mean_c))
    return (ix - L) / fs, float(mean_c[ix]), float((mean_c[ix] - med) / (1.4826 * mad))


def sample_idxs(idxs: list[int], k: int = 24) -> list[int]:
    if len(idxs) <= k:
        return list(idxs)
    return [idxs[int(p)] for p in np.linspace(0, len(idxs) - 1, k)]


def cluster_mode(cands_per_click: list[list[float]], tol: float = 0.0010, min_frac: float = 0.40):
    n_c = len(cands_per_click)
    req = max(3, math.ceil(min_frac * n_c))
    if n_c < 3:
        return None
    pairs = [(v, ci) for ci, xs in enumerate(cands_per_click) for v in xs]
    if len(pairs) < req:
        return None
    pairs.sort(key=lambda x: x[0])
    vals = np.array([p[0] for p in pairs], dtype=float)
    cids = np.array([p[1] for p in pairs], dtype=int)
    lo = np.searchsorted(vals, vals - tol, side="left")
    hi = np.searchsorted(vals, vals + tol, side="right")
    best_v, best_n = None, 0
    for k in range(len(vals)):
        a, b = int(lo[k]), int(hi[k])
        if b - a <= best_n or b - a < req:
            continue
        cnt = len(set(cids[a:b].tolist()))
        if cnt > best_n:
            best_n = cnt
            best_v = float(vals[k])
    if best_n < req or best_v is None:
        return None
    inliers = [min(xs, key=lambda x: abs(x - best_v)) for xs in cands_per_click if any(abs(x - best_v) <= tol for x in xs)]
    return float(median(inliers))


# ---- Exact T-2952 Click-Table Helpers ----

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

    click_leaders = defaultdict(set)
    r = 0
    for l in range(n):
        ul = u_s[l]
        while r < n and u_s[r] - ul <= U_TOL_GHOST_S:
            r += 1
        il = order[l]
        tl, sl = t[il], s[il]
        for k in range(l + 1, r):
            ik = order[k]
            sk = s[ik]
            if sk == sl:
                continue
            dt = t[ik] - tl
            if LAG_MIN_S <= dt <= LAG_MAX_S:
                click_leaders[ik].add(sl)
            elif LAG_MIN_S <= -dt <= LAG_MAX_S:
                click_leaders[il].add(sk)

    g50, g35 = set(), set()
    primary_leader = {}
    med_lvl = {si: float(median(lvl[i] for i in idxs)) for si, idxs in src_clicks.items()}
    louder_50 = 0
    for si, idxs in src_clicks.items():
        n_c = len(idxs)
        trail = [i for i in idxs if i in click_leaders]
        if len(trail) >= math.ceil(0.35 * n_c):
            g35.add(si)
        if len(trail) >= math.ceil(0.50 * n_c):
            g50.add(si)
            cnt = Counter()
            for i in trail:
                for ldr in click_leaders[i]:
                    cnt[ldr] += 1
            best_cnt = max(cnt.values())
            p = min(ldr for ldr, c in cnt.items() if c == best_cnt)
            primary_leader[si] = p
            if med_lvl[si] > med_lvl[p]:
                louder_50 += 1

    return dict(
        n_sources=len(src_clicks),
        src_clicks=dict(src_clicks),
        u=u,
        g50=g50,
        g35=g35,
        primary_leader=primary_leader,
        louder_50=louder_50,
        med_lvl=med_lvl,
    )


def tracks_to_table(t_arr: np.ndarray, amp_arr: np.ndarray, tracks: list, ref: int, mintr: int):
    med_a = float(np.median(amp_arr)) if len(amp_arr) else 1.0
    rows = []
    for sid, (q, d_raw) in enumerate(tracks):
        if len(q) < mintr:
            continue
        ds = -d_raw if ref else d_raw
        lv = 20.0 * np.log10(np.maximum(amp_arr[q], 1e-12) / max(med_a, 1e-12))
        for qi, di, li in zip(q, ds, lv):
            rows.append((float(t_arr[qi]), float(di), int(sid), float(li)))
    rows.sort(key=lambda r: (r[0], r[2], r[1]))
    return [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows], [r[3] for r in rows]


# ---- Separator Variants V0..V4 ----

def dedup_u_earlier(t, tracks, mintr, frac=0.50, tol_u=U_TOL_GHOST_S, lag_lo=LAG_MIN_S, lag_hi=LAG_MAX_S):
    lu_l, lt_l, ls_l = [], [], []
    for sid, (q, d) in enumerate(tracks):
        if len(q) >= mintr:
            lu_l.append(t[q] + d)
            lt_l.append(t[q])
            ls_l.append(np.full(len(q), sid, dtype=int))
    if not lu_l:
        return tracks
    lu, lt, ls = np.concatenate(lu_l), np.concatenate(lt_l), np.concatenate(ls_l)
    o = np.argsort(lu)
    lu, lt, ls = lu[o], lt[o], ls[o]
    out = []
    for sid, (q, d) in enumerate(tracks):
        if len(q) < mintr:
            out.append((q, d))
            continue
        u, tq = t[q] + d, t[q]
        lo = np.searchsorted(lu, u - tol_u, side="left")
        hi = np.searchsorted(lu, u + tol_u, side="right")
        hits = 0
        for idx in range(len(q)):
            a, b = lo[idx], hi[idx]
            if b > a:
                dt = tq[idx] - lt[a:b]
                if np.any((ls[a:b] != sid) & (dt >= lag_lo) & (dt <= lag_hi)):
                    hits += 1
        if hits < math.ceil(frac * len(q)):
            out.append((q, d))
    return out


def dedup_u_louder(t, amp, tracks, mintr, frac=0.50, tol_u=U_TOL_GHOST_S, lag_lo=LAG_MIN_S, lag_hi=LAG_MAX_S):
    n_tr = len(tracks)
    med_amp = [float(np.median(amp[q])) if len(q) else 0.0 for q, _ in tracks]
    med_t = [float(np.median(t[q])) if len(q) else 0.0 for q, _ in tracks]
    order = sorted(range(n_tr), key=lambda j: (-(len(tracks[j][0]) >= mintr), -med_amp[j], med_t[j]))
    kept_idx = []
    ku, kt = np.empty(0, float), np.empty(0, float)
    for j in order:
        q, d = tracks[j]
        if len(q) < mintr:
            kept_idx.append(j)
            continue
        u, tq = t[q] + d, t[q]
        if len(ku):
            lo = np.searchsorted(ku, u - tol_u, side="left")
            hi = np.searchsorted(ku, u + tol_u, side="right")
            hits = 0
            for idx in range(len(q)):
                a, b = lo[idx], hi[idx]
                if b > a:
                    dt = np.abs(tq[idx] - kt[a:b])
                    if np.any((dt >= lag_lo) & (dt <= lag_hi)):
                        hits += 1
            if hits >= math.ceil(frac * len(q)):
                continue
        kept_idx.append(j)
        ku = np.concatenate([ku, u])
        kt = np.concatenate([kt, tq])
        o = np.argsort(ku)
        ku, kt = ku[o], kt[o]
    ks = set(kept_idx)
    return [tracks[j] for j in range(n_tr) if j in ks]


def dedup_u_waveform(t, amp, tracks, env_nr, mintr, fs=FS, frac=0.50, tol_u=U_TOL_GHOST_S,
                     lag_lo=LAG_MIN_S, lag_hi=LAG_MAX_S, pre_thr=PRE_THR, pre_snr=PRE_SNR):
    n_tr = len(tracks)
    big = [j for j in range(n_tr) if len(tracks[j][0]) >= mintr]
    if len(big) < 2:
        return tracks
    med_amp = {j: float(np.median(amp[tracks[j][0]])) for j in big}
    tr_u = {j: t[tracks[j][0]] + tracks[j][1] for j in big}
    tr_t = {j: t[tracks[j][0]] for j in big}
    hw = int(0.0010 * fs)
    n_env = len(env_nr)
    med_e = float(np.median(env_nr)) + 1e-12
    spans = {j: (float(tr_t[j][0]), float(tr_t[j][-1])) for j in big}

    drop = set()
    for idx_a, a in enumerate(big):
        t0a, t1a = spans[a]
        ua, ta = tr_u[a], tr_t[a]
        for b in big[idx_a + 1:]:
            t0b, t1b = spans[b]
            if t0b > t1a + lag_hi or t1b < t0a - lag_hi:
                continue
            ub, tb = tr_u[b], tr_t[b]
            ob = np.argsort(ub)
            ubs, tbs = ub[ob], tb[ob]
            lo = np.searchsorted(ubs, ua - tol_u, side="left")
            hi = np.searchsorted(ubs, ua + tol_u, side="right")
            ah_l, bh_t, ab_p = set(), set(), []
            bh_l, ah_t, ba_p = set(), set(), []
            for ia in range(len(ua)):
                for pos in range(lo[ia], hi[ia]):
                    ib = int(ob[pos])
                    dt = tbs[pos] - ta[ia]
                    if lag_lo <= dt <= lag_hi:
                        ah_l.add(ia); bh_t.add(ib); ab_p.append((ua[ia], dt))
                    elif lag_lo <= -dt <= lag_hi:
                        bh_l.add(ib); ah_t.add(ia); ba_p.append((ub[ib], -dt))
            for early, late, eh, lh, pairs in ((a, b, ah_l, bh_t, ab_p), (b, a, bh_l, ah_t, ba_p)):
                ne_req = math.ceil(frac * len(tr_t[early]))
                nl_req = math.ceil(frac * len(tr_t[late]))
                if len(eh) < ne_req and len(lh) < nl_req:
                    continue
                pre_r, post_r, pre_snrs = [], [], []
                for u0, lag in pairs:
                    iu, ip, iq = int(round(u0 * fs)), int(round((u0 - lag) * fs)), int(round((u0 + lag) * fs))
                    if hw <= ip and iq + hw < n_env:
                        e0 = float(np.max(env_nr[iu - hw:iu + hw + 1]))
                        ep = float(np.max(env_nr[ip - hw:ip + hw + 1]))
                        eq = float(np.max(env_nr[iq - hw:iq + hw + 1]))
                        pre_r.append(ep / max(e0, 1e-12))
                        post_r.append(eq / max(e0, 1e-12))
                        pre_snrs.append(ep / med_e)
                scen2 = (
                    bool(pre_r)
                    and median(pre_r) >= pre_thr
                    and median(pre_r) > median(post_r)
                    and median(pre_snrs) >= pre_snr
                    and med_amp[late] > med_amp[early]
                )
                if scen2:
                    if len(eh) >= ne_req or len(lh) >= nl_req:
                        drop.add(early)
                elif len(lh) >= nl_req:
                    drop.add(late)

    # Pooled-leader pass for split leaders (Scenario I / III)
    surv = [j for j in big if j not in drop]
    if len(surv) >= 2:
        lu = np.concatenate([tr_u[j] for j in surv])
        lt = np.concatenate([tr_t[j] for j in surv])
        ls = np.concatenate([np.full(len(tr_t[j]), j, dtype=int) for j in surv])
        o = np.argsort(lu)
        lu, lt, ls = lu[o], lt[o], ls[o]
        for j in surv:
            uj, tj = tr_u[j], tr_t[j]
            lo = np.searchsorted(lu, uj - tol_u, side="left")
            hi = np.searchsorted(lu, uj + tol_u, side="right")
            hits = 0
            pre_r, post_r, pre_snrs = [], [], []
            for idx in range(len(uj)):
                a, b = lo[idx], hi[idx]
                if b > a:
                    m = (ls[a:b] != j) & ((tj[idx] - lt[a:b]) >= lag_lo) & ((tj[idx] - lt[a:b]) <= lag_hi)
                    if m.any():
                        hits += 1
                        lag = float(np.min(tj[idx] - lt[a:b][m]))
                        iu, ip, iq = int(round(uj[idx] * fs)), int(round((uj[idx] - lag) * fs)), int(round((uj[idx] + lag) * fs))
                        if hw <= ip and iq + hw < n_env:
                            e0 = float(np.max(env_nr[iu - hw:iu + hw + 1]))
                            ep = float(np.max(env_nr[ip - hw:ip + hw + 1]))
                            eq = float(np.max(env_nr[iq - hw:iq + hw + 1]))
                            pre_r.append(ep / max(e0, 1e-12))
                            post_r.append(eq / max(e0, 1e-12))
                            pre_snrs.append(ep / med_e)
            if hits >= math.ceil(frac * len(uj)):
                if not (pre_r and median(pre_r) >= pre_thr and median(pre_r) > median(post_r) and median(pre_snrs) >= pre_snr):
                    drop.add(j)
    return [tracks[j] for j in range(n_tr) if j not in drop]


def drop_echoes_pooled_noamp(t, tracks, mintr, echo_max=0.060):
    all_t, all_s = [], []
    for sid, (q, _) in enumerate(tracks):
        if len(q) >= mintr:
            all_t.append(t[q])
            all_s.append(np.full(len(q), sid, dtype=int))
    if not all_t:
        return tracks
    pt, ps = np.concatenate(all_t), np.concatenate(all_s)
    o = np.argsort(pt)
    pt, ps = pt[o], ps[o]
    keep = []
    for sid, (q, d) in enumerate(tracks):
        if len(q) < 3:
            keep.append((q, d))
            continue
        tq = t[q]
        lo = np.searchsorted(pt, tq - echo_max, side="left")
        hi = np.searchsorted(pt, tq - 0.001, side="right")
        me_l, lag_l = [], []
        for idx in range(len(q)):
            a, b = lo[idx], hi[idx]
            if b > a:
                m = ps[a:b] != sid
                if m.any():
                    lags = tq[idx] - pt[a:b][m]
                    me_l.append(np.full(len(lags), idx, dtype=int))
                    lag_l.append(lags)
        if not me_l:
            keep.append((q, d))
            continue
        me, lag = np.concatenate(me_l), np.concatenate(lag_l)
        req = math.ceil(0.6 * len(q))
        if len(np.unique(me)) < req:
            keep.append((q, d))
            continue
        if not any(len(np.unique(me[np.abs(lag - c) <= 0.0006])) >= req for c in np.unique(np.round(lag, 4))):
            keep.append((q, d))
    return keep


def run_all_variants_pair(S, B_pair, fs=FS, fixed_ref=None):
    """Run shared front-end once for V0..V3, plus separate front-end for V4_refract12."""
    Det = [S.detect(b, fs) for b in B_pair]
    ref = int(Det[1][2] > Det[0][2]) if fixed_ref is None else fixed_ref
    pk, amp, _ = Det[ref]
    t = pk / fs
    z = [np.unique(d[0][S.buzz(d[0] / fs)] // (2 * fs)) for d in Det]
    ok = ~np.isin(pk // (2 * fs), np.concatenate(z))
    pk, amp, t = pk[ok], amp[ok], t[ok]
    cand = S.delays(B_pair[ref], B_pair[1 - ref], pk, fs)
    tr0 = S.merge_pulses(t, amp, S.rescue(t, amp, S.label(t, cand), Det[1 - ref][0] / fs, cand))
    env_nr = compute_env(B_pair[1 - ref], fs)
    tr_wf = dedup_u_waveform(t, amp, tr0, env_nr, S.MINTR, fs)

    res = {
        "V0_base":       (t, amp, S.drop_echoes(t, amp, tr0)),
        "V1_u_earlier":  (t, amp, S.drop_echoes(t, amp, dedup_u_earlier(t, tr0, S.MINTR))),
        "V1_u_louder":   (t, amp, S.drop_echoes(t, amp, dedup_u_louder(t, amp, tr0, S.MINTR))),
        "V1_u_waveform": (t, amp, S.drop_echoes(t, amp, tr_wf)),
        "V2_echo_noamp": (t, amp, drop_echoes_pooled_noamp(t, tr0, S.MINTR, S.ECHO)),
        "V3_uwave_echo": (t, amp, drop_echoes_pooled_noamp(t, tr_wf, S.MINTR, S.ECHO)),
    }
    orig_s = S.SPACE
    try:
        S.SPACE = 0.012
        D4 = [S.detect(b, fs) for b in B_pair]
        pk4, amp4, _ = D4[ref]
        t4 = pk4 / fs
        z4 = [np.unique(d[0][S.buzz(d[0] / fs)] // (2 * fs)) for d in D4]
        ok4 = ~np.isin(pk4 // (2 * fs), np.concatenate(z4))
        pk4, amp4, t4 = pk4[ok4], amp4[ok4], t4[ok4]
        cand4 = S.delays(B_pair[ref], B_pair[1 - ref], pk4, fs)
        tr4 = S.drop_echoes(t4, amp4, S.merge_pulses(t4, amp4, S.rescue(t4, amp4, S.label(t4, cand4), D4[1 - ref][0] / fs, cand4)))
        res["V4_refract12"] = (t4, amp4, tr4)
    finally:
        S.SPACE = orig_s
    return ref, len(t), res


def compute_trust_gate(S, X_pair, V0_out, fs=FS):
    """Exact #2762 shifted-channel trust gate on V0_base (rolls raw X_pair[1] identically to #2762)."""
    t0, _, tr0 = V0_out
    n_det = len(t0)
    if n_det == 0:
        return False, 0.0, 0.0
    real = sum(len(q) for q, _ in tr0) / n_det
    dur_s = len(X_pair[0]) / fs
    shifts_s = [max(5, int(round(f * dur_s))) for f in (0.17, 0.37, 0.61)]
    sh_vals = []
    for sh in shifts_s:
        R = S.separate(X_pair[0], np.roll(X_pair[1], sh * fs), fs)
        sh_vals.append(sum(len(q) for q, _ in R["tracks"]) / len(R["t"]) if len(R["t"]) else 0.0)
    chance = float(np.mean(sh_vals))
    trusted = (real >= 0.10) and (real >= 3.0 * chance)
    return trusted, real, chance


# ---- Part 1: Symmetric 3D d_CD-Conservation 4-Channel Unseen-Pair Witness ----

def sym_window_ok(mc: float, md: float, lag: float) -> bool:
    for base in (mc, md):
        for tgt in (base - lag, base, base + lag):
            if abs(tgt) > SYM_HI_S or abs(tgt) < SYM_LO_S:
                return False
    return True


def classify_3d_sym(B4, oidx, t, gd, curC, valC, curD, valD, L, g_sid, p_sid, match_u=True, fs=FS):
    """Classify candidate pair (p_sid -> g_sid) into mutually exclusive D / F / U on unseen (C, D).

    Returns (cat, placebo_plus, zero_shift, D_top1, placebo_top1, eval_sym).
      F: 3D d_CD conservation violation (distinct coherent 3D source on C, D with |Delta d_CD| > 1.5 ms,
         z >= 8.0, mean GCC >= 0.075, and median direct pair_coh(C, D) >= 0.25), tested symmetrically
         on unmasked g, masked g, and masked p.
      D: Strict LOO leader arrival lock (-lag) on >= ceil(50%) of symmetric-window clicks (>=3) on BOTH
         C and D (per-click GCC >= 0.12 within +-1.0 ms AND direct pair_coh(C, D) >= 0.25) while symmetric
         placebo (+lag) does NOT reach ceil(50%).
      U: Ambiguous / unverified.
    """
    c_ch, d_ch = oidx
    u_dom = gd["u"]
    src_clicks = gd["src_clicks"]
    p_idxs, g_idxs = src_clicks[p_sid], src_clicks[g_sid]
    matched = []
    for ig in g_idxs:
        for ip in p_idxs:
            lag = t[ig] - t[ip]
            if LAG_MIN_S <= lag <= LAG_MAX_S:
                if (match_u and abs(u_dom[ig] - u_dom[ip]) <= U_TOL_GHOST_S) or (
                    not match_u and abs(u_dom[ig] - u_dom[ip]) > U_TOL_GHOST_S
                ):
                    matched.append((ig, ip, lag))
                    break
    lag_by_ig = {ig: lag for ig, _, lag in matched}
    lag_by_ip = defaultdict(list)
    for _, ip, lag in matched:
        lag_by_ip[ip].append(lag)

    pkC_p = stacked_top1(curC, valC, p_idxs, L, fs=fs)
    pkD_p = stacked_top1(curD, valD, p_idxs, L, fs=fs)
    if pkC_p is None or pkD_p is None or pkC_p[2] < Z_LDR_MIN or pkD_p[2] < Z_LDR_MIN:
        return "U", False, False, False, False, False
    mc_p, md_p = pkC_p[0], pkD_p[0]
    dcd_p = md_p - mc_p

    def is_valid_distinct(mc_a, hc_a, zc_a, md_a, hd_a, zd_a, ref_dcd, idxs):
        if zc_a < Z_F_MIN or hc_a < HC_F_MIN or zd_a < Z_F_MIN or hd_a < HC_F_MIN:
            return False
        if abs((md_a - mc_a) - ref_dcd) <= DCD_DIFF_S:
            return False
        cohs = [pair_coh(B4[c_ch], B4[d_ch], t[i] + mc_a, t[i] + md_a, fs) for i in sample_idxs(idxs, 24)]
        return bool(cohs) and median(cohs) >= COH_MIN

    # Step 1a: Unmasked g top-1 vs leader d_CD
    pkC_g0 = stacked_top1(curC, valC, g_idxs, L, fs=fs)
    pkD_g0 = stacked_top1(curD, valD, g_idxs, L, fs=fs)
    if pkC_g0 is not None and pkD_g0 is not None:
        if is_valid_distinct(*pkC_g0, *pkD_g0, dcd_p, g_idxs):
            return "F", False, False, False, False, False

    # Step 1b: Masked g (masking leader's -lag and 0-shift) vs leader d_CD
    maskC_g = {ig: ([mc_p - lag_by_ig[ig], mc_p] if ig in lag_by_ig else [mc_p]) for ig in g_idxs}
    maskD_g = {ig: ([md_p - lag_by_ig[ig], md_p] if ig in lag_by_ig else [md_p]) for ig in g_idxs}
    pkC_g1 = stacked_top1(curC, valC, g_idxs, L, maskC_g, fs=fs)
    pkD_g1 = stacked_top1(curD, valD, g_idxs, L, maskD_g, fs=fs)
    if pkC_g1 is not None and pkD_g1 is not None:
        if is_valid_distinct(*pkC_g1, *pkD_g1, dcd_p, g_idxs):
            return "F", False, False, False, False, False

    # Step 1c: Symmetric mirror — Masked p (masking g's +lag and 0-shift) vs g's d_CD
    if pkC_g0 is not None and pkD_g0 is not None and pkC_g0[2] >= Z_LDR_MIN and pkD_g0[2] >= Z_LDR_MIN:
        mc_g, md_g = pkC_g0[0], pkD_g0[0]
        dcd_g = md_g - mc_g
        maskC_p = {ip: ([mc_g] + [mc_g + l for l in lag_by_ip.get(ip, ())]) for ip in p_idxs}
        maskD_p = {ip: ([md_g] + [md_g + l for l in lag_by_ip.get(ip, ())]) for ip in p_idxs}
        pkC_p1 = stacked_top1(curC, valC, p_idxs, L, maskC_p, fs=fs)
        pkD_p1 = stacked_top1(curD, valD, p_idxs, L, maskD_p, fs=fs)
        if pkC_p1 is not None and pkD_p1 is not None:
            if is_valid_distinct(*pkC_p1, *pkD_p1, dcd_g, p_idxs):
                return "F", False, False, False, False, False

    # Step 2 (D-check): LOO leader arrival lock (-lag) vs symmetric placebo (+lag) and zero-shift (0)
    m_sym = h_lock = h_plus = h_zero = 0
    h_lock1 = h_plus1 = 0
    hw = int(round(HIT_HW_S * fs))
    for ig, _, lag in matched:
        if not valC[ig] or not valD[ig]:
            continue
        p_loo = [ip for ip in p_idxs if abs(t[ip] - t[ig]) > 0.060 and valC[ip] and valD[ip]]
        if len(p_loo) < 3:
            continue
        mc_l = (int(np.argmax(curC[p_loo].mean(axis=0))) - L) / fs
        md_l = (int(np.argmax(curD[p_loo].mean(axis=0))) - L) / fs
        if not sym_window_ok(mc_l, md_l, lag):
            continue
        m_sym += 1
        top_c = (int(np.argmax(curC[ig])) - L) / fs
        top_d = (int(np.argmax(curD[ig])) - L) / fs

        def hit_at(tc, td, top1_only=False):
            ic, id_ = int(round(tc * fs)) + L, int(round(td * fs)) + L
            hc = float(np.max(curC[ig, max(0, ic - hw):min(curC.shape[1], ic + hw + 1)]))
            hd = float(np.max(curD[ig, max(0, id_ - hw):min(curD.shape[1], id_ + hw + 1)]))
            if hc < H_CLICK_MIN or hd < H_CLICK_MIN:
                return False
            if top1_only and (abs(top_c - tc) > HIT_HW_S or abs(top_d - td) > HIT_HW_S):
                return False
            return pair_coh(B4[c_ch], B4[d_ch], t[ig] + tc, t[ig] + td, fs) >= COH_MIN

        if hit_at(mc_l - lag, md_l - lag): h_lock += 1
        if hit_at(mc_l + lag, md_l + lag): h_plus += 1
        if hit_at(mc_l, md_l): h_zero += 1
        if hit_at(mc_l - lag, md_l - lag, True): h_lock1 += 1
        if hit_at(mc_l + lag, md_l + lag, True): h_plus1 += 1

    if m_sym >= 3:
        req = math.ceil(0.50 * m_sym)
        pl_hit = (h_plus >= req)
        z_hit = (h_zero >= req)
        d1_hit = (h_lock1 >= req and h_plus1 < req)
        pl1_hit = (h_plus1 >= req)
        if h_lock >= req and not pl_hit:
            return "D", pl_hit, z_hit, d1_hit, pl1_hit, True
        return "U", pl_hit, z_hit, d1_hit, pl1_hit, True
    return "U", False, False, False, False, False


def audit_part1_pair(S, B4, pidx, oidx, ref, t, d, s, lvl, fs=FS):
    r_ch, nr_ch = pidx[ref], pidx[1 - ref]
    c_ch, d_ch = oidx
    np_ = count_u_collisions(t, d, s, +1)
    nm_ = count_u_collisions(t, d, s, -1)
    dom_sign = +1 if np_ >= nm_ else -1
    inf_ref = 0 if dom_sign == +1 else 1
    n_dom, n_opp = max(np_, nm_), min(np_, nm_)
    r_asym = n_dom / max(1, n_opp)
    n_ctrl = delay_rotation_control(t, d, s, dom_sign)
    r_ctrl = n_dom / max(1.0, n_ctrl)

    gd = analyze_ghosts_exact(t, d, s, lvl, dom_sign)
    go = analyze_ghosts_exact(t, d, s, lvl, -dom_sign)
    tmax = max(t) if t else 0.0
    ord_r = sorted(range(len(t)), key=lambda i: (tmax - t[i], s[i], d[i]))
    gtrev = analyze_ghosts_exact(
        [tmax - t[i] for i in ord_r],
        [d[i] for i in ord_r],
        [s[i] for i in ord_r],
        [lvl[i] for i in ord_r],
        dom_sign,
    )

    pk = np.rint(np.array(t) * fs).astype(int) if t else np.empty(0, int)
    curC, valC, L = gcc_curves(S, B4[r_ch], B4[c_ch], pk, fs, MAXLAG_4CH)
    curD, valD, _ = gcc_curves(S, B4[r_ch], B4[d_ch], pk, fs, MAXLAG_4CH)
    u_dom = gd["u"]
    src_clicks = gd["src_clicks"]

    env_nr = compute_env(B4[nr_ch], fs)
    hw = int(0.0010 * fs)

    dfu = dict(
        N=len(gd["g50"]), D=0, F=0, U=0,
        placebo_plus=0, zero_shift=0, D_top1=0, placebo_top1=0, eval_sym=0,
        mech_pre=0, mech_ipi=0, mech_ref=0,
    )
    for g in sorted(gd["g50"]):
        p = gd["primary_leader"].get(g)
        if p is None:
            dfu["U"] += 1
            continue
        # Non-ref envelope mechanism decomposition
        pre_rs, post_rs = [], []
        for ig in src_clicks[g]:
            for ip in src_clicks[p]:
                lag = t[ig] - t[ip]
                if LAG_MIN_S <= lag <= LAG_MAX_S and abs(u_dom[ig] - u_dom[ip]) <= U_TOL_GHOST_S:
                    iu = int(round(u_dom[ip] * fs))
                    ipre = int(round((u_dom[ip] - lag) * fs))
                    ipost = int(round((u_dom[ip] + lag) * fs))
                    if hw <= ipre and ipost + hw < len(env_nr):
                        e0 = float(np.max(env_nr[iu - hw:iu + hw + 1]))
                        pre_rs.append(float(np.max(env_nr[ipre - hw:ipre + hw + 1])) / max(e0, 1e-12))
                        post_rs.append(float(np.max(env_nr[ipost - hw:ipost + hw + 1])) / max(e0, 1e-12))
                    break
        if pre_rs:
            mpre, mpost = median(pre_rs), median(post_rs)
            if mpre >= 0.35 and mpre > mpost:
                dfu["mech_pre"] += 1
            elif mpost >= 0.35:
                dfu["mech_ipi"] += 1
            else:
                dfu["mech_ref"] += 1

        cat, pl, zh, d1, pl1, esym = classify_3d_sym(B4, oidx, t, gd, curC, valC, curD, valD, L, g, p, True, fs)
        dfu[cat] += 1
        dfu["placebo_plus"] += int(pl)
        dfu["zero_shift"] += int(zh)
        dfu["D_top1"] += int(d1)
        dfu["placebo_top1"] += int(pl1)
        dfu["eval_sym"] += int(esym)

    # Matched real overlapping non-ghost 2-whale control (both distinct-3D primary and all-pairs diagnostic)
    non_g = sorted(si for si in src_clicks if si not in gd["g50"])
    spans = {si: (t[src_clicks[si][0]], t[src_clicks[si][-1]], float(median(d[i] for i in src_clicks[si]))) for si in non_g}
    dcd_of = {}
    for si in non_g:
        pC = stacked_top1(curC, valC, src_clicks[si], L, fs=fs)
        pD = stacked_top1(curD, valD, src_clicks[si], L, fs=fs)
        if pC is not None and pD is not None and pC[2] >= Z_LDR_MIN and pD[2] >= Z_LDR_MIN:
            dcd_of[si] = pD[0] - pC[0]

    ctrl_diff = dict(tot=0, D=0, F=0, U=0, placebo_plus=0)
    ctrl_all = dict(tot=0, D=0, F=0, U=0, placebo_plus=0)
    for ia, sa in enumerate(non_g):
        t0a, t1a, da = spans[sa]
        for sb in non_g[ia + 1:]:
            t0b, t1b, db = spans[sb]
            if t0b > t1a + LAG_MAX_S or t1b < t0a - LAG_MAX_S or abs(da - db) < 0.0020:
                continue
            for ldr, trl in ((sa, sb), (sb, sa)):
                m_cnt = sum(
                    1 for ig in src_clicks[trl]
                    if any(
                        LAG_MIN_S <= t[ig] - t[ip] <= LAG_MAX_S and abs(u_dom[ig] - u_dom[ip]) > U_TOL_GHOST_S
                        for ip in src_clicks[ldr]
                    )
                )
                if m_cnt < 3:
                    continue
                cat, pl, _, _, _, _ = classify_3d_sym(B4, oidx, t, gd, curC, valC, curD, valD, L, trl, ldr, False, fs)
                ctrl_all["tot"] += 1
                ctrl_all[cat] += 1
                ctrl_all["placebo_plus"] += int(pl)
                if ldr in dcd_of and trl in dcd_of and abs(dcd_of[trl] - dcd_of[ldr]) > DCD_DIFF_S:
                    ctrl_diff["tot"] += 1
                    ctrl_diff[cat] += 1
                    ctrl_diff["placebo_plus"] += int(pl)

    return dict(
        n_clk=len(t), n_src=gd["n_sources"], actual_ref=ref, inf_ref=inf_ref, ref_match=(ref == inf_ref),
        N_plus=np_, N_minus=nm_, N_dom=n_dom, N_opp=n_opp, R_asym=r_asym, N_ctrl=n_ctrl, R_ctrl=r_ctrl,
        g50=len(gd["g50"]), opp_g50=len(go["g50"]), trev_g50=len(gtrev["g50"]), louder_50=gd["louder_50"],
        dfu=dfu, ctrl_diff=ctrl_diff, ctrl_all=ctrl_all,
    )


# ---- Part 2: Non-Circular Fixed Independent Cross-Pair Catalog ----

def build_independent_catalog(S, B4, cat_pidx, eval_pidx, eval_ref, fs=FS):
    """Build FIXED event catalog from orthogonal pair cat_pidx ONLY (never running any variant on eval_pidx)."""
    Bc = [B4[cat_pidx[0]], B4[cat_pidx[1]]]
    Det = [S.detect(b, fs) for b in Bc]
    cref = int(Det[1][2] > Det[0][2])
    pk, amp, _ = Det[cref]
    t = pk / fs
    z = [np.unique(d[0][S.buzz(d[0] / fs)] // (2 * fs)) for d in Det]
    ok = ~np.isin(pk // (2 * fs), np.concatenate(z))
    pk, amp, t = pk[ok], amp[ok], t[ok]
    if len(t) < 20:
        return []
    cand = S.delays(Bc[cref], Bc[1 - cref], pk, fs)
    tr = S.merge_pulses(t, amp, S.rescue(t, amp, S.label(t, cand), Det[1 - cref][0] / fs, cand))
    # Clean catalog pair on its OWN channels so echoes/ghosts on cat_pidx do not enter the reference catalog
    tr = drop_echoes_pooled_noamp(t, dedup_u_earlier(t, tr, S.MINTR), S.MINTR, S.ECHO)

    r_cat = cat_pidx[cref]
    e0, e1 = eval_pidx
    events = []
    for q, _ in tr:
        if len(q) < 8:
            continue
        ts = t[q]
        pkq = np.rint(ts * fs).astype(int)
        c0 = S.delays(B4[r_cat], B4[e0], pkq, fs)
        c1 = S.delays(B4[r_cat], B4[e1], pkq, fs)
        m0 = cluster_mode([[x[0] for x in c[:4] if x[1] >= 0.12] for c in c0])
        m1 = cluster_mode([[x[0] for x in c[:4] if x[1] >= 0.12] for c in c1])
        if m0 is None or m1 is None:
            continue
        cohs = [pair_coh(B4[e0], B4[e1], float(ti) + m0, float(ti) + m1, fs) for ti in sample_idxs(list(ts), 16)]
        if not cohs or median(cohs) < COH_MIN:
            continue
        d_eval_signed = m1 - m0
        t_eval_ref = ts + (m0 if eval_ref == 0 else m1)
        events.append(dict(t_ref=t_eval_ref, d_signed=d_eval_signed, t0=float(t_eval_ref[0]), t1=float(t_eval_ref[-1])))
    return events


def eval_variant_on_catalog(events, t_arr, tracks, ref, mintr):
    big = [(t_arr[q], float(np.median(-d if ref else d)), len(q)) for q, d in tracks if len(q) >= mintr]
    n_ev = len(events)
    if n_ev == 0:
        return dict(n_ev=0, matched=0, excess=0, dual_tot=0, dual_both=0)

    pairs = []
    for ei, ev in enumerate(events):
        req = max(4, math.ceil(0.50 * len(ev["t_ref"])))
        for ti, (tq, dq, _) in enumerate(big):
            if abs(dq - ev["d_signed"]) > 0.0012:
                continue
            hits = sum(1 for x in ev["t_ref"] if np.any(np.abs(tq - x) <= 0.0020))
            if hits >= req:
                pairs.append((hits, ei, ti))
    pairs.sort(key=lambda z: (-z[0], z[1], z[2]))
    used_ev, used_tr = set(), set()
    for _, ei, ti in pairs:
        if ei not in used_ev and ti not in used_tr:
            used_ev.add(ei)
            used_tr.add(ti)

    excess = 0
    for ti, (tq, _, _) in enumerate(big):
        if ti in used_tr:
            continue
        for ev in events:
            if np.sum((tq >= ev["t0"] - 0.02) & (tq <= ev["t1"] + 0.06)) >= 5:
                excess += 1
                break

    dual_tot = dual_both = 0
    for i in range(n_ev):
        for j in range(i + 1, n_ev):
            if events[j]["t0"] <= events[i]["t1"] and events[j]["t1"] >= events[i]["t0"]:
                if abs(events[i]["d_signed"] - events[j]["d_signed"]) >= 0.0020:
                    dual_tot += 1
                    if i in used_ev and j in used_ev:
                        dual_both += 1

    return dict(n_ev=n_ev, matched=len(used_ev), excess=excess, dual_tot=dual_tot, dual_both=dual_both)


# ---- Part 3: Controlled 1-to-1 Synthetic Benchmark + 4-Ch Adversarial S2b_u_collide_4ch ----

def extract_templates_4ch(S, X4, B4, fs=FS):
    Det = [S.detect(B4[c], fs) for c in (0, 1)]
    ref = int(Det[1][2] > Det[0][2])
    pk, amp, _ = Det[ref]
    t = pk / fs
    z = [np.unique(d[0][S.buzz(d[0] / fs)] // (2 * fs)) for d in Det]
    ok = ~np.isin(pk // (2 * fs), np.concatenate(z))
    pk, amp, t = pk[ok], amp[ok], t[ok]
    if len(t) < 20:
        return [], ref
    cand = S.delays(B4[ref], B4[1 - ref], pk, fs)
    tr = S.drop_echoes(t, amp, S.merge_pulses(t, amp, S.rescue(t, amp, S.label(t, cand), Det[1 - ref][0] / fs, cand)))
    pre, post = int(0.0005 * fs), int(0.0015 * fs)
    win = np.hanning(pre + post)
    n = len(X4[0])
    cands = []
    for q, d in tr:
        if len(q) >= S.MINTR:
            for qi, di in zip(q, d):
                cands.append((float(amp[qi]), float(t[qi]), float(di)))
    cands.sort(reverse=True)
    tpls = []
    for _, ti, di in cands[:50]:
        pr = int(round(ti * fs))
        pnr = int(round((ti + di) * fs))
        if pre <= pr < n - post and pre <= pnr < n - post:
            wr = X4[ref][pr - pre:pr + post].copy() * win
            wnr = X4[1 - ref][pnr - pre:pnr + post].copy() * win
            if np.max(np.abs(wr)) > 0 and np.max(np.abs(wnr)) > 0:
                tpls.append((wr, wnr))
        if len(tpls) >= 6:
            break
    return tpls, ref


def add_pulse(buf: np.ndarray, t_s: float, tpl: np.ndarray, pre: int, scale: float, fs: int = FS):
    p0 = int(round(t_s * fs)) - pre
    p1 = p0 + len(tpl)
    if 0 <= p0 and p1 <= len(buf):
        buf[p0:p1] += scale * tpl


def score_planted_1to1(t_arr, tracks, planted, mintr, tol_t=0.0020, tol_d=0.0012):
    big = [(t_arr[q], d, len(q)) for q, d in tracks if len(q) >= mintr]
    cands = []
    for wi, w in enumerate(planted):
        ts0 = np.asarray(w["t_p0"])
        ipi = float(w["ipi"])
        d_true = float(w["d_true"])
        t0, t1 = float(ts0[0]) - 0.02, float(ts0[-1]) + 0.03
        for ti, (tq, dq, _) in enumerate(big):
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
    rec_clk = intact = 0
    for hits, wi, ti in cands:
        if wi not in used_w and ti not in used_t:
            used_w.add(wi)
            used_t.add(ti)
            rec_clk += hits
            if hits >= math.ceil(0.80 * len(planted[wi]["t_p0"])):
                intact += 1
    tot_clk = sum(len(w["t_p0"]) for w in planted)

    excess_tr = excess_clk = 0
    for ti, (tq, _, _) in enumerate(big):
        if ti in used_t:
            continue
        for w in planted:
            ts0 = np.asarray(w["t_p0"])
            ipi = float(w["ipi"])
            t0, t1 = float(ts0[0]) - 0.02, float(ts0[-1]) + 0.04
            in_w = (tq >= t0) & (tq <= t1)
            nw = int(in_w.sum())
            if nw < 3:
                continue
            hits = sum(
                1 for x in tq[in_w]
                if np.any(np.abs(ts0 - x) <= 0.0025) or (ipi > 0 and np.any(np.abs((ts0 + ipi) - x) <= 0.0025))
            )
            if hits >= max(3, math.ceil(0.50 * nw)):
                excess_tr += 1
                excess_clk += nw
                break
    return dict(tot=tot_clk, rec=rec_clk, intact=intact, n_w=len(planted), excess=excess_tr, eclk=excess_clk)


def run_adversarial_4ch_s2b(S, X4, t0_bg, d0_bg, tpls, ref, gid_seed: int, fs=FS):
    """Plant two genuinely distinct 4-channel whales (W1, W2) colliding on u_nr of pair 1-2 with
    distinct 3D delays on C, D (|Delta d_CD| >= 8 ms), alternating louder-leader (1.5x, +-0.65 ms lag drift)
    and louder-trailer (1.25x), avoiding pre-existing background d12 by > 3 ms.
    Tests false-D rate of Part 1's classify_3d_sym witness (pre-registered bar: <= 5%)."""
    if len(tpls) < 2:
        return dict(planted_pairs=0, w2_flagged_g50=0, w2_D=0, w2_F=0, w2_U=0)
    t0_a, d0_a = np.asarray(t0_bg, float), np.asarray(d0_bg, float)
    rng = np.random.default_rng(gid_seed + 9091)
    r_ch, nr_ch = (0, 1) if ref == 0 else (1, 0)
    Y4 = [x.copy() for x in X4]
    pre = int(0.0005 * fs)
    dur = len(X4[0]) / fs
    w2_truth = []
    for wi, st0 in enumerate(np.arange(2.0, dur - 3.0, 4.5)):
        i1 = int(rng.integers(len(tpls)))
        i2 = (i1 + 1 + int(rng.integers(len(tpls) - 1))) % len(tpls)
        wr1, wnr1 = tpls[i1]
        wr2, wnr2 = tpls[i2]
        sc = float(rng.uniform(1.1, 1.5))
        pace = float(rng.uniform(0.065, 0.105))
        ts1 = st0 + np.concatenate([[0.0], np.cumsum(pace * (1.0 + 0.04 * rng.standard_normal(11)))])
        lag = float(rng.uniform(0.006, 0.018))
        if wi % 2 == 0:
            ts2 = ts1 + lag + np.linspace(-0.00065, 0.00065, len(ts1))
            g1, g2 = 1.5, 1.0
        else:
            ts2 = ts1 + lag + rng.uniform(-0.0003, 0.0003, size=len(ts1))
            g1, g2 = 1.0, 1.25
        bg_d = d0_a[(t0_a >= st0 - 2.0) & (t0_a <= st0 + 3.0)]
        d12_1 = None
        for _ in range(30):
            cand_d = float(rng.uniform(-0.025, 0.025))
            cand_d2 = cand_d - lag
            s_c1 = -cand_d if ref else cand_d
            s_c2 = -cand_d2 if ref else cand_d2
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
            add_pulse(Y4[r_ch], ti, wr1, pre, sc * g1, fs)
            add_pulse(Y4[nr_ch], ti + d12_1, wnr1, pre, sc * g1, fs)
            add_pulse(Y4[2], ti + dC_1, wr1, pre, sc * g1, fs)
            add_pulse(Y4[3], ti + dD_1, wnr1, pre, sc * g1, fs)
        for ti in ts2:
            add_pulse(Y4[r_ch], ti, wr2, pre, sc * g2, fs)
            add_pulse(Y4[nr_ch], ti + d12_2, wnr2, pre, sc * g2, fs)
            add_pulse(Y4[2], ti + dC_2, wr2, pre, sc * g2, fs)
            add_pulse(Y4[3], ti + dD_2, wnr2, pre, sc * g2, fs)
        w2_truth.append(dict(ts2=ts2, d12_2=(-d12_2 if ref else d12_2)))

    B4_y = [S.band(x, fs) for x in Y4]
    Ry = S.separate(Y4[0], Y4[1], fs, r=ref)
    t, d, s, lvl = tracks_to_table(Ry["t"], Ry["amp"], Ry["tracks"], ref, S.MINTR)
    res = dict(planted_pairs=len(w2_truth), w2_flagged_g50=0, w2_D=0, w2_F=0, w2_U=0)
    if len(t) < 20:
        return res
    gd = analyze_ghosts_exact(t, d, s, lvl, +1 if ref == 0 else -1)
    pk = np.rint(np.array(t) * fs).astype(int)
    curC, valC, L = gcc_curves(S, B4_y[r_ch], B4_y[2], pk, fs, MAXLAG_4CH)
    curD, valD, _ = gcc_curves(S, B4_y[r_ch], B4_y[3], pk, fs, MAXLAG_4CH)
    for w2 in w2_truth:
        best_si, best_h = None, 0
        for si, idxs in gd["src_clicks"].items():
            if abs(float(median(d[i] for i in idxs)) - w2["d12_2"]) > 0.0015:
                continue
            h = sum(1 for x in w2["ts2"] if np.any(np.abs(np.array([t[i] for i in idxs]) - x) <= 0.0020))
            if h > best_h:
                best_h, best_si = h, si
        if best_si is None or best_h < 5 or best_si not in gd["g50"]:
            continue
        res["w2_flagged_g50"] += 1
        ps = gd["primary_leader"].get(best_si)
        if ps is None:
            res["w2_U"] += 1
            continue
        cat, _, _, _, _, _ = classify_3d_sym(B4_y, (2, 3), t, gd, curC, valC, curD, valD, L, best_si, ps, True, fs)
        res[f"w2_{cat}"] += 1
    return res


def run_synthetic_group(S, X4, tpls, ref, gid_seed: int, fs=FS):
    if not tpls:
        return {}
    r_ch, nr_ch = (0, 1) if ref == 0 else (1, 0)
    pre = int(0.0005 * fs)
    dur = len(X4[0]) / fs
    starts = np.arange(2.0, dur - 3.0, 4.5)
    out = {}
    for scen, sseed in SCEN_SEEDS.items():
        rng = np.random.default_rng(gid_seed * 1000 + sseed)
        Yr, Ynr = X4[r_ch].copy(), X4[nr_ch].copy()
        planted = []
        for s0 in starts:
            wr, wnr = tpls[rng.integers(len(tpls))]
            sc = float(rng.uniform(0.7, 1.3))
            pace = float(rng.uniform(0.060, 0.110))
            ts1 = s0 + np.concatenate([[0.0], np.cumsum(pace * (1.0 + 0.04 * rng.standard_normal(11)))])
            d1 = float(rng.uniform(-0.025, 0.025))
            if scen == "S0_bg_only":
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=0.0))
            elif scen == "S1a_p1_louder":
                ipi = float(rng.uniform(0.0045, 0.0090))
                for ti in ts1:
                    add_pulse(Yr, ti, wr, pre, sc, fs); add_pulse(Ynr, ti + d1, wnr, pre, sc, fs)
                    add_pulse(Yr, ti + ipi, wr, pre, sc * 1.3, fs); add_pulse(Ynr, ti + ipi + d1, wnr, pre, sc * 1.3, fs)
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=ipi))
            elif scen == "S1b_p0_louder":
                ipi = float(rng.uniform(0.0045, 0.0090))
                for ti in ts1:
                    add_pulse(Yr, ti, wr, pre, sc * 1.3, fs); add_pulse(Ynr, ti + d1, wnr, pre, sc * 1.3, fs)
                    add_pulse(Yr, ti + ipi, wr, pre, sc * 0.85, fs); add_pulse(Ynr, ti + ipi + d1, wnr, pre, sc * 0.85, fs)
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=ipi))
            elif scen == "S1c_ref_echo":
                lag = float(rng.uniform(0.006, 0.025))
                er = float(rng.uniform(0.7, 1.3))
                for ti in ts1:
                    add_pulse(Yr, ti, wr, pre, sc, fs); add_pulse(Ynr, ti + d1, wnr, pre, sc, fs)
                    add_pulse(Yr, ti + lag, wr, pre, sc * er, fs)
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=lag))
            elif scen == "S1d_2ch_echo":
                lag = float(rng.uniform(0.010, 0.030))
                d_e = d1 + (0.006 if d1 < 0 else -0.006)
                er = float(rng.uniform(0.7, 1.2))
                for ti in ts1:
                    add_pulse(Yr, ti, wr, pre, sc, fs); add_pulse(Ynr, ti + d1, wnr, pre, sc, fs)
                    add_pulse(Yr, ti + lag, -wr, pre, sc * er, fs); add_pulse(Ynr, ti + lag + d_e, -wnr, pre, sc * er, fs)
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=lag))
            elif scen == "S2_close_2w":
                d2 = d1 + (0.012 if d1 < 0 else -0.012)
                ts2 = ts1 + rng.uniform(0.0040, 0.0105, size=12)
                wr2, wnr2 = tpls[rng.integers(len(tpls))]
                for ti in ts1: add_pulse(Yr, ti, wr, pre, sc, fs); add_pulse(Ynr, ti + d1, wnr, pre, sc, fs)
                for ti in ts2: add_pulse(Yr, ti, wr2, pre, sc * 0.9, fs); add_pulse(Ynr, ti + d2, wnr2, pre, sc * 0.9, fs)
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=0.0))
                planted.append(dict(t_p0=ts2, d_true=d2, ipi=0.0))
            elif scen == "S2b_u_collide_2w":
                lag0 = float(rng.uniform(0.006, 0.016))
                d2 = d1 - lag0
                pace2 = pace * float(rng.choice([0.87, 1.13]))
                ts2 = (s0 + lag0) + np.concatenate([[0.0], np.cumsum(pace2 * (1.0 + 0.04 * rng.standard_normal(11)))])
                wr2, wnr2 = tpls[rng.integers(len(tpls))]
                for ti in ts1: add_pulse(Yr, ti, wr, pre, sc, fs); add_pulse(Ynr, ti + d1, wnr, pre, sc, fs)
                for ti in ts2: add_pulse(Yr, ti, wr2, pre, sc * 0.95, fs); add_pulse(Ynr, ti + d2, wnr2, pre, sc * 0.95, fs)
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=0.0))
                planted.append(dict(t_p0=ts2, d_true=d2, ipi=0.0))
            elif scen == "S3_mixed_2w":
                d2 = d1 + (0.015 if d1 < 0 else -0.015)
                ipi1 = float(rng.uniform(0.0045, 0.0080))
                ipi2 = float(rng.uniform(0.0050, 0.0085))
                ts2 = ts1 + rng.uniform(0.013, 0.024, size=12)
                wr2, wnr2 = tpls[rng.integers(len(tpls))]
                for ti in ts1:
                    add_pulse(Yr, ti, wr, pre, sc, fs); add_pulse(Ynr, ti + d1, wnr, pre, sc, fs)
                    add_pulse(Yr, ti + ipi1, wr, pre, sc * 1.3, fs); add_pulse(Ynr, ti + ipi1 + d1, wnr, pre, sc * 1.3, fs)
                for ti in ts2:
                    add_pulse(Yr, ti, wr2, pre, sc * 1.2, fs); add_pulse(Ynr, ti + d2, wnr2, pre, sc * 1.2, fs)
                    add_pulse(Yr, ti + ipi2, wr2, pre, sc * 0.8, fs); add_pulse(Ynr, ti + ipi2 + d2, wnr2, pre, sc * 0.8, fs)
                planted.append(dict(t_p0=ts1, d_true=d1, ipi=ipi1))
                planted.append(dict(t_p0=ts2, d_true=d2, ipi=ipi2))
        xa, xb = (Yr, Ynr) if ref == 0 else (Ynr, Yr)
        B_p = [S.band(xa, fs), S.band(xb, fs)]
        _, _, vmap = run_all_variants_pair(S, B_p, fs, fixed_ref=ref)
        out[scen] = {v: score_planted_1to1(vmap[v][0], vmap[v][2], planted, S.MINTR) for v in VARIANTS}
    return out


# ---- Parallel Group Worker & Stratified Aggregation ----

def process_one_group(task):
    audio_dir_s, repo_root_s, g, sha_map = task
    audio_dir = Path(audio_dir_s)
    repo_root = Path(repo_root_s)
    sys.path.insert(0, str(repo_root / "experiments/watkins-masters"))
    import separate as S

    gid, date, tape, stems = g["gid"], g["date"], g["tape"], g["stems"]
    X4 = load_4ch_verified(audio_dir, stems, sha_map)
    B4 = [S.band(x, FS) for x in X4]
    dur_min = len(X4[0]) / FS / 60.0

    pairs_out = []
    t0_12, d0_12 = [], []
    for pname, pidx, oidx in (("12", (0, 1), (2, 3)), ("34", (2, 3), (0, 1))):
        Xp = [X4[pidx[0]], X4[pidx[1]]]
        Bp = [B4[pidx[0]], B4[pidx[1]]]
        ref, _n_det, vmap = run_all_variants_pair(S, Bp, FS)
        trusted, real_g, ch_g = compute_trust_gate(S, Xp, vmap["V0_base"], FS)
        t0, amp0, tr0 = vmap["V0_base"]
        t, d, s, lvl = tracks_to_table(t0, amp0, tr0, ref, S.MINTR)
        if pname == "12":
            t0_12, d0_12 = t, d
        p1 = audit_part1_pair(S, B4, pidx, oidx, ref, t, d, s, lvl, FS) if len(t) >= 20 else None
        cat_events = build_independent_catalog(S, B4, oidx, pidx, ref, FS)
        p2 = {v: eval_variant_on_catalog(cat_events, vmap[v][0], vmap[v][2], ref, S.MINTR) for v in VARIANTS} if cat_events else None
        v_diag = {}
        dom_sign = +1 if ref == 0 else -1
        for v in VARIANTS:
            tv, dv, sv, lv = tracks_to_table(vmap[v][0], vmap[v][1], vmap[v][2], ref, S.MINTR)
            if len(tv) >= 10:
                gdv = analyze_ghosts_exact(tv, dv, sv, lv, dom_sign)
                v_diag[v] = dict(n_src=gdv["n_sources"], g50=len(gdv["g50"]))
            else:
                v_diag[v] = dict(n_src=0, g50=0)
        pairs_out.append(dict(
            gid=gid, pair=pname, date=date, tape=tape, dur_min=round(dur_min, 3),
            trusted=trusted, given=round(real_g, 4), shifted=round(ch_g, 4),
            part1=p1, part2=p2, n_cat_ev=len(cat_events), v_diag=v_diag,
        ))

    adv4 = syn = None
    if pairs_out[0]["trusted"]:
        tpls, ref12 = extract_templates_4ch(S, X4, B4, FS)
        if tpls:
            gid_seed = int(hashlib.sha256(gid.encode()).hexdigest()[:8], 16) % 100000
            adv4 = run_adversarial_4ch_s2b(S, X4, t0_12, d0_12, tpls, ref12, gid_seed, FS)
            syn = run_synthetic_group(S, X4, tpls, ref12, gid_seed, FS)

    return dict(gid=gid, date=date, tape=tape, dur_min=round(dur_min, 3), pairs=pairs_out, adv4=adv4, syn=syn)


def summarize_stratum(label: str, group_results: list[dict], require_trusted: bool = True,
                      exclude_dates: set[str] | None = None, evaluate_verdict: bool = False):
    exclude_dates = exclude_dates or set()
    rows = []
    for gr in group_results:
        if gr["date"] in exclude_dates:
            continue
        for pr in gr["pairs"]:
            if require_trusted and not pr["trusted"]:
                continue
            rows.append(pr)

    by_date = defaultdict(list)
    for r in rows:
        by_date[r["date"]].append(r)
    dates = sorted(by_date)
    p1_rows = [r for r in rows if r["part1"] is not None]

    print(f"\n==================== {label} ({len(rows)} pairs across {len(dates)} dates) ====================")
    if not p1_rows:
        print("  INCONCLUSIVE: 0 eligible pairs.")
        return None

    ref_ok = sum(1 for r in p1_rows if r["part1"]["ref_match"])
    ref_ge10_rows = [r for r in p1_rows if r["part1"]["N_dom"] >= 10]
    ref_ge10_ok = sum(1 for r in ref_ge10_rows if r["part1"]["ref_match"])
    tot_src = sum(r["part1"]["n_src"] for r in p1_rows)
    tot_g50 = sum(r["part1"]["g50"] for r in p1_rows)
    tot_opp = sum(r["part1"]["opp_g50"] for r in p1_rows)
    tot_trev = sum(r["part1"]["trev_g50"] for r in p1_rows)
    tot_loud = sum(r["part1"]["louder_50"] for r in p1_rows)
    tot_ndom = sum(r["part1"]["N_dom"] for r in p1_rows)
    tot_nopp = sum(r["part1"]["N_opp"] for r in p1_rows)
    tot_nctrl = sum(r["part1"]["N_ctrl"] for r in p1_rows)
    D = sum(r["part1"]["dfu"]["D"] for r in p1_rows)
    F = sum(r["part1"]["dfu"]["F"] for r in p1_rows)
    U = sum(r["part1"]["dfu"]["U"] for r in p1_rows)
    pl = sum(r["part1"]["dfu"]["placebo_plus"] for r in p1_rows)
    z0 = sum(r["part1"]["dfu"]["zero_shift"] for r in p1_rows)
    D1 = sum(r["part1"]["dfu"]["D_top1"] for r in p1_rows)
    pl1 = sum(r["part1"]["dfu"]["placebo_top1"] for r in p1_rows)
    esym = sum(r["part1"]["dfu"]["eval_sym"] for r in p1_rows)
    m_pre = sum(r["part1"]["dfu"]["mech_pre"] for r in p1_rows)
    m_ipi = sum(r["part1"]["dfu"]["mech_ipi"] for r in p1_rows)
    m_ref = sum(r["part1"]["dfu"]["mech_ref"] for r in p1_rows)
    cd_tot = sum(r["part1"]["ctrl_diff"]["tot"] for r in p1_rows)
    cd_D = sum(r["part1"]["ctrl_diff"]["D"] for r in p1_rows)
    cd_F = sum(r["part1"]["ctrl_diff"]["F"] for r in p1_rows)
    ca_tot = sum(r["part1"]["ctrl_all"]["tot"] for r in p1_rows)
    ca_D = sum(r["part1"]["ctrl_all"]["D"] for r in p1_rows)
    ca_F = sum(r["part1"]["ctrl_all"]["F"] for r in p1_rows)

    print(f"  [Part 1 Pooled] ref_match={ref_ok}/{len(p1_rows)} (N_dom>=10: {ref_ge10_ok}/{len(ref_ge10_rows)}) | "
          f"N_dom={tot_ndom} vs N_opp={tot_nopp} ({tot_ndom/max(1,tot_nopp):.1f}x) "
          f"vs rot_ctrl={tot_nctrl:.1f} ({tot_ndom/max(1.0,tot_nctrl):.1f}x)")
    print(f"    g50={tot_g50}/{tot_src} ({100*tot_g50/max(1,tot_src):.1f}%) vs opp={tot_opp}, trev={tot_trev}, louder={tot_loud} ({100*tot_loud/max(1,tot_g50):.1f}%)")
    print(f"    D/F/U (N={tot_g50}, sym_eval={esym}): D={D} ({100*D/max(1,tot_g50):.1f}% of N; {100*D/max(1,esym):.1f}% of sym_eval), "
          f"F={F} ({100*F/max(1,tot_g50):.1f}%), U={U} ({100*U/max(1,tot_g50):.1f}%)")
    print(f"    Bounded FDP: {100*F/max(1,tot_g50):.1f}% .. {100*(F+U)/max(1,tot_g50):.1f}% | Placebo(+lag)={pl} ({100*pl/max(1,tot_g50):.1f}%), "
          f"Zero(0)={z0} ({100*z0/max(1,tot_g50):.1f}%) | Top-1: D1={D1}, pl1={pl1}")
    print(f"    Non-ref mech (n={m_pre+m_ipi+m_ref}): pre(ScenII)={m_pre}, post_p1(IPI)={m_ipi}, ref_only_multipath={m_ref}")
    print(f"    Real distinct-3D 2-whale control: tot={cd_tot}, false_D={cd_D} ({100*cd_D/max(1,cd_tot):.1f}%), F={cd_F} ({100*cd_F/max(1,cd_tot):.1f}%) "
          f"[all non-g50 pairs: tot={ca_tot}, D={ca_D}, F={ca_F}]")

    # Date-equal-weighted Part 1 + LODO
    d_rows = []
    print("  [Part 1 By Date]")
    for dt in dates:
        ds = [r for r in by_date[dt] if r["part1"] is not None]
        if not ds:
            continue
        ns = sum(r["part1"]["n_src"] for r in ds)
        ng = sum(r["part1"]["g50"] for r in ds)
        nD = sum(r["part1"]["dfu"]["D"] for r in ds)
        nF = sum(r["part1"]["dfu"]["F"] for r in ds)
        nU = sum(r["part1"]["dfu"]["U"] for r in ds)
        npl = sum(r["part1"]["dfu"]["placebo_plus"] for r in ds)
        nd = sum(r["part1"]["N_dom"] for r in ds)
        no = sum(r["part1"]["N_opp"] for r in ds)
        nc = sum(r["part1"]["N_ctrl"] for r in ds)
        rm = sum(1 for r in ds if r["part1"]["ref_match"])
        print(f"    {dt:11s} ({len(ds):2d}p, ref={rm}/{len(ds)}): src={ns:4d} g50={ng:3d}({100*ng/max(1,ns):4.1f}%) "
              f"asym={nd/max(1,no):5.1f}x ctrl={nd/max(1.0,nc):4.1f}x D/F/U={nD:3d}/{nF:2d}/{nU:2d} ({100*nD/max(1,ng):4.1f}% D, pl+={npl})")
        d_rows.append(dict(date=dt, ns=ns, ng=ng, nD=nD, nF=nF, nU=nU, npl=npl, nd=nd, no=no, nc=nc))

    g_dates = [x for x in d_rows if x["ng"] > 0]
    deq_D = sum(100.0 * x["nD"] / x["ng"] for x in g_dates) / len(g_dates) if g_dates else None
    deq_adv = sum(100.0 * (x["nD"] - x["npl"]) / x["ng"] for x in g_dates) / len(g_dates) if g_dates else None
    deq_F = sum(100.0 * x["nF"] / x["ng"] for x in g_dates) / len(g_dates) if g_dates else None
    if g_dates:
        print(f"  [Date-equal-weighted Part 1 ({len(g_dates)} dates with g50>0)] mean D/N={deq_D:.1f}%, "
              f"mean (D-pl+)/N={deq_adv:.1f} pp, mean F/N={deq_F:.1f}%")
        if len(g_dates) >= 2:
            lodo_adv = []
            for drop_i in range(len(g_dates)):
                rem = [x for idx, x in enumerate(g_dates) if idx != drop_i]
                lodo_adv.append((g_dates[drop_i]["date"], sum(100.0 * (x["nD"] - x["npl"]) / x["ng"] for x in rem) / len(rem)))
            lo_d = min(lodo_adv, key=lambda z: z[1])
            hi_d = max(lodo_adv, key=lambda z: z[1])
            print(f"    LODO (D-pl+)/N range: {lo_d[1]:.1f} pp (dropping {lo_d[0]}) .. {hi_d[1]:.1f} pp (dropping {hi_d[0]})")

    # Part 2: Fixed Independent Cross-Pair Catalog
    cat_agg = defaultdict(lambda: defaultdict(int))
    cat_by_date = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    vdiag_agg = defaultdict(lambda: defaultdict(int))
    for r in rows:
        for v in VARIANTS:
            vdiag_agg[v]["n_src"] += r["v_diag"][v]["n_src"]
            vdiag_agg[v]["g50"] += r["v_diag"][v]["g50"]
        if r["part2"] is None:
            continue
        for v in VARIANTS:
            for k, val in r["part2"][v].items():
                cat_agg[v][k] += val
                cat_by_date[r["date"]][v][k] += val

    print("  [Part 2: Fixed Independent Cross-Pair Catalog]")
    cat_dates = sorted(dt for dt in cat_by_date if cat_by_date[dt]["V0_base"]["n_ev"] > 0)
    deq_cat = {}
    if cat_agg["V0_base"]["n_ev"] == 0:
        print("    INCONCLUSIVE: 0 catalog events.")
    else:
        for v in VARIANTS:
            m = cat_agg[v]
            cov = 100.0 * m["matched"] / m["n_ev"]
            ex100 = 100.0 * m["excess"] / m["n_ev"]
            dual = 100.0 * m["dual_both"] / max(1, m["dual_tot"])
            d_cov = sum(100.0 * cat_by_date[dt][v]["matched"] / cat_by_date[dt][v]["n_ev"] for dt in cat_dates) / len(cat_dates)
            d_ex = sum(100.0 * cat_by_date[dt][v]["excess"] / cat_by_date[dt][v]["n_ev"] for dt in cat_dates) / len(cat_dates)
            deq_cat[v] = dict(cov=d_cov, ex100=d_ex, pooled_cov=cov, pooled_ex100=ex100)
            vd = vdiag_agg[v]
            print(f"    {v:16s}: cov={m['matched']:3d}/{m['n_ev']:3d} ({cov:5.1f}%, deq={d_cov:5.1f}%) | "
                  f"excess/100={ex100:5.1f} ({m['excess']:3d}, deq={d_ex:5.1f}) | "
                  f"dual_2src={m['dual_both']:3d}/{m['dual_tot']:3d} ({dual:5.1f}%) | g50_resid={vd['g50']:3d}/{vd['n_src']:4d}")
        print("  [Part 2 By Date: V0_base vs V3_uwave_echo vs V4_refract12]")
        for dt in cat_dates:
            m0 = cat_by_date[dt]["V0_base"]
            m3 = cat_by_date[dt][CONFIRMATORY_VARIANT]
            m4 = cat_by_date[dt]["V4_refract12"]
            ne = m0["n_ev"]
            print(f"    {dt:11s} (n_ev={ne:3d}): V0 cov={100*m0['matched']/ne:5.1f}% ex/100={100*m0['excess']/ne:5.1f} | "
                  f"V3 cov={100*m3['matched']/ne:5.1f}% ex/100={100*m3['excess']/ne:5.1f} | "
                  f"V4 cov={100*m4['matched']/ne:5.1f}% ex/100={100*m4['excess']/ne:5.1f}")
        if len(cat_dates) >= 2:
            lodo_p2 = []
            for drop_dt in cat_dates:
                rem = [dt for dt in cat_dates if dt != drop_dt]
                c0 = sum(100.0 * cat_by_date[dt]["V0_base"]["matched"] / cat_by_date[dt]["V0_base"]["n_ev"] for dt in rem) / len(rem)
                c3 = sum(100.0 * cat_by_date[dt][CONFIRMATORY_VARIANT]["matched"] / cat_by_date[dt][CONFIRMATORY_VARIANT]["n_ev"] for dt in rem) / len(rem)
                e0 = sum(100.0 * cat_by_date[dt]["V0_base"]["excess"] / cat_by_date[dt]["V0_base"]["n_ev"] for dt in rem) / len(rem)
                e3 = sum(100.0 * cat_by_date[dt][CONFIRMATORY_VARIANT]["excess"] / cat_by_date[dt][CONFIRMATORY_VARIANT]["n_ev"] for dt in rem) / len(rem)
                lodo_p2.append((drop_dt, c0 - c3, 100.0 * (e0 - e3) / max(1e-9, e0)))
            worst_cd = max(lodo_p2, key=lambda z: z[1])
            worst_er = min(lodo_p2, key=lambda z: z[2])
            print(f"    LODO V3: max cov_drop={worst_cd[1]:.1f} pp (dropping {worst_cd[0]}), min ex_red={worst_er[2]:.1f}% (dropping {worst_er[0]})")

    # Part 3 + Adversarial 4-ch S2b
    adv4_agg = defaultdict(int)
    syn_agg = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    for gr in group_results:
        if gr["date"] in exclude_dates:
            continue
        if gr["adv4"]:
            for k, val in gr["adv4"].items():
                adv4_agg[k] += val
        if gr["syn"]:
            for scen, vd in gr["syn"].items():
                for v, m in vd.items():
                    for k, val in m.items():
                        syn_agg[scen][v][k] += val

    if adv4_agg:
        fg = adv4_agg["w2_flagged_g50"]
        print(f"  [4-ch Adversarial S2b_u_collide_4ch] planted={adv4_agg['planted_pairs']}, W2_flagged_g50={fg}, "
              f"W2_D(false_dup)={adv4_agg['w2_D']}/{max(1,fg)} ({100*adv4_agg['w2_D']/max(1,fg):.1f}%), "
              f"W2_F(true_2nd_whale)={adv4_agg['w2_F']}/{max(1,fg)} ({100*adv4_agg['w2_F']/max(1,fg):.1f}%), W2_U={adv4_agg['w2_U']}")

    if syn_agg:
        print("  [Part 3: Controlled 1-to-1 Synthetic Suite]")
        for scen in SCEN_SEEDS:
            if scen not in syn_agg:
                continue
            print(f"    -- {scen} --")
            for v in VARIANTS:
                m = syn_agg[scen][v]
                rec = 100.0 * m["rec"] / max(1, m["tot"])
                intp = 100.0 * m["intact"] / max(1, m["n_w"])
                print(f"      {v:16s}: recall={m['rec']:4d}/{m['tot']:4d} ({rec:5.1f}%), "
                      f"intact={m['intact']:3d}/{m['n_w']:3d} ({intp:5.1f}%), excess={m['excess']:3d} ({m['eclk']:4d} clk)")

    # Explicit Pre-Registered Verdict on Primary Stratum
    if evaluate_verdict:
        print("\n  [PRE-REGISTERED VERDICT CHECK]")
        # Claim 1: Physical 4-channel validation of T-2952
        if tot_g50 == 0 or not g_dates or not ref_ge10_rows or adv4_agg.get("w2_flagged_g50", 0) == 0:
            c1 = "INCONCLUSIVE (zero denominator in Part 1 or S2b_4ch)"
        else:
            c1_ref = (ref_ge10_ok / len(ref_ge10_rows) >= 0.90)
            c1_asym = (tot_ndom / max(1, tot_nopp) >= 5.0) and (tot_ndom / max(1.0, tot_nctrl) >= 3.0)
            c1_adv = (deq_adv is not None and deq_adv >= 35.0) and (100.0 * (D - pl) / tot_g50 >= 35.0)
            c1_pl = (100.0 * pl / tot_g50 <= 5.0)
            c1_s2b = (100.0 * adv4_agg["w2_D"] / adv4_agg["w2_flagged_g50"] <= 5.0)
            c1_pos = sum(1 for x in g_dates if x["nD"] > x["npl"]) >= math.ceil(0.75 * len(g_dates))
            c1_ok = c1_ref and c1_asym and c1_adv and c1_pl and c1_s2b and c1_pos
            c1 = f"{'PASS' if c1_ok else 'FAIL'} (ref={c1_ref}, asym={c1_asym}, netD={c1_adv}, pl<=5%={c1_pl}, S2b<=5%={c1_s2b}, dates={c1_pos})"
        print(f"    Claim 1 (T-2952 4-ch validation): {c1}")

        # Claim 2: Confirmatory Separator Fix V3_uwave_echo
        if not deq_cat or not syn_agg:
            c2 = "INCONCLUSIVE (zero catalog or synthetic denominator)"
        else:
            v0c, v3c = deq_cat["V0_base"], deq_cat[CONFIRMATORY_VARIANT]
            cov_drop_deq = v0c["cov"] - v3c["cov"]
            cov_drop_pool = v0c["pooled_cov"] - v3c["pooled_cov"]
            ex_red_deq = 100.0 * (v0c["ex100"] - v3c["ex100"]) / max(1e-9, v0c["ex100"])
            ex_red_pool = 100.0 * (v0c["pooled_ex100"] - v3c["pooled_ex100"]) / max(1e-9, v0c["pooled_ex100"])
            c2_cat_cov = (cov_drop_deq <= 3.0) and (cov_drop_pool <= 3.0)
            c2_cat_ex = (ex_red_deq >= 35.0) and (ex_red_pool >= 35.0)

            def rec_pct(sc, vn):
                m = syn_agg[sc][vn]
                return 100.0 * m["rec"] / max(1, m["tot"])

            def ex_red(sc, vn):
                b = syn_agg[sc]["V0_base"]["excess"]
                t_ = syn_agg[sc][vn]["excess"]
                return 100.0 * (b - t_) / max(1, b)

            c2_s0 = (rec_pct("S0_bg_only", CONFIRMATORY_VARIANT) <= 0.5 and syn_agg["S0_bg_only"][CONFIRMATORY_VARIANT]["excess"] <= 2)
            c2_s1a = (rec_pct("S1a_p1_louder", "V0_base") - rec_pct("S1a_p1_louder", CONFIRMATORY_VARIANT) <= 3.0) and (ex_red("S1a_p1_louder", CONFIRMATORY_VARIANT) >= 60.0)
            c2_s1c = (rec_pct("S1c_ref_echo", "V0_base") - rec_pct("S1c_ref_echo", CONFIRMATORY_VARIANT) <= 3.0) and (ex_red("S1c_ref_echo", CONFIRMATORY_VARIANT) >= 75.0)
            c2_s1d = (rec_pct("S1d_2ch_echo", "V0_base") - rec_pct("S1d_2ch_echo", CONFIRMATORY_VARIANT) <= 3.0) and (ex_red("S1d_2ch_echo", CONFIRMATORY_VARIANT) >= 35.0)
            c2_s2 = (rec_pct("S2_close_2w", "V0_base") - rec_pct("S2_close_2w", CONFIRMATORY_VARIANT) <= 4.0)
            c2_s2b = (rec_pct("S2b_u_collide_2w", "V0_base") - rec_pct("S2b_u_collide_2w", CONFIRMATORY_VARIANT) <= 3.0)
            c2_s3 = (rec_pct("S3_mixed_2w", "V0_base") - rec_pct("S3_mixed_2w", CONFIRMATORY_VARIANT) <= 4.0) and (ex_red("S3_mixed_2w", CONFIRMATORY_VARIANT) >= 50.0)
            c2_ok = c2_cat_cov and c2_cat_ex and c2_s0 and c2_s1a and c2_s1c and c2_s1d and c2_s2 and c2_s2b and c2_s3
            c2 = (f"{'PASS' if c2_ok else 'FAIL'} (cat_cov_drop={cov_drop_deq:.1f}/{cov_drop_pool:.1f}pp, "
                  f"cat_ex_red={ex_red_deq:.1f}/{ex_red_pool:.1f}%, S0={c2_s0}, S1a={c2_s1a}, S1c={c2_s1c}, "
                  f"S1d={c2_s1d}, S2={c2_s2}, S2b={c2_s2b}, S3={c2_s3})")
        print(f"    Claim 2 (Confirmatory {CONFIRMATORY_VARIANT}): {c2}")

        # Negative control V4_refract12 check
        if syn_agg:
            v4_s2_drop = (100.0 * syn_agg["S2_close_2w"]["V0_base"]["rec"] / max(1, syn_agg["S2_close_2w"]["V0_base"]["tot"])
                          - 100.0 * syn_agg["S2_close_2w"]["V4_refract12"]["rec"] / max(1, syn_agg["S2_close_2w"]["V4_refract12"]["tot"]))
            print(f"    Negative control V4_refract12: S2_close_2w recall drop = -{v4_s2_drop:.1f} pp (expected destructive >= 15 pp)")

    return dict(tot_g50=tot_g50, D=D, F=F, U=U, pl=pl)


def main():
    ap = argparse.ArgumentParser(description="Pre-registered 4-ch S63W waveform audit & separator benchmark.")
    ap.add_argument("audio_dir", type=Path)
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--role", choices=["development", "scoring"], required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out-json", type=Path)
    args = ap.parse_args()

    groups, sha_map = load_groups_and_hashes(args.repo_root, args.role)
    print(f"Role={args.role}: processing {len(groups)} 4-channel S63W groups ({4 * len(groups)} verified FLACs)", flush=True)
    tasks = [(str(args.audio_dir), str(args.repo_root), g, sha_map) for g in groups]
    if args.workers > 1 and len(tasks) > 1:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
            results = list(ex.map(process_one_group, tasks))
    else:
        results = [process_one_group(t) for t in tasks]

    print("\n=== PER-PAIR LEDGER ===")
    for gr in results:
        for pr in gr["pairs"]:
            p1 = pr["part1"]
            if p1:
                dfu = p1["dfu"]
                print(f"  {pr['gid']}_{pr['pair']} ({pr['date']:11s}, {pr['dur_min']:4.2f}m, tr={int(pr['trusted'])}, "
                      f"g={pr['given']:.3f}/sh={pr['shifted']:.3f}): src={p1['n_src']:3d} ref={p1['actual_ref']}=={p1['inf_ref']} "
                      f"asym={p1['R_asym']:5.1f}x g50={p1['g50']:2d}(opp={p1['opp_g50']},loud={p1['louder_50']}) "
                      f"D/F/U={dfu['D']:2d}/{dfu['F']:2d}/{dfu['U']:2d}(pl+={dfu['placebo_plus']}) cat={pr['n_cat_ev']:2d}")
            else:
                print(f"  {pr['gid']}_{pr['pair']} ({pr['date']:11s}, {pr['dur_min']:4.2f}m, tr={int(pr['trusted'])}, "
                      f"g={pr['given']:.3f}/sh={pr['shifted']:.3f}): <20 clicks")

    summarize_stratum(f"{args.role.upper()} TRUSTED=YES (PRIMARY)", results, require_trusted=True, evaluate_verdict=True)
    summarize_stratum(f"{args.role.upper()} ALL PAIRS (INCL. UNTRUSTED)", results, require_trusted=False)
    if args.role == "scoring":
        summarize_stratum("SCORING SENSITIVITY: 4 NEW DATES DISJOINT FROM #2762", results, require_trusted=True, exclude_dates=SHARED_DATES_WITH_2762)
        summarize_stratum("SCORING SENSITIVITY: EXCLUDING 27-Apr-1995 (95001)", results, require_trusted=True, exclude_dates={NOISY_1995_DATE})

    if args.out_json:
        args.out_json.write_text(json.dumps(dict(role=args.role, groups=results), indent=2))


if __name__ == "__main__":
    main()
