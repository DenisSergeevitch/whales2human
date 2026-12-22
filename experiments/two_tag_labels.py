"""Caller labels from arrival time on two simultaneous tags (S04, 20 May 2018).

Implements experiments/two-tag-labels-plan.md. Detects clicks in both
60 kHz mono tag clips of an overlapping pair, matches the same click on
both tags by delay consistency, fits the clock offset and drift between
the clips without labels (mode midpoint), and labels each unit by the
side of the two tags its source was on. Then scores the worksheet focal
flags, the "loudest = wearer" rule and the caller-from-audio tool
against those physics labels. Only aggregate numbers and row locators
are printed; per-click tables go to --out (keep outside the repository).

    python -I experiments/two_tag_labels.py --s04 "$D/S04" --stage inventory
    python -I experiments/two_tag_labels.py --s04 "$D/S04" --stage clock
    python -I experiments/two_tag_labels.py --s04 "$D/S04" --stage score [--views "$O/views.csv"]
    python -I experiments/two_tag_labels.py --s04 "$D/S04" --stage levels   # post hoc, after review
    python -I experiments/two_tag_labels.py --self-test
"""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt
from scipy.stats import theilslopes

HERE = Path(__file__).resolve().parent
BAND = (2000, 24000)
SMOOTH = 0.0002          # s, envelope moving average
PEAK_K = 8.0             # candidate peak >= PEAK_K x block noise
MERGE = 0.010            # s, peaks within this of a cluster's first peak merge
ONSET_BACK = 0.012       # s, onset search before the cluster peak
ONSET_K, ONSET_FRAC = 6.0, 0.05
CLIP = 0.999
MAXLAG = 0.040           # s, |delta - tau0|
SUPPORT_DT, SUPPORT_DD, SUPPORT_MIN = 3.0, 0.0003, 3
TRAIN_GAP, TRAIN_MIN = 2.0, 4
ECHO_LAGS, ECHO_TOL = (0.0005, 0.040), 0.0002
WIN, STEP, CL_GAP, CL_MIN, SEP_MIN = 20.0, 5.0, 0.0005, 8, 0.0010
EPS0 = 0.0005            # s, minimum abstention half-width
EXTREME = 0.7
LOUD = -3.0              # dB re tag reference
C = 1500.0
TWIN_DROP = False       # attempt 1 dropped them (see the plan, after scoring)
OVERLAP_RATIO = 2.0     # plan said 3.0; changed label-free after the inventory (addendum)
DECOY_SHIFTS = (0.73, -0.73, 1.71, -1.71, 3.29, -3.29)
LAMBDA = 1.0            # ridge penalty of the level-only model in S3 (as in caller_audio.py)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_s04(folder):
    want = {}
    for name in ("may-audio.sha256", "sensor-shape.sha256", "inputs.sha256"):
        for line in (HERE / name).read_text().splitlines():
            digest, _, rel = line.partition("  ")
            base = rel.split("/")[-1]
            if base.startswith("sw14"):
                want[base] = digest
    files = sorted(p for p in Path(folder).iterdir() if p.suffix in (".flac", ".xls") and p.name.startswith("sw14"))
    bad = [p.name for p in files if p.name in want and sha256(p) != want[p.name]]
    if bad:
        raise SystemExit(f"S04 checksum mismatch: {bad}")
    return sum(p.name in want for p in files), [p.name for p in files if p.name not in want]


# ---------------------------------------------------------------- clicks

_SOS = {}


def bandpass(fs):
    if fs not in _SOS:
        _SOS[fs] = butter(4, BAND, btype="bandpass", fs=fs, output="sos")
    return _SOS[fs]


def envelope(y, fs, chunk=1 << 20):
    """Hilbert envelope in overlapping chunks, then a SMOOTH moving average."""
    n, pad = len(y), int(0.05 * fs)
    env = np.empty(n)
    for s in range(0, n, chunk):
        a, b = max(0, s - pad), min(n, s + chunk + pad)
        e = np.abs(hilbert(y[a:b]))
        env[s:min(n, s + chunk)] = e[s - a:s - a + min(chunk, n - s)]
    k = max(1, int(round(SMOOTH * fs)))
    return np.convolve(env, np.ones(k) / k, mode="same")


def detect(x, fs):
    """Click clusters: onset time (s), peak time, level (dBFS), snr, clipped flag."""
    y = sosfiltfilt(bandpass(fs), x)
    env = envelope(y, fs)
    blk = int(fs)
    nb = int(math.ceil(len(env) / blk))
    noise_b = np.array([np.median(env[i * blk:(i + 1) * blk]) for i in range(nb)])
    noise = np.repeat(noise_b, blk)[:len(env)]
    pk, _ = find_peaks(env, height=PEAK_K * noise, distance=max(1, int(0.0003 * fs)))
    clicks, i, merge = [], 0, int(MERGE * fs)
    last_end = 0
    while i < len(pk):
        j = i
        while j + 1 < len(pk) and pk[j + 1] - pk[i] <= merge:
            j += 1
        grp = pk[i:j + 1]
        m = int(grp[np.argmax(env[grp])])
        thr = max(ONSET_K * noise[m], ONSET_FRAC * env[m])
        lo = max(last_end, m - int(ONSET_BACK * fs), 1)
        seg = env[lo:m + 1]
        above = np.nonzero(seg >= thr)[0]
        k = lo + int(above[0]) if len(above) else m
        # sub-sample linear interpolation of the threshold crossing
        if k > 0 and env[k] > env[k - 1]:
            frac = (thr - env[k - 1]) / (env[k] - env[k - 1])
            onset = (k - 1 + min(max(frac, 0.0), 1.0)) / fs
        else:
            onset = k / fs
        r = int(0.005 * fs)
        win = x[max(0, m - r):m + r + 1]
        clicks.append((onset, m / fs, 20 * math.log10(max(abs(y[m]), np.max(np.abs(y[max(0, m - 30):m + 31]))) + 1e-12),
                       env[m] / noise[m], bool(np.max(np.abs(win)) >= CLIP)))
        last_end = int(grp[-1]) + 1
        i = j + 1
    arr = np.array([c[:4] for c in clicks]) if clicks else np.zeros((0, 4))
    return dict(onset=arr[:, 0], peak=arr[:, 1], level=arr[:, 2], snr=arr[:, 3],
                clip=np.array([c[4] for c in clicks], bool), fs=fs, dur=len(x) / fs)


_CACHE = {}


def clicks_of(path):
    path = Path(path)
    if path not in _CACHE:
        x, fs = sf.read(path, always_2d=True)
        _CACHE[path] = detect(x[:, 0].astype(np.float64), fs)
    return _CACHE[path]


# ---------------------------------------------------------------- overlap

def train_vector(t, dur, bin_s=0.005):
    v = np.zeros(int(math.ceil(dur / bin_s)) + 1)
    np.add.at(v, (np.asarray(t) / bin_s).astype(int), 1)
    return np.minimum(v, 1)


