"""Short reflection filters on planted pairs in S06 backgrounds. See plan.md."""
from hashlib import file_digest, sha256
from itertools import product
from math import ceil
from pathlib import Path
import sys

import numpy as np
from scipy import linalg, signal
from scipy.io import wavfile

FS, W, L = 96000, 192, 16
CAL, TEST = (1, 5), (9, 13, 17)
CHANNELS = (4, 5)
MANIFEST = "a787d2cb39071b5a55dc0c79afe3e72a360d868d4a00fdf89e8cfc7921bef375"
SOS = signal.butter(4, (15000, 35000), btype="bandpass", fs=FS, output="sos")
ARMS = tuple(product((10, 1), ("plain", "4", "8", "16", "4->12")))
PRIMARY = (10, "8")
J = np.arange(-96, 96)
START = FS*np.arange(1, 59)[:, None] + 8640 + 10080*np.arange(8)
INDEX = START[:, :, None] + J


def require(ok, message):
    if not ok:
        raise ValueError(message)


def recordings(folder):
    manifest = Path("experiments/vertical.sha256").read_text(encoding="utf-8")
    require(sha256(manifest.encode()).hexdigest() == MANIFEST, "manifest mismatch")
    for minute in CAL + TEST:
        digest, name = manifest.splitlines()[minute-1].split()
        path = folder / name
        with path.open("rb") as f:
            require(file_digest(f, "sha256").hexdigest() == digest, name)
        fs, data = wavfile.read(path, mmap=True)
        require(fs == 3*FS and data.shape == (60*fs, 5) and data.dtype == np.int16,
                "expected 60 s five-channel signed 16-bit PCM at 288 kHz")
        yield minute, data


