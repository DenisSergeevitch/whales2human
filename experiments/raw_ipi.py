"""Recover the worksheet IPI from four S04 windows, without using its value."""
import argparse
import hashlib
import math
import subprocess
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent


class Estimate(NamedTuple):
    sheet: str
    line: int
    role: str
    target: float  # samples, not rounded
    lag: int
    odd: int
    even: int
    clipped: bool
    gaps: tuple


def inputs(root):
    files = {}
    for name in ("inputs.sha256", "may-audio.sha256"):
        for line in (HERE / name).read_text().splitlines():
            pin, relative = line.split()
            if not relative.startswith("S04/"):
                continue
            path = root / relative
            if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
                raise ValueError(f"Wrong version of {path.name}")
            files[path.stem, path.suffix] = path
    stems = sorted({stem for stem, suffix in files})
    if len(stems) != 27 or len(files) != 54:
        raise ValueError("Expected 27 original pairs")
    for stem in stems:
        yield files[stem, ".xls"], files[stem, ".flac"]


def estimate(windows):
    curves = []
    for segment in windows:
        x = segment - np.mean(segment)
        c = np.correlate(x, x, "full")[len(x)-1:]
        if not c[0]:
            return None
        curves.append(abs(c[120:301]) / c[0])
    odd = curves[0] + curves[2]
    even = curves[1] + curves[3]
    return tuple(120 + int(np.argmax(v)) for v in (odd + even, odd, even))


def calibration():
    for lag in range(120, 301):
        x = np.zeros(600)
        x[120:122] = [1, -1]
        x[120+lag:122+lag] = [-.6, .6]
        if estimate([x, -x, x / 2, 2 * x]) != (lag, lag, lag):
            raise ValueError("Synthetic lag check failed")
    print("synthetic 181/181")


def rows(sheet, audio, counts):
    # Pinned native 60 kHz mono. Keep signed PCM until window selection.
    cmd = ["ffmpeg", "-v", "error", "-i", str(audio), "-f", "s16le", "-"]
    samples = np.frombuffer(subprocess.check_output(cmd), dtype="<i2")
    table = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    data, marks = [], []
    for i in range(1, table.nrows):
        r = table.row_values(i)
        times = [round(float(v)*60000) for v in r[4:] if v != ""]
        marks.extend(times)
        data.append((i+1, str(r[1]), r[3], times))
    marks = np.sort(marks)
    out = []
    for i, role, target, full in data:
        times = full[:4]
        counts["rows"] += 1
        if not isinstance(target, (int, float)) or not math.isfinite(target) or target <= 0:
            counts["no IPI"] += 1
            continue
        if not role:
            counts["no role"] += 1
            continue
        if len(times) < 4 or any(a >= b for a, b in zip(times, times[1:])):
            counts["no four marks"] += 1
            continue
        if times[0] < 120 or times[-1] + 480 > len(samples):
            counts["edge"] += 1
            continue
        if any(np.count_nonzero(abs(marks-t) < 600) > 1 for t in times):
            counts["close mark"] += 1
            continue
        windows = [samples[t-120:t+480].astype(float) for t in times]
        result = estimate(windows)
        if result is None:
            counts["flat"] += 1
            continue
        clip = any(max(abs(x)) >= 32768 * .999 for x in windows)
        counts["clipped"] += clip
        counts["eligible"] += 1
        gaps = tuple(b-a for a, b in zip(full, full[1:]))
        out.append(Estimate(sheet.stem, i, role, target * 60, *result, clip, gaps))
    return out


def compare(items):
    groups = defaultdict(list)
    for r in items:
        groups[r.sheet, r.role].append(r)
    for r in items:
        others = [s for s in groups[r.sheet, r.role] if s.line != r.line]
        if not others:
            continue
        err = abs(r.lag - r.target)
        wrong = mean(abs(s.lag - r.target) for s in others)
        repeat = abs(r.odd - r.even) <= 6
        swapped = mean(abs(r.odd - s.even) <= 6 for s in others)
        yield r, (int(err <= 6 + 1e-9), err/60, wrong/60, abs(192 - r.target)/60,
                  int(repeat), swapped)


