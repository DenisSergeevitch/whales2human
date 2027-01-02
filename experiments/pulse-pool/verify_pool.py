"""Recompute every score by direct convolution and full enumeration. No key."""

import argparse
import csv
import ctypes
import importlib.util
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
from scipy.signal import resample

ORDER = list(permutations(range(6), 3))
HEADER = ["row"] + [f"p{i}{j}{k}" for i, j, k in ORDER]


def reference(path):
    if path is None:
        return None
    spec = importlib.util.spec_from_file_location("legacy", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def grouped(row, original):
    """Call the old three-to-three decoder on every possible target triple."""
    table = {}
    for pick in combinations(range(6), 3):
        data = np.stack((row[:3], row[3:][list(pick)]))
        values = original.scores(data)
        table.update(zip(permutations(pick), values, strict=True))
    return np.array([table[p] for p in ORDER])


def signals(row):
    """Windowed-sinc filter, centred convolution, and the 159 nonzero positions."""
    k = np.arange(-16, 17)
    f = (0.9 * np.sinc(0.9 * k) - 0.225 * np.sinc(0.225 * k)) * np.hanning(33)
    f /= f @ np.cos(2 * np.pi * k * 4500 / 16000)
    taper = np.cos(np.pi * np.maximum(0, abs(np.arange(-79, 80)) - 32) / 96) ** 2
    z = np.zeros((9, 4, 159))
    for block, out in zip(row, z, strict=True):
        if not np.isfinite(block).all():
            continue
        for mic, x in enumerate(block.T):
            out[mic] = np.convolve(x - x[0], f, "same")[17:176] * taper
        scale = np.linalg.norm(out)
        if scale > 0 and np.isfinite(scale):
            out /= scale
        else:
            out.fill(0)
    return z


def direct(row):
    """Form all 18 stacks of 16 real linear convolutions explicitly."""
    z = signals(row)
    waves = np.empty((3, 6, 16, 317))
    for i, x in enumerate(z[:3]):
        for j, y in enumerate(z[3:]):
            waves[i, j] = [np.convolve(a, b) for a in x for b in y]
    norms = np.sqrt(np.sum(waves * waves, axis=(-2, -1)))
    ok = np.min(norms, axis=0) > 0
    cc = np.zeros((3, 6, 6, 1024))
    for edge, (i, j) in enumerate(combinations(range(3), 2)):
        for p, q in permutations(range(6), 2):
            if ok[p] and ok[q]:
                a, b = waves[i, q], waves[j, p]
                full = sum(np.correlate(v, u, "full") for u, v in zip(a, b))
                cc[edge, p, q, :633] = full / (norms[i, q] * norms[j, p])
    # Zero lag is at index 316 before interpolation.
    lags = resample(cc, 4096, axis=-1)[..., 4 * (316 - 64) : 4 * (316 + 64) + 1]
    return np.ascontiguousarray(lags), ok[np.array(ORDER)].all(axis=1)


def exhaustive(r):
    """NumPy fallback for the optional C loop. Every feasible lag pair is tested."""
    result = np.empty(120)
    for m, (i, j, k) in enumerate(ORDER):
        a, b, c = r[0, i, j], r[1, i, k], r[2, j, k]
        w = np.lib.stride_tricks.sliding_window_view(
            np.pad(c, 256, constant_values=np.nan), 513
        )[::-1]
        top = -np.inf
        for start in range(0, 513, 48):
            x = a[start : start + 48, None]
            y = w[start : start + 48]
            top = max(top, np.nanmax(abs(x + b) + y), np.nanmax(abs(x - b) - y))
        result[m] = top / 3
    return result


def searcher(path):
    if path is None:
        return exhaustive
    full = ctypes.CDLL(str(Path(path).resolve())).exhaustive
    full.argtypes = [
        np.ctypeslib.ndpointer(np.float64, 4, (3, 6, 6, 513), "C_CONTIGUOUS"),
        np.ctypeslib.ndpointer(np.float64, 1, (120,), "C_CONTIGUOUS"),
    ]
    full.restype = None

    def search(r):
        out = np.empty(120)
        full(r, out)
        return out

    return search


def scores(row, search):
    r, valid = direct(row)
    s = search(r)
    s[~valid] = 0.0
    return s


def run(masked, submission, library=None, legacy=None):
    original = reference(legacy)
    search = searcher(library)
    data = np.load(masked, mmap_mode="r", allow_pickle=False)
    assert data.shape[1:] == (9, 256, 4) and data.dtype == np.dtype("<f8")
    n = 0
    with open(submission, encoding="ascii") as f:
        lines = csv.reader(f, delimiter="\t")
        assert next(lines) == HEADER
        for i, (row, line) in enumerate(zip(data, lines, strict=True)):
            assert len(line) == 121 and line[0] == str(i)
            actual = np.asarray(line[1:], dtype=float)
            assert np.max(abs(actual - scores(row, search))) < 1e-10
            if original is not None:
                assert line[1:] == [f"{v:.12f}" for v in grouped(row, original)]
            n += len(actual)
    print(f"Direct convolution and full search agree within 1e-10 on all {n} scores.")
    if original is not None:
        print("Every 12-decimal value matches the original decoder on its selected triple.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("masked")
    parser.add_argument("submission")
    parser.add_argument("--library", help="Compiled exhaustive.c shared library")
    parser.add_argument("--legacy", help="Path to the previous unmodified choose.py")
    run(**vars(parser.parse_args()))