def overlap(ca, cb, bin_s=0.005):
    """Best lag tau0 = t_b - t_a and coincidence score of two click trains over all lags."""
    va, vb = train_vector(ca["onset"], ca["dur"], bin_s), train_vector(cb["onset"], cb["dur"], bin_s)
    vbs = np.minimum(np.convolve(vb, np.ones(5), mode="same"), 1)   # +-2 bins = +-10 ms
    n = len(va) + len(vbs)
    nf = 1 << int(math.ceil(math.log2(n)))
    cc = np.fft.irfft(np.fft.rfft(vbs, nf) * np.conj(np.fft.rfft(va, nf)), nf)
    cc = np.rint(cc).astype(int)
    lags = np.arange(nf)
    lags = np.where(lags > nf // 2, lags - nf, lags) * bin_s       # lag of b relative to a
    best = int(np.argmax(cc))
    far = np.abs(lags - lags[best]) > 5.0
    bg = np.percentile(cc[far], 99.9) if far.any() else 0
    return float(lags[best]), int(cc[best]), float(bg)


def inventory(folder):
    files = sorted(Path(folder).glob("sw140*_Coda_*.flac"), key=lambda p: (p.name.split("_")[0], int(p.stem.split("_")[-1])))
    a_files = [p for p in files if p.name.startswith("sw140a")]
    b_files = [p for p in files if p.name.startswith("sw140b")]
    print("\n## Overlap search, all clip pairs on 20 May 2018 (detected click trains, label-free)")
    for p in files:
        c = clicks_of(p)
        print(f"  {p.stem}: {c['dur']:.1f} s, {len(c['onset'])} click clusters, clipped {int(c['clip'].sum())}")
    found, ratios = [], []
    pairs = [(x, y) for x in a_files for y in b_files] + \
            [(x, y) for i, x in enumerate(a_files) for y in a_files[i + 1:]] + \
            [(x, y) for i, x in enumerate(b_files) for y in b_files[i + 1:]]
    for x, y in pairs:
        tau, n, bg = overlap(clicks_of(x), clicks_of(y))
        ok = n >= 20 and n >= OVERLAP_RATIO * bg
        ratios.append((n / max(bg, 1), x.stem, y.stem, tau, n, bg))
        if ok:
            found.append((x, y, tau))
    ratios.sort(reverse=True)
    for r, xs, ys, tau, n, bg in ratios[:8]:
        print(f"  {'OVERLAP ' if r >= OVERLAP_RATIO and n >= 20 else 'no      '}{xs} / {ys}: tau0 {tau:+.3f} s, "
              f"coincidences {n}, 99.9th pct far lags {bg:.0f}, ratio {r:.2f}")
    print(f"  pairs searched {len(pairs)}; overlapping {len(found)}; ratio of the best non-overlapping pair "
          f"{max([r[0] for r in ratios if not (r[0] >= OVERLAP_RATIO and r[4] >= 20)] or [0]):.2f}")
    return found


# ---------------------------------------------------------------- matching

def match(ca, cb, tau0, shift=0.0):
    """Accepted click pairs (i, j, t_a, delta) with support, then trains."""
    ta, tb = ca["onset"], cb["onset"] + shift
    cand = []
    for i, t in enumerate(ta):
        lo, hi = np.searchsorted(tb, [t + tau0 - MAXLAG, t + tau0 + MAXLAG])
        for j in range(lo, hi):
            cand.append((i, j, t, tb[j] - t))
    if not cand:
        return [], []
    cand = np.array(cand)
    order = np.argsort(cand[:, 2])
    cand = cand[order]
    t, d = cand[:, 2], cand[:, 3]
    sup = np.zeros(len(cand), int)
    lo = 0
    for k in range(len(cand)):
        a = np.searchsorted(t, t[k] - SUPPORT_DT)
        b = np.searchsorted(t, t[k] + SUPPORT_DT, side="right")
        m = np.abs(d[a:b] - d[k]) <= SUPPORT_DD
        m &= (cand[a:b, 0] != cand[k, 0]) & (cand[a:b, 1] != cand[k, 1])
        sup[k] = int(m.sum())
    used_a, used_b, acc = set(), set(), []
    for k in np.lexsort((np.abs(d - tau0), -sup)):
        if sup[k] < SUPPORT_MIN:
            continue
        i, j = int(cand[k, 0]), int(cand[k, 1])
        if i in used_a or j in used_b:
            continue
        used_a.add(i)
        used_b.add(j)
        acc.append((i, j, float(t[k]), float(d[k]), int(sup[k])))
    acc.sort(key=lambda r: r[2])
    return acc, trains(acc)


def trains(acc):
    """Connected components in (t, delta), split at gaps > TRAIN_GAP, >= TRAIN_MIN clicks."""
    n = len(acc)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for k in range(n):
        for m in range(k + 1, n):
            if acc[m][2] - acc[k][2] > SUPPORT_DT:
                break
            if abs(acc[m][3] - acc[k][3]) <= SUPPORT_DD:
                parent[find(m)] = find(k)
    comp = defaultdict(list)
    for k in range(n):
        comp[find(k)].append(k)
    out = []
    for ks in comp.values():
        ks.sort(key=lambda k: acc[k][2])
        piece = [ks[0]]
        for k in ks[1:]:
            if acc[k][2] - acc[piece[-1]][2] > TRAIN_GAP:
                out.append(piece)
                piece = []
            piece.append(k)
        out.append(piece)
    return [p for p in out if len(p) >= TRAIN_MIN]


def echo_screen(acc, trs, ca, cb):
    """Drop trains whose clicks all trail another train's clicks by one constant lag on one tag."""
    drop = set()
    for x, X in enumerate(trs):
        for y, Y in enumerate(trs):
            if x == y or y in drop:
                continue
            for col, tt in ((0, ca["onset"]), (1, cb["onset"])):
                tx = np.sort(tt[[acc[k][col] for k in X]])
                ty = tt[[acc[k][col] for k in Y]]
                idx = np.searchsorted(tx, ty) - 1
                ok = idx >= 0
                if ok.sum() < max(3, 0.8 * len(Y)):
                    continue
                lag = ty[ok] - tx[idx[ok]]
                med = np.median(lag)
                if ECHO_LAGS[0] <= med <= ECHO_LAGS[1] and np.mean(np.abs(lag - med) <= ECHO_TOL) >= 0.8:
                    drop.add(y)
                    break
    return [T for k, T in enumerate(trs) if k not in drop], len(drop)


def twin_screen(acc, trs, clock):
    """Pulse slip: two trains overlapping in time whose delays differ by an IPI (2.8-3.8 ms).
    Keep the one with the smaller |u| (the far tag timed P1 instead of P0 in the other)."""
    info = []
    for T in trs:
        ts = [acc[k][2] for k in T]
        u = np.median([acc[k][3] - off_at(clock, acc[k][2]) for k in T])
        info.append((min(ts), max(ts), u))
    drop = set()
    for x in range(len(trs)):
        for y in range(x + 1, len(trs)):
            (a0, a1, ux), (b0, b1, uy) = info[x], info[y]
            if min(a1, b1) - max(a0, b0) <= 0:
                continue
            if 0.0028 <= abs(ux - uy) <= 0.0038:
                drop.add(x if abs(ux) > abs(uy) else y)
    return [T for k, T in enumerate(trs) if k not in drop], len(drop)


# ---------------------------------------------------------------- clock

def window_midpoints(acc, trs, t0, t1):
    mids = []
    for w0 in np.arange(t0, max(t0 + 1e-9, t1 - WIN) + 1e-9, STEP):
        pieces = []
        for T in trs:
            ds = [acc[k][3] for k in T if w0 <= acc[k][2] < w0 + WIN]
            if ds:
                pieces.append((float(np.median(ds)), len(ds)))
        if not pieces:
            continue
        pieces.sort()
        clusters, cur = [], [pieces[0]]
        for p in pieces[1:]:
            if p[0] - cur[-1][0] > CL_GAP:
                clusters.append(cur)
                cur = []
            cur.append(p)
        clusters.append(cur)
        sup = [(float(np.median(np.repeat([q[0] for q in c], [q[1] for q in c]))), sum(q[1] for q in c))
               for c in clusters if sum(q[1] for q in c) >= CL_MIN]
        if len(sup) >= 2 and sup[-1][0] - sup[0][0] >= SEP_MIN:
            mids.append((w0 + WIN / 2, (sup[0][0] + sup[-1][0]) / 2, (sup[-1][0] - sup[0][0]) / 2, len(sup)))
    return mids


def fit_clock(mids, boot=500, seed=7, fixed_slope=None):
    t = np.array([m[0] for m in mids])
    y = np.array([m[1] for m in mids])
    if fixed_slope is not None:
        sl = fixed_slope
        ic = float(np.median(y - sl * t))
        rng = np.random.default_rng(seed)
        bs = [(sl, float(np.median((y - sl * t)[rng.integers(0, len(t), len(t))]))) for _ in range(boot)]
        return dict(slope=sl, icpt=ic, boot=np.array(bs).reshape(-1, 2), t=t, y=y, h=np.array([m[2] for m in mids]))
    sl, ic, _, _ = theilslopes(y, t)
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(boot):
        k = rng.integers(0, len(t), len(t))
        if len(set(t[k])) < 2:
            continue
        s2, i2, _, _ = theilslopes(y[k], t[k])
        bs.append((s2, i2))
    bs = np.array(bs)
    return dict(slope=sl, icpt=ic, boot=bs, t=t, y=y, h=np.array([m[2] for m in mids]))


def off_at(clock, t):
    return clock["icpt"] + clock["slope"] * np.asarray(t)


def off_sd(clock, t):
    b = clock["boot"]
    return np.std(b[:, 1][:, None] + b[:, 0][:, None] * np.atleast_1d(t)[None, :], axis=0)


def h_at(clock, t):
    """Half separation of the extreme clusters: nearest window's value."""
    i = np.argmin(np.abs(clock["t"] - t))
    return clock["h"][i]


def percentile_clock(acc, t0, t1, quad=False):
    tt, mm = [], []
    for w0 in np.arange(t0, max(t0 + 1e-9, t1 - WIN) + 1e-9, STEP):
        ds = [r[3] for r in acc if w0 <= r[2] < w0 + WIN]
        if len(ds) >= 2 * CL_MIN:
            tt.append(w0 + WIN / 2)
            mm.append((np.percentile(ds, 5) + np.percentile(ds, 95)) / 2)
    tt, mm = np.array(tt), np.array(mm)
    deg = 2 if quad and len(tt) > 3 else 1
    return np.polyfit(tt, mm, deg), tt, mm


# ---------------------------------------------------------------- pair analysis

def analyse_pair(fa, fb, tau0, verbose=True):
    ca, cb = clicks_of(fa), clicks_of(fb)
    acc, trs = match(ca, cb, tau0)
    trs, n_echo = echo_screen(acc, trs, ca, cb)
    t0 = max(0.0, -tau0)
    t1 = min(ca["dur"], cb["dur"] - tau0)
    mids = window_midpoints(acc, trs, t0, t1)
    n_twin = 0
    if len(mids) >= 3:
        kept, n_twin = twin_screen(acc, trs, fit_clock(mids, boot=0))
        if TWIN_DROP:   # attempt 1 only; attempt 2 counts candidates and keeps all trains
            trs = kept
            mids = window_midpoints(acc, trs, t0, t1)
    res = dict(fa=fa, fb=fb, tau0=tau0, ca=ca, cb=cb, acc=acc, trains=trs, n_echo=n_echo, n_twin=n_twin,
               t0=t0, t1=t1, mids=mids)
    if len(mids) >= 3:
        res["clock"] = fit_clock(mids)
    if verbose:
        in_tr = sum(len(T) for T in trs)
        print(f"\n### {fa.stem} / {fb.stem}: tau0 {tau0:+.3f} s, overlap {t1 - t0:.1f} s")
        print(f"  clicks a {len(ca['onset'])}, b {len(cb['onset'])}; accepted pairs {len(acc)}; trains {len(trs)} "
              f"({in_tr} clicks); echo copies dropped {n_echo}; pulse-slip candidates {n_twin} "
              f"({'dropped' if TWIN_DROP else 'kept'})")
        print(f"  windows with two supported clusters: {len(mids)}")
        if "clock" in res:
            ck = res["clock"]
            bs = ck["boot"]
            resid = ck["y"] - off_at(ck, ck["t"])
            print(f"  clock: off(t) = {1000 * ck['icpt']:+.3f} ms + {1e6 * ck['slope']:+.1f} ppm x t; "
                  f"slope 95% boot {1e6 * np.percentile(bs[:, 0], 2.5):+.1f}..{1e6 * np.percentile(bs[:, 0], 97.5):+.1f} ppm; "
                  f"midpoint residual MAD {1000 * np.median(np.abs(resid)):.3f} ms; half separation h median "
                  f"{1000 * np.median(ck['h']):.2f} ms (range {1000 * ck['h'].min():.2f}..{1000 * ck['h'].max():.2f})")
            for q in (False, True):
                coef, tt, mm = percentile_clock(acc, t0, t1, quad=q)
                pred = np.polyval(coef, tt)
                print(f"  percentile midpoint ({'quadratic' if q else 'linear'}): slope at centre "
                      f"{1e6 * np.polyval(np.polyder(coef), (t0 + t1) / 2):+.1f} ppm; differs from mode-midpoint "
                      f"clock by median {1000 * np.median(np.abs(pred - off_at(ck, tt))):.3f} ms")
    return res


def clock_report(res, out=None):
    """Label-free diagnostics: distribution of u = delta - off(t) for trains."""
    if "clock" not in res:
        return
    acc, ck = res["acc"], res["clock"]
    us = []
    for T in res["trains"]:
        u = np.array([acc[k][3] - off_at(ck, acc[k][2]) for k in T])
        us.append(np.median(u))
    us = np.array(us)
    hist, edges = np.histogram(1000 * us, bins=np.arange(-12, 12.5, 1.0))
    print("  train u histogram (ms, 1 ms bins from -12):", " ".join(str(h) for h in hist))
    if out:
        with open(out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["train", "t_a", "delta_ms", "u_ms", "i_a", "j_b"])
            for n, T in enumerate(res["trains"]):
                for k in T:
                    i, j, t, d, s = acc[k]
                    w.writerow([n, f"{t:.5f}", f"{1000 * d:.4f}", f"{1000 * (d - off_at(ck, t)):.4f}", i, j])


# ---------------------------------------------------------------- physics labels

def read_rows(xls):
    sheet = xlrd.open_workbook(xls).sheet_by_index(0)
    rows = []
    for r in range(1, sheet.nrows):
        v = sheet.row_values(r)
        if v[0] == "":
            continue
        rows.append(dict(key=f"{Path(xls).stem}:{r + 1}", focal=None if v[1] == "" else int(v[1]),
                         toa=[float(x) for x in v[4:] if x != ""]))
    return rows


def unit_label(us, ts, clock, eps0=EPS0, shift=0.0):
    """u (s), sigma, side ('a', 'b' or None) for a set of matched clicks."""
    us = np.asarray(us) - shift
    u = float(np.median(us))
    mad = float(np.median(np.abs(us - u))) * 1.4826
    so = float(np.median(off_sd(clock, np.asarray(ts)))) if len(clock["boot"]) else 0.0
    sig = math.sqrt(so ** 2 + (mad / math.sqrt(len(us))) ** 2)
    side = None if abs(u) < max(3 * sig, eps0) else ("a" if u > 0 else "b")
    return u, sig, side


def label_pair(res, folder, shift=0.0, eps0=EPS0, clock=None):
    """Physics labels for annotated views (both tags) and detected trains of one clip pair."""
    acc, ca, cb = res["acc"], res["ca"], res["cb"]
    ck = clock or res["clock"]
    in_train = {}
    for n, T in enumerate(res["trains"]):
        for k in T:
            in_train[k] = n
    by_a = {acc[k][0]: k for k in in_train}
    by_b = {acc[k][1]: k for k in in_train}
    views = []
    for tag, f, clicks, idx in (("sw140a", res["fa"], ca, by_a), ("sw140b", res["fb"], cb, by_b)):
        for row in read_rows(Path(folder) / (f.stem + ".xls")):
            ks = []
            for t in row["toa"]:
                j = int(np.argmin(np.abs(clicks["onset"] - t)))
                if abs(clicks["onset"][j] - t) <= 0.003 and j in idx:
                    ks.append(idx[j])
            v = dict(key=row["key"], tag=tag, focal=row["focal"], n_marks=len(row["toa"]), n_matched=len(ks),
                     pair=f"{res['fa'].stem}/{res['fb'].stem}", trains=sorted({in_train[k] for k in ks}))
            if len(ks) >= 3:
                us = [acc[k][3] - off_at(ck, acc[k][2]) for k in ks]
                v["t"] = float(np.median([acc[k][2] for k in ks]))
                v["d"] = float(np.median([acc[k][3] for k in ks]))
                v["u"], v["sigma"], v["side"] = unit_label(us, [acc[k][2] for k in ks], ck, eps0, shift)
                v["own"] = None if v["side"] is None else (v["side"] == tag[-1])
                v["h"] = h_at(ck, v["t"])
                v["clip"] = bool(any(ca["clip"][acc[k][0]] or cb["clip"][acc[k][1]] for k in ks))
                v["rel"] = float(np.median([ca["level"][acc[k][0]] - cb["level"][acc[k][1]] for k in ks]))
                v["sig_click"] = 1.4826 * float(np.median(np.abs(np.array(us) - np.median(us)))) / math.sqrt(len(us))
            views.append(v)
    trs = []
    la, lb = ca["level"], cb["level"]
    for n, T in enumerate(res["trains"]):
        us = [acc[k][3] - off_at(ck, acc[k][2]) for k in T]
        u, sig, side = unit_label(us, [acc[k][2] for k in T], ck, eps0, shift)
        tm = float(np.median([acc[k][2] for k in T]))
        sc = 1.4826 * float(np.median(np.abs(np.array(us) - np.median(us)))) / math.sqrt(len(us))
        trs.append(dict(n=n, t=tm, size=len(T), u=u, sigma=sig, side=side, sig_click=sc,
                        la=float(np.median(la[[acc[k][0] for k in T]])), lb=float(np.median(lb[[acc[k][1] for k in T]])),
                        clip=bool(ca["clip"][[acc[k][0] for k in T]].any() or cb["clip"][[acc[k][1] for k in T]].any()),
                        h=h_at(ck, tm), pair=f"{res['fa'].stem}/{res['fb'].stem}"))
    for key in ("la", "lb"):
        lv = np.array([t[key] for t in trs])
        q = np.percentile(lv, 75)
        ref = float(np.median(lv[lv >= q]))
        for t in trs:
            t["f1" + key[1]] = t[key] - ref
        res["ref_" + key] = ref
    return views, trs


def wil(k, n):
    if n == 0:
        return (float("nan"), float("nan"))
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    w = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - w, c + w)


