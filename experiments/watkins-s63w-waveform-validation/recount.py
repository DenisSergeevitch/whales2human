#!/usr/bin/env python3
"""Independent blind recount verifier for Watkins S63W 4-channel waveform validation.

Implemented strictly from plan.md, inputs.sha256, groups.txt, and experiments/watkins-masters/separate.py,
without inspecting audit.py or result.txt.
"""
import argparse
import hashlib
import importlib.util
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.fft import ifft, next_fast_len, rfft
from scipy.signal import find_peaks

# ---------------------------------------------------------------------------
# Frozen constants from plan.md (Section 3)
# ---------------------------------------------------------------------------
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

# Unchanged separate.py constants
MINTR = 5
BAND = (2000, 15000)
TPRE = 0.001
TPOST = 0.003
ZERO = 0.00015
ECHO = 0.060
SPACE = 0.003

SCEN_NAMES = [
    "S0_bg_only",
    "S1a_p1_louder",
    "S1b_p0_louder",
    "S1c_ref_echo",
    "S1d_2ch_echo",
    "S2_close_2w",
    "S2b_u_collide_2w",
    "S3_mixed_2w",
]
SCEN_SEEDS = {name: i for i, name in enumerate(SCEN_NAMES)}
SCEN_SEEDS["S2b_u_collide_4ch"] = 100

VARIANT_NAMES = [
    "V0_base",
    "V1_u_earlier",
    "V1_u_louder",
    "V1_u_waveform",
    "V2_echo_noamp",
    "V3_uwave_echo",
    "V4_refract12",
]

DATES_2762 = {"20-Mar-1984", "21-Mar-1984"}
DATE_NOISY_95001 = "27-Apr-1995"

# ---------------------------------------------------------------------------
# Load unchanged separate.py
# ---------------------------------------------------------------------------
REPO_EXPERIMENTS = Path(__file__).resolve().parent.parent
SEPARATE_PATH = REPO_EXPERIMENTS / "watkins-masters" / "separate.py"
GROUPS_PATH = REPO_EXPERIMENTS / "w01-watkins-gap" / "groups.txt"
SHA_PATH = Path(__file__).resolve().parent / "inputs.sha256"


def load_separate_module():
    spec = importlib.util.spec_from_file_location("watkins_separate", SEPARATE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SEP = load_separate_module()


# ---------------------------------------------------------------------------
# Inputs parsing & SHA-256 verification
# ---------------------------------------------------------------------------
def parse_sha256_manifest(path):
    digests = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) >= 2:
                digests[parts[1]] = parts[0].lower()
    return digests


def parse_groups(path, role="scoring"):
    groups = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            gid, date_s, tape = parts[0], parts[1], parts[2]
            files = [c + ".flac" for c in parts[4:8]]
            is_scoring = gid.startswith("s")
            if role == "scoring" and not is_scoring:
                continue
            if role == "development" and is_scoring:
                continue
            groups.append(dict(gid=gid, date=date_s, tape=tape, files=files))
    return groups


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


def verify_and_load_group(group, audio_dir, expected_digests):
    chans = []
    for fname in group["files"]:
        fpath = audio_dir / fname
        if not fpath.is_file():
            raise FileNotFoundError(f"Missing FLAC file: {fname}")
        exp = expected_digests.get(fname)
        if exp is None:
            raise KeyError(f"No SHA-256 entry in inputs.sha256 for {fname}")
        got = sha256_file(fpath)
        if got != exp:
            raise ValueError(f"SHA-256 mismatch for {fname}")
        data, _sr = sf.read(fpath, dtype="float64", always_2d=False)
        if data.ndim > 1:
            data = data[:, 0]
        chans.append(data * 32768.0)
    n = min(len(x) for x in chans)
    return [x[:n] for x in chans], n


# ---------------------------------------------------------------------------
# Signal helpers: TK envelope, GCC-PHAT curves, pair_coh
# ---------------------------------------------------------------------------
def tk_envelope(b, fs=FS):
    psi = b[1:-1].astype(np.float64) ** 2 - b[:-2].astype(np.float64) * b[2:].astype(np.float64)
    psi = np.sqrt(np.clip(np.concatenate([[0.0], psi, [0.0]]), 0.0, None))
    w = int(0.0005 * fs)
    return np.convolve(psi, np.ones(w, dtype=np.float64) / w, "same")


def block_medians_2s(env, fs=FS):
    nb = int(2 * fs)
    n = len(env)
    n_blk = (n + nb - 1) // nb
    meds = np.empty(n_blk, dtype=np.float64)
    for k in range(n_blk):
        g = env[k * nb : min((k + 1) * nb, n)]
        meds[k] = float(np.median(g)) if len(g) else 1e-12
    return meds, nb


def env_peak_in_window(env, t_center, hw_s=0.001, fs=FS):
    c = int(round(t_center * fs))
    hw = int(round(hw_s * fs))
    lo = max(0, c - hw)
    hi = min(len(env), c + hw + 1)
    if hi <= lo:
        return 0.0
    return float(np.max(env[lo:hi]))


def gcc_phat_batch(ba, bb, pks, fs=FS, maxlag=MAXLAG_4CH):
    """Compute GCC-PHAT envelope curves over [-maxlag, +maxlag] with [-ZERO, +ZERO] zeroed."""
    pre = int(TPRE * fs)
    post = int(TPOST * fs)
    L = int(round(maxlag * fs))
    nt = pre + post
    nfft = next_fast_len(2 * nt + 2 * L)
    freqs = np.fft.rfftfreq(nfft, 1.0 / fs)
    mask = (freqs >= BAND[0]) & (freqs <= BAND[1])
    nmask = float(mask.sum())
    win = np.hanning(nt)
    lags = (np.arange(2 * L + 1, dtype=np.float64) - L) / fs
    zero_mask = np.abs(lags) <= ZERO

    out = {}
    valid_pks = []
    for p in pks:
        pi = int(p)
        if pi - pre - L >= 0 and pi + post + L < len(ba) and pi + post + L < len(bb):
            valid_pks.append(pi)
        else:
            out[pi] = None

    chunk = 128
    seg_len = nt + 2 * L
    for start in range(0, len(valid_pks), chunk):
        sub = valid_pks[start : start + chunk]
        m = len(sub)
        S_mat = np.empty((m, seg_len), dtype=np.float64)
        T_mat = np.empty((m, nt), dtype=np.float64)
        for i, pi in enumerate(sub):
            S_mat[i] = bb[pi - pre - L : pi + post + L]
            T_mat[i] = ba[pi - pre : pi + post] * win
        Sf = rfft(S_mat, n=nfft, axis=1)
        Tf = rfft(T_mat, n=nfft, axis=1)
        R = Sf * np.conj(Tf)
        mag = np.abs(R)
        R = np.where(mask[None, :] & (mag > 0.0), R / np.maximum(mag, 1e-30), 0.0)
        Z = np.zeros((m, nfft), dtype=np.complex128)
        Z[:, : R.shape[1]] = 2.0 * R
        r = np.abs(ifft(Z, axis=1))[:, : 2 * L + 1] * (nfft / (2.0 * nmask))
        r[:, zero_mask] = 0.0
        for i, pi in enumerate(sub):
            out[pi] = r[i].astype(np.float32)
    return out, lags


def pair_coh(bC, bD, t_C, t_D, fs=FS):
    pre = int(TPRE * fs)
    post = int(TPOST * fs)
    nt = pre + post
    srch = int(round(0.0005 * fs))
    iC = int(round(t_C * fs))
    iD = int(round(t_D * fs))
    if iC - pre < 0 or iC + post > len(bC) or iD - pre - srch < 0 or iD + post + srch > len(bD):
        return 0.0
    x = bC[iC - pre : iC + post].astype(np.float64)
    x = x - x.mean()
    nx = float(np.linalg.norm(x))
    if nx <= 1e-12:
        return 0.0
    seg = bD[iD - pre - srch : iD + post + srch].astype(np.float64)
    wins = np.lib.stride_tricks.sliding_window_view(seg, nt)
    wins = wins - wins.mean(axis=1, keepdims=True)
    nw = np.linalg.norm(wins, axis=1)
    good = nw > 1e-12
    if not np.any(good):
        return 0.0
    corrs = np.abs(wins[good] @ x) / (nw[good] * nx)
    return float(np.max(corrs))


