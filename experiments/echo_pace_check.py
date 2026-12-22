"""Independent keyed and weighted calculation. No import from the main replay."""
import bisect
from collections import Counter, defaultdict
from hashlib import sha256
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


def table(name, key, pin):
    path = Path(sys.argv[1]) / f'sw17_196a_{name}.mat'
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError('Wrong file')
    return loadmat(path, struct_as_record=False)[key].flatten()


def prepare(sound, tracks, kind):
    for idx, (e, d) in enumerate(zip(sound, tracks), 1):
        origin = float(d.dive_start.item())
        z = d.depth_data.flatten()
        if abs(len(z) - 25 * (d.dive_end.item() - origin)) > 1.00001:
            continue
        times = sorted(t for t in e.CLclean.flatten().tolist() if math.isfinite(t))
        links = defaultdict(list)
        for cell in getattr(e, kind).flatten():
            if not isinstance(cell, np.ndarray) or cell.size == 0:
                continue
            t, lag = cell[-1, :2].tolist()
            if not (math.isfinite(t + lag) and lag > 0):
                continue
            i = bisect.bisect_left(times, t - .001)
            if bisect.bisect_right(times, t + .001) == i + 1:
                links[i].append((lag, t + lag))
        for i in sorted(links):
            if not 3 <= i < len(times) - 2:
                continue
            lag, arrived = min(links[i])
            t = times[i + 1]
            gaps = [times[k] - times[k-1] for k in range(i-2, i+2)]
            outcome = times[i+2] - t
            if min(gaps) < .2 or max(gaps) > 2 or t < arrived or not 0 < outcome <= 2:
                continue
            sample = (t - origin) * 25
            if sample < 125 or sample >= len(z) - 1:
                continue
            n = int(sample)
            now, old = [z[k] + (sample - n) * (z[k+1] - z[k]) for k in (n, n-125)]
            if math.isfinite(now + old):
                yield [idx, i+2, math.log(outcome), math.log(lag), math.log(len(links[i])),
                       now - old, now, *map(math.log, reversed(gaps))]


def weights(labels):
    counts = Counter(labels)
    return np.array([1 / (counts[i] * len(counts)) for i in labels])


def check(rows, kind):
    a = np.array(rows)
    before = a[:, 0] < 14
    tr, te = a[before], a[~before]
    w = weights(tr[:, 0])
    v = weights(te[:, 0])

    def prediction(col):
        x = np.column_stack([np.ones(len(a)), a[:, col:]])
        fit = x[before]
        scale = np.sqrt(np.average((fit - np.average(fit, weights=w, axis=0))**2,
                                   weights=w, axis=0))
        scale[0] = 0
        X = np.vstack([np.sqrt(w[:, None]) * fit, np.diag(.1 * scale)])
        y = np.r_[np.sqrt(w) * tr[:, 2], np.zeros(len(scale))]
        coef = np.linalg.lstsq(X, y, rcond=None)[0]
        return x[~before] @ coef, coef[1]

    full, effect = prediction(3)
    base = prediction(4)[0]
    preds = np.column_stack([te[:, 7], base, full])
    error = np.square(preds - te[:, 2, None])
    score = v @ error
    rng = np.random.default_rng(621)
    null = np.zeros(9999)
    for dive in np.unique(te[:, 0]):
        use = te[:, 0] == dive
        n = sum(use)
        offsets = rng.integers(n, size=len(null))
        delays = te[use, 3]
        shuffled = delays[(np.arange(n)[None, :] - offsets[:, None]) % n]
        resid = full[use] - te[use, 2] + effect * (shuffled - delays)
        null += (resid**2) @ v[use]
    print(kind, len(tr), len(te), *score, 'rotation', 1 + sum(null <= score[2] + 1e-12))
    if '--cases' in sys.argv:
        for row, pred in zip(te, preds):
            print('check', kind, int(row[0]), int(row[1]), row[2], *pred)


if __name__ == '__main__':
    sound = table('echo', 'echo', 'e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf')
    tracks = table('dive', 'diving', '64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6')
    for kind in ('prey', 'bottom'):
        check(list(prepare(sound, tracks, kind)), kind)
