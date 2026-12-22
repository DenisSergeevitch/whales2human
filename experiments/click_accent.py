"""May conditional centroid slopes, with dates kept separate."""
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd

HERE = Path(__file__).resolve().parent
CLIPS = {"140a": [2, 3, 15, 16], "140b": [11, 12, 13, 14, 25],
         "143a": [1, 2, 3, 4, 5, 7, 9]}


def inputs(root, extra=False):
    pins = {}
    for manifest in ("inputs.sha256", "may-audio.sha256"):
        for line in (HERE / manifest).read_text().splitlines():
            if "  S04/" in line:
                digest, key = line.split()
                pins[key] = digest

    def checked(key):
        path = root / key
        with path.open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != pins[key]:
                raise ValueError(key)
        return path

    for tag, numbers in CLIPS.items():
        if extra and tag != "143a":
            continue
        for number in sorted(numbers + ([6] if extra else [])):
            key = f"S04/sw{tag}_Coda_{number}"
            x, rate = sf.read(checked(key + ".flac"))
            if rate != 60000 or x.ndim != 1:
                raise ValueError(key)
            sheet = xlrd.open_workbook(str(checked(key + ".xls"))).sheet_by_index(0)
            rows = []
            marks = Counter()
            for i in range(1, sheet.nrows):
                r = sheet.row_values(i)
                t = np.array([round(v*rate) for v in r[4:] if v != ""])
                marks.update(t)
                if len(t) == r[0] and np.all(np.diff(t) > 0) and r[1] in (0, 1):
                    rows.append((i+1, int(r[1]), t))
            yield tag[:3], Path(key).stem, x, marks, rows, sheet.nrows-1


def measure(x, marks, t, width, ratio):
    if t < 900 or t+240 >= len(x):
        return "edge"
    if sum(n for s, n in marks.items() if abs(s-t) <= 1200) > 1:
        return "crowded"
    if np.max(abs(x[t-240:t+241])) >= .999:
        return "clipped"
    k = t-60 + np.argmax(abs(x[t-60:t+61]))
    peak = abs(x[k])
    noise = np.sqrt(np.mean(x[t-900:t-300]**2))
    if noise == 0 or peak < ratio*noise:
        return "weak"
    n = round(width*60)
    p = abs(np.fft.rfft(x[k-n//2:k+n//2]*np.hanning(n)))**2
    freq = np.fft.rfftfreq(n, 1/60)
    band = (freq >= 1) & (freq <= 20)
    return np.average(freq[band], weights=p[band]), np.log(peak), np.log(noise)


def collect(root, extra):
    seen = defaultdict(list)
    data = defaultdict(lambda: defaultdict(list))
    counts = defaultdict(Counter)
    for day, clip, x, marks, rows, total in inputs(root, extra):
        for row, _, t in rows:
            gaps = np.diff(t)
            for tag, d in seen[day]:
                if tag != clip[:6] and len(d) == len(gaps) and max(abs(d-gaps)) < 120:
                    raise ValueError(f"Possible duplicate in {clip} row {row}")
            seen[day].append((clip[:6], gaps))
        for width, ratio in [(3, 8), (1.5, 8), (5, 8), (3, 12)]:
            key = day, width, ratio
            count = counts[key]
            count.update(rows=total, invalid=total-len(rows))
            for row, role, t in rows:
                count.update(marks=len(t), interior=max(0, len(t)-2))
                gaps = np.diff(t)/60
                count["short_next"] += int(np.sum(gaps[1:] <= 20))
                clicks = [measure(x, marks, s, width, ratio) for s in t[:-1]]
                for j in range(1, len(clicks)):
                    a, b = clicks[j-1:j+1]
                    if isinstance(a, str) or isinstance(b, str):
                        count[a if isinstance(a, str) else b] += 1
                        continue
                    cell = clip, role, j+1
                    values = [gaps[j], b[0], gaps[j-1], gaps[:j].mean(), *a, *b[1:]]
                    data[key][cell].append((t[j], row, values))
    return counts, data


def fit(groups, check=False):
    arrays = []
    ids = []
    for cell, rows in groups.items():
        ordered = sorted(rows)
        ids.extend((cell, row) for _, row, _ in ordered)
        z = np.array([v for _, _, v in ordered])
        arrays.append(np.column_stack((z, np.roll(z[:, 1], 1))))
    centered = np.vstack([v-v.mean(axis=0) for v in arrays])
    y, cue, *controls, broken = centered.T
    base = np.column_stack(controls)

    def residual(v):
        return v-base @ np.linalg.lstsq(base, v, rcond=None)[0]

    err = residual(y)
    slopes = []
    for feature in (cue, broken):
        delta = residual(feature)
        slope = (delta @ err)/(delta @ delta)
        if check:
            # Independent full regression with explicit cell indicators.
            raw = np.vstack(arrays)
            labels = np.repeat(np.arange(len(arrays)), list(map(len, arrays)))
            design = np.column_stack((np.eye(len(arrays))[labels], raw[:, 2:-1],
                                      raw[:, 1 if feature is cue else -1]))
            coef, _, rank, _ = np.linalg.lstsq(design, raw[:, 0], rcond=None)
            assert rank == design.shape[1]
            np.testing.assert_allclose(coef[-1], slope, atol=1e-8)
            if feature is cue:
                print("contrary", np.sum(delta*err < 0))
                for i in np.argsort(delta*err)[:2]:
                    print(ids[i], "gap, centroid", raw[i, :2], "residuals", err[i], delta[i])
        slopes.append(slope)
    return np.array(slopes)


def main(root, extra=False):
    counts, data = collect(root, extra)
    for key, count in counts.items():
        groups = {c: rows for c, rows in data[key].items() if len(rows) >= 3}
        clips = Counter()
        calls = set()
        for cell, rows in groups.items():
            clips[cell[0]] += len(rows)
            calls.update((cell[0], row) for _, row, _ in rows)
        print(key, count, "sparse", sum(len(r) for r in data[key].values() if len(r)<3))
        print(len(groups), "cells", len(calls), "codas", sum(clips.values()), "clicks", clips)
        if len(clips) < 3 or sum(clips.values()) < 30:
            print("insufficient")
            continue
        print("observed, rotated", fit(groups, True))
        for clip in clips:
            print("omit", clip, fit({c: v for c, v in groups.items() if c[0] != clip}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
    print("Supplement with 143a clip 6")
    main(Path(sys.argv[1]), True)
