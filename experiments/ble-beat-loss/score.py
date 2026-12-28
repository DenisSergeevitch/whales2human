"""Rebuild local histories from two independent PCM prefixes, then score."""
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fetch import digest, pairs, FS

DEVICES = (384, 705)
RULES = ('trend', 'last', 'reverse')
SHIFTS = (0, -1920, 1920)


@dataclass(frozen=True)
class Mark:
    t: int
    db: float
    delays: tuple

    def close(self, other):
        return sum((x-y)**2 for x, y in zip(self.delays, other.delays)) <= 4


def pick(x):
    """No filter memory across the right boundary. Work one second at a time."""
    d = np.diff(x, axis=0, prepend=x[:1])
    power = (d*d).sum(axis=1)
    energy = np.convolve(power, np.ones(8), mode='same')
    marks = []
    for start in range(FS, len(x)-127, FS):
        bg = np.median(energy[start-FS+8:start:8])
        if bg <= 0:
            continue
        end = min(start+FS, len(x)-127)
        above = np.flatnonzero(energy[start:end] >= 10*bg) + start
        t = np.array([i for i in above if energy[i-64:i+65].argmax() == 64], dtype=int)
        if not len(t):
            continue
        ok = (abs(x[t[:, None]+np.arange(-32, 32)]) < .999).all(axis=(1, 2))
        idx = t[:, None] + np.arange(-16, 16)
        ref = d[idx, 2]
        norm = np.linalg.norm(ref, axis=1)
        delays = []
        for c in (0, 1, 3):
            scores = []
            for shift in range(-7, 8):
                y = d[idx+shift, c]
                denom = norm * np.linalg.norm(y, axis=1)
                scores.append(np.divide((ref*y).sum(axis=1), denom,
                                        out=np.full(len(t), -np.inf), where=denom>0))
            ok &= np.max(scores, axis=0) >= .45
            delays.append(np.argmax(scores, axis=0)-7)
        for k in np.flatnonzero(ok):
            i = int(t[k])
            marks.append(Mark(i, float(10*np.log10(energy[i]/bg)),
                              tuple(int(v[k]) for v in delays)))
    return marks


@dataclass(frozen=True)
class History:
    anchor: Mark
    before: tuple
    period: int
    slope: float

    def levels(self):
        return [self.anchor.db + factor*self.slope for factor in (1, 0, -1)]


def histories(marks):
    prev = []
    for m in marks:
        if m.db < 18:
            continue
        prev = [p for p in prev if m.t-p.t <= 57600]
        near = [p for p in prev if p.close(m)][-3:]
        prev.append(m)
        if len(near) != 3:
            continue
        gaps = [b.t-a.t for a, b in zip(near, near[1:]+[m])]
        period = median(gaps)
        if all(4800 <= g <= 19200 and abs(g-period)*100 <= 12*period for g in gaps):
            yield History(m, tuple(p.t-m.t for p in near), period, (m.db-near[0].db)/3)


def link(left, right, offset):
    for a in left:
        if 10*FS <= a.anchor.t < 175*FS:
            for b in right:
                if abs(b.anchor.t-a.anchor.t-offset) <= 2*FS and all(
                        abs(x-y) <= 128 for x, y in zip(a.before, b.before)):
                    yield a, b


def follow(h, marks):
    t = h.anchor.t
    i = bisect_right(marks, t, key=lambda m: m.t)
    j = bisect_left(marks, t+3*FS, key=lambda m: m.t)
    strong, weak, other = [], [], []
    for m in marks[i:j]:
        if m.close(h.anchor):
            (strong if m.db >= 18 else weak).append(m.t-t)
        elif m.db >= 18:
            other.append(m.t-t)
    first, second = [[v for v in strong if 20*abs(v-n*h.period) <= 3*n*h.period]
                     for n in (1, 2)]
    best = min(first, key=lambda v: abs(v-h.period), default=None)
    return best, second, weak, other


