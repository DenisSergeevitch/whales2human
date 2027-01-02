"""S09 cross-cluster broadband acoustic gaze test (Poly-System with Shifted Characteristics).

Usage:
  Extract features from verified FLACs (discards raw audio immediately):
    python3 -I s09_poly_gaze.py --mode extract --manifest test-files.sha256 \\
        --meta /path/to/bottom_hydrophones.yaml --cache-dir /path/to/cache [--workers 2]

  Score from extracted NPZ cache:
    python3 -I s09_poly_gaze.py --mode score --manifest test-files.sha256 \\
        --meta /path/to/bottom_hydrophones.yaml --cache-dir /path/to/cache --out-dir results
"""
import argparse
import csv
import hashlib
import io
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml
from scipy.ndimage import uniform_filter1d
from scipy.optimize import least_squares
from scipy.signal import butter, find_peaks, sosfilt

URL = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones/flac/"
NAMES = ["A1", "A2", "A3", "C", "B1", "B2", "B3"]
MOVED_UTC = datetime(2023, 12, 11, 10, 0, tzinfo=timezone.utc).timestamp()

# Acoustic & tracking constants (frozen before scoring Test nights)
SOUND = 1469.0
BIN = 0.0010
TURN = 4e-3
CLOCK = 0.040
WIN = 30.0
NEED = 10
Z_FIXED = -200.0
RMS_MAX_MS = 15.0
DIST_MAX_M = 14000.0
SIG_XY_MAX = 400.0
SPD_MIN, SPD_MAX = 0.3, 3.8
D_NB_MIN = 300.0
COOLDOWN = 20.0
COLLISION_S = 0.050
G_MIN = 0.15
MIN_CLICKS_SIDE = 3
PRIMARY_W = 25.0
SECONDARY_W = 15.0
N_BOOT = 2000
N_SHIFT = 999
SEED = 20261225
DEV_SLOPE_SLHF = 0.1261  # dB/deg, calibrated on 10 spent S09 dev files (p = 2.6e-7)
DEV_SLOPE_HFLF = 0.0653  # dB/deg, calibrated on 10 spent S09 dev files (p = 2.7e-4)

# Spectral extraction constants (matching experiments/who-clicks/clicks.py detector)
SOS_DET = butter(4, [2000, 18000], "bandpass", fs=50000, output="sos").astype(np.float32)
SEG_LEN = 500
SEG_HALF = 250
NFFT = 512
HANN = np.hanning(SEG_LEN).astype(np.float32)
FREQS = np.fft.rfftfreq(NFFT, d=1.0 / 100000.0)
B_LF = (FREQS >= 2000) & (FREQS < 6000)
B_MF = (FREQS >= 6000) & (FREQS < 12000)
B_HF = (FREQS >= 12000) & (FREQS < 36000)
B_FULL = (FREQS >= 2000) & (FREQS < 36000)
NOISE_OFF_START = 1200
NOISE_OFF_END = 700
PAD_BEFORE = 1400

stamp = lambda s: datetime.fromisoformat(str(s)).replace(tzinfo=timezone.utc).timestamp()
when = lambda name: datetime.strptime(name[:20], "%Y-%m-%d--%H-%M-%S").replace(tzinfo=timezone.utc).timestamp()
night_of = lambda name: (datetime.strptime(name[:20], "%Y-%m-%d--%H-%M-%S") - timedelta(hours=12)).strftime("%Y-%m-%d")


def load_manifest(path):
    entries = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        sha, fn = line.split()
        entries.append((fn, sha))
    return entries