def background(samples):
    x = signal.resample_poly(samples/32768, 1, 3)
    y = signal.sosfiltfilt(SOS, x)
    power = np.median(np.median((y*y).reshape(120, FS//2), axis=1))
    require(np.isfinite(y).all() and np.isfinite(power) and power > 0, "invalid sound")
    return y[INDEX], y[INDEX + 7680], power


def pulses(minute):
    phases = [np.random.Generator(np.random.PCG64(160000 + 100*minute + s))
              .uniform(-np.pi, np.pi, (2, 8)) for s in range(1, 59)]
    angle = 2*np.pi*(18000 + 12000*np.arange(8)/7)[:, None]*J/FS
    return np.exp(-0.5*(J/9)**2)*np.cos(angle + np.asarray(phases)[..., None])


def norm(x, axis=-1):
    n = np.linalg.norm(x, axis=axis)
    require((n > 0).all() and np.isfinite(n).all(), "invalid norm")
    return n


def plant(clean, noise, arm):
    direct, partner, power = noise
    q, delay = arm
    late = clean.copy()
    if delay != "plain":
        for i in range(8):
            d = (4 if i < 4 else 12) if delay == "4->12" else int(delay)
            late[:, :, i, d:] += 0.8*clean[:, :, i, :-d]
    factor = np.sqrt(W*q*power)
    x = direct + factor*clean[:, 0]/norm(clean[:, 0])[..., None]
    y = partner[:, None] - 0.68*factor*late/norm(late)[..., None]
    return x, y  # Both labels share the same direct pulses and background.


def scores(x, y):
    """Rows are trains, columns are echo and distinct. Return both methods."""
    windows = np.lib.stride_tricks.sliding_window_view
    pad = np.pad(x, ((0, 0), (0, 0), (L, 0)))
    design = windows(pad, L+1, axis=-1)[..., ::-1].copy()
    a = design[:, :4].reshape(len(x), 4*W, L+1)
    b = y[:, :, :4].reshape(len(x), 2, 4*W).transpose(0, 2, 1)
    at = a.transpose(0, 2, 1)
    gram = at @ a
    ridge = .01*np.trace(gram, axis1=1, axis2=2)/(L+1)
    h = np.linalg.solve(gram + ridge[:, None, None]*np.eye(L+1), at @ b)
    pred = np.einsum("ntwl,nlk->nktw", design[:, 4:], h)
    test = y[:, :, 4:]
    axes = (-2, -1)
    fir = (pred*test).sum(axis=axes)/(norm(pred, axes)*norm(test, axes))

    pad = np.pad(x[:, 4:], ((0, 0), (0, 0), (L, L)))
    offsets = windows(pad, W, axis=-1)
    dots = np.einsum("ntsw,nktw->nkts", offsets, test)
    corr = abs(dots).max(axis=-1)/(norm(x[:, 4:])[:, None]*norm(test))
    return np.stack((fir, corr.mean(axis=-1)), axis=-1)


def replay(x, y):
    """Check each train by augmented least squares and explicit convolution."""
    checked = []
    for direct, partners in zip(x, y):
        a = np.vstack([linalg.toeplitz(u, np.r_[u[0], np.zeros(L)]) for u in direct[:4]])
        penalty = np.sqrt(.01*np.sum(a*a)/(L+1))*np.eye(L+1)
        b = np.vstack((partners[:, :4].reshape(2, -1).T, np.zeros((L+1, 2))))
        taps = linalg.lstsq(np.vstack((a, penalty)), b, lapack_driver="gelsy")[0]
        row = []
        for h, observed in zip(taps.T, partners[:, 4:]):
            p = np.concatenate([np.convolve(u, h)[:W] for u in direct[4:]])
            v = observed.ravel()
            sim = (p/norm(p)) @ (v/norm(v))
            corr = []
            for u, z in zip(direct[4:], observed):
                full = np.correlate(u/norm(u), z/norm(z), mode="full")
                corr.append(max(abs(full[W-1-L:W+L])))
            row.append((sim, np.mean(corr)))
        checked.append(row)
    return np.asarray(checked)


def evaluate(folder):
    calibration, held = [], {arm: [] for arm in ARMS}
    for minute, data in recordings(folder):
        clean = pulses(minute)
        if minute == TEST[0]:
            controls = np.concatenate(calibration, axis=1)
            n = controls.shape[1]
            rank = ceil(.95*n)
            cut = np.sort(controls, axis=1)[:, rank-1]
            print(f"Distinct calibration trains {n}, rank {rank}, call echo strictly above")
            print(f"FIR {cut[0, 0]:.9f}   correlation {cut[0, 1]:.9f}")
        for channel in CHANNELS:
            noise = background(data[:, channel-1])
            for arm in ((PRIMARY,) if minute in CAL else ARMS):
                x, y = plant(clean, noise, arm)
                pair = np.stack((scores(x, y), replay(x, y)))
                require(np.isfinite(pair).all(), "nonfinite score")
                np.testing.assert_allclose(pair[0], pair[1], atol=1e-10, rtol=0)
                if minute in CAL:
                    calibration.append(pair[:, :, 1])
                else:
                    calls = pair > cut[:, None, None, :]
                    np.testing.assert_array_equal(calls[0], calls[1])
                    held[arm].append(calls[0])
    return held


def report(held):
    print("Both methods decide every train. Independent replay agrees on all held calls.")
    print("Each cell shows echo recall % / distinct false echo %.")
    print("Per minute and channel, 58 trains per label")
    print(" q delay  file ch     FIR          correlation")
    for (q, d), rows in held.items():
        for (m, ch), block in zip(product(TEST, CHANNELS), rows, strict=True):
            (r, f), (a, b) = 100*block.mean(axis=0).T
            print(f"{q:2} {d:5}  {m:03}  {ch}   {r:5.1f}/{f:5.1f}   {a:5.1f}/{b:5.1f}")

    print("\nEqual weights, n per label. BA = balanced accuracy in percent.")
    print(" q delay omit   n    FIR %        BA    correlation   BA   counts FIR corr (TP/FP)")
    for (q, d), rows in held.items():
        keep = np.ones(2, dtype=bool)
        better = True
        for omit in (0,) + TEST:
            sample = np.vstack([block for (m, _), block in
                                zip(product(TEST, CHANNELS), rows) if m != omit])
            n = len(sample)
            tp, fp = sample.sum(axis=0)
            keep &= (5*tp >= 4*n) & (20*fp <= n)
            better &= tp[0]-fp[0] > tp[1]-fp[1]
            (r, f), (a, b) = 100*sample.mean(axis=0).T
            print(f"{q:2} {d:5} {omit or '-':>3} {n:4}  {r:5.1f}/{f:5.1f} {50+(r-f)/2:5.1f}"
                  f"  {a:5.1f}/{b:5.1f} {50+(a-b)/2:5.1f}  {tp[0]}/{fp[0]} {tp[1]}/{fp[1]}")
        print(f"Pass FIR={keep[0]} correlation={keep[1]}")
        if (q, d) == PRIMARY:
            print(f"Primary filter advantage={keep[0] and better}")


def audit(folder):
    """Post hoc split checks at the published cutoffs (rounded to nine decimals)."""
    cut = np.array([.335386632, .710014205])
    odd_even = [0, 2, 4, 6, 1, 3, 5, 7]
    print("Noise-free, pooled 174 phase draws per class, per-window normalized")
    print("d median_echo_FIR median_distinct_FIR median_echo_corr median_distinct_corr "
          "FIR_TP FIR_FP corr_TP corr_FP")
    zeros = np.zeros_like(INDEX, dtype=float)
    for q, d in ARMS:
        if q != 10:
            continue  # Cosines are scale invariant without noise.
        whole = []
        for m in TEST:
            x, y = plant(pulses(m), (zeros, zeros, 1.), (q, d))
            z = scores(x, y)
            np.testing.assert_allclose(z, replay(x, y), atol=1e-10, rtol=0)
            whole.append(z)
        whole = np.concatenate(whole)
        print(d, *(f"{v:.6f}" for v in np.median(whole, axis=0).T.ravel()),
              *(whole > cut).sum(axis=0).T.ravel())
    print("Per minute, both channels, 116 per class. Same primary labels and thresholds.")
    print("minute chronological_FIR_TP chronological_FIR_FP interleaved_FIR_TP interleaved_FIR_FP")
    for m, data in recordings(folder):
        if m not in TEST:
            continue
        totals = np.zeros((2, 2), dtype=int)
        for ch in CHANNELS:
            x, y = plant(pulses(m), background(data[:, ch-1]), PRIMARY)
            for k, sel in enumerate((list(range(8)), odd_even)):
                xx, yy = x[:, sel], y[:, :, sel]
                s = scores(xx, yy)
                np.testing.assert_allclose(s, replay(xx, yy), atol=1e-10, rtol=0)
                totals[k] += (s[:, :, 0] > cut[0]).sum(axis=0)
        print(m, *totals.ravel())


if __name__ == "__main__":
    if sys.argv[2:] == ["--audit"]:
        audit(Path(sys.argv[1]))
        raise SystemExit
    if len(sys.argv) != 2:
        raise SystemExit("python -I -B experiments/echo-filter/check.py WAV_DIR")
    report(evaluate(Path(sys.argv[1])))