def rate(k, n):
    lo, hi = wil(k, n)
    return f"{k}/{n} = {k / n:.1%} [{lo:.1%}, {hi:.1%}]" if n else f"{k}/0"


def verdict(k, n, n_min=20):
    if n < n_min:
        return "inconclusive (too few decided)"
    lo, hi = wil(k, n)
    if k / n <= .05:
        return "consistent / holds"
    if k / n >= .15 and lo > .05:
        return "contradicted / fails"
    return "inconclusive"


def s1_table(views, title):
    print(f"\n## S1 · Focal flags vs physics side {title}")
    groups = defaultdict(Counter)
    for v in views:
        if "u" not in v:
            groups[(v["pair"], v["tag"], v["focal"])]["unmatched"] += 1
            continue
        groups[(v["pair"], v["tag"], v["focal"])][
            "abstain" if v["own"] is None else ("own" if v["own"] else "other")] += 1
    for g in sorted(groups, key=str):
        c = groups[g]
        print(f"  {g[0]} {g[1]} Focal={g[2]}: own {c['own']}, other {c['other']}, abstain {c['abstain']}, "
              f"unmatched (<3 matched clicks) {c['unmatched']}")
    dec = [v for v in views if v.get("own") is not None]
    for f in (1, 0):
        d = [v for v in dec if v["focal"] == f]
        k = sum(not v["own"] for v in d)
        print(f"  Focal={f}: other-side {rate(k, len(d))}; own-side {len(d) - k}")
    f1v = [v for v in dec if v["focal"] == 1]
    k = sum(not v["own"] for v in f1v)
    pairs = {v["pair"] for v in f1v}
    print(f"  contradiction rate H = {rate(k, len(f1v))}; windows with decided focal views {len(pairs)} -> "
          f"{verdict(k, len(f1v)) if len(pairs) >= 2 else 'inconclusive (one window)'}")
    for pr in sorted(pairs):
        d = [v for v in f1v if v["pair"] == pr]
        print(f"    {pr}: H = {rate(sum(not v['own'] for v in d), len(d))}")
    ext = [v for v in f1v if v["own"]]
    if ext:
        print(f"  focal own-side views in the extreme band (|u| >= {EXTREME} h): "
              f"{sum(abs(v['u']) >= EXTREME * v['h'] for v in ext)}/{len(ext)}")
    return k, len(f1v)


