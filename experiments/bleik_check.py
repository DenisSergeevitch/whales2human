"""Recount from PCM integers, direct autocorrelation and explicit triples."""
import argparse
from itertools import combinations
from pathlib import Path
import wave

import numpy as np
from scipy.signal import butter, find_peaks, sosfilt


def measure(frames):
    f = sosfilt(butter(4, [1000/22050, 12000/22050], btype='bandpass', output='sos'), frames)
    energy = np.sum(f.reshape(-1, 21)**2, axis=1)
    result = {}
    for i in find_peaks(energy)[0]:
        if i < 2100 or i >= len(energy)-126 or energy[i] < energy[i-84:i+85].max():
            continue
        level = np.sqrt(energy[i])/np.median(np.sqrt(energy[i-2100:i]))
        if level < 5:
            continue
        w = frames[i*21-100:i*21+2000]
        ac = np.correlate(w, w, 'full')[2099:]
        j = np.argmax(ac[177:496])+177
        band = next((b for b, m in enumerate((5, 6.6, 9.75))
                     if abs(j/44.1-m) <= .65), -1)
        result[int(i)] = (band, j, np.sum(abs(w) >= .999*32768),
                          ac[j]/ac[0], ac[j//2-8:j//2+9].max()/ac[0], level)
    return result


def audit(wav, log, start, duration):
    with wave.open(str(wav)) as reader:
        assert reader.getframerate() == 44100 and reader.getsampwidth() == 2
        reader.setpos(start*44100)
        raw = reader.readframes(duration*44100)
    left, right = map(measure, np.frombuffer(raw, '<i2').reshape(-1, 2).T.astype(float))
    all_pairs, wide, tight = {}, {}, {}
    for i, a in left.items():
        for j in range(i-15, i+16):
            if j not in right:
                continue
            b = right[j]
            t = max(i, j)+126
            ok = a[0] == b[0] and a[0] >= 0
            good = ok and a[2]+b[2] == 0 and min(a[3], b[3]) > .12 and abs(a[1]-b[1]) <= 15
            all_pairs[i, j] = good
            if ok:
                wide[t] = a, b
            if good:
                tight[t] = a, b
    main, truth = {}, []
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'pair' and start <= float(p[1]) < start+duration:
            main[int(p[2]), int(p[3])] = p[4] == 'pass'
        if p[0] == 'decision' and int(p[1]) == start:
            truth.append(tuple(map(int, p[3:8])))
    assert main == all_pairs
    check, upper, flags, outside = [], 0, 0, 0
    clean_flags = 0

    def unsaturated(t):
        return all(x[2] == 0 for x in wide[t])

    for u, t in combinations(sorted(wide), 2):
        band = wide[t][0][0]
        if wide[u][0][0] != band or not (4200 <= t-u <= 8400) or t < 23226:
            continue
        due = t+t-u
        issue, end = due-1050, due+1575
        candidates = [s for s, (a, b) in wide.items()
                      if a[0] != band and 210 <= issue-s < 2310]
        if end >= duration*2100:
            outside += int(bool(candidates))
            continue
        upper += 1
        if candidates:
            flags += 1
            if unsaturated(u) and unsaturated(t) and any(map(unsaturated, candidates)):
                clean_flags += 1
            for s in candidates:
                print("possible", start, u, t, s, "near-scale counts",
                      [int(x[2]) for x in wide[t]], "half, full correlations",
                      [(round(float(x[4]), 4), round(float(x[3]), 4)) for x in wide[s]])
        if u not in tight or t not in tight:
            continue
        same = [s for s, (a, b) in tight.items() if a[0] == band]
        if any(u < s <= issue and s != t for s in same):
            continue
        y = int(not any(issue < s <= end for s in same))
        cue = int(any(s in tight for s in candidates))
        check.append((t, issue, end, y, cue))
        if y:
            print("empty", t, "same-band alternatives (ms, quieter relative level)",
                  [(round((s-due)/2.1, 2), round(float(min(a[5], b[5])), 2))
                   for s, (a, b) in wide.items() if a[0] == band and issue < s <= end])
    assert sorted(check) == sorted(truth)
    print("fixed warnings, relaxed ceiling keeping the clipping veto, fully relaxed ceiling",
          sum(v[-1] for v in check), clean_flags, flags)
    assert (sum(v[-1] for v in check), clean_flags, flags) == (0, 0, int(start == 4500))
    print("verified pairs, passes, decisions, upper prefixes, flags, extra flags beyond end",
          len(main), len(tight), len(check), upper, flags, outside)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("log", type=Path)
    args = p.parse_args()
    audit(args.wav, args.log, 4320, 180)
    audit(args.wav, args.log, 4500, 300)
