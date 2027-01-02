"""Three simultaneous Red receivers under a fixed channel per probe."""
import hashlib
import json
from pathlib import Path
import sys

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import audio_ipi as ipi

FS, N = 120000, 12000
OFFSETS = np.arange(-400, 401)  # bins are 10 Hz on both grids
BINS = 2500 + OFFSETS
WEIGHT = .5 + .5*np.cos(np.pi*OFFSETS/400)
MARKS = [.05 + .1*j for j in range(5)]
INDICES = range(48, 4588, 96)
GAPS = (0, 3, 4)
TOL = .25  # ms


def validate(folder):
    source = (HERE.parent/"audio_ipi.py").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(source).hexdigest() != "f49ee216b1519078270d7951a2b6d0c46f548d864d245d3b92ff627558bc843c":
        raise ValueError("Unexpected #748 version")
    pins = (HERE/"inputs.sha256").read_text().splitlines()
    if len(pins) != 4:
        raise ValueError("Incomplete manifest")
    files = []
    for i, line in enumerate(pins, 1):
        digest, name = line.split()
        path = folder/name
        with path.open("rb") as f:
            if name != f"red_{i}.mat" or hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Unexpected Red file")
        with h5py.File(path) as f:
            values = [f[k][()].item() for k in ("version", "params/fc", "params/fs_delay",
                                                  "params/fs_time", "meta/delay_tracking")]
            if values != [1, 25000, 19200, 96, 1] or f["h_hat"].shape != (4588, 3, 768):
                raise ValueError("Incompatible channel format")
        files.append(path)
    return files


def analytic(coefficients):
    spectrum = np.zeros(N, complex)
    spectrum[BINS] = coefficients
    return np.fft.ifft(spectrum)


def pulse(h):
    # Keep the signed baseband response when moving it to the positive carrier.
    transfer = 1 if h is None else np.fft.fft(h, 1920)[OFFSETS]
    z = analytic(WEIGHT*transfer)
    peak = np.argmax(abs(z))
    if not np.isfinite(z).all() or abs(z[peak]) == 0:
        raise ValueError("Missing peak")
    return np.roll(z, N//2-peak) * (.1/abs(z[peak]))


def probes(z):
    for gap in GAPS:
        p = z if gap == 0 else z + .7*np.roll(z, gap*120)
        energy = abs(p)**2
        if (energy[:240].sum()+energy[-240:].sum()) / energy.sum() > .001:
            raise ValueError("Too much energy at synthesis boundaries")
        yield p.real


def background(file, index, receiver):
    windows = []
    for click in range(5):
        rng = np.random.Generator(np.random.PCG64([20270105, file, index, receiver, click]))
        y = analytic(rng.standard_normal(801)+1j*rng.standard_normal(801)).real
        windows.append(y * (.1 / 10**1.25 / np.sqrt(np.mean(y*y))))
    return np.concatenate(windows)


def triplets(file, index, h=None):
    result = [dict(file=file, index=index, mode="flat" if h is None else "red",
                   gap=gap, estimates=[], flags=[]) for gap in GAPS]
    for receiver in range(3):
        noise = background(file, index, receiver)
        z = pulse(None if h is None else h[receiver])
        for row, probe in zip(result, probes(z), strict=True):
            x = np.tile(probe, 5)+noise
            _, estimate = ipi.measure(x, FS, MARKS, 5)
            row["estimates"].append(estimate["ipi"])
            row["flags"].append(estimate["conf"])
    return result


def check_gate(flat):
    for file in range(1, 5):
        for gap in (3, 4):
            group = [r for r in flat if r["file"] == file and r["gap"] == gap]
            good = sum(all(x is not None and abs(x-gap) <= TOL for x in r["estimates"]) for r in group)
            if len(group) != 48 or good < .95*48:
                raise ValueError(f"Flat channel failed for file {file}, {gap} ms: {good}/48")


def run(folder):
    files = validate(folder)
    rows = [r for file in range(1, 5) for index in INDICES for r in triplets(file, index)]
    check_gate(rows)
    for file, path in enumerate(files, 1):
        with h5py.File(path) as f:
            for index in INDICES:
                raw = f["h_hat"][index]
                rows.extend(triplets(file, index, raw["real"]+1j*raw["imag"]))
    return rows