def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return float("nan")
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg)))


def s2_trains(trs, title, listing=False):
    print(f"\n## S2 · Loudest = wearer, detected trains {title}")
    out = {}
    dec = [t for t in trs if t["side"] is not None]
    for X in ("a", "b"):
        loud = [t for t in dec if t["f1" + X] >= LOUD]
        k = sum(t["side"] != X for t in loud)
        own = [t["f1" + X] for t in dec if t["side"] == X]
        oth = [t["f1" + X] for t in dec if t["side"] != X]
        print(f"  tag {X}: loud trains (f1 >= {LOUD} dB) decided {len(loud)}, on the other side {rate(k, len(loud))} "
              f"-> {verdict(k, len(loud), 10)}; AUC of f1 own vs other side {auc(own, oth):.3f} ({len(own)}/{len(oth)})")
        for pr in sorted({t['pair'] for t in trs}):
            l2 = [t for t in loud if t["pair"] == pr]
            print(f"    {pr}: loud on {X} other side {rate(sum(t['side'] != X for t in l2), len(l2))}")
        out[X] = (k, len(loud))
    print(f"  trains decided {len(dec)} of {len(trs)} (abstained {len(trs) - len(dec)})")
    # louder tag (relative level, after each tag's reference) vs arrival side
    bad = [t for t in dec if (t["f1a"] - t["f1b"] > 0) != (t["side"] == "a")]
    print(f"  louder tag (f1a vs f1b) disagrees with the arrival side in {rate(len(bad), len(dec))}")
    for pr in sorted({t['pair'] for t in trs}):
        d2 = [t for t in dec if t["pair"] == pr]
        print(f"    {pr}: {rate(sum(t in bad for t in d2), len(d2))}")
    if listing:
        for t in sorted(bad, key=lambda t: (t["pair"], t["t"])):
            print(f"    disagree: {t['pair']} train {t['n']} t_a {t['t']:.2f} s n {t['size']} u {1000 * t['u']:+.2f} ms "
                  f"f1a {t['f1a']:+.1f} f1b {t['f1b']:+.1f} dB clip {t['clip']}")
    return out


