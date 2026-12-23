"""Caller identity from position on the S06 v2 vertical array (13 April 2018).

Implements experiments/array-identity-plan.md. Reads the 30 merged
five-channel WAVs of deployment 1, matches direct-path arrivals across
channels 1, 3, 4 and 5, chooses the channel-depth assignment, localizes
clicks (range, depth), links them into position tracks and tests whether
the inter-pulse interval (IPI) and received level follow position.

    python -I experiments/array_identity.py "$D" --cache "$C" [--files dev|eval|all] [--details]

D holds the WAVs with their original names; C is an external cache
directory (per-file click tables as .npz, never committed). Only
aggregate numbers are printed; --details adds per-click locators
(file, 96 kHz sample index on channel 3) and per-source rows.

Post-evaluation correction (2026-12-22): the point-source fit now
converges (fit_converged); --solver frozen restores the scored fit,
which stalled. --self-test checks the solver on synthetic sources and
--rivals runs the post hoc checks added after review (section lengths
and shape, close sources on the nominal line).
"""
import argparse
import hashlib
import itertools
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, hilbert, resample_poly, sosfiltfilt

HERE = Path(__file__).resolve().parent
FS = 96000
CH = (0, 2, 3, 4)            # file columns of channels 1, 3, 4, 5 (channel 2 is zero)
NAMES = (1, 3, 4, 5)
REF = 1                      # index of channel 3 in CH
BAND = (2000, 24000)
CAND_X = 20.0                # candidate threshold, x local median envelope
CAND_SEP = 0.020
TPL = (-0.002, 0.010)        # envelope template around the peak
SEARCH = 0.060
RHO_MIN, RHO_GAP, UNIQ = 0.80, 0.10, 0.001
WAVE = (-0.0005, 0.0010)     # waveform refinement window
REFINE = 0.0003
CLOSURE = 0.10e-3
IPI_WIN = (-0.001, 0.012)
IPI_LAGS = (0.0015, 0.0060)
IPI_R, IPI_AGREE = 0.2, 0.10e-3
C0 = 1540.0
DEPTHS = (10.0, 30.0, 50.0, 70.0, 90.0)
ADMIT = 0.05e-3
DEV = range(1, 11)
EVAL = range(11, 31)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def inputs(folder, numbers, check=True):
    want = {}
    for line in (HERE / "vertical.sha256").read_text().split("\n"):
        if line.strip():
            digest, name = line.split()
            want[int(name.split("_file")[1][:3])] = (name, digest)
    out = []
    for n in numbers:
        name, digest = want[n]
        p = Path(folder) / name
        if check and sha256(p) != digest:
            sys.exit(f"hash mismatch: {name}")
        out.append((n, p))
    return out


def parabolic(y, i):
    if 0 < i < len(y) - 1:
        a, b, c = y[i - 1], y[i], y[i + 1]
        den = a - 2 * b + c
        if den != 0:
            return i + 0.5 * (a - c) / den
    return float(i)


def ncc(seg, tpl):
    """Pearson correlation of tpl against every window of seg (valid mode)."""
    t = tpl - tpl.mean()
    L = len(t)
    cc = fftconvolve(seg, t[::-1], mode="valid")
    s1 = np.cumsum(np.concatenate([[0.0], seg]))
    s2 = np.cumsum(np.concatenate([[0.0], seg * seg]))
    m = (s1[L:] - s1[:-L]) / L
    var = (s2[L:] - s2[:-L]) / L - m * m
    den = np.sqrt(np.maximum(var, 1e-30) * L) * np.linalg.norm(t)
    return cc / den


def best_peak(rho):
    i = int(np.argmax(rho))
    w = int(UNIQ * FS)
    mask = np.ones(len(rho), bool)
    mask[max(0, i - w):i + w + 1] = False
    second = float(rho[mask].max()) if mask.any() else -1.0
    return i, float(rho[i]), second


def env_lag(env, a, b, p, centre=0.0, half=SEARCH):
    """Lag (s) of channel b relative to a for the pattern at sample p on a."""
    t0, t1 = int(TPL[0] * FS), int(TPL[1] * FS)
    tpl = env[p + t0:p + t1, a]
    lo = p + int(round(centre * FS)) - int(half * FS) + t0
    hi = p + int(round(centre * FS)) + int(half * FS) + t1
    if lo < 0 or hi > env.shape[0]:
        return None
    rho = ncc(env[lo:hi, b], tpl)
    i, r, second = best_peak(rho)
    lag = (lo - t0 + parabolic(rho, i) - p) / FS
    return lag, r, second


def wave_refine(flt, a, b, p, lag):
    w0, w1 = int(WAVE[0] * FS), int(WAVE[1] * FS)
    tpl = flt[p + w0:p + w1, a]
    q = p + int(round(lag * FS))
    k = int(REFINE * FS)
    seg = flt[q + w0 - k:q + w1 + k, b]
    rho = ncc(seg, tpl)
    i = int(np.argmax(np.abs(rho)))
    pos = parabolic(np.abs(rho), i)
    return (q - k + pos - p) / FS, float(rho[i])


def ipi_one(env, q):
    a, b = q + int(IPI_WIN[0] * FS), q + int(IPI_WIN[1] * FS)
    e = env[a:b] - np.median(env[a:b])
    ac = np.correlate(e, e, mode="full")[len(e) - 1:]
    if ac[0] <= 0:
        return None, 0.0
    ac = ac / ac[0]
    l0, l1 = int(IPI_LAGS[0] * FS), int(IPI_LAGS[1] * FS)
    k = l0 + int(np.argmax(ac[l0:l1 + 1]))
    if ac[k] < IPI_R or not (l0 < k < l1):
        return None, float(ac[k])
    return parabolic(ac, k) / FS, float(ac[k])


def load(path):
    x, fs = sf.read(str(path), dtype="float32")
    assert fs == 288000 and x.shape[1] == 5
    y = resample_poly(x[:, CH], 1, 3, axis=0).astype(np.float64)
    sos = butter(4, BAND, btype="bandpass", fs=FS, output="sos")
    y = sosfiltfilt(sos, y, axis=0)
    return y, np.abs(hilbert(y, axis=0))


