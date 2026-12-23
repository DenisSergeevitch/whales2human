"""Four-channel source separator of the second gate (outcome-blind by construction).

Detector (unchanged from the first gate, frozen there): band-pass 2-15 kHz, Teager-Kaiser energy,
sqrt, 0.5 ms smoothing; per 2 s block median + K*MAD (K=20); min spacing 10 ms. The
reference channel is the one with the highest median peak/floor ratio.

Delays: waveform GCC-PHAT (band 2-15 kHz, analytic magnitude, normalized to [0,1]) of a
-1/+3 ms Hann-windowed reference template against each other channel within +-70 ms.
Up to KC peaks per channel (>= HMIN, >= 0.5 ms apart), parabolic sub-sample refinement.

Combination + closure: every combination of channel candidates is scored by the mean
GCC height plus the mean closure coherence between the implied arrivals on the
non-reference channel pairs (B-C, B-D, C-D: |normalized analytic xcorr| within +-0.3 ms
of the implied lag). Top M combinations kept per click.

Whole-opening consistency: each candidate vector gets support from the other clicks
within +-W s whose candidates agree within TOL_S on every coordinate (score-weighted).
The chosen vector maximizes own score + support.

Sources: causal running-median gate. A track's reference vector is the median of its
last NMED assigned vectors (allows slow drift); a click joins the nearest active track
(updated within ACTIVE s) within TOL_J on all coordinates, trying its chosen vector
first, then its alternatives; otherwise it opens a new track. Clicks without a
combination scoring >= SMIN are 'unattributed'.

Trains: per track, split at >= SIL s of same-source silence. Only clicks 1-9 of each
train are ever stored or returned (later clicks are only used to test the silence).
"""
import numpy as np, soundfile as sf
from itertools import product
from statistics import median
from scipy.signal import butter, sosfiltfilt, find_peaks
from scipy.fft import rfft, ifft, next_fast_len

FS = 40000
K = 20.0; REFRACT = 0.010; MAXLAG = 0.070
KC = 4; HMIN = 0.12; M = 3; SMIN = 0.25
W = 1.0; TOL_S = 0.0003; TOL_J = 0.0006; NMED = 7; ACTIVE = 3.0
CLOS = 0.0003; TPRE = 0.001; TPOST = 0.003


def load(paths, fs=FS):
    X = []
    for p in paths:
        x, f = sf.read(p, always_2d=True)
        X.append(x[:, 0])   # samples only; rate taken from catalogue (fs), not header
    n = min(map(len, X))
    return [x[:n] for x in X], fs


def band(x, fs=FS):
    sos = butter(4, [2000, min(15000, 0.45 * fs)], btype='band', fs=fs, output='sos')
    return sosfiltfilt(sos, x)


def detect(xb, fs=FS, k=None):
    k = K if k is None else k
    psi = xb[1:-1] ** 2 - xb[:-2] * xb[2:]
    psi = np.sqrt(np.clip(np.concatenate([[0], psi, [0]]), 0, None))
    w = max(1, int(0.0005 * fs)); e = np.convolve(psi, np.ones(w) / w, mode='same')
    thr = np.empty_like(e); nb = int(2 * fs)
    for s in range(0, len(e), nb):
        seg = e[s:s + nb]; m = np.median(seg); mad = np.median(np.abs(seg - m)) + 1e-12
        thr[s:s + nb] = m + k * mad
    pk, _ = find_peaks(e, height=thr, distance=int(REFRACT * fs))
    return pk, e


class GCC:
    def __init__(self, fs=FS, maxlag=MAXLAG):
        self.fs = fs; self.pre = int(TPRE * fs); self.post = int(TPOST * fs)
        self.L = int(maxlag * fs); self.nt = self.pre + self.post
        self.n = next_fast_len(self.nt + 2 * self.L + self.nt)
        f = np.fft.rfftfreq(self.n, 1 / fs)
        self.bandmask = (f >= 2000) & (f <= 15000)
        self.nb = int(self.bandmask.sum()); self.win = np.hanning(self.nt)

    def xcorr(self, tpl, seg):
        """Analytic GCC-PHAT magnitude for lags 0..len(seg)-len(tpl), normalized to [0,1]."""
        S = rfft(seg, self.n); T = rfft(tpl * self.win, self.n)
        R = S * np.conj(T); a = np.abs(R); R = np.where(self.bandmask & (a > 0), R / np.maximum(a, 1e-30), 0)
        Z = np.zeros(self.n, complex); Z[:len(R)] = R; Z[1:len(R) - 1] *= 2
        z = np.abs(ifft(Z)) * self.n / (2 * self.nb)
        return z[:len(seg) - len(tpl) + 1]


