"""T-3921. Paired shape check on six already selected recordings."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample import COS8, SLOW, files, rows

STAMPS = ("20220825T220110Z", "20220927T160110Z", "20221011T200110Z",
          "20221017T062110Z", "20240812T012124Z", "20240812T110124Z")


def compare(f, wave):
    @lru_cache(None)
    def unit(i, shifts):
        at = f.tick[i] + np.arange(-shifts, shifts+1)[:, None]
        x = wave[at + np.arange(-24, 25)].astype(float)
        d = np.diff(x, axis=1)
        d -= d.mean(axis=1, keepdims=True)
        d = d.reshape(len(d), -1)
        norm = np.linalg.norm(d, axis=1)
        return d / norm[:, None] if np.all(norm > 0) else None

    def similarity(i, j):
        a, b = unit(i, 0), unit(j, 8)
        if a is None or b is None:
            return None
        return float(np.max(abs(b @ a[0])))

    pairs, missing, invalid, matched = [], 0, 0, set()
    level = np.array(f.level)
    for i, edges in f.graph:
        lo, hi = np.searchsorted(f.tick, f.tick[i] + np.array([4000, 25601]))
        candidates = np.arange(lo, hi)[(f.h[lo:hi] * f.h[i]).sum(1) > COS8]
        for j, _ in edges:
            ok = candidates[abs(level[candidates] - level[j]) <= 30]
            if not len(ok):
                missing += 1
                continue
            k = int(ok[0])
            if f.tick[i] < 24 or f.tick[k] + 32 >= len(wave):
                invalid += 1
                continue
            near, other = similarity(i, j), similarity(i, k)
            if near is None or other is None:
                invalid += 1
                continue
            pairs.append((near, other))
            matched.add(k)
    return pairs, missing, invalid, len(matched)


def describe(pairs):
    if not pairs:
        return "0 NA NA NA"
    a, b = np.array(pairs).T
    return f"{len(a)} {np.median(a):.5f} {np.median(b):.5f} {np.median(a-b):+.5f}"


def main(folder, audio):
    manifest = {r["recording"].split(".")[1]: r for r in rows(SLOW / "sha256.csv")}
    selected = {f.stamp: f for f in files(folder, Counter()) if f.stamp in STAMPS}
    assert tuple(selected) == STAMPS
    days = defaultdict(list)
    print("UTC links unmatched invalid distinct_C matched median_AB median_AC median_AB_minus_AC")
    for stamp, f in selected.items():
        r = manifest[stamp]
        path = audio / Path(r["file"]).name
        with path.open("rb") as stream:
            assert path.stat().st_size == int(r["bytes"])
            assert hashlib.file_digest(stream, "sha256").hexdigest() == r["sha256"]
        wave, rate = sf.read(path, always_2d=True, dtype="float32")
        assert wave.shape[1] == 4 and rate == 16000
        pairs, missing, invalid, distinct = compare(f, wave)
        del wave
        n = sum(len(edges) for _, edges in f.graph)
        assert n == missing + invalid + len(pairs)
        days[f.day].extend(pairs)
        print(stamp, n, missing, invalid, distinct, describe(pairs))
    print("date matched median_AB median_AC median_AB_minus_AC")
    for day, pairs in sorted(days.items()):
        print(day, describe(pairs))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