def candidates(env):
    e = env[:, REF]
    n = len(e)
    block = FS  # local median over +-1 s, evaluated per 0.5 s block
    meds = {}
    out = []
    from scipy.signal import find_peaks
    pk, _ = find_peaks(e, distance=int(CAND_SEP * FS))
    for p in pk:
        b = p // (FS // 2)
        if b not in meds:
            c = b * (FS // 2) + FS // 4
            meds[b] = float(np.median(e[max(0, c - block):min(n, c + block)]))
        if e[p] >= CAND_X * meds[b]:
            out.append((p, e[p] / meds[b]))
    edge = int(0.1 * FS)
    return [(p, s) for p, s in out if edge + int((SEARCH + 0.02) * FS) < p < n - edge - int((SEARCH + 0.02) * FS)]


def process(job):
    n, path, cache, deep = job
    match = (2, 3) if deep else (0, 2, 3)          # R2 (post hoc): channels 4 and 5 only
    dst = Path(cache) / f"file{n:03d}.npz"
    if dst.exists():
        return n, str(dst)
    flt, env = load(path)
    rows, fails = [], {"weak": 0, "ambiguous": 0, "closure": 0}
    for p, snr in candidates(env):
        lags, rhos, ok = {REF: 0.0}, {}, True
        for c in match:
            r = env_lag(env, REF, c, p)
            if r is None or r[1] < RHO_MIN:
                fails["weak"] += 1
                ok = False
                break
            if r[2] > r[1] - RHO_GAP:
                fails["ambiguous"] += 1
                ok = False
                break
            lags[c], rhos[c] = r[0], r[1]
        if not ok:
            continue
        # closure among channels 1, 4, 5 (indices 0, 2, 3)
        closed = True
        for a, b in [ab for ab in ((0, 2), (0, 3), (2, 3)) if set(ab) <= set(match)]:
            pa = p + int(round(lags[a] * FS))
            r = env_lag(env, a, b, pa)
            if r is None or abs(r[0] - (lags[b] - lags[a])) > CLOSURE:
                closed = False
                break
        if not closed:
            fails["closure"] += 1
            continue
        wl, ws = np.full(4, np.nan), np.zeros(4)
        wl[REF], ws[REF] = 0.0, 1.0
        for c in match:
            wl[c], ws[c] = wave_refine(flt, REF, c, p, lags[c])
        ipis, ipr, rl = np.full(4, np.nan), np.zeros(4), np.full(4, np.nan)
        for c in (REF,) + match:
            q = p + int(round(wl[c] * FS))
            seg = flt[q - int(0.0005 * FS):q + int(0.0005 * FS) + 1, c]
            rl[c] = 20 * math.log10(max(seg.max() - seg.min(), 1e-12))
            v, r = ipi_one(env[:, c], q)
            ipr[c] = r
            if v is not None:
                ipis[c] = v
        rows.append(np.concatenate([[n, p, snr], [lags.get(c, np.nan) for c in range(4)], wl, ws,
                                    [rhos.get(c, 1.0) for c in range(4)], ipis, ipr, rl]))
    ncand = len(candidates(env))
    arr = np.array(rows) if rows else np.zeros((0, 31))
    np.savez(dst, rows=arr, ncand=ncand, weak=fails["weak"], ambiguous=fails["ambiguous"],
             closure=fails["closure"])
    return n, str(dst)


COLS = (["file", "p", "snr"] + [f"envlag{c}" for c in NAMES] + [f"lag{c}" for c in NAMES]
        + [f"wsign{c}" for c in NAMES] + [f"erho{c}" for c in NAMES] + [f"ipi{c}" for c in NAMES]
        + [f"ipir{c}" for c in NAMES] + [f"rl{c}" for c in NAMES])
IX = {k: i for i, k in enumerate(COLS)}


def gather(cache, numbers):
    rows, cov = [], []
    for n in numbers:
        z = np.load(Path(cache) / f"file{n:03d}.npz")
        rows.append(z["rows"])
        cov.append((n, int(z["ncand"]), int(z["weak"]), int(z["ambiguous"]), int(z["closure"]), len(z["rows"])))
    return np.vstack(rows), cov


# ---------------------------------------------------------------- geometry

def grid():
    r = np.geomspace(5, 8000, 48)
    z = np.concatenate([np.linspace(0, 200, 21), np.linspace(220, 2000, 30)])
    R, Z = np.meshgrid(r, z)
    return R.ravel(), Z.ravel()


GR, GZ = grid()


def fit_frozen(times, depths, c=C0, init=None, iters=12):
    """The scored fit, kept to reproduce the frozen numbers (--solver frozen). Do not use it:
    in time units the 2x2 determinant is about 1e-26 at the starting points, so the 1e-12
    term below makes the Gauss-Newton steps vanish and most fits stay at the grid start."""
    times = np.asarray(times, float)
    N = times.shape[0]
    depths = np.broadcast_to(np.asarray(depths, float), (N, 4))
    c = np.broadcast_to(np.asarray(c, float), (N,))
    tc = times - times.mean(1, keepdims=True)
    if init is None:
        best = np.full(N, np.inf)
        r0, z0 = np.zeros(N), np.zeros(N)
        for s in range(0, len(GR), 256):
            gr, gz = GR[s:s + 256], GZ[s:s + 256]
            d = np.sqrt(gr[None, :, None] ** 2 + (gz[None, :, None] - depths[:, None, :]) ** 2) / c[:, None, None]
            d = d - d.mean(2, keepdims=True)
            res = ((d - tc[:, None, :]) ** 2).sum(2)
            j = res.argmin(1)
            v = res[np.arange(N), j]
            better = v < best
            best[better], r0[better], z0[better] = v[better], gr[j[better]], gz[j[better]]
    else:
        r0, z0 = init
    r, z = r0.astype(float).copy(), z0.astype(float).copy()
    for _ in range(iters):
        D = np.sqrt(r[:, None] ** 2 + (z[:, None] - depths) ** 2)
        d = D / c[:, None]
        res = (d - d.mean(1, keepdims=True)) - tc
        Jr = r[:, None] / D / c[:, None]
        Jz = (z[:, None] - depths) / D / c[:, None]
        Jr -= Jr.mean(1, keepdims=True)
        Jz -= Jz.mean(1, keepdims=True)
        a, b, e = (Jr * Jr).sum(1), (Jr * Jz).sum(1), (Jz * Jz).sum(1)
        g1, g2 = (Jr * res).sum(1), (Jz * res).sum(1)
        det = a * e - b * b + 1e-30
        lam = 1e-12
        dr = -(e * g1 - b * g2) / (det + lam)
        dz = -(a * g2 - b * g1) / (det + lam)
        r = np.clip(r + np.clip(dr, -500, 500), 0.0, 20000.0)
        z = np.clip(z + np.clip(dz, -300, 300), 0.0, 3000.0)
    D = np.sqrt(r[:, None] ** 2 + (z[:, None] - depths) ** 2)
    d = D / c[:, None]
    res = (d - d.mean(1, keepdims=True)) - tc
    return r, z, np.sqrt((res ** 2).mean(1))  # plain RMS over the four channels


# Post-evaluation correction (2026-12-22, maintainer review of #750): the scored fit above
# stalled. The default solver below works in metres (path-length differences), uses a bounded
# Levenberg-Marquardt step with Marquardt scaling and a step-acceptance test, starts from the
# lowest local minima of a polar grid about the array centre plus the exact on-axis optimum,
# and reports convergence (scaled projected gradient) and agreement across starts.

SOLVER = "converged"
RMAX, ZMAX = 20000.0, 2000.0     # horizontal range cap (old clip) and the plan's depth bound
GTOL = 1e-6                      # m: residual component left along a parameter direction
NA, NRG = 72, 48


def polar_grid():
    """Start grid about the array centre (50 m): 72 angles from -88.75 to 88.75 deg (none on the
    axis, where the range gradient vanishes) x 48 log ranges 0.5 m - 25 km, inside the bounds."""
    a = np.radians(np.linspace(-88.75, 88.75, NA))
    R = np.geomspace(0.5, 25000.0, NRG)
    A, RR = np.meshgrid(a, R, indexing="ij")
    r, z = RR * np.cos(A), 50.0 + RR * np.sin(A)
    return r.ravel(), z.ravel(), ((z >= 0) & (z <= ZMAX) & (r <= RMAX)).ravel()


PR, PZ, POK = polar_grid()


def model(x, depths, tcm):
    """Residuals (m) of centred path lengths against centred c*t, and their Jacobian in (r, z)."""
    dz = x[:, 1:] - depths
    D = np.sqrt(x[:, :1] ** 2 + dz ** 2)
    Dg = np.maximum(D, 1e-9)
    res = (D - D.mean(1, keepdims=True)) - tcm
    J = np.stack([np.broadcast_to(x[:, :1], D.shape) / Dg, dz / Dg], 2)
    return res, J - J.mean(1, keepdims=True)


def scaled_gradient(x, res, J):
    """Largest |projected gradient component| / column norm (m), zero on active bounds."""
    lo, hi = np.zeros(2), np.array([RMAX, ZMAX])
    g = np.einsum("mki,mk->mi", J, res)
    dH = np.maximum(np.einsum("mki,mki->mi", J, J), 1e-12)
    fixed = ((x <= lo + 1e-9) & (g > 0)) | ((x >= hi - 1e-9) & (g < 0))
    return g, dH, fixed, (np.abs(np.where(fixed, 0.0, g)) / np.sqrt(dH)).max(1)


def lm(x, depths, tcm, maxit=300):
    """Vectorized bounded Levenberg-Marquardt on independent problems (rows of x)."""
    lo, hi = np.zeros(2), np.array([RMAX, ZMAX])
    x = np.clip(x.astype(float), lo, hi)
    res, J = model(x, depths, tcm)
    cost = 0.5 * (res ** 2).sum(1)
    lam = np.full(len(x), 1e-3)
    live = np.ones(len(x), bool)
    for _ in range(maxit):
        a = np.flatnonzero(live)
        if not len(a):
            break
        g, dH, fixed, sg = scaled_gradient(x[a], res[a], J[a])
        H = np.einsum("mki,mkj->mij", J[a], J[a])
        A = H + lam[a, None, None] * (np.eye(2) * dH[:, None, :])
        pg = np.where(fixed, 0.0, g)
        for k in range(2):                       # active bounds: hold that coordinate
            f = fixed[:, k]
            A[f, k, :], A[f, :, k] = 0.0, 0.0
            A[f, k, k] = 1.0
        det = A[:, 0, 0] * A[:, 1, 1] - A[:, 0, 1] * A[:, 1, 0]
        step = np.stack([A[:, 0, 1] * pg[:, 1] - A[:, 1, 1] * pg[:, 0],
                         A[:, 1, 0] * pg[:, 0] - A[:, 0, 0] * pg[:, 1]], 1) / det[:, None]
        xn = np.clip(x[a] + step, lo, hi)
        rn, Jn = model(xn, depths[a], tcm[a])
        cn = 0.5 * (rn ** 2).sum(1)
        ok = cn < cost[a]
        tiny = ok & (cost[a] - cn <= 1e-15 * cost[a] + 1e-30)
        i = a[ok]
        x[i], res[i], J[i], cost[i] = xn[ok], rn[ok], Jn[ok], cn[ok]
        lam[i] = np.maximum(lam[i] / 3, 1e-12)
        lam[a[~ok]] *= 4
        live[a[(sg <= GTOL * 1e-3) | tiny | (lam[a] > 1e14)]] = False
    return x, cost, scaled_gradient(x, res, J)[3]


def grid_starts(tcm, depths, k=6):
    """The k lowest local minima of the polar start grid, per problem."""
    N = len(tcm)
    if (depths == depths[:1]).all():
        D = np.sqrt(PR[:, None] ** 2 + (PZ[:, None] - depths[0]) ** 2)
        D = D - D.mean(1, keepdims=True)
        cost = (D ** 2).sum(1)[None, :] - 2.0 * tcm @ D.T + (tcm ** 2).sum(1)[:, None]
    else:
        cost = np.empty((N, len(PR)))
        for s in range(0, len(PR), 256):
            D = np.sqrt(PR[None, s:s + 256, None] ** 2 + (PZ[None, s:s + 256, None] - depths[:, None, :]) ** 2)
            D = D - D.mean(2, keepdims=True)
            cost[:, s:s + 256] = ((D - tcm[:, None, :]) ** 2).sum(2)
    cost = np.where(POK[None, :], cost, np.inf)
    C = cost.reshape(N, NA, NRG)
    P = np.pad(C, ((0, 0), (1, 1), (1, 1)), constant_values=np.inf)
    ismin = np.isfinite(C)
    for da, dr in itertools.product((-1, 0, 1), repeat=2):
        if da or dr:
            ismin &= C <= P[:, 1 + da:1 + da + NA, 1 + dr:1 + dr + NRG]
    Cm = np.where(ismin.reshape(N, -1), cost, np.inf)
    o = np.argpartition(Cm, k, 1)[:, :k]
    o = np.take_along_axis(o, np.argsort(np.take_along_axis(Cm, o, 1), 1), 1)
    valid = np.isfinite(np.take_along_axis(Cm, o, 1))
    o = np.where(valid, o, o[:, :1])
    return np.stack([PR[o], PZ[o]], 2), valid


def on_axis(tcm, depths):
    """Exact optimum for a source on the array axis (r = 0). There D_i = |z - d_i| is linear in z
    between consecutive hydrophones, so each interval has a closed-form least-squares depth."""
    N = len(tcm)
    edges = np.concatenate([np.zeros((N, 1)), np.sort(depths, 1), np.full((N, 1), ZMAX)], 1)
    best, bz = np.full(N, np.inf), np.zeros(N)
    for k in range(edges.shape[1] - 1):
        z0, z1 = edges[:, k], edges[:, k + 1]
        sg = np.sign(0.5 * (z0 + z1)[:, None] - depths)
        a = sg - sg.mean(1, keepdims=True)
        b = -sg * depths - (-sg * depths).mean(1, keepdims=True) - tcm
        aa = (a * a).sum(1)
        z = np.clip(np.where(aa > 0, -(a * b).sum(1) / np.where(aa > 0, aa, 1.0), 0.5 * (z0 + z1)), z0, z1)
        D = np.abs(z[:, None] - depths)
        cst = 0.5 * (((D - D.mean(1, keepdims=True)) - tcm) ** 2).sum(1)
        m = cst < best
        best[m], bz[m] = cst[m], z[m]
    return bz, best


def fit_converged(times, depths, c=C0, init=None, k=6):
    """Straight-ray point source fit (r >= 0, 0 <= z <= 2000 m) with multiple starts.
    Returns r, z, rms (s) and diagnostics for the chosen minimum."""
    times = np.asarray(times, float)
    N = times.shape[0]
    depths = np.ascontiguousarray(np.broadcast_to(np.asarray(depths, float), (N, 4)))
    c = np.broadcast_to(np.asarray(c, float), (N,))
    tcm = (times - times.mean(1, keepdims=True)) * c[:, None]
    st, valid = grid_starts(tcm, depths, k)
    za, ca = on_axis(tcm, depths)
    extra = [np.stack([np.full(N, 0.5), za], 1)]
    if init is not None:
        extra.append(np.stack([np.asarray(init[0], float), np.asarray(init[1], float)], 1))
    st = np.concatenate([st] + [e[:, None, :] for e in extra], 1)
    valid = np.concatenate([valid, np.ones((N, len(extra)), bool)], 1)
    S = st.shape[1]
    x, cost, sg = lm(st.reshape(-1, 2), np.repeat(depths, S, 0), np.repeat(tcm, S, 0))
    x = np.concatenate([x.reshape(N, S, 2), np.stack([np.zeros(N), za], 1)[:, None, :]], 1)
    cost = np.concatenate([np.where(valid, cost.reshape(N, S), np.inf), ca[:, None]], 1)
    sg = np.concatenate([sg.reshape(N, S), np.zeros((N, 1))], 1)
    b = cost.argmin(1)
    ix = np.arange(N)
    r, z = x[ix, b, 0], x[ix, b, 1]
    rms = np.sqrt(cost[ix, b] / 2.0) / c       # sqrt(sum res^2 / 4) in seconds
    D = np.sqrt(r[:, None] ** 2 + (z[:, None] - depths) ** 2)
    res = (D - D.mean(1, keepdims=True)) - tcm
    with np.errstate(divide="ignore", invalid="ignore"):
        inv = 1.0 / D
        curv = (res * (inv - inv.mean(1, keepdims=True))).sum(1)   # d2F/dr2 on the axis
    at_phone = D.min(1) < 1e-3
    axis = (r <= 1e-9) & ~at_phone
    ok = np.where(axis, curv >= -1e-9, sg[ix, b] <= GTOL) | at_phone
    same = (np.abs(cost - cost[ix, b][:, None]) <= 1e-9 * np.maximum(cost[ix, b], 1e-12)[:, None] + 1e-16).sum(1)
    return r, z, rms, dict(sg=sg[ix, b], axis=axis, at_phone=at_phone, converged=ok, starts_same=same,
                           bound=(z <= 1e-9) | (z >= ZMAX - 1e-6) | (r >= RMAX - 1e-6))


def fit(times, depths, c=C0, init=None):
    """Point-source fit used by every step; --solver frozen restores the scored (stalled) one."""
    if SOLVER == "frozen":
        return fit_frozen(times, depths, c, init)
    return fit_converged(times, depths, c, init)[:3]


def solver_check(label, times, perm, what=""):
    """Convergence and multi-start agreement for the fit of these clicks."""
    r, z, rms, d = fit_converged(times, np.array(perm))
    print(f"[{label}] solver check{what}: {d['converged'].sum()}/{len(rms)} converged (scaled projected gradient "
          f"<= {GTOL:g} m, or closed-form on the axis); largest scaled gradient off the axis "
          f"{np.max(d['sg'][~d['axis'] & ~d['at_phone']], initial=0.0):.1e} m; on the axis {d['axis'].sum()}, at a hydrophone "
          f"{d['at_phone'].sum()}, on a range or depth bound {d['bound'].sum()}; best minimum reached by >= 2 starts "
          f"{(d['starts_same'] >= 2).sum()}")
    return r, z, rms, d


def dense_check(label, times, perm, rms, what=""):
    """Second search: a dense polar grid (0.25 deg x 500 log ranges, plus the axis and both depth
    bounds), each click's best point polished by the same Levenberg-Marquardt step."""
    perm = np.array(perm, float)
    a, R = np.radians(np.linspace(-90, 90, 721)), np.geomspace(0.5, 40000.0, 500)
    A, RR = np.meshgrid(a, R, indexing="ij")
    r, z = (RR * np.cos(A)).ravel(), (50.0 + RR * np.sin(A)).ravel()
    keep = (z >= 0) & (z <= ZMAX) & (r <= RMAX)
    line = np.geomspace(0.5, RMAX, 2000)
    r = np.concatenate([np.maximum(r[keep], 0.0), np.zeros(4001), line, line])
    z = np.concatenate([z[keep], np.linspace(0, ZMAX, 4001), np.zeros(2000), np.full(2000, ZMAX)])
    D = np.sqrt(r[:, None] ** 2 + (z[:, None] - perm) ** 2)
    D = D - D.mean(1, keepdims=True)
    tcm = (times - times.mean(1, keepdims=True)) * C0
    best = np.zeros((len(times), 2))
    for s in range(0, len(times), 32):
        cst = (D ** 2).sum(1)[None, :] - 2.0 * tcm[s:s + 32] @ D.T
        j = cst.argmin(1)
        best[s:s + 32] = np.stack([r[j], z[j]], 1)
    x, cost, _ = lm(best, np.repeat(perm[None, :], len(times), 0), tcm)
    dense = np.sqrt(cost / 2.0) / C0
    print(f"[{label}] dense-grid check{what}: solver minus polished dense minimum at most "
          f"{1000 * (rms - dense).max():+.1e} ms; admitted by the dense search {(dense <= ADMIT).sum()}, "
          f"by the solver {(rms <= ADMIT).sum()}")


def self_test():
    """Synthetic sources with known positions on the nominal line: exact and noisy arrival times."""
    perm = np.array((10.0, 70.0, 90.0, 50.0))
    rng = np.random.default_rng(5)
    pos = []
    for ang in np.radians(np.arange(-85, 90, 5.0)):
        for R in (2.0, 5.0, 12.0, 30.0, 80.0, 200.0, 600.0, 2000.0, 8000.0):
            r, z = R * np.cos(ang), 50.0 + R * np.sin(ang)
            if 0 <= z <= ZMAX and np.min(np.hypot(r, z - perm)) > 0.5:
                pos.append((r, z))
    pos += [(0.0, 30.0), (0.0, 60.0), (0.0, 80.0), (300.0, 0.0), (5000.0, 0.0), (1500.0, ZMAX)]
    pos = np.array(pos)
    N = len(pos)
    D = np.sqrt(pos[:, :1] ** 2 + (pos[:, 1:] - perm) ** 2)
    exact = D / C0 + rng.uniform(0, 1, (N, 1))
    fails = 0
    r, z, rms, d = fit_converged(exact, perm)
    Dh = np.sqrt(r[:, None] ** 2 + (z[:, None] - perm) ** 2)
    angt = np.degrees(np.arctan2(pos[:, 1] - 50.0, pos[:, 0]))
    angh = np.degrees(np.arctan2(z - 50.0, r))
    near = np.hypot(pos[:, 0], pos[:, 1] - 50.0) <= 600
    perr = np.hypot(r - pos[:, 0], z - pos[:, 1])
    print(f"self-test: {N} synthetic sources (nominal depths 10/70/90/50 m, 2 m to 8 km, on the axis and on both "
          f"depth bounds); exact times: max rms {1000 * rms.max():.1e} ms, converged {d['converged'].sum()}/{N}, "
          f"max angle error {np.abs(angh - angt).max():.1e} deg, max position error within 600 m {perr[near].max():.1e} m")
    fails += int(rms.max() > 1e-6 * 1e-3) + int(not d["converged"].all()) + int(np.abs(angh - angt).max() > 1e-3)
    fails += int(perr[near].max() > 1e-3)
    noisy = exact + rng.normal(0, 0.02e-3, exact.shape)
    r, z, rms, d = fit_converged(noisy, perm)
    tc = (noisy - noisy.mean(1, keepdims=True)) * C0
    Dt = D - D.mean(1, keepdims=True)
    truth = np.sqrt((((Dt - tc) ** 2).mean(1))) / C0
    print(f"self-test: 0.02 ms timing noise: fitted rms <= rms at the true position for "
          f"{(rms <= truth + 1e-12).sum()}/{N}; admitted {(rms <= ADMIT).sum()}/{N}; converged {d['converged'].sum()}/{N}")
    fails += int((rms > truth + 1e-12).any()) + int(not d["converged"].all())
    rf = fit_frozen(exact, perm)[2]
    print(f"self-test: the scored (frozen) solver admits {(rf <= ADMIT).sum()}/{N} of the exact sources "
          f"(median rms {1000 * np.median(rf):.3f} ms)")
    print("self-test: " + ("ok" if not fails else f"FAILED ({fails})"))
    return 1 if fails else 0


OFFSETS = np.zeros(4)  # constant clock offsets (s) for channels 1, 3, 4, 5, subtracted from lags
SCORED_OFFSETS = (9.0030, -4.2956, 3.9807)   # ms, channels 1, 4, 5: fitted with the frozen solver


def arrival_times(rows):
    return np.stack([rows[:, IX[f"lag{c}"]] for c in NAMES], 1) - OFFSETS[None, :]


def fit_offsets(rows, perm, starts=None):
    """Three constant offsets (channels 1, 4, 5; channel 3 fixed) minimizing the median per-click RMS."""
    from scipy.optimize import minimize
    base = np.stack([rows[:, IX[f"lag{c}"]] for c in NAMES], 1)
    dz = np.array(perm)

    def obj(o):
        off = np.array([o[0], 0.0, o[1], o[2]]) * 1e-3
        return float(np.median(fit(base - off[None, :], dz)[2])) * 1e3

    starts = starts or [tuple(v) for v in itertools.product((-10, -5, 0, 5, 10), (-4, -2, 0, 2, 4), (-4, -2, 0, 2, 4))]
    starts = sorted(starts, key=obj)[:3]
    best = None
    FITTED.clear()
    for st in starts:
        m = minimize(obj, st, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-5, maxiter=400))
        FITTED.append((m.x.copy(), m.fun))
        if best is None or m.fun < best.fun:
            best = m
    return np.array([best.x[0], 0.0, best.x[1], best.x[2]]) * 1e-3, best.fun


