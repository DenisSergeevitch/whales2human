"""Measure duration bias in fixed annotations after adding ship-passage sound."""
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
import runpy
import sys

import numpy as np
from openpyxl import load_workbook
from scipy import signal
import soundfile as sf

HERE = Path("experiments")
RATE = 16000
FILTER = signal.butter(4, (2000, 7000), fs=RATE, btype="bandpass", output="sos")
PINS = (
    ("AMAR384.20191027T110618Z.flac", "340f4ce2b8d39b5e8a2013bb7dad8c84a2c1242a246e5170fe3771900292586c"),
    ("AMAR384.20191028T034618Z.flac", "4ec7742fe3f1fde5d72d4f8a1f49dfc0bf01e175b5c8c49738f7d34fbb624a75"),
)
BLOCKS = ["May20", "May23", "CETI22", "CETI23"]
CORPORA = {"S04": BLOCKS[:2], "S62R": BLOCKS[2:]}
COLUMNS = "first interior last lost retained short_s lower_s upper_s"


def verify(path, pin):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != pin:
            raise ValueError(f"Wrong version of {path.name}")


def benchmark(path):
    verify(path, "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
    book = load_workbook(path, read_only=True, data_only=True)
    rows = book["allcodas"].iter_rows(values_only=True)
    header = next(rows)
    all_d, days = [[], []], defaultdict(lambda: [[], []])
    for row in rows:
        r = dict(zip(header, row))
        if r["Focal"] != 1 or r["URN"] not in (0, 1):
            continue
        d = r["Duration"]
        if isinstance(d, (int, float)) and np.isfinite(d) and d > 0:
            all_d[int(r["URN"])].append(d)
            days[str(r["Date"])[:10]][int(r["URN"])].append(d)
    book.close()
    print("S82R quiet_n noise_n quiet_s noise_s gap_s matched_days equal_day_gap_s")
    diff = np.mean(all_d[0]) - np.mean(all_d[1])
    daily = [np.mean(a) - np.mean(b) for a, b in days.values() if a and b]
    print(*map(len, all_d), *(f"{np.mean(x):.6f}" for x in all_d), f"{diff:.6f}",
          len(daily), f"{np.mean(daily):.6f}")
    return diff


def manifest(folder):
    pairs = defaultdict(dict)
    for name, part in [("may-audio", "S04"), ("inputs", "S04"), ("paired-opening", "Remote")]:
        for line in (HERE / (name+".sha256")).read_text().splitlines():
            if not line or " "+part+"/" not in line:
                continue
            pin, rel = line.split()
            file = folder / Path(rel).name
            pairs[file.stem][file.suffix] = (file, pin)
    assert len(pairs) == 60
    return pairs


def group(stem):
    if stem.startswith("sw"):
        return "May20" if stem.startswith("sw140") else "May23"
    return stem[:6]


def labels(path, may):
    read = runpy.run_path(str(HERE / "s04_biff.py"))["read_first_sheet"]
    rows = defaultdict(list)
    for (i, j), v in sorted(read(path).items()):
        if i >= int(may) and j >= 4*int(may) and isinstance(v, (float, int)) and np.isfinite(v):
            rows[i].append(v)
    return {idx: np.rint(np.array(row)*RATE).astype(int) for idx, row in rows.items()}


def band(x):
    return signal.sosfiltfilt(FILTER, x)


def detector(cuts):
    bins = np.sqrt((cuts.reshape(-1, 60, 16)**2).mean(axis=-1))
    peak = bins[:, 25:35].max(axis=1)
    base = np.median(bins[:, np.r_[0:20, 40:60]], axis=1)
    return peak, (base > 0) & (peak > 4*base)


def eligible(folder, i, stem, files, counters):
    may = stem.startswith("sw")
    if any(not p.exists() for p, pin in files.values()):
        counters["missing"] += 1
        return
    for p, pin in files.values():
        verify(p, pin)
    rows = labels(files[".xls"][0], may)
    x, fs = sf.read(files[".flac" if may else ".WAV"][0], always_2d=True)
    y = band(signal.resample_poly(x[:, 0], RATE, fs))
    all_marks = np.array(sorted(t for row in rows.values() for t in row))
    for j, t in rows.items():
        counters["rows"] += 1
        if not 4 <= len(t) <= 12 or np.any(np.diff(t) <= 0) or t[-1]-t[0] > 3*RATE:
            counters["shape"] += 1
            continue
        if t[0] < 640 or t[-1]+640 > len(y):
            counters["edge"] += 1
            continue
        if np.sum(abs(t[:, None] - all_marks) < 960) != len(t):
            counters["crowded"] += 1
            continue
        cuts = y[t[:, None] + np.arange(-480, 480)]
        peak, ok = detector(cuts)
        if not ok.all():
            counters["unclear"] += 1
            continue
        counters["eligible"] += 1
        counters["marks"] += len(t)
        yield j, t, cuts, np.median(peak)


def mix(noises, i, j, t, cuts, level):
    n = t[-1] - t[0] + 960
    start = ((37*i + 7*j) % 230)*RATE
    indices = (t - t[0])[:, None] + np.arange(960)
    yield "clean", detector(cuts)[1]
    deleted = cuts.copy()
    deleted[-1, 400:560] = 0
    seen = detector(deleted)[1]
    assert seen[:-1].all() and not seen[-1]
    assert t[-1]-t[seen][-1] == np.diff(t)[-1]
    yield "deleted", seen
    for day, noise in zip((27, 28), noises):
        z = noise[start:start+n]
        rms = np.sqrt(np.mean(z*z))
        assert rms > 0
        freq = np.fft.rfft(z)
        rng = np.random.Generator(np.random.PCG64(1220000+10000*i+j))
        inside = freq[1:(n+1)//2]
        inside[:] = abs(inside)*np.exp(1j*rng.uniform(0, 2*np.pi, len(inside)))
        random = np.fft.irfft(freq, n)
        assert abs(np.sum(random**2)/np.sum(z**2)-1) <= 1e-10
        for db in (16, 22, 10):
            for key, w in [("ship", z), ("phase", random)]:
                added = w[indices] * (level / rms / 10**(db/20))
                yield f"{key}{day}_{db}", detector(cuts + added)[1]


def tally(t, keep):
    d = t[keep]
    span = (t[-1]-t[0])/RATE
    counted = len(d) >= 2
    loss = span - (d[-1]-d[0])/RATE if counted else 0.
    return np.array([1, len(t)-2, len(t), not keep[0], (~keep[1:-1]).sum(), not keep[-1],
                     (~keep).sum(), counted, loss, loss if counted else span], float)


def metrics(totals):
    n, mid, marks, a, b, c, lost, k, small, large = totals
    assert a+b+c == lost
    return np.array([a/n, b/mid, c/n, lost/n, k/n, small/k if k else np.nan, small/n, large/n])


def mean(vecs):
    data = np.stack(vecs)
    n = np.isfinite(data).sum(axis=0)
    return np.nansum(data, axis=0) / np.where(n == 0, np.nan, n)


def fmt(values):
    return " ".join(f"{v:.6f}" if np.isfinite(v) else "NA" for v in values)


def pooled(results, blocks):
    files = defaultdict(list)
    for name, totals in results.items():
        if group(name) in blocks:
            files[group(name)].append(metrics(totals))
    return mean([mean(v) for v in files.values()])


def summarize(stats, goal):
    print("file condition rows marks retained", COLUMNS)
    for stem in sorted(stats["clean"]):
        for key in ("clean", "ship27_16", "phase27_16"):
            counts = stats[key][stem]
            print(stem, key, *counts[[0, 2, 7]].astype(int), fmt(metrics(counts)))
    print("block condition files files_with_span rows marks retained", COLUMNS)
    for key, results in stats.items():
        for block in BLOCKS:
            sub = {k: v for k, v in results.items() if group(k) == block}
            if not sub:
                print(block, key, "no clean rows")
                continue
            total = sum(sub.values())
            print(block, key, len(sub), sum(int(v[7] > 0) for v in sub.values()),
                  *total[[0, 2, 7]].astype(int), fmt(pooled(sub, [block])))
    print("corpus condition pooled_retained", COLUMNS, "drop_low_s drop_high_s")
    passes = []
    for corpus, blocks in CORPORA.items():
        for key, results in stats.items():
            sub = {k: v for k, v in results.items() if group(k) in blocks}
            if not sub:
                print(corpus, key, "no clean rows")
                continue
            total = sum(sub.values())
            coverage = total[7]/total[0]
            means = pooled(sub, blocks)
            shifts = []
            for name in sub:
                other = {k: v for k, v in sub.items() if k != name}
                if {group(k) for k, v in other.items() if v[7]} == set(blocks):
                    shifts.append(pooled(other, blocks)[5])
            bounds = (min(shifts), max(shifts)) if shifts else (np.nan, np.nan)
            print(corpus, key, fmt([coverage]), fmt(means), fmt(bounds))
            if key == "ship27_16" and {group(k) for k, v in sub.items() if v[7]} == set(blocks):
                passes.append(coverage >= .5 and means[5] >= goal)
    print("primary", "abstain" if len(passes) < 2 or goal <= 0 else ("pass" if all(passes) else "fail"))


def main(folder, noise_dir):
    goal = benchmark(folder/"Results.xlsx")
    noises = []
    for filename, pin in PINS:
        path = noise_dir / filename
        verify(path, pin)
        x, fs = sf.read(path, frames=240*RATE, always_2d=True)
        assert fs == RATE and len(x) == 240*RATE
        noises.append(band(x[:, 0]))
    stats = defaultdict(lambda: defaultdict(lambda: np.zeros(10)))
    print("file missing rows shape edge crowded unclear eligible marks")
    counters = Counter()
    for i, (stem, files) in enumerate(sorted(manifest(folder).items())):
        count = Counter()
        for j, t, cuts, level in eligible(folder, i, stem, files, count):
            for key, keep in mix(noises, i, j, t, cuts, level):
                stats[key][stem] += tally(t, keep)
        print(stem, *(count[k] for k in "missing rows shape edge crowded unclear eligible marks".split()))
        counters.update(count)
    print("total", *(counters[k] for k in "missing rows shape edge crowded unclear eligible marks".split()))
    summarize(stats, goal)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("replay needs assertions")
    main(*map(Path, sys.argv[1:]))
