"""Secondary check. See joint-quiet-controls.md. Run from experiments/."""
import sys
import math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from two_listeners import load, inventory, offset, ALIGN, check
from recount_quiet import HASHES, STOP, BREAK


def windows(table):
    pairs, _, _ = inventory(load(table), False)
    groups = defaultdict(list)
    for x, y in pairs:
        groups[x.rec, y.rec].append((x, y))
    last = {}
    for x, y in sorted(pairs, key=lambda p: (p[0].day, p[0].onset)):
        delta = offset(x, y, groups[x.rec, y.rec])
        if delta is None or abs(x.onset - y.onset - delta) > ALIGN:
            continue
        if all(r.onset - last.get(r.tag, -8) >= 8 for r in (x, y)):
            last[x.tag], last[y.tag] = x.onset, y.onset
            yield x, y


def score(table, folder):
    shifts = np.array([0, -4] + [j for j in range(-60, 61) if abs(j) >= 8])
    sensors, days = {}, defaultdict(list)
    for x, y in windows(table):
        flags = []
        for r in (x, y):
            key = r.tag[2:]
            if key not in sensors:
                path = folder / f"sw{r.day[2:4]}_{key}prh10.mat"
                check(path, HASHES[key])
                mat = loadmat(path, variable_names=['pitch', 'fs'], squeeze_me=True)
                assert mat['fs'] == 10
                sensors[key] = mat['pitch'].astype(float)
            a = sensors[key]
            t = math.ceil(r.onset*10)
            lo, hi = t-620, t+640
            if (lo < 0 or hi > min(len(a), 10*STOP.get(key, 999999))-300
                    or lo <= 10*BREAK.get(key, -1) < hi or not np.isfinite(a[lo:hi]).all()):
                print('exclude', x.line, y.line)
                break
            def activity(lag):
                ix = (t + shifts*10 + lag)[:, None] + np.arange(20)
                return np.abs(np.diff(a[ix], axis=1)).mean(axis=1)
            flags.append(activity(20) < .8*activity(-20))
        else:
            days[x.day].append(flags[0] & flags[1])
    for day, rows in days.items():
        print(day, len(rows), dict(zip(map(int, shifts), map(int, np.sum(rows, axis=0))))[0])
    for omit in (None, '2015-04-01'):
        blocks = [np.array(v) for d, v in days.items() if d != omit]
        for how, score in [('date', np.mean([b.mean(axis=0) for b in blocks], axis=0)),
                           ('pooled', np.vstack(blocks).mean(axis=0))]:
            print(omit, how, 'cue / pre / +/-12 / broad mean / at least cue of 106',
                  score[0], score[1], score[abs(shifts)==12].mean(), score[2:].mean(),
                  sum(score[2:] >= score[0]-1e-12))


if __name__ == '__main__':
    score(Path(sys.argv[1]), Path(sys.argv[2]))