def _peaks(r, fs, kc=None, hmin=None):
    kc = KC if kc is None else kc; hmin = HMIN if hmin is None else hmin
    loc, _ = find_peaks(r, height=hmin, distance=max(1, int(0.0005 * fs)))
    if len(loc) == 0:
        return []
    loc = loc[np.argsort(r[loc])[::-1][:kc]]
    out = []
    for i in loc:
        d = 0.0
        if 0 < i < len(r) - 1:
            den = r[i - 1] - 2 * r[i] + r[i + 1]
            if den < 0:
                d = 0.5 * (r[i - 1] - r[i + 1]) / den
        out.append((i + d, float(r[i])))
    return out


def _coh(B, b, c, pb, pc, fs, pre, post, hw):
    """|normalized analytic xcorr| between b-window at pb and c around pc within +-hw samples."""
    a = B[b][pb - pre:pb + post]
    seg = B[c][pc - pre - hw:pc + post + hw]
    if len(a) != pre + post or len(seg) != pre + post + 2 * hw:
        return 0.0
    a = a - a.mean(); na = np.linalg.norm(a) + 1e-12
    v = np.lib.stride_tricks.sliding_window_view(seg, len(a))
    v = v - v.mean(axis=1, keepdims=True)
    r = (v @ a) / (na * (np.linalg.norm(v, axis=1) + 1e-12))
    return float(np.max(np.abs(r)))


def candidates(B, ref, pk, fs=FS):
    """Per reference click: list of (score, vec[3] in s or nan) top-M combinations."""
    g = GCC(fs); others = [c for c in range(len(B)) if c != ref]
    pre, post, L = g.pre, g.post, g.L; n = len(B[0]); hw = int(CLOS * fs)
    out = []
    for p in pk:
        if p - pre - L - 1 < 0 or p + post + L + 1 >= n:
            out.append([]); continue
        tpl = B[ref][p - pre:p + post]
        per = []
        for c in others:
            r = g.xcorr(tpl, B[c][p - pre - L:p + post + L])
            per.append([((i - L) / fs, h) for i, h in _peaks(r, fs)])
        if sum(1 for x in per if x) < 2:
            out.append([]); continue
        opts = [x if x else [(np.nan, 0.0)] for x in per]
        combos = []
        cache = {}
        for combo in product(*[range(len(o)) for o in opts]):
            ds = [opts[k][combo[k]][0] for k in range(3)]; hs = [opts[k][combo[k]][1] for k in range(3)]
            valid = [k for k in range(3) if not np.isnan(ds[k])]
            if len(valid) < 2:
                continue
            cl = []
            for a_, b_ in ((0, 1), (0, 2), (1, 2)):
                if a_ in valid and b_ in valid:
                    key = (a_, combo[a_], b_, combo[b_])
                    if key not in cache:
                        cache[key] = _coh(B, others[a_], others[b_], int(round(p + ds[a_] * fs)), int(round(p + ds[b_] * fs)), fs, pre, post, hw)
                    cl.append(cache[key])
            score = float(np.mean([hs[k] for k in valid])) + float(np.mean(cl))
            combos.append((score, np.array(ds)))
        combos.sort(key=lambda z: -z[0])
        out.append([c for c in combos[:M] if c[0] >= SMIN])
    return out


def _agree(u, v, tol):
    ok = ~(np.isnan(u) | np.isnan(v))
    return ok.sum() >= 2 and np.all(np.abs(u[ok] - v[ok]) <= tol)


