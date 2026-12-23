"""Separate recomputation for T-1168. usage: reply_profile_check.py DATA_DIR replay.txt"""

import collections
import itertools
import math
from pathlib import Path
import statistics as st
import sys
import wave
from hashlib import file_digest
import numpy as np
import xlrd
from scipy import signal
from scipy.fft import fft, ifft, rfft, irfft


NUM, DEN = signal.butter(4, [2000 / 48000, 24000 / 48000], btype="band")


def check_pulse(samples, t):
    mid = round(96000 * t)
    w = samples[mid - 1152 : mid + 2304]
    assert len(w) == 3456
    f = signal.filtfilt(NUM, DEN, w)
    peak = 960 + abs(f[960:1537]).argmax()
    piece = f[peak - 48 : peak + 769]
    z = fft(piece)
    z[1:409] *= 2
    z[409:] = 0
    envelope = abs(ifft(z))
    envelope -= st.median(envelope)
    ac = irfft(abs(rfft(envelope, 2048)) ** 2)
    powers = abs(fft(f[peak - 48 : peak + 144] * signal.windows.hann(192))[4:49]) ** 2
    freq = np.arange(4, 49) / 2
    centre = freq @ powers / sum(powers)
    spread = math.sqrt(freq**2 @ powers / sum(powers) - centre**2)
    return ac[:482] / ac[0], 20 * math.log10(abs(f[peak])), centre, spread


def extract(p):
    with wave.open(str(p.with_suffix(".WAV")), "rb") as wav:
        assert wav.getsampwidth() == 2 and wav.getframerate() == 96000
        count = wav.getnframes()
        sound = np.frombuffer(wav.readframes(count), "<i2").reshape(count, -1).mean(axis=1) / 32768
    sheet = xlrd.open_workbook(p).sheet_by_index(0)
    calls = {}
    for row in range(sheet.nrows):
        a = [float(x) for x in sheet.row_values(row) if x != ""]
        if len(a) < 4:
            continue
        ac, db, c, w = zip(*(check_pulse(sound, t) for t in a))
        full = sum(ac)
        candidates = [j for j in signal.find_peaks(full)[0] if 173 <= j <= 480]
        if not candidates:
            continue
        j = max(candidates, key=lambda j: full[j])
        l, r = full[j] - full[j - 1], full[j] - full[j + 1]
        mode = j + 0.5 * (l - r) / (l + r)
        if 5 * sum(abs(173 + x[173:481].argmax() - mode) <= 4.8 for x in ac) < 3 * len(a):
            continue
        d = [round(x - y, 12) for y, x in itertools.pairwise(a)]
        profile = np.array(
            [
                len(a),
                math.log(a[-1] - a[0]),
                math.log(st.median(d)),
                math.log(d[-1]) - math.log(d[0]),
                d.index(max(d)) / (len(d) - 1),
                st.pstdev(map(math.log, d)),
                st.median(db),
                db[-1] - db[0],
                st.median(c),
                st.median(w),
            ]
        )
        calls[row + 1] = (a[0], a[-1], mode / 96, profile)
    return count / 96000, calls


