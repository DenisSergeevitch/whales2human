"""Independent primary replay. Re-read MAT elements and fit explicit injections."""

import sys
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from io import BytesIO
from math import ceil, cos, pi
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.linalg import lstsq

HERE = Path(__file__).resolve().parent


def read_trace(root, name):
    # A minimal MAT v5 header lets SciPy decode just the three pinned elements.
    stream = bytearray(b"MATLAB 5.0 MAT-file".ljust(124) + b"\0\1IM")
    for row in (HERE / "ranges.txt").read_text().splitlines():
        file, field, start, size, digest = row.split()
        if file != name:
            continue
        if (root / file).exists():
            with (root / file).open("rb") as f:
                f.seek(int(start))
                part = f.read(int(size))
        else:
            part = (root / (file + "." + field)).read_bytes()
        assert sha256(part).hexdigest() == digest
        stream.extend(part)
    mat = loadmat(BytesIO(stream), squeeze_me=True)
    assert mat["fs"] == 10
    return np.cos(mat["pitch"]) * np.cos(mat["roll"])


def events(root, tag, on, off, x):
    path = root / "retag.csv"
    assert sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in DictReader(f):
            if row["Tag"] != "sw" + tag:
                continue
            n = int(Decimal(row["nClicks"]))
            gaps = (
                [Decimal(row[f"ICI{j}"]) for j in range(1, n)] if 2 <= n <= 41 else []
            )
            duration = (
                sum(gaps)
                if 2 <= n <= 41 and min(gaps) > 0
                else max(Decimal(row["Duration"]), 0)
            )
            start = 2 + ceil(10 * (Decimal(row["TsTo"]) + duration))
            if on * 10 <= start - 391 and start + 441 < off * 10:
                assert np.isfinite(x[start - 391 : start + 442]).all()
                label = row["guy_coda_type"].strip().lower()
                other = n == 5 and label not in {
                    "unknown",
                    "na",
                    "nan",
                    "unclassified",
                    "",
                }
                yield start, 0 if label == "1+1+3" else 1 if other else 2


def delayed_gain(r, g, dh):
    """Check noiseless transfer from pair counts without building any trace."""
    short = [2 * (1 - cos(pi * (2 * k + 1) / 25)) for k in range(25)]
    delayed = np.diff(np.r_[np.zeros(26), short, 0])
    pairs = np.zeros((3, 3, 101), dtype=int)
    for start, group in zip(r, g, strict=True):
        lag = r - start
        keep = abs(lag) <= 50
        np.add.at(pairs[group], (g[keep], 50 + lag[keep]), 1)
    # Lag is second start minus first. Multiply the first curve at k
    # by the second at k-lag and sum over k.
    gram = pairs @ np.correlate(dh, dh, "full")
    cross = pairs @ np.correlate(dh, delayed, "full")
    v = np.array([1.0, -1.0, 0.0])
    gain = v @ np.linalg.solve(gram, cross @ (v / 2))
    isolated = (dh @ delayed) / (dh @ dh)
    assert gain < 0 < isolated
    return gain, isolated


def check(root):
    rng = np.random.default_rng(4034)
    h = np.array([1 - cos(pi * (2 * i + 1) / 50) for i in range(50)])
    dh = np.diff(h, prepend=0, append=0)
    all_scores = []
    with (HERE.parent / "behaviour-labels/deployments.csv").open() as f:
        deployments = list(DictReader(f))
    for tag in ("106a", "061b", "078a", "085a", "090b", "100b"):
        (row,) = [v for v in deployments if v["tag"].endswith(tag)]
        name = row["tag"] + "prh10.mat"
        x = read_trace(root, name)
        r, g = np.array(
            list(events(root, tag, int(row["on_whale_s"]), int(row["off_whale_s"]), x))
        ).T
        pulses = [np.bincount(r[g == j], minlength=len(x)) for j in range(3)]
        series = np.column_stack([np.convolve(p, h)[: len(x)] for p in pulses])
        delta = np.diff(series, axis=0)
        use = np.nonzero(np.any(delta != 0, axis=1))[0]
        offsets = np.array([10 * j for j in range(-39, 40) if abs(j) >= 10])
        noise = np.diff(x)[use[:, None] + offsets]
        common = rng.integers(60, size=10000)
        individual = rng.integers(60, size=(10000, len(g)))
        signed = []
        for sign in [1, -1]:
            plant = np.diff((series[:, 0] - series[:, 1]) * (0.006 * sign))
            beta = lstsq(delta[use], noise + plant[use, None])[0]
            shared = beta[0] - beta[1]
            # With disjoint pulses the least squares coefficients are
            # class means of the individual matched-filter amplitudes.
            trace = np.correlate(np.diff(x), dh) / np.dot(dh, dh)
            amplitudes = trace[r[:, None] - 1 + offsets]
            amplitudes += (0.006 * sign * np.choose(g, [1, -1, 0]))[:, None]
            separate = amplitudes[g == 0].mean(axis=0) - amplitudes[g == 1].mean(axis=0)
            draw = amplitudes[np.arange(len(g)), individual]
            independent = draw[:, g == 0].mean(axis=1) - draw[:, g == 1].mean(axis=1)
            signed.append([shared[common], separate[common], independent])
            if sign == 1:
                hits = (shared > 0) & (shared < 0.024)
                gain, isolated = delayed_gain(r, g, dh)
                print(
                    tag, len(r), hits.sum(), "of 60", f"{gain:+.7f}", f"{isolated:+.7f}"
                )
        all_scores.append(signed)
    positive, negative = np.mean(all_scores, axis=0)
    counts = ((positive > 0) & (negative < 0)).sum(axis=1)
    np.testing.assert_array_equal(counts, [8048, 8294, 9321])
    print("verified", *counts)


if __name__ == "__main__":
    check(Path(sys.argv[1]))