FITTED = []   # every Nelder-Mead result of the last offset fit (offsets ms, median rms ms)


def choose_assignment(rows, details=False):
    times = arrival_times(rows)
    scores = []
    for perm in itertools.permutations(DEPTHS, 4):
        r, z, rms = fit(times, np.array(perm))
        scores.append(((rms <= ADMIT).mean(), np.median(rms), perm))
    scores.sort(key=lambda s: (-s[0], s[1]))
    return scores


def bound_violations(rows, perm, c=1545.0, slack=0.1e-3):
    t = arrival_times(rows)
    bad = np.zeros(len(t), bool)
    for i, j in itertools.combinations(range(4), 2):
        bad |= np.abs(t[:, i] - t[:, j]) > abs(perm[i] - perm[j]) / c + slack
    return bad


def localize(rows, perm, sigma, draws=200, seed=11):
    times = arrival_times(rows)
    r, z, rms = fit(times, np.array(perm))
    rng = np.random.default_rng(seed)
    N = len(times)
    R, Zs = np.zeros((draws, N)), np.zeros((draws, N))
    if SOLVER == "converged":   # only admitted clicks are used; every draw gets all starts
        sel = np.flatnonzero(rms <= ADMIT)
        R[:], Zs[:] = r[None, :], z[None, :]
        if len(sel):
            n = len(sel)
            tt = np.concatenate([times[sel] + rng.normal(0, sigma, (n, 4)) for _ in range(draws)])
            rng2 = np.random.default_rng(seed + 1)
            dd = np.array(perm)[None, :] + rng2.normal(0, 1.0, (n * draws, 4))
            cc = rng2.uniform(1500, 1545, n * draws)
            rr, zz, _ = fit(tt, dd, cc, init=(np.tile(r[sel], draws), np.tile(z[sel], draws)))
            R[:, sel], Zs[:, sel] = rr.reshape(draws, n), zz.reshape(draws, n)
        ang = np.degrees(np.arctan2(z - 50.0, r))
        A = np.degrees(np.arctan2(Zs - 50.0, R))
        q = lambda X: np.percentile(X, [5, 50, 95], axis=0)
        return dict(r=r, z=z, rms=rms, ang=ang, rq=q(R), zq=q(Zs), aq=q(A))
    for k in range(draws):
        tt = times + rng.normal(0, sigma, times.shape)
        dd = np.array(perm)[None, :] + rng.normal(0, 1.0, (N, 4))
        cc = rng.uniform(1500, 1545, N)
        R[k], Zs[k], _ = fit(tt, dd, cc, init=(r, z))
    ang = np.degrees(np.arctan2(z - 50.0, r))
    A = np.degrees(np.arctan2(Zs - 50.0, R))
    q = lambda X: np.percentile(X, [5, 50, 95], axis=0)
    return dict(r=r, z=z, rms=rms, ang=ang, rq=q(R), zq=q(Zs), aq=q(A))


