"""Are the times in the file names UTC? Four checks that use no pace. See plan.md.

  python3 -I clock.py REPORT.pdf SOUND TABLES

REPORT is ESRF Report 215. SOUND holds three recordings of the archive (inputs.sha256), TABLES the click tables.
Needs numpy, scipy, soundfile, pypdf, pillow.
"""
import datetime
import gzip
import json
import pathlib
import re
import sys

import numpy as np
import soundfile
from pypdf import PdfReader
from scipy.signal import butter, sosfiltfilt

ZERO = datetime.datetime(2015, 8, 1)
FIRST = [(2015, m) for m in range(9, 13)] + [(2016, m) for m in range(1, 13)] + [(2017, m) for m in range(1, 8)]
DAYS = [(datetime.datetime(y, m, 1) - ZERO).days for y, m in FIRST]
MONTHS = np.array([163, 222, 282, 340, 401, 460, 518, 578, 637, 697, 755, 816.5, 873, 928, 984, 1039, 1095, 1152, 1203, 1260, 1314, 1371, 1425])
SPERM = {"stn13": (126.5, 170), "stn14": (185.5, 229), "stn15": (304, 347), "stn16": (659.5, 703), "stn17": (481.5, 525), "stn19": (363.5, 406)}  # 24 h and 0 h, pixels of figure 70
DOLPHIN = {"stn14": (186.5, 230, -53.46), "stn19": (423.5, 466, -47.95), "stn20": (304.5, 348, -50.0)}  # the same in figure 61, and longitude

# pulses read from the figures by eye: pixels, then two marks of the time axis in pixels and in seconds after the time in the file name
PULSES = [
    ("figure 44, station 16, 3 November 2015", "AMAR384.9.20151103T124345Z.flac", (25000, 50000), (347, 46.8, 1485, 61.8),
     [485, 532, 626, 671, 719, 770, 819, 868, 915, 957, 999, 1047, 1094, 1139, 1204, 1258]),
    ("figure 40, station 19, 22 December 2015", "AMAR385.9.20151222T151619Z.flac", (20000, 60000), (348, 3.4, 1481, 18.4),
     [361, 388, 417, 444, 472, 501, 531, 562, 601, 634, 674, 712, 749, 786, 829, 868, 909, 951, 993, 1038, 1081]),
    ("figure 37, station 15, 17 July 2016", "AMAR506.1.20160717T091911Z.flac", (20, 400), (361, 275.0, 1479, 305.0),
     [370, 401, 421, 435, 450, 466, 485, 504, 525, 547, 571, 596, 622, 649, 677, 707, 736, 768]),
]


