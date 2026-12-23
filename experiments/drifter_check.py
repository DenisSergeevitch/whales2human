"""Recount all possible regular histories and acoustic assignments without the scorer."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy import signal
import soundfile as sf

RATE = 96000


def arrival(f, tick):
    raw = f.samplerate
    mid = round(tick*raw/RATE)
    pad, half, lag = raw//50, raw//2000, round(.0069*raw)
    f.seek(mid-pad)
    values = f.read(2*pad)
    bank = signal.butter(4, [6000, 24000], fs=raw, btype="bandpass", output="sos")
    x, y = signal.sosfiltfilt(bank, values, axis=0).T
    center = x[pad-half:pad+half]
    span = y[pad-half-lag:pad+half+lag]
    scores = np.abs(np.correlate(span, center))/np.sqrt(np.maximum(np.correlate(span**2, np.ones(2*half)), 1e-20))
    return (np.argmax(scores)-lag)/raw


def sequences(file):
    # Rebuild live chains using the terminal click of each.
    live, result, keep = {}, [], []
    with file.open() as fp:
        length = int(next(fp))
        for line in fp:
            t, lag, corr, _ = line.split()
            t, lag = int(t), float(lag)
            p = (t, lag, float(corr))
            live = {k: v for k, v in live.items() if k >= t-144000}
            active = [k for k in live if abs(live[k][-1][1]-lag) <= 16]
            if active and t-max(active) < 1920:
                continue
            paths = [live.pop(k) for k in active]
            keep.append(p)
            live[t] = paths[0][-3:]+[p] if len(paths) == 1 else [p]
            h = live[t]
            if len(h) != 4 or len(set(q[2] > 0 for q in h)) > 1:
                continue
            intervals = [y[0]-x[0] for x, y in zip(h, h[1:])]
            if 28800 <= min(intervals) and max(intervals) <= min(124800, 1.5*min(intervals)):
                result.append(h)
    return min(length, RATE*120), result, keep


def audit(folder):
    files, marks = {}, defaultdict(list)
    epoch = datetime(2016, 9, 1)
    def tick(t):
        return round((t-epoch).total_seconds()*RATE)
    with (folder/'AllDetections_wGPS.csv').open() as fp:
        for r in csv.DictReader(fp):
            if r['species'] == 'Pm' and r['DriftName'].startswith('PASCAL_'):
                marks[int(r['DriftName'][-3:])].append(tick(datetime.fromisoformat(r['UTC'])))
    for row in Path(__file__).with_name('paired-drifters.sha256').read_text().splitlines():
        d, n, *_ = row.split()
        origin = tick(datetime.strptime(n[-17:-5], "%y%m%d%H%M%S"))
        length, paths, kept = sequences(folder/(n+'.txt'))
        files[n] = int(d), origin, origin+length, paths, kept

    for day in ("160925", "160928"):
        checks = Counter()
        group = [n for n in files if day in n]
        views = defaultdict(list)
        for f, g in combinations(group, 2):
            a, x, xe, *_ = files[f]
            b, y, ye, *_ = files[g]
            if a == b or (a < 26) != (b < 26):
                continue
            lo, hi = max(x, y), min(xe, ye)
            if hi-lo < 30*RATE:
                continue
            sets = [sorted(k for k in marks[j] if lo <= k < hi) for j in (a, b)]
            if not all(sets):
                continue
            checks["pairs"] += 1
            views[f].append((lo-x, hi-x, g))
            views[g].append((lo-y, hi-y, f))
            # Directly consecutive Pm rows with the same regularity limits.
            patterns = [[s[i:i+4] for i in range(len(s)-3)
                         if 28800 <= min(np.diff(s[i:i+4])) and
                         max(np.diff(s[i:i+4])) <= min(124800, 1.5*min(np.diff(s[i:i+4])))]
                        for s in sets]
            checks["Pm histories"] += sum(map(len, patterns))
            for u in patterns[0]:
                for v in patterns[1]:
                    for delay in (0, 6720):
                        offset = [x-y for x, y in zip(u, v)]
                        offset[2] += delay
                        if max(map(abs, offset)) <= 12*RATE and max(offset)-min(offset) <= 1152:
                            checks["Pm fake" if delay else "Pm match"] += 1
                            print("Pm pair", f, g, delay, (u[0]-x)/RATE, (v[0]-y)/RATE,
                                  np.round(np.array(offset)/RATE, 6))
        for f in group:
            assert views[f]
            _, origin, _, paths, pulses = files[f]
            unique = {(t, l) for h in paths for t, l, _ in h}
            checks["pulses"] += len(unique)
            with sf.SoundFile(folder/f) as stream:
                checks["native"] += int(sum(abs(arrival(stream, t)-l/RATE) <= .000025 for t, l in sorted(unique)))
            for h in paths:
                checks["regular"] += 1
                t, l, _ = h[-1]
                period = median(np.diff([q[0] for q in h]))
                cut = t+round(.8*period)
                potential = [v for v in paths if cut-period < v[-1][0] <= cut and v != h]
                checks["any distinct sequence"] += bool(potential)
                checks["any disjoint"] += any(set(h).isdisjoint(v) for v in potential)
                checks["any lag separated"] += any(min(abs(a[1]-b[1]) for a in v for b in h) >= 60
                                                   for v in potential)
                witness = [g for a, b, g in views[f] if a <= h[0][0] and t+145920 <= b]
                if not witness:
                    checks["outside"] += 1
                    continue
                for other in witness:
                    for alt in files[other][3]:
                        delta = [p[0]-q[0]+origin-files[other][1] for p, q in zip(h, alt)]
                        for fake in (False, True):
                            if fake:
                                delta[2] += 6720
                            if max(map(abs, delta)) <= 12*RATE and max(delta)-min(delta) <= 1152:
                                checks["fake" if fake else "match"] += 1
                if any(t < s <= cut and abs(d-l) <= 16 for s, d, _ in pulses):
                    checks['returned'] += 1
                    continue
                checks['remaining'] += 1
                checks['possible A'] += any(min(abs(a[1]-b[1]) for a in v for b in h) >= 60
                                            for v in potential)
        print(day, dict(checks))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
