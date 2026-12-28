"""Spatial timing audit of NOAA S08 FLAC minutes."""
from collections import Counter
from pathlib import Path
import sys
import hashlib

import numpy as np
import soundfile as sf


def reference_peaks(path):
    # Average 5 samples, then difference at 100 kHz. Delay units are 10 us.
    with sf.SoundFile(path) as f:
        assert (f.channels, f.samplerate, len(f)) == (6, 500000, 30000000)
        x = np.empty((6, 6000000), dtype=np.float32)
        for i, block in enumerate(f.blocks(500000, dtype="float32")):
            x[:, i*100000:(i+1)*100000] = block.reshape(-1, 5, 6).mean(axis=1).T
    x[:, 1:] -= x[:, :-1]
    power = np.max(abs(x[0].reshape(-1, 100)), axis=1)
    # Causal version replaces the pilot's minute-wide top 1000.
    selected = []
    for sec in range(1, 60):
        threshold = 3*np.median(power[(sec-1)*1000:sec*1000])
        for i in range(sec*1000, min(59970, (sec+1)*1000)):
            if power[i] >= threshold and power[i] == max(power[i-5:i+6]):
                selected.append(i)
    return x, sorted(selected)


def arrivals(path):
    x, selected = reference_peaks(path)
    yield from match_peaks(x, selected)


def match_peaks(x, selected, limit=2500):
    for i in selected:
        t = i*100 + np.argmax(abs(x[0, i*100:i*100+100]))
        ref = x[0, t-25:t+25]
        delays = []
        for k, span in [(1, 85), (2, 165), (3, limit), (4, limit), (5, limit)]:
            y = x[k, t-25-span:t+25+span]
            norm = np.sqrt(np.convolve(y*y, np.ones(50, 'f'), 'valid') * (ref@ref))
            corr = np.correlate(y, ref) / np.maximum(norm, 1e-20)
            j = corr.argmax()
            best = corr[j]
            corr[max(0, j-6):j+7] = 0
            delays.extend([j-span, round(float(best), 3), round(float(best-corr.max()), 3)])
            if best < .55:
                break
        if len(delays) == 15 and delays[-2] >= .55:
            yield [int(t), *delays]


def detect(path):
    counts = Counter()
    clicks = []
    for row in arrivals(path):
        counts["all six"] += 1
        a, b, c, d, e = row[1::3]
        if min(row[3::3]) < .035:
            counts["rival"] += 1
        elif (abs(b-2*a) > 5 or abs(e-2*d+c) > 5 or
              abs(d-c-a) > 10 or abs(a) > 74 or abs(d-c) > 74):
            counts["geometry"] += 1
        else:
            # Time in 10 us ticks and the two short baselines plus long baseline.
            clicks.append((row[0], int(a), int(d-c), int(c)))
    print(path.name, dict(counts), "accepted", len(clicks))
    return clicks


def same(x, y):
    return all(abs(a-b) <= limit for a, b, limit in zip(x[1:], y[1:], (4, 4, 45)))


def history(past, x):
    recent = [p for p in past if 0 < x[0]-p[0] <= 300000 and same(p, x)]
    if len(recent) < 2:
        return
    u, v = recent[-2:]
    gaps = v[0]-u[0], x[0]-v[0]
    period = sum(gaps)/2
    if min(gaps) >= 30000 and max(gaps) <= 150000 and max(gaps) <= 1.2*period:
        return (u, v, x), period


def separate(a, b):
    return all(abs(x[1]-y[1]) >= 12 and abs(x[2]-y[2]) >= 12 and
               abs(x[3]-y[3]) >= 250 and (x[1]-y[1])*(x[2]-y[2]) > 0
               for x in a for y in b)


