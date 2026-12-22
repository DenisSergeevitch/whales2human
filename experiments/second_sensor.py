"""Check whether tag magnetometry corroborates a missed pitch cycle after a coda."""
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib
from itertools import accumulate
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfilt

HERE = Path(__file__).parent
EARLY = '106a 106b 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b'.split()
LATE = '091a 091b 097a 100a 100b 103a 115b 133a 134a'.split()
FLAGS = dict(zip('061b 078a 085a 090b 106a 106b 114b 119a 119b'.split(),
                 [26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620]))
TABLE = 'dswp-2014-2016-retagged-maor-2025.csv'


def inputs(root):
    pins = {}
    for manifest in ['inputs.sha256', 'recipient-pace.sha256']:
        for line in (HERE/manifest).read_text().splitlines():
            sha, path = line.split()
            if path.startswith('S06/sw') or path.endswith(TABLE):
                pins[Path(path).name] = sha

    def checked(name):
        p = root/name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == pins[name], name
        return p

    records = defaultdict(list)
    copies = defaultdict(list)
    clicks = defaultdict(list)
    suspect = set()
    with checked(TABLE).open() as source:
        for i, row in enumerate(csv.DictReader(source), 2):
            tag = row['Tag'][2:]
            origin = F(row['TsTo'])
            wearer = row['Focal'] == '1.0'
            n = int(row['nClicks'])
            gaps = [F(row[f'ICI{j}']) for j in range(1, min(n, 41))]
            end = origin+sum(gaps) if n <= 40 and all(v > 0 for v in gaps) else None
            clicks[tag].extend(accumulate((v for v in gaps if v > 0), initial=origin))
            for other, focal, line, intervals in copies[tag[:3], n]:
                if tag != other and (wearer or focal) and all(
                        abs(x-y) <= F(1, 500) for x, y in zip(gaps, intervals)):
                    suspect.update((i, line))
            copies[tag[:3], n].append((tag, wearer, i, gaps))
            records[tag].append((origin, i, end, wearer))
    print('outside', {tag: len(v) for tag, v in records.items() if tag not in EARLY+LATE},
          'flagged', len(suspect))
    files = {f[5:9]: f for f in pins if f.startswith('sw')}
    for tag in EARLY + (LATE if '--later' in sys.argv else []):
        path = checked(files[tag])
        m = loadmat(path, squeeze_me=True, variable_names=['p', 'pitch', 'M', 'fs'])
        yield tag, sorted(records[tag]), suspect, m, sorted(clicks[tag])


@dataclass
class Issue:
    tag: str
    i: int
    t: F
    k: int
    edge: int
    rate: int
    x: np.ndarray
    pitch: bool
    quiet: bool
    magnetic: object = None

    def outcome(self):
        return 'x' if self.magnetic is None else str(int(self.pitch))+str(int(self.magnetic))