def decision(day, pair, stations):
    a, b = pair
    row = dict(day=day, t384=a.anchor.t, t705=b.anchor.t+325*FS)
    for rule, x, y in zip(RULES, a.levels(), b.levels()):
        row[rule] = 384 if x <= y else 705
    readings = [follow(h, m) for h, m in zip(pair, stations)]
    u, v = readings[0][0], readings[1][0]
    row.update(dt384=u, dt705=v, loss='neither' if u and v else 'both',
               weak=None, early=None, late=None, flank=None, collision=None)
    if bool(u) != bool(v):
        lost = int(bool(u))
        row['loss'] = str(DEVICES[lost])
        dt = u or v
        _, _, weak, other = readings[lost]
        for field, shift in zip(('weak', 'early', 'late'), SHIFTS):
            errors = [w-dt-shift for w in weak if abs(w-dt-shift) <= 96]
            row[field] = min(errors, key=abs, default=None)
        row['flank'] = int(any(abs(x-y) <= 128 for x in readings[0][1] for y in readings[1][1]))
        row['collision'] = int(any(abs(x-dt) <= 128 for x in other))
    return row


def summarize(rows):
    counts = Counter(r['loss'] for r in rows)
    single = [r for r in rows if r['loss'].isdigit()]
    hits = [sum(str(r[k]) == r['loss'] for r in single) for k in RULES]
    scores = [(2*n-len(single))/len(rows) for n in hits] if rows else []
    print(len(rows), *(counts[k] for k in ('neither', 'both', '384', '705')), 'hits', *hits)
    return scores


def report(rows, scores):
    print('all', end=' ')
    summarize(rows)
    print('mean trend last reverse')
    for drop in ['none', *scores]:
        kept = [v for k, v in scores.items() if k != drop and v]
        print('omit', drop, *(f'{mean(col):+.6f}' for col in zip(*kept)))
    single = [r for r in rows if r['loss'].isdigit()]
    for k in RULES[1:]:
        diff = [r for r in single if r['trend'] != r[k]]
        print('trend wins vs', k, sum(str(r['trend']) == r['loss'] for r in diff), '/', len(diff))
    print('collisions', sum(r['collision'] for r in single))
    for tol in (96, 32):
        for flank in (False, True):
            hits = [sum(r[k] is not None and abs(r[k]) <= tol and (not flank or r['flank'])
                        for r in single) for k in ('weak', 'early', 'late')]
            print('samples', tol, 'flank', flank, 'real early late', *hits)


def main(data, out):
    out.mkdir(exist_ok=True, parents=True)
    pins = (HERE / 'pcm.sha256').read_text().splitlines()
    rows, scores = [], {}
    for day, left, right in pairs():
        raw, stations, runs = [], [], []
        for name, length in [(left, 180), (right, 191)]:
            path = data / (name+'.pcm')
            assert f'{digest(path.read_bytes())}  {path.name}' in pins
            x = np.fromfile(path, dtype='<i4').reshape(length*FS, 4)/2**31
            raw.append(x)
            marks = pick(x)
            stations.append(marks)
            runs.append(list(histories(marks)))
            with (out / (name+'.csv')).open('w') as f:
                csv.writer(f).writerows((m.t, m.db, *m.delays) for m in marks)
            print(name, 'usable strong regular', len(marks), sum(m.db >= 18 for m in marks), len(runs[-1]))
        offset = (6 if right.endswith('56Z') else 4)*FS
        links = list(link(*runs, offset))
        if links:
            cuts = [list(histories(pick(x[:h.anchor.t+128]))) for x, h in zip(raw, links[0])]
            assert links[0] in list(link(*cuts, offset))
            print('prefix ok, repeated anchors', *(len(links)-len(set(col)) for col in zip(*links)))
        daily = [decision(day, pair, stations) for pair in links]
        print(day, 'N no-loss both-lost 384-lost 705-lost', end=' ')
        scores[day] = summarize(daily)
        rows.extend(daily)
    report(rows, scores)
    if rows:
        with (out / 'decisions.csv').open('w') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