def s2_views(views, vcsv, title):
    print(f"\n## S2 · Loudest = wearer, annotated views (f1 from caller-audio) {title}")
    for tag in ("sw140a", "sw140b"):
        d = [v for v in views if v.get("own") is not None and v["tag"] == tag and vcsv.get(v["key"], {}).get("f1") is not None]
        loud = [v for v in d if vcsv[v["key"]]["f1"] >= LOUD]
        k = sum(not v["own"] for v in loud)
        print(f"  {tag}: loud views decided {len(loud)}, on the other side {rate(k, len(loud))} -> "
              f"{verdict(k, len(loud), 10)}; AUC f1 own vs other "
              f"{auc([vcsv[v['key']]['f1'] for v in d if v['own']], [vcsv[v['key']]['f1'] for v in d if not v['own']]):.3f}")
        for pr in sorted({v["pair"] for v in d}):
            l2 = [v for v in loud if v["pair"] == pr]
            print(f"    {pr}: {rate(sum(not v['own'] for v in l2), len(l2))}")


# fit_logistic and predict are copied unchanged from experiments/caller_audio.py
# (the caller-from-audio scorer, #748) so that this script imports nothing
# from another branch; S3 needs them for its level-only model.

def fit_logistic(X, y, lam=LAMBDA):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    pen = np.full(Z.shape[1], lam)
    pen[0] = 0
    for _ in range(100):
        p = 1 / (1 + np.exp(-Z @ w))
        g = Z.T @ (p - y) + pen * w
        H = (Z * (p * (1 - p))[:, None]).T @ Z + np.diag(pen)
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return dict(w=w, mu=mu, sd=sd)


def predict(m, X):
    Z = np.column_stack([np.ones(len(X)), (X - m["mu"]) / m["sd"]])
    return 1 / (1 + np.exp(-Z @ m["w"]))


def s3(views, vcsv, title):
    print(f"\n## S3 · Tool and cues vs physics own side (annotated views) {title}")
    allv = list(vcsv.values())
    tr = [v for v in allv if v["date"] != "2018-05-20" and v["focal"] is not None and v["f1"] is not None
          and v["f3"] is not None]
    m_lvl = fit_logistic(np.array([[v["f1"]] for v in tr]), np.array([v["focal"] for v in tr], float))
    te = [v for v in allv if v["date"] == "2018-05-20" and v["focal"] is not None and v["f1"] is not None
          and v["f3"] is not None]
    sig = {}
    for tag in ("sw140a", "sw140b"):
        f = [v["table_ipi"] for v in te if v["tag"] == tag and v["focal"] == 1 and v["table_ipi"] is not None]
        sig[tag] = float(np.median(f))
    plv = lambda w: float(predict(m_lvl, np.array([[w["f1"]]]))[0])
    d = [v for v in views if v.get("own") is not None and v["key"] in vcsv]
    rules = {
        "tool A (abstain .2-.8)": lambda w: None if w["p_wearer"] is None or .2 < w["p_wearer"] < .8 else int(w["p_wearer"] >= .8),
        "tool A forced (P>=.5)": lambda w: None if w["p_wearer"] is None else int(w["p_wearer"] >= .5),
        "B3 level (abstain .2-.8)": lambda w: None if w["f1"] is None or .2 < plv(w) < .8 else int(plv(w) >= .8),
        "B3 level forced": lambda w: None if w["f1"] is None else int(plv(w) >= .5),
        "B2 audio IPI only": lambda w: None if w["f2"] is None else int(w["f2"] <= .10),
        "B1 table IPI (T-71)": lambda w: None if w["table_ipi"] is None else int(abs(w["table_ipi"] - sig[w["tag"]]) <= .10),
        "Focal flag": lambda w: w["focal"],
    }
    for name, rule in rules.items():
        for scope in ("all",) + tuple(sorted({v["pair"] for v in d})):
            dd = [v for v in d if scope == "all" or v["pair"] == scope]
            c = Counter()
            for v in dd:
                pr = rule(vcsv[v["key"]])
                c[("abst" if pr is None else ("W" if pr else "O")) + ("+" if v["own"] else "-")] += 1
            tp, fn, tn, fp = c["W+"], c["O+"], c["O-"], c["W-"]
            sens = tp / (tp + fn) if tp + fn else float("nan")
            spec = tn / (tn + fp) if tn + fp else float("nan")
            print(f"  {name:25s} {scope:31s} own-side: wearer {tp}, other {fn}, abst {c['abst+']}; other-side: "
                  f"other {tn}, wearer {fp} (hard errors), abst {c['abst-']}; bal acc {(sens + spec) / 2:.3f}")
    for cue, sign in (("f1", 1), ("f2", -1), ("f3", 1), ("p_wearer", 1)):
        pos = [sign * vcsv[v["key"]][cue] for v in d if v["own"] and vcsv[v["key"]][cue] is not None]
        neg = [sign * vcsv[v["key"]][cue] for v in d if not v["own"] and vcsv[v["key"]][cue] is not None]
        print(f"  AUC {'-' if sign < 0 else ''}{cue} own vs other side: {auc(pos, neg):.3f} ({len(pos)}/{len(neg)})")


def rotation_control(views):
    """K2: rotate physics labels among time-ordered annotated views within each window and tag."""
    groups = defaultdict(list)
    for v in views:
        if v.get("own") is not None and v["focal"] is not None:
            groups[(v["pair"], v["tag"])].append(v)
    if not groups:
        print("\n## K2 · no decided focal-flagged views to rotate")
        return
    for g in groups.values():
        g.sort(key=lambda v: v["t"])
    shifts = max(len(g) for g in groups.values())
    obs, null = None, []
    for s_ in range(shifts):
        k = n = 0
        for g in groups.values():
            sides = [v["side"] for v in g]
            r = s_ % len(g)
            sides = sides[r:] + sides[:r]
            for v, sd in zip(g, sides):
                if v["focal"] == 1:
                    n += 1
                    k += sd != v["tag"][-1]
        if s_ == 0:
            obs = (k, n)
        else:
            null.append(k / n)
    null = np.array(null) if null else np.array([float("nan")])
    print(f"\n## K2 · rotated labels within window and tag: observed focal other-side {obs[0]}/{obs[1]} = "
          f"{obs[0] / max(obs[1], 1):.3f}; rotations {len(null)}: median {np.median(null):.3f}, "
          f"min {null.min():.3f}; share of rotations with rate <= observed {np.mean(null <= obs[0] / max(obs[1], 1)):.3f}")


def view_listing(views, vcsv):
    print("\n## Annotated views with >= 3 matched clicks (row locators; u in ms, + = nearer tag a)")
    for v in sorted([v for v in views if "u" in v], key=lambda v: (v["pair"], v["t"])):
        w = vcsv.get(v["key"], {})
        print(f"  {v['key']:22s} t_a {v['t']:7.2f} Focal={v['focal']} delta {1000 * v['d']:+.2f} u {1000 * v['u']:+6.2f} ± {1000 * v['sigma']:.2f} "
              f"side {v['side']} own {v['own']} matched {v['n_matched']}/{v['n_marks']} trains {v['trains']} clip {v['clip']} "
              f"rel a-b {v['rel']:+.1f} dB f1 {None if w.get('f1') is None else round(w['f1'], 1)} "
              f"p {None if w.get('p_wearer') is None else round(w['p_wearer'], 2)}")