class Clock:
    def __init__(self, tag, records, suspect, m, clicks):
        self.clicks = clicks
        self.tag, self.records, self.suspect = tag, records, suspect
        self.starts = [r[0] for r in records]
        self.fs = F(str(m['fs']))
        self.depth, self.angle, self.field = m['p'], m['pitch'], m['M']
        assert self.field.shape == (len(self.depth), 3)
        cols = np.column_stack((self.angle, self.field))
        sos = butter(2, [.10, .35], fs=float(self.fs), btype='bandpass', output='sos')
        signals = sosfilt(sos, np.where(np.isfinite(cols), cols, 0), axis=0)
        self.y, self.m = signals[:, 0], signals[:, 1:]
        self.up = np.flatnonzero((self.y[:-1] < 0) & (self.y[1:] >= 0)) + 1

    def assess(self, t, i, start, guard):
        fs, p = self.fs, self.depth
        k, ten = int(t*fs), int(10*fs)
        history = slice(k-3*ten+1, k+1)
        if k < 3*ten or k >= len(p) or not np.isfinite(p[history]+self.angle[history]).all():
            return 'sensor'
        if p[k] < 20:
            return 'shallow'
        u = self.up
        marks = u[bisect_right(u, k-3*ten):bisect_right(u, k)]
        if len(marks) < 4:
            return 'few'
        d = np.diff(marks)
        period = F(median(d.tolist()))
        cv = d.std()/d.mean()
        if not 3*fs <= period <= ten or cv > .25:
            return 'irregular'
        amp = np.degrees(np.mean(self.y[history]**2)**.5)
        if amp < 1:
            return 'weak'
        last = int(marks[-1])
        age = (t*fs-last)/period
        if age > F(3, 2):
            return 'interrupted'
        left, right = (bisect_right(self.starts, s) for s in (t-60, t))
        recent = self.records[left:right]
        if any(b and end and (end > t or (i and s >= start)) for s, j, end, b in recent):
            return 'wearer'
        if not i and any(end and end > t-10 for s, j, end, b in recent):
            return 'near'
        if any(end is None and s > t-30 for s, j, end, b in recent):
            return 'unknown'
        if any(j in self.suspect and end and end > t-30 for s, j, end, b in recent):
            return 'duplicate'
        if any(r[1] in self.suspect for r in self.records[right:bisect_right(self.starts, t+15)]):
            return 'future duplicate'
        deadline = last + (int(age)+F(3, 2))*period
        edge = int(deadline)
        if edge >= len(p) or not np.isfinite(p[k+1:edge+1]+self.angle[k+1:edge+1]).all():
            return 'end gap'
        if guard and deadline >= (FLAGS.get(self.tag, 10**8)-30)*fs:
            return 'release'
        speed = (p[k]-p[k-ten])/10
        x = [p[k]/100, speed/.5, np.degrees(self.angle[k-ten+1:k+1].mean())/20,
             float(period/fs), cv/.10, amp/2, float(age)*4, 0, float(t)/1800]
        quiet = bisect_right(self.clicks, t) == bisect_right(self.clicks, t-F(1, 2))
        delayed = bisect_right(u, edge) == bisect_right(u, k)
        return Issue(self.tag, i, t, k, edge, int(speed > .3)-int(speed < -.3),
                     np.array(x), delayed, quiet)

    def verify(self, r):
        k, ten = r.k, int(10*self.fs)
        if not np.isfinite(self.field[k-3*ten+1:r.edge+1]).all():
            return 'M gap'
        fit, test = slice(k-3*ten+1, k-ten+1), slice(k-ten+1, k+1)
        a = self.m[fit]
        gram = a.T @ a
        if np.trace(gram) == 0:
            return 'degenerate'
        beta = np.linalg.solve(gram+.01*np.trace(gram)*np.eye(3), a.T @ self.y[fit])
        den = np.linalg.norm(self.y[test])
        if den == 0:
            return 'degenerate'
        error = np.linalg.norm(self.m[test] @ beta-self.y[test])/den
        r.x[7] = error/.20
        if error > .60:
            return 'calibration'
        z = self.m[k:r.edge+1] @ beta
        r.magnetic = not np.any((z[:-1] < 0) & (z[1:] >= 0))
        return 'qualified'

    def sample(self, guard):
        candidates = sorted((end + F(guard, 2), i, start) for start, i, end, b in self.records
                            if not b and end)
        grid = range(0, int((len(self.depth)-1)/self.fs)+1, 10)
        keep = []
        for cue in [True, False]:
            exclusions, calibration = Counter(), Counter()
            pitch = []
            last = -100
            if cue:
                exclusions['unknown cue'] = sum(not b and not end for _, _, end, b in self.records)
            for t, i, start in (candidates if cue else ((F(v), 0, None) for v in grid)):
                r = self.assess(t, i, start, guard)
                if isinstance(r, str):
                    exclusions[r] += 1
                elif cue and t-last < 10:
                    exclusions['spacing'] += 1
                else:
                    last = t
                    pitch.append(r)
                    calibration[self.verify(r)] += 1
                    if r.magnetic is not None:
                        keep.append(r)
                    if cue:
                        print('cue', self.tag, guard, i, r.k, r.edge, int(r.pitch),
                              r.outcome(), round(r.x[7]*.2, 5), r.rate, int(r.quiet))
            total = len(pitch)+sum(exclusions.values())
            assert total == (sum(not b for _, _, _, b in self.records) if cue else len(grid))
            print('count', self.tag, guard, int(cue), total, len(pitch), sum(r.pitch for r in pitch),
                  dict(Counter(r.outcome() for r in pitch)), dict(calibration), dict(exclusions))
        return sorted(keep, key=lambda x: (x.t, x.i))


