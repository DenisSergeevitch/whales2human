"""Rebuild the three selected sets of timing pairs from S1812G and T-2560 directions."""

import csv
from datetime import datetime, timezone
import gzip
import hashlib
from pathlib import Path
import sys

import numpy as np
import soundfile as sf

SOURCE = Path(__file__).resolve().parents[1] / "gulf-pace"
MINUTES = SOURCE / "minutes-rest2018.csv.gz"
RATE = 9766
FILES = {
    "2018_0707_065929": (
        "fcf510f028dc484a1fc26aa2b5a7434457010c63f1a5f205d110bdf2b7aaaeac",
        [(303, 407), (306, 307)],
    ),
    "2018_0819_085057": (
        "f6aa5b967dfd6d93736549e29472ecc5deccb3451208a1bc955d43a6bc7a88ee",
        [(671, 42)],
    ),
}


def check(path, expected):
    with path.open("rb") as fp:
        if hashlib.file_digest(fp, "sha256").hexdigest() != expected:
            raise ValueError(f"input differs: {path.name}")


def directions(stem, tracks):
    epoch = (
        datetime.strptime(stem, "%Y_%m%d_%H%M%S")
        .replace(tzinfo=timezone.utc)
        .timestamp()
    )
    result = {k: [] for first, _ in tracks for k in (first, first + 1)}
    with gzip.open(MINUTES, "rt") as f:
        for row in csv.DictReader(f):
            track = int(row["whale"])
            if track in result:
                result[track].append(
                    (
                        float(row["time"]) - epoch,
                        float(row["sine"]),
                        float(row["interval"]),
                    )
                )
    result = {k: np.array(v).T for k, v in result.items()}
    for times, _, gaps in result.values():
        assert (np.diff(times) > 0).all() and sum(gaps > 0.2) >= 8
    return result


def detections(audio, curves, audit=None):
    check(
        SOURCE / "vla.py",
        "736d3a86baea32120766a22d522fbcd7151f9b6a51f8aaf32d4076d14cb07f74",
    )
    sys.path.insert(0, str(SOURCE))
    import vla

    lo = min(x[0, 0] for x in curves.values())
    hi = max(x[0, -1] for x in curves.values())
    seconds = len(audio) // RATE
    out = []
    for start in range(0, seconds, 60):
        duration = min(seconds - start, 60)
        if duration < 5 or start > hi or start + duration <= lo:
            continue
        audio.seek(start * RATE)
        samples = audio.read(duration * RATE, dtype="float32")
        assert len(samples) == duration * RATE
        rows, _ = (
            vla.clicks(samples) if audit is None else audit.capture(vla, samples, start)
        )
        rows[:, 0] += start
        z = rows.astype("float32")
        out.append(rows[z[:, 11] > z[:, 13], :4])
    rows = np.concatenate(out)
    return rows[:, 0], rows[:, 1:].astype("float32").astype(float)


def match(t, delays, left, right, audit=None):
    offsets = np.array([-25, 50, 75])
    s = delays / (offsets * RATE / 1500)
    mean = np.average(s, axis=1, weights=offsets**2)
    median = np.median(s, axis=1)
    angle = np.where(abs(mean - median) < 0.03, mean, median)
    lo = max(left[0, 0], right[0, 0])
    hi = min(left[0, -1], right[0, -1])
    use = np.flatnonzero((t >= lo) & (t <= hi))
    valid = (t[use] >= lo + 1) & (t[use] <= hi - 1)
    curves = []
    for centers, values, _ in (left, right):
        before = np.searchsorted(centers, t[use], side="right") - 1
        after = np.searchsorted(centers, t[use])
        valid &= centers[after] - centers[before] <= 60
        curves.append(np.interp(t[use], centers, values))
    links = []
    anchors = 0
    candidates = 0
    for u, v in (curves, curves[::-1]):
        a, b = np.arcsin(u), np.arcsin(v)
        g = 400 / 1500 * np.sin((b - a) / 2) / np.cos((b + a) / 2)
        eligible = (
            valid
            & (abs(angle[use] - u) < 0.012)
            & (v - u >= 0.04)
            & (v + u > 0)
            & (g >= 0.012)
            & (g <= 0.250)
        )
        partners = use[abs(angle[use] - v) < 0.012]
        for pos in np.flatnonzero(eligible):
            i = use[pos]
            target = 100 * (v[pos] - u[pos]) / 1500
            anchors += 1
            options = partners[
                (partners != i)
                & (t[partners] >= t[i] + (target - 0.006))
                & (t[partners] <= t[i] + (target + 0.006))
            ]
            candidates += len(options)
            if len(options):
                links.append((i, options[abs(t[options] - t[i] - target).argmin()]))
    first, second = np.array(sorted(links)).T
    print(
        "anchors",
        anchors,
        "candidates",
        candidates,
        "links",
        len(links),
        "distinct partners",
        len(set(second)),
    )
    stamps = t[:, None] * RATE + np.insert(delays, 1, 0, axis=1)
    assert np.all(np.diff(t[first]) > 0)
    if audit is not None:
        audit.select(t, delays, np.column_stack([first, second]))
    return np.stack([stamps[first], stamps[second]], axis=1)


def inputs(folder, *, audit=None):
    check(MINUTES, "2203329afb06ce582e713e0c3f72cd73a0cd6d73c60447daf464aabb76709fb3")
    for stem, (sha, tracks) in FILES.items():
        file = folder / f"SHRU_{stem}.flac"
        check(file, sha)
        curves = directions(stem, tracks)
        if audit is not None:
            audit.blocks.clear()
        with sf.SoundFile(file) as f:
            assert (f.samplerate, f.channels, f.subtype) == (RATE, 4, "PCM_16")
            t, dt = detections(f, curves, audit)
            seen = set()
            for k, n in tracks:
                print(file.name, k, k + 1)
                stamps = match(t, dt, curves[k], curves[k + 1], audit)
                assert stamps.shape[1:] == (2, 4)
                if len(stamps) != n:
                    if audit is None:
                        raise ValueError(
                            f"Expected {n} links, found {len(stamps)}. Run rounding.py for a diagnostic."
                        )
                    print("different link count, expected", n)
                marks = set(stamps[:, :, 1].ravel())
                sig = hashlib.sha256(stamps.astype("<f8").tobytes()).hexdigest()
                print("shared 200 m marks", len(marks & seen), "time hash", sig)
                seen |= marks
                yield k, stamps, f


if __name__ == "__main__":
    for _ in inputs(Path(sys.argv[1])):
        pass