def load_views_csv(path):
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            g = lambda k: None if r[k] in ("", "None") else float(r[k])
            out[r["key"]] = dict(key=r["key"], tag=r["tag"], date=r["date"],
                                 focal=None if r["focal"] in ("", "None") else int(r["focal"]),
                                 f1=g("f1"), f2=g("f2"), f3=g("f3"), table_ipi=g("table_ipi"), p_wearer=g("p_wearer"))
    return out


def score(results, folder, views_csv):
    vcsv = load_views_csv(views_csv) if views_csv else {}
    views, trs = [], []
    for res in results:
        if "clock" not in res:
            print(f"  {res['fa'].stem}/{res['fb'].stem}: no clock, no labels")
            continue
        v, t = label_pair(res, folder)
        views += v
        trs += t
    print("\n## Units")
    for pr in sorted({v["pair"] for v in views}):
        vv = [v for v in views if v["pair"] == pr]
        tt = [t for t in trs if t["pair"] == pr]
        print(f"  {pr}: annotated views {len(vv)} (marks {sum(v['n_marks'] for v in vv)}), with >=3 matched clicks "
              f"{sum('u' in v for v in vv)}, decided {sum(v.get('own') is not None for v in vv)}; trains {len(tt)} "
              f"({sum(t['size'] for t in tt)} clicks), decided {sum(t['side'] is not None for t in tt)} "
              f"(a {sum(t['side'] == 'a' for t in tt)}, b {sum(t['side'] == 'b' for t in tt)}), with a clipped click "
              f"{sum(t['clip'] for t in tt)}")
    calls = defaultdict(set)
    for v in views:
        if v.get("own") is not None:
            for n in v["trains"]:
                calls[(v["pair"], n)].add(v["key"])
    print(f"  decided annotated views {sum(v.get('own') is not None for v in views)} lie on "
          f"{len(calls)} distinct trains (calls heard on both tags count once per train)")
    s1_table(views, "(primary)")
    s1_table([v for v in views if "u" in v and not v["clip"]], "(views without clipped clicks)")
    s1_table([v for v in views if "u" in v and v["clip"]], "(views with a clipped click)")
    s2_trains(trs, "(primary)", listing=True)
    s2_trains([t for t in trs if not t["clip"]], "(no clipped clicks)")
    if vcsv:
        s2_views(views, vcsv, "(primary)")
    else:
        print("\n## S2 (annotated views) and S3 skipped: they need the per-view features written by "
              "caller_audio.py --out (#748); pass --views")
    dec = [v for v in views if v.get("own") is not None]
    bad = [v for v in dec if (v["rel"] > 0) != (v["side"] == "a")]
    print(f"  annotated views: louder tag by raw relative level (a - b) disagrees with arrival side in {rate(len(bad), len(dec))}")
    if vcsv:
        s3(views, vcsv, "(primary)")
    rotation_control(views)
    print("\n## K3 · offset moved by ± the median half separation h")
    for sgn in (+1, -1):
        vs = []
        for res in results:
            if "clock" in res:
                h = float(np.median(res["clock"]["h"]))
                v, _ = label_pair(res, folder, shift=sgn * h)
                vs += v
        d2 = [v for v in vs if v.get("own") is not None and v["focal"] == 1]
        print(f"  shift {'+' if sgn > 0 else '-'}h: focal other-side {rate(sum(not v['own'] for v in d2), len(d2))}; "
              f"sides a/b among all decided views {sum(v['side'] == 'a' for v in vs if v.get('side'))}/"
              f"{sum(v['side'] == 'b' for v in vs if v.get('side'))}")
    print("\n## Sensitivity · a16/b21 with the a15/b19 drift (same two clocks)")
    ref = [r for r in results if "clock" in r and r["fa"].stem.endswith("15")]
    for res in results:
        if "clock" in res and ref and res is not ref[0]:
            ck = fit_clock(res["mids"], fixed_slope=ref[0]["clock"]["slope"])
            v, _ = label_pair(res, folder, clock=ck)
            d2 = [x for x in v if x.get("own") is not None]
            for f in (1, 0):
                d3 = [x for x in d2 if x["focal"] == f]
                print(f"  {res['fa'].stem}/{res['fb'].stem} slope {1e6 * ck['slope']:+.1f} ppm: Focal={f} other-side "
                      f"{rate(sum(not x['own'] for x in d3), len(d3))}")
    print("\n## Sensitivity · abstention margin 1.0 ms")
    vs = []
    for res in results:
        if "clock" in res:
            v, _ = label_pair(res, folder, eps0=0.001)
            vs += v
    d2 = [v for v in vs if v.get("own") is not None]
    for f in (1, 0):
        d3 = [v for v in d2 if v["focal"] == f]
        print(f"  Focal={f}: other-side {rate(sum(not v['own'] for v in d3), len(d3))}")
    view_listing(views, vcsv)
    return views, trs


def calls_of(views):
    """Group annotated views with >= 3 matched clicks into calls: same window, shared train, within 2 s."""
    vs = [v for v in views if "u" in v]
    parent = list(range(len(vs)))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            if vs[i]["pair"] == vs[j]["pair"] and set(vs[i]["trains"]) & set(vs[j]["trains"]) \
                    and abs(vs[i]["t"] - vs[j]["t"]) <= 2.0:
                parent[find(j)] = find(i)
    groups = defaultdict(list)
    for i in range(len(vs)):
        groups[find(i)].append(vs[i])
    calls = []
    for g in groups.values():
        cred_a = any(v["focal"] == 1 for v in g if v["tag"] == "sw140a")
        cred_b = any(v["focal"] == 1 for v in g if v["tag"] == "sw140b")
        best = min(g, key=lambda v: v["sig_click"])
        calls.append(dict(pair=g[0]["pair"], t=best["t"], u=best["u"], sc=best["sig_click"], rel=best["rel"],
                          clip=any(v["clip"] for v in g), keys=[v["key"] for v in g],
                          credit={(True, False): "A", (False, True): "B", (True, True): "both"}.get((cred_a, cred_b), "neither")))
    return calls


def contrast(xs, ys, slope_sd, dt_max, label, listing=False):
    """Offset-free: D = u_X - u_Y for X expected nearer a, Y nearer b, within dt_max s. Expected D > 0."""
    out = Counter()
    ds = []
    rows = []
    for x in xs:
        for y in ys:
            if x["pair"] != y["pair"] or abs(x["t"] - y["t"]) > dt_max:
                continue
            d = x["u"] - y["u"]
            sd = math.sqrt(x["sc"] ** 2 + y["sc"] ** 2 + (slope_sd[x["pair"]] * abs(x["t"] - y["t"])) ** 2)
            cls = "expected" if d > 2 * sd else ("reversed" if d < -2 * sd else "unresolved")
            out[(x["pair"], cls)] += 1
            ds.append((x["pair"], d))
            rows.append((x, y, d, sd, cls))
    print(f"  {label} (|dt| <= {dt_max:g} s):")
    for pr in sorted({p for p, _ in out}):
        dd = [d for p, d in ds if p == pr]
        print(f"    {pr}: pairs {len(dd)}; expected {out[(pr, 'expected')]}, reversed {out[(pr, 'reversed')]}, "
              f"unresolved {out[(pr, 'unresolved')]}; median D {1000 * np.median(dd):+.2f} ms "
              f"({C * np.median(dd):+.2f} m of two-way path); range {1000 * min(dd):+.2f}..{1000 * max(dd):+.2f} ms")
    if listing:
        for x, y, d, sd, cls in rows:
            print(f"      {x['keys'][0]} vs {y['keys'][0]}: D {1000 * d:+.2f} ± {1000 * sd:.2f} ms {cls}")
    return out