def matches(rows, past=False):
    for i, r in enumerate(rows):
        if not r.i:
            continue
        def distance(j):
            other = rows[j]
            return np.sum((other.x-r.x)**2), other.t
        available = [j for j, u in enumerate(rows) if not u.i and u.rate == r.rate and
                     (r.t-u.t if past else abs(r.t-u.t)) >= 60]
        if len(available) < 5:
            print('unmatched', r.tag, r.i, past, len(available))
            continue
        yield [i, *sorted(available, key=distance)[:5]]


def score(labels, idx):
    sub = labels[idx]
    return np.log(2)*sub[:, 0] - np.log1p(sub.mean(1))


def evaluate(sample, variant, transfer):
    results = defaultdict(list)
    rng = np.random.default_rng(427)
    for tag, rows in sample.items():
        labels = np.array([int(v.pitch and (v.magnetic or variant == 'pitch')) for v in rows])
        sets = [m for m in matches(rows, variant == 'earlier')
                if variant != 'quiet' or rows[m[0]].quiet]
        if not sets:
            print('empty', variant, tag)
            continue
        idx = np.array(sets)
        if variant == 'both':
            for m in sets:
                print('matched', tag, rows[m[0]].i, *(int(rows[j].t) for j in m[1:]),
                      *(rows[j].outcome() for j in m))
        total = labels[idx].sum(1)
        n = len(sets)
        stats = [n, sum((0 < total) & (total < 6)), labels[idx[:, 0]].sum(),
                 labels[idx[:, 1:]].sum(), len(set(idx[:, 1:].ravel()))]
        gains = [score(labels, idx).sum()]
        if transfer and variant == 'both':
            gains.extend(score(np.roll(labels, delta), idx).sum()
                         for delta in rng.integers(1, len(labels), size=999))
        results[tag[:3]].append(np.array(stats + gains))
    if not results:
        print('no scores', variant)
        return
    data = []
    for day, parts in results.items():
        line = np.sum(parts, axis=0)
        data.append(line)
        print('date', variant, day, *line[:5].astype(int), round(line[5]/line[0], 7))
    data = np.array(data)
    scores = data[:, 5:]/data[:, :1]
    means = scores.mean(0)
    print('summary', variant, *np.sum(data[:, :5], axis=0).astype(int),
          len(data), sum(scores[:, 0] > 0), round(means[0], 7))
    if len(scores) >= 2:
        leave = (scores[:, 0].sum()-scores[:, 0])/(len(scores)-1)
        print('omit', variant, min(leave), max(leave), leave[data[:, 0].argmax()])
    if len(means) > 1:
        print('rotation', np.quantile(means[1:], [0, .5, .95, 1]),
              (1+sum(means[1:] >= means[0]))/len(means))


if __name__ == '__main__':
    data = {}
    for arg in inputs(Path(sys.argv[1])):
        clock = Clock(*arg)
        clock.sample(0)
        data[clock.tag] = clock.sample(1)
    for tags in [EARLY] + ([LATE] if '--later' in sys.argv else []):
        for version in ('both', 'pitch', 'quiet', 'earlier'):
            evaluate({t: data[t] for t in tags}, version, tags == LATE)