def choose(times, cands, w=W, tol=TOL_S):
    """Whole-opening consistency: pick each click's candidate with max own score + support."""
    n = len(times); chosen = [None] * n; order = []
    j0 = 0
    for i in range(n):
        if not cands[i]:
            continue
        while times[j0] < times[i] - w:
            j0 += 1
        best = None
        for m, (s, v) in enumerate(cands[i]):
            sup = 0.0
            j = j0
            while j < n and times[j] <= times[i] + w:
                if j != i and cands[j]:
                    sup += max((s2 for s2, u in cands[j] if _agree(u, v, tol)), default=0.0)
                j += 1
            tot = s + sup
            if best is None or tot > best[0]:
                best = (tot, m, sup)
        chosen[i] = best
    return chosen


def track(times, cands, chosen, tol=TOL_J):
    tracks = []  # dict(last=t, vecs=[...])
    lab = []
    for i, t in enumerate(times):
        if not cands[i]:
            lab.append(-1); continue
        m0 = chosen[i][1]
        order = [m0] + [m for m in range(len(cands[i])) if m != m0]
        hit = None
        for m in order:
            v = cands[i][m][1]; bestd = None
            for j, tr in enumerate(tracks):
                if t - tr['last'] > ACTIVE:
                    continue
                ref = np.nanmedian(np.array(tr['vecs'][-NMED:]), axis=0)
                ok = ~(np.isnan(ref) | np.isnan(v))
                if ok.sum() < 2:
                    continue
                d = np.max(np.abs(ref[ok] - v[ok]))
                if d <= tol and (bestd is None or d < bestd[0]):
                    bestd = (d, j)
            if bestd is not None:
                hit = (bestd[1], v); break
        if hit is None:
            tracks.append(dict(last=t, vecs=[cands[i][m0][1]])); lab.append(len(tracks) - 1)
        else:
            j, v = hit; tracks[j]['last'] = t; tracks[j]['vecs'].append(v); lab.append(j)
    return lab


def trains_first9(times, labels, sil=0.6):
    """Single-source trains split at >= sil same-source silence. Returns (label, first
    up-to-9 click times, reached9). Later clicks are only used to test silence."""
    by = {}
    for t, l in zip(times, labels):
        if l >= 0:
            by.setdefault(l, []).append(t)
    out = []
    for l, ts in by.items():
        first, last = [ts[0]], ts[0]
        for a in ts[1:]:
            if a - last >= sil:
                out.append((l, first, len(first) >= 9)); first = [a]
            elif len(first) < 9:
                first.append(a)
            last = a
        out.append((l, first, len(first) >= 9))
    return out