def exploratory(views, trs, results):
    print("\n## Exploratory after scoring · offset-free contrasts (D = u_X - u_Y, clock offset cancels)")
    slope_sd = {f"{r['fa'].stem}/{r['fb'].stem}": float(np.std(r["clock"]["boot"][:, 0]))
                for r in results if "clock" in r}
    print("  drift uncertainty used per window (ppm): " + ", ".join(f"{k} {1e6 * v:.1f}" for k, v in slope_sd.items()))
    calls = calls_of(views)
    print(f"  calls with >= 3 matched clicks: {len(calls)}; credits {dict(Counter(c['credit'] for c in calls))}")
    for pr in sorted({c['pair'] for c in calls}):
        for cr in ("A", "B", "both", "neither"):
            us = [1000 * c["u"] for c in calls if c["pair"] == pr and c["credit"] == cr]
            if us:
                print(f"    {pr} credit {cr:7s}: n {len(us)}, u median {np.median(us):+.2f} ms, range "
                      f"{min(us):+.2f}..{max(us):+.2f}")
    A = [c for c in calls if c["credit"] == "A"]
    B = [c for c in calls if c["credit"] == "B"]
    for dt in (10.0, 30.0):
        contrast(A, B, slope_sd, dt, "credited A-only (X) vs credited B-only (Y)", listing=dt == 10.0)
    for pr in sorted({c['pair'] for c in calls}):
        med = np.median([c["rel"] for c in calls if c["pair"] == pr])
        for c in calls:
            if c["pair"] == pr:
                c["lv"] = "a" if c["rel"] >= med + 6 else ("b" if c["rel"] <= med - 6 else None)
    for dt in (10.0, 30.0):
        contrast([c for c in calls if c.get("lv") == "a"], [c for c in calls if c.get("lv") == "b"], slope_sd, dt,
                 "louder on a by >= 6 dB vs window median (X) vs louder on b (Y), annotated calls")
    tt = [dict(t, sc=t["sig_click"]) for t in trs]
    for dt in (10.0, 30.0):
        contrast([t for t in tt if t["f1a"] >= LOUD and t["f1b"] < LOUD], [t for t in tt if t["f1b"] >= LOUD and t["f1a"] < LOUD],
                 slope_sd, dt, "detected trains loud on a only (X) vs loud on b only (Y)")
    print("  clipped calls excluded:")
    contrast([c for c in A if not c["clip"]], [c for c in B if not c["clip"]], slope_sd, 30.0,
             "credited A-only vs B-only, no clipped click")


def decoys(found):
    print("\n## K1 · decoy shifts of all b clicks (rhythm preserved, link broken)")
    for fa, fb, tau in found:
        ca, cb = clicks_of(fa), clicks_of(fb)
        acc, trs = match(ca, cb, tau)
        trs, _ = echo_screen(acc, trs, ca, cb)
        row = []
        for sh in DECOY_SHIFTS:
            a2, t2 = match(ca, cb, tau, shift=sh)
            t2, _ = echo_screen(a2, t2, ca, cb)
            row.append(f"{sh:+.2f} s: {len(a2)} pairs / {len(t2)} trains")
        print(f"  {fa.stem}/{fb.stem}: true {len(acc)} pairs / {len(trs)} trains; " + "; ".join(row))


def recheck(folder, top=16):
    """Post hoc, label-free (plan, after scoring, item 6): delay-consistent matching at the best lag of the
    highest-scoring a/b clip pairs, with the K1 shifts. Clip pairs that do not overlap are a control that
    cannot land on the same click train."""
    files = sorted(Path(folder).glob("sw140*_Coda_*.flac"), key=lambda p: (p.name.split("_")[0], int(p.stem.split("_")[-1])))
    rows = []
    for x in [p for p in files if p.name.startswith("sw140a")]:
        for y in [p for p in files if p.name.startswith("sw140b")]:
            tau, n, bg = overlap(clicks_of(x), clicks_of(y))
            rows.append((n / max(bg, 1), x.stem, y.stem, x, y, tau))
    rows.sort(key=lambda r: (-r[0], r[1], r[2]))
    print(f"\n## Recheck (post hoc, label-free): matching at the best lag of the {top} best-scoring a/b clip pairs")
    for r, _, _, x, y, tau in rows[:top]:
        ca, cb = clicks_of(x), clicks_of(y)
        acc, trs = match(ca, cb, tau)
        trs, _ = echo_screen(acc, trs, ca, cb)
        dec = [len(match(ca, cb, tau, shift=sh)[0]) for sh in DECOY_SHIFTS]
        print(f"  {x.stem}/{y.stem}: ratio {r:.2f}, tau0 {tau:+.3f} s: accepted {len(acc)}, trains {len(trs)}; "
              f"K1 shifts {', '.join(f'{sh:+.2f} s {k}' for sh, k in zip(DECOY_SHIFTS, dec))}")


# ---------------------------------------------------------------- levels (post hoc, after review)

def credited_codas(res, folder, tag):
    """Codas credited to this tag's wearer (Focal = 1) on this tag: median detected level per coda (dBFS),
    clipped flag and first-mark time (s, own clip). Marks matched to a detected click within 3 ms, as in
    label_pair."""
    f, c = (res["fa"], res["ca"]) if tag == "a" else (res["fb"], res["cb"])
    out = []
    for row in read_rows(Path(folder) / (f.stem + ".xls")):
        if row["focal"] != 1:
            continue
        js = []
        for t in row["toa"]:
            j = int(np.argmin(np.abs(c["onset"] - t)))
            if abs(c["onset"][j] - t) <= 0.003:
                js.append(j)
        if js:
            out.append((float(np.median(c["level"][js])), bool(c["clip"][js].any()), row["toa"][0]))
    return out


def levels(results, folder):
    """Post hoc (maintainer review of #749, 2026-12-22). The score stage's level reference is the median of the
    top quartile of matched-train levels on each tag (label_pair), not the plan's 75th percentile of all clicks,
    and neither is the level of the wearer. Prints three references per tag, the train levels relative to the
    codas credited to that tag's wearer, and S2 rescored under each reference. Does not change the score stage."""
    print("\n## Levels (post hoc, after review): what 0 dB meant and S2 under three references")
    print("  run     = median of the top quartile of matched-train levels (what the score stage used)")
    print("  planned = 75th percentile of all detected clicks in the clip (the plan's wording)")
    print("  credited = median level of the codas credited to this tag's wearer (Focal = 1) on this tag")
    alltr = {"run": [], "planned": [], "credited": []}
    for res in results:
        if "clock" not in res:
            continue
        pr = f"{res['fa'].stem}/{res['fb'].stem}"
        _, trs = label_pair(res, folder)
        acc = res["acc"]
        refs = {}
        print(f"\n### {pr}")
        for tag in ("a", "b"):
            c = res["ca"] if tag == "a" else res["cb"]
            cc = credited_codas(res, folder, tag)
            lv = np.array([x[0] for x in cc])
            ts = [x[2] if tag == "a" else x[2] - res["tau0"] for x in cc]
            refs[tag] = dict(run=res["ref_l" + tag], planned=float(np.percentile(c["level"], 75)),
                             credited=float(np.median(lv)))
            print(f"  tag {tag}: reference run {refs[tag]['run']:+.2f} dBFS, planned {refs[tag]['planned']:+.2f} dBFS, "
                  f"credited {refs[tag]['credited']:+.2f} dBFS")
            print(f"    credited codas {len(cc)}: level range {lv.min():+.2f}..{lv.max():+.2f} dBFS, "
                  f"with a clipped click {sum(x[1] for x in cc)}; first to last credited mark "
                  f"{min(ts):.1f}..{max(ts):.1f} s on the a clock")
        print("  trains (t on the a clock; levels in dBFS and relative to the credited codas on the same tag):")
        for t in sorted(trs, key=lambda t: t["t"]):
            T = res["trains"][t["n"]]
            span = (acc[T[0]][2], acc[T[-1]][2])
            print(f"    train {t['n']:2d} t {span[0]:6.1f}..{span[1]:6.1f} s n {t['size']:3d} u {1000 * t['u']:+6.2f} ms "
                  f"side {t['side'] or '-'} | a {t['la']:+6.1f} ({t['la'] - refs['a']['credited']:+6.1f}) "
                  f"b {t['lb']:+6.1f} ({t['lb'] - refs['b']['credited']:+6.1f}) | run f1a {t['f1a']:+6.1f} "
                  f"f1b {t['f1b']:+6.1f} | clip {t['clip']}")
        for name in alltr:
            for t in trs:
                alltr[name].append(dict(t, f1a=t["la"] - refs["a"][name], f1b=t["lb"] - refs["b"][name]))
    s2_trains(alltr["run"], "(reference as run; same as the frozen score)")
    s2_trains(alltr["planned"], "(post hoc: reference as worded in the plan, all clicks)")
    s2_trains(alltr["credited"], "(post hoc: reference = codas credited to the tag's wearer)", listing=True)
    s2_trains([t for t in alltr["credited"] if not t["clip"]], "(post hoc: credited reference, no clipped clicks)")