def click_ipi(rows):
    v = np.stack([rows[:, IX[f"ipi{c}"]] for c in NAMES], 1)
    med = np.nanmedian(np.where(np.isfinite(v), v, np.nan), 1)
    agree = (np.abs(v - med[:, None]) <= IPI_AGREE).sum(1)
    return np.where(agree >= 3, med, np.nan), v, med


def tracks(t, ang, z, localized):
    order = np.argsort(t)
    lab = -np.ones(len(t), int)
    last = []  # (time, angle, depth, localized)
    for i in order:
        best, bd = -1, 1e9
        for k, (tl, al, zl, ll) in enumerate(last):
            if t[i] - tl > 5.0 or abs(ang[i] - al) > 2.0:
                continue
            if localized[i] and ll and abs(z[i] - zl) > 30.0:
                continue
            if abs(ang[i] - al) < bd:
                best, bd = k, abs(ang[i] - al)
        if best < 0:
            last.append((t[i], ang[i], z[i], localized[i]))
            lab[i] = len(last) - 1
        else:
            last[best] = (t[i], ang[i], z[i] if localized[i] else last[best][2], localized[i] or last[best][3])
            lab[i] = best
    return lab


def mannwhitney(a, b):
    from scipy.stats import mannwhitneyu
    return float(mannwhitneyu(a, b, alternative="two-sided").pvalue)


