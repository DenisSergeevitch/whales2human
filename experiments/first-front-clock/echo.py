"""Input pins, signed delay estimates and output for the one-arrival test."""

import csv
import hashlib
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
FS = 100000
SIDES = ["A", "B", "C", "Top"]
DEPTH = {name: dict(A=10.2, B=19.1, C=19.4, D=9.6) for name in ("D28", "D15", "J11", "D29", "J01")}
SWAP = dict(A="B", B="A", C="D", D="C")


def table(path, rows):
    if not rows:
        raise ValueError(f"No rows to write for {path.name}")
    with path.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def filename(rec, side):
    return "Rec-" + rec + ("" if side == "A" else "-" + side) + ".npy"


def load(folder, code, rec):
    pins = {}
    for line in (HERE / "samples.sha256").read_text().splitlines():
        sha, file = line.split()
        assert file not in pins
        pins[file] = sha
    arrays = []
    for side in SIDES:
        f = code + "/" + filename(rec, side)
        x = np.load(folder / f, mmap_mode="r", allow_pickle=False)
        assert x.ndim == 1 and x.dtype.str == "<f4" and len(x) % FS == 0
        assert hashlib.sha256(x.view("u1")).hexdigest() == pins[f], f
        arrays.append(x)
    assert len({len(v) for v in arrays}) == 1
    return arrays


def corr(a, b, limit, absolute=False):
    """Match a fixed short snippet a against a longer padded snippet b."""
    assert len(b) == len(a) + 2 * limit
    num = np.correlate(b, a, "valid")
    den = np.sqrt(np.dot(a, a) * np.correlate(b * b, np.ones(len(a)), "valid"))
    z = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
    y = np.abs(z) if absolute else z
    j = int(np.argmax(y))
    delta = 0.0
    if 0 < j < len(y) - 1:
        l, m, r = y[j - 1 : j + 2]
        if 2 * m - l - r > 0:
            delta = 0.5 * (r - l) / (2 * m - l - r)
    return z[j], j - limit, j - limit + delta


def rounded(rows):
    return [
        {k: (f"{v:.9f}" if isinstance(v, (float, np.floating)) else v) for k, v in r.items()}
        for r in rows
    ]
