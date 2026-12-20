"""Recover local paths from pressure, or tentative sources from within-click IPIs."""

import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

HERE = Path(__file__).resolve().parent
SURVEY = "DCLDE2020 DetectionData.xlsx"
SURVEY_SHA = "ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c"
IPI_SHA = "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected input bytes in {path.name}")


Feature = float | tuple[float, ...]


class Mark(NamedTuple):
    time: float  # seconds on one file clock
    feature: Feature  # µs/m, ms within a click, or a unit direction
    corroboration: Feature | None
    locator: int  # zero-based raw sample or one-based workbook row
    blind: bool = False  # additional phone, never used to admit a mark


@dataclass
class Recording:
    name: str
    day: str
    encounter: str
    source: str
    end: float  # last observable second, not an assumption of silence
    marks: list[Mark]
    counts: Counter


# A 129-tap FIR centred on each eighth sample. Output ticks are 16 µs.
RATE = 62500
FIR = signal.firwin(129, [3500, 19000], pass_zero=False, fs=500000).astype("f4")


def pressure(path, stop=None):
    n = -1 if stop is None else int(stop * 500000)
    x, rate = sf.read(path, frames=n, dtype="int16")
    if rate != 500000 or x.ndim != 2 or x.shape[1] != 6:
        raise ValueError(f"Unexpected array in {path.name}")
    return np.array([signal.upfirdn(FIR, ch, down=8)[8 : 8 + len(ch) // 8] for ch in x.T])


def peaks(x):
    # A symmetric local test has bounded lookahead. Global peak sorting would not.
    power = ndimage.uniform_filter1d(x.astype(float) ** 2, 13)
    block = RATE // 10
    previous = np.median(power[: len(power) // block * block].reshape(-1, block), axis=1)
    noise = np.repeat(np.r_[np.inf, np.maximum(1, previous)], block)[: len(x)]
    top = ndimage.maximum_filter1d(power, 1001)
    return np.flatnonzero((power == top) & (power > 25 * noise))


def delay(x, pulse, start, center, radius):
    """Return delay in µs, normalized correlation and margin over rival peaks."""
    offset = round(center / 16) - radius
    i = start + offset
    section = x[i : i + 2 * radius + len(pulse)].astype(float)
    energy = np.convolve(section**2, np.ones(len(pulse)), "valid")
    corr = np.correlate(section, pulse, "valid") / np.sqrt(np.maximum(1e-12, energy * (pulse @ pulse)))
    k = int(corr.argmax())
    best = corr[k]
    shift = 0.0
    if 0 < k < 2 * radius:
        a, b, c = corr[k - 1 : k + 2]
        if a + c < 2 * b:
            shift = (a - c) / (2 * (a + c - 2 * b))
    corr[max(0, k - 3) : k + 4] = 0
    return (offset + k + shift) * 16, best, best - corr.max()


def paths(x, positions, reverse=False):
    """Measure on 4, check 5 and 6, corroborate on 1 and 3. Keep 2 blind."""
    # Sensitivity run moves the clock AND the short baseline to the other cluster.
    if reverse:
        x, positions = x[[3, 4, 5, 0, 1, 2]], positions[[3, 4, 5, 0, 1, 2]]
    dist = positions - positions[3]
    times = peaks(x[3])
    counts = Counter(peaks=len(times))
    marks = []
    for t in times:
        if t < 2375 or t + 2375 >= x.shape[1]:  # 38 ms covers the whole aperture
            continue
        pulse = x[3, t - 30 : t + 31].astype(float)
        u, p, mp = delay(x[4], pulse, t - 30, 0, 52)
        v, q, mq = delay(x[5], pulse, t - 30, 0, 98)
        u, v = u / dist[4], v / dist[5]
        if min(p, q) < 0.65 or min(mp, mq) < 0.08 or abs(u - v) > 12 or max(abs(u), abs(v)) > 710:
            continue
        left, r, mr = delay(x[0], pulse, t - 30, v * dist[0], 150)
        right, s, ms = delay(x[2], pulse, t - 30, v * dist[2], 150)
        a, b = left / dist[0], right / dist[2]
        far = None
        check = False
        if (
            min(r, s) >= 0.45
            and min(mr, ms) >= 0.06
            and abs(a - b) <= 3
            and max(abs(a - v), abs(b - v)) <= 35
            and max(abs(a), abs(b)) <= 710
        ):
            far = (a + b) / 2
            # How often does an unused sensor's best peak land near interpolation?
            lag, peak, _ = delay(x[1], pulse, t - 30, v * dist[1], 150)
            expected = left + (right - left) * (dist[1] - dist[0]) / (dist[2] - dist[0])
            check = bool(peak >= 0.4 and abs(lag - expected) <= 48)
        marks.append(Mark(t / RATE, v, far, int(t) * 8, check))
    counts.update(
        local=len(marks),
        supported=sum(m.corroboration is not None for m in marks),
        blind=sum(m.blind for m in marks),
    )
    return marks, counts


def geometries(folder):
    import openpyxl

    verify(folder / SURVEY, SURVEY_SHA)
    book = openpyxl.load_workbook(folder / SURVEY, data_only=True, read_only=True)
    intervals = defaultdict(list)
    for ship in ("1705", "1706"):
        for row in list(book[ship + "_Array"].values)[1:]:
            if row[2] and row[12] != "NA":
                intervals[ship].append((row[2], row[3], -np.array(row[6:18:2], float)))
    book.close()
    return intervals


def geometry(name, intervals):
    from datetime import datetime

    start = datetime.strptime(Path(name).stem[5:], "%Y%m%d_%H%M%S_%f")
    (pos,) = [pos for a, b, pos in intervals[name[:4]] if a <= start < b]
    if np.ptp(pos) > 45 or np.max(np.diff(pos)[[0, 1, 3, 4]]) > 1.1:
        raise ValueError("Delay search would need review")
    return pos


def schedule(split):
    with (HERE / "schedule.csv").open() as f:
        return [r for r in csv.DictReader(f) if r["split"] == split]


def array_recording(folder, row, intervals, sha, reverse=False, stop=None):
    name = row["file"]
    path = folder / name
    verify(path, sha)
    x = pressure(path, stop)
    marks, counts = paths(x, geometry(name, intervals), reverse)
    return Recording(name, row["day"], row["encounter"], "array", len(x[0]) / RATE - 0.038, marks, counts)


def workbook(path, split, ipi_tol=1e-9):
    """Use only this year's times and features. Check name conflicts across metadata."""
    import openpyxl

    verify(path, IPI_SHA)
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    data = defaultdict(list)
    labels = defaultdict(set)
    year = 2022 if split == "dev" else 2023
    for sheet in book:
        for n, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), 2):
            yr, mode, day, name = row[:4]
            if not mode:
                continue
            name = name.strip()
            labels[name].add((sheet.title, mode, day))
            if yr == year:
                key = ("ipi" if mode.startswith("systematic") else "first", day.date().isoformat(), name)
                t = float(row[4])  # Four 2023 first-click cells are numeric text.
                if not np.isfinite(t):
                    raise ValueError(f"Invalid time in {sheet.title} E{n}")
                data[key].append((n, t, *row[5:8]))
    book.close()
    for (source, day, name), rows in sorted(data.items()):
        counts = Counter(rows=len(rows))
        end = max(t for _, t, *_ in rows)
        marks = []
        if len(labels[name]) > 1:
            counts["disputed_rows"] = len(rows)
        else:
            for n, t, phase, cep, auto in rows:
                if not 1.5 <= phase <= 4.5:
                    continue
                others = [
                    x for x in (cep, auto) if isinstance(x, (int, float)) and abs(x - phase) <= 0.12 + ipi_tol
                ]
                alt = min(others, key=lambda x: abs(x - phase)) if others else None
                marks.append(Mark(t, phase, alt, n))
        counts.update(local=len(marks), supported=sum(m.corroboration is not None for m in marks))
        yield Recording(name, day, name, source, end, sorted(marks, key=lambda m: m.time), counts)
