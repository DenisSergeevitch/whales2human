"""Can undeleted later samples explain an apparent early crossing by themselves?"""
from hashlib import sha256
from pathlib import Path
from statistics import median
import subprocess
import sys

import numpy as np
from scipy.signal import butter, filtfilt, hilbert, sosfiltfilt
import xlrd

MANIFEST = Path(__file__).resolve().parents[1] / "sensor-shape.sha256"
SHEETS = {"a": ("sw140a_Coda_15", 10143647, [3, 4, 5]),
          "b": ("sw140b_Coda_19", 13445304, [3, 5, 4])}
SOS = butter(4, [2000, 24000], btype="bandpass", fs=60000, output="sos")
NUM, DEN = butter(4, [2000, 24000], btype="bandpass", fs=60000)


def inputs(folder):
    pins = {k: d for d, k in map(str.split, MANIFEST.read_text().splitlines())}
    for stem, _, _ in SHEETS.values():
        for ext in [".flac", ".xls"]:
            path = folder / (stem + ext)
            assert sha256(path.read_bytes()).hexdigest() == pins[path.name], path
    data = {}
    for tag, (stem, length, rows) in SHEETS.items():
        output = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i",
                                          str(folder / (stem+".flac")), "-f", "s16le", "-"])
        raw = np.frombuffer(output, "<i2")
        assert len(raw) == length
        sheet = xlrd.open_workbook(str(folder / (stem+".xls"))).sheet_by_index(0)
        marks = {(r+1, c+1): round(float(v)*60000) for r in range(1, sheet.nrows)
                 for c, v in enumerate(sheet.row_values(r)[4:]) if v != ""}
        if "--whole" in sys.argv:
            whole_check(tag, raw, marks, rows)
        for seq, row in enumerate(rows):
            subset = sorted(k for k in marks if k[0] == row)
            assert subset
            for pos, cell in enumerate(subset):
                m = marks[cell]
                assert 6000 <= m <= len(raw)-6000
                others = [j-m+6000 for k, j in marks.items() if k != cell]
                data[tag, seq, pos] = raw[m-6000:m+6000].astype(float), others
    assert {(s, i) for t, s, i in data if t == "a"} == {(s, i) for t, s, i in data if t == "b"}
    return data


def signal(x):
    z = hilbert(sosfiltfilt(SOS, x))
    return z, np.convolve(abs(z), np.ones(12)/12, mode="same")


