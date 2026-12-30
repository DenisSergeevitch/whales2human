"""Conditional direct-path range test on two external openings of S04.

Keep only elapsed times. Do not select any other mark or look up a response.
"""

import math
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interval
from common import pinned, table

RATE = 60000
MS = F(1, 1000)
STEMS = ("sw140a_Coda_15", "sw140b_Coda_19")
G = F(2, 1555) - F(1, 1445)
RADII = (90, 30, 60, 150, 180)
PPM = (0, 20, 40, 50, 100)
ERRORS = [F(i) for i in ("0", ".25", ".5", "1", "1.5", "2", "3", "5")]


def read(folder):
    exact = {}
    marks = {}
    support = []
    peaks = {w: {} for w in RADII}
    for k, stem in enumerate(STEMS):
        sheet = xlrd.open_workbook(
            str(pinned(folder, stem + ".xls")), on_demand=True
        ).sheet_by_index(0)
        assert [x.strip() for x in sheet.row_values(0)[:2]] == ["Coda size", "Focal"]
        with sf.SoundFile(pinned(folder, stem + ".flac")) as sound:
            assert (sound.samplerate, sound.channels, sound.subtype) == (RATE, 1, "PCM_16")

            def grab(a, b):
                assert 0 <= a < b <= len(sound)
                sound.seek(a)
                x = sound.read(b - a, dtype="int16").astype("float64")
                assert len(x) == b - a and np.max(np.abs(x)) < 32767
                return x

            for line in (2, 6):
                assert sheet.cell_value(line - 1, 1) == 0
                ticks = sheet.row_values(line - 1, 4, 7)
                origin = round(ticks[0] * RATE)
                back = grab(origin - 10800, origin - 1260).reshape(53, 180)
                power = np.median(back.var(axis=1))
                assert power > 0
                for n, t in enumerate(ticks, 1):
                    slot = (k, line, n)
                    m = round(t * RATE)
                    marks[slot] = F(m, RATE)
                    exact[slot] = F(str(t))
                    assert abs(exact[slot] - marks[slot]) <= F(1, 2 * RATE) + F(1, 10**11)
                    x = grab(m - 180, m + 180)
                    level = 10 * math.log10(np.var(x[90:270]) / power)
                    assert level >= 6
                    support.append(level)
                    for w in RADII:
                        y = x[180 - w : 180 + w]
                        j = int(np.argmax(abs(y - y.mean())))
                        peaks[w][slot] = F(m + j - w, RATE)
    assert len(exact) == len(marks) == 12
    print("Twelve windows. Minimum primary level over local background, dB", round(min(support), 6))
    return exact, marks, peaks


def durations(t, n):
    x, y = [t[k, 6, n] - t[k, 2, n] for k in (0, 1)]
    assert min(x, y) > 0
    return x, y


def bound(x, y, ppm=20, ms=F(1, 2), padding=0):
    """Test sharp extrema over all independent choices within the supplied windows."""
    r = F(ppm, 1000000)
    e = ms * MS
    # A and B here mean the S04 receiver files, not a March emitter.
    hi = lambda v: (v + padding + 2 * e) / (1 - r)
    lo = lambda v: (v - padding - 2 * e) / (1 + r)
    assert lo(min(x, y)) > 0
    d1 = hi(x) - lo(y)
    d2 = hi(y) - lo(x)
    d = max(d1, d2)
    assert d == (abs(x - y) + r * (x + y) + 4 * e + 2 * padding) / (1 - r * r)
    # Forward means first receiver nearer at the first event.
    needed = 20 * G
    if padding == 0:
        can = interval.possible(x, y, 10, ppm, ms)
        assert ("B then C" in can) == (d1 >= needed)
        assert ("C then B" in can) == (d2 >= needed)
    ecrit = (needed * (1 - r * r) - abs(x - y) - r * (x + y) - 2 * padding) / 4
    return {
        "max_R_minus_S_ms": round(float(d1 / MS), 8),
        "max_S_minus_R_ms": round(float(d2 / MS), 8),
        "R_first": int(d1 >= needed),
        "S_first": int(d2 >= needed),
        # Sufficient floor for exclusion must be strictly greater than this.
        "floor_boundary_m": round(float(d / (2 * G)), 8),
        "ratio_ceiling": round(float(1555 * (F(1, 1445) + d / 20)), 8),
        "e_critical_ms": round(float(ecrit / MS), 8),
        "slack_ms": round(float((needed - d) / MS), 8),
    }


def main(folder, out):
    exact, marks, peaks = read(folder)
    first = []
    grid = []
    robust = []
    for n in (3, 1, 2):
        for kind, values in [("worksheet", exact), ("rounded", marks)] + [
            (str(w), peaks[w]) for w in RADII
        ]:
            x, y = durations(values, n)
            info = {
                "mark": n,
                "source": kind,
                "elapsed_R_s": round(float(x), 10),
                "elapsed_S_s": round(float(y), 10),
                "R_minus_S_ms": round(float((x - y) / MS), 8),
            }
            if kind.isnumeric():
                w = int(kind)
                # Record the signed change of the four marks from their local annotations.
                dx = [
                    int((values[k, i, n] - marks[k, i, n]) * RATE) for k in (0, 1) for i in (2, 6)
                ]
                info.update(
                    dR1=dx[0],
                    dR2=dx[1],
                    dS1=dx[2],
                    dS2=dx[3],
                    boundary=sum(u in (-w, w - 1) for u in dx),
                )
            else:
                info.update(dR1="", dR2="", dS1="", dS2="", boundary="")
            first.append({**info, **bound(x, y)})
            if n == 3:
                print(
                    kind,
                    "R-S (ms), slack (ms), floor (m), max ratio, critical marking (ms)",
                    *(
                        first[-1][k]
                        for k in [
                            "R_minus_S_ms",
                            "slack_ms",
                            "floor_boundary_m",
                            "ratio_ceiling",
                            "e_critical_ms",
                        ]
                    ),
                )
            for ppm in PPM:
                for ms in ERRORS:
                    grid.append(
                        dict(
                            mark=n, source=kind, ppm=ppm, error_ms=float(ms), **bound(x, y, ppm, ms)
                        )
                    )
        x, y = durations(marks, n)
        for w in RADII:
            padding = F(2 * w - 1, RATE)
            for ms in (F(0), F(1, 2)):
                row = dict(
                    mark=n,
                    radius_samples=w,
                    extra_ms=float(ms),
                    **bound(x, y, ms=ms, padding=padding),
                )
                robust.append(row)
                # Every extreme of an interval comes from an attainable pair of ends.
                a = bound(x + padding, y - padding, ms=ms)
                b = bound(x - padding, y + padding, ms=ms)
                assert a["max_R_minus_S_ms"] == row["max_R_minus_S_ms"]
                assert b["max_S_minus_R_ms"] == row["max_S_minus_R_ms"]
                if n == 3:
                    print(
                        "any samples, radius and extra error ms",
                        w / 60,
                        float(ms),
                        "slack_ms",
                        row["slack_ms"],
                    )
    table(out, "may-distance.tsv", first)
    table(out, "may-distance-grid.tsv", grid)
    table(out, "may-distance-window.tsv", robust)
    print("Selected pair only, continuity and physical component unverified.")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
