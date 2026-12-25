"""T02 #538. Third-click forecasts with two views of the cue."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean
import sys

import numpy as np
import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sensor_shape as may


def expanded(root, calls):
    # Include even unlabeled competitors when testing uniqueness.
    more = dict(calls)
    for name, digest in may.manifest("inputs.sha256").items():
        file = root / Path(name).name
        if not name.startswith("S04/sw140") or file.stem in calls:
            continue
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(file)
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        more[file.stem] = []
        for i in range(1, sheet.nrows):
            times = [round(t*60000) for t in sheet.row_values(i)[4:] if t != ""]
            more[file.stem].append(may.Call(file.stem, i+1, -1, np.array(times)))
    return more


def power(c, audio):
    x = audio[c.file]
    windows = np.stack([x[t-120:t+120] for t in c.marks[:2]])
    fft = np.fft.rfft(windows*np.hanning(240))
    p = (abs(fft)**2).sum(axis=0)  # 250 Hz per bin
    return 10*np.log10(p[2:8].sum()/p[20:60].sum()), abs(windows).max() >= .999


def supported(c, n, audio, marks, shift=0):
    x = audio[c.file]
    for t in c.marks[:n] + shift:
        if t < 1320 or t+120 > len(x):
            return False
        if not shift and np.count_nonzero(abs(marks[c.file]-t) <= 120) != 1:
            return False
        noise = np.sqrt(np.mean(x[t-1320:t-120]**2))
        if max(abs(x[t-120:t+120])) <= 0 or max(abs(x[t-120:t+120])) < 4*noise:
            return False
    return True


def analyze(root):
    calls, audio = may.may_inputs(root)
    marks = {k: np.concatenate([c.marks for c in group]) for k, group in calls.items()}
    print("expanded competition")
    wide = {c.key for _, pairs in may.links(expanded(root, calls), False)
            for a, b, _ in pairs for c in (a, b)}
    print("primary")
    links, votes = {}, []
    for key, pairs in may.links(calls, False):
        for a, b, _ in pairs:
            links[a.key], links[b.key] = b, a
            if a.role == b.role:
                continue
            x, cx = power(a, audio)
            y, cy = power(b, audio)
            ok = all(supported(c, 2, audio, marks) for c in (a, b))
            early = all(supported(c, 2, audio, marks, -1800) for c in (a, b))
            votes.append((a.role, int(x > y), cx or cy, ok, early, a.key in wide))
            print("credit", key, a.row, b.row, "a focal", a.role, "dB a-b",
                  round(x-y, 3), "clip supported early wide", *votes[-1][2:])
    for label, group in [("all", votes), ("unclipped", [r for r in votes if not r[2]]),
                         ("supported", [r for r in votes if r[3]])]:
        print(label, len(group), "correct always-a always-b early wide",
              sum(v[0] == v[1] for v in group), sum(v[0] for v in group),
              sum(1-v[0] for v in group), sum(v[4] for v in group), sum(v[5] for v in group))

    scores = defaultdict(list)
    counts = Counter()
    for name, seq in sorted(calls.items()):
        used = set()
        for b in sorted((c for c in seq if c.role), key=lambda c: c.marks[0]):
            counts["B"] += 1
            t = b.marks[0]
            pool = [c for c in seq if not c.role and len(c.marks) >= 2
                    and t-600000 <= c.marks[1] < t]
            if not pool:
                counts["no_recent_A"] += 1
                continue
            a = max(pool, key=lambda c: c.marks[1])
            if a.row in used:
                counts["later_B"] += 1
                continue
            used.add(a.row)
            other = links.get(a.key)
            if other is None or not other.role:
                counts["A_not_exclusive"] += 1
                continue
            peer = links.get(b.key)
            status = "scored"
            if peer and peer.role:
                status = "B_conflict"
            elif len(b.marks) < 3 or min(np.diff(b.marks[:3])) <= 120:
                status = "no_future_third"
            elif not all(supported(c, 2, audio, marks) for c in (a, other)):
                status = "A_audio"
            elif not supported(b, 3, audio, marks):
                status = "B_audio"
            counts[status] += 1
            print("trial", name, a.row, b.row, other.key, peer.key if peer else "-", status)
            if status != "scored":
                continue
            u = np.diff(a.marks[:2])[0]/60
            v, y = np.diff(b.marks[:3])/60
            scores[name].append((u, v, y))
            print("A B target last loss updated loss gain strict wide-A wide-B", u, v, y,
                  abs(y-v), abs(y-v-.1*(u-v)), abs(y-v)-abs(y-v-.1*(u-v)),
                  peer is not None, a.key in wide, b.key in wide)
    print(counts)
    rotations, gains = [], []
    for name, rows in scores.items():
        u, v, y = np.array(rows).T
        base = abs(y-v)
        choices = [base-abs(y-v-.1*(np.roll(u, k)-v)) for k in range(len(rows))]
        gains.extend(choices[0])
        rotations.append([sum(z) for z in choices])
        print(name, len(rows), "gain", mean(choices[0]))
    if gains:
        draws = [sum(z)/len(gains) for z in product(*rotations)]
        print("gain", mean(gains), "tail", sum(z >= mean(gains)-1e-10 for z in draws), len(draws))
        if len(gains) > 1:
            print("omit", [float((sum(gains)-z)/(len(gains)-1)) for z in gains])


if __name__ == "__main__":
    analyze(Path(sys.argv[1]))