def second(x):
    # Alternative path: polynomial coefficients, explicit analytic Fourier
    # weights, rolling sums by prefix differences. Only interior points needed.
    y = filtfilt(NUM, DEN, x)
    f = np.fft.fft(y)
    f[1:len(y)//2] *= 2
    f[len(y)//2+1:] = 0
    samples = np.abs(np.fft.ifft(f))
    prefix = np.cumsum(np.r_[0, np.zeros(6), samples, np.zeros(5)])
    return (prefix[12:] - prefix[:-12])/12


def hits(f, e, l, threshold):
    full = f >= threshold
    early = e >= threshold
    late = l >= threshold
    robust = np.any(full & early & (f-l >= threshold)) and not np.any(late)
    return tuple(map(int, (full.any(), early.any(), late.any(), robust)))


def check(x, others, delta):
    z, full = signal(x)
    p = 5880 + int(full[5880:6121].argmax())
    threshold = max(.05*full[p], 6*np.median(full))
    if threshold <= 0:
        raise ValueError("Flat reference, unresolved")
    rail = abs(x[p-300:p+301]).max() >= 32760
    rival = any(abs(t-p) <= 600 for t in others)
    split = p-delta
    left = np.where(np.arange(len(x)) < split, x, 0.)
    zl, early = signal(left)
    zr, late = signal(x-left)
    np.testing.assert_allclose(zl+zr, z, rtol=1e-9, atol=1e-7)

    f = second(x)
    q = max(range(5880, 6121), key=f.__getitem__)
    assert p == q
    t = max(f[q]/20, 6*median(f))
    e = second(np.r_[x[:q-delta], np.zeros(len(x)-q+delta)])
    l = second(np.r_[np.zeros(q-delta), x[q-delta:]])
    results = []
    for shift in (0, 600):
        sl = slice(p-shift-210, p-shift-134)
        result = hits(full[sl], early[sl], late[sl], threshold)
        indices = range(q-shift-210, q-shift-134)
        checks = [max(arr[i] for i in indices) >= t for arr in (f, e, l)]
        checks.append(not checks[2] and any(min(e[i], f[i]-l[i]) >= t for i in indices))
        assert result == tuple(checks)
        results.extend(result)
    return rail, rival, tuple(results), late[p-210:p-134].max()/threshold


def report(results, tag, rows, label, omit=None):
    chosen = []
    misses = []
    for (side, row, click), (_, _, scores, ratio) in results.items():
        if side != tag or row not in rows:
            continue
        if omit is not None and any(results[k, row, click][omit] for k in ("a", "b")):
            continue
        chosen.append((scores, ratio))
        if not scores[3]:
            misses.append(f"{SHEETS[tag][2][row]}.{click+1}")
    counts = [sum(s[i] for s, _ in chosen) for i in range(8)]
    worst = max((r for _, r in chosen), default=0.)
    print(tag, label, len(chosen), *counts, f"{worst:.5f}", ",".join(misses) or "-")


def whole_envelope(raw):
    """Post hoc. File and chunk convention of @egbred's two_tag_labels.py (#749)."""
    filtered = sosfiltfilt(SOS, raw)
    env = np.empty_like(filtered)
    chunk = 2**20
    for start in range(0, len(raw), chunk):
        end = min(start+chunk, len(raw))
        first = max(0, start-3000)
        analytic = hilbert(filtered[first:end+3000])
        env[start:end] = abs(analytic[start-first:end-first])
    return np.convolve(env, np.ones(12)/12, mode="same")


def whole_check(tag, raw, marks, rows):
    from scipy.signal import find_peaks
    x = raw.astype(float)/32768
    full = whole_envelope(x)
    noise = np.array([np.median(full[j:j+60000]) for j in range(0, len(x), 60000)])
    peaks, _ = find_peaks(full, height=np.repeat(noise*8, 60000)[:len(x)], distance=18)
    clusters = {}
    k, last = 0, 1
    while k < len(peaks):
        end = np.searchsorted(peaks, peaks[k]+600, side="right")
        group = peaks[k:end]
        p = group[full[group].argmax()]
        t = max(6*noise[p//60000], .05*full[p])
        lo = max(p-720, last)
        crossing = lo + int(np.argmax(full[lo:p+1] >= t))
        clusters[p] = crossing, t
        k, last = end, group[-1]+1
    cells = [c for c in marks if c[0] in rows]
    targets = [marks[c] for c in cells]
    choices = [[p for p in clusters if abs(p-m) <= 120] for m in targets]
    assert all(choices)
    print(tag, "multiple clusters", [c for c, g in zip(cells, choices) if len(g) > 1])
    seen = [min(group, key=lambda p: (abs(p-m), p)) for group, m in zip(choices, targets) if group]
    late = np.zeros_like(x)
    for p in seen:
        late[p-90:p+720] = x[p-90:p+720]
    assert min(np.diff(sorted(seen))) >= 810
    early_env, late_env = whole_envelope(x-late), whole_envelope(late)
    counts = []
    for p in seen:
        crossing, t = clusters[p]
        s = slice(p-210, p-134)
        counts.append((135 <= p-crossing <= 210, hits(full[s], early_env[s], late_env[s], t)[3],
                       late_env[s].max()/t, p-crossing))
    print(tag, "other cluster crossings (row, click, samples before peak)",
          [(*cell, int(c[3])) for cell, c in zip(cells, counts) if not c[0]])
    print("whole", tag, "peaks, first crossings in window, robust, worst late ratio, "
          "first crossing advance range (samples)", len(counts), sum(c[0] for c in counts),
          sum(c[1] for c in counts), round(max(c[2] for c in counts), 6),
          min(c[3] for c in counts), max(c[3] for c in counts))


def main(folder):
    data = inputs(folder)
    for delta in (90, 60, 120):
        results = {key: check(x, others, delta) for key, (x, others) in data.items()}
        print("split", delta, "samples")
        print("tag subset n full early late robust controlFull controlEarly controlLate "
              "controlRobust maxLate/threshold misses(row.click)")
        for tag, (_, _, order) in SHEETS.items():
            for i, row in enumerate(order):
                report(results, tag, [i], str(row))
            report(results, tag, range(3), "all")
            report(results, tag, range(3), "noRail", 0)
            report(results, tag, range(3), "noRival", 1)
            for i, row in enumerate(order):
                report(results, tag, set(range(3))-{i}, f"omit{row}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled.")
    main(Path(sys.argv[1]))
