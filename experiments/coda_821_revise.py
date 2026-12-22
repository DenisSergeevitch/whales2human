"""Post-score T-821. Stationary phase surrogates and odd-to-odd timing spans."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

import numpy as np

REPEATS = 199


def simulate(y, name):
    """Preserve both spectra and their complex cross-spectrum, file by file."""
    n = len(y)
    rng = np.random.default_rng(int.from_bytes(sha256(name.encode()).digest()[:16], "big"))
    coeff = np.fft.rfft(y, axis=0)
    weights = np.exp(2j*np.pi*rng.random((REPEATS, len(coeff))))
    weights[:, 0] = 1
    if n%2 == 0:
        weights[:, -1] = np.where(weights[:, -1].real < 0, -1, 1)
    v = np.fft.irfft(weights[:, :, None]*coeff, n=n, axis=1)
    check = np.fft.rfft(v[0], axis=0)
    np.testing.assert_allclose(abs(check), abs(coeff), atol=1e-8)
    np.testing.assert_allclose(check[:, 0]*check[:, 1].conj(), coeff[:, 0]*coeff[:, 1].conj(), atol=1e-7)
    return v.reshape(-1, 64, 2)


def extract(values):
    """Rows are 64-mark sets. Omit failed splits and return the original indices."""
    x, y = values[:, ::2, 0], values[:, 1::2, 0]
    z = values[:, 1::2, 1]
    k = np.arange(8, 25)
    c = x.cumsum(axis=1)
    s = c[:, k-1]
    cost = (x*x).sum(axis=1)[:, None] - s**2/k - (c[:, -1:]-s)**2/(32-k)
    cuts = k[np.round(cost, 10).argmin(axis=1)]
    pos = np.arange(1, 33)
    before = pos <= cuts[:, None]
    lo = (x*before).sum(axis=1)/cuts
    hi = (x*~before).sum(axis=1)/(32-cuts)
    keep = np.where(abs(hi-lo) >= .20-1e-13)[0]
    step = np.where(before, lo[:, None], hi[:, None])
    flat = x.mean(axis=1)[:, None]
    line = flat + ((x*(pos-16.5)).sum(axis=1)/2728)[:, None]*(pos-16.5)
    dz = (z*~before).sum(axis=1)/(32-cuts) - (z*before).sum(axis=1)/cuts
    sign = np.where(abs(dz) <= 1e-12, .5, dz*(hi-lo) > 0)
    offset = pos - cuts[:, None]
    inside = (offset >= -3) & (offset <= 4)
    ramp = lo[:, None] + (offset+4)*(hi-lo)[:, None]/9
    result = np.column_stack([((y-v)**2).mean(axis=1) for v in (step, flat, line)]
                             + [sign] + [(((y-v)**2)*inside).sum(axis=1)/8 for v in (step, ramp)])
    return keep, cuts[keep], result[keep]


def timing(t, j):
    # Gap from odd mark 2j-1 to 2j+1, with 1-based mark numbers.
    intervals = np.diff(t[::2])
    diff = intervals[j-1]-intervals[j-1+np.array([-3, -2, -1, 1, 2, 3])]
    rank = np.where(abs(diff) <= 1e-9, .5, diff > 0).mean()

    def span(k):
        return t[2*k]-t[2*k-2]

    direct = sum(.5 if abs(span(k)-span(j)) <= 1e-9 else int(span(k) < span(j))
                 for k in range(j-3, j+4) if k != j)/6
    assert direct == rank
    return rank


def gains(x):
    step, flat, trend, aligned, local, ramp = x
    return np.array([1-step/flat, 1-step/trend, aligned, 1-local/ramp])


def validate(base, blocks, selected):
    direct = []
    for b in blocks:
        scores = dict(base["assess"](b, Counter()))
        if scores:
            direct.append([*scores[1][0], scores[2][0, 0], *scores[4][0]])
    if direct or len(selected):
        np.testing.assert_allclose(direct, selected, atol=1e-11)


def main(path):
    here = Path(__file__).resolve()
    base = run_path(str(here.with_name("coda_821.py" if here.name.startswith("coda") else "main.py")))
    days, counts = defaultdict(lambda: defaultdict(list)), defaultdict(Counter)
    for d, name, rows, _ in base["read"](path):
        era = "early" if d.year < 2022 else "late"
        n = len(rows)//64
        if not n:
            continue
        blocks = rows[:n*64].reshape(n, 64, 4)
        channels = np.column_stack((blocks[:, :, 1].ravel(), blocks[:, :, 2:].mean(axis=2).ravel()))
        ix, j, measured = extract(channels.reshape(n, 64, 2))
        validate(base, blocks, measured)
        if not len(ix):
            continue
        surrogate = simulate(channels, name)
        ids, cuts, simulated = extract(surrogate)
        # A separate loop recalculates the first simulated realization and every real set.
        sample = surrogate[:n]
        replay = np.stack((blocks[:, :, 0], sample[:, :, 0], sample[:, :, 1], sample[:, :, 1]), axis=2)
        validate(base, replay, simulated[ids < n])
        if not len(ids):
            raise ValueError("No simulated comparator for "+name)
        ranks = [timing(blocks[i, :, 0], k) for i, k in zip(ix, j)]
        counts[era].update(files=1, blocks=n, real=len(ix), simulated=len(ids),
                           tested=len(surrogate), out=int(((surrogate[:, :, 0] < 1.5) |
                                                          (surrogate[:, :, 0] > 4.5)).sum()),
                           middle=int(np.sum(j == 16)))
        days[era][d].append(np.r_[measured.mean(axis=0), simulated.mean(axis=0), np.mean(ranks)])
    for era in sorted(days):
        vals = np.array([np.mean(z, axis=0) for z in days[era].values()])

        def result(x):
            real, surrogate = gains(x[:6]), gains(x[6:12])
            return np.r_[real, surrogate, real-surrogate, x[-1]]

        values = result(vals.mean(axis=0))
        omitted = np.array([result((vals.sum(axis=0)-v)/(len(vals)-1)) for v in vals])
        print(era, len(vals), "dates", dict(counts[era]))
        print("step vs flat, step vs line, sign rate, local vs ramp (real, surrogate, difference), aligned H3")
        for label, v in zip(("mean", "omit min", "omit max"), (values, omitted.min(0), omitted.max(0))):
            print(label, *(f"{a:.8f}" for a in v))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