def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    s = sum(((p > neg).sum() + 0.5 * (p == neg).sum()) for p in pos)
    return float(s / (len(pos) * len(neg)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--cache")
    ap.add_argument("--files", default="all", choices=["dev", "eval", "all"])
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--no-hash", action="store_true")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--frozen-ipi", action="store_true", help="also report R1 with the original 3-of-4 IPI rule")
    ap.add_argument("--explore", action="store_true", help="exploratory pairs: 0.5-2 ms apart, and >= 5 valid IPIs")
    ap.add_argument("--dump", default=None, help="write click locators of R1 sources (CSV, outside the repository)")
    ap.add_argument("--deep-only", action="store_true", help="R2 post hoc: match channels 4 and 5 only (use a separate cache)")
    ap.add_argument("--assignment", default=None, help="comma list of depths for channels 1,3,4,5 (skip choice)")
    ap.add_argument("--offsets", default=None, help="fixed offsets in ms for channels 1,4,5 (skip fitting)")
    ap.add_argument("--solver", default="converged", choices=["converged", "frozen"],
                    help="frozen reproduces the scored, stalled fit (see the page); default is the corrected one")
    ap.add_argument("--rivals", action="store_true", help="post hoc checks after review, instead of the main report: "
                    "section lengths and shape, and close sources on the nominal line")
    ap.add_argument("--self-test", action="store_true", help="solver test on synthetic sources, no data needed")
    a = ap.parse_args()
    global DUMP, SOLVER
    SOLVER = a.solver
    if a.self_test:
        sys.exit(self_test())
    if not a.folder or not a.cache:
        ap.error("folder and --cache are required")
    if a.dump:
        DUMP = []
    os.makedirs(a.cache, exist_ok=True)
    nums = {"dev": list(DEV), "eval": list(EVAL), "all": list(DEV) + list(EVAL)}[a.files]
    files = inputs(a.folder, nums, check=not a.no_hash)
    print(f"inputs {len(files)} files, SHA-256 {'skipped' if a.no_hash else 'ok'}", flush=True)
    if SOLVER == "converged" and not a.deep_only:
        print("solver: converged (post-evaluation correction, 2026-12-22); --solver frozen gives the scored fit")
    with Pool(a.jobs) as pool:
        for n, _ in pool.imap_unordered(process, [(n, str(p), a.cache, a.deep_only) for n, p in files]):
            pass
    dev_n = [n for n in nums if n in DEV]
    ev_n = [n for n in nums if n in EVAL]
    results = {}
    for label, group in (("dev", dev_n), ("eval", ev_n)):
        if not group:
            continue
        rows, cov = gather(a.cache, group)
        c = np.array([x[1:] for x in cov]).sum(0)
        print(f"[{label}] files {len(group)} candidates {c[0]} weak {c[1]} ambiguous {c[2]} closure-fail {c[3]} quality {c[4]}")
        results[label] = rows
    if a.deep_only:
        global RAW
        RAW = (4, 5)
        print("R2 (post hoc, after evaluation): channels 3, 4, 5 only; identity from the lags of 4 and 5")
        for label, rows in results.items():
            report_lag(label, rows, a.details, tag="R2")
            report_lag(label, rows, False, sep=(0.5e-3, SEP_MIN), tag="R2 close")
        write_dump(a.dump)
        return
    # ---- channel depths (development only)
    if a.assignment:
        perm = tuple(float(v) for v in a.assignment.split(","))
    else:
        sc = choose_assignment(results["dev"])
        print("[dev] assignment ranking (admitted fraction, median rms ms, depths for ch1,3,4,5):")
        for s in sc[:6]:
            print(f"   {s[0]:.3f} {1000 * s[1]:.4f} {s[2]}")
        perm = sc[0][2]
    print("fixed assignment ch1,3,4,5 =", perm)
    if a.rivals:
        sys.stdout.reconfigure(line_buffering=True)
        spacing_shape(results)
        close_sources(results, perm)
        return
    for label, rows in results.items():
        r, z, rms = fit(arrival_times(rows), np.array(perm))
        bad = bound_violations(rows, perm)
        print(f"[{label}] admitted {(rms <= ADMIT).sum()}/{len(rms)} ({(rms <= ADMIT).mean():.3f}); "
              f"median rms {1000 * np.median(rms):.4f} ms; bound violations at 1545 m/s + 0.1 ms: {bad.sum()}")
        if SOLVER == "converged":
            solver_check(label, arrival_times(rows), perm)
            dense_check(label, arrival_times(rows), perm, rms)
        if label == "eval" and not a.assignment:
            sc = choose_assignment(rows)
            print(f"[eval] best assignment on evaluation: {sc[0][2]} admitted {sc[0][0]:.3f}; "
                  f"fixed one ranks {1 + [s[2] for s in sc].index(perm)}")
    if SOLVER == "converged" and not a.offsets:
        OFFSETS[:] = np.array([SCORED_OFFSETS[0], 0.0, SCORED_OFFSETS[1], SCORED_OFFSETS[2]]) * 1e-3
        for label, rows in results.items():
            rms = fit(arrival_times(rows), np.array(perm))[2]
            print(f"[{label}] scored offsets {', '.join(f'{v:+.4f}' for v in SCORED_OFFSETS)} ms with this solver: "
                  f"admitted {(rms <= ADMIT).sum()}/{len(rms)}; median rms {1000 * np.median(rms):.4f} ms")
        OFFSETS[:] = 0.0
    if a.offsets:
        o = [float(v) for v in a.offsets.split(",")]
        OFFSETS[:] = np.array([o[0], 0.0, o[1], o[2]]) * 1e-3
    elif "dev" in results:
        adm0 = (fit(arrival_times(results["dev"]), np.array(perm))[2] <= ADMIT).mean()
        if adm0 < 0.5:
            off, val = fit_offsets(results["dev"], perm)
            OFFSETS[:] = off
            print(f"[dev] admitted {adm0:.3f} < 0.5: fitted offsets ch1,ch4,ch5 = "
                  f"{1000 * off[0]:+.4f}, {1000 * off[2]:+.4f}, {1000 * off[3]:+.4f} ms (median rms {val:.4f} ms)")
            if SOLVER == "converged":   # the objective has several optima: show each refit the procedure ran
                for x, v in FITTED:
                    o = np.array([x[0], 0.0, x[1], x[2]]) * 1e-3
                    n = [(fit(arrival_times(results[k]) - o[None, :] + OFFSETS[None, :], np.array(perm))[2] <= ADMIT).sum()
                         for k in ("dev", "eval") if k in results]
                    print(f"   refit from one start: {', '.join(f'{u:+.4f}' for u in x)} ms, median rms {v:.4f} ms, "
                          f"admitted {' and '.join(str(u) for u in n)}")
    if OFFSETS.any():
        for label, rows in results.items():
            r, z, rms = fit(arrival_times(rows), np.array(perm))
            print(f"[{label}] with offsets: admitted {(rms <= ADMIT).sum()}/{len(rms)} ({(rms <= ADMIT).mean():.3f}); "
                  f"median rms {1000 * np.median(rms):.4f} ms")
            if SOLVER == "converged":
                solver_check(label, arrival_times(rows), perm, " with offsets")
                dense_check(label, arrival_times(rows), perm, rms, " with offsets")
    dev_rms = fit(arrival_times(results["dev"]), np.array(perm))[2] if "dev" in results else None
    sigma = max(0.02e-3, float(np.sqrt(np.mean(dev_rms[dev_rms <= ADMIT] ** 2)))) if dev_rms is not None else 0.02e-3
    print(f"bootstrap lag sigma {1000 * sigma:.4f} ms")
    for label, rows in results.items():
        report(label, rows, perm, sigma, a.details)
        report_lag(label, rows, a.details)
        if a.explore:
            report_lag(label, rows, False, sep=(0.5e-3, SEP_MIN), tag="EXPLORATORY close")
            report_lag(label, rows, False, min_n=5, tag="EXPLORATORY n>=5")
        if a.frozen_ipi:
            print(f"[{label}] sensitivity: frozen IPI rule (3 of 4 channels)")
            report_lag(label, rows, False, frozen_ipi=True)
    write_dump(a.dump)


# ---------------------------------------------------------------- post hoc: close sources (review of #750)

def lag_model(r, z, perm):
    """Lags (ms) of channels 1, 4, 5 relative to channel 3 for sources at (r, z) on the line."""
    D = np.sqrt(np.asarray(r)[..., None] ** 2 + (np.asarray(z)[..., None] - np.asarray(perm)) ** 2) / C0 * 1e3
    return np.stack([D[..., 0] - D[..., 1], D[..., 2] - D[..., 1], D[..., 3] - D[..., 1]], -1)


def spacing_shape(results):
    """Post hoc (comment on #750 citing open #1218): section lengths and shape from our own matched clicks.
    Upward = sound reaching the deeper hydrophone first (channel 4 deepest, then 3, 5, 1)."""
    rows = np.vstack([results[k] for k in ("dev", "eval") if k in results])
    t = (rows[:, IX["file"]] - 1) * 60 + rows[:, IX["p"]] / FS
    up, lo = rows[:, IX["lag5"]] * 1e3, -rows[:, IX["lag4"]] * 1e3     # sections 5-3 and 3-4 (ms)
    top = (rows[:, IX["lag1"]] - rows[:, IX["lag5"]]) * 1e3            # section 1-5 (40 m nominal)
    ok = (up > 0) & (lo > 0) & (up < 17) & (lo < 17)
    print(f"SHAPE (post hoc): {len(rows)} quality clicks, {ok.sum()} travel upward on both sections (5-3, 3-4)")
    for name, x, n in (("5-3", up, 20.0), ("3-4", lo, 20.0), ("1-5", top, 40.0)):
        s = np.percentile(x[x > 0], 99.5)
        print(f"  section {name}: delays stop at {s:.2f} ms (99.5th percentile); nominal {n:.0f} m allows "
              f"{n / 1.5:.2f} ms at 1,500 m/s and {n / 1.54:.2f} at 1,540; the stop needs {s * 1.5:.1f}-{s * 1.54:.1f} m")
    for sp in (20.0, 25.0):
        perm = (10.0, 10 + 3 * sp, 10 + 4 * sp, 10 + 2 * sp)
        for label, r in results.items():
            rms = fit_converged(arrival_times(r), np.array(perm))[2]
            print(f"  [{label}] straight line, {sp:.0f} m spacing {perm}: bound violations {bound_violations(r, perm).sum()}"
                  f"/{len(r)}, admitted {(rms <= ADMIT).sum()}, median rms {1000 * np.median(rms):.3f} ms")
    su, sl = np.percentile(up[ok], 99.5), np.percentile(lo[ok], 99.5)
    for name, x, y, s in (("5-3", up, lo, su), ("3-4", lo, up, sl)):
        m = ok & (x >= s - 0.3)
        print(f"  at the {name} stop (>= {s - 0.3:.2f} ms): {m.sum()} clicks, {t[m].min():.0f}-{t[m].max():.0f} s; the other "
              f"section reads {y[m].min():.2f}-{y[m].max():.2f} ms (median {np.median(y[m]):.2f}); delay ratio 5-3/3-4 "
              f"{np.median(up[m] / lo[m]):.2f}")


def close_sources(results, perm, tol=0.05):
    """Can two direct-path sources on the nominal line, close or distant, with clock offsets common
    to both, reproduce the lag vectors of the source pairs behind the channel-4 contrast?"""
    from scipy.optimize import least_squares, minimize
    from scipy.ndimage import maximum_filter
    from scipy.spatial import cKDTree
    perm = np.array(perm, float)
    print("CLOSE (post hoc, after review): direct-path sources on the nominal line, any distance")
    # (1) how close must sources be for a large contrast on one channel with <= 1 ms on the others?
    r = np.unique(np.concatenate([np.linspace(0, 200, 801), np.geomspace(200, RMAX, 400)]))
    z = np.unique(np.concatenate([np.linspace(0, 300, 1201), np.linspace(300, ZMAX, 341)]))
    R, Z = [v.ravel() for v in np.meshgrid(r, z, indexing="ij")]
    G = lag_model(R, Z, perm)
    i1 = np.floor((G[:, 0] - G[:, 0].min()) / 0.25).astype(int)
    i5 = np.floor((G[:, 2] - G[:, 2].min()) / 0.25).astype(int)

    def reachable(r0, X, nb):
        m = R >= r0
        mx = np.full((i1.max() + 1, i5.max() + 1), -np.inf)
        mn = np.full(mx.shape, np.inf)
        np.maximum.at(mx, (i1[m], i5[m]), G[m, 1])
        np.minimum.at(mn, (i1[m], i5[m]), G[m, 1])
        MX = maximum_filter(mx, size=2 * nb + 1, mode="constant", cval=-np.inf)
        return bool((np.where(np.isfinite(mn), MX - mn, -np.inf) >= X).any())

    for X in (3.6, 10.2):
        lims = []
        for nb in (3, 4):   # cells <= 0.75 ms apart (always within 1 ms) / <= 1.25 ms apart (superset)
            lo, hi = 0.0, RMAX
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if reachable(mid, X, nb) else (lo, mid)
            lims.append(hi)
        print(f"  channel-4 contrast >= {X} ms with <= 1 ms on channels 1 and 5 needs a source within "
              f"{lims[0]:.1f}-{lims[1]:.1f} m of the line (grid bound)")
    # (2) the development sources and the pairs behind the contrast (same rule as R1)
    rows = results["dev"]
    t = (rows[:, IX["file"]] - 1) * 60 + rows[:, IX["p"]] / FS
    L = raw_lags(rows) * 1e3
    lab = tracks_lag(t, L * 1e-3)
    srcs = [k for k in np.unique(lab) if (lab == k).sum() >= 10]
    med = {k: np.median(L[lab == k], 0) for k in srcs}
    pairs = []
    for i, j in itertools.combinations(srcs, 2):
        d = np.abs(med[i] - med[j])
        for c in range(3):
            o = [x for x in range(3) if x != c]
            if c == 1 and (d[o] <= SAME * 1e3).all() and d[c] >= DIFF * 1e3:   # the channel-4 pairs
                pairs.append((i, j, c))
    a = np.radians(np.linspace(-90, 90, 721))
    A, RR = np.meshgrid(a, np.geomspace(0.3, 25000.0, 400), indexing="ij")
    cr, cz = np.clip(RR * np.cos(A), 0, None).ravel(), (50.0 + RR * np.sin(A)).ravel()
    ok = (cz >= 0) & (cz <= ZMAX) & (cr <= RMAX)
    cr, cz = np.concatenate([cr[ok], np.zeros(2001)]), np.concatenate([cz[ok], np.linspace(0, ZMAX, 2001)])
    S = lag_model(cr, cz, perm)
    tree, sub = cKDTree(S), np.arange(0, len(S), 3)

    def gap(dl):
        """Smallest rms (ms) of dl - (L(pa) - L(pb)) over two positions: offsets cancel in dl."""
        dist, j = tree.query(S[sub] - dl)
        best = None
        for b in np.argsort(dist)[:5]:
            x0 = [cr[sub[b]], cz[sub[b]], cr[j[b]], cz[j[b]]]
            m = least_squares(lambda x: dl - (lag_model(x[0], x[1], perm) - lag_model(x[2], x[3], perm)), x0,
                              bounds=([0, 0, 0, 0], [RMAX, ZMAX, RMAX, ZMAX]), x_scale="jac",
                              xtol=1e-12, ftol=1e-14, gtol=1e-12)
            v = float(np.sqrt(np.mean(m.fun ** 2)))
            if best is None or v < best[0]:
                best = (v, m.x)
        return best

    feasible = {}
    ga = np.concatenate([np.linspace(0, 40, 81), np.geomspace(41, 3000, 60)])
    gz = np.concatenate([np.linspace(0, 400, 401), np.linspace(410, ZMAX, 60)])
    GA, GZ = [v.ravel() for v in np.meshgrid(ga, gz, indexing="ij")]
    for i, j, c in pairs:
        la, lb = med[i], med[j]
        v, x = gap(la - lb)
        feasible[(i, j)] = v <= tol
        head = (f"  ch{(1, 4, 5)[c]} pair dev-{i}/{j} (lags {'/'.join(f'{u:.2f}' for u in la)} vs "
                f"{'/'.join(f'{u:.2f}' for u in lb)} ms):")
        if v > tol:
            g = np.array([gap(u - w)[0] for u in L[lab == i] for w in L[lab == j]])
            print(f"{head} not reproducible with common offsets; closest rms {v:.3f} ms; click pairs within "
                  f"0.1 ms {(g <= 0.1).sum()}/{len(g)} (closest {g.min():.3f}, median {np.median(g):.3f} ms)")
            continue
        T = lag_model(GA, GZ, perm) - (la - lb)
        tt = np.stack([T[:, 0], np.zeros(len(T)), T[:, 1], T[:, 2]], 1) * 1e-3
        fb = [fit_converged(tt[s:s + 20000], perm) for s in range(0, len(tt), 20000)]
        rb, zb, rms = (np.concatenate([f[q] for f in fb]) for q in range(3))
        m = rms <= tol * 1e-3
        near = np.minimum(GA[m], rb[m])
        off = la[None, :] - lag_model(GA[m], GZ[m], perm)
        lv = [np.array([np.median(rows[lab == k, IX[f"rl{ch}"]]) for ch in NAMES]) for k in (i, j)]
        obs = (lv[0] - lv[0][1]) - (lv[1] - lv[1][1])
        Da = np.sqrt(GA[m][:, None] ** 2 + (GZ[m][:, None] - perm) ** 2)
        Db = np.sqrt(rb[m][:, None] ** 2 + (zb[m][:, None] - perm) ** 2)
        pred = -20 * np.log10(Da / Da[:, 1:2]) + 20 * np.log10(Db / Db[:, 1:2])
        lev = np.abs(pred - obs[None, :]).max(1)
        print(f"{head} reproducible (closest rms {v:.1e} ms); in every solution within {tol} ms one source is within "
              f"{near.max():.1f} m of the line (nearer source at depth {np.where(GA[m] <= rb[m], GZ[m], zb[m]).min():.0f}-"
              f"{np.where(GA[m] <= rb[m], GZ[m], zb[m]).max():.0f} m); offsets ch1 {off[:, 0].min():+.2f} to "
              f"{off[:, 0].max():+.2f}, ch4 {off[:, 1].min():+.2f} to {off[:, 1].max():+.2f}, ch5 "
              f"{off[:, 2].min():+.2f} to {off[:, 2].max():+.2f} ms; between-source level contrast "
              f"{'/'.join(f'{u:+.1f}' for u in obs)} dB (ch1/3/4/5), spreading predicts it within "
              f"{lev.min():.1f} dB at best")
    # (3) published timing (no offsets) and offsets common to several sources
    keys = sorted({k for p in pairs for k in p[:2]})
    V0 = np.array([med[k] for k in keys]) * 1e-3
    rms0 = fit_converged(np.stack([V0[:, 0], np.zeros(len(V0)), V0[:, 1], V0[:, 2]], 1), perm)[2]
    print(f"  no offsets: sources {', '.join(f'dev-{k} {1000 * v:.3f}' for k, v in zip(keys, rms0))} ms rms "
          f"(fit <= {ADMIT * 1e3} ms: {(rms0 <= ADMIT).sum()}/{len(keys)})")
    tri = sorted({k for p in pairs if feasible[p[:2]] for k in p[:2]})
    for name, ks in (("reproducible channel-4 pairs", tri), ("all channel-4 pairs", keys), ("all development", srcs)):
        V = np.array([med[k] for k in ks]) * 1e-3

        def per(o):
            return fit_converged(np.stack([V[:, 0] - o[0], np.zeros(len(V)), V[:, 1] - o[1], V[:, 2] - o[2]], 1), perm)

        grid = np.array(list(itertools.product(np.arange(-20, 20.1, 2.0), np.arange(-26, 14.1, 2.0),
                                               np.arange(-14, 14.1, 2.0)))) * 1e-3
        tt = np.concatenate([np.stack([V[:, 0] - o[0], np.zeros(len(V)), V[:, 1] - o[1], V[:, 2] - o[2]], 1) for o in grid])
        rr = np.concatenate([fit_converged(tt[s:s + 20000], perm)[2] for s in range(0, len(tt), 20000)])
        ss = (rr.reshape(len(grid), len(V)) ** 2).sum(1)
        best = None
        for g in np.argsort(ss)[:5]:
            mm = minimize(lambda o: float((per(np.array(o) * 1e-3)[2] ** 2).sum()) * 1e6, grid[g] * 1e3,
                          method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-12, maxiter=800))
            if best is None or mm.fun < best.fun:
                best = mm
        rq, zq, rmq, _ = per(best.x * 1e-3)
        print(f"  common offsets, {name} ({len(ks)} sources): best {'/'.join(f'{u:+.2f}' for u in best.x)} ms fits "
              f"{(rmq <= ADMIT).sum()}/{len(ks)} (rms {', '.join(f'{1000 * u:.3f}' for u in rmq)} ms; horizontal ranges "
              f"{', '.join(f'{u:.0f}' for u in rq)} m)")