def fetch_flac(name):
    for k in range(6):
        try:
            req = urllib.request.Request(URL + name, headers={"User-Agent": "whales2human-s09-poly-gaze/1.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                n, b = int(r.headers["Content-Length"]), r.read()
            if len(b) == n:
                return b
        except Exception as e:
            print(f"  retry {k+1} {name}: {repr(e)[:90]}", flush=True)
        time.sleep(4 * 2 ** k)
    raise IOError(f"Failed to fetch {name}")


def band_metrics(seg, cal_db):
    x = (seg - seg.mean(axis=1, keepdims=True)) * HANN[None, :]
    P = np.abs(np.fft.rfft(x, n=NFFT, axis=1)) ** 2
    e_lf = P[:, B_LF].sum(axis=1)
    e_mf = P[:, B_MF].sum(axis=1)
    e_hf = P[:, B_HF].sum(axis=1)
    e_full = P[:, B_FULL].sum(axis=1) + 1e-20
    cen = (P[:, B_FULL] * FREQS[B_FULL][None, :]).sum(axis=1) / e_full / 1000.0
    return (
        10.0 * np.log10(e_lf + 1e-20) + cal_db,
        10.0 * np.log10(e_mf + 1e-20) + cal_db,
        10.0 * np.log10(e_hf + 1e-20) + cal_db,
        cen,
    )


def extract_bytes(b, cal_dbs):
    zi = np.zeros((len(SOS_DET), 2, 7), np.float32)
    out = [[] for _ in range(7)]
    with sf.SoundFile(io.BytesIO(b)) as f:
        assert (f.samplerate, f.channels) == (200000, 7), (f.samplerate, f.channels)
        at = 0
        tail = np.zeros((PAD_BEFORE, 7), np.float32)
        while True:
            x = f.read(2_000_000, dtype="float32")
            if len(x) < 400:
                break
            x = x[: len(x) // 4 * 4]
            half = x.reshape(-1, 2, 7).mean(1)
            qtr = half.reshape(-1, 2, 7).mean(1)
            y, zi = sosfilt(SOS_DET, qtr, axis=0, zi=zi)
            e = uniform_filter1d(y * y, 100, axis=0)
            pad = np.concatenate([tail, half], axis=0)
            for c in range(7):
                q = e[::5, c]
                med = float(np.median(q))
                thr = med + 8.0 * max(float(np.median(np.abs(q - med))), 1e-14)
                pks = find_peaks(q, height=thr, distance=300)[0]
                if len(pks) == 0:
                    continue
                sig_segs, noi_segs, meta = [], [], []
                for p in pks:
                    a0, z0 = max(0, p * 5 - 5), min(len(e), p * 5 + 6)
                    i = a0 + int(np.argmax(e[a0:z0, c]))
                    t_s = at / 200000.0 + i / 50000.0
                    lev_det = 10.0 * np.log10(e[i, c] + 1e-20) + cal_dbs[c]
                    noi_det = 10.0 * np.log10(med + 1e-20) + cal_dbs[c]
                    idx100 = PAD_BEFORE + 2 * i
                    if idx100 - NOISE_OFF_START < 0 or idx100 + SEG_HALF > len(pad):
                        continue
                    sig_segs.append(pad[idx100 - SEG_HALF : idx100 + SEG_HALF, c])
                    noi_segs.append(pad[idx100 - NOISE_OFF_START : idx100 - NOISE_OFF_END, c])
                    meta.append((t_s, lev_det, noi_det))
                if not sig_segs:
                    continue
                l_lf, l_mf, l_hf, cen = band_metrics(np.asarray(sig_segs, np.float32), cal_dbs[c])
                n_lf, n_mf, n_hf, _ = band_metrics(np.asarray(noi_segs, np.float32), cal_dbs[c])
                for k, (t_s, lev_det, noi_det) in enumerate(meta):
                    out[c].append((t_s, lev_det, noi_det, l_lf[k], n_lf[k], l_mf[k], n_mf[k], l_hf[k], n_hf[k], cen[k]))
            tail = pad[-PAD_BEFORE:]
            at += len(x)
    d = {"seconds": at / 200000.0, "cal_dbs": np.array(cal_dbs, np.float32)}
    for c in range(7):
        arr = np.array(out[c], dtype=np.float64).reshape(-1, 10)
        d[f"t{c}"] = arr[:, 0]
        d[f"f{c}"] = arr[:, 1:].astype(np.float32)
    return d


def mode_extract(args):
    entries = load_manifest(args.manifest)
    cache_dir = Path(args.cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    y = yaml.safe_load(Path(args.meta).read_text())["hydrophones"]
    cal_dbs = [float(y[n]["calibration_dB"]) for n in NAMES]

    def work(item):
        name, expected_sha = item
        out_p = cache_dir / (name[:-5] + ".npz")
        if out_p.exists():
            return f"skip {name}"
        t0 = time.time()
        b = fetch_flac(name)
        sha = hashlib.sha256(b).hexdigest()
        if sha != expected_sha:
            raise ValueError(f"SHA mismatch for {name}: got {sha}, expected {expected_sha}")
        t1 = time.time()
        d = extract_bytes(b, cal_dbs)
        del b
        tmp = out_p.with_suffix(".part")
        with open(tmp, "wb") as f:
            np.savez(f, sha256=sha, sha_ok=True, **d)
        tmp.rename(out_p)
        return f"{name} dl={t1-t0:.1f}s proc={time.time()-t1:.1f}s clicks={[len(d[f't{c}']) for c in range(7)]}"

    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for msg in ex.map(work, entries):
            done += 1
            print(f"[{done}/{len(entries)}] {msg}", flush=True)


def line(t, u, far, mid, need):
    lo, hi = np.searchsorted(u, t - far), np.searchsorted(u, t + far)
    i = np.repeat(np.arange(len(t)), hi - lo)
    if len(i) < need:
        return None
    j = np.concatenate([np.arange(a, b) for a, b in zip(lo, hi)])
    x, d, best = t[i] - mid, u[j] - t[i], (0, 0, 0)
    for b in np.arange(-TURN, TURN + 1e-9, BIN / WIN):
        h = np.bincount(((d - b * x + far + TURN * WIN) / BIN).astype(int))
        if len(h) < 2:
            continue
        h = h[1:] + h[:-1]
        k = int(h.argmax())
        if h[k] > best[0]:
            best = h[k], b, (k + 1) * BIN - far - TURN * WIN
    if best[0] < need:
        return None
    p = np.array(best[1:])
    for width in (2 * BIN, BIN, BIN):
        m = np.abs(d - np.polyval(p, x)) < width
        if m.sum() < need:
            return None
        deg = 2 if m.sum() > 12 and np.ptp(x[m]) > WIN / 2 else 1
        p = np.polyfit(x[m], d[m], deg)
    r = np.abs(d - np.polyval(p, x))
    out, off = np.full(len(t), -1), np.full(len(t), np.inf)
    for a, b, q in zip(i[r < BIN], j[r < BIN], r[r < BIN]):
        if q < off[a]:
            out[a], off[a] = b, q
    s = t[out >= 0] - mid
    return (out, float(np.polyval(p, np.clip(0.0, s.min(), s.max())))) if len(s) else None


def solve_tdoa_xy(pos, tau_dict, z_fixed=Z_FIXED):
    chs = sorted(tau_dict.keys())
    if len(chs) < 5:
        return None
    P = pos[chs]
    tau = np.array([tau_dict[c] for c in chs], float)
    tau -= tau.mean()
    mid = pos[[0, 1, 2, 4, 5, 6]].mean(0)[:2]

    def resid(xy):
        s = np.array([xy[0], xy[1], z_fixed], float)
        d = np.linalg.norm(P - s[None, :], axis=1) / SOUND
        return (d - d.mean()) - tau

    rs = [800.0, 1800.0, 3200.0, 5500.0, 9000.0]
    ths = np.radians(np.arange(0, 360, 20))
    grid = np.array([[mid[0] + r * np.sin(t), mid[1] + r * np.cos(t)] for r in rs for t in ths])
    grid = np.vstack([grid, [mid]])
    S = np.column_stack([grid, np.full(len(grid), z_fixed)])
    D = np.linalg.norm(S[:, None, :] - P[None, :, :], axis=2) / SOUND
    D -= D.mean(axis=1, keepdims=True)
    rms = np.sqrt(np.mean((D - tau[None, :]) ** 2, axis=1))

    best = None
    for idx in np.argsort(rms)[:3]:
        res = least_squares(
            resid, grid[idx], method="trf", loss="soft_l1", f_scale=0.005,
            bounds=([mid[0] - 15000.0, mid[1] - 15000.0], [mid[0] + 15000.0, mid[1] + 15000.0]),
        )
        r_ms = float(np.sqrt(np.mean(resid(res.x) ** 2)) * 1000.0)
        if best is None or r_ms < best[1]:
            best = (res.x, r_ms)

    xy, rms_ms = best
    eps = 1.0
    J = np.column_stack([
        (resid(xy + [eps, 0]) - resid(xy - [eps, 0])) / (2 * eps),
        (resid(xy + [0, eps]) - resid(xy - [0, eps])) / (2 * eps),
    ])
    try:
        cov = np.linalg.inv(J.T @ J)
        sig_xy = float(np.sqrt(max(0.0, np.trace(cov))) * 1e-3)
    except np.linalg.LinAlgError:
        sig_xy = 1e6
    if rms_ms > RMS_MAX_MS or float(np.linalg.norm(xy - mid)) > DIST_MAX_M or sig_xy > SIG_XY_MAX:
        return None
    return xy, rms_ms, sig_xy


def extract_tracks(npz_path, name, Y, pos, cA, cB, far_base):
    start = when(name)
    pre_move = start < MOVED_UTC
    far = far_base.copy()
    if pre_move:
        far[6] += 0.060
        far[:, 6] += 0.060
    fix = []
    for h in NAMES:
        m = Y[h]["time_mapping"]
        u, s = (np.array([stamp(x) for x in m[k]]) for k in ("measurement_utc_times", "measurement_sampling_times"))
        zero = stamp(m["reference_time"])
        fix.append(np.interp(start + 300.0, u, u - zero - np.polyval(m["polynomial_coefficients"], s - zero)))
    z = np.load(npz_path)
    T = [z[f"t{c}"] + fix[c] for c in range(7)]
    F = [z[f"f{c}"] for c in range(7)]
    seconds = float(z["seconds"])

    cross_dets = []
    for s in np.arange(0.0, seconds - WIN + 1.0, WIN):
        mid = s + WIN / 2.0
        win_cross = []
        for tri in [(0, 1, 2), (4, 5, 6)]:
            a, b, c = tri
            other = (4, 5, 6) if a == 0 else (0, 1, 2)
            idx = np.flatnonzero((T[a] >= s) & (T[a] < s + WIN))
            for _ in range(8):
                if len(idx) < NEED:
                    break
                p = line(T[a][idx], T[b], far[a, b], mid, NEED)
                if p is None:
                    break
                on = p[0] >= 0
                q = line(T[a][idx[on]], T[c], far[a, c], mid, NEED)
                if q is None:
                    idx = idx[~on]
                    continue
                own = idx[on][q[0] >= 0]
                idx = np.setdiff1d(idx, own)
                t_own = T[a][own]
                gap = np.diff(t_own)
                if len(gap) < 5 or np.mean(gap < 0.3) >= 0.10 or not (0.35 < np.median(gap) < 2.5):
                    continue
                g = {a: own, b: p[0][on][q[0] >= 0], c: q[0][q[0] >= 0]}
                tau = {a: 0.0, b: p[1], c: q[1]}
                n_other = 0
                for k in (*other, 3):
                    r = line(t_own, T[k], far[a, k], mid, max(8, len(own) // 4))
                    if r is not None:
                        g[k], tau[k] = r[0], r[1]
                        if k in other:
                            n_other += 1
                if n_other < 2:
                    continue
                # Exclude displaced B3 (ch 6) from TDOA solver prior to 2023-12-11T10:00Z
                tau_sol = {k: v for k, v in tau.items() if not (pre_move and k == 6)}
                if sum(k in (0, 1, 2) for k in tau_sol) < 2 or sum(k in (4, 5, 6) for k in tau_sol) < 1:
                    continue
                sol = solve_tdoa_xy(pos, tau_sol)
                if sol is None:
                    continue
                P_xy, rms_ms, sig_xy = sol
                if any(np.linalg.norm(P_xy - d["P"]) < 150.0 and abs(np.median(gap) - d["gap"]) < 0.15 for d in win_cross):
                    continue
                rA = float(np.hypot(np.linalg.norm(P_xy - cA[:2]), 200.0 - abs(cA[2])))
                rB = float(np.hypot(np.linalg.norm(P_xy - cB[:2]), 200.0 - abs(cB[2])))
                tA_tl, tB_tl = 20.0 * np.log10(rA), 20.0 * np.log10(rB)

                clk_rows = []
                for m_i in range(len(own)):
                    cAs = [k for k in (0, 1, 2) if k in g and g[k][m_i] >= 0]
                    cBs = [k for k in (4, 5, 6) if k in g and g[k][m_i] >= 0]
                    if not cAs or not cBs:
                        continue
                    lfA = float(np.median([F[k][g[k][m_i], 2] for k in cAs]))
                    mfA = float(np.median([F[k][g[k][m_i], 4] for k in cAs]))
                    hfA = float(np.median([F[k][g[k][m_i], 6] for k in cAs]))
                    lfB = float(np.median([F[k][g[k][m_i], 2] for k in cBs]))
                    mfB = float(np.median([F[k][g[k][m_i], 4] for k in cBs]))
                    hfB = float(np.median([F[k][g[k][m_i], 6] for k in cBs]))
                    r_ref = rA if a == 0 else rB
                    t_emit = float(t_own[m_i] - r_ref / SOUND)
                    clk_rows.append((t_emit, float(t_own[m_i]), (hfA + tA_tl) - (hfB + tB_tl), (mfA + tA_tl) - (mfB + tB_tl), (hfA - lfA) - (hfB - lfB)))
                if len(clk_rows) < 6:
                    continue
                win_cross.append({
                    "s": float(s), "P": P_xy, "rA": rA, "rB": rB, "gap": float(np.median(gap)),
                    "t_all_own": t_own.copy(), "clk": np.asarray(clk_rows, float),
                })
        cross_dets.extend(win_cross)

    dets = sorted(cross_dets, key=lambda d: d["s"])
    tracks = []
    for d in dets:
        best_i, best_dist = None, 350.0
        for ti, tr in enumerate(tracks):
            last = tr[-1]
            dt = d["s"] - last["s"]
            if 0 < dt <= 90.0:
                dist = float(np.linalg.norm(d["P"] - last["P"]))
                if abs(np.log(d["gap"] / last["gap"])) < 0.40 and dist < min(best_dist, 4.0 * dt + 150.0):
                    best_i, best_dist = ti, dist
        if best_i is not None:
            tracks[best_i].append(d)
        else:
            tracks.append([d])

    out = []
    for tid, tr in enumerate(tracks):
        ts = np.array([d["s"] + WIN / 2.0 for d in tr])
        Ps = np.array([d["P"] for d in tr])
        clks = np.concatenate([d["clk"] for d in tr], axis=0)
        clks = clks[np.argsort(clks[:, 0])]
        keep = [0]
        for i in range(1, len(clks)):
            if clks[i, 0] - clks[keep[-1], 0] > 0.005:
                keep.append(i)
        clks = clks[keep]
        off_emit = float(np.median(clks[:, 0] - clks[:, 1]))
        t_all = np.sort(np.concatenate([d["t_all_own"] for d in tr])) + off_emit
        keep2 = [0]
        for i in range(1, len(t_all)):
            if t_all[i] - t_all[keep2[-1]] > 0.005:
                keep2.append(i)
        out.append({"id": tid, "ts": ts, "Ps": Ps, "clk": clks, "t_emit": t_all[keep2], "pre_move": pre_move})
    return seconds, out


def interp_pos_vel(tr, t_q):
    ts, Ps = tr["ts"], tr["Ps"]
    if t_q < ts[0] - 20.0 or t_q > ts[-1] + 20.0:
        return None, None
    P = np.array([float(np.interp(t_q, ts, Ps[:, 0])), float(np.interp(t_q, ts, Ps[:, 1]))])
    if len(ts) < 2:
        return P, None
    idx = int(np.argmin(np.abs(ts - t_q)))
    if idx == 0:
        dt, v = ts[1] - ts[0], Ps[1] - Ps[0]
    elif idx == len(ts) - 1:
        dt, v = ts[-1] - ts[-2], Ps[-1] - Ps[-2]
    else:
        dt, v = ts[idx + 1] - ts[idx - 1], Ps[idx + 1] - Ps[idx - 1]
    v = v / max(dt, 1e-6)
    spd = float(np.linalg.norm(v))
    return (P, v / spd) if SPD_MIN <= spd <= SPD_MAX else (P, None)


def extract_cues(t_arr):
    cues = []
    if len(t_arr) < 5:
        return cues
    gaps = np.diff(t_arr)
    last_emit = {"pause": -1e9, "restart": -1e9}
    for i, g in enumerate(gaps):
        if g >= 6.0:
            t_last = t_arr[i]
            if int(np.sum((t_arr >= t_last - 15.0) & (t_arr <= t_last))) >= 4 and (t_last + 6.0 - last_emit["pause"]) >= COOLDOWN:
                t_iss = float(t_last + 6.0)
                cues.append(("pause", t_iss))
                last_emit["pause"] = t_iss
    for i in range(len(gaps) - 2):
        if gaps[i] >= 8.0 and (t_arr[i + 3] - t_arr[i + 1]) <= 5.0:
            t_iss = float(t_arr[i + 3])
            if t_iss - last_emit["restart"] >= COOLDOWN:
                cues.append(("restart", t_iss))
                last_emit["restart"] = t_iss
    return cues


def eval_delta(clk_B, t_N, t_center, W):
    ts = clk_B[:, 0]
    idx_n = np.searchsorted(t_N, ts)
    dl = np.where(idx_n > 0, np.abs(ts - t_N[np.maximum(idx_n - 1, 0)]), 1e9)
    dr = np.where(idx_n < len(t_N), np.abs(ts - t_N[np.minimum(idx_n, len(t_N) - 1)]), 1e9)
    clean = np.minimum(dl, dr) > COLLISION_S
    pre = clean & (ts >= t_center - W) & (ts < t_center)
    post = clean & (ts >= t_center) & (ts < t_center + W)
    if pre.sum() < MIN_CLICKS_SIDE or post.sum() < MIN_CLICKS_SIDE:
        return None
    return (
        int(pre.sum()), int(post.sum()),
        float(np.median(clk_B[post, 2]) - np.median(clk_B[pre, 2])),
        float(np.median(clk_B[post, 3]) - np.median(clk_B[pre, 3])),
        float(np.median(clk_B[post, 4]) - np.median(clk_B[pre, 4])),
    )


def d_gaze(g, y):
    gp, gm = g > 0, g < 0
    if gp.sum() < 2 or gm.sum() < 2:
        return np.nan
    return float(y[gp].mean() - y[gm].mean())


def mode_score(args):
    entries = load_manifest(args.manifest)
    cache_dir = Path(args.cache_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    Y = yaml.safe_load(Path(args.meta).read_text())["hydrophones"]
    pos = np.array([[Y[h]["position"][k] for k in ("x_m", "y_m", "z_m")] for h in NAMES], float)
    cA, cB = pos[:3].mean(0), pos[4:].mean(0)
    far_base = np.linalg.norm(pos[:, None] - pos[None], axis=2) / 1465.0 + CLOCK

    prim, plac, sec_w15, sec_iss = [], [], [], []
    # Store raw tracks per file for exact within-file circular time-shift null!
    shift_pool = []
    n_files_used = 0
    n_files_missing = 0
    exclusions = {"no_pos": 0, "no_vel": 0, "close_nb": 0, "small_g": 0, "few_clicks": 0}

    for name, _ in entries:
        npz_p = cache_dir / (name[:-5] + ".npz")
        if not npz_p.exists():
            n_files_missing += 1
            continue
        n_files_used += 1
        night = night_of(name)
        seconds, tracks = extract_tracks(npz_p, name, Y, pos, cA, cB, far_base)
        file_cands = []
        for tr_N in tracks:
            cues = extract_cues(tr_N["t_emit"])
            for cue_type, t_iss in cues:
                P_N, _ = interp_pos_vel(tr_N, t_iss)
                if P_N is None:
                    exclusions["no_pos"] += 1
                    continue
                for tr_B in tracks:
                    if tr_B["id"] == tr_N["id"]:
                        continue
                    P_B, u_v = interp_pos_vel(tr_B, t_iss)
                    if P_B is None:
                        exclusions["no_pos"] += 1
                        continue
                    d_NB = float(np.linalg.norm(P_N - P_B))
                    if d_NB < D_NB_MIN:
                        exclusions["close_nb"] += 1
                        continue
                    if u_v is None:
                        exclusions["no_vel"] += 1
                        continue
                    u_A = (cA[:2] - P_B) / np.linalg.norm(cA[:2] - P_B)
                    u_B = (cB[:2] - P_B) / np.linalg.norm(cB[:2] - P_B)
                    u_N = (P_N - P_B) / d_NB
                    cr = float(u_v[0] * u_N[1] - u_v[1] * u_N[0])
                    t_v = np.sign(cr) * np.array([-u_v[1], u_v[0]])
                    g_head = float(np.dot(t_v, u_A - u_B))
                    if abs(g_head) < G_MIN:
                        exclusions["small_g"] += 1
                        continue
                    t_arr = t_iss + d_NB / SOUND
                    res = eval_delta(tr_B["clk"], tr_N["t_emit"], t_arr, PRIMARY_W)
                    if res is None:
                        exclusions["few_clicks"] += 1
                    else:
                        n_pre, n_post, d_slhf, d_slmf, d_hflf = res
                        prim.append({
                            "file": name, "night": night, "listener_id": f"{name}:{tr_B['id']}",
                            "neighbor_id": f"{name}:{tr_N['id']}", "cue": cue_type,
                            "t_issue": round(t_iss, 3), "t_arr": round(t_arr, 3), "d_NB": round(d_NB, 1),
                            "g_head": round(g_head, 4), "pre_move": int(tr_B["pre_move"]),
                            "n_pre": n_pre, "n_post": n_post,
                            "d_slhf": round(d_slhf, 4), "d_slmf": round(d_slmf, 4), "d_hflf": round(d_hflf, 4),
                        })
                        file_cands.append((tr_B["clk"], tr_N["t_emit"], t_arr, g_head))
                    r_p = eval_delta(tr_B["clk"], tr_N["t_emit"], t_iss - 30.0, PRIMARY_W)
                    if r_p is not None:
                        plac.append({
                            "file": name, "night": night, "listener_id": f"{name}:{tr_B['id']}",
                            "cue": cue_type, "t_plac": round(t_iss - 30.0, 3), "g_head": round(g_head, 4),
                            "d_slhf": round(r_p[2], 4), "d_slmf": round(r_p[3], 4), "d_hflf": round(r_p[4], 4),
                        })
                    r_15 = eval_delta(tr_B["clk"], tr_N["t_emit"], t_arr, SECONDARY_W)
                    if r_15 is not None:
                        sec_w15.append((g_head, r_15[2], r_15[4], cue_type))
                    r_is = eval_delta(tr_B["clk"], tr_N["t_emit"], t_iss, PRIMARY_W)
                    if r_is is not None:
                        sec_iss.append((g_head, r_is[2], r_is[4], cue_type))
        if file_cands:
            shift_pool.append((seconds, file_cands))

    # Write CSV tables
    def write_csv(path, rows):
        if not rows:
            path.write_text("")
            return
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    write_csv(out_dir / "events.csv", prim)
    write_csv(out_dir / "placebo.csv", plac)

    rng = np.random.default_rng(SEED)
    g = np.array([r["g_head"] for r in prim], float)
    y_slhf = np.array([r["d_slhf"] for r in prim], float)
    y_slmf = np.array([r["d_slmf"] for r in prim], float)
    y_hflf = np.array([r["d_hflf"] for r in prim], float)
    nights = np.array([r["night"] for r in prim])
    clusters = np.array([r["listener_id"] for r in prim])
    u_nights = sorted(set(nights.tolist()))
    u_clust = sorted(set(clusters.tolist()))

    D_obs = d_gaze(g, y_slhf)
    D_slmf = d_gaze(g, y_slmf)
    D_hflf = d_gaze(g, y_hflf)
    sd_slhf = float(np.std(y_slhf, ddof=1)) if len(y_slhf) > 1 else np.nan
    sd_hflf = float(np.std(y_hflf, ddof=1)) if len(y_hflf) > 1 else np.nan

    # Weighted slope y_slhf ~ g_head
    slope_obs = float(np.polyfit(g, y_slhf, 1)[0]) if len(g) >= 5 else np.nan

    # Cluster bootstrap 95% CI over listener tracks
    idx_by_cl = [np.flatnonzero(clusters == c) for c in u_clust]
    boot_D = []
    if len(u_clust) >= 3:
        for _ in range(N_BOOT):
            pick = rng.integers(0, len(u_clust), size=len(u_clust))
            ii = np.concatenate([idx_by_cl[k] for k in pick])
            v = d_gaze(g[ii], y_slhf[ii])
            if np.isfinite(v):
                boot_D.append(v)
    ci_lo, ci_hi = (float(np.percentile(boot_D, 2.5)), float(np.percentile(boot_D, 97.5))) if boot_D else (np.nan, np.nan)

    # Placebo stats + cluster bootstrap CI
    gp = np.array([r["g_head"] for r in plac], float)
    yp = np.array([r["d_slhf"] for r in plac], float)
    D_plac = d_gaze(gp, yp)
    plac_boot = []
    if len(plac) >= 5:
        pc = np.array([r["listener_id"] for r in plac])
        upc = sorted(set(pc.tolist()))
        ip_cl = [np.flatnonzero(pc == c) for c in upc]
        if len(upc) >= 3:
            for _ in range(N_BOOT):
                pick = rng.integers(0, len(upc), size=len(upc))
                ii = np.concatenate([ip_cl[k] for k in pick])
                v = d_gaze(gp[ii], yp[ii])
                if np.isfinite(v):
                    plac_boot.append(v)
    plac_ci = (float(np.percentile(plac_boot, 2.5)), float(np.percentile(plac_boot, 97.5))) if plac_boot else (np.nan, np.nan)

    # 999 within-file circular time-shift permutations (preserving Listener B real click series & g_head!)
    null_Ds = []
    if shift_pool and np.isfinite(D_obs):
        for _ in range(N_SHIFT):
            gs_n, ys_n = [], []
            for seconds, fcands in shift_pool:
                delta = float(rng.choice([-1.0, 1.0]) * rng.uniform(40.0, max(41.0, min(260.0, seconds - 40.0))))
                for clk_B, t_N, t_arr, gh in fcands:
                    t_min, t_max = float(clk_B[0, 0]), float(clk_B[-1, 0])
                    span = max(t_max - t_min, 1.0)
                    t_sh = t_min + ((t_arr - t_min + delta) % span)
                    rr = eval_delta(clk_B, t_N, t_sh, PRIMARY_W)
                    if rr is not None:
                        gs_n.append(gh)
                        ys_n.append(rr[2])
            if len(gs_n) >= 6:
                v = d_gaze(np.array(gs_n), np.array(ys_n))
                if np.isfinite(v):
                    null_Ds.append(v)
    p_shift = float((1 + sum(v >= D_obs for v in null_Ds)) / (1 + len(null_Ds))) if null_Ds else np.nan

    # Per-night breakdown & leave-one-night-out
    night_rows = []
    lono = {}
    for nt in u_nights:
        m = nights == nt
        dn = d_gaze(g[m], y_slhf[m])
        dn_hf = d_gaze(g[m], y_hflf[m])
        dl = d_gaze(g[~m], y_slhf[~m])
        lono[nt] = round(dl, 4) if np.isfinite(dl) else None
        night_rows.append({
            "night": nt, "n": int(m.sum()), "n_pos": int((g[m] > 0).sum()), "n_neg": int((g[m] < 0).sum()),
            "D_slhf": round(dn, 4) if np.isfinite(dn) else "", "D_hflf": round(dn_hf, 4) if np.isfinite(dn_hf) else "",
            "lono_D_slhf": round(dl, 4) if np.isfinite(dl) else "",
        })
    write_csv(out_dir / "nights.csv", night_rows)
    lono_vals = [v for v in lono.values() if v is not None]
    min_lono = float(min(lono_vals)) if lono_vals else np.nan

    # Planted head-turn power using ACTUAL scored g_head & sd_slhf + dev-calibrated slope
    power = {}
    if len(g) >= 10 and np.isfinite(sd_slhf) and sd_slhf > 0:
        for frac in (0.5, 1.0):
            pr = {}
            for a_deg in (0, 10, 15, 20, 30):
                hits = 0
                for _ in range(1000):
                    resp = rng.random(len(g)) < frac
                    ys = rng.normal(0.0, sd_slhf, len(g)) + resp * a_deg * DEV_SLOPE_SLHF * g
                    gp_, gm_ = g > 0, g < 0
                    diff = ys[gp_].mean() - ys[gm_].mean()
                    se = np.hypot(ys[gp_].std(ddof=1) / np.sqrt(gp_.sum()), ys[gm_].std(ddof=1) / np.sqrt(gm_.sum()))
                    hits += (diff / se > 1.96) if a_deg > 0 else (abs(diff / se) > 1.96)
                pr[str(a_deg)] = round(100.0 * hits / 1000.0, 1)
            power[f"{int(frac*100)}%"] = pr

    # Secondary slices
    cues_arr = np.array([r["cue"] for r in prim])
    D_pause = d_gaze(g[cues_arr == "pause"], y_slhf[cues_arr == "pause"]) if np.any(cues_arr == "pause") else np.nan
    D_restart = d_gaze(g[cues_arr == "restart"], y_slhf[cues_arr == "restart"]) if np.any(cues_arr == "restart") else np.nan
    D_postdec = d_gaze(g[np.array([r["pre_move"] == 0 for r in prim])], y_slhf[np.array([r["pre_move"] == 0 for r in prim])]) if prim else np.nan
    D_predec = d_gaze(g[np.array([r["pre_move"] == 1 for r in prim])], y_slhf[np.array([r["pre_move"] == 1 for r in prim])]) if prim else np.nan
    D_w15 = d_gaze(np.array([x[0] for x in sec_w15]), np.array([x[1] for x in sec_w15])) if sec_w15 else np.nan
    D_iss = d_gaze(np.array([x[0] for x in sec_iss]), np.array([x[1] for x in sec_iss])) if sec_iss else np.nan

    # Pre-registered gates
    support_ok = bool((len(prim) >= 80) and (len(u_nights) >= 5) and (power.get("100%", {}).get("30", 0.0) >= 80.0))
    g1 = bool(np.isfinite(D_obs) and D_obs > 0 and ci_lo > 0)
    g2 = bool(np.isfinite(p_shift) and p_shift < 0.05)
    g3 = bool(np.isfinite(D_obs) and np.isfinite(D_plac) and (D_obs > D_plac) and ((plac_ci[0] <= 0 <= plac_ci[1]) or D_plac < D_obs / 2.0))
    g4 = bool(np.isfinite(min_lono) and min_lono > 0)
    g5 = bool(np.isfinite(D_hflf) and D_hflf > 0)
    if not support_ok:
        verdict = "INCONCLUSIVE (underpowered)"
    elif g1 and g2 and g3 and g4 and g5:
        verdict = "PASSED"
    elif (not g1) or (not g2):
        verdict = "FAILED (well-powered null)"
    else:
        verdict = "MIXED / PARTIAL"

    summary = {
        "verdict": verdict,
        "files_used": n_files_used,
        "files_missing": n_files_missing,
        "n_primary": len(prim),
        "n_pos": int((g > 0).sum()),
        "n_neg": int((g < 0).sum()),
        "n_nights": len(u_nights),
        "n_listener_tracks": len(u_clust),
        "exclusions": exclusions,
        "D_slhf": round(D_obs, 4) if np.isfinite(D_obs) else None,
        "ci95_slhf": [round(ci_lo, 4), round(ci_hi, 4)] if np.isfinite(ci_lo) else None,
        "slope_slhf_per_g": round(slope_obs, 4) if np.isfinite(slope_obs) else None,
        "sd_slhf": round(sd_slhf, 4) if np.isfinite(sd_slhf) else None,
        "D_hflf": round(D_hflf, 4) if np.isfinite(D_hflf) else None,
        "sd_hflf": round(sd_hflf, 4) if np.isfinite(sd_hflf) else None,
        "D_slmf": round(D_slmf, 4) if np.isfinite(D_slmf) else None,
        "p_shift": round(p_shift, 4) if np.isfinite(p_shift) else None,
        "n_null_shifts": len(null_Ds),
        "null_median": round(float(np.median(null_Ds)), 4) if null_Ds else None,
        "null_p95": round(float(np.percentile(null_Ds, 95)), 4) if null_Ds else None,
        "n_placebo": len(plac),
        "D_placebo": round(D_plac, 4) if np.isfinite(D_plac) else None,
        "ci95_placebo": [round(plac_ci[0], 4), round(plac_ci[1], 4)] if np.isfinite(plac_ci[0]) else None,
        "min_lono_D_slhf": round(min_lono, 4) if np.isfinite(min_lono) else None,
        "D_pause": round(D_pause, 4) if np.isfinite(D_pause) else None,
        "D_restart": round(D_restart, 4) if np.isfinite(D_restart) else None,
        "D_w15": round(D_w15, 4) if np.isfinite(D_w15) else None,
        "D_issue_zero_delay": round(D_iss, 4) if np.isfinite(D_iss) else None,
        "D_pre_dec11_no_b3": round(D_predec, 4) if np.isfinite(D_predec) else None,
        "D_post_dec11": round(D_postdec, 4) if np.isfinite(D_postdec) else None,
        "gates": {"support": support_ok, "G1": g1, "G2": g2, "G3": g3, "G4": g4, "G5": g5},
        "power": power,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["extract", "score"], required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--meta", required=True)
    ap.add_argument("--cache-dir", required=True)
    ap.add_argument("--out-dir", default="results")
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    if args.mode == "extract":
        mode_extract(args)
    else:
        mode_score(args)


if __name__ == "__main__":
    main()
