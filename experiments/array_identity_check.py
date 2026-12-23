"""Second implementation for the decisive numbers of experiments/array_identity.py.

Written separately: works on the original 288 kHz samples, uses a
linear-phase FIR band-pass (2.5-20 kHz), a squared-signal envelope
smoothed over 0.1 ms instead of the Hilbert envelope, and lags from
explicit time-domain dot products (no FFT). It re-measures the lags
and the inter-pulse interval of every click in the sources named on
the command line, using only the click locators (file, 96 kHz sample
index on channel 3) dumped by the main script with --dump.

    python -I experiments/array_identity_check.py "$D" "$C/clicks.csv" SOURCE [SOURCE ...]
    python -I experiments/array_identity_check.py "$D" "$C/clicks.csv" --all

SOURCE is a label such as eval-12 (as printed by the main script). With
--all every dumped source is re-measured and, post hoc, a source-level
IPI is read from the mean envelope autocorrelation of all its clicks
(channels 3-5), with a click bootstrap and, for each simultaneous pair
in the -pairs.csv file, a label permutation within 10 s bins.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from numpy.lib.stride_tricks import sliding_window_view
from scipy.signal import filtfilt, firwin

FS = 288000
COL = {1: 0, 3: 2, 4: 3, 5: 4}
TAPS = firwin(301, (2500, 20000), pass_zero=False, fs=FS)
BOX = int(0.0001 * FS)


def envelope(x):
    e = np.convolve(x * x, np.ones(BOX) / BOX, mode="same")
    return np.sqrt(e)


def ndot(ref, other):
    """Pearson correlation of ref against every shift of other, by explicit dot products."""
    win = sliding_window_view(other, len(ref))
    r = ref - ref.mean()
    raw = np.array([np.dot(w, r) for w in win])
    s1 = np.array([w.sum() for w in win])
    s2 = np.array([np.dot(w, w) for w in win])
    var = s2 - s1 * s1 / len(ref)
    return raw / (np.sqrt(np.maximum(var, 1e-30)) * np.linalg.norm(r))


def best_lag(ref, other, half, step=6):
    """Coarse search on every step-th envelope sample, then full rate within +-2 coarse steps."""
    rho = ndot(ref[::step], other[::step])
    i = int(np.argmax(rho)) * step
    lo = max(0, i - 2 * step)
    seg = other[lo:i + 2 * step + len(ref)]
    rho = ndot(ref, seg)
    j = int(np.argmax(rho))
    i = lo + j
    rho_i = j
    if 0 < rho_i < len(rho) - 1:
        a, b, c = rho[rho_i - 1], rho[rho_i], rho[rho_i + 1]
        den = a - 2 * b + c
        frac = 0.5 * (a - c) / den if den else 0.0
    else:
        frac = 0.0
    return (i + frac - half) / FS, float(rho[rho_i])


def ipi(env_seg):
    e = env_seg - np.median(env_seg)
    n = len(e)
    lags = np.arange(int(0.0015 * FS), int(0.0060 * FS) + 1)
    ac = np.array([np.dot(e[:n - k], e[k:]) for k in lags]) / np.dot(e, e)
    i = int(np.argmax(ac))
    if ac[i] < 0.2 or i == 0 or i == len(ac) - 1:
        return np.nan
    a, b, c = ac[i - 1], ac[i], ac[i + 1]
    den = a - 2 * b + c
    return (lags[i] + (0.5 * (a - c) / den if den else 0.0)) / FS


LAGS = np.arange(int(0.0015 * FS), int(0.0060 * FS) + 1)


def acf(env_seg):
    e = env_seg - np.median(env_seg)
    n = len(e)
    F = np.fft.rfft(e, 2 * n)
    r = np.fft.irfft(F * np.conj(F))[:n]
    return r[LAGS] / r[0] if r[0] > 0 else np.zeros(len(LAGS))


def peak_ipi(a):
    i = int(np.argmax(a))
    if i == 0 or i == len(a) - 1:
        return np.nan
    x, y, z = a[i - 1], a[i], a[i + 1]
    den = x - 2 * y + z
    return (LAGS[i] + (0.5 * (x - z) / den if den else 0.0)) / FS


def main():
    folder, dump = sys.argv[1], sys.argv[2]
    want = set(sys.argv[3:])
    stack = "--all" in want
    if stack:
        with open(dump) as f:
            want = {r["source"] for r in csv.DictReader(f)}
    acfs = defaultdict(list)
    names = {int(p.name.split("_file")[1][:3]): p for p in Path(folder).glob("mergedwav_*deployment1_file*.wav")}
    clicks = defaultdict(list)
    with open(dump) as f:
        for r in csv.DictReader(f):
            if r["source"] in want:
                clicks[int(r["file"])].append(r)
    res = defaultdict(list)
    for n, rows in sorted(clicks.items()):
        x, fs = sf.read(str(names[n]), dtype="float64")
        assert fs == FS
        for r in rows:
            p0 = int(round(float(r["p"]) * 3))           # 96 kHz index -> 288 kHz
            lo = p0 - int(0.12 * FS)                     # filter only a 0.24 s excerpt around the click
            ex = x[lo:p0 + int(0.12 * FS)]
            y = {c: filtfilt(TAPS, [1.0], ex[:, k]) for c, k in COL.items()}
            env = {c: envelope(v) for c, v in y.items()}
            p = p0 - lo
            seg = env[3][p - int(0.004 * FS):p + int(0.004 * FS)]
            p = p - int(0.004 * FS) + int(np.argmax(seg))  # re-locate the peak at full rate
            a, b = int(0.002 * FS), int(0.010 * FS)
            ref = env[3][p - a:p + b]
            half = int(0.062 * FS)
            lags = {}
            for c in (1, 4, 5):
                other = env[c][p - a - half:p + b + half]
                lg, rho = best_lag(ref, other, half)
                # refine on the waveform within +-0.3 ms
                k = int(0.0003 * FS)
                q = p + int(round(lg * FS))
                wref = y[3][p - int(0.0005 * FS):p + int(0.001 * FS)]
                wo = y[c][q - int(0.0005 * FS) - k:q + int(0.001 * FS) + k]
                win = sliding_window_view(wo, len(wref))
                rr = np.abs((win - win.mean(1, keepdims=True)) @ (wref - wref.mean()))
                rr = rr / (np.linalg.norm(win - win.mean(1, keepdims=True), axis=1) * np.linalg.norm(wref - wref.mean()) + 1e-30)
                j = int(np.argmax(rr))
                lags[c] = (q - k + j - p) / FS
            ip, ac = {}, []
            for c in (3, 4, 5):
                qc = p + int(round(lags.get(c, 0.0) * FS))
                ip[c] = ipi(env[c][qc - int(0.001 * FS):qc + int(0.012 * FS)])
                ac.append(acf(env[c][qc - int(0.001 * FS):qc + int(0.012 * FS)]))
            acfs[r["source"]].append((float(r["t"]), np.mean(ac, 0)))
            v = np.array([ip[3], ip[4], ip[5]])
            med = np.nanmedian(v) if np.isfinite(v).any() else np.nan
            ok = np.isfinite(med) and (np.abs(v - med) <= 0.0001).sum() >= 2
            res[r["source"]].append((lags[1], lags[4], lags[5], med if ok else np.nan,
                                     float(r["lag1"]), float(r["lag4"]), float(r["lag5"]), float(r["ipi"]) if r["ipi"] else np.nan))
    for s in sorted(res):
        a = np.array(res[s])
        d = np.abs(a[:, :3] - a[:, 4:7]) * 1000
        both = np.isfinite(a[:, 3]) & np.isfinite(a[:, 7])
        print(f"{s}: clicks {len(a)} median lags ch1/4/5 {1000 * np.median(a[:, 0]):.2f}/{1000 * np.median(a[:, 1]):.2f}/"
              f"{1000 * np.median(a[:, 2]):.2f} ms; |lag diff vs main| median {np.median(d):.3f} ms, "
              f">0.1 ms {int((d > 0.1).any(1).sum())}; valid IPI {int(np.isfinite(a[:, 3]).sum())} median "
              f"{1000 * np.nanmedian(a[:, 3]) if np.isfinite(a[:, 3]).any() else float('nan'):.3f} ms "
              f"(main {1000 * np.nanmedian(a[:, 7]) if np.isfinite(a[:, 7]).any() else float('nan'):.3f}, "
              f"both valid {int(both.sum())}, within 0.1 ms {int((np.abs(a[both, 3] - a[both, 7]) <= 1e-4).sum())})")

    if not stack:
        return
    print("post hoc source-level IPI (mean envelope autocorrelation, channels 3-5; 90% click bootstrap, 500 draws, seed 5)")
    rng = np.random.default_rng(5)
    srcipi = {}
    for s in sorted(acfs, key=lambda k: (k.split("-")[0], int(k.split("-")[1]))):
        A = np.array([a for _, a in acfs[s]])
        v = peak_ipi(A.mean(0))
        bs = [peak_ipi(A[rng.integers(0, len(A), len(A))].mean(0)) for _ in range(500)]
        lo, hi = np.nanpercentile(bs, [5, 95])
        srcipi[s] = v
        print(f"  {s}: clicks {len(A)} IPI {1000 * v:.3f} ms (90% {1000 * lo:.3f}-{1000 * hi:.3f}), peak acf {A.mean(0).max():.3f}")
    pf = dump.replace(".csv", "-pairs.csv")
    print("post hoc pairs: |delta IPI| of stacked sources vs labels permuted within 10 s bins (1000 draws, seed 9)")
    rng = np.random.default_rng(9)
    with open(pf) as f:
        for r in csv.DictReader(f):
            a, b = r["a"], r["b"]
            ta = np.array([t for t, _ in acfs[a]]); tb = np.array([t for t, _ in acfs[b]])
            A = np.array([x for _, x in acfs[a]]); B = np.array([x for _, x in acfs[b]])
            obs = abs(peak_ipi(A.mean(0)) - peak_ipi(B.mean(0)))
            kind = r.get("kind", "primary")
            if not np.isfinite(obs):
                print(f"  [{kind}] {a} vs {b}: IPI {1000 * srcipi[a]:.3f} vs {1000 * srcipi[b]:.3f} ms, undefined (no ACF peak)")
                continue
            T = np.concatenate([ta, tb]); X = np.vstack([A, B]); lab = np.r_[np.zeros(len(A), int), np.ones(len(B), int)]
            bins = (T // 10).astype(int)
            cnt, cnt_free = 0, 0
            for _ in range(1000):
                pl = lab.copy()
                for g in np.unique(bins):
                    w = np.flatnonzero(bins == g)
                    pl[w] = rng.permutation(pl[w])
                if (pl == 0).any() and (pl == 1).any():
                    d = abs(peak_ipi(X[pl == 0].mean(0)) - peak_ipi(X[pl == 1].mean(0)))
                    cnt += not (d < obs)
                pf_ = rng.permutation(lab)
                d = abs(peak_ipi(X[pf_ == 0].mean(0)) - peak_ipi(X[pf_ == 1].mean(0)))
                cnt_free += not (d < obs)
            mixed = sum(1 for g in np.unique(bins) if len(set(lab[bins == g])) == 2)
            print(f"  [{kind}] {a} vs {b}: IPI {1000 * srcipi[a]:.3f} vs {1000 * srcipi[b]:.3f} ms, |diff| {1000 * obs:.3f} ms, "
                  f"perm p within 10 s bins {(cnt + 1) / 1001:.4f} (bins with both {mixed}), unrestricted {(cnt_free + 1) / 1001:.4f}")


if __name__ == "__main__":
    main()
