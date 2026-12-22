"""T-1361. Regular openings and pitch matching on paired tags."""
from collections import Counter, defaultdict
import csv
from itertools import accumulate
from math import floor
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired_swing import PAIRS, Tag, markers, match


def regular(mark):
    x, y = mark.gaps[:2]
    return int(abs(x-y) <= .1*(x+y))


def crowded(mark, events):
    return any(line != mark.line and abs(t-u) <= .003
               for t in accumulate(mark.gaps, initial=mark.start)
               for u, line in events if mark.start-.003 <= u <= mark.end+.003)


def angle(x, i):
    return float(np.degrees(x[i-9:i+1, 1].mean()))


def predict(x, y, i, j):
    a, b = angle(x, i), angle(y, j)
    history = b + .25*(b-angle(y, j-40))
    return a, b, history, .8*history+.2*a


def covered(x, start, end):
    return 0 <= start <= end < len(x) and np.isfinite(x[start:end+1, :2]).all()


def cases(data, shift=0, tight=False):
    for day, links in data.items():
        count = Counter()
        last = defaultdict(lambda: -np.inf)
        for a, b, x, y, residual, clash in sorted(links, key=lambda v: v[1].end):
            if tight and residual > .1:
                count['loose'] += 1
                continue
            s = floor(10*a.start)
            t = floor(10*(b.start+shift))
            i, j = s-10, floor(10*(b.end+1+shift))
            flag = regular(b)
            if not covered(x, s-100, i) or not covered(y, t-100, j):
                count['history'] += 1
                continue
            if b.end-last[b.rec[:6]] < 4:
                count['thin'] += 1
                continue
            last[b.rec[:6]] = b.end
            p = predict(x, y, i, j)
            assert p == predict(x[:i+1], y[:j+1], i, j)
            if not covered(y, j+1, j+40):
                count['lost', flag] += 1
                continue
            count['kept', flag] += 1
            _, _, old, moved = predict(x, y, s-50, t-50)
            yield dict(day=day, a=a.line, b=b.line, tag=b.rec[:6], flag=flag,
                       clash=int(clash), agree=int(flag == regular(a)), residual=residual,
                       caller=p[0], hold=p[1], history=p[2], always=p[3],
                       cue=p[3] if flag else p[2], level=(1-.2*flag)*p[2],
                       target=angle(y, j+40), prior=angle(y, t-10),
                       old=old, backward=moved if flag else old)
        print(day, count)


def summary(rows, label):
    groups = defaultdict(list)
    for row in rows:
        groups[row['tag']].append(row)
    for group in groups.values():
        for i, row in enumerate(group):
            row['rotate'] = row['always'] if group[i-1]['flag'] else row['history']
    dates = []
    for day in sorted({r['day'] for r in rows}):
        g = [r for r in rows if r['day'] == day]
        e = np.array([[abs(r['target']-r[k]) for k in
                       ('history','cue','hold','always','level','rotate')] +
                      [abs(r['prior']-r[k]) for k in ('old','backward')] for r in g])
        dates.append(e.mean(axis=0))
        if label == 'main':
            print(day, len(g), sum(r['flag'] for r in g), sum(e[:,1]<e[:,0]),
                  sum(r['clash'] for r in g), sum(r['agree'] for r in g), dates[-1].round(5))
    if len(dates) != 4:
        print(label, 'missing dates', len(dates))
        return
    units = np.array([dates[0], dates[1], np.mean(dates[2:], axis=0)])
    print(label, len(rows), units.mean(axis=0).round(6))
    if label == 'main':
        for i in range(3):
            print('omit', i, np.delete(units, i, axis=0).mean(axis=0)[:2].round(6))


def prepare(root):
    tags = markers(root)
    events = {tag: [(t,m.line) for m in seq for t in accumulate(m.gaps, initial=m.start)]
              for tag, seq in tags.items()}
    data = defaultdict(list)
    for left, right, offset in PAIRS:
        xs, ys = tags[left[3:]], tags[right[3:]]
        links = match(xs, ys, offset, left)
        if not links:
            continue
        x, y = Tag(root, left, xs).x, Tag(root, right, ys).x
        for a, b in links:
            residual = max(abs(b.start-a.start-offset), abs(b.end-a.end-offset))
            clash = crowded(a, events[left[3:]]) or crowded(b, events[right[3:]])
            pair = (a,b,x,y) if a.role == 'A' else (b,a,y,x)
            data[left].append((*pair, residual, clash))
    return data


if __name__ == '__main__':
    data = prepare(Path(sys.argv[1]))
    rows = list(cases(data))
    summary(rows, 'main')
    with open(sys.argv[2], 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    summary([r for r in rows if not r['clash']], 'clear')
    summary(list(cases(data, tight=True)), 'tight')
    for shift in (-1,1):
        other = list(cases(data, shift))
        summary(other, str(shift))
        wins = lambda g: {r['b'] for r in g if abs(r['cue']-r['target']) < abs(r['history']-r['target'])}
        print('changed wins', sorted(wins(rows)^wins(other)))