def recalc(calls, duration, tally):
    start = {i: c[0] for i, c in calls.items()}
    end = {i: c[1] for i, c in calls.items()}
    ipi = {i: c[2] for i, c in calls.items()}

    def latest(ids):
        return max(ids, key=lambda i: (end[i], -i), default=None)

    done = set()
    for a in sorted(calls, key=lambda i: (end[i], i)):
        if duration - end[a] < 15.1:
            continue
        h = {i for i in calls if start[a] - 60 <= end[i] <= start[a] - 0.1}
        b = latest(i for i in h if abs(ipi[i] - ipi[a]) >= 0.2)
        if b is None:
            continue
        u = latest(i for i in h if abs(ipi[i] - ipi[a]) <= 0.05)
        v = latest(i for i in h if abs(ipi[i] - ipi[b]) <= 0.05 and end[i] <= start[b] - 0.1)
        if not (u and v):
            continue
        tally["issued"] += 1
        neighbours = sorted(
            (start[i], i) for i in calls if abs(ipi[i] - ipi[b]) <= 0.05 and start[i] > end[b]
        )
        if not neighbours or neighbours[0][0] - end[a] > 15.1:
            tally["missing"] += 1
        elif neighbours[0][0] - end[a] <= 0.1:
            tally["early"] += 1
        elif neighbours[0][1] in done:
            tally["repeat"] += 1
        else:
            y = neighbours[0][1]
            done.add(y)
            ids = (u, a, v, b, y)
            x0, x, b0, now, target = [calls[k][-1] for k in ids]
            actual = target - now
            prev = now - b0
            cue = x - x0
            errors = abs(
                np.stack(
                    [
                        actual - cue / 2,
                        actual,
                        actual - prev / 2,
                        actual + prev / 2,
                        prev - cue / 2,
                        prev,
                    ]
                )
            )
            gradient = (abs(actual - cue * 1e-6) - abs(actual)) * 1e6
            yield ids, errors, gradient


def main():
    root = Path(sys.argv[1]) / "Remote"
    original = Path(sys.argv[2]).read_text("utf8").splitlines()
    stop = next(i for i, s in enumerate(original) if s.startswith("Post hoc"))
    start = next(i for i, s in enumerate(original) if s.startswith("Miss ledger"))
    keyed = {}
    for line in original[start + 1 : stop]:
        name, *rest = line.split()
        keyed[name, tuple(map(int, rest[:5]))] = rest[5]
    tally = collections.Counter()
    estimates = collections.defaultdict(list)
    sheets = []
    for entry in Path(__file__).with_name("paired-opening.sha256").read_text().splitlines():
        digest, name = entry.split()
        if name.startswith("Remote/"):
            file = root / Path(name).name
            with file.open("rb") as f:
                if file_digest(f, "sha256").hexdigest() != digest:
                    raise ValueError(name)
            if file.suffix == ".xls":
                sheets.append(file)
    assert len(sheets) == 33
    for path in sorted(sheets):
        sec, calls = extract(path)
        tally["usable"] += len(calls)
        for ids, err, grad in recalc(calls, sec, tally):
            tally["scored"] += 1
            marks = "".join("+" if v > 1e-9 else "-" if v < -1e-9 else "=" for v in err[1] - err[0])
            assert keyed.pop((path.stem, ids)) == marks
            # Independently assign contributing views using the March 13 link.
            key = int(path.stem[7:10])
            estimates[203 if key in (203, 222, 223, 224, 225) else key].append(
                np.vstack((err, grad))
            )
    assert not keyed
    assert tally == dict(usable=877, issued=312, missing=165, early=61, repeat=28, scored=58)
    print(tally, {k: len(v) for k, v in estimates.items()})
    mean = np.stack([np.mean(v, axis=0) for v in estimates.values()]).mean(axis=0)
    reported = np.array(
        [list(map(float, line.split()[4:10])) for line in original[start - 10 : start]]
    ).T
    print("Max absolute deviation from printed MAE", np.max(abs(mean[:6] - reported)))
    assert np.max(abs(mean[:6] - reported)) < 5.1e-7
    print("slope check", np.round(mean[6], 6))
    # Local difference check against the analytic slope signs, with one block omitted.
    signs = [1, 1, 1, 1, 1, -1, -1, 1, -1, -1]
    assert np.array_equal(np.sign(mean[6]), signs)
    for omit in estimates:
        slopes = np.mean(
            [np.mean(rows, axis=0)[6] for k, rows in estimates.items() if k != omit], axis=0
        )
        assert all(slopes[i] > 0 for i in (0, 1, 2, 3, 4, 7))
    print("verified all row IDs, comparison signs, and 60 mean errors")


if __name__ == "__main__":
    main()