def pulses(folder):
    print("1. Pulses drawn in the report, whose axis says UTC, looked for in the recording of the same time")
    for name, file, band, (x0, t0, x1, t1), x in PULSES:
        s, rate = soundfile.read(pathlib.Path(folder) / file)
        s = np.abs(sosfiltfilt(butter(4, band, "band", fs=rate, output="sos"), s if s.ndim == 1 else s[:, 0]))
        n = rate // 1000
        e = 20 * np.log10(s[:len(s) // n * n].reshape(-1, n).max(1))
        wide = 4 if rate > 1e5 else 20  # ms either way, as well as the figure can be read
        e = np.array([e[max(0, i - wide):i + wide + 1].max() for i in range(len(e))]) - np.median(e)
        want = np.round(1000 * (t0 + (np.array(x) - x0) * (t1 - t0) / (x1 - x0))).astype(int)
        lag = np.arange(-want.min(), len(e) - want.max())
        fit = np.array([e[want + v].mean() for v in lag])
        near = np.abs(lag) < 1500
        k = np.flatnonzero(near)[np.argmax(fit[near])]
        print(f"  {name}: {len(x)} pulses, {fit[k]:.1f} dB at {lag[k] / 1000:+.2f} s from the time in the name, best more than 1.5 s away {fit[~near].max():.1f}, usual {np.median(fit):.1f}")


def picture(reader, page, width):
    im = next(m.image for m in reader.pages[page - 1].images if m.image.size[0] == width)
    return 255 - np.asarray(im.convert("RGB")).astype(float).mean(2)


def centred(v, day):
    n = np.bincount(day)
    return v - (np.bincount(day, v) / n)[day]


def plots(reader, folder):
    print("2. Hours with sperm whales in figure 70 against the hours in the file names. Shift of the figure, and correlation within days")
    ink, seen = picture(reader, 78, 1483), {}
    for path in sorted(pathlib.Path(folder).glob("*/*part-*.jsonl.gz")):
        for line in gzip.open(path, "rt"):
            r = json.loads(line)
            if "short" not in r:
                t = datetime.datetime.strptime(re.search(r"\d{8}T\d{6}", r["file"])[0], "%Y%m%dT%H%M%S") - ZERO
                seen.setdefault((r["station"], t.days > 350), []).append((int(t.total_seconds() // 3600), sum(map(bool, r["pieces"])) >= 3))
    lags, total = np.arange(-7, 3.01, 0.5), []
    for (station, second), v in sorted(seen.items(), key=lambda k: k[0]):
        top, bottom = SPERM[station]
        h, w = np.array(v).T
        u, at = np.unique(h, return_inverse=True)
        share, row = np.bincount(at, w) / np.bincount(at), []
        for lag in lags:
            day, hour = np.divmod(u + 0.5 + lag, 24)
            ok = (hour > 1.5) & (hour < 22.5) & (np.abs(hour - 12) > 1.2)  # away from the lines of the grid
            x, y = np.interp(day + 0.5, DAYS, MONTHS), bottom - (bottom - top) * hour / 24
            g = np.unique(day[ok], return_inverse=True)[1]
            row.append(np.corrcoef(centred(ink[np.round(y[ok]).astype(int), np.round(x[ok]).astype(int)], g), centred(share[ok], g))[0, 1])
        total.append(row)
        print(f"  {station} {'2016 to 2017' if second else '2015 to 2016'}: {lags[np.argmax(row)]:+.1f} h ({max(row):.2f}), without a shift {row[list(lags).index(0)]:.2f}")
    mean = np.mean(total, 0)
    print("  mean of all:", " ".join(f"{v:+.1f}h {m:.2f}" for v, m in zip(lags, mean)))


def dolphins(reader):
    print("3. Dolphins, which click by night there: 12 hours from the middle of their clicks in figure 61, October to December")
    ink = picture(reader, 71, 1484)
    for station, (top, bottom, east) in DOLPHIN.items():
        for year in (2015, 2016):
            i = FIRST.index((year, 10))
            x = np.arange(int(MONTHS[i]), int(MONTHS[i + 3]))
            box = ink[:, x[np.min(np.abs(x[:, None] - MONTHS), axis=1) > 2]]
            hour = np.array([v for v in np.arange(1, 23.01, 0.5) if abs(v - 12) > 1])
            dark = np.array([(box[int(round(bottom - (bottom - top) * v / 24))] > 45).mean() for v in hour])
            night = np.angle((dark * np.exp(2j * np.pi * hour / 24)).sum()) * 12 / np.pi
            print(f"  {station} {year}: {(night + 12) % 24:.1f} h on the axis of the figure ({100 * dark[(hour < 6) | (hour > 18)].mean():.0f}% of days by night, {100 * dark[(hour > 9) & (hour < 15)].mean():.0f}% around noon). Noon by the sun: {12 - east / 15 - 0.2:.1f} h UTC")


def shots(folder):
    print("4. The same shots heard at two stations: changes of their number within an hour, one deployment moved against the other")
    seen = {}
    for path in sorted(pathlib.Path(folder).glob("*/*part-*.jsonl.gz")):
        for line in gzip.open(path, "rt"):
            r = json.loads(line)
            if "short" not in r:
                m = re.search(r"AMAR(\d+)\.1\.(\d{8}T\d{6})", r["file"])
                t = (datetime.datetime.strptime(m[2], "%Y%m%dT%H%M%S") - ZERO).total_seconds()
                seen.setdefault((r["station"], m[1]), {})[round(t / 1200)] = np.log1p(len(r["shots"]))
    size = max(max(v) for v in seen.values()) + 1
    change = {}
    for k, v in seen.items():
        x = np.full(size, np.nan)
        x[list(v)] = list(v.values())
        change[k] = x[3:] - x[:-3]
    names = sorted(change)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            x, y = change[a], change[b]
            if np.sum(np.isfinite(x) & np.isfinite(y)) < 3000:
                continue
            fit = []
            for lag in range(-24, 25):
                u, v = x[max(0, lag):size - 3 + min(0, lag)], y[max(0, -lag):size - 3 - max(0, lag)]
                ok = np.isfinite(u) & np.isfinite(v)
                fit.append(np.corrcoef(u[ok], v[ok])[0, 1])
            k = int(np.argmax(fit)) - 24
            far = max(f for lag, f in zip(range(-24, 25), fit) if abs(lag - k) > 6)
            print(f"  {' '.join(a)} and {' '.join(b)}: best at {k / 3:+.1f} h ({max(fit):.2f}), at 0 h {fit[24]:.2f}, best more than 2 h away {far:.2f}")


if __name__ == "__main__":
    report, sound, tables = sys.argv[1:]
    pulses(sound)
    reader = PdfReader(report)
    plots(reader, tables)
    dolphins(reader)
    shots(tables)