def summary(pairs):
    return [mean(col) for col in zip(*(v for r, v in pairs))]


def fmt(values):
    return " ".join(f"{x:.6f}" for x in values)


def report(day, items, clean, details):
    pool = [r for r in items if not (clean and r.clipped)]
    tests = list(compare(pool))
    files = sorted({r.sheet for r, v in tests})
    print(day, "unclipped" if clean else "all", "matched", len(tests), "unmatched",
          len(pool)-len(tests), "files", len(files))
    if not tests:
        return
    stats = summary(tests)
    print("totals hit/repeat", sum(v[0] for r, v in tests), sum(v[4] for r, v in tests))
    print("day", fmt(stats))
    wrong_hits, fixed_hits = [], []
    for r, _ in tests:
        peers = [s for s, _ in tests if s.sheet == r.sheet and s.role == r.role and s != r]
        wrong_hits.append(mean(abs(s.lag - r.target) <= 6 + 1e-9 for s in peers))
        fixed_hits.append(abs(192 - r.target) <= 6 + 1e-9)
    print("other/fixed hit fractions", fmt((mean(wrong_hits), mean(fixed_hits))))
    for name in files:
        same = [(r, v) for r, v in tests if r.sheet == name]
        print("file", name, len(same), sum(v[0] for r, v in same), fmt(summary(same)))
    if len(files) > 1:
        omit = [summary([(r, v) for r, v in tests if r.sheet != name]) for name in files]
        print("omit low", fmt(map(min, zip(*omit))))
        print("omit high", fmt(map(max, zip(*omit))))
    if not clean:
        # Descriptive checks added after the main comparison.
        for role in sorted({r.role for r, v in tests}):
            sub = [(r, v) for r, v in tests if r.role == role]
            print("role", role, len(sub), sum(v[0] for r, v in sub), fmt(summary(sub)))
        print("target outside search", sum(not 120 <= r.target <= 300 for r, v in tests))
        exact = [(r, v) for r, v in tests if r.odd == r.even == r.lag]
        missed = [r for r, v in exact if not v[0]]
        print("all three lags identical", len(exact), "yet missed worksheet", len(missed))
        flags = set()
        for a, b in combinations(pool, 2):
            if a.sheet[:6] == b.sheet[:6] or len(a.gaps) != len(b.gaps):
                continue
            if all(abs(x-y) <= 120 for x, y in zip(a.gaps, b.gaps)):
                print("possible copies", a.sheet, a.line, b.sheet, b.line)
                flags.update([a, b])
        if flags:
            sub = list(compare([r for r in pool if r not in flags]))
            print("without flagged", len(sub), sum(v[0] for r, v in sub), fmt(summary(sub)))
        if missed:
            r = max(missed, key=lambda r: abs(r.target - r.lag))
            print("largest such miss", r.sheet, r.line, "lag/worksheet ms",
                  f"{r.lag/60:.6f}", f"{r.target/60:.6f}", "clipped", r.clipped)
    if details:
        for r, values in tests:
            print("row", r.sheet, r.line, r.lag, r.odd, r.even, int(r.clipped), fmt(values))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    calibration()
    counts, results = defaultdict(Counter), defaultdict(list)
    for sheet, audio in inputs(args.folder):
        day = "2018-05-20" if sheet.name.startswith("sw140") else "2018-05-23"
        results[day].extend(rows(sheet, audio, counts[day]))
    print("columns: hit fraction, MAE ms own/wrong/constant, odd-even fraction own/wrong")
    for day, items in sorted(results.items()):
        print(day, dict(counts[day]))
        for clean in (False, True):
            report(day, items, clean, args.rows)


if __name__ == "__main__":
    main()
