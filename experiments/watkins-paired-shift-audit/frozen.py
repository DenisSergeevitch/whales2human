"""Verbatim joint4_v6 and dependencies from #3125, 247799d6b, joint4_bench.py.

Original lines 133-219 and 487-737 (functions), with required imports and
constants. See plan.md for full pins. No witness, baseline or synthetic code.
"""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np
from scipy.fft import ifft, next_fast_len, rfft
from scipy.signal import find_peaks

FS = 40000
MAXLAG_4CH = 0.065
MAXLAG_J4 = 0.060
COH_HW_J4 = int(round(0.0010 * FS))  # +-1 ms (81 samples at 40 kHz)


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