def pairs(clicks, counts):
    for i, x in enumerate(clicks):
        if x[0] > 5797000:
            counts["edge"] += 1
            continue
        h = history(clicks[:i], x)
        if not h:
            counts["no B history"] += 1
            continue
        b, pb = h
        for j in range(i-1, -1, -1):
            y = clicks[j]
            if x[0]-y[0] > 100000:
                counts["no A"] += 1
                break
            if not separate([y], b):
                continue
            # A must be the latest in that direction.
            if any(same(y, z) for z in clicks[j+1:i]):
                continue
            other = history(clicks[:j], y)
            if not other or not separate(other[0], b):
                continue
            a, pa = other
            offsets = [q[0]-p[0] for p, q in zip(a, b)]
            if max(offsets)-min(offsets) <= 500:
                counts["possible copy"] += 1
                break
            future = [z for z in clicks[i+1:] if z[0]-x[0] <= 200000 and same(x, z)]
            if future and future[0][0]-x[0] <= 3000:
                counts["already started"] += 1
            elif not future:
                counts["missing"] += 1
                print("missing", x[0])
            else:
                counts["scored"] += 1
                yield a, b, future[0], pa, pb
            break
        else:
            counts["no A"] += 1


def evaluate(rows):
    errors = []
    for i, (a, b, target, pa, pb) in enumerate(rows):
        shifted = rows[i-1][3]
        last = b[-1][0] - b[-2][0]
        observed = target[0]-b[-1][0]
        estimates = pb, .75*pb+.25*pa, last, .75*pb+.25*shifted
        errors.append([abs(observed-f)/100 for f in estimates])
    return errors


def report(minutes, buffered=False):
    total = []
    for name, pairs_in_file in minutes.items():
        rows = [r for r in pairs_in_file if not buffered or r[1][-1][0]-r[0][-1][0] > 20000]
        errors = evaluate(rows)
        for (a, b, target, pa, pb), err in zip(rows, errors):
            direction = "+" if a[-1][1] > b[-1][1] else "-"
            if not buffered:
                print("case", name, *[p[0] for p in (*a, *b, target)],
                      direction, "lags", a[-1][1:], b[-1][1:], target[1:],
                      "errors", *err)
            total.append((name, direction, err))
        print("minute", name, len(rows), "buffer", buffered)
    if total:
        print("date", len(total), "buffer", buffered,
              np.mean([x[2] for x in total], axis=0))
        for label in ["+", "-", *minutes]:
            block = [e for n, d, e in total if (d == label if label in "+-" else n != label)]
            if block:
                print("direction" if label in "+-" else "omit", label,
                      len(block), np.mean(block, axis=0))


def run(paths):
    minutes = {}
    for path in paths:
        counts = Counter()
        minutes[path.stem] = list(pairs(detect(path), counts))
        print("counts", dict(counts))
    report(minutes)
    report(minutes, True)


def waveform_check(path):
    # Post hoc check at original sample rate, independent short-pair searches.
    stamps = [4515037, 4661849, 4802338, 4722433, 4765104, 4808606, 4852495]
    with sf.SoundFile(path) as stream:
        stream.seek(44*500000)
        x = stream.read(5*500000, dtype="float64")
    for i, stamp in enumerate(stamps):
        tick = stamp*5 - 44*500000
        delays = []
        for k, t in [(0, tick), (3, tick + (-623 if i < 3 else 98)*5)]:
            ref = x[t-150:t+150, k]
            y = x[t-525:t+525, k+1]
            ref = ref-ref.mean()
            y = y-y.mean()
            scale = np.sqrt(np.convolve(y*y, np.ones(300), "valid")*(ref@ref))
            corr = np.correlate(y, ref)/np.maximum(scale, 1e-20)
            delays.append((2*(int(corr.argmax())-375), round(float(corr.max()), 3)))
        print("raw us", stamp, delays)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    manifest = Path(__file__).with_name("hawaii-pace.sha256")
    files = []
    for line in manifest.read_text().splitlines():
        expected, name = line.split()
        path = root / name
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(name)
        files.append(path)
    waveform_check(files[0])
    for vessel in ("1705", "1706"):
        run([f for f in files if f.name.startswith(vessel)])