def opening(g):
    q = g[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    p = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return p if .030 <= p <= .060 else None


# ---- v2: common-mode-robust signatures (ref-channel multipath and multi-pulse shifts are
# common-mode: they move all three delays equally), echo merging, event times ----
TOL_D = 0.0006   # spread tolerance of delay differences (differential signature)
CM_TOL = 0.004   # common-mode tolerance (multi-pulse / ref multipath ambiguity)
ECHO_WIN = 0.040; ECHO_TOL = 0.0006


def sdist(u, v):
    """(spread, common) of v-u over channels valid in both; spread=inf if < 2 valid."""
    ok = ~(np.isnan(u) | np.isnan(v))
    if ok.sum() < 2:
        return np.inf, np.inf
    du = v[ok] - u[ok]
    return float(du.max() - du.min()), float(abs(du.mean()))


def merge_echoes(times, cands, amp):
    """Detections whose matched arrivals on the other channels coincide (same acoustic event
    seen twice on the reference channel: multipath or pulse) are merged; the strongest is kept.
    Returns keep mask, fixed candidate index per kept detection (or None)."""
    n = len(times); keep = np.ones(n, bool); fixed = [None] * n
    for i in range(n):
        if not cands[i] or not keep[i]:
            continue
        j = i + 1
        while j < n and times[j] - times[i] <= ECHO_WIN:
            if keep[j] and cands[j]:
                hit = None
                for mi, (_, u) in enumerate(cands[i]):
                    for mj, (_, v) in enumerate(cands[j]):
                        ai, aj = times[i] + u, times[j] + v
                        ok = ~(np.isnan(ai) | np.isnan(aj))
                        if ok.sum() >= 2 and np.all(np.abs(ai[ok] - aj[ok]) <= ECHO_TOL):
                            hit = (mi, mj); break
                    if hit: break
                if hit:
                    if amp[j] > amp[i]:
                        keep[i] = False; fixed[j] = hit[1]; break
                    keep[j] = False; fixed[i] = hit[0]
            j += 1
    return keep, fixed


def choose2(times, cands, keep, fixed, w=W):
    n = len(times); chosen = [None] * n; j0 = 0
    for i in range(n):
        if not cands[i] or not keep[i]:
            continue
        while times[j0] < times[i] - w:
            j0 += 1
        opts = [fixed[i]] if fixed[i] is not None else range(len(cands[i]))
        best = None
        for m in opts:
            s, v = cands[i][m]; sup = 0.0; j = j0
            while j < n and times[j] <= times[i] + w:
                if j != i and keep[j] and cands[j]:
                    best_j = 0.0
                    for s2, u in cands[j]:
                        sp, cm = sdist(v, u)
                        if sp <= TOL_D and cm <= CM_TOL:
                            best_j = max(best_j, s2)
                    sup += best_j
                j += 1
            if best is None or s + sup > best[0]:
                best = (s + sup, m, sup)
        chosen[i] = best
    return chosen


def track2(times, cands, keep, chosen):
    """Causal running-median gate on (delay vector), matching by differential spread and
    common mode. Returns label per detection: >=0 track, -1 unattributed, -2 merged echo."""
    tracks = []; lab = []
    for i, t in enumerate(times):
        if not keep[i]:
            lab.append(-2); continue
        if not cands[i] or chosen[i] is None:
            lab.append(-1); continue
        m0 = chosen[i][1]
        order = [m0] + [m for m in range(len(cands[i])) if m != m0]
        hit = None
        for m in order:
            v = cands[i][m][1]; bestd = None
            for j, tr in enumerate(tracks):
                if t - tr['last'] > ACTIVE:
                    continue
                with np.errstate(all='ignore'):
                    import warnings
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore')
                        ref = np.nanmedian(np.array(tr['vecs'][-NMED:]), axis=0)
                sp, cm = sdist(ref, v)
                if sp <= TOL_D and cm <= CM_TOL and (bestd is None or (sp, cm) < bestd[0]):
                    bestd = ((sp, cm), j)
            if bestd is not None:
                hit = (bestd[1], v); break
        if hit is None:
            tracks.append(dict(last=t, vecs=[cands[i][m0][1]])); lab.append(len(tracks) - 1)
        else:
            j, v = hit; tracks[j]['last'] = t; tracks[j]['vecs'].append(v); lab.append(j)
    return lab


def event_times(times, cands, chosen, lab):
    """Event time = reference time + mean matched delay over valid channels (mean arrival on
    the other three channels): robust to reference-channel multipath."""
    et = np.array(times, float).copy()
    for i in range(len(times)):
        if lab[i] >= 0:
            v = cands[i][chosen[i][1]][1]
            et[i] = times[i] + np.nanmean(v)
    return et


def separate(B, fs=FS, k=K):
    DK = [detect(b, fs, k) for b in B]
    snr = [float(np.median(e[p]) / np.median(e)) if len(p) else 0 for p, e in DK]
    ref = int(np.argmax(snr)); pk, e = DK[ref]
    times = pk / fs; amp = e[pk]
    cands = candidates(B, ref, pk, fs)
    keep, fixed = merge_echoes(times, cands, amp)
    chosen = choose2(times, cands, keep, fixed)
    lab = track2(times, cands, keep, chosen)
    et = event_times(times, cands, chosen, lab)
    return dict(ref=ref, snr=snr, ndet=[len(d[0]) for d in DK], times=times, et=et, lab=lab, cands=cands, chosen=chosen, amp=amp)


# ---- v3: per-channel candidates, 2-of-3 differential matching (one channel may be aliased by
# the train's own inter-click interval), running-median gate per channel, echo merge on top peaks ----
ECHO_WIN3 = 0.035


def cands_pc(B, ref, pk, fs=FS):
    g = GCC(fs); others = [c for c in range(len(B)) if c != ref]
    pre, post, L = g.pre, g.post, g.L; n = len(B[0]); out = []
    for p in pk:
        if p - pre - L - 1 < 0 or p + post + L + 1 >= n:
            out.append(None); continue
        tpl = B[ref][p - pre:p + post]; per = []
        for c in others:
            r = g.xcorr(tpl, B[c][p - pre - L:p + post + L])
            per.append([((i - L) / fs, h) for i, h in _peaks(r, fs)])
        out.append(per if sum(1 for x in per if x) >= 2 else None)
    return out


def match3(per, r, tol=None, cmtol=None):
    tol = TOL_D if tol is None else tol; cmtol = CM_TOL if cmtol is None else cmtol
    """Best agreement of per-channel candidates with reference vector r (nan allowed).
    Returns (nagree, spread, cm, picks[3] or nan) or None. Needs >= 2 channels agreeing
    after removing one common offset |cm| <= cmtol."""
    best = None
    for k in range(3):
        if np.isnan(r[k]): continue
        for a, _ in per[k]:
            cm = a - r[k]
            if abs(cm) > cmtol: continue
            picks = [np.nan] * 3; picks[k] = a; dev = [0.0]; n = 1
            for l in range(3):
                if l == k or np.isnan(r[l]) or not per[l]: continue
                b = min((x for x, _ in per[l]), key=lambda x: abs(x - r[l] - cm))
                if abs(b - r[l] - cm) <= tol:
                    picks[l] = b; dev.append(b - r[l] - cm); n += 1
            if n >= 2:
                sp = max(dev) - min(dev)
                key = (n, -sp)
                if best is None or key > best[0]:
                    best = (key, n, sp, cm, picks)
    if best is None: return None
    _, n, sp, cm, picks = best
    return n, sp, cm, picks


def merge_echoes3(times, per, amp):
    if ECHO_WIN3 <= 0:
        return np.ones(len(times), bool)
    n = len(times); keep = np.ones(n, bool)
    top = [None if p is None else np.array([x[0][0] if x else np.nan for x in p]) for p in per]
    for i in range(n):
        if top[i] is None or not keep[i]: continue
        j = i + 1
        while j < n and times[j] - times[i] <= ECHO_WIN3:
            if keep[j] and top[j] is not None:
                ai, aj = times[i] + top[i], times[j] + top[j]
                ok = ~(np.isnan(ai) | np.isnan(aj))
                if ok.sum() >= 2 and np.sum(np.abs(ai[ok] - aj[ok]) <= ECHO_TOL) >= 2:
                    if amp[j] > amp[i]:
                        keep[i] = False; break
                    keep[j] = False
            j += 1
    return keep


def track3(times, per, keep):
    """Labels (>=0 track, -1 unattributed, -2 echo) and event times (reference time plus cm, where
    cm = measured minus track delay, so a late reference arrival is subtracted). (Inactive tracks are pruned and each track's running
    median is cached; results are identical to the unpruned loop.)"""
    import warnings
    tracks = []; lab = []; et = np.array(times, float).copy(); active = []

    def _ref(tr):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            return np.nanmedian(np.array(tr['h'][-NMED:]), axis=0)
    for i, t in enumerate(times):
        if not keep[i]:
            lab.append(-2); continue
        if per[i] is None:
            lab.append(-1); continue
        active = [j for j in active if t - tracks[j]['last'] <= ACTIVE]
        best = None
        for j in active:
            r = tracks[j]['r']
            m = match3(per[i], r)
            if m is not None:
                key = (m[0], -m[1], -abs(m[2]))
                if best is None or key > best[0]:
                    best = (key, j, m, r)
        if best is None:
            v = np.array([x[0][0] if x else np.nan for x in per[i]])
            tracks.append(dict(last=t, h=[v])); tracks[-1]['r'] = _ref(tracks[-1]); active.append(len(tracks) - 1); lab.append(len(tracks) - 1)
        else:
            _, j, (nag, sp, cm, picks), r = best
            # history in the track's reference frame: agreeing channels exact, others top peak
            v = np.array([picks[k] - cm if not np.isnan(picks[k]) else (per[i][k][0][0] - cm if per[i][k] else np.nan) for k in range(3)])
            tracks[j]['h'].append(v); tracks[j]['last'] = t; tracks[j]['r'] = _ref(tracks[j]); lab.append(j); et[i] = t + cm
    return lab, et


def separate3(B, fs=FS, k=None):
    DK = [detect(b, fs, k) for b in B]
    snr = [float(np.median(e[p]) / np.median(e)) if len(p) else 0 for p, e in DK]
    ref = int(np.argmax(snr)); pk, e = DK[ref]
    times = pk / fs; amp = e[pk]
    per = cands_pc(B, ref, pk, fs)
    keep = merge_echoes3(times, per, amp)
    lab, et = track3(times, per, keep)
    return dict(ref=ref, snr=snr, ndet=[len(d[0]) for d in DK], times=times, et=et, lab=lab, per=per, amp=amp)


# ---- v4: whole-opening per-channel consistency (alias suppression) + amplitude-gated echoes ----
W4 = 0.6; TOL4 = 0.001; KEEP4 = 2; ECHO_AMP = 0.5


def support_rerank(times, per):
    """Re-rank each channel's candidates by own height + support from the other clicks within
    +-W4 s that have a candidate on the same channel within TOL4 (height-weighted). Aliases from
    the train's own inter-click interval move with the interval and collect little support."""
    n = len(times); out = [None] * n; j0 = 0
    for i in range(n):
        if per[i] is None:
            continue
        while times[j0] < times[i] - W4:
            j0 += 1
        j1 = i
        while j1 + 1 < n and times[j1 + 1] <= times[i] + W4:
            j1 += 1
        new = []
        for k in range(3):
            sc = []
            for a, h in per[i][k]:
                s = h
                for j in range(j0, j1 + 1):
                    if j == i or per[j] is None or not per[j][k]:
                        continue
                    s += max((h2 for b, h2 in per[j][k] if abs(b - a) <= TOL4), default=0.0)
                sc.append((s, a, h))
            sc.sort(key=lambda z: -z[0])
            new.append([(a, h) for s, a, h in sc[:KEEP4]])
        out[i] = new if sum(1 for x in new if x) >= 2 else None
    return out


def merge_echoes4(times, per, amp):
    """Echo = a weaker (amp < ECHO_AMP x) detection within ECHO_WIN3 whose top arrivals on >= 2
    other channels coincide with the earlier detection's."""
    n = len(times); keep = np.ones(n, bool)
    top = [None if p is None else np.array([x[0][0] if x else np.nan for x in p]) for p in per]
    for i in range(n):
        if top[i] is None or not keep[i]: continue
        j = i + 1
        while j < n and times[j] - times[i] <= ECHO_WIN3:
            if keep[j] and top[j] is not None and amp[j] < ECHO_AMP * amp[i]:
                ai, aj = times[i] + top[i], times[j] + top[j]
                ok = ~(np.isnan(ai) | np.isnan(aj))
                if ok.sum() >= 2 and np.sum(np.abs(ai[ok] - aj[ok]) <= ECHO_TOL) >= 2:
                    keep[j] = False
            j += 1
    return keep


def separate4(B, fs=FS, k=None):
    DK = [detect(b, fs, k) for b in B]
    snr = [float(np.median(e[p]) / np.median(e)) if len(p) else 0 for p, e in DK]
    ref = int(np.argmax(snr)); pk, e = DK[ref]
    times = pk / fs; amp = e[pk]
    per = support_rerank(times, cands_pc(B, ref, pk, fs))
    keep = merge_echoes4(times, per, amp)
    lab, et = track3(times, per, keep)
    return dict(ref=ref, snr=snr, ndet=[len(d[0]) for d in DK], times=times, et=et, lab=lab, per=per, amp=amp)
