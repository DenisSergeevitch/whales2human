"""T-3326. Predict each central hydrophone from three others. All delays come from the flanks."""

import csv
import hashlib
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from scipy.signal.windows import tukey

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
BAND = slice(32, 121)  # 2 to 7.5 kHz at 62.5 Hz per bin
FREQUENCY = np.fft.rfftfreq(256, 1 / 16000)[BAND]
WINDOW = tukey(256, alpha=0.5)[:, None]


def verify(folder, panel="development"):
    plan = {"development": "mixture-plan.md", "test": "cancel-plan.md"}[panel]
    pins = re.findall(r"^([0-9a-f]{64})  (\S+)$", (HERE / plan).read_text(), re.MULTILINE)
    common = re.findall(r"[a-f0-9]{64}", (HERE / "audio-plan.md").read_text())
    (days,) = re.findall(
        r"^([a-f0-9]{64})  experiments/whale-minutes/days.csv$", (HERE / "plan.md").read_text(), re.MULTILINE
    )
    if len(pins) != 6 or len(common) != 3:
        raise ValueError("missing plans or hashes")
    pins.extend(zip(common, ("../adeon/lander.py", "recorders.csv", "moved.csv"), strict=True))
    for sha, name in [*pins, (days, "days.csv")]:
        p = (folder if name.endswith(".parquet") else TABLES) / name
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(f"input changed: {name}")
    with (TABLES / "recorders.csv").open() as f:
        return {r["recorder"]: r for r in csv.DictReader(f)}


def clicks(folder, dev, stamps):
    """Key exported peaks by integer sample in the recording."""
    columns = ["recording", "second", "whale", "echo", "bearing", "x", "y", "up"]
    table = pq.read_table(folder / f"{dev}.parquet", columns=columns, filters=[("recording", "in", list(stamps))])
    files = defaultdict(dict)
    for r in table.to_pylist():
        marks = files[r["recording"]]
        t = round(r["second"] * 16000)
        if t in marks:
            raise ValueError("duplicate peak")
        marks[t] = r
    return files


def delays(rec, left, right):
    """Relative times in seconds. Channels 1, 2 and 4 sit at the ends of the up, x and y arms."""
    if rec["corner"] != "3":
        raise ValueError("array geometry")

    def time(axis):
        component = (left[axis] + right[axis]) / 2
        return -component * float(rec[axis + "_cm"]) / (100 * 1500)

    return np.array([time("up"), time("x"), 0.0, time("y")])


def residual_matrix(design):
    """PRESS identity. After dividing each row by its diagonal, e_i = y_i - fit_{-i}(y_{-i})."""
    adjoint = design.conj().swapaxes(1, 2)
    projection = design @ np.linalg.solve(adjoint @ design, adjoint)
    residual = np.eye(4) - projection
    return residual / np.diagonal(residual, axis1=1, axis2=2)[:, :, None]


class Test:
    def __init__(self, a, b):
        design = np.exp(-2j * np.pi * FREQUENCY[:, None, None] * np.stack((a, b), axis=1))
        z = design[:, :, 0].conj() * design[:, :, 1]
        # With one channel removed the squared singular values are 3 +/- the absolute inner product.
        cross = np.abs(z.sum(axis=1, keepdims=True) - z)
        self.keep = np.all(3 - cross >= (3 + cross) / 16, axis=1)
        self.count = int(self.keep.sum())
        if self.count >= 24:
            h = design[self.keep]
            self.models = np.stack([residual_matrix(m) for m in (h[:, :, :1], h[:, :, 1:], h)])

    def tests(self, clip):
        if self.count < 24:
            return "-"
        y = np.fft.rfft(clip * WINDOW, axis=0)[BAND][self.keep]
        power = np.sum(np.abs(y) ** 2)
        errors = self.models @ y[:, :, None]
        a, b, both = np.sum(np.abs(errors) ** 2, axis=(1, 2, 3))
        return f"{int(both < 0.8 * min(a, b))}{int(power > 0 and both <= 0.25 * power)}"

    def decide(self, clip):
        bits = self.tests(clip)
        return -1 if bits == "-" else int(bits == "11")
