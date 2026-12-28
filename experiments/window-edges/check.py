"""Paired detector windows on the T-1543 Cabrera clips."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby, product
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d

FS = 96000
SIZE = 2*FS
J = np.arange(-48, 49)
PULSE = np.cos(2*np.pi*22000*J/FS)*np.exp(-0.5*(J/8)**2)
SOS = signal.butter(4, [15000, 35000], fs=FS, btype="bandpass", output="sos")
TIMES = np.arange(SIZE)
MEDIANS = np.arange(24000, SIZE, 48000)
STRENGTHS = (80, 12, 0)
GROUPS = ("middle", "cut", "delete", "intact")
PINS = {
    "id_cabrera_data.py": "1f94469ad7db4b4ec65005fde0494688dd7016e951d1a34aedd6db71a72fbf21",
    "id-cabrera-clips.csv": "b113dcd25d90c46bb0031ccff64c0b6f95b911e6268a9e28b036121864da5507",
}


def inputs(folder):
    for name, digest in PINS.items():
        data = (Path("experiments")/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(data).hexdigest() != digest:
            raise ValueError("Unexpected T-1543 input " + name)
    source = runpy.run_path("experiments/id_cabrera_data.py")
    for row in source["select"](folder):
        x, fs = source["read"](folder, row)
        assert fs == 240000
        yield row, signal.resample_poly(x, 2, 5)


def power(x):
    return uniform_filter1d(signal.sosfiltfilt(SOS, x)**2, size=24)


def levels(p):
    z = np.median(p.reshape(4, 48000), axis=1)
    if not np.all(z > 0):
        raise ValueError("Nonpositive background median")
    return z


def peaks(x):
    p = power(x)
    y = p/np.interp(TIMES, MEDIANS, levels(p))
    idx = signal.find_peaks(y, height=20, distance=960)[0]
    cycle = idx % FS
    return idx[(idx >= 4800) & (SIZE-idx >= 4800) & (np.minimum(cycle, FS-cycle) >= 288)]


def hits(positions, detected):
    a = detected.searchsorted(positions-24)
    b = detected.searchsorted(positions+25)
    mask = b > a
    assert np.array_equal(mask, (abs(positions[:, None]-detected) <= 24).any(axis=1))
    return mask


def outcome(mask):
    longest = run = 0
    for bit in mask:
        run = run+1 if bit else 0
        longest = max(longest, run)
    assert longest == max([sum(g) for bit, g in groupby(mask) if bit] or [0])
    return "unusable" if longest < 2 else "short" if longest < 6 else "long"


def windows(t):
    yield "middle", t[0]-45600, slice(None)
    yield "cut", t[2]-5760, slice(2, 8)
    yield "cut", t[5]-186240, slice(0, 6)
    yield "intact", t[0]-5760, slice(None)
    yield "intact", t[7]-186240, slice(None)


def trials(wave, unit):
    for centisec in (214, 232, 250, 268, 286):
        t = centisec*960 + (2*np.arange(8)-7)*7200
        mid = centisec*960-FS
        base = np.median(levels(power(wave[mid:mid+SIZE])))
        for q in STRENGTHS:
            x = wave.copy()
            x[t[:, None]+J] += np.sqrt(q*base/unit)*PULSE
            for kind, start, kept in windows(t):
                assert 0 <= start <= len(x)-SIZE
                assert np.array_equal(t[(t >= start) & (t < start+SIZE)], t[kept])
                mask = hits(t[kept]-start, peaks(x[start:start+SIZE]))
                if kind == "middle":
                    middle = mask
                yield centisec, q, kind, mask
                if kind == "cut":
                    yield centisec, q, "delete", middle[kept]


def controls():
    t = np.arange(8)*14400
    for _, start, kept in windows(t):
        u = t[kept]-start
        assert min(u) >= 4800 and max(u) <= SIZE-4800
        assert outcome(hits(u, u)) == "long"
        assert hits(u, u-24).all() and hits(u, u+24).all()
        assert not hits(u, u+25).any()
    for n in (6, 8):
        for bits in product((False, True), repeat=n):
            outcome(bits)


def calculate(folder):
    controls()
    probe = np.zeros(4096)
    probe[2048+J] = PULSE
    unit = power(probe).max()
    counts = defaultdict(Counter)
    files = Counter()
    for row, wave in inputs(folder):
        day = row["day"]
        files[day] += 1
        for _, q, kind, mask in trials(wave, unit):
            c = counts[q, day, kind]
            c["n"] += 1
            c[outcome(mask)] += 1
            c["hits"] += int(mask.sum())
            c["positions"] += len(mask)
    return files, counts


def rate(c, k):
    return F(c[k], c["n"])


def mean(values):
    return sum(values)/len(values)


def percent(x):
    return f"{100*float(x):.4f}"


def report(files, counts):
    print("dates", dict(sorted(files.items())))
    print("Each line gives day, arm, trials, unusable, short, long, matched positions, total positions")
    print("Contrasts in percentage points give cut-middle, delete-middle, cut-delete, intact-middle")
    for q in STRENGTHS:
        print("\nq", q)
        shifts = {}
        daily = defaultdict(list)
        for date in sorted(files):
            s = []
            for key in GROUPS:
                c = counts[q, date, key]
                assert c["n"] == sum(c[k] for k in ("unusable", "short", "long"))
                assert c["n"] == files[date]*(5 if key == "middle" else 10)
                print(date, key, *(c[k] for k in ("n","unusable","short","long","hits","positions")))
                s.append(rate(c, "short"))
                daily[key].append([rate(c, k) for k in ("unusable", "short", "long")])
            m, edge, deletion, intact = s
            shifts[date] = (edge-m, deletion-m, edge-deletion, intact-m)
            print(date, "shifts", *map(percent, shifts[date]))
        for key in GROUPS:
            print("equal dates %", key, *(percent(mean(a)) for a in zip(*daily[key])))
        contrasts = [mean(a) for a in zip(*shifts.values())]
        print("equal dates shifts", *map(percent, contrasts))
        if q == 80:
            gains = [contrasts[0]]
            for date in sorted(files):
                gain = mean([x[0] for d, x in shifts.items() if d != date])
                gains.append(gain)
                print("omit", date, percent(gain))
            print("primary higher after each omission", min(gains) > 0)


if __name__ == "__main__":
    report(*calculate(Path(sys.argv[1])))
