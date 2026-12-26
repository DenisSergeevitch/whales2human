"""Inventory simultaneous channel views. Test short filters learned off marks."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
import runpy
import sys
import numpy as np
import soundfile as sf

HERE = Path("experiments")
SHEET = runpy.run_path(str(HERE/"s04_biff.py"))["read_first_sheet"]


def checked(path, pin):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != pin:
            raise ValueError(f"Wrong version of {path.name}")


def pairs():
    files = defaultdict(dict)
    for manifest, group in [("inputs", "S04"), ("may-audio", "S04"),
                            ("paired-opening", "Remote"), ("third-pulse-views", "S04")]:
        for line in (HERE / (manifest+".sha256")).read_text().splitlines():
            if " "+group+"/" in line:
                pin, file = line.split()
                name = Path(file)
                if name.suffix in files[name.stem]:
                    assert files[name.stem][name.suffix][1] == pin
                files[name.stem][name.suffix] = (name.name, pin)
    assert len(files) == 62
    return files


def marks(path, fs):
    may = path.stem.startswith("sw")
    return np.array(sorted({round(x*fs) for (i, j), x in SHEET(path).items()
                            if i >= int(may) and j >= 4*int(may)
                            and isinstance(x, (float, int)) and np.isfinite(x)}), int)


def control(x, t, h, fs, case):
    # Evaluate synthetic channel only at requested indices. The 10 sample
    # reference margins ensure all source taps are inside the recording.
    idx = t + np.arange(-h, h)
    y = .7*x[idx-2]
    if case in "BCD":
        y = .2*y + .6*(.7*x[idx-3]) + .2*(.7*x[idx-4])
    if case in "CD":
        y *= np.where((idx//fs) % 2, 1., .5)
    if case == "D":
        y = np.rint(2048*y)/2048
    return y


def windows(n, fs, m):
    mid = (np.arange(n//fs)*fs + round(.5*fs)).astype(int)
    bg = [t for t in mid if not np.any(abs(t-m) < .05*fs)]
    return ([t for t in bg if 3*t < n], [t for t in bg if 3*t >= n],
            [t for t in m if 3*t >= n])


def compare(key, x, y, fs, m, case=None):
    h = round(.005*fs)
    assert case or len(x) == len(y)
    raw = windows(len(x), fs, m)

    def examples(centers):
        for t in centers:
            if t-h-10 < 0 or t+h+10 > len(x):
                continue
            a = x[t-h-10:t+h+10]
            b = y[t-h:t+h] if not case else control(x, t, h, fs, case)
            if not np.any(a[10:-10]) or not np.any(b):
                continue
            yield np.ascontiguousarray(np.lib.stride_tricks.sliding_window_view(a, 21)), b

    gram, rhs = np.zeros((21, 21)), np.zeros(21)
    n = 0
    for a, b in examples(raw[0]):
        gram += a.T @ a
        rhs += a.T @ b
        n += 1
    if n:
        beta = np.linalg.solve(gram+np.eye(21)*(1e-8*np.trace(gram)/21), rhs)
    else:
        beta = np.zeros(21)

    def score(data):
        values = []
        for a, b in examples(data):
            pred = a @ beta
            den = b @ b
            gain = (pred @ b)/(pred @ pred) if np.any(pred) else 0.
            err = b-pred
            err2 = b-gain*pred
            norms = (den*(a*a).sum(axis=0))**.5
            cor = np.divide(abs(a.T @ b), norms, out=np.zeros(21), where=norms > 0)
            values.append((err @ err / den, err2 @ err2 / den, np.argmax(cor)-10))
        return np.asarray(values)

    bg, pulse = map(score, raw[1:])
    sizes = n, len(bg), len(pulse)
    print(key, *sizes, *(len(r)-k for r, k in zip(raw, sizes)), end=" ")
    if n < 3 or len(bg) < 5 or len(pulse) < 5:
        print("abstain")
        return None
    lags = Counter(bg[:, 2].astype(int))
    lag = min(lags, key=lambda k: (-lags[k], k))
    fraction = np.mean(pulse[:, 2] == lag)
    dist = np.median(abs(pulse[:, 2]-lag))
    f1, a1 = np.median(bg[:, :2], axis=0)
    f2, a2 = np.median(pulse[:, :2], axis=0)
    fixed = max(f1, f2) <= .01
    flag = max(a1, a2) <= .01 and fraction >= .95
    print(*(f"{z:.8f}" for z in (f1, a1, f2, a2)), lag, f"{fraction:.6f}", dist,
          bool(fixed), bool(flag))
    return bool(flag)


def inventory(folder, pairs):
    groups = defaultdict(Counter)
    supported = {}
    for name, values in sorted(pairs.items()):
        tag = name.startswith("sw")
        group = ("May20" if name.startswith("sw140") else "May23") if tag else name[:6]
        extra = name in ("sw140b_Coda_19", "sw140b_Coda_21")
        paths = {}
        for kind, (filename, pin) in values.items():
            path = folder/filename
            if path.exists():
                checked(path, pin)
                paths[kind] = path
        if len(paths) != 2:
            print("missing", name)
            if not extra:
                groups[group]["missing"] += 1
            continue
        audio, sheet = paths[".flac" if tag else ".WAV"], paths[".xls"]
        info = sf.info(audio)
        supported[name] = audio, marks(sheet, info.samplerate), info.channels
        if not extra:
            kind = ["mono", "stereo", "more"][min(info.channels-1, 2)]
            groups[group][kind] += 1
    print("block mono stereo larger missing")
    for group in ("May20", "May23", "CETI22", "CETI23"):
        print(group, *(groups[group][kind] for kind in ("mono", "stereo", "more", "missing")))
    return supported, sum(v["mono"] for v in groups.values())


def extra_tags(files, a, b, delay):
    left, right = "sw140a_Coda_"+str(a), "sw140b_Coda_"+str(b)
    if left not in files or right not in files:
        return None
    x, fs = sf.read(files[left][0], always_2d=True)
    y, f = sf.read(files[right][0], always_2d=True)
    assert fs == f == 60000
    offset = round(delay*fs)
    start, end = max(-offset, 0), min(len(x), len(y)-offset)
    m = files[left][1]
    times = m[(m >= start) & (m < end)] - start
    return compare(f"tags{a}-{b}", x[start:end, 0], y[start+offset:end+offset, 0], fs, times)


def array_controls(folder):
    pin, name = (HERE/"vertical.sha256").read_text().splitlines()[0].split()
    path = folder/name
    if not path.exists():
        return [None, None]
    checked(path, pin)
    data, fs = sf.read(path, always_2d=True)
    assert fs % 1000 == 0 and data.shape[1] == 5
    n = fs//1000
    marks = []
    for i in range(len(data)//fs):
        bins = data[fs*i:fs*(i+1), 0].reshape(1000, n)
        marks.append(i*fs + np.argmax((bins*bins).mean(axis=1))*n + n//2)
    return [compare(f"array1-{j}", data[:, 0], data[:, j-1], fs, np.array(marks)) for j in (2, 5)]


def synthetic(files, name):
    if name not in files:
        return [None]*4
    path, m, _ = files[name]
    data, fs = sf.read(path, always_2d=True)
    x = data[:, 0]
    x = x/max(x.max(), -x.min())
    del data
    return [compare(name+"-"+case, x, None, fs, m, case) for case in "ABCD"]


def main(folder, array):
    files, mono = inventory(folder, pairs())
    print("name train bg pulse skipped_train skipped_bg skipped_pulse",
          "fixed_bg local_bg fixed_pulse local_pulse bg_lag same_pulse median_abs_delta fixed flag")
    natural = {}
    for name, (path, m, count) in files.items():
        if count > 1 and name not in ("sw140b_Coda_19", "sw140b_Coda_21"):
            x, fs = sf.read(path, always_2d=True)
            natural[name] = compare(name, x[:, 0], x[:, 1], fs, m)
            del x
    negative = [extra_tags(files, 15, 19, 1.19), extra_tags(files, 16, 21, -18.275)]
    negative.extend(array_controls(array))
    positive = [natural.get("CETI22-027")]
    for name in ("sw140a_Coda_15", "CETI22-027"):
        positive.extend(synthetic(files, name)[:3])
    flags = sum(value is True and files[key][2] == 2 for key, value in natural.items())
    print("mono plus flagged stereo", mono+flags, "unresolved multichannel", len(natural)-flags)
    if None in positive+negative:
        print("joint abstain")
    else:
        print("joint", "pass" if all(positive) and not any(negative) else "fail")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("replay needs assertions")
    main(*map(Path, sys.argv[1:]))
