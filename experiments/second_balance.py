"""Post-review diagnostics on the printed +0.5 s sets in #427."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from math import log, log1p
from pathlib import Path
from statistics import median
import csv
import sys

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfilt


def gain(sets):
    by_date = defaultdict(list)
    for tag, labels, _ in sets:
        by_date[tag[:3]].append(labels)
    value = sum(sum(log(2)*row[0]-log1p(sum(row)/6) for row in rows)/len(rows)
                for rows in by_date.values())/len(by_date)
    return len(sets), sum(row[0] for _, row, _ in sets), sum(sum(row[1:]) for _, row, _ in sets), value


def conditional(sets):
    # With h of 6 late, weight 2 on cue late gives 2h / (6+h).
    # Enumerate weighted successes exactly, one independent draw per set.
    n = Counter(tag[:3] for tag, _, _ in sets)
    dist = {Fraction(0): Fraction(1)}
    cost = 0.
    for tag, labels, _ in sets:
        h, size = sum(labels), n[tag[:3]]
        cost += log1p(h/6)/size
        p = Fraction(2*h, 6+h)
        nxt = Counter()
        for hits, mass in dist.items():
            nxt[hits] += (1-p)*mass
            nxt[hits+Fraction(1, size)] += p*mass
        dist = {k: v for k, v in nxt.items() if v}
    assert sum(dist.values()) == 1
    return float(sum(v for k, v in dist.items() if log(2)*float(k) > cost+1e-12))


def review(root, log_path):
    with (root/'dswp-2014-2016-retagged-maor-2025.csv').open() as fp:
        rows = dict(enumerate(csv.DictReader(fp), 2))
    locators = defaultdict(list)
    for line in log_path.read_text().splitlines():
        p = line.split()
        if p[0] == 'matched':
            locators[p[1]].append((int(p[2]), list(map(int, p[3:8])), [int(x == '11') for x in p[8:]]))
    panels = defaultdict(list)
    for tag, sets in locators.items():
        path, = root.glob('sw??_'+tag+'prh*.mat')
        phase = 'earlier' if path.name[2:4]+tag[:3] <= '15090' else 'later'
        data = loadmat(path, variable_names=['p', 'pitch', 'fs'], squeeze_me=True)
        fs = Decimal(str(data['fs']))
        depth = data['p']
        sos = butter(2, [.1, .35], fs=float(fs), btype='bandpass', output='sos')
        y = sosfilt(sos, np.nan_to_num(data['pitch']))
        up = np.flatnonzero((y[:-1] < 0) & (y[1:] >= 0))+1
        starts = [(Decimal(v['TsTo']), i) for i, v in rows.items() if v['Tag'] == 'sw'+tag]
        for i, controls, labels in sets:
            r = rows[i]
            now = Decimal(r['TsTo'])+sum(Decimal(r['ICI'+str(j)]) for j in range(1, int(r['nClicks'])))+Decimal('.5')
            details = []
            for t in controls:
                k = int(t*fs)
                marks = up[(up > k-int(30*fs)) & (up <= k)]
                period = float(median(np.diff(marks).tolist()))
                edge = int(marks[-1]+(int((float(t*fs)-marks[-1])/period)+1.5)*period)
                overlap = tuple(j for start, j in starts if t < start and start*fs <= edge)
                details.append((t, float(depth[int(now*fs)]-depth[k]), abs(t-now), overlap))
            panels[phase].append((tag, labels, details))
    power = []
    for phase, sets in panels.items():
        controls = [(tag, *slot, late) for tag, y, d in sets for slot, late in zip(d, y[1:])]
        late = Counter((s, t) for s, t, *_, hit in controls if hit)
        mixed = Counter((s, t, overlap) for s, t, _, _, overlap, _ in controls if overlap)
        clean = [r for r in sets if not any(z[-1] for z in r[-1])]
        print(phase, 'all', gain(sets), 'without 061b', gain([r for r in sets if r[0] != '061b']))
        print('slots, unique, late, unique late', len(controls), len({r[:2] for r in controls}),
              sum(late.values()), len(late), 'late reuse', late.most_common(3))
        print('median signed depth m, over 1800 s', median(v[2] for v in controls),
              sum(v[3] > 1800 for v in controls))
        print('median of set medians', median(median(v[1] for v in group) for _, _, group in sets),
              'late 061b slots, moments', sum(v for (s, t), v in late.items() if s == '061b'),
              sum(s == '061b' for s, t in late))
        print('new starts', mixed, 'exclude whole sets', gain(clean))
        power.append(conditional(sets))
        print('probability of positive gain given totals and doubled odds', power[-1])
    print('both positive under independence', power[0]*power[1])


if __name__ == '__main__':
    review(*map(Path, sys.argv[1:]))
