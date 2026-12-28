"""Recount decisions from the same verified files after check.py."""
import csv
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

directory = Path(sys.argv[1])
worksheet = Path(__file__).resolve().parents[1] / "ble-missing-middle/echo-pairs.csv"
files = {"20191101T204618Z", "20191102T094618Z", "20191105T180618Z"}
# Direct discrete transform in place of the real FFT.
n = np.arange(128)
dft = np.exp(-2j * np.pi * np.outer(np.arange(16, 61), n) / 128) * np.sin(np.pi * n / 127)**2


def templates(x, y):
    z = np.stack((x, y), axis=2)
    size = np.sqrt((abs(z)**2).sum(axis=1, keepdims=True))
    u, s, _ = np.linalg.svd(z / np.where(size == 0, 1, size), full_matrices=False)
    return u[:, :, 0], s[:, 0]**2 - s[:, 1]**2 > 1e-10


def decision(a, b, good, target):
    h = np.stack((a, b), axis=2)
    g = h[:, :3].conj().transpose(0, 2, 1)
    gram = g @ h[:, :3]
    lo, hi = np.linalg.eigvalsh(gram).T
    use = good & (lo >= hi / 16) & (hi > 0)
    if sum(use) < 12:
        return int(sum(use)), "-"
    rhs = (g @ target[:, :3, None])[use]
    weights = np.linalg.solve(gram[use], rhs)
    solo = rhs[:, :, 0] / np.diagonal(gram[use], axis1=1, axis2=2)
    out = h[use, 3]
    actual = target[use, 3]
    p = sum(abs(actual)**2)
    if p == 0:
        return int(sum(use)), "-"
    joint = sum(abs((out * weights[:, :, 0]).sum(axis=1) - actual)**2)
    own = (abs(out * solo - actual[:, None])**2).sum(axis=0)
    hit = ""
    if 4 * joint <= p:
        if 5 * joint < 4 * own[1]:
            hit += "A"
        if 5 * joint < 4 * own[0]:
            hit += "B"
    return int(sum(use)), hit or "."


def recompute(row):
    filename = directory / ("AMAR384." + row["file384"] + ".flac")
    times = [int(row[f"raw_{x}_{i}"]) for x in "ab" for i in range(3)]
    assert all(abs(t - s) >= 128 for i, t in enumerate(times) for s in times[:i])
    data = [sf.read(filename, start=t-64, stop=t+64)[0] for t in times]
    assert np.max(np.abs(data)) < .999
    u, x, v, r, y, s = [dft @ cut for cut in data]
    a, ok = templates(u, v)
    b, valid = templates(r, s)
    mix = sum(z / np.sqrt((abs(z[:, :3])**2).sum()) for z in (x, y))
    signals = [mix, x+y, x, y]
    for cut in (data[1], data[4]):
        delayed = cut.copy()
        delayed[48:] += cut[:80]/2
        signals.append(dft @ delayed)
    values = [decision(a, b, ok & valid, z) for z in signals]
    values.append(decision(a, b[:, [3, 1, 2, 0]], ok & valid, mix))
    return [str(values[0][0]), str(values[-1][0]), *(v for _, v in values)]


with worksheet.open() as f:
    rows = [r for r in csv.DictReader(f) if r["file384"] in files]
keep = set(r["pair"] for r in rows) - {r["pair"] for r in rows if "" in r.values()}
expected = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    fields = line.split()
    if fields[0].startswith("2019") and fields[1].isdigit():
        expected[fields[1], fields[3]] = fields[4:13]
assert len(expected) == 44
for row in rows:
    if row["pair"] in keep:
        key = row["pair"], row["reference"]
        assert recompute(row) == expected.pop(key), key
assert not expected
print("44 rows, 308 directional decision pairs agree")