# ---------------------------------------------------------------- self-test

def self_test(seed=3, verbose=False):
    """Synthetic: two whales with tags, a third whale, 30 ppm drift, weak far-tag P0."""
    rng = np.random.default_rng(seed)
    fs, dur = 60000, 90.0
    drift, off0 = 30e-6, 0.4123
    n = int(dur * fs)
    xa = rng.normal(0, 2e-4, n)
    xb = rng.normal(0, 2e-4, n + int(1.0 * fs))
    pos = {"A": np.array([0.0, 0.0]), "B": np.array([9.0, 3.0]), "C": np.array([4.0, -12.0])}
    tag = {"a": pos["A"] + [-2.0, 0.0], "b": pos["B"] + [-2.0, 0.0]}
    truth = []

    def put(x, t, amp, p0, ipi=0.0033):
        k = int(round(t * fs))
        if k + 600 >= len(x):
            return
        for m, a in enumerate((p0, 1.0, 0.4)):
            kk = k + int(round(m * ipi * fs))
            w = np.hanning(30) * np.sin(2 * np.pi * 9000 * np.arange(30) / fs)
            x[kk:kk + 30] += amp * a * w
    for who, rate in (("A", 3.0), ("B", 2.5), ("C", 2.0)):
        t = rng.uniform(0.5, 2.0)
        while t < dur - 2:
            for _ in range(5):
                ra = np.linalg.norm(pos[who] - tag["a"])
                rb = np.linalg.norm(pos[who] - tag["b"])
                amp_a = 0.5 / max(ra, 1.0)
                amp_b = 0.5 / max(rb, 1.0)
                ta = t + ra / C
                tb = t + rb / C + off0 + drift * t
                put(xa, ta, amp_a, 1.0 if who == "A" else 0.15)
                put(xb, tb, amp_b, 1.0 if who == "B" else 0.15)
                truth.append((ta, who, (rb - ra) / C))
                t += rng.uniform(0.15, 0.3)
            t += rng.uniform(1.0, 1.0 / rate * 8)
    ca, cb = detect(xa, fs), detect(xb, fs)
    tau, cnt, bg = overlap(ca, cb)
    acc, trs = match(ca, cb, tau)
    trs, _ = echo_screen(acc, trs, ca, cb)
    mids = window_midpoints(acc, trs, 0, dur)
    ck = fit_clock(mids)
    ok = tot = 0
    for T in trs:
        u = np.median([acc[k][3] - off_at(ck, acc[k][2]) for k in T])
        ts = np.median([acc[k][2] for k in T])
        who = Counter(min(truth, key=lambda r: abs(r[0] - acc[k][2]))[1] for k in T).most_common(1)[0][0]
        true_u = (np.linalg.norm(pos[who] - tag["b"]) - np.linalg.norm(pos[who] - tag["a"])) / C
        if abs(u) < EPS0:
            continue
        tot += 1
        ok += np.sign(u) == np.sign(true_u)
        if np.sign(u) != np.sign(true_u) and verbose:
            print(f"  miss: t {ts:.2f} n {len(T)} u {1000 * u:+.2f} ms true {1000 * true_u:+.2f} ms source {who}")
    print(f"self-test: tau0 {tau:+.3f} s (true {off0:+.4f}); drift {1e6 * ck['slope']:.1f} ppm (true 30.0); "
          f"offset at t=0 {1000 * ck['icpt']:.3f} ms (true {1000 * off0:.3f}); trains {len(trs)}; "
          f"side correct {ok}/{tot}")
    good = abs(1e6 * ck["slope"] - 30) <= 5 and tot and ok / tot >= .95
    print("self-test", "PASS" if good else "FAIL")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--s04")
    ap.add_argument("--stage", choices=("inventory", "clock", "score", "recheck", "levels"), default="clock")
    ap.add_argument("--views", help="views.csv written by caller_audio.py --out (#748); "
                    "needed only for S2 on annotated views and S3")
    ap.add_argument("--out", help="folder for per-click tables (outside the repository)")
    ap.add_argument("--skip-verify", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        self_test(verbose=True)
        return
    if not a.skip_verify:
        n_ok, unknown = verify_s04(a.s04)
        print(f"S04 files verified {n_ok}, not in manifests {unknown}")
    found = inventory(a.s04)
    if a.stage == "inventory":
        return
    if a.stage == "recheck":
        recheck(a.s04)
        return
    out = Path(a.out) if a.out else None
    if out:
        out.mkdir(parents=True, exist_ok=True)
    results = []
    for fa, fb, tau in found:
        if not (fa.name.startswith("sw140a") and fb.name.startswith("sw140b")):
            continue
        res = analyse_pair(fa, fb, tau)
        clock_report(res, out / f"{fa.stem}__{fb.stem}.csv" if out else None)
        results.append(res)
    ck = [r["clock"] for r in results if "clock" in r]
    if len(ck) >= 2:
        print("\n## Drift agreement across clip pairs (same two tag clocks)")
        for r in results:
            if "clock" in r:
                b = r["clock"]["boot"][:, 0]
                print(f"  {r['fa'].stem}/{r['fb'].stem}: {1e6 * r['clock']['slope']:+.1f} ppm "
                      f"(boot sd {1e6 * np.std(b):.1f})")
    if a.stage == "levels":
        levels(results, a.s04)
    if a.stage == "score":
        found_ab = [(x, y, t) for x, y, t in found if x.name.startswith("sw140a") and y.name.startswith("sw140b")]
        views, trs = score(results, a.s04, a.views)
        decoys(found_ab)
        exploratory(views, trs, results)
        if out:
            keys = ("key", "tag", "pair", "focal", "n_marks", "n_matched", "t", "u", "sigma", "side", "own", "clip")
            with open(out / "views_physics.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(keys)
                for v in views:
                    w.writerow([v.get(k) for k in keys])
            keys = ("pair", "n", "t", "size", "u", "sigma", "side", "la", "lb", "f1a", "f1b", "clip")
            with open(out / "trains_physics.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(keys)
                for t in trs:
                    w.writerow([t.get(k) for k in keys])


if __name__ == "__main__":
    main()
