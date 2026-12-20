"""Search selected 120 kHz clips for *native-scale* timing, with cross-day controls."""

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import S, read

FS = 120000
TARGET = {*range(2754, 2770), *range(2684, 2700)}
MAXERR = FS * 0.00035


def peaks(w):
    amp = np.abs(w.astype(float) - np.median(w))
    return np.flatnonzero(
        (amp == maximum_filter1d(amp, 121))
        & (amp >= maximum_filter1d(amp, 961) * 0.1)
        & (amp > 8 * np.median(amp))
    )


def scan(pk, ref, first, times):
    if len(pk) < 5:
        return
    # Enumerate possible first two pulses with the required separation.
    jj, ii = np.triu_indices(len(pk), 1)
    d = pk[ii] - pk[jj]
    lo = first.searchsorted(d - MAXERR)
    hi = first.searchsorted(d + MAXERR, side="right")
    count = hi - lo
    if not count.sum():
        return
    k = np.arange(count.sum()) + np.repeat(lo - np.cumsum(count) + count, count)
    t = np.repeat(pk[jj], count)
    err = np.abs(np.repeat(d, count) - first[k])
    for col in range(2, times.shape[1]):
        target = t + times[k, col]
        pos = pk.searchsorted(target)
        m = np.minimum(
            np.abs(pk[np.maximum(0, pos - 1)] - target),
            np.abs(pk[np.minimum(len(pk) - 1, pos)] - target),
        )
        err = np.maximum(err, m)
        ok = err <= MAXERR
        k, t, err = k[ok], t[ok], err[ok]
        if len(k) == 0:
            break
        final = (
            np.ones(len(k), bool)
            if col + 1 == times.shape[1]
            else np.isnan(times[k, col + 1])
        )
        for a, b, c in zip(k[final], t[final], err[final]):
            yield ref[a], int(b), float(c)
        k, t, err = k[~final], t[~final], err[~final]
        if len(k) == 0:
            break


def main(root, folder, output=None):
    raw = read(root, "S19A")
    indexed = {c.row: name for name, v in raw.items() for c in v}
    ref = sorted(
        [c for v in raw.values() for c in v if len(c.gaps) >= 4 and c.valid],
        key=lambda c: c.gaps[0],
    )
    print("templates", len(ref))
    ts = np.full((len(ref), max(len(c.gaps) for c in ref) + 1), np.nan)
    for j, c in enumerate(ref):
        ts[j, : len(c.gaps) + 1] = np.array(list(accumulate((0,) + c.gaps))) * (FS / S)
    first = ts[:, 1].copy()
    files = Path(__file__).with_name("clips.sha256").read_text().splitlines()
    assert len(files) == 219
    hits = []
    for line in files:
        digest, name = line.split()
        f = Path(folder) / Path(name).name
        if sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        fs, q = wavfile.read(f)
        assert fs == FS and q.shape[1] == 2
        for j, w in enumerate(q.T):
            for c, t, err in scan(peaks(w), ref, first, ts):
                hits.append((f.stem, j, t, c, err))
    if output:
        with Path(output).open("w") as f:
            for wav, j, t, c, err in hits:
                print(wav, j, t, c.row, round(err, 5), file=f)
    for tol in [1.01, 12, 42]:
        good = [z for z in hits if z[-1] <= tol]
        g = defaultdict(list)
        for f, j, t, c, err in good:
            g[f, j].append((t, c))
        unique = {(f, c.row) for f, j, t, c, err in good}
        print(
            "samples",
            tol,
            "hits",
            len(good),
            "file-row links",
            len(unique),
            "files",
            len({f for f, n in unique}),
            "date 091",
            len([(f, n) for f, n in unique if indexed[n][2:5] == "091"]),
            "target",
            len([(f, n) for f, n in unique if n in TARGET]),
        )
        print("target files", sorted({f for f, n in unique if n in TARGET})[:30])
        if tol == 1.01:
            print(
                "sample matches", sorted(Counter(indexed[n] for f, n in unique).items())
            )
        # Record multi-call checks at 2 ms timing tolerance without re-using a peak train.
        pairs = set()
        for (f, j), marks in g.items():
            for (x, c), (y, d) in combinations(marks, 2):
                if c == d or x == y or indexed[c.row] != indexed[d.row]:
                    continue
                if abs((x - y) - (c.t - d.t) * FS / S) <= FS * 0.002:
                    pairs.add((f, *sorted((c.row, d.row))))
        if tol == 1.01:
            print("one-sample linked", sorted(pairs))
        print(
            "same REC pairs",
            len(pairs),
            "involving targets",
            sorted(z for z in pairs if TARGET.intersection(z[1:]))[:12],
        )


if __name__ == "__main__":
    main(*sys.argv[1:])
