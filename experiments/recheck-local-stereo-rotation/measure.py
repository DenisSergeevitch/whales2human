"""Read the pinned inputs and measure signed delays with the frozen click screen."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import subprocess
import argparse

import numpy as np
from scipy.io import loadmat, wavfile
from scipy.signal import butter, sosfiltfilt

FS = 120_000
CLIPS = range(1204, 1423)
MOTION_DIGEST = "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"
TABLE_DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MANIFEST_DIGEST = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
MANIFEST = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
BAND = butter(4, (2000, 45000), btype="bandpass", fs=FS, output="sos")
TICKS = np.arange(-153, 154)
WINDOW = np.hanning(120)
HALF = Decimal("0.5")

@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    focal: bool
    start: Decimal
    last: Decimal
    end: Decimal
    lag: float
    level: float
    projection: dict


def cli(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("s07_dir", type=Path)
    parser.add_argument("retag_csv", type=Path)
    parser.add_argument("s06_mat", type=Path)
    parser.add_argument("--projection", choices=("frozen", "legacy"), default="frozen",
                        help="Frozen plan projection or the original implementation sensitivity")
    return parser


def verify(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def verify_inputs(audio, retag, mat):
    # Git may check the text manifest out with CRLF on Windows.
    data = MANIFEST.read_bytes() if MANIFEST.is_file() else subprocess.check_output(
        ["git", "show", "8f90e2d502a94403471a2b97830e937c86f29dc1:experiments/stereo-caller-label.sha256"],
        cwd=MANIFEST.parents[1],
    )
    data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != MANIFEST_DIGEST:
        raise ValueError("T-914 manifest SHA-256 mismatch")
    rows = {name: digest for digest, name in (
        line.split() for line in data.decode("ascii").splitlines())}
    expected_names = {"S19A/dswp-2014-2016-retagged-maor-2025.csv"} | {
        f"S07/{clip}.wav" for clip in CLIPS}
    if rows.keys() != expected_names or rows[
        "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    ] != TABLE_DIGEST:
        raise ValueError("Unexpected T-914 input cohort")
    verify(retag, TABLE_DIGEST)
    verify(mat, MOTION_DIGEST)
    for clip in CLIPS:
        verify(audio / f"{clip}.wav", rows[f"S07/{clip}.wav"])


def mark_times(row):
    times = [Decimal(row["TsTo"])]
    for index in range(1, min(41, int(float(row["nClicks"])))):
        gap = Decimal(row[f"ICI{index}"] or "0")
        if gap <= 0:
            break
        times.append(times[-1] + gap)
    return times


def unit(vector):
    length = np.linalg.norm(vector)
    if not np.isfinite(length) or length <= 0:
        raise ValueError("Degenerate sensor frame")
    return vector / length


def basis(acceleration, magnetic):
    forward = unit(acceleration)
    side = unit(np.cross(acceleration, magnetic))
    return np.column_stack((forward, side, np.cross(forward, side)))


def projection(motion, sample, variant="frozen"):
    if sample < 0 or sample >= len(motion["A"]):
        return None
    try:
        tag = basis(motion["A"][sample], motion["M"][sample])
        wearer = basis(motion["Aw"][sample], motion["Mw"][sample])
    except ValueError:
        return None
    if variant == "legacy":
        return float(wearer[:, 0] @ tag[:, 1])  # (W.T @ T)[0, 1]
    return float((wearer @ tag.T)[0, 1])


def best_delay(segment):
    left, right = (segment.T * WINDOW)
    norm = np.linalg.norm(left) * np.linalg.norm(right)
    if norm == 0:
        return None
    x, y = np.fft.rfft([left, right], n=240)
    correlation = np.fft.irfft(x.conj() * y, n=7680)[TICKS] * 32
    index = np.argmax(correlation)
    if index == 0 or index == len(TICKS) - 1 or correlation[index] < 0.70 * norm:
        return None
    return float(TICKS[index]) * 1e6 / (32 * FS)


def extract(pcm, times, competing, audit, delay_method):
    raw = pcm / 32768.
    filtered = sosfiltfilt(BAND, raw, axis=0)
    envelope = abs(filtered).sum(axis=1)
    floor = np.median(abs(filtered), axis=0)
    accepted = []
    for time in times:
        audit["marks"] += 1
        expected = round(FS * (time - times[0] + HALF))
        if expected - 240 < 1200 or expected + 241 > len(pcm) - 1200:
            audit["edge"] += 1
            continue
        if np.any((competing >= float(time) - .003) & (competing < float(time) + .003)):
            audit["collision"] += 1
            continue
        peak = expected - 240 + int(np.argmax(envelope[expected - 240:expected + 241]))
        if np.max(abs(raw[peak - 60:peak + 61])) >= .999:
            audit["clipping"] += 1
            continue
        if np.any(np.max(abs(filtered[peak - 3:peak + 4]), axis=0) <= 10 * floor):
            audit["weak"] += 1
            continue
        delay = delay_method(filtered[peak - 60:peak + 60])
        if delay is None:
            audit["correlation"] += 1
            continue
        accepted.append((delay, float(envelope[peak])))
        audit["accepted"] += 1
    return np.median(accepted, axis=0) if len(accepted) >= 3 else None


def load(audio, retag, mat, delay_method=best_delay,
         projection_method=projection, variant="frozen"):
    verify_inputs(audio, retag, mat)
    motion = loadmat(mat, variable_names=["A", "M", "Aw", "Mw", "fs"])
    if motion["fs"].item() != 10:
        raise ValueError("Expected 10 Hz S06 posture samples")
    with retag.open("r", newline="", encoding="utf-8-sig") as stream:
        rows = {line: row for line, row in enumerate(csv.DictReader(stream), 2)
                if row["Tag"] == "sw061b"}
    mapped = range(2, 220)
    recs = tuple(dict.fromkeys(rows[line]["REC"] for line in mapped))
    order = sorted(mapped, key=lambda line: (
        recs.index(rows[line]["REC"]), int(rows[line]["Whale"]), line))
    marks = {line: mark_times(row) for line, row in rows.items()}
    all_marks = np.array([(line, float(t)) for line, times in marks.items() for t in times])
    audit = Counter()
    exclusions = Counter()
    ends = defaultdict(list)
    calls = []
    for line, clip in zip(order, (c for c in CLIPS if c != 1390), strict=True):
        row, times = rows[line], marks[line]
        rec = row["REC"]
        start, last = times[0], times[-1]
        duration = Decimal(row["Duration"])
        end = start + duration + HALF
        ends[rec].append(end)
        path = audio / f"{clip}.wav"
        rate, pcm = wavfile.read(path)
        if rate != FS or pcm.dtype != np.int16 or pcm.ndim != 2 or pcm.shape[1] != 2:
            raise ValueError(f"Expected 120 kHz int16 stereo in {path.name}")
        if abs(len(pcm) - FS * (1 + duration)) > Decimal("2.5"):
            raise ValueError(f"Joined duration differs by more than 2.5 samples: {path.name}")
        if start < 60 or last > 26678:
            exclusions["attachment_margin"] += 1
            continue
        competing = all_marks[all_marks[:, 0] != line, 1]
        measurement = extract(pcm, times, competing, audit, delay_method)
        if measurement is None:
            exclusions["under_three_clicks"] += 1
            continue
        k = int(10 * start)
        pose = {shift: projection_method(motion, k + shift, variant) for shift in (-1, 0, 1)}
        if pose[0] is None:
            exclusions["invalid_frame"] += 1
            continue
        if row["Focal"] not in {"0.0", "1.0"}:
            exclusions["unknown_role"] += 1
            continue
        lag, level = map(float, measurement)
        calls.append(Call(line, rec, row["Focal"] == "1.0", start, last, end, lag, level, pose))
    counts = {"mapped": len(order), "measured": len(calls),
              "focal_measured": sum(c.focal for c in calls),
              "clicks": dict(sorted(audit.items())), "exclusions": dict(sorted(exclusions.items()))}
    return recs, calls, {rec: max(times) for rec, times in ends.items()}, counts
