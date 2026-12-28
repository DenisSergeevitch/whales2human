"""Blind relative arrival-zone search in one AMAR384 / AMAR705 pair."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

FILES = {
    "AMAR384.20191028T154618Z.flac": "62696d84e70301a42d1d9cdb6d7a6c852d07de6ebecbbff670096373f4de9e12",
    "AMAR705.20191028T153956Z.flac": "e1a776516e74677c9f566ebd0746944a4c6ed553e3d6282969e6875beb196724",
}
RATE, N, COUNT = 16000, 8000, 64
ZONES = np.arange(-20, 21)
TIMES = np.arange(COUNT)
# Matrix index j+20 for j = i+k.
INDEX = TIMES[:, None]+ZONES+20


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def buffer(path, start, seconds, channel, band):
    samples, rate = sf.read(path, start=start*RATE, frames=seconds*RATE, dtype="float64")
    require(rate == RATE and samples.shape == (seconds*RATE, 4), "source coverage")
    x = samples[:, channel-1]
    require(np.isfinite(x).all(), "nonfinite raw data")
    spectrum = np.fft.rfft(x)
    lo, hi = (f*seconds for f in band)
    groups = spectrum[lo:hi].reshape(-1, seconds)
    rms = np.sqrt(np.mean(abs(groups)**2, axis=1, keepdims=True))
    rms[rms == 0] = 1.0
    y = np.zeros(seconds*N//2+1, complex)
    y[lo:hi] = (groups/rms).ravel()
    result = np.fft.irfft(y, n=seconds*N)
    scale = np.sqrt(np.mean(result**2))
    require(np.isfinite(scale) and scale > 0, "silent or invalid buffer")
    return np.clip(result/scale, -4., 4.)


def peaks(a, b):
    # One two-second B window covers all alignments of a one-second A block
    # in one zone. Only inner products with complete support enter the search.
    start = (np.arange(-20, 84)+23)*N-N//2
    windows = np.lib.stride_tricks.sliding_window_view(b, 2*N)[start]
    sums = np.pad(np.cumsum(windows**2, axis=1), ((0, 0), (1, 0)))
    lengths = np.sqrt(sums[:, N:-1]-sums[:, :N])
    norms = np.linalg.norm(a, axis=1)
    require(np.all(lengths > 0) and np.all(norms > 0), "silent comparison window")
    spec = np.fft.rfft(windows)
    out = np.empty((COUNT, len(start), 10))
    for i, wave in enumerate(a):
        cross = spec*np.fft.rfft(wave, n=2*N).conj()
        corr = abs(np.fft.irfft(cross)[:, :N])/(norms[i]*lengths)
        if i in (0, 31, 63):
            for j, offset in ((0, 0), (i+20, 4000), (i+27, 2720), (103, 7999)):
                direct = windows[j, offset:offset+N]
                val = abs(wave@direct)/(norms[i]*np.linalg.norm(direct))
                require(abs(corr[j, offset]-val) < 1e-10, "lag or normalization mismatch")
        out[i] = corr.reshape(len(start), 10, N//10).max(axis=2)
    require(np.isfinite(out).all(), "nonfinite correlation")
    return out


def permutations(epoch):
    rng = np.random.default_rng(34260+epoch)
    orders = [TIMES]
    while len(orders) < 200:
        p = TIMES.reshape(16, 4)[rng.permutation(16)].ravel()
        if np.any(p != TIMES):
            orders.append(p)
    return np.stack(orders)


def scores(pk, orders, width):
    runs = np.lib.stride_tricks.sliding_window_view(pk, width, axis=2).max(axis=-1)
    # Grouped permuted A indices go with the original B time grid.
    values = runs[orders[:, :, None], INDEX]
    return np.median(values, axis=1).max(axis=2)


def evaluate(label, pk, maps, width, frozen=None):
    value = scores(pk, maps, width)
    obs = value[0]
    best, other = np.argsort(-obs, kind="stable")[:2]
    rank = (1+sum(value[1:].max(axis=1) >= obs[best]))/200
    ratio = obs[best]/obs[other]
    strong = rank <= .05 and ratio >= 1.05
    print(label, ZONES[best], f"{obs[best]:.6f}", ZONES[other], f"{obs[other]:.6f}",
          f"{ratio:.4f}", *(f"{obs[k+20]:.6f}" for k in (-20, 0, 7, 20)),
          f"{rank:.3f}", bool(strong))
    cyclic = None
    if frozen is not None:
        pos = frozen+20
        rotation = (TIMES[None, :]+TIMES[1:, None]) % COUNT
        shifted = scores(pk, rotation, width)[:, pos]
        cyclic = (1+sum(shifted >= obs[pos]))/64
        print("frozen", frozen, "second_score", f"{obs[pos]:.6f}", "cyclic", f"{cyclic:.6f}")
    return int(ZONES[best]), bool(strong), cyclic


def compare(files, channel=3, band=(400, 3500), both=False):
    print("channel", channel, "band", *band, "blocks per epoch", COUNT)
    print("trial best score next score ratio minus20 zero plus7 plus20 search_rank strong")
    widths = [3, 10] if both else [3]
    outcomes = {w: [] for w in widths}
    for epoch, start in enumerate((4, 116)):
        a = buffer(files[0], start-2, 68, channel, band)[2*N:-2*N].reshape(COUNT, N)
        b = buffer(files[1], 331+start-23, 110, channel, band)
        maps = permutations(epoch)
        reverse = b[::-1].copy()
        injection = reverse.copy()
        begin = 23*N+(1280 if epoch == 0 else 54720)
        injection[begin:begin+a.size] += (.10 if epoch == 0 else -.10)*a.ravel()
        for label, stream in (("recorded", b), ("reversed", reverse), ("injected", injection)):
            pk = peaks(a, stream)
            for w in widths:
                frozen = outcomes[w][0][0] if epoch and label == "recorded" else None
                outcomes[w].append(evaluate(f"{epoch+1}/{w*100}ms/{label}", pk, maps, w, frozen))
    for w in widths:
        one, neg1, pos1, two, neg2, pos2 = outcomes[w]
        if neg1[1] or neg2[1]:
            result = "blocked by reversed control"
        elif pos1[:2] != (0, True) or pos2[:2] != (7, True):
            result = "insufficient sensitivity"
        elif one[1] and two[1] and one[0] == two[0] and two[2] <= .05:
            result = f"supported zone {one[0]}"
        else:
            result = "unresolved"
        print("decision", w*100, "ms", result, flush=True)


def main(folder):
    files = [folder/name for name in FILES]
    for path in files:
        require(sha256(path.read_bytes()).hexdigest() == FILES[path.name], "source digest")
    compare(files, both=True)
    compare(files, band=(400, 1500))
    compare(files, band=(1500, 3500))
    compare(files, channel=1)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
