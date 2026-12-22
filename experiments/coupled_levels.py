"""Alternating intervals and received levels across two worksheet tracks."""
import argparse
import subprocess
from collections import Counter, defaultdict, namedtuple
from itertools import combinations
from hashlib import file_digest
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
Pulse = namedtuple('Pulse', 'level rough')


def files(root):
    paths = {}
    for manifest in ('inputs.sha256', 'may-audio.sha256'):
        for line in (HERE / manifest).read_text().splitlines():
            digest, name = line.split()
            if name.startswith('S04/'):
                path = root / name
                with path.open('rb') as f:
                    if file_digest(f, 'sha256').hexdigest() != digest:
                        raise ValueError(name)
                paths.setdefault(path.stem, {})[path.suffix] = path
    assert len(paths) == 27
    for name, pair in sorted(paths.items()):
        sheet = xlrd.open_workbook(str(pair['.xls'])).sheet_by_index(0)
        rows = {}
        for i in range(1, sheet.nrows):
            marks = [round(t*60000) for t in sheet.row_values(i)[4:] if t != '']
            if not marks or any(b <= a for a, b in zip(marks, marks[1:])):
                raise ValueError((name, i+1))
            rows[i+1] = marks
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(pair['.flac']),
                                       '-f', 's16le', '-'])
        roles = {k: sheet.cell_value(k-1, 1) for k in rows}
        yield name, rows, roles, np.frombuffer(raw, '<i2').astype(float)


def pulse(audio, t):
    if t < 180 or t+180 >= len(audio):
        return None
    region = audio[t-120:t+121]
    dev = abs(region - region.mean())
    center = t - 120 + dev.argmax()
    x = audio[center-60:center+61]
    x = x - x.mean()
    if not x.any():
        return None
    x /= np.linalg.norm(x)
    return Pulse(20*np.log10(dev.max()), np.sum(np.diff(x)**2))


Interval = namedtuple('Interval', 't u start stop change drift')


def intervals(row, pulses):
    out = []
    for t, u in zip(row, row[1:]):
        a, b = pulses.get(t), pulses.get(u)
        if a and b and u-t <= 36000:
            out.append(Interval(t, u, a.level, b.level, b.level-a.level, b.rough-a.rough))
    return out


def match(x, y):
    return .5 if x*y == 0 else int(x*y > 0)


def tests(first, second, examples):
    points = []
    scores = defaultdict(list)
    for left, right in [(first, second), (second, first)]:
        joins = [(a, b) for a in left for b in right if a.t < b.t < a.u < b.u]
        for a, b in joins:
            # At the third timestamp A ends. B provides the held-out fourth level.
            predictions = [.75*b.start+.25*a.stop, b.start, .75*b.start+.25*a.start]
            points.append((a.stop-b.start, b.stop-b.start))
            scores[3].append([abs(p-b.stop) for p in predictions])
            others = [z for _, z in joins if z.t != b.t]
            if others:
                scores[1].append([match(a.change, b.change),
                                  np.mean([match(a.change, z.change) for z in others])])
            opposed = [z for z in others if z.change*a.change < 0]
            if a.change*b.change < 0 and opposed:
                scores[2].append([match(a.drift, b.drift),
                                  np.mean([match(a.drift, z.drift) for z in opposed])])
    examples.extend((x, y, 1/len(points)) for x, y in points)
    return scores


def summarize(label, h, rows):
    if not rows:
        print(label, h, 0)
        return
    counts = Counter(k[0] for k in rows)
    print(label, h, len(counts), len(rows), sum(r[4] for r in rows),
          *np.round(np.mean([r[5] for r in rows], axis=0), 5))


def best(examples):
    delta, target, weight = np.array(examples).T
    points = [0., 1.]
    points.extend(y/x for x, y in zip(delta, target) if x != 0 and 0 < y/x < 1)

    def loss(z):
        return abs(z*delta-target) @ weight/weight.sum()

    value, step = min((loss(z), z) for z in points)
    gradient = np.where(target == 0, abs(delta), -np.sign(target)*delta)
    return step, value, loss(0), gradient @ weight/weight.sum()


def bound(day, examples):
    rows = {k: v for k, v in examples.items() if k.startswith(day) and v}
    if not rows:
        return
    all_joins = [join for group in rows.values() for join in group]
    step, value, base, slope = best(all_joins)
    losses, weights = [], []
    for v in rows.values():
        losses.append(best(v)[1])
        weights.append(sum(x[2] for x in v))
    separate = np.average(losses, weights=weights)
    print('bound', day, 'step loss hold slope by_file', *np.round([step, value, base, slope, separate], 6),
          'max gain %', *np.round(100*(1-np.array([value, separate])/base), 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    scores, examples = defaultdict(list), defaultdict(list)
    print('H1 level matched shifted | H2 roughness matched shifted | H3 dB current hold past')
    for name, rows, roles, audio in files(args.root):
        times = np.array([t for row in rows.values() for t in row])
        pulses = {t: pulse(audio, t) for t in times if np.count_nonzero(abs(times-t) <= 360) == 1}
        gaps = {i: intervals(row, pulses) for i, row in rows.items() if len(row) >= 4}
        print('coverage', name, len(rows), len(gaps), len(times),
              sum(p is not None for p in pulses.values()), sum(map(len, gaps.values())))
        for i, j in combinations(gaps, 2):
            opposite = {roles[i], roles[j]} == {0, 1}
            for h, joins in tests(gaps[i], gaps[j], examples[name]).items():
                s = np.mean(joins, axis=0)
                scores[h].append((name, i, j, opposite, len(joins), s))
                if args.details:
                    print('pair', h, name, i, j, int(opposite), len(joins), *np.round(s, 5))
    for day in ('sw140', 'sw143'):
        bound(day, examples)
    for h in range(1, 4):
        for day in ('sw140', 'sw143'):
            group = [r for r in scores[h] if r[0].startswith(day)]
            summarize(day, h, group)
            if group:
                largest = Counter(r[0] for r in group).most_common(1)[0][0]
                summarize('omit '+largest, h, [r for r in group if r[0] != largest])
                summarize('opposite', h, [r for r in group if r[3]])
                for name in sorted(set(r[0] for r in group)):
                    summarize(name, h, [r for r in group if r[0] == name])


if __name__ == '__main__':
    main()
