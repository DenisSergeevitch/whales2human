"""Transfer from the Irish pass to the 19 July 2007 CODA display."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from itertools import groupby
from pathlib import Path
import re
from statistics import median
import sys

import numpy as np
from pypdf import PdfReader


def drawing(path):
    digest = '43736efb51c1cddfaed64354206fc61ae5f10ff1b74d1f7f102f9ecd092d9dfd'
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    raw = PdfReader(path).pages[5].get_contents().get_data()
    page = raw.decode('latin1').replace('\r', '')
    # Right extreme then top extreme in the first of four cubic segments.
    circles = re.findall(r'([.\d ]+) rg\nn\n([.\d ]+) m\n([.\d ]+) c\n'
                         r'(?:[.\d ]+ c\n){3}h\nf\*', page)
    groups = []
    for color, run in groupby(circles, lambda row: row[0]):
        groups.append((color, [(float(top.split()[-2]), float(right.split()[1]))
                               for _, right, top in run]))
    assert len(circles) == 2986 and len(groups) == 13
    # Retain stroked vertices separately. Chunks repeat their joint.
    paths = re.findall(r'([.\d ]+) RG\n0.12 w\nn\n(?:[.\d ]+ re\nW n\nn\n)?'
                       r'([.\d ]+ m\n(?:[.\d ]+ l\n){3,})S', page)
    runs = []
    for color, lines in paths:
        xy = [tuple(map(float, s.split()[:2])) for s in lines.splitlines()]
        if xy[0][1] < 590 or color == '1 1 1':
            continue
        if runs and runs[-1][0] == color:
            assert xy[0] == runs[-1][1][-1]
            runs[-1][1].extend(xy[1:])
        else:
            runs.append((color, xy))
    black, trace = runs.pop()
    assert black == '0 0 0' and len(runs) == len(groups)
    marks, lines = {}, {}
    for i, ((c, a), (d, b)) in enumerate(zip(groups, runs), 1):
        assert c == d and len(a) == len(b)
        print('run', i, c, len(a), len(set(a)), len(set(x for x, _ in a)))
        marks[i], lines[i] = a, b
    offsets = Counter((round(x-u, 2), round(y-v, 2)) for i in marks
                      for (x, y), (u, v) in zip(marks[i], lines[i]))
    print('offsets', len(trace), offsets.most_common())
    return marks, lines, trace


def axes(x, y):
    return (x-119.16)*3500/372.36, (764-y)*180/166.09


def bins(runs, dt=0, da=0, votes=False):
    for track, xy in runs.items():
        groups = defaultdict(lambda: defaultdict(list))
        for x, y in xy:
            t, a = axes(x, y)
            if 0 <= t+dt < 3300:
                groups[int((t+dt)//15)][t+dt].append(a+da)
        obs = {}
        for j, cols in groups.items():
            if len(cols) < 4:
                continue
            values = [(t, v) for t, rows in cols.items()
                      for v in (rows if votes else [median(rows)])]
            t, a = map(median, zip(*values))
            if 10 <= a <= 170:
                obs[j] = t, a
        yield track, obs


def angle(points, t):
    x, y = np.array(points).T
    c = 1/np.tan(np.radians(y))
    z = x-x.mean()
    slope = (z @ (c-c.mean())) / (z @ z)
    return float(np.degrees(np.arctan2(1, c.mean()+slope*(t-x.mean()))))


@dataclass
class Case:
    j: int
    b: int
    a: int
    line: float
    last: float
    db: float
    da: float
    actual: float

    def forecast(self):
        h = self.line+self.db/2
        return [self.line, self.last, h, h+.25*self.db, h+.25*self.da, h-.25*self.da]


def issues(obs, count, separation):
    for j in range(8, 218):
        current = {i: track[j] for i, track in obs.items() if j in track}
        count['absent'] += len(obs)-len(current)
        valid = {}
        for b, (t, y) in current.items():
            prev = [obs[b][k] for k in range(j-8, j) if k in obs[b]]
            if len(prev) < 4 or prev[-1][0]-prev[0][0] < 45:
                count['history'] += 1
            elif any(i != b and abs(y-w) < 5 for i, (_, w) in current.items()):
                count['crowded'] += 1
            else:
                change = min(4., max(-4., y-angle(prev, t)))
                valid[b] = y, change, angle(prev, 15*(j+2.5))
        for b, (y, db, pred) in valid.items():
            options = [(abs(y-v), i) for i, (v, _, _) in valid.items()
                       if abs(y-v) >= separation]
            if not options:
                count['alone'] += 1
                continue
            _, a = min(options)
            target = obs[b].get(j+2)
            count['scored' if target else 'missing'] += 1
            yield Case(j, b, a, pred, y, db, valid[a][1], target[1] if target else np.nan)


def analyze(name, runs, trace=None, separation=15, **select):
    obs = dict(bins(runs, **select))
    count = Counter()
    rows = list(issues(obs, count, separation))
    assert sum(count.values()) == 210*len(obs)
    print('screen', name, sum(map(len, obs.values())), dict(count))
    if not count['scored']:
        return
    ok = [r for r in rows if np.isfinite(r.actual)]
    y = np.array([r.actual for r in rows])
    f = np.array([r.forecast() for r in rows])
    mask = np.isfinite(y)
    err = np.abs(f[mask]-y[mask, None])
    win = err[:, 3]-err[:, 4]
    print('score', name, len(rows), len(ok), *np.round(err.mean(0), 6))
    for k in (3, 2):
        limit = np.abs(f[~mask, k]-f[~mask, 4]).sum()
        delta = err[:, k]-err[:, 4]
        print('gain', name, k, round(delta.mean(), 7),
              *np.round((delta.sum()+np.array([-limit, limit]))/len(rows), 7),
              sum(delta > 1e-10), sum(delta < -1e-10))
    if trace is None:
        return
    for r in rows:
        print('issue', r.b, r.a, r.j, *np.round([r.line, r.last, r.db, r.da, r.actual], 8))
    rng = np.random.default_rng(432)
    null = np.zeros(999)
    for label in ('run', 'block'):
        g = np.array([r.b if label == 'run' else r.j//44 for r in ok])
        for k in sorted(set(g)):
            pick = g == k
            print('by', label, k, sum(pick), *np.round(err[pick, 3:5].mean(0), 6),
                  round(win[pick].mean(), 6),
                  round(win[~pick].mean(), 6) if (~pick).any() else '-')
            if label == 'run':
                own = f[mask][pick, 2]-y[mask][pick]
                moves = f[mask][pick, 4]-f[mask][pick, 2]
                gains = [err[pick, 3].sum()-abs(own+np.roll(moves, i)).sum()
                         for i in range(len(own))]
                null += rng.choice(gains[1:] or gains, size=len(null))
    print('shift', (1+sum(null >= win.sum()-1e-10))/1000)
    # Unlabeled trace. Use rightmost vertex strictly before each boundary.
    t, z = np.array([axes(x, y) for x, y in trace]).T
    assert np.all(np.diff(t) >= 0)
    j = np.array([r.j for r in rows])
    k = np.searchsorted(t, (j+1)*15)-1
    h = np.searchsorted(t, j*15)-1
    db = [r.db for r in rows]
    print('trace', len(db), *np.corrcoef([db, z[k], z[k]-z[h]])[0, 1:])


if __name__ == '__main__':
    marks, lines, trace = drawing(Path(sys.argv[1]))
    analyze('primary', marks, trace)
    analyze('lines', lines)
    analyze('joined', {**{k: v for k, v in marks.items() if k != 12},
                       10: marks[10]+marks[12]})
    analyze('neither', {k: v for k, v in marks.items() if k not in (10, 12)})
    analyze('votes', marks, votes=True)
    for delta in [-1, 1]:
        analyze('time'+str(delta), marks, dt=delta*2)
        analyze('angle'+str(delta), marks, da=delta*.2)
    analyze('apart', marks, separation=30)
