"""Pinned input decoding shared by both local calculations."""
import csv
import hashlib
import os
import sys
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat

TOOLS = Path(__file__).resolve().parents[2] / "tools"
sys.path.insert(0, str(TOOLS))
from s06 import END, FAULTS

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
GROUP = {"078a": "078a/085a/090b", "085a": "078a/085a/090b", "090b": "078a/085a/090b",
         "119b": "119b/097a", "097a": "119b/097a"}


@dataclass(frozen=True)
class Coda:
    line: int
    rec: str
    start: D
    wearer: bool
    outside: bool
    marks: tuple


@dataclass(frozen=True)
class Recording:
    tag: str
    rate: D
    pressure: np.ndarray
    good: np.ndarray
    codas: tuple


def verify(path, expected):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"Digest mismatch for {path.name}: {actual}")


def recordings(retag, directory):
    pins = [line.split() for line in Path(__file__).with_name("sensors.sha256").read_text().splitlines()]
    paths = [(directory / name, pin, name.split("_")[1][:4]) for pin, name in pins]
    verify(retag, PIN)
    for path, pin, _ in paths:
        verify(path, pin)
    codas = defaultdict(list)
    with retag.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"].split("_")[-1][-4:]
            if tag not in {tag for _, _, tag in paths}:
                continue
            role = int(row["Whale"])
            focal = D(row["Focal"])
            start = D(row["TsTo"])
            marks = [start]
            for gap in range(1, min(41, int(row["nClicks"]))):
                interval = D(row[f"ICI{gap}"] or "0")
                if interval <= 0:
                    break
                marks.append(marks[-1] + interval)
            codas[tag].append(Coda(line, row["REC"], start, focal == 1,
                                   focal == 0 and role > 1, tuple(marks)))
    for path, _, tag in paths:
        mat = loadmat(path, variable_names=("p", "fs"), squeeze_me=True)
        rate = D(str(mat["fs"]))
        if rate not in (D(10), D("12.5")) or not codas[tag]:
            raise ValueError(f"Unexpected sample rate or missing annotation on {tag}")
        pressure = mat["p"]
        good = np.isfinite(pressure)
        key = path.stem.split("prh")[0]
        good[:(D(30) * rate).__ceil__()] = False
        good[int((END[key] - 30) * rate):] = False
        for start, stop in FAULTS.get(key, ()):
            first = max(0, round(D(str(start)) * rate) - round(rate))
            last = round(D(str(stop)) * rate) + round(rate)
            good[first:last + 1] = False
        yield Recording(tag, rate, pressure, good, tuple(codas[tag]))
