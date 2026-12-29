"""A selected Mauritius case where a faster pulse train fits both predictions."""

import argparse
import csv
import sys
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import at_sea as d
import inputs
import outcome as score
import waveform as w

RATE = 256_000
T = (14702672, 14712277, 14722027, 14731782)
WIDTH = 160


def convert(x):
    out = resample_poly(x.astype(float), 25, 32)
    return np.clip(np.rint(out), -32768, 32767).astype(np.int16)


def guard(src, whole, at):
    # The first excluded resampled tick is at +3 ms. Include FIR reach.
    stop = at + d.WAIT
    limit = (32 * at) // 25 + (3060 * RATE) // 1_000_000
    max_read = (32 * (stop - 1) + 320) // 25
    assert max_read < limit <= len(src)
    # Start on a polyphase boundary. Check the right boundary twice.
    start = max(0, (at // 25 - 20) * 32)
    i = at - start * 25 // 32
    scratch = src[start:limit]
    noise = np.array([32767, -32768] * 2000, np.int16)
    for probe in (scratch, np.r_[scratch, noise]):
        x = convert(probe)
        np.testing.assert_array_equal(x[i : i + d.WAIT], whole[at:stop])


def periods(t, n):
    if n < 2 or len(t) != 4:
        raise ValueError("four primaries and subdivision required")
    for j, (u, v) in enumerate(pairwise(t)):
        for phase in range(1, n):
            pos = u + round(Fraction((v - u) * phase, n))
            if pos + WIDTH + 1030 < t[-1] + 600:
                yield j, phase, pos
    for phase in range(1, n + 2):
        delay = round(Fraction((t[-1] - t[-2]) * phase, n))
        if delay <= 200 * d.MS:
            yield 3, phase, t[-1] + delay


def accept(band, origin, src, t0, at):
    rows = w.catalog(band, at - WIDTH, at + WIDTH, min_db=6).items
    if not rows:
        return None, False, False
    (point,) = rows
    if not -20 <= point.db - origin.heard[t0].db <= 9:
        return point.t, False, False
    direct = w.similarity(band, origin.ticks[t0], point.t) >= 0.55
    return point.t, direct or w.similarity(band, src, point.t) >= 0.55, direct


def marks(path, t):
    # Position is in units of 1/25 native sample = 1/32 resampled tick.
    rows = []
    with path.open(encoding="utf-8-sig") as file:
        for i, row in enumerate(csv.DictReader(file), start=2):
            pos = 25 * round(Fraction(row["T_H0"]) * RATE)
            if 32 * (t[0] - 100 * d.MS) <= pos <= 32 * (t[-1] + 100 * d.MS):
                rows.append((pos, i, row["track"]))
    assert len(rows) == 22 and all(not row[2] for row in rows)
    return rows


def nearest(rows, t):
    pos, line, _ = min(rows, key=lambda row: abs(row[0] - 32 * t))
    return line, (pos - 32 * t) / (32 * d.MS)


def run(folder):
    for row in inputs.inventory():
        if row[0].parent.name == "mauritius":
            inputs.acquire(folder, row, False)
    data = folder / "mauritius"
    with sf.SoundFile(data / "20230504_081356UTC_V12.wav") as f:
        assert (f.channels, f.samplerate, len(f), f.subtype) == (5, RATE, 24714720, "PCM_16")
        source = f.read(dtype="int16")[:, 0].copy()
    raw = convert(source)
    guard(source, raw, T[-1])
    _, groups = d.scan(raw)
    assert T in groups
    clipped = raw[: T[-1] + d.WAIT]
    assert T in d.scan(clipped)[1]
    first, calls = d.open_prefix(clipped, T, verify=True)
    assert [calls[q].delay for q in ("short", "long")] == [3197, 6432]
    print("081356 H0 selected fourth time", T[-1] / d.FS, "s, 200 kHz ticks", *T)
    print("gaps ms", *[(v - u) / d.MS for u, v in pairwise(T)])
    field = d.Field("example", "Indian", "Mauritius", "081356", "-", 0, 0, len(raw), ())
    for arm, q in calls.items():
        template = score.template(raw, T[0] + q.template)
        y = score.assess(raw, score.Claim(field, T, arm, q, first, template), None)
        hit = y.hits[0]
        print(
            arm,
            "predicted ms",
            q.delay / d.MS,
            "observed ms",
            (q.delay + hit.offset) / d.MS,
            "cosine",
            f"{hit.similarity:.5f}",
            "pass",
            y.score(),
        )
    # Freeze all times before reading any annotation or scoring the alternative.
    slots = list(periods(T, 3))
    band = w.frequency(raw[T[0] - w.BASE : T[-1] + 215 * d.MS])
    rows = marks(data / "20230504_081356_validated_clicks.csv", T)
    print("nearby untracked marks", len(rows), "primary CSV lines", *[nearest(rows, t)[0] for t in T])
    print("P phase predicted_tick peak_tick accepted direct CSV_line mark_minus_prediction_ms")
    totals = [[], []]
    for j, phase, t in slots:
        point, ok, direct = accept(band, first, calls["short"].template, j, t - T[0])
        line, diff = nearest(rows, t)
        totals[int(j == 3)].append(ok)
        print(
            j + 1, phase, t, point + T[0] if point is not None else "-", int(ok), int(direct), line, f"{diff:.6f}"
        )
    for label, flags in zip(("between", "after"), totals, strict=True):
        print(label, sum(flags), "of", len(flags))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    run(parser.parse_args().folder)
