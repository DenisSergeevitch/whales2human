"""Recompute full-band lags independently and recount printed model comparisons."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
F = 8000


def read(path, offset):
    x, sr = sf.read(path, start=offset*16000, frames=84*16000)
    assert sr == 16000 and x.shape == (84*16000, 4)
    spectrum = np.fft.rfft(x[:, 2])
    bins = np.arange(400*84, 3500*84)
    powers = np.bincount(bins//84, weights=abs(spectrum[bins])**2)
    scale = np.sqrt(powers[bins//84]/84)
    z = np.zeros(42*F+1, complex)
    nonzero = scale > 0
    z[bins[nonzero]] = spectrum[bins[nonzero]]/scale[nonzero]
    out = np.fft.irfft(z)
    return (out*np.sqrt(len(out)/(out*out).sum())).clip(-4, 4)


def recount(a, b):
    bins = []
    # Use zero-padded linear convolution, normalizing each lag from the other end.
    for i in range(16):
        j = (10+4*i)*F
        x = a[j:j+32000]
        y = b[j-64000:j+96000]
        n = 196608
        convolution = np.fft.irfft(np.fft.rfft(x[::-1], n)*np.fft.rfft(y, n))
        energy = np.cumsum(y[::-1]**2)[::-1]
        scale = np.sqrt(np.sum(x**2)*(energy[:-32000]-energy[32000:]))
        corr = abs(convolution[31999:159999])/scale
        windows = np.lib.stride_tricks.sliding_window_view(corr, 2000)[::1000]
        lag = np.arange(127)*1000 + np.argmax(windows, axis=1)
        bins.append((windows.max(axis=1), lag))
        m = corr.argmax()
        v = y[m:m+32000]
        direct = abs(np.sum(x*v))/np.sqrt(np.sum(x*x)*np.sum(v*v))
        assert abs(corr[m]-direct) < 1e-10
    ranks = [median(row[0][i] for row in bins) for i in range(127)]
    best = ranks.index(max(ranks))
    delay = (median(row[1][best] for row in bins)-64000)/F
    return delay, ranks[best], max(v for i,v in enumerate(ranks) if abs(best-i)>1)


def parse():
    lines = (HERE/"result.txt").read_text(encoding="utf8").splitlines()
    groups = {}
    for line in lines:
        if line in ("primary","lower","upper","steady","variable","drift","jumps"):
            key = line
            groups[key] = []
        elif line.startswith(("11 ", "12 ")):
            groups[key].append([float(x) if x != "-" else None for x in line.split()[3:]])
    return groups


def verify_lags(folder, observed):
    files = []
    for line in (HERE/"plan.md").read_text(encoding="utf8").splitlines():
        if line.startswith("AMAR"):
            name, h = line.split()
            path = folder / name
            assert sha256(path.read_bytes()).hexdigest() == h
            files.append(path)
    for i, a in enumerate(files[:8]):
        for ix, start in enumerate([0, 110]):
            x = read(a, start)
            def corr(index):
                b = files[8+index]
                offset = 329 if "3958Z" in b.name else 331
                return recount(x, read(b, start+offset))
            actual = (*corr(i), *corr((i+2)%4 + 4*(i//4))[1:])
            np.testing.assert_allclose(actual, observed[2*i+ix][:5], atol=5.01e-7, rtol=0)
    print("16 primary and 16 decoy searches match, 512 peak products checked")


def compare(name, rows):
    accepted = []
    for lag, s, r, c, d, ok, false, _ in rows:
        assert bool(ok) == (min(s/r, s/c) >= 1.10)
        assert bool(false) == (min(c/d, c/s) >= 1.10)
        accepted.append(bool(ok))
    pairs = {i:(rows[2*i][0], rows[2*i+1][0]) for i in range(8) if all(accepted[2*i:2*i+2])}
    train = [i for i in pairs if i < 4]
    test = [i for i in pairs if i >= 4]
    print(name, "retained", sum(accepted), "decoys", sum(int(row[6]) for row in rows),
          "file counts", len(train), len(test))
    if len(train)<2 or not test:
        return
    avg = {i:sum(pairs[i])/2 for i in train}
    slope = median((avg[j]-avg[i])/(21600*(j-i)) for i, j in combinations(train, 2))
    constant = median(x for i in train for x in pairs[i])
    intercept = median(v-(21600*i+110*j)*slope for i in train for j,v in enumerate(pairs[i]))
    errs = []
    for i in test:
        l1, l2 = pairs[i]
        errs.append([abs(l2-p) for p in (0,constant,intercept+slope*(21600*i+110),l1)])
    print("median errors zero constant linear reset", *(round(median(s),5) for s in zip(*errs)))


if __name__ == "__main__":
    table = parse()
    for key, data in table.items():
        compare(key, data)
    verify_lags(Path(sys.argv[1]), table["primary"])