def write_dump(path):
    if not path:
        return
    import csv
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(DUMP[0]))
        w.writeheader()
        w.writerows(DUMP)
    with open(path.replace(".csv", "-pairs.csv"), "w") as f:
        f.write("a,b,overlap,echo,kind\n" + "".join(f"{x},{y},{o:.1f},{int(e)},{k}\n" for x, y, o, e, k in PAIRS))
    print(f"dumped {len(DUMP)} source clicks and {len(PAIRS)} simultaneous pairs")


def report(label, rows, perm, sigma, details):
    L = localize(rows, perm, sigma)
    adm = L["rms"] <= ADMIT
    zw = L["zq"][2] - L["zq"][0]
    loc = adm & (zw <= 100)
    t = (rows[:, IX["file"]] - 1) * 60 + rows[:, IX["p"]] / FS
    print(f"[{label}] localized (admitted, depth 5-95% width <= 100 m): {loc.sum()}/{len(rows)}")
    if adm.any():
        print(f"[{label}] admitted clicks: median depth {np.median(L['z'][adm]):.0f} m, range {np.median(L['r'][adm]):.0f} m, "
              f"median depth CI width {np.median(zw[adm]):.0f} m, angle CI width {np.median((L['aq'][2] - L['aq'][0])[adm]):.2f} deg")
    keep = adm
    lab = -np.ones(len(rows), int)
    lab[keep] = tracks(t[keep], L["ang"][keep], L["z"][keep], loc[keep])
    ipi, per, med = click_ipi(rows)
    rl = rows[:, IX["rl3"]]
    slant = np.sqrt(L["r"] ** 2 + (L["z"] - perm[1]) ** 2)
    rcl = rl + 20 * np.log10(np.maximum(slant, 1.0))
    srcs = [k for k in np.unique(lab[lab >= 0]) if (lab == k).sum() >= 10]
    print(f"[{label}] clicks with channel-invariant IPI: {np.isfinite(ipi).sum()}/{len(rows)}; "
          f"admitted {np.isfinite(ipi[adm]).sum()}/{adm.sum()}; tracks {len(np.unique(lab[lab >= 0]))}, sources (>=10 clicks) {len(srcs)}")
    info = {}
    for k in srcs:
        m = lab == k
        info[k] = dict(t0=t[m].min(), t1=t[m].max(), n=m.sum(), ang=np.median(L["ang"][m]), angsd=np.std(L["ang"][m]),
                       z=np.median(L["z"][m]), r=np.median(L["r"][m]), nloc=loc[m].sum(),
                       ipi=np.nanmedian(ipi[m]) if np.isfinite(ipi[m]).any() else np.nan, nipi=np.isfinite(ipi[m]).sum(),
                       ipiqr=np.subtract(*np.nanpercentile(ipi[m], [75, 25])) if np.isfinite(ipi[m]).sum() >= 4 else np.nan,
                       rl=np.median(rl[m]))
        if details:
            s = info[k]
            print(f"  source {label}-{k}: t {s['t0']:.1f}-{s['t1']:.1f} s n {s['n']} angle {s['ang']:.1f}+-{s['angsd']:.2f} "
                  f"depth {s['z']:.0f} range {s['r']:.0f} localized {s['nloc']} IPI {1000 * s['ipi']:.3f} ms (n {s['nipi']}, IQR "
                  f"{1000 * s['ipiqr']:.3f}) RL {s['rl']:.1f}")
    pairs = []
    for i, j in itertools.combinations(srcs, 2):
        ov = min(info[i]["t1"], info[j]["t1"]) - max(info[i]["t0"], info[j]["t0"])
        if ov >= 10:
            pairs.append((i, j, ov))
    print(f"[{label}] simultaneous source pairs (overlap >= 10 s): {len(pairs)}")
    rng = np.random.default_rng(7)
    for i, j, ov in pairs:
        mi, mj = (lab == i) & np.isfinite(ipi), (lab == j) & np.isfinite(ipi)
        line = (f"  pair {label}-{i}/{j} overlap {ov:.0f} s angle {info[i]['ang']:.1f} vs {info[j]['ang']:.1f} "
                f"(sd {info[i]['angsd']:.2f}/{info[j]['angsd']:.2f})")
        a_i, a_j = (lab == i), (lab == j)
        line += (f" | AUC RL {auc(rl[a_i], rl[a_j]):.3f} 1/range {auc(-slant[a_i], -slant[a_j]):.3f} "
                 f"range-corrected {auc(rcl[a_i], rcl[a_j]):.3f}")
        if mi.sum() >= 10 and mj.sum() >= 10:
            d = np.median(ipi[mi]) - np.median(ipi[mj])
            p = mannwhitney(ipi[mi], ipi[mj])
            idx = np.flatnonzero(mi | mj)
            labs = lab[idx]
            bins = (t[idx] // 10).astype(int)
            obs = abs(d)
            cnt = 0
            for _ in range(2000):
                perm_l = labs.copy()
                for b in np.unique(bins):
                    w = np.flatnonzero(bins == b)
                    perm_l[w] = rng.permutation(perm_l[w])
                x, y = ipi[idx][perm_l == i], ipi[idx][perm_l == j]
                if len(x) and len(y) and abs(np.median(x) - np.median(y)) >= obs:
                    cnt += 1
            line += (f" | IPI {1000 * np.median(ipi[mi]):.3f} vs {1000 * np.median(ipi[mj]):.3f} ms (n {mi.sum()}/{mj.sum()}) "
                     f"diff {1000 * d:+.3f} MW p {p:.2g} perm p {(cnt + 1) / 2001:.4f}")
        else:
            line += f" | IPI n {mi.sum()}/{mj.sum()} (<10)"
        print(line)
    if details:
        for k in np.flatnonzero(adm)[:0]:
            pass


# ---------------------------------------------------------------- revision R1: geometry-free identity

DUMP, PAIRS = None, []
LINK_GAP, LINK_LAG = 15.0, 0.6e-3
SAME, DIFF = 1.0e-3, 3.0e-3
SEP_MIN = 2.0e-3


def click_ipi_deep(rows):
    """R1: channel-invariant IPI from channels 3, 4 and 5 (at least two within 0.10 ms of their median)."""
    v = np.stack([rows[:, IX[f"ipi{c}"]] for c in (3, 4, 5)], 1)
    with np.errstate(all="ignore"):
        med = np.nanmedian(np.where(np.isfinite(v), v, np.nan), 1)
    agree = (np.abs(v - med[:, None]) <= IPI_AGREE).sum(1)
    return np.where(agree >= 2, med, np.nan)


RAW = (1, 4, 5)


def raw_lags(rows):
    return np.stack([rows[:, IX[f"lag{c}"]] for c in RAW], 1)  # lags relative to channel 3 (s)


def tracks_lag(t, L):
    order = np.argsort(t)
    lab = -np.ones(len(t), int)
    last = []
    for i in order:
        best, bd = -1, 1e9
        for k, (tl, ll) in enumerate(last):
            if t[i] - tl > LINK_GAP:
                continue
            d = np.abs(L[i] - ll)
            if d.max() <= LINK_LAG and np.linalg.norm(d) < bd:
                best, bd = k, np.linalg.norm(d)
        if best < 0:
            last.append((t[i], L[i]))
            lab[i] = len(last) - 1
        else:
            last[best] = (t[i], L[i])
            lab[i] = best
    return lab


def echo_suspect(ti, tj):
    """True if clicks of one track follow the other's at a near-constant delay (< 0.2 s)."""
    for a, b in ((ti, tj), (tj, ti)):
        k = np.searchsorted(a, b) - 1
        ok = k >= 0
        d = b[ok] - a[k[ok]]
        d = d[d < 0.2]
        if len(d) >= 0.5 * len(b) and len(d) >= 5 and np.subtract(*np.percentile(d, [75, 25])) < 0.002:
            return True
    return False


def report_lag(label, rows, details, seed=7, frozen_ipi=False, sep=(SEP_MIN, 1.0), min_n=10, tag="R1"):
    t = (rows[:, IX["file"]] - 1) * 60 + rows[:, IX["p"]] / FS
    L = raw_lags(rows)
    lab = tracks_lag(t, L)
    ipi = click_ipi(rows)[0] if frozen_ipi else click_ipi_deep(rows)
    rl = rows[:, IX["rl3"]]
    srcs = [k for k in np.unique(lab) if (lab == k).sum() >= 10]
    insrc = np.isin(lab, srcs)
    print(f"[{label}] {tag} lag-vector tracks {len(np.unique(lab))}, sources (>=10 clicks) {len(srcs)} holding {insrc.sum()}/{len(rows)} clicks; "
          f"channel-invariant IPI on {np.isfinite(ipi[insrc]).sum()} of them")
    info = {}
    for k in srcs:
        m = lab == k
        info[k] = dict(t0=t[m].min(), t1=t[m].max(), n=int(m.sum()), lag=np.median(L[m], 0), sd=L[m].std(0),
                       ipi=np.nanmedian(ipi[m]) if np.isfinite(ipi[m]).any() else np.nan, nipi=int(np.isfinite(ipi[m]).sum()),
                       ipiqr=np.subtract(*np.nanpercentile(ipi[m], [75, 25])) if np.isfinite(ipi[m]).sum() >= 4 else np.nan,
                       rl=np.median(rl[m]), times=np.sort(t[m]))
        if details:
            s = info[k]
            print(f"  source {label}-{k}: t {s['t0']:.1f}-{s['t1']:.1f} s n {s['n']} lags ch{'/'.join(str(c) for c in RAW)} "
                  f"{'/'.join(f'{1000 * v:.2f}' for v in s['lag'])} ms (sd {1000 * s['sd'].max():.2f}) "
                  f"IPI {1000 * s['ipi']:.3f} (n {s['nipi']}, IQR {1000 * s['ipiqr']:.3f}) RL {s['rl']:.1f}")
    # collinearity: two sources with the same lags on two channels must agree on the third for any straight array
    viol = {0: 0, 1: 0, 2: 0}
    worst = None
    for i, j in (itertools.combinations(srcs, 2) if L.shape[1] == 3 else []):
        d = np.abs(info[i]["lag"] - info[j]["lag"])
        for c in range(3):
            o = [x for x in range(3) if x != c]
            if (d[o] <= SAME).all() and d[c] >= DIFF:
                viol[c] += 1
                if worst is None or d[c] > worst[0]:
                    worst = (d[c], c, i, j)
    print(f"[{label}] source pairs equal (<=1 ms) on two channels but >=3 ms apart on the third: "
          f"ch1 {viol[0]}, ch4 {viol[1]}, ch5 {viol[2]}")
    if worst:
        d, c, i, j = worst
        print(f"   largest: ch{(1, 4, 5)[c]} differs by {1000 * d:.2f} ms between sources {i} (t {info[i]['t0']:.1f}-{info[i]['t1']:.1f}) "
              f"and {j} (t {info[j]['t0']:.1f}-{info[j]['t1']:.1f})")
    pairs = []
    for i, j in itertools.combinations(srcs, 2):
        ov = min(info[i]["t1"], info[j]["t1"]) - max(info[i]["t0"], info[j]["t0"])
        if ov >= 10:
            if sep[0] <= np.abs(info[i]["lag"] - info[j]["lag"]).max() < sep[1]:
                pairs.append((i, j, ov, echo_suspect(info[i]["times"], info[j]["times"])))
    print(f"[{label}] {tag} simultaneous source pairs (overlap >= 10 s, lag separation {1000 * sep[0]:.1f}-{1000 * sep[1]:.0f} ms): "
          f"{len(pairs)}, echo-suspect {sum(p[3] for p in pairs)}")
    rng = np.random.default_rng(seed)
    if DUMP is not None and (tag.startswith("EXPLORATORY close") or tag == "R2 close"):
        for i, j, ov, echo in pairs:
            PAIRS.append((f"{label}-{i}", f"{label}-{j}", ov, echo, "close"))
    if DUMP is not None and tag in ("R1", "R2") and not frozen_ipi:
        for k in np.flatnonzero(np.isin(lab, srcs)):
            DUMP.append(dict(source=f"{label}-{lab[k]}", file=int(rows[k, IX["file"]]), p=int(rows[k, IX["p"]]), t=f"{t[k]:.4f}",
                             lag1=f"{rows[k, IX['lag1']]:.7f}", lag4=f"{rows[k, IX['lag4']]:.7f}", lag5=f"{rows[k, IX['lag5']]:.7f}",
                             ipi="" if not np.isfinite(ipi[k]) else f"{ipi[k]:.7f}", rl3=f"{rl[k]:.2f}"))
        for i, j, ov, echo in pairs:
            PAIRS.append((f"{label}-{i}", f"{label}-{j}", ov, echo, "primary"))
    out = []
    for i, j, ov, echo in pairs:
        a_i, a_j = lab == i, lab == j
        mi, mj = a_i & np.isfinite(ipi), a_j & np.isfinite(ipi)
        sep = np.abs(info[i]["lag"] - info[j]["lag"]).max()
        line = f"  pair {label}-{i}/{j} overlap {ov:.0f} s lag separation {1000 * sep:.2f} ms echo {int(echo)} | AUC RL {auc(rl[a_i], rl[a_j]):.3f}"
        res = dict(i=i, j=j, echo=echo, sep=sep, n=(int(mi.sum()), int(mj.sum())))
        if mi.sum() >= min_n and mj.sum() >= min_n:
            d = np.median(ipi[mi]) - np.median(ipi[mj])
            p = mannwhitney(ipi[mi], ipi[mj])
            idx = np.flatnonzero(mi | mj)
            labs, bins, x_ipi = lab[idx], (t[idx] // 10).astype(int), ipi[idx]
            cnt = 0
            for _ in range(2000):
                pl = labs.copy()
                for b in np.unique(bins):
                    w = np.flatnonzero(bins == b)
                    pl[w] = rng.permutation(pl[w])
                x, y = x_ipi[pl == i], x_ipi[pl == j]
                if len(x) and len(y) and abs(np.median(x) - np.median(y)) >= abs(d):
                    cnt += 1
            pp = (cnt + 1) / 2001
            iqr = max(info[i]["ipiqr"], info[j]["ipiqr"])
            res.update(d=d, p=p, pp=pp, iqr=iqr, auc_ipi=auc(ipi[mi], ipi[mj]))
            line += (f" AUC IPI {res['auc_ipi']:.3f} | IPI {1000 * np.median(ipi[mi]):.3f} vs {1000 * np.median(ipi[mj]):.3f} ms "
                     f"(n {mi.sum()}/{mj.sum()}, IQR max {1000 * iqr:.3f}) diff {1000 * d:+.3f} MW p {p:.2g} perm p {pp:.4f}")
        else:
            line += f" | IPI n {mi.sum()}/{mj.sum()} (<{min_n})"
        out.append(res)
        print(line)
    elig = [r for r in out if "d" in r and not r["echo"]]
    sup = [r for r in elig if abs(r["d"]) >= 0.15e-3 and r["p"] < 0.01 and r["pp"] < 0.05 and r["iqr"] <= 0.15e-3]
    neg = elig and all(abs(r["d"]) < 0.10e-3 for r in elig)
    verdict = "supported" if sup else ("not separated" if neg else ("no eligible pair" if not elig else "inconclusive"))
    print(f"[{label}] {tag} IPI-follows-position: eligible pairs {len(elig)}, meeting support rule {len(sup)} -> {verdict}")
    return lab, info, out


if __name__ == "__main__":
    main()