# ---------------------------------------------------------------------------
# Separator front-end and variants V0..V4
# ---------------------------------------------------------------------------
def run_frontend(ba, bb, fs=FS, space=SPACE, forced_ref=None):
    if space == SPACE:
        D = [SEP.detect(b, fs) for b in (ba, bb)]
    else:
        D = []
        for b in (ba, bb):
            e = tk_envelope(b, fs)
            thr = np.empty_like(e)
            nb = int(2 * fs)
            for s in range(0, len(e), nb):
                g = e[s : s + nb]
                m = np.median(g)
                thr[s : s + nb] = m + SEP.K * (np.median(np.abs(g - m)) + 1e-12)
            pk, _ = find_peaks(e, height=thr, distance=int(space * fs))
            snr = float(np.median(e[pk]) / np.median(e)) if len(pk) else 0.0
            D.append((pk, e[pk], snr))

    r = int(D[1][2] > D[0][2]) if forced_ref is None else int(forced_ref)
    pk, amp, _ = D[r]
    t = pk / fs
    z = [np.unique(d[0][SEP.buzz(d[0] / fs)] // (2 * fs)) for d in D]
    bad_blocks = np.concatenate(z) if any(len(zz) for zz in z) else np.array([], dtype=int)
    ok = ~np.isin(pk // (2 * fs), bad_blocks)
    pk, amp, t = pk[ok], amp[ok], t[ok]
    cand = SEP.delays(ba if r == 0 else bb, bb if r == 0 else ba, pk, fs)
    tr = SEP.rescue(t, amp, SEP.label(t, cand), D[1 - r][0] / fs, cand)
    mp = SEP.merge_pulses(t, amp, tr)
    return dict(
        ref=r,
        snr=[d[2] for d in D],
        ndet=[len(d[0]) for d in D],
        pk=pk,
        t=t,
        amp=amp,
        mp=mp,
    )


def _u_match_pairs(t_p, u_p, t_g, u_g, tol_u=U_TOL_GHOST_S, lag_lo=LAG_MIN_S, lag_hi=LAG_MAX_S):
    """For each click ig of g, find closest-in-u click ip of p with lag in [lag_lo, lag_hi] and |du| <= tol_u."""
    matches = []
    if len(t_p) == 0 or len(t_g) == 0:
        return matches
    lo_arr = np.searchsorted(t_p, t_g - lag_hi, side="left")
    hi_arr = np.searchsorted(t_p, t_g - lag_lo, side="right")
    for ig in range(len(t_g)):
        lo, hi = int(lo_arr[ig]), int(hi_arr[ig])
        if hi <= lo:
            continue
        du = np.abs(u_g[ig] - u_p[lo:hi])
        k = int(np.argmin(du))
        if du[k] <= tol_u:
            ip = lo + k
            matches.append((ig, ip, float(t_g[ig] - t_p[ip]), float(u_p[ip])))
    return matches


def dedup_u_earlier(t, tracks, tol_u=U_TOL_GHOST_S, lag_lo=LAG_MIN_S, lag_hi=LAG_MAX_S):
    """Causal earlier-wins u-dedup on >= MINTR tracks."""
    big = [(q, d) for q, d in tracks if len(q) >= MINTR]
    if len(big) <= 1:
        return big
    ts = [t[q] for q, _ in big]
    us = [t[q] + d for q, d in big]
    alive = [True] * len(big)
    # Pooled check against all other alive >= MINTR tracks; iterate to fixed point so residual g50 == 0
    for _ in range(len(big)):
        changed = False
        # Build pooled arrays of alive tracks
        all_t = np.concatenate([ts[i] for i in range(len(big)) if alive[i]])
        all_u = np.concatenate([us[i] for i in range(len(big)) if alive[i]])
        all_s = np.concatenate([np.full(len(ts[i]), i, dtype=int) for i in range(len(big)) if alive[i]])
        order = np.argsort(all_t)
        all_t, all_u, all_s = all_t[order], all_u[order], all_s[order]

        drop = []
        for j in range(len(big)):
            if not alive[j]:
                continue
            tj, uj = ts[j], us[j]
            lo_arr = np.searchsorted(all_t, tj - lag_hi, side="left")
            hi_arr = np.searchsorted(all_t, tj - lag_lo, side="right")
            hits = 0
            for a in range(len(tj)):
                lo, hi = int(lo_arr[a]), int(hi_arr[a])
                if hi <= lo:
                    continue
                mask = (all_s[lo:hi] != j) & (np.abs(uj[a] - all_u[lo:hi]) <= tol_u)
                if np.any(mask):
                    hits += 1
            if hits >= math.ceil(0.50 * len(tj)):
                drop.append(j)
        if not drop:
            break
        for j in drop:
            alive[j] = False
        changed = True
        if not changed or not any(alive):
            break
    return [big[i] for i in range(len(big)) if alive[i]]


def dedup_u_louder(t, amp, tracks, tol_u=U_TOL_GHOST_S, lag_lo=LAG_MIN_S, lag_hi=LAG_MAX_S):
    """Louder-wins u-dedup (descending median amplitude) on >= MINTR tracks."""
    big = [(q, d) for q, d in tracks if len(q) >= MINTR]
    if len(big) <= 1:
        return big
    meds = [float(np.median(amp[q])) for q, _ in big]
    order = sorted(range(len(big)), key=lambda i: (-meds[i], -len(big[i][0]), i))
    kept = []
    kept_t = []
    kept_u = []
    for idx in order:
        q, d = big[idx]
        tj = t[q]
        uj = tj + d
        if kept:
            all_t = np.concatenate(kept_t)
            all_u = np.concatenate(kept_u)
            o = np.argsort(all_t)
            all_t, all_u = all_t[o], all_u[o]
            hits = 0
            for a in range(len(tj)):
                # Unsigned lag |dt| in [lag_lo, lag_hi]
                lo1 = int(np.searchsorted(all_t, tj[a] - lag_hi, side="left"))
                hi1 = int(np.searchsorted(all_t, tj[a] - lag_lo, side="right"))
                hit = hi1 > lo1 and bool(np.any(np.abs(uj[a] - all_u[lo1:hi1]) <= tol_u))
                if not hit:
                    lo2 = int(np.searchsorted(all_t, tj[a] + lag_lo, side="left"))
                    hi2 = int(np.searchsorted(all_t, tj[a] + lag_hi, side="right"))
                    hit = hi2 > lo2 and bool(np.any(np.abs(uj[a] - all_u[lo2:hi2]) <= tol_u))
                if hit:
                    hits += 1
            if hits >= math.ceil(0.50 * len(tj)):
                continue
        kept.append((q, d))
        kept_t.append(tj)
        kept_u.append(uj)
    return kept


def dedup_u_waveform(
    t,
    amp,
    tracks,
    env_nr,
    meds_nr,
    nb_nr,
    fs=FS,
    tol_u=U_TOL_GHOST_S,
    lag_lo=LAG_MIN_S,
    lag_hi=LAG_MAX_S,
    pre_thr=PRE_THR,
    pre_snr=PRE_SNR,
):
    """Waveform-aware u-dedup per plan.md Section 3.3."""
    big = [(q, d) for q, d in tracks if len(q) >= MINTR]
    if len(big) <= 1:
        return big
    n_tr = len(big)
    ts = [t[q] for q, _ in big]
    us = [t[q] + d for q, d in big]
    med_amp = [float(np.median(amp[q])) for q, _ in big]
    spans = [(float(ts[i][0]), float(ts[i][-1])) for i in range(n_tr)]

    # Pass 1: For every trailing u-collision track g (>= ceil(50% of g) pooled or pairwise clicks),
    # inspect env_nr against its modal earlier leader best_p. If g is louder and env_nr confirms
    # Scenario II (p1 > p0), drop weaker earlier best_p; otherwise Pass 2 drops trailing g.
    all_t = np.concatenate(ts)
    all_u = np.concatenate(us)
    all_s = np.concatenate([np.full(len(ts[i]), i, dtype=int) for i in range(n_tr)])
    order = np.argsort(all_t)
    all_t, all_u, all_s = all_t[order], all_u[order], all_s[order]

    drop_p = set()
    for g in range(n_tr):
        tg, ug = ts[g], us[g]
        req_g = math.ceil(0.50 * len(tg))
        lo_arr = np.searchsorted(all_t, tg - lag_hi, side="left")
        hi_arr = np.searchsorted(all_t, tg - lag_lo, side="right")
        n_hit = 0
        votes = {}
        for a in range(len(tg)):
            lo, hi = int(lo_arr[a]), int(hi_arr[a])
            if hi <= lo:
                continue
            m = (all_s[lo:hi] != g) & (np.abs(ug[a] - all_u[lo:hi]) <= tol_u)
            if np.any(m):
                n_hit += 1
                for pid in np.unique(all_s[lo:hi][m]):
                    pi = int(pid)
                    votes[pi] = votes.get(pi, 0) + 1
        if n_hit < req_g or not votes:
            continue
        best_p = min(votes.keys(), key=lambda pi: (-votes[pi], pi))
        if med_amp[g] <= med_amp[best_p]:
            continue
        best_matches = _u_match_pairs(ts[best_p], us[best_p], tg, ug, tol_u, lag_lo, lag_hi)
        if len(best_matches) < 3:
            continue
        r_pre = []
        r_post = []
        snr_pre = []
        for _ig, _ip, lag, u0 in best_matches:
            e0 = env_peak_in_window(env_nr, u0, 0.001, fs)
            ep = env_peak_in_window(env_nr, u0 - lag, 0.001, fs)
            eq = env_peak_in_window(env_nr, u0 + lag, 0.001, fs)
            blk = int(np.clip(int(round((u0 - lag) * fs)) // nb_nr, 0, len(meds_nr) - 1))
            flr = max(meds_nr[blk], 1e-12)
            r_pre.append(ep / max(e0, 1e-12))
            r_post.append(eq / max(e0, 1e-12))
            snr_pre.append(ep / flr)
        med_pre = float(np.median(r_pre))
        med_post = float(np.median(r_post))
        med_snr = float(np.median(snr_pre))
        if med_pre >= pre_thr and med_pre > med_post and med_snr >= pre_snr:
            drop_p.add(best_p)

    surv = [big[i] for i in range(n_tr) if i not in drop_p]
    # Pass 2: Pooled-leader causal earlier-wins pass on surviving tracks
    return dedup_u_earlier(t, surv, tol_u=tol_u, lag_lo=lag_lo, lag_hi=lag_hi)


def drop_echoes_pooled_noamp(t, tracks, echo_hi=ECHO, echo_lo=0.001, lag_tol=0.0006):
    """Amplitude-free pooled echo drop: >= ceil(60%) clicks trailing any other >= MINTR track at fixed lag."""
    big = [(q, d) for q, d in tracks if len(q) >= MINTR]
    if len(big) <= 1:
        return big
    ts = [t[q] for q, _ in big]
    keep = []
    for j, (q, d) in enumerate(big):
        tj = ts[j]
        if len(tj) < 3:
            keep.append((q, d))
            continue
        other_t = np.sort(np.concatenate([ts[s] for s in range(len(big)) if s != j]))
        lo = np.searchsorted(other_t, tj - echo_hi, side="left")
        hi = np.searchsorted(other_t, tj - echo_lo, side="right")
        counts = hi - lo
        if int(np.sum(counts > 0)) < math.ceil(0.60 * len(tj)):
            keep.append((q, d))
            continue
        me = np.repeat(np.arange(len(tj)), counts)
        idx_other = np.concatenate([np.arange(a, b) for a, b in zip(lo, hi) if b > a])
        lags = tj[me] - other_t[idx_other]
        thr = math.ceil(0.60 * len(tj))
        bad = False
        for c in np.unique(np.round(lags, 4)):
            if len(np.unique(me[np.abs(lags - c) <= lag_tol])) >= thr:
                bad = True
                break
        if not bad:
            keep.append((q, d))
    return keep


def run_all_variants(ba, bb, fs=FS):
    """Run all 7 separator variants on bandpassed pair (ba, bb)."""
    fe = run_frontend(ba, bb, fs=fs, space=SPACE)
    r = fe["ref"]
    t = fe["t"]
    amp = fe["amp"]
    mp = fe["mp"]
    env_nr = tk_envelope(bb if r == 0 else ba, fs=fs)
    meds_nr, nb_nr = block_medians_2s(env_nr, fs=fs)

    v0 = SEP.drop_echoes(t, amp, mp)
    v1e = SEP.drop_echoes(t, amp, dedup_u_earlier(t, mp))
    v1l = SEP.drop_echoes(t, amp, dedup_u_louder(t, amp, mp))
    v1w_u = dedup_u_waveform(t, amp, mp, env_nr, meds_nr, nb_nr, fs=fs)
    v1w = SEP.drop_echoes(t, amp, v1w_u)
    v2 = drop_echoes_pooled_noamp(t, mp)
    v3 = drop_echoes_pooled_noamp(t, v1w_u)

    fe4 = run_frontend(ba, bb, fs=fs, space=0.012)
    v4 = SEP.drop_echoes(fe4["t"], fe4["amp"], fe4["mp"])

    def pack(fe_obj, tracks):
        return dict(
            ref=fe_obj["ref"],
            ndet=fe_obj["ndet"],
            pk=fe_obj["pk"],
            t=fe_obj["t"],
            amp=fe_obj["amp"],
            tracks=[(q, d) for q, d in tracks if len(q) >= MINTR],
        )

    return {
        "V0_base": pack(fe, v0),
        "V1_u_earlier": pack(fe, v1e),
        "V1_u_louder": pack(fe, v1l),
        "V1_u_waveform": pack(fe, v1w),
        "V2_echo_noamp": pack(fe, v2),
        "V3_uwave_echo": pack(fe, v3),
        "V4_refract12": pack(fe4, v4),
    }, env_nr, fe


# ---------------------------------------------------------------------------
# Trust gate (#2762 exact rule)
# ---------------------------------------------------------------------------
def evaluate_trust_gate(xa, xb, base_res, fs=FS):
    dur_s = len(xa) / fs
    shifts = [max(5, round(f * dur_s)) for f in (0.17, 0.37, 0.61)]

    def tracked_ratio(res):
        n_tr = sum(len(q) for q, _ in res["tracks"] if len(q) >= MINTR)
        denom = res["ndet"][res["ref"]]
        return n_tr / denom if denom > 0 else 0.0

    given = tracked_ratio(base_res)
    sh_vals = []
    for s in shifts:
        xb_roll = np.roll(xb, int(s * fs))
        r_sh = SEP.separate(xa, xb_roll, fs)
        sh_vals.append(tracked_ratio(r_sh))
    shifted = float(np.mean(sh_vals))
    trusted = (given >= 0.10) and (given >= 3.0 * shifted)
    return dict(trusted=trusted, given=given, shifted=shifted, shift_vals=sh_vals)


# ---------------------------------------------------------------------------
# Part 1: T-2952 metrics & classify_3d_sym
# ---------------------------------------------------------------------------
def build_canonical_table(res):
    """Build canonical track list & flat click arrays from >= MINTR tracks."""
    ref = res["ref"]
    t_all = res["t"]
    amp_all = res["amp"]
    pk_all = res["pk"]
    tracks = [(q, d) for q, d in res["tracks"] if len(q) >= MINTR]
    tr_info = []
    flat_t, flat_d, flat_s, flat_lvl, flat_pk = [], [], [], [], []
    for sid, (q, d_raw) in enumerate(tracks):
        d_s = (-d_raw) if ref == 1 else d_raw.copy()
        tq = t_all[q]
        pq = pk_all[q]
        lvl = 20.0 * np.log10(np.maximum(amp_all[q], 1e-30))
        tr_info.append(dict(sid=sid, q=q, pk=pq, t=tq, d=d_s, lvl=lvl, med_lvl=float(np.median(lvl)), med_d=float(np.median(d_s))))
        flat_t.append(tq)
        flat_d.append(d_s)
        flat_s.append(np.full(len(q), sid, dtype=int))
        flat_lvl.append(lvl)
        flat_pk.append(pq)
    if flat_t:
        ct = np.concatenate(flat_t)
        cd = np.concatenate(flat_d)
        cs = np.concatenate(flat_s)
        order = np.argsort(ct)
        ct, cd, cs = ct[order], cd[order], cs[order]
    else:
        ct = np.array([], dtype=np.float64)
        cd = np.array([], dtype=np.float64)
        cs = np.array([], dtype=int)
    return tr_info, ct, cd, cs


def count_u_collisions(ct, cd, cs, sign, tol_u=U_TOL_COLL_S):
    """Count click pairs (i, j) with sid[i] != sid[j], lag in [2, 60] ms, |u_s[j] - u_s[i]| <= tol_u."""
    n = len(ct)
    if n < 2:
        return 0
    cu = ct + sign * cd
    lo_arr = np.searchsorted(ct, ct - LAG_MAX_S, side="left")
    hi_arr = np.searchsorted(ct, ct - LAG_MIN_S, side="right")
    total = 0
    for j in range(n):
        lo, hi = int(lo_arr[j]), int(hi_arr[j])
        if hi <= lo:
            continue
        m = (cs[lo:hi] != cs[j]) & (np.abs(cu[j] - cu[lo:hi]) <= tol_u)
        total += int(np.sum(m))
    return total


def delay_rotation_control(tr_info, ct, cd, cs, sign):
    """3-step track-level delay-rotation control."""
    M = len(tr_info)
    if M < 2 or len(ct) < 2:
        return 0.0
    meds = np.array([tr["med_d"] for tr in tr_info], dtype=np.float64)
    # 3 distinct rotation steps across tracks (using 1/4, 1/2, 3/4 of M when M >= 4; non-zero mod M)
    if M >= 4:
        steps = [max(1, round(M * f)) for f in (0.25, 0.50, 0.75)]
        steps = [s % M if (s % M) != 0 else 1 for s in steps]
    else:
        steps = [(k % (M - 1)) + 1 for k in range(3)]
    vals = []
    for st in steps:
        rot_meds = np.roll(meds, -st)
        cd_rot = cd - meds[cs] + rot_meds[cs]
        vals.append(count_u_collisions(ct, cd_rot, cs, sign))
    return float(np.mean(vals))


def find_ghost_50(tr_info, sign, reverse_time=False, tol_u=U_TOL_GHOST_S):
    """Find ghost_50 tracks and modal primary leader (tie broken by smallest sid)."""
    if len(tr_info) < 2:
        return {}
    all_t = np.concatenate([tr["t"] for tr in tr_info])
    t_max = float(np.max(all_t)) + 1.0 if reverse_time else 0.0

    # Prepare per-track (t_use, u_use)
    tr_t = []
    tr_u = []
    for tr in tr_info:
        tu = (t_max - tr["t"])[::-1] if reverse_time else tr["t"]
        du = tr["d"][::-1] if reverse_time else tr["d"]
        tr_t.append(tu)
        tr_u.append(tu + sign * du)

    flat_t = np.concatenate(tr_t)
    flat_u = np.concatenate(tr_u)
    flat_s = np.concatenate([np.full(len(tr_t[i]), i, dtype=int) for i in range(len(tr_info))])
    order = np.argsort(flat_t)
    flat_t, flat_u, flat_s = flat_t[order], flat_u[order], flat_s[order]

    ghosts = {}
    for g, tr in enumerate(tr_info):
        tg = tr_t[g]
        ug = tr_u[g]
        lo_arr = np.searchsorted(flat_t, tg - LAG_MAX_S, side="left")
        hi_arr = np.searchsorted(flat_t, tg - LAG_MIN_S, side="right")
        n_hit = 0
        ldr_votes = {}
        for a in range(len(tg)):
            lo, hi = int(lo_arr[a]), int(hi_arr[a])
            if hi <= lo:
                continue
            m = (flat_s[lo:hi] != g) & (np.abs(ug[a] - flat_u[lo:hi]) <= tol_u)
            if np.any(m):
                n_hit += 1
                for p in np.unique(flat_s[lo:hi][m]):
                    pi = int(p)
                    ldr_votes[pi] = ldr_votes.get(pi, 0) + 1
        if n_hit >= math.ceil(0.50 * len(tg)):
            # Modal leader, tie broken by smallest sid
            primary = min(ldr_votes.keys(), key=lambda p: (-ldr_votes[p], p))
            ghosts[g] = dict(primary=primary, n_hit=n_hit, n_tot=len(tg))
    return ghosts


def matched_clicks_pair(tr_p, tr_g, sign, tol_u=U_TOL_GHOST_S):
    """Return matched (ig, ip, lag, u_p) between ghost g and primary leader p."""
    tp = tr_p["t"]
    up = tp + sign * tr_p["d"]
    tg = tr_g["t"]
    ug = tg + sign * tr_g["d"]
    return _u_match_pairs(tp, up, tg, ug, tol_u=tol_u, lag_lo=LAG_MIN_S, lag_hi=LAG_MAX_S)


def classify_nr_mechanism(env_nr, matches, fs=FS):
    if not matches:
        return "ref_only_multipath"
    r_pre, r_post = [], []
    for _ig, _ip, lag, u0 in matches:
        e0 = env_peak_in_window(env_nr, u0, 0.001, fs)
        ep = env_peak_in_window(env_nr, u0 - lag, 0.001, fs)
        eq = env_peak_in_window(env_nr, u0 + lag, 0.001, fs)
        denom = max(e0, 1e-12)
        r_pre.append(ep / denom)
        r_post.append(eq / denom)
    mp = float(np.median(r_pre))
    mq = float(np.median(r_post))
    if mp >= 0.35 and mp > mq:
        return "pre_pulse"
    if mq >= 0.35:
        return "post_p1"
    return "ref_only_multipath"


def stack_peak(curves, lags, mask_bins=None):
    if curves is None or len(curves) < 3:
        return None
    st = np.mean(curves, axis=0, dtype=np.float64)
    if mask_bins is not None:
        st = st.copy()
        st[mask_bins] = 0.0
    idx = int(np.argmax(st))
    h = float(st[idx])
    lag_pk = float(lags[idx])
    valid = (np.abs(lags) > ZERO) & (st > 0.0)
    if mask_bins is not None:
        valid = valid & (~mask_bins)
    vals = st[valid] if np.any(valid) else st[np.abs(lags) > ZERO]
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med)))
    z = (h - med) / max(1.4826 * mad, 1e-12)
    return dict(lag=lag_pk, h=h, z=z, idx=idx)


def median_pair_coh_for_track(bC, bD, times, mc, md, max_clicks=24, fs=FS):
    n = len(times)
    if n == 0:
        return 0.0
    if n <= max_clicks:
        idxs = np.arange(n)
    else:
        idxs = np.round(np.linspace(0, n - 1, max_clicks)).astype(int)
    vals = [pair_coh(bC, bD, float(times[i]) + mc, float(times[i]) + md, fs=fs) for i in idxs]
    return float(np.median(vals)) if vals else 0.0


def classify_3d_sym(
    tr_p,
    tr_g,
    matches,
    curC_map,
    curD_map,
    lags,
    bC,
    bD,
    fs=FS,
):
    """Mutually exclusive D/F/U classifier per plan.md Section 3.1."""
    L = (len(lags) - 1) // 2
    hw_hit = int(round(HIT_HW_S * fs))
    hw_mask = int(round(MASK_HW_S * fs))

    def get_track_curves(tr):
        cs, ds, ts, idxs = [], [], [], []
        for idx_in_tr, p_samp in enumerate(tr["pk"]):
            c = curC_map.get(int(p_samp))
            d = curD_map.get(int(p_samp))
            if c is not None and d is not None:
                cs.append(c)
                ds.append(d)
                ts.append(float(tr["t"][idx_in_tr]))
                idxs.append(idx_in_tr)
        if not cs:
            return None, None, np.array([]), np.array([], dtype=int)
        return np.stack(cs, axis=0), np.stack(ds, axis=0), np.array(ts, dtype=np.float64), np.array(idxs, dtype=int)

    pC, pD, pT, pI = get_track_curves(tr_p)
    gC, gD, gT, gI = get_track_curves(tr_g)

    res = dict(
        label="U",
        f_reason=None,
        m_sym=0,
        h_lock=0,
        h_plus=0,
        h_zero=0,
        h_lock_top1=0,
        h_plus_top1=0,
        placebo_plus=False,
        zero_shift=False,
        d_top1=False,
        placebo_top1=False,
    )

    pk_pC = stack_peak(pC, lags)
    pk_pD = stack_peak(pD, lags)
    if pk_pC is None or pk_pD is None or pk_pC["z"] < Z_LDR_MIN or pk_pD["z"] < Z_LDR_MIN:
        return res

    mc_p, md_p = pk_pC["lag"], pk_pD["lag"]
    dcd_p = md_p - mc_p

    # Helper to test if a stacked peak pair triggers F
    def check_F(pkC, pkD, dcd_ref, times_eval):
        if pkC is None or pkD is None:
            return False
        if pkC["z"] < Z_F_MIN or pkD["z"] < Z_F_MIN:
            return False
        if pkC["h"] < HC_F_MIN or pkD["h"] < HC_F_MIN:
            return False
        if abs((pkD["lag"] - pkC["lag"]) - dcd_ref) <= DCD_DIFF_S:
            return False
        coh = median_pair_coh_for_track(bC, bD, times_eval, pkC["lag"], pkD["lag"], max_clicks=24, fs=fs)
        return coh >= COH_MIN

    # Prepare matched lags per click of g and p
    lag_by_ig = {ig: lag for ig, _ip, lag, _u in matches}
    lag_by_ip = {}
    for _ig, ip, lag, _u in matches:
        lag_by_ip.setdefault(ip, []).append(lag)
    med_lag = float(np.median([m[2] for m in matches])) if matches else 0.0

    # --- Step 1 (F checked first via 3D d_CD conservation) ---
    is_F = False
    # (1a) Unmasked g top-1 vs d_CD(p)
    pk_gC = stack_peak(gC, lags)
    pk_gD = stack_peak(gD, lags)
    if check_F(pk_gC, pk_gD, dcd_p, gT):
        is_F = True
        res["f_reason"] = "1a_unmasked_g"

    # (1b) Masked g (zeroing +-1.8 ms around mc_p - lag, mc_p on C and md_p - lag, md_p on D) vs d_CD(p)
    if not is_F and gC is not None and len(gC) >= 3:
        mgC = gC.copy()
        mgD = gD.copy()
        for row, ig in enumerate(gI):
            lg = lag_by_ig.get(int(ig), med_lag)
            for tgt in (mc_p, mc_p - lg):
                cidx = int(round(tgt * fs)) + L
                lo = max(0, cidx - hw_mask)
                hi = min(len(lags), cidx + hw_mask + 1)
                if hi > lo:
                    mgC[row, lo:hi] = 0.0
            for tgt in (md_p, md_p - lg):
                cidx = int(round(tgt * fs)) + L
                lo = max(0, cidx - hw_mask)
                hi = min(len(lags), cidx + hw_mask + 1)
                if hi > lo:
                    mgD[row, lo:hi] = 0.0
        if check_F(stack_peak(mgC, lags), stack_peak(mgD, lags), dcd_p, gT):
            is_F = True
            res["f_reason"] = "1b_masked_g"

    # (1c) Symmetric mirror: if unmasked g has z >= 6.0 on both C and D, masked p vs d_CD(g)
    if not is_F and pk_gC is not None and pk_gD is not None and pk_gC["z"] >= Z_LDR_MIN and pk_gD["z"] >= Z_LDR_MIN:
        mc_g, md_g = pk_gC["lag"], pk_gD["lag"]
        dcd_g = md_g - mc_g
        mpC = pC.copy()
        mpD = pD.copy()
        for row, ip in enumerate(pI):
            lgs = lag_by_ip.get(int(ip))
            lg = float(np.median(lgs)) if lgs else med_lag
            for tgt in (mc_g, mc_g + lg):
                cidx = int(round(tgt * fs)) + L
                lo = max(0, cidx - hw_mask)
                hi = min(len(lags), cidx + hw_mask + 1)
                if hi > lo:
                    mpC[row, lo:hi] = 0.0
            for tgt in (md_g, md_g + lg):
                cidx = int(round(tgt * fs)) + L
                lo = max(0, cidx - hw_mask)
                hi = min(len(lags), cidx + hw_mask + 1)
                if hi > lo:
                    mpD[row, lo:hi] = 0.0
        if check_F(stack_peak(mpC, lags), stack_peak(mpD, lags), dcd_g, pT):
            is_F = True
            res["f_reason"] = "1c_masked_p"

    # --- Step 2 (LOO symmetric -lag / 0 / +lag evaluation) ---
    # Always compute symmetric window diagnostics so placebo_plus/zero_shift/top1 are recorded accurately
    m_sym = 0
    h_lock = 0
    h_plus = 0
    h_zero = 0
    h_lock_t1 = 0
    h_plus_t1 = 0

    sum_pC = np.sum(pC, axis=0, dtype=np.float64)
    sum_pD = np.sum(pD, axis=0, dtype=np.float64)
    n_p_tot = len(pT)

    for ig, _ip, lag, _u in matches:
        p_samp = int(tr_g["pk"][ig])
        c_cur = curC_map.get(p_samp)
        d_cur = curD_map.get(p_samp)
        if c_cur is None or d_cur is None:
            continue
        t_ig = float(tr_g["t"][ig])
        # Strict LOO leader outside t[ig] +- 60 ms
        ex_mask = np.abs(pT - t_ig) <= LAG_MAX_S
        n_ex = int(np.sum(ex_mask))
        if n_p_tot - n_ex < 3:
            continue
        if n_ex == 0:
            mc_l = float(lags[int(np.argmax(sum_pC))])
            md_l = float(lags[int(np.argmax(sum_pD))])
        else:
            mc_l = float(lags[int(np.argmax(sum_pC - np.sum(pC[ex_mask], axis=0, dtype=np.float64)))])
            md_l = float(lags[int(np.argmax(sum_pD - np.sum(pD[ex_mask], axis=0, dtype=np.float64)))])

        # Symmetric window eligibility: all 6 targets strictly inside [0.25 ms, 79 ms] in |lag|
        targets = (mc_l - lag, mc_l, mc_l + lag, md_l - lag, md_l, md_l + lag)
        if not all(SYM_LO_S < abs(x) < SYM_HI_S for x in targets):
            continue

        m_sym += 1
        arg_c = float(lags[int(np.argmax(c_cur))])
        arg_d = float(lags[int(np.argmax(d_cur))])

        def eval_shift(s):
            tc = mc_l + s
            td = md_l + s
            ic = int(round(tc * fs)) + L
            id_ = int(round(td * fs)) + L
            hc = float(np.max(c_cur[max(0, ic - hw_hit) : min(len(lags), ic + hw_hit + 1)]))
            hd = float(np.max(d_cur[max(0, id_ - hw_hit) : min(len(lags), id_ + hw_hit + 1)]))
            if hc < H_CLICK_MIN or hd < H_CLICK_MIN:
                return False, False
            if pair_coh(bC, bD, t_ig + tc, t_ig + td, fs=fs) < COH_MIN:
                return False, False
            is_t1 = (abs(arg_c - tc) <= HIT_HW_S) and (abs(arg_d - td) <= HIT_HW_S)
            return True, is_t1

        ok_m, t1_m = eval_shift(-lag)
        ok_z, _ = eval_shift(0.0)
        ok_p, t1_p = eval_shift(+lag)
        if ok_m:
            h_lock += 1
        if ok_z:
            h_zero += 1
        if ok_p:
            h_plus += 1
        if t1_m:
            h_lock_t1 += 1
        if t1_p:
            h_plus_t1 += 1

    res["m_sym"] = m_sym
    res["h_lock"] = h_lock
    res["h_plus"] = h_plus
    res["h_zero"] = h_zero
    res["h_lock_top1"] = h_lock_t1
    res["h_plus_top1"] = h_plus_t1

    thr = math.ceil(0.50 * m_sym) if m_sym >= 3 else 10**9
    res["placebo_plus"] = (m_sym >= 3) and (h_plus >= thr)
    res["zero_shift"] = (m_sym >= 3) and (h_zero >= thr)
    res["placebo_top1"] = (m_sym >= 3) and (h_plus_t1 >= thr)

    if is_F:
        res["label"] = "F"
    elif (m_sym >= 3) and (h_lock >= thr) and (h_plus < thr):
        res["label"] = "D"
        res["d_top1"] = (h_lock_t1 >= thr) and (h_plus_t1 < thr)
    else:
        res["label"] = "U"

    return res


def find_non_g50_controls(tr_info, g50_set, sign, curC_map, curD_map, lags, bC, bD, fs=FS):
    """Find overlapping non-g50 2-whale pairs and distinct-3D subset, run through classify_3d_sym."""
    non_g50 = [i for i in range(len(tr_info)) if i not in g50_set]
    # Precompute unmasked (mc, md, zC, zD) for each non-g50 track
    peaks = {}
    for i in non_g50:
        cs, ds = [], []
        for p_samp in tr_info[i]["pk"]:
            c = curC_map.get(int(p_samp))
            d = curD_map.get(int(p_samp))
            if c is not None and d is not None:
                cs.append(c)
                ds.append(d)
        if len(cs) >= 3:
            pkC = stack_peak(np.stack(cs, axis=0), lags)
            pkD = stack_peak(np.stack(ds, axis=0), lags)
            peaks[i] = (pkC, pkD)
        else:
            peaks[i] = (None, None)

    all_overlap = []
    distinct_3d = []
    for ldr in non_g50:
        tp = tr_info[ldr]["t"]
        up = tp + sign * tr_info[ldr]["d"]
        dp_med = tr_info[ldr]["med_d"]
        for trl in non_g50:
            if ldr == trl:
                continue
            if abs(tr_info[trl]["med_d"] - dp_med) < 0.002:
                continue
            tg = tr_info[trl]["t"]
            ug = tg + sign * tr_info[trl]["d"]
            # Click pairs with lag in [2, 60] ms and |du| > 0.8 ms
            lo_arr = np.searchsorted(tp, tg - LAG_MAX_S, side="left")
            hi_arr = np.searchsorted(tp, tg - LAG_MIN_S, side="right")
            matches = []
            for ig in range(len(tg)):
                lo, hi = int(lo_arr[ig]), int(hi_arr[ig])
                if hi <= lo:
                    continue
                cand_idx = np.arange(lo, hi)
                du = np.abs(ug[ig] - up[cand_idx])
                good = cand_idx[du > U_TOL_GHOST_S]
                if len(good) == 0:
                    continue
                # Pick nearest in time among qualifying leader clicks
                best_ip = int(good[np.argmin(tg[ig] - tp[good])])
                matches.append((ig, best_ip, float(tg[ig] - tp[best_ip]), float(up[best_ip])))
            if len(matches) < 3:
                continue

            cls = classify_3d_sym(tr_info[ldr], tr_info[trl], matches, curC_map, curD_map, lags, bC, bD, fs=fs)
            all_overlap.append(cls)

            pk_lC, pk_lD = peaks[ldr]
            pk_tC, pk_tD = peaks[trl]
            if (
                pk_lC is not None
                and pk_lD is not None
                and pk_tC is not None
                and pk_tD is not None
                and pk_lC["z"] >= Z_LDR_MIN
                and pk_lD["z"] >= Z_LDR_MIN
                and pk_tC["z"] >= Z_LDR_MIN
                and pk_tD["z"] >= Z_LDR_MIN
            ):
                dcd_l = pk_lD["lag"] - pk_lC["lag"]
                dcd_t = pk_tD["lag"] - pk_tC["lag"]
                if abs(dcd_t - dcd_l) > DCD_DIFF_S:
                    distinct_3d.append(cls)
    return all_overlap, distinct_3d


# ---------------------------------------------------------------------------
# Part 2: Non-circular fixed independent cross-pair catalog
# ---------------------------------------------------------------------------
def cluster_mode(per_click_cands, n_clicks, tol=0.001, min_frac=0.40):
    """Find consistent delay mode across clicks from per-click candidate lists."""
    flat = [v for c in per_click_cands for v in c]
    if not flat:
        return None
    thr = math.ceil(min_frac * n_clicks)
    best_cnt = 0
    best_inliers = None
    # Deduplicate candidate centers to 0.1 ms grid for speed
    centers = np.unique(np.round(flat, 4))
    for c in centers:
        inliers = []
        for cands in per_click_cands:
            if not cands:
                continue
            best_v = min(cands, key=lambda v: abs(v - c))
            if abs(best_v - c) <= tol:
                inliers.append(best_v)
        if len(inliers) > best_cnt:
            best_cnt = len(inliers)
            best_inliers = inliers
    if best_cnt < thr or best_inliers is None:
        return None
    return float(np.median(best_inliers))


def extract_gcc_peaks(curve, lags, fs=FS, hmin=H_CLICK_MIN, kmax=4):
    if curve is None:
        return []
    loc, _ = find_peaks(curve, height=hmin, distance=int(0.0005 * fs))
    if len(loc) == 0:
        return []
    order = loc[np.argsort(curve[loc])[::-1][:kmax]]
    L = (len(lags) - 1) // 2
    out = []
    for i in order:
        if 0 < i < len(curve) - 1:
            den = float(curve[i - 1]) - 2.0 * float(curve[i]) + float(curve[i + 1])
            shift = 0.5 * (float(curve[i - 1]) - float(curve[i + 1])) / den if den < 0 else 0.0
        else:
            shift = 0.0
        v = (i + shift - L) / fs
        if abs(v) > ZERO:
            out.append(float(v))
    return out


def build_cross_pair_catalog(B, cat_pidx, eval_pidx, fs=FS):
    """Build fixed independent event catalog strictly from cat_pidx onto raw channels of eval_pidx."""
    ca, cb = cat_pidx
    e0, e1 = eval_pidx
    fe_cat = run_frontend(B[ca], B[cb], fs=fs, space=SPACE)
    cat_ref = fe_cat["ref"]
    cat_ref_ch = ca if cat_ref == 0 else cb
    t_cat_all = fe_cat["t"]
    pk_cat_all = fe_cat["pk"]

    # Deduplicate cat_pidx on its own channels using dedup_u_earlier + drop_echoes_pooled_noamp
    tr_dedup = drop_echoes_pooled_noamp(t_cat_all, dedup_u_earlier(t_cat_all, fe_cat["mp"]))
    tr_long = [(q, d) for q, d in tr_dedup if len(q) >= 8]
    if not tr_long:
        return []

    all_pks = sorted({int(pk_cat_all[i]) for q, _ in tr_long for i in q})
    cur0, lags = gcc_phat_batch(B[cat_ref_ch], B[e0], all_pks, fs=fs, maxlag=MAXLAG_4CH)
    cur1, _ = gcc_phat_batch(B[cat_ref_ch], B[e1], all_pks, fs=fs, maxlag=MAXLAG_4CH)

    events = []
    for q, _d in tr_long:
        pks = [int(pk_cat_all[i]) for i in q]
        t_c = t_cat_all[q]
        c0 = [extract_gcc_peaks(cur0.get(p), lags, fs=fs) for p in pks]
        c1 = [extract_gcc_peaks(cur1.get(p), lags, fs=fs) for p in pks]
        m0 = cluster_mode(c0, len(q), tol=0.001, min_frac=0.40)
        m1 = cluster_mode(c1, len(q), tol=0.001, min_frac=0.40)
        if m0 is None or m1 is None:
            continue
        d_ev = m1 - m0
        if abs(d_ev) <= ZERO or abs(d_ev) > SEP.MAXLAG:
            continue
        # Direct pair_coh(e0, e1) >= 0.25
        coh = median_pair_coh_for_track(B[e0], B[e1], t_c, m0, m1, max_clicks=24, fs=fs)
        if coh < COH_MIN:
            continue
        events.append(
            dict(
                t_cat=t_c,
                m0=m0,
                m1=m1,
                d_ev=d_ev,
                t_e0=t_c + m0,
                t_e1=t_c + m1,
                n_clicks=len(q),
            )
        )
    return events


def evaluate_catalog_variant(events, var_res):
    """Score one variant on the fixed cross-pair catalog (Coverage, Excess/100, Dual-source, g50_resid)."""
    tr_info, _ct, _cd, _cs = build_canonical_table(var_res)
    ref = var_res["ref"]
    n_ev = len(events)
    n_tracks = len(tr_info)

    # Residual g50 on this variant's output
    sign_true = +1 if ref == 0 else -1
    g50_resid = len(find_ghost_50(tr_info, sign_true))

    if n_ev == 0:
        return dict(n_ev=0, matched=0, excess=0, dual_tot=0, dual_both=0, g50_resid=g50_resid, n_tracks=n_tracks)

    ev_t = [ev["t_e0"] if ref == 0 else ev["t_e1"] for ev in events]

    # Candidate pairs (ev_idx, tr_idx) for greedy maximum-hit 1-to-1 matching
    cands = []
    for ei, ev in enumerate(events):
        te = ev_t[ei]
        de = ev["d_ev"]
        req = max(4, math.ceil(0.50 * len(te)))
        for ti, tr in enumerate(tr_info):
            dd = abs(tr["med_d"] - de)
            if dd > 0.0012:
                continue
            tt = tr["t"]
            # Count event clicks having a track click within +-2.0 ms
            idx = np.searchsorted(tt, te)
            hits = 0
            for k, pos in enumerate(idx):
                best = 9.0
                if pos < len(tt):
                    best = min(best, abs(tt[pos] - te[k]))
                if pos > 0:
                    best = min(best, abs(tt[pos - 1] - te[k]))
                if best <= 0.002:
                    hits += 1
            if hits >= req:
                cands.append((hits, -dd, ei, ti))

    cands.sort(reverse=True)
    matched_ev = set()
    matched_tr = set()
    for _hits, _neg_dd, ei, ti in cands:
        if ei not in matched_ev and ti not in matched_tr:
            matched_ev.add(ei)
            matched_tr.add(ti)

    # Excess: unmatched >= MINTR tracks having >= 5 clicks inside [t0 - 0.02, t1 + 0.06] s of any catalog event
    ev_spans = [(float(te[0]) - 0.02, float(te[-1]) + 0.06) for te in ev_t]
    excess = 0
    for ti, tr in enumerate(tr_info):
        if ti in matched_tr:
            continue
        tt = tr["t"]
        # Check if >= 5 clicks fall inside any catalog event window (union of event windows)
        in_any = np.zeros(len(tt), dtype=bool)
        for lo, hi in ev_spans:
            in_any |= (tt >= lo) & (tt <= hi)
        if int(np.sum(in_any)) >= 5:
            excess += 1

    # Dual-source retention: overlapping catalog event pairs with |Delta d_signed| >= 2.0 ms
    dual_tot = 0
    dual_both = 0
    for i in range(n_ev):
        t0_i, t1_i = float(ev_t[i][0]), float(ev_t[i][-1])
        for j in range(i + 1, n_ev):
            if abs(events[i]["d_ev"] - events[j]["d_ev"]) < 0.002:
                continue
            t0_j, t1_j = float(ev_t[j][0]), float(ev_t[j][-1])
            if min(t1_i, t1_j) >= max(t0_i, t0_j):
                dual_tot += 1
                if i in matched_ev and j in matched_ev:
                    dual_both += 1

    return dict(
        n_ev=n_ev,
        matched=len(matched_ev),
        excess=excess,
        dual_tot=dual_tot,
        dual_both=dual_both,
        g50_resid=g50_resid,
        n_tracks=n_tracks,
    )


# ---------------------------------------------------------------------------
# Templates & Synthetic benchmarks (Part 3 & S2b_u_collide_4ch)
# ---------------------------------------------------------------------------
def extract_clean_templates(B_pair, base_res, fs=FS, max_templates=12):
    """Extract clean 2 ms bandpassed click templates from trusted pair (0, 1)."""
    r = base_res["ref"]
    br = B_pair[r]
    t_all = base_res["t"]
    pk_all = base_res["pk"]
    amp_all = base_res["amp"]
    tracks = [(q, d) for q, d in base_res["tracks"] if len(q) >= MINTR]
    if not tracks:
        return [], 0.0, 0.0

    # Target per-channel peak amplitude matched to real tracked clicks
    all_q = np.concatenate([q for q, _ in tracks])
    win_half = int(round(0.001 * fs))  # 40 samples -> 2 ms window = 80 samples
    win_len = 2 * win_half

    # Collect isolated high-SNR clicks from tracks
    cands = []
    for sid, (q, _d) in enumerate(tracks):
        for idx in q:
            p = int(pk_all[idx])
            if p - win_half < 0 or p + win_half > len(br):
                continue
            # Require no other detection within +-15 ms
            t0 = t_all[idx]
            lo = int(np.searchsorted(t_all, t0 - 0.015, side="left"))
            hi = int(np.searchsorted(t_all, t0 + 0.015, side="right"))
            if hi - lo > 1:
                continue
            seg = br[p - win_half : p + win_half].astype(np.float64)
            pk_val = float(np.max(np.abs(seg)))
            if pk_val <= 1e-6:
                continue
            cands.append((float(amp_all[idx]), sid, seg, pk_val))

    if len(cands) < 2:
        # Relax isolation to +-6 ms if needed
        cands = []
        for sid, (q, _d) in enumerate(tracks):
            for idx in q:
                p = int(pk_all[idx])
                if p - win_half < 0 or p + win_half > len(br):
                    continue
                t0 = t_all[idx]
                lo = int(np.searchsorted(t_all, t0 - 0.006, side="left"))
                hi = int(np.searchsorted(t_all, t0 + 0.006, side="right"))
                if hi - lo > 1:
                    continue
                seg = br[p - win_half : p + win_half].astype(np.float64)
                pk_val = float(np.max(np.abs(seg)))
                if pk_val <= 1e-6:
                    continue
                cands.append((float(amp_all[idx]), sid, seg, pk_val))

    if len(cands) < 2:
        return [], 0.0, 0.0

    # Sort by descending amplitude; pick diverse templates (prefer different tracks & low cross-corr)
    cands.sort(key=lambda x: -x[0])
    taper = np.ones(win_len, dtype=np.float64)
    edge = 8
    ramp = 0.5 * (1.0 - np.cos(np.linspace(0, np.pi, edge)))
    taper[:edge] = ramp
    taper[-edge:] = ramp[::-1]

    templates = []
    used_sids = set()
    for _a, sid, seg, pk_val in cands:
        w = (seg - np.mean(seg)) * taper
        w = w / max(float(np.max(np.abs(w))), 1e-12)
        if templates:
            # Prefer low similarity with already selected templates
            corrs = [
                float(np.max(np.abs(np.correlate(w, u, mode="full"))))
                / max(float(np.linalg.norm(w) * np.linalg.norm(u)), 1e-12)
                for u in templates
            ]
            if max(corrs) > 0.75 and sid in used_sids and len(templates) >= 2:
                continue
        templates.append(w)
        used_sids.add(sid)
        if len(templates) >= max_templates:
            break

    # Compute realistic per-channel injection scales from bandpassed channels of pair (0, 1)
    # Match ~1.3x the median peak amplitude of tracked clicks (scaled per channel by channel MAD)
    pk_r = float(np.median([c[3] for c in cands]))
    mad0 = float(np.median(np.abs(B_pair[0]))) + 1e-9
    mad1 = float(np.median(np.abs(B_pair[1]))) + 1e-9
    scale_r = max(pk_r, 25.0 * (mad0 if r == 0 else mad1))
    scale0 = scale_r if r == 0 else scale_r * (mad0 / mad1)
    scale1 = scale_r if r == 1 else scale_r * (mad1 / mad0)
    return templates, scale0, scale1


def add_pulse(sig, t_s, tmpl, amp_scale, fs=FS):
    c = int(round(t_s * fs))
    hw = len(tmpl) // 2
    lo = c - hw
    hi = lo + len(tmpl)
    if lo >= 0 and hi <= len(sig):
        sig[lo:hi] += tmpl * amp_scale


def pick_safe_delay(rng, bg_delays, lo=-0.038, hi=0.038, min_abs=0.003, sep=0.0035, avoid=()):
    for _ in range(200):
        d = float(rng.uniform(lo, hi))
        if abs(d) < min_abs:
            continue
        if any(abs(d - b) <= sep for b in bg_delays):
            continue
        if any(abs(d - a) <= sep for a in avoid):
            continue
        return d
    return None


def active_bg_delays(bg_tr_info, t_lo, t_hi, ref):
    out = []
    for tr in bg_tr_info:
        if tr["t"][-1] >= t_lo and tr["t"][0] <= t_hi:
            d_r = tr["med_d"] if ref == 0 else -tr["med_d"]
            out.append(d_r)
    return out


def score_planted_1to1(planted, var_res):
    """Strict 1-to-1 scoring of planted whales; extra tracks (even at d_true) count as excess."""
    tr_info, _ct, _cd, _cs = build_canonical_table(var_res)
    ref = var_res["ref"]
    n_pl = len(planted)
    if n_pl == 0:
        return dict(n_pl=0, matched=0, excess=0)

    # Candidate 1-to-1 matches: |d_signed - d_true| <= 1.2 ms and >= max(4, ceil(0.5*n)) hits within +-2.0 ms
    cands = []
    for wi, pl in enumerate(planted):
        # Convert planted times to var_res's reference channel if ref flipped
        tw = pl["t_ch0"] if ref == 0 else pl["t_ch1"]
        dw = pl["d_signed"]
        req = max(4, math.ceil(0.50 * len(tw)))
        for ti, tr in enumerate(tr_info):
            dd = abs(tr["med_d"] - dw)
            if dd > 0.0012:
                continue
            tt = tr["t"]
            idx = np.searchsorted(tt, tw)
            hits = 0
            for k, pos in enumerate(idx):
                best = 9.0
                if pos < len(tt):
                    best = min(best, abs(tt[pos] - tw[k]))
                if pos > 0:
                    best = min(best, abs(tt[pos - 1] - tw[k]))
                if best <= 0.002:
                    hits += 1
            if hits >= req:
                cands.append((hits, -dd, wi, ti))

    cands.sort(reverse=True)
    matched_w = set()
    matched_t = set()
    for _hits, _neg_dd, wi, ti in cands:
        if wi not in matched_w and ti not in matched_t:
            matched_w.add(wi)
            matched_t.add(ti)

    # Excess: unmatched >= MINTR tracks having >= 5 clicks at a consistent lag c in [-0.015, +0.065] s
    # (within +-2.0 ms) from any planted whale's click train
    excess = 0
    for ti, tr in enumerate(tr_info):
        if ti in matched_t:
            continue
        tt = tr["t"]
        is_exc = False
        for pl in planted:
            tw = pl["t_ch0"] if ref == 0 else pl["t_ch1"]
            if tt[-1] < tw[0] - 0.02 or tt[0] > tw[-1] + 0.07:
                continue
            diffs = (tt[:, None] - tw[None, :]).ravel()
            in_win = diffs[(diffs >= -0.015) & (diffs <= 0.065)]
            if len(in_win) < MINTR:
                continue
            # Check consistent lag within +-2.0 ms
            in_win.sort()
            # Sliding window of width 0.004 s
            left = 0
            max_cnt = 0
            for right in range(len(in_win)):
                while in_win[right] - in_win[left] > 0.004:
                    left += 1
                cnt = right - left + 1
                if cnt > max_cnt:
                    max_cnt = cnt
            if max_cnt >= MINTR:
                is_exc = True
                break
        if is_exc:
            excess += 1

    return dict(n_pl=n_pl, matched=len(matched_w), excess=excess)


def run_part3_group(gid, X, B, base_res, bg_tr_info, templates, scale0, scale1, fs=FS):
    """Run all 8 Part 3 synthetic scenarios on pair (0, 1) of one trusted group."""
    dur_s = len(X[0]) / fs
    r = base_res["ref"]
    nr = 1 - r
    sr = scale0 if r == 0 else scale1
    snr = scale1 if r == 0 else scale0
    gid_seed = int(hashlib.sha256(gid.encode("utf-8")).hexdigest()[:8], 16) % 100000

    slot_starts = []
    t_cur = 1.0
    while t_cur + 3.5 < dur_s:
        slot_starts.append(t_cur)
        t_cur += 4.5

    scen_out = {}
    for scen in SCEN_NAMES:
        rng = np.random.default_rng(gid_seed * 1000 + SCEN_SEEDS[scen])
        xa = X[0].copy()
        xb = X[1].copy()
        ch = [xa, xb]
        planted = []

        for t0 in slot_starts:
            bg_d = active_bg_delays(bg_tr_info, t0 - 0.5, t0 + 4.0, r)
            ici1 = float(rng.uniform(0.18, 0.25))
            t1 = t0 + np.cumsum(np.concatenate([[0.0], rng.uniform(ici1 - 0.005, ici1 + 0.005, size=11)]))
            tmpl1 = templates[int(rng.integers(0, len(templates)))]
            tmpl2 = templates[(int(rng.integers(1, len(templates))) + int(rng.integers(0, len(templates)))) % len(templates)] if len(templates) > 1 else tmpl1
            if len(templates) >= 2:
                i1 = int(rng.integers(0, len(templates)))
                i2 = (i1 + 1 + int(rng.integers(0, len(templates) - 1))) % len(templates)
                tmpl1, tmpl2 = templates[i1], templates[i2]

            def make_pl(t_r_arr, d_r_val):
                d_s = d_r_val if r == 0 else -d_r_val
                t_c0 = t_r_arr if r == 0 else (t_r_arr + d_r_val)
                t_c1 = (t_r_arr + d_r_val) if r == 0 else t_r_arr
                return dict(t_ch0=t_c0, t_ch1=t_c1, d_signed=d_s)

            if scen == "S0_bg_only":
                d1 = pick_safe_delay(rng, bg_d)
                if d1 is not None:
                    planted.append(make_pl(t1, d1))
            elif scen == "S1a_p1_louder":
                ipi = float(rng.uniform(0.004, 0.008))
                d1 = pick_safe_delay(rng, bg_d, lo=-0.032, hi=0.032)
                if d1 is None or abs(d1 + ipi) <= 0.002 or abs(d1 - ipi) <= 0.002:
                    continue
                for tk in t1:
                    add_pulse(ch[r], tk, tmpl1, 0.80 * sr, fs)
                    add_pulse(ch[nr], tk + d1, tmpl1, 0.80 * snr, fs)
                    add_pulse(ch[r], tk + ipi, tmpl1, 1.30 * sr, fs)
                    add_pulse(ch[nr], tk + ipi + d1, tmpl1, 1.30 * snr, fs)
                planted.append(make_pl(t1 + ipi, d1))
            elif scen == "S1b_p0_louder":
                ipi = float(rng.uniform(0.004, 0.008))
                d1 = pick_safe_delay(rng, bg_d, lo=-0.032, hi=0.032)
                if d1 is None or abs(d1 + ipi) <= 0.002 or abs(d1 - ipi) <= 0.002:
                    continue
                for tk in t1:
                    add_pulse(ch[r], tk, tmpl1, 1.30 * sr, fs)
                    add_pulse(ch[nr], tk + d1, tmpl1, 1.30 * snr, fs)
                    add_pulse(ch[r], tk + ipi, tmpl1, 0.85 * sr, fs)
                    add_pulse(ch[nr], tk + ipi + d1, tmpl1, 0.85 * snr, fs)
                planted.append(make_pl(t1, d1))
            elif scen == "S1c_ref_echo":
                lag_e = float(rng.uniform(0.005, 0.025))
                amp_e = float(rng.uniform(0.7, 1.3))
                d1 = pick_safe_delay(rng, bg_d, lo=-0.028, hi=0.038)
                if d1 is None or abs(d1 - lag_e) <= 0.002 or abs(d1 - lag_e) >= 0.055:
                    continue
                for tk in t1:
                    add_pulse(ch[r], tk, tmpl1, 1.0 * sr, fs)
                    add_pulse(ch[nr], tk + d1, tmpl1, 1.0 * snr, fs)
                    add_pulse(ch[r], tk + lag_e, tmpl1, amp_e * sr, fs)
                planted.append(make_pl(t1, d1))
            elif scen == "S1d_2ch_echo":
                lag_r = float(rng.uniform(0.006, 0.028))
                dd_e = float(rng.choice([-1.0, 1.0]) * rng.uniform(0.003, 0.010))
                lag_nr = max(0.003, lag_r + dd_e)
                amp_er = float(rng.uniform(0.85, 1.25))
                amp_enr = float(rng.uniform(0.60, 0.88))
                d1 = pick_safe_delay(rng, bg_d, lo=-0.030, hi=0.030)
                if d1 is None or abs(d1 + lag_nr - lag_r) >= 0.055 or abs(d1 + lag_nr - lag_r) <= 0.002:
                    continue
                for tk in t1:
                    add_pulse(ch[r], tk, tmpl1, 1.0 * sr, fs)
                    add_pulse(ch[nr], tk + d1, tmpl1, 1.0 * snr, fs)
                    add_pulse(ch[r], tk + lag_r, tmpl1, -amp_er * sr, fs)
                    add_pulse(ch[nr], tk + d1 + lag_nr, tmpl1, -amp_enr * snr, fs)
                planted.append(make_pl(t1, d1))
            elif scen == "S2_close_2w":
                d1 = pick_safe_delay(rng, bg_d, lo=-0.035, hi=0.035)
                if d1 is None:
                    continue
                d2 = pick_safe_delay(rng, bg_d, lo=-0.035, hi=0.035, sep=0.0045, avoid=(d1,))
                if d2 is None:
                    continue
                dts = rng.uniform(0.004, 0.0105, size=12)
                # Ensure |u2 - u1| > 2 ms so this tests close arrivals, not u-collision
                if abs((d2 - d1) + float(np.median(dts))) < 0.003:
                    d2 = pick_safe_delay(rng, bg_d, lo=-0.035, hi=0.035, sep=0.005, avoid=(d1, d1 - float(np.median(dts))))
                    if d2 is None:
                        continue
                t2 = t1 + dts
                for tk in t1:
                    add_pulse(ch[r], tk, tmpl1, 1.15 * sr, fs)
                    add_pulse(ch[nr], tk + d1, tmpl1, 1.15 * snr, fs)
                for tk in t2:
                    add_pulse(ch[r], tk, tmpl2, 1.0 * sr, fs)
                    add_pulse(ch[nr], tk + d2, tmpl2, 1.0 * snr, fs)
                planted.append(make_pl(t1, d1))
                planted.append(make_pl(t2, d2))
            elif scen == "S2b_u_collide_2w":
                d1 = pick_safe_delay(rng, bg_d, lo=-0.025, hi=0.038)
                if d1 is None:
                    continue
                lag0 = float(rng.uniform(0.008, 0.020))
                d2 = d1 - lag0
                if abs(d2) < 0.003 or abs(d2) > 0.045 or any(abs(d2 - b) <= 0.0035 for b in bg_d):
                    continue
                # Independent rhythms crossing u_nr near the middle of the train, kept inside the 4.5 s slot
                ici_a = float(rng.uniform(0.16, 0.21))
                t1_c = (t0 + 0.45) + np.cumsum(np.concatenate([[0.0], rng.uniform(ici_a - 0.004, ici_a + 0.004, size=11)]))
                ici_b = ici_a + float(rng.choice([-1.0, 1.0]) * rng.uniform(0.030, 0.055))
                if ici_b < 0.13:
                    ici_b = ici_a + 0.040
                k_cross = int(rng.integers(4, 8))
                t2 = (t1_c[k_cross] + lag0) + (np.arange(12) - k_cross) * ici_b
                if t2[0] < t0 + 0.05 or t2[-1] > t0 + 3.95:
                    continue
                for tk in t1_c:
                    add_pulse(ch[r], tk, tmpl1, 1.15 * sr, fs)
                    add_pulse(ch[nr], tk + d1, tmpl1, 1.15 * snr, fs)
                for tk in t2:
                    add_pulse(ch[r], tk, tmpl2, 1.05 * sr, fs)
                    add_pulse(ch[nr], tk + d2, tmpl2, 1.05 * snr, fs)
                planted.append(make_pl(t1_c, d1))
                planted.append(make_pl(t2, d2))
            elif scen == "S3_mixed_2w":
                d1 = pick_safe_delay(rng, bg_d, lo=-0.032, hi=0.032)
                if d1 is None:
                    continue
                d2 = pick_safe_delay(rng, bg_d, lo=-0.032, hi=0.032, sep=0.006, avoid=(d1,))
                if d2 is None:
                    continue
                ici2 = float(rng.uniform(0.19, 0.27))
                if abs(ici2 - ici1) < 0.02:
                    ici2 = ici1 + 0.03
                t2 = t0 + 0.08 + np.cumsum(np.concatenate([[0.0], rng.uniform(ici2 - 0.005, ici2 + 0.005, size=11)]))
                ipi1 = float(rng.uniform(0.004, 0.008))
                ipi2 = float(rng.uniform(0.004, 0.008))
                # W1: p1 > p0 (Scenario II); W2: p0 > p1 (Scenario I)
                for tk in t1:
                    add_pulse(ch[r], tk, tmpl1, 0.80 * sr, fs)
                    add_pulse(ch[nr], tk + d1, tmpl1, 0.80 * snr, fs)
                    add_pulse(ch[r], tk + ipi1, tmpl1, 1.30 * sr, fs)
                    add_pulse(ch[nr], tk + ipi1 + d1, tmpl1, 1.30 * snr, fs)
                for tk in t2:
                    add_pulse(ch[r], tk, tmpl2, 1.30 * sr, fs)
                    add_pulse(ch[nr], tk + d2, tmpl2, 1.30 * snr, fs)
                    add_pulse(ch[r], tk + ipi2, tmpl2, 0.85 * sr, fs)
                    add_pulse(ch[nr], tk + ipi2 + d2, tmpl2, 0.85 * snr, fs)
                planted.append(make_pl(t1 + ipi1, d1))
                planted.append(make_pl(t2, d2))

        if scen == "S0_bg_only":
            ba_s, bb_s = B[0], B[1]
        else:
            ba_s, bb_s = SEP.band(ch[0], fs), SEP.band(ch[1], fs)
        vars_res, _env, _fe = run_all_variants(ba_s, bb_s, fs=fs)
        scen_out[scen] = {vn: score_planted_1to1(planted, vars_res[vn]) for vn in VARIANT_NAMES}
    return scen_out


def run_s2b_4ch_group(gid, X, B, base_res, bg_tr_info, templates, scale0, scale1, fs=FS):
    """4-channel adversarial S2b_u_collide_4ch control per plan.md Section 3.1."""
    dur_s = len(X[0]) / fs
    r = base_res["ref"]
    nr = 1 - r
    sr = scale0 if r == 0 else scale1
    snr = scale1 if r == 0 else scale0
    # Match scales for unseen channels C=2, D=3 via MAD ratio
    mad_r = float(np.median(np.abs(B[r]))) + 1e-9
    sc_C = sr * ((float(np.median(np.abs(B[2]))) + 1e-9) / mad_r)
    sc_D = sr * ((float(np.median(np.abs(B[3]))) + 1e-9) / mad_r)

    gid_seed = int(hashlib.sha256(gid.encode("utf-8")).hexdigest()[:8], 16) % 100000
    rng = np.random.default_rng(gid_seed * 1000 + SCEN_SEEDS["S2b_u_collide_4ch"])

    X_inj = [x.copy() for x in X]
    planted_w2 = []
    t_cur = 1.0
    slot_idx = 0
    while t_cur + 3.5 < dur_s:
        bg_d = active_bg_delays(bg_tr_info, t_cur - 0.5, t_cur + 4.0, r)
        ici = float(rng.uniform(0.19, 0.25))
        t1 = t_cur + np.cumsum(np.concatenate([[0.0], rng.uniform(ici - 0.005, ici + 0.005, size=11)]))
        lag0 = float(rng.uniform(0.007, 0.020))
        d1 = pick_safe_delay(rng, bg_d, lo=-0.025, hi=0.038, min_abs=0.003, sep=0.0035)
        if d1 is not None:
            d2 = d1 - lag0
            if abs(d2) >= 0.003 and abs(d2) <= 0.045 and not any(abs(d2 - b) <= 0.0035 for b in bg_d):
                # Distinct 3D (C, D) delays with |Delta d_CD| >= 8 ms and all sym targets inside [0.25, 79] ms
                mc1 = float(rng.uniform(-0.040, 0.040))
                md1 = float(rng.uniform(-0.040, 0.040))
                while any(not (0.002 < abs(x) < 0.070) for x in (mc1 - lag0, mc1, mc1 + lag0, md1 - lag0, md1, md1 + lag0)):
                    mc1 = float(rng.uniform(-0.040, 0.040))
                    md1 = float(rng.uniform(-0.040, 0.040))
                dcd1 = md1 - mc1
                mc2, md2 = 0.0, 0.0
                for _ in range(100):
                    mc2 = float(rng.uniform(-0.040, 0.040))
                    md2 = float(rng.uniform(-0.040, 0.040))
                    if abs(mc2) > 0.002 and abs(md2) > 0.002 and abs((md2 - mc2) - dcd1) >= 0.009:
                        if abs(mc2 - mc1) > 0.004 and abs(md2 - md1) > 0.004:
                            break
                if abs((md2 - mc2) - dcd1) >= 0.008:
                    i1 = int(rng.integers(0, len(templates)))
                    i2 = (i1 + 1 + int(rng.integers(0, len(templates) - 1))) % len(templates)
                    tmpl1, tmpl2 = templates[i1], templates[i2]

                    if slot_idx % 2 == 0:
                        # Louder-leader: W1 = 1.5x, W2 = 1.0x, +-0.65 ms linear lag drift
                        a1, a2 = 1.5, 1.0
                        lags_k = lag0 + np.linspace(-0.00065, 0.00065, 12)
                    else:
                        # Louder-trailer: W1 = 1.0x, W2 = 1.25x, fixed lag
                        a1, a2 = 1.0, 1.25
                        lags_k = np.full(12, lag0)

                    t2 = t1 + lags_k
                    for k in range(12):
                        add_pulse(X_inj[r], t1[k], tmpl1, a1 * sr, fs)
                        add_pulse(X_inj[nr], t1[k] + d1, tmpl1, a1 * snr, fs)
                        add_pulse(X_inj[2], t1[k] + mc1, tmpl1, a1 * sc_C, fs)
                        add_pulse(X_inj[3], t1[k] + md1, tmpl1, a1 * sc_D, fs)

                        add_pulse(X_inj[r], t2[k], tmpl2, a2 * sr, fs)
                        add_pulse(X_inj[nr], t2[k] + d2, tmpl2, a2 * snr, fs)
                        add_pulse(X_inj[2], t2[k] + mc2, tmpl2, a2 * sc_C, fs)
                        add_pulse(X_inj[3], t2[k] + md2, tmpl2, a2 * sc_D, fs)

                    d2_signed = d2 if r == 0 else -d2
                    t2_c0 = t2 if r == 0 else (t2 + d2)
                    t2_c1 = (t2 + d2) if r == 0 else t2
                    planted_w2.append(dict(t_ch0=t2_c0, t_ch1=t2_c1, d_signed=d2_signed, mode="ldr" if slot_idx % 2 == 0 else "trl"))
                    slot_idx += 1
        t_cur += 4.5

    if not planted_w2:
        return dict(n_planted=0, flagged_g50=0, D=0, F=0, U=0, placebo_plus=0)

    B_inj = [SEP.band(x, fs) for x in X_inj]
    fe_inj = run_frontend(B_inj[0], B_inj[1], fs=fs, space=SPACE)
    v0_inj = dict(
        ref=fe_inj["ref"],
        ndet=fe_inj["ndet"],
        pk=fe_inj["pk"],
        t=fe_inj["t"],
        amp=fe_inj["amp"],
        tracks=[(q, d) for q, d in SEP.drop_echoes(fe_inj["t"], fe_inj["amp"], fe_inj["mp"]) if len(q) >= MINTR],
    )
    tr_info, ct, cd, cs = build_canonical_table(v0_inj)
    n_plus = count_u_collisions(ct, cd, cs, +1)
    n_minus = count_u_collisions(ct, cd, cs, -1)
    dom_sign = +1 if n_plus >= n_minus else -1
    g50 = find_ghost_50(tr_info, dom_sign)

    # Match planted W2 trains 1-to-1 to g50 tracks
    inj_ref = v0_inj["ref"]
    cands = []
    for wi, pl in enumerate(planted_w2):
        tw = pl["t_ch0"] if inj_ref == 0 else pl["t_ch1"]
        dw = pl["d_signed"]
        req = max(4, math.ceil(0.50 * len(tw)))
        for g_sid in g50:
            tr = tr_info[g_sid]
            dd = abs(tr["med_d"] - dw)
            if dd > 0.0012:
                continue
            tt = tr["t"]
            idx = np.searchsorted(tt, tw)
            hits = 0
            for k, pos in enumerate(idx):
                best = 9.0
                if pos < len(tt):
                    best = min(best, abs(tt[pos] - tw[k]))
                if pos > 0:
                    best = min(best, abs(tt[pos - 1] - tw[k]))
                if best <= 0.002:
                    hits += 1
            if hits >= req:
                cands.append((hits, -dd, wi, g_sid))

    cands.sort(reverse=True)
    used_w, used_g = set(), set()
    matched_g_sids = []
    for _hits, _ndd, wi, g_sid in cands:
        if wi not in used_w and g_sid not in used_g:
            used_w.add(wi)
            used_g.add(g_sid)
            matched_g_sids.append(g_sid)

    if not matched_g_sids:
        return dict(n_planted=len(planted_w2), flagged_g50=0, D=0, F=0, U=0, placebo_plus=0)

    # Compute GCC-PHAT curves on unseen (2, 3) for involved tracks
    need_pks = set()
    for g_sid in matched_g_sids:
        p_sid = g50[g_sid]["primary"]
        for p in tr_info[g_sid]["pk"]:
            need_pks.add(int(p))
        for p in tr_info[p_sid]["pk"]:
            need_pks.add(int(p))
    r_ch = 0 if inj_ref == 0 else 1
    curC, lags = gcc_phat_batch(B_inj[r_ch], B_inj[2], sorted(need_pks), fs=fs, maxlag=MAXLAG_4CH)
    curD, _ = gcc_phat_batch(B_inj[r_ch], B_inj[3], sorted(need_pks), fs=fs, maxlag=MAXLAG_4CH)

    cnt = dict(n_planted=len(planted_w2), flagged_g50=len(matched_g_sids), D=0, F=0, U=0, placebo_plus=0)
    for g_sid in matched_g_sids:
        p_sid = g50[g_sid]["primary"]
        matches = matched_clicks_pair(tr_info[p_sid], tr_info[g_sid], dom_sign)
        cls = classify_3d_sym(tr_info[p_sid], tr_info[g_sid], matches, curC, curD, lags, B_inj[2], B_inj[3], fs=fs)
        cnt[cls["label"]] += 1
        if cls["placebo_plus"]:
            cnt["placebo_plus"] += 1
    return cnt


# ---------------------------------------------------------------------------
# Per-group worker
# ---------------------------------------------------------------------------
def process_group(args_tuple):
    group, audio_dir_str, expected_digests = args_tuple
    audio_dir = Path(audio_dir_str)
    X, n_samp = verify_and_load_group(group, audio_dir, expected_digests)
    dur_s = n_samp / FS
    B = [SEP.band(x, FS) for x in X]

    pair_defs = [((0, 1), (2, 3), "1-2"), ((2, 3), (0, 1), "3-4")]
    pair_results = []
    base_res_by_pidx = {}
    tr_info_by_pidx = {}

    for pidx, oidx, plabel in pair_defs:
        a, b = pidx
        C, D = oidx
        # Run all 7 variants on pidx
        vars_res, env_nr, _fe = run_all_variants(B[a], B[b], fs=FS)
        v0 = vars_res["V0_base"]
        base_res_by_pidx[pidx] = v0

        # Trust gate on raw X[a], X[b]
        tg = evaluate_trust_gate(X[a], X[b], v0, fs=FS)

        # Part 1: exact T-2952 quantities on V0_base
        tr_info, ct, cd, cs = build_canonical_table(v0)
        tr_info_by_pidx[pidx] = tr_info
        n_plus = count_u_collisions(ct, cd, cs, +1)
        n_minus = count_u_collisions(ct, cd, cs, -1)
        dom_sign = +1 if n_plus >= n_minus else -1
        inferred_ref = 0 if dom_sign == +1 else 1
        ref_match = (inferred_ref == v0["ref"])
        n_dom = n_plus if dom_sign == +1 else n_minus
        n_opp = n_minus if dom_sign == +1 else n_plus
        n_ctrl = delay_rotation_control(tr_info, ct, cd, cs, dom_sign)

        g50 = find_ghost_50(tr_info, dom_sign, reverse_time=False)
        opp_g50 = find_ghost_50(tr_info, -dom_sign, reverse_time=False)
        trev_g50 = find_ghost_50(tr_info, dom_sign, reverse_time=True)

        louder_50 = sum(1 for g, info in g50.items() if tr_info[g]["med_lvl"] > tr_info[info["primary"]]["med_lvl"])

        # Compute GCC-PHAT curves on unseen (C, D) for all tracked clicks of this pair
        r_ch = a if v0["ref"] == 0 else b
        all_pks = sorted({int(p) for tr in tr_info for p in tr["pk"]})
        curC, lags = gcc_phat_batch(B[r_ch], B[C], all_pks, fs=FS, maxlag=MAXLAG_4CH)
        curD, _ = gcc_phat_batch(B[r_ch], B[D], all_pks, fs=FS, maxlag=MAXLAG_4CH)

        g50_cls = []
        mech_counts = dict(pre_pulse=0, post_p1=0, ref_only_multipath=0)
        for g, info in g50.items():
            p = info["primary"]
            matches = matched_clicks_pair(tr_info[p], tr_info[g], dom_sign)
            mech = classify_nr_mechanism(env_nr, matches, fs=FS)
            mech_counts[mech] += 1
            cls = classify_3d_sym(tr_info[p], tr_info[g], matches, curC, curD, lags, B[C], B[D], fs=FS)
            g50_cls.append(cls)

        ctrl_all, ctrl_3d = find_non_g50_controls(tr_info, set(g50.keys()), dom_sign, curC, curD, lags, B[C], B[D], fs=FS)

        # Part 2: Fixed independent cross-pair catalog from oidx onto pidx
        catalog = build_cross_pair_catalog(B, oidx, pidx, fs=FS)
        part2_scores = {vn: evaluate_catalog_variant(catalog, vars_res[vn]) for vn in VARIANT_NAMES}

        pair_results.append(
            dict(
                gid=group["gid"],
                date=group["date"],
                tape=group["tape"],
                plabel=plabel,
                dur_s=dur_s,
                ref=v0["ref"],
                inferred_ref=inferred_ref,
                ref_match=ref_match,
                trusted=tg["trusted"],
                given=tg["given"],
                shifted=tg["shifted"],
                n_tracks=len(tr_info),
                n_dom=n_dom,
                n_opp=n_opp,
                n_ctrl=n_ctrl,
                g50_n=len(g50),
                opp_g50_n=len(opp_g50),
                trev_g50_n=len(trev_g50),
                louder_50=louder_50,
                mech=mech_counts,
                g50_cls=g50_cls,
                ctrl_all=ctrl_all,
                ctrl_3d=ctrl_3d,
                part2=part2_scores,
            )
        )

    # Part 3 & S2b_u_collide_4ch on groups where pair (1, 2) is trusted and yields >= 2 templates
    p12_res = pair_results[0]
    part3 = None
    s2b_4ch = None
    n_templates = 0
    if p12_res["trusted"]:
        templates, sc0, sc1 = extract_clean_templates((B[0], B[1]), base_res_by_pidx[(0, 1)], fs=FS)
        n_templates = len(templates)
        if n_templates >= 2:
            part3 = run_part3_group(
                group["gid"], X, B, base_res_by_pidx[(0, 1)], tr_info_by_pidx[(0, 1)], templates, sc0, sc1, fs=FS
            )
            s2b_4ch = run_s2b_4ch_group(
                group["gid"], X, B, base_res_by_pidx[(0, 1)], tr_info_by_pidx[(0, 1)], templates, sc0, sc1, fs=FS
            )

    return dict(
        gid=group["gid"],
        date=group["date"],
        tape=group["tape"],
        dur_s=dur_s,
        pairs=pair_results,
        n_templates=n_templates,
        part3=part3,
        s2b_4ch=s2b_4ch,
    )


# ---------------------------------------------------------------------------
# Aggregation & Reporting
# ---------------------------------------------------------------------------
def aggregate_part1(pairs):
    n_pairs = len(pairs)
    ref_ok_all = sum(1 for p in pairs if p["ref_match"])
    nd10 = [p for p in pairs if p["n_dom"] >= 10]
    ref_ok_10 = sum(1 for p in nd10 if p["ref_match"])

    n_tracks = sum(p["n_tracks"] for p in pairs)
    n_dom = sum(p["n_dom"] for p in pairs)
    n_opp = sum(p["n_opp"] for p in pairs)
    n_ctrl = sum(p["n_ctrl"] for p in pairs)
    r_asym = n_dom / max(1, n_opp)
    r_ctrl = n_dom / max(1.0, n_ctrl)

    g50 = sum(p["g50_n"] for p in pairs)
    opp_g50 = sum(p["opp_g50_n"] for p in pairs)
    trev_g50 = sum(p["trev_g50_n"] for p in pairs)
    louder_50 = sum(p["louder_50"] for p in pairs)

    all_cls = [c for p in pairs for c in p["g50_cls"]]
    D = sum(1 for c in all_cls if c["label"] == "D")
    F = sum(1 for c in all_cls if c["label"] == "F")
    U = sum(1 for c in all_cls if c["label"] == "U")
    sym_elig = sum(1 for c in all_cls if c["m_sym"] >= 3)
    pl_plus = sum(1 for c in all_cls if c["placebo_plus"])
    zero_sh = sum(1 for c in all_cls if c["zero_shift"])
    d_top1 = sum(1 for c in all_cls if c["d_top1"])
    pl_top1 = sum(1 for c in all_cls if c["placebo_top1"])

    mech = {k: sum(p["mech"][k] for p in pairs) for k in ("pre_pulse", "post_p1", "ref_only_multipath")}

    ctrl_all = [c for p in pairs for c in p["ctrl_all"]]
    ctrl_3d = [c for p in pairs for c in p["ctrl_3d"]]

    # Per-date aggregation for date-equal weighting and LODO
    by_date = {}
    for p in pairs:
        by_date.setdefault(p["date"], []).append(p)
    date_stats = []
    for d in sorted(by_date.keys()):
        ps = by_date[d]
        cls_d = [c for p in ps for c in p["g50_cls"]]
        nd = len(cls_d)
        dd = sum(1 for c in cls_d if c["label"] == "D")
        fd = sum(1 for c in cls_d if c["label"] == "F")
        ud = sum(1 for c in cls_d if c["label"] == "U")
        pld = sum(1 for c in cls_d if c["placebo_plus"])
        date_stats.append(
            dict(
                date=d,
                n_pairs=len(ps),
                n_tracks=sum(p["n_tracks"] for p in ps),
                g50=nd,
                D=dd,
                F=fd,
                U=ud,
                pl_plus=pld,
                net_pp=(100.0 * (dd - pld) / nd) if nd > 0 else None,
            )
        )

    valid_dates = [ds for ds in date_stats if ds["g50"] > 0]
    deq_net = float(np.mean([ds["net_pp"] for ds in valid_dates])) if valid_dates else float("nan")
    pooled_net = (100.0 * (D - pl_plus) / g50) if g50 > 0 else float("nan")

    lodo_deq = []
    lodo_pooled = []
    if len(valid_dates) >= 2:
        for drop_i in range(len(valid_dates)):
            rem = [ds for i, ds in enumerate(valid_dates) if i != drop_i]
            lodo_deq.append(float(np.mean([ds["net_pp"] for ds in rem])))
            rem_n = sum(ds["g50"] for ds in rem)
            rem_d = sum(ds["D"] for ds in rem)
            rem_p = sum(ds["pl_plus"] for ds in rem)
            lodo_pooled.append(100.0 * (rem_d - rem_p) / rem_n)

    dates_d_gt_pl = sum(1 for ds in valid_dates if ds["D"] > ds["pl_plus"])

    return dict(
        n_pairs=n_pairs,
        ref_ok_all=ref_ok_all,
        n_nd10=len(nd10),
        ref_ok_10=ref_ok_10,
        n_tracks=n_tracks,
        n_dom=n_dom,
        n_opp=n_opp,
        n_ctrl=n_ctrl,
        r_asym=r_asym,
        r_ctrl=r_ctrl,
        g50=g50,
        opp_g50=opp_g50,
        trev_g50=trev_g50,
        louder_50=louder_50,
        D=D,
        F=F,
        U=U,
        sym_elig=sym_elig,
        pl_plus=pl_plus,
        zero_sh=zero_sh,
        d_top1=d_top1,
        pl_top1=pl_top1,
        mech=mech,
        ctrl_all=dict(
            n=len(ctrl_all),
            D=sum(1 for c in ctrl_all if c["label"] == "D"),
            F=sum(1 for c in ctrl_all if c["label"] == "F"),
            U=sum(1 for c in ctrl_all if c["label"] == "U"),
            pl=sum(1 for c in ctrl_all if c["placebo_plus"]),
        ),
        ctrl_3d=dict(
            n=len(ctrl_3d),
            D=sum(1 for c in ctrl_3d if c["label"] == "D"),
            F=sum(1 for c in ctrl_3d if c["label"] == "F"),
            U=sum(1 for c in ctrl_3d if c["label"] == "U"),
            pl=sum(1 for c in ctrl_3d if c["placebo_plus"]),
        ),
        date_stats=date_stats,
        n_dates_g50=len(valid_dates),
        dates_d_gt_pl=dates_d_gt_pl,
        deq_net_pp=deq_net,
        pooled_net_pp=pooled_net,
        lodo_deq=(min(lodo_deq), max(lodo_deq)) if lodo_deq else (float("nan"), float("nan")),
        lodo_pooled=(min(lodo_pooled), max(lodo_pooled)) if lodo_pooled else (float("nan"), float("nan")),
    )


def aggregate_part2(pairs):
    by_date = {}
    for p in pairs:
        by_date.setdefault(p["date"], []).append(p)
    dates = sorted(by_date.keys())

    out = {}
    for vn in VARIANT_NAMES:
        n_ev = sum(p["part2"][vn]["n_ev"] for p in pairs)
        matched = sum(p["part2"][vn]["matched"] for p in pairs)
        excess = sum(p["part2"][vn]["excess"] for p in pairs)
        dual_tot = sum(p["part2"][vn]["dual_tot"] for p in pairs)
        dual_both = sum(p["part2"][vn]["dual_both"] for p in pairs)
        g50_r = sum(p["part2"][vn]["g50_resid"] for p in pairs)
        n_tr = sum(p["part2"][vn]["n_tracks"] for p in pairs)

        cov_d, exc_d, dual_d = [], [], []
        for d in dates:
            ps = by_date[d]
            ev_d = sum(p["part2"][vn]["n_ev"] for p in ps)
            if ev_d > 0:
                m_d = sum(p["part2"][vn]["matched"] for p in ps)
                x_d = sum(p["part2"][vn]["excess"] for p in ps)
                cov_d.append(100.0 * m_d / ev_d)
                exc_d.append(100.0 * x_d / ev_d)
            dt_d = sum(p["part2"][vn]["dual_tot"] for p in ps)
            if dt_d > 0:
                db_d = sum(p["part2"][vn]["dual_both"] for p in ps)
                dual_d.append(100.0 * db_d / dt_d)

        out[vn] = dict(
            n_ev=n_ev,
            matched=matched,
            cov_pool=(100.0 * matched / n_ev) if n_ev > 0 else float("nan"),
            cov_deq=float(np.mean(cov_d)) if cov_d else float("nan"),
            excess=excess,
            exc100_pool=(100.0 * excess / n_ev) if n_ev > 0 else float("nan"),
            exc100_deq=float(np.mean(exc_d)) if exc_d else float("nan"),
            dual_tot=dual_tot,
            dual_both=dual_both,
            dual_pool=(100.0 * dual_both / dual_tot) if dual_tot > 0 else float("nan"),
            dual_deq=float(np.mean(dual_d)) if dual_d else float("nan"),
            g50_resid=g50_r,
            n_tracks=n_tr,
        )
    return out


def pct(num, den):
    return (100.0 * num / den) if den > 0 else 0.0


def print_part1_stratum(title, agg):
    print(f"\n--- Part 1 Stratum: {title} (pairs={agg['n_pairs']}, tracks={agg['n_tracks']}) ---")
    print(
        f"  ref_match(all): {agg['ref_ok_all']}/{agg['n_pairs']} ({pct(agg['ref_ok_all'], agg['n_pairs']):.1f}%) | "
        f"ref_match(N_dom>=10): {agg['ref_ok_10']}/{agg['n_nd10']} ({pct(agg['ref_ok_10'], agg['n_nd10']):.1f}%)"
    )
    print(
        f"  N_dom={agg['n_dom']}, N_opp={agg['n_opp']}, R_asym={agg['r_asym']:.2f}x | "
        f"N_ctrl={agg['n_ctrl']:.1f}, R_ctrl={agg['r_ctrl']:.2f}x"
    )
    g = agg["g50"]
    print(
        f"  g50={g}/{agg['n_tracks']} ({pct(g, agg['n_tracks']):.1f}%) | "
        f"opp_g50={agg['opp_g50']} | trev_g50={agg['trev_g50']} | "
        f"louder_50={agg['louder_50']}/{g} ({pct(agg['louder_50'], g):.1f}%)"
    )
    fdp_lo = pct(agg["F"], g)
    fdp_hi = pct(agg["F"] + agg["U"], g)
    print(
        f"  D/F/U (N={g}, D+F+U={agg['D']+agg['F']+agg['U']}): "
        f"D={agg['D']} ({pct(agg['D'], g):.1f}% of all, {pct(agg['D'], agg['sym_elig']):.1f}% of {agg['sym_elig']} sym-elig), "
        f"F={agg['F']} ({pct(agg['F'], g):.1f}%), U={agg['U']} ({pct(agg['U'], g):.1f}%), "
        f"bounded FDP=[{fdp_lo:.1f}%, {fdp_hi:.1f}%]"
    )
    print(
        f"  placebo_plus={agg['pl_plus']}/{g} ({pct(agg['pl_plus'], g):.1f}%) | "
        f"zero_shift={agg['zero_sh']}/{g} ({pct(agg['zero_sh'], g):.1f}%) | "
        f"D_top1={agg['d_top1']} vs placebo_top1={agg['pl_top1']}"
    )
    m = agg["mech"]
    print(
        f"  non-ref mechanism (n={g}): pre_pulse={m['pre_pulse']} ({pct(m['pre_pulse'], g):.1f}%), "
        f"post_p1={m['post_p1']} ({pct(m['post_p1'], g):.1f}%), "
        f"ref_only_multipath={m['ref_only_multipath']} ({pct(m['ref_only_multipath'], g):.1f}%)"
    )
    c3 = agg["ctrl_3d"]
    ca = agg["ctrl_all"]
    print(
        f"  real distinct-3D non-g50 2-whale control (n={c3['n']}): "
        f"D={c3['D']} ({pct(c3['D'], c3['n']):.1f}%), F={c3['F']} ({pct(c3['F'], c3['n']):.1f}%), "
        f"U={c3['U']} ({pct(c3['U'], c3['n']):.1f}%), pl+={c3['pl']}"
    )
    print(
        f"  all overlapping non-g50 pairs (n={ca['n']}): "
        f"D={ca['D']} ({pct(ca['D'], ca['n']):.1f}%), F={ca['F']} ({pct(ca['F'], ca['n']):.1f}%), "
        f"U={ca['U']} ({pct(ca['U'], ca['n']):.1f}%), pl+={ca['pl']}"
    )
    print(
        f"  net (D - pl+)/N: pooled={agg['pooled_net_pp']:+.1f} pp, "
        f"date-equal={agg['deq_net_pp']:+.1f} pp (dates D>pl+: {agg['dates_d_gt_pl']}/{agg['n_dates_g50']}), "
        f"LODO date-equal=[{agg['lodo_deq'][0]:+.1f}, {agg['lodo_deq'][1]:+.1f}] pp, "
        f"LODO pooled=[{agg['lodo_pooled'][0]:+.1f}, {agg['lodo_pooled'][1]:+.1f}] pp"
    )
    print("  per-date breakdown:")
    for ds in agg["date_stats"]:
        net_s = f"{ds['net_pp']:+.1f} pp" if ds["net_pp"] is not None else "n/a"
        print(
            f"    {ds['date']}: pairs={ds['n_pairs']}, tracks={ds['n_tracks']}, "
            f"g50={ds['g50']}, D={ds['D']}, F={ds['F']}, U={ds['U']}, pl+={ds['pl_plus']}, net={net_s}"
        )


def main():
    parser = argparse.ArgumentParser(description="Independent blind recount for Watkins S63W waveform validation")
    parser.add_argument("--audio-dir", required=True, help="Directory containing verified FLAC files")
    parser.add_argument("--role", default="scoring", choices=("scoring", "development"))
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()

    t_start = time.time()
    audio_dir = Path(args.audio_dir)
    digests = parse_sha256_manifest(SHA_PATH)
    groups = parse_groups(GROUPS_PATH, role=args.role)

    # Pre-verify all expected FLAC digests before processing
    n_files = 0
    for g in groups:
        for fname in g["files"]:
            fpath = audio_dir / fname
            if not fpath.is_file():
                raise FileNotFoundError(f"Missing required FLAC: {fname}")
            got = sha256_file(fpath)
            exp = digests[fname]
            if got != exp:
                raise ValueError(f"SHA-256 mismatch for {fname}")
            n_files += 1

    print("==========================================================================")
    print("BLIND INDEPENDENT RECOUNT: Watkins S63W 4-Channel Waveform Validation")
    print("==========================================================================")
    print(f"role={args.role}, groups={len(groups)}, verified_flacs={n_files}/{n_files} (SHA-256 PASS), workers={args.workers}")

    tasks = [(g, str(audio_dir), digests) for g in groups]
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            group_results = list(ex.map(process_group, tasks))
    else:
        group_results = [process_group(t) for t in tasks]

    total_min = sum(g["dur_s"] for g in group_results) / 60.0
    all_pairs = [p for g in group_results for p in g["pairs"]]
    trusted_pairs = [p for p in all_pairs if p["trusted"]]
    new_dates_pairs = [p for p in trusted_pairs if p["date"] not in DATES_2762]
    no_95001_pairs = [p for p in trusted_pairs if p["date"] != DATE_NOISY_95001]

    print(f"total_duration={total_min:.2f} min, total_pairs={len(all_pairs)}, trusted_pairs={len(trusted_pairs)}")

    # -----------------------------------------------------------------------
    # Trust Gate Table (all 46 scoring pairs)
    # -----------------------------------------------------------------------
    print("\n==========================================================================")
    print("TRUST GATE TABLE (all pairs, unchanged V0_base)")
    print("==========================================================================")
    print(f"{'gid':8s} {'date':11s} {'pair':4s} {'trusted':7s} {'given':7s} {'shifted':7s} {'ref':3s} {'inf':3s} {'tr':4s} {'N_dom':6s} {'N_opp':5s} g50")
    for p in all_pairs:
        tr_s = "yes" if p["trusted"] else "no"
        print(
            f"{p['gid']:8s} {p['date']:11s} {p['plabel']:4s} {tr_s:7s} "
            f"{p['given']:7.4f} {p['shifted']:7.4f} {p['ref']:3d} {p['inferred_ref']:3d} "
            f"{p['n_tracks']:4d} {p['n_dom']:6d} {p['n_opp']:5d} {p['g50_n']:4d}"
        )

    # -----------------------------------------------------------------------
    # Part 1: Physical 4-Channel Validation
    # -----------------------------------------------------------------------
    print("\n==========================================================================")
    print("PART 1: PHYSICAL 4-CHANNEL VALIDATION OF T-2952")
    print("==========================================================================")
    p1_primary = aggregate_part1(trusted_pairs)
    p1_all = aggregate_part1(all_pairs)
    p1_new4 = aggregate_part1(new_dates_pairs)
    p1_no95 = aggregate_part1(no_95001_pairs)

    print_part1_stratum("Primary (trusted=yes)", p1_primary)
    print_part1_stratum("Sensitivity 1 (all pairs)", p1_all)
    print_part1_stratum("Sensitivity 2 (4 new dates disjoint from #2762, trusted=yes)", p1_new4)
    print_part1_stratum("Sensitivity 3 (excluding 27-Apr-1995, trusted=yes)", p1_no95)

    # 4-channel adversarial S2b_u_collide_4ch control
    s2b_groups = [g for g in group_results if g["s2b_4ch"] is not None]
    s2b_tot = dict(
        n_groups=len(s2b_groups),
        n_planted=sum(g["s2b_4ch"]["n_planted"] for g in s2b_groups),
        flagged_g50=sum(g["s2b_4ch"]["flagged_g50"] for g in s2b_groups),
        D=sum(g["s2b_4ch"]["D"] for g in s2b_groups),
        F=sum(g["s2b_4ch"]["F"] for g in s2b_groups),
        U=sum(g["s2b_4ch"]["U"] for g in s2b_groups),
        placebo_plus=sum(g["s2b_4ch"]["placebo_plus"] for g in s2b_groups),
    )
    print("\n--- 4-Channel Adversarial Control: S2b_u_collide_4ch ---")
    fg = s2b_tot["flagged_g50"]
    print(
        f"  groups={s2b_tot['n_groups']}, planted_W2={s2b_tot['n_planted']}, W2_flagged_g50={fg}, "
        f"D={s2b_tot['D']} ({pct(s2b_tot['D'], fg):.2f}%), "
        f"F={s2b_tot['F']} ({pct(s2b_tot['F'], fg):.2f}%), "
        f"U={s2b_tot['U']} ({pct(s2b_tot['U'], fg):.2f}%), "
        f"pl+={s2b_tot['placebo_plus']}"
    )

    # -----------------------------------------------------------------------
    # Part 2: Non-Circular Fixed Independent Cross-Pair Catalog
    # -----------------------------------------------------------------------
    print("\n==========================================================================")
    print("PART 2: FIXED INDEPENDENT CROSS-PAIR CATALOG (Primary trusted=yes)")
    print("==========================================================================")
    p2_primary = aggregate_part2(trusted_pairs)
    v0_p2 = p2_primary["V0_base"]
    print(f"catalog_events={v0_p2['n_ev']}, dual_source_pairs={v0_p2['dual_tot']}")
    print(
        f"{'variant':14s} {'cov_pool':8s} {'cov_deq':8s} {'exc_pool':8s} {'exc_deq':8s} "
        f"{'dual_pl':8s} {'dual_dq':8s} g50_res"
    )
    for vn in VARIANT_NAMES:
        r = p2_primary[vn]
        print(
            f"{vn:14s} {r['cov_pool']:7.2f}% {r['cov_deq']:7.2f}% "
            f"{r['exc100_pool']:8.2f} {r['exc100_deq']:8.2f} "
            f"{r['dual_pool']:7.2f}% {r['dual_deq']:7.2f}% "
            f"{r['g50_resid']:4d}/{r['n_tracks']}"
        )

    v3_p2 = p2_primary["V3_uwave_echo"]
    p2_cov_drop_pool = v0_p2["cov_pool"] - v3_p2["cov_pool"]
    p2_cov_drop_deq = v0_p2["cov_deq"] - v3_p2["cov_deq"]
    p2_exc_red_pool = 100.0 * (v0_p2["exc100_pool"] - v3_p2["exc100_pool"]) / max(v0_p2["exc100_pool"], 1e-12)
    p2_exc_red_deq = 100.0 * (v0_p2["exc100_deq"] - v3_p2["exc100_deq"]) / max(v0_p2["exc100_deq"], 1e-12)
    print(
        f"\n  V3_uwave_echo vs V0_base: "
        f"cov_drop pooled={p2_cov_drop_pool:+.2f} pp, deq={p2_cov_drop_deq:+.2f} pp | "
        f"exc/100 reduction pooled={p2_exc_red_pool:.1f}%, deq={p2_exc_red_deq:.1f}%"
    )

    # Also print Part 2 sensitivity strata briefly
    for st_name, st_pairs in [
        ("Sensitivity 1 (all pairs)", all_pairs),
        ("Sensitivity 2 (4 new dates, trusted=yes)", new_dates_pairs),
        ("Sensitivity 3 (excl 27-Apr-1995, trusted=yes)", no_95001_pairs),
    ]:
        p2s = aggregate_part2(st_pairs)
        s0, s3 = p2s["V0_base"], p2s["V3_uwave_echo"]
        er_p = 100.0 * (s0["exc100_pool"] - s3["exc100_pool"]) / max(s0["exc100_pool"], 1e-12)
        er_d = 100.0 * (s0["exc100_deq"] - s3["exc100_deq"]) / max(s0["exc100_deq"], 1e-12)
        print(
            f"  [{st_name}, n_ev={s0['n_ev']}]: "
            f"V0 cov={s0['cov_pool']:.1f}% (deq {s0['cov_deq']:.1f}%), exc/100={s0['exc100_pool']:.1f} (deq {s0['exc100_deq']:.1f}) -> "
            f"V3 cov={s3['cov_pool']:.1f}% (deq {s3['cov_deq']:.1f}%), exc/100={s3['exc100_pool']:.1f} (deq {s3['exc100_deq']:.1f}, "
            f"red {er_p:.1f}% pool / {er_d:.1f}% deq), g50_res={s3['g50_resid']}/{s3['n_tracks']}"
        )

    # -----------------------------------------------------------------------
    # Part 3: Controlled 1-to-1 Synthetic Benchmark
    # -----------------------------------------------------------------------
    print("\n==========================================================================")
    print("PART 3: CONTROLLED 1-TO-1 SYNTHETIC BENCHMARK")
    print("==========================================================================")
    p3_groups = [g for g in group_results if g["part3"] is not None]
    print(f"trusted_template_groups={len(p3_groups)}")

    p3_agg = {sc: {} for sc in SCEN_NAMES}
    for sc in SCEN_NAMES:
        for vn in VARIANT_NAMES:
            n_pl = sum(g["part3"][sc][vn]["n_pl"] for g in p3_groups)
            m = sum(g["part3"][sc][vn]["matched"] for g in p3_groups)
            e = sum(g["part3"][sc][vn]["excess"] for g in p3_groups)
            p3_agg[sc][vn] = dict(n_pl=n_pl, matched=m, recall=pct(m, n_pl), excess=e)

    for sc in SCEN_NAMES:
        b = p3_agg[sc]["V0_base"]
        print(f"\n  Scenario: {sc} (planted={b['n_pl']})")
        print(f"    {'variant':14s} {'matched':10s} {'recall':8s} {'d_rec_pp':9s} {'excess':7s} exc_red")
        for vn in VARIANT_NAMES:
            r = p3_agg[sc][vn]
            d_rec = r["recall"] - b["recall"]
            exc_red = 100.0 * (b["excess"] - r["excess"]) / b["excess"] if b["excess"] > 0 else 0.0
            print(
                f"    {vn:14s} {r['matched']:4d}/{r['n_pl']:<5d} {r['recall']:7.2f}% "
                f"{d_rec:+8.2f} {r['excess']:7d} {exc_red:+8.1f}%"
            )

    # -----------------------------------------------------------------------
    # Pre-registered Claim 1 and Claim 2 Verdicts (Section 5)
    # -----------------------------------------------------------------------
    print("\n==========================================================================")
    print("PRE-REGISTERED VERDICTS (plan.md Section 5)")
    print("==========================================================================")

    # Claim 1
    c1_inconc = (
        p1_primary["g50"] == 0
        or p1_primary["n_dates_g50"] == 0
        or p1_primary["n_nd10"] == 0
        or s2b_tot["flagged_g50"] == 0
    )
    if c1_inconc:
        c1_verdict = "INCONCLUSIVE"
        c1_checks = []
    else:
        ref_pct_10 = pct(p1_primary["ref_ok_10"], p1_primary["n_nd10"])
        pl_rate = pct(p1_primary["pl_plus"], p1_primary["g50"])
        s2b_false_d = pct(s2b_tot["D"], s2b_tot["flagged_g50"])
        req_dates = math.ceil(0.75 * p1_primary["n_dates_g50"])
        c1_checks = [
            ("1. ref_match(N_dom>=10) >= 90.0%", ref_pct_10 >= 90.0, f"{ref_pct_10:.1f}%"),
            (
                "2. R_asym >= 5.0 AND R_ctrl >= 3.0",
                (p1_primary["r_asym"] >= 5.0) and (p1_primary["r_ctrl"] >= 3.0),
                f"R_asym={p1_primary['r_asym']:.2f}x, R_ctrl={p1_primary['r_ctrl']:.2f}x",
            ),
            (
                "3. (D - pl+)/N >= 35.0 pp (both deq & pooled)",
                (p1_primary["deq_net_pp"] >= 35.0) and (p1_primary["pooled_net_pp"] >= 35.0),
                f"deq={p1_primary['deq_net_pp']:+.1f} pp, pooled={p1_primary['pooled_net_pp']:+.1f} pp",
            ),
            ("4. placebo_plus / N <= 5.0%", pl_rate <= 5.0, f"{pl_rate:.2f}%"),
            ("5. S2b_u_collide_4ch false-D <= 5.0%", s2b_false_d <= 5.0, f"{s2b_false_d:.2f}%"),
            (
                f"6. dates(D > pl+) >= ceil(0.75*{p1_primary['n_dates_g50']})={req_dates}",
                p1_primary["dates_d_gt_pl"] >= req_dates,
                f"{p1_primary['dates_d_gt_pl']}/{p1_primary['n_dates_g50']}",
            ),
        ]
        c1_verdict = "PASS" if all(ok for _, ok, _ in c1_checks) else "FAIL"

    print(f"\nClaim 1 (Physical 4-Channel Validation of T-2952): {c1_verdict}")
    for desc, ok, val in c1_checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {desc} -> {val}")

    # Claim 2
    c2_inconc = (v0_p2["n_ev"] == 0) or (len(p3_groups) == 0)
    if c2_inconc:
        c2_verdict = "INCONCLUSIVE"
        c2_checks = []
    else:
        def p3_metrics(sc):
            b = p3_agg[sc]["V0_base"]
            v = p3_agg[sc]["V3_uwave_echo"]
            rec_drop = b["recall"] - v["recall"]
            exc_red = 100.0 * (b["excess"] - v["excess"]) / b["excess"] if b["excess"] > 0 else 0.0
            return rec_drop, exc_red, v["recall"], v["excess"]

        s0_v3 = p3_agg["S0_bg_only"]["V3_uwave_echo"]
        s1a_rd, s1a_er, _, _ = p3_metrics("S1a_p1_louder")
        s1c_rd, s1c_er, _, _ = p3_metrics("S1c_ref_echo")
        s1d_rd, s1d_er, _, _ = p3_metrics("S1d_2ch_echo")
        s3_rd, s3_er, _, _ = p3_metrics("S3_mixed_2w")
        s2_rd, _, _, _ = p3_metrics("S2_close_2w")
        s2b_rd, _, _, _ = p3_metrics("S2b_u_collide_2w")

        v4_s2_drop = p3_agg["S2_close_2w"]["V0_base"]["recall"] - p3_agg["S2_close_2w"]["V4_refract12"]["recall"]

        c2_checks = [
            (
                "1. Part 2 cov_drop <= 3.0 pp AND exc_red >= 35.0% (both deq & pooled)",
                (p2_cov_drop_pool <= 3.0)
                and (p2_cov_drop_deq <= 3.0)
                and (p2_exc_red_pool >= 35.0)
                and (p2_exc_red_deq >= 35.0),
                f"cov_drop={p2_cov_drop_pool:+.2f}/{p2_cov_drop_deq:+.2f} pp, exc_red={p2_exc_red_pool:.1f}/{p2_exc_red_deq:.1f}%",
            ),
            (
                "2. Part 3 S0_bg_only recall <= 0.5% AND excess <= 2",
                (s0_v3["recall"] <= 0.5) and (s0_v3["excess"] <= 2),
                f"recall={s0_v3['recall']:.2f}%, excess={s0_v3['excess']}",
            ),
            (
                "3a. S1a_p1_louder rec_drop <= 3.0 pp AND exc_red >= 60.0%",
                (s1a_rd <= 3.0) and (s1a_er >= 60.0),
                f"rec_drop={s1a_rd:+.2f} pp, exc_red={s1a_er:.1f}%",
            ),
            (
                "3b. S1c_ref_echo rec_drop <= 3.0 pp AND exc_red >= 75.0%",
                (s1c_rd <= 3.0) and (s1c_er >= 75.0),
                f"rec_drop={s1c_rd:+.2f} pp, exc_red={s1c_er:.1f}%",
            ),
            (
                "3c. S1d_2ch_echo rec_drop <= 3.0 pp AND exc_red >= 35.0%",
                (s1d_rd <= 3.0) and (s1d_er >= 35.0),
                f"rec_drop={s1d_rd:+.2f} pp, exc_red={s1d_er:.1f}%",
            ),
            (
                "3d. S3_mixed_2w rec_drop <= 4.0 pp AND exc_red >= 50.0%",
                (s3_rd <= 4.0) and (s3_er >= 50.0),
                f"rec_drop={s3_rd:+.2f} pp, exc_red={s3_er:.1f}%",
            ),
            ("4a. S2_close_2w rec_drop <= 4.0 pp", s2_rd <= 4.0, f"rec_drop={s2_rd:+.2f} pp"),
            ("4b. S2b_u_collide_2w rec_drop <= 3.0 pp", s2b_rd <= 3.0, f"rec_drop={s2b_rd:+.2f} pp"),
        ]
        c2_verdict = "PASS" if all(ok for _, ok, _ in c2_checks) else "FAIL"

    print(f"\nClaim 2 (Confirmatory Separator Fix V3_uwave_echo vs V0_base): {c2_verdict}")
    for desc, ok, val in c2_checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {desc} -> {val}")
    if not c2_inconc:
        print(f"  [DIAG] Negative control V4_refract12 on S2_close_2w: rec_drop={v4_s2_drop:+.2f} pp (expected >= 15 pp)")

    print(f"\nElapsed: {time.time() - t_start:.1f} s")


if __name__ == "__main__":
    main()
