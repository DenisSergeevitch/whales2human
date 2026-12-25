"""Cross-check one unmarked pulse against earlier waveforms, using native 60 kHz samples."""

from pathlib import Path
import csv
import hashlib
import subprocess
import sys
import numpy as np
import xlrd


def ticks(file, row, digest):
    path = root / (file + ".xls")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    values = xlrd.open_workbook(str(path)).sheet_by_index(0).row_values(row - 1)
    return np.array([round(v * 60000) for v in values[4:] if v != ""])


def normalize(x):
    y = x - x.mean(axis=-1, keepdims=True)
    return y / np.linalg.norm(y, axis=-1, keepdims=True)


def score(sample, refs):
    candidates = normalize(
        np.lib.stride_tricks.sliding_window_view(pcm[sample - 90 : sample + 90], 120)
    )
    templates = normalize(np.stack([pcm[i - 60 : i + 60] for i in refs]))
    cor = templates @ candidates.T
    return dict(
        signed=np.median(cor.max(axis=1)),
        absolute=np.median(abs(cor).max(axis=1)),
        negative=np.median(cor.min(axis=1)),
        shift_samples=np.median(cor.argmax(axis=1) - 30),
    )


def describe(name, sample, refs):
    values = score(sample, refs)
    return dict(
        name=name,
        sample=sample,
        ms=(sample - expected) / 60,
        **{k: round(float(v), 6) for k, v in values.items()},
    )


root, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
a = ticks("sw140a_Coda_15", 12, "15784ddca7b91745fc18204481eb48410d364f66e43b768788277e747941fc4d")
b, other = [
    ticks("sw140b_Coda_19", r, "899236241eaf8ebbba5df1648f170f94a2526aa5f1d841ba1b4874f18fd08aa6")
    for r in (11, 10)
]
file = root / "sw140b_Coda_19.flac"
assert (
    hashlib.sha256(file.read_bytes()).hexdigest()
    == "9066371a27f38d9aceedba0a9815ae30a6c04ac57f4dcf89d163ae49fe1817c1"
)
pcm = np.frombuffer(
    subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(file), "-f", "s16le", "-"]), "<i2"
).astype(float)
expected = round(a[4] + np.median((b - a)[:4]))
ref = b[:4]
controls = [describe("flank", expected + 120 * i, ref) for i in range(-20, 21) if i]
rows = [
    describe("expected", expected, ref),
    describe("marked", b[4], ref),
    describe("expected_vs_other_row", expected, other),
    describe("marked_vs_other_row", b[4], other),
    describe("marked_vs_expected", b[4], [expected]),
]
rows.extend(describe("earlier" + str(i + 1), t, np.delete(ref, i)) for i, t in enumerate(ref))
for r in rows:
    print(*r.values())
for key in ("signed", "absolute"):
    vals = [r[key] for r in controls]
    print(
        key,
        "controls",
        len(vals),
        "median",
        np.median(vals),
        "max",
        max(vals),
        "at least as high as expected",
        sum(v >= rows[0][key] for v in vals),
    )
print(
    "Gap errors before and with expected sample",
    np.round(np.diff(b - a) / 60, 4),
    np.round(np.diff(np.r_[b[:4], expected] - a) / 60, 4),
)
with (out / "shape.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows + controls)
