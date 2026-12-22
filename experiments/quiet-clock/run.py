"""Alignment of two gap edges and a prospective timing calculation on marked series."""
import argparse
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path
from statistics import fmean, median

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'onset-order'))
from score import DEV, MS, read

SEC = 1000 * MS
CAP = 12 * SEC
CLOSE = 250 * MS


def may(root):
    data = {}
    manifest = Path(__file__).parents[1] / 'inputs.sha256'
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith('S04/'):
            continue
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (not set(sheet.col_values(1)[1:]) <= {0, 1}
                or path.stem in {'sw140b_Coda_27', 'sw143a_Coda_8'}):
            print('omit', path.stem, sheet.nrows-1)
            continue
        data[path.stem] = {}
        for k in range(1, sheet.nrows):
            row = sheet.row_values(k)
            t = tuple(round(x*SEC) for x in row[4:] if x != '')
            assert len(t) == row[0] and list(t) == sorted(set(t))
            data[path.stem][k+1] = int(row[1]), t
    return data


@dataclass(frozen=True)
class Gap:
    row: int
    back: int  # return row
    start: int
    end: int
    resume: int

    @property
    def length(self):
        return self.resume - self.end


def inventory(track, counts):
    out = {}
    freq = Counter(x[0] for _, x in track)
    for k, ((i, x), (j, y)) in enumerate(zip(track, track[1:])):
        if freq[x[0]] + freq[y[0]] > 2 or x[-1] >= y[0] or any(
                z[-1] >= x[0] for _, z in track[:k]):
            counts['ambiguous'] += 1
        elif y[0]-x[-1] > CAP:
            counts['long'] += 1
        else:
            out[i] = Gap(i, j, x[0], x[-1], y[0])
    counts['kept'] += len(out)
    return out


def slide(a, b, minimum):
    # Either edge. With A fixed, B's left edge can range from
    # minimum - length(B) to length(A) - minimum. Reflection swaps edges.
    l, r = a.length-minimum, b.length-minimum
    return (min(l, CLOSE)+min(r, CLOSE))/(l+r) if l+r else 1.


def replace(a, b, donors, minimum, ending):
    votes, alternatives = [], 0
    for other in donors:
        end = a.start + other.end - other.start if ending else a.end
        ret = a.resume if ending else a.start + other.resume - other.start
        if ret-end > CAP or min(ret, b.resume)-max(end, b.end) < minimum:
            continue
        alternatives += (end, ret) != (a.end, a.resume)
        votes.append(abs(end-b.end if ending else ret-b.resume) <= CLOSE)
    return fmean(votes), alternatives


def edge(a, b, left, right, minimum):
    values = []
    for ending in (True, False):
        x, n = replace(a, b, left, minimum, ending)
        y, m = replace(b, a, right, minimum, ending)
        distance = abs(a.end-b.end if ending else a.resume-b.resume)
        values.extend([int(distance <= CLOSE), (x+y)/2, int(n+m == 0)])
    return (*values, slide(a, b, minimum))


def prefix(track, t):
    seen = [(i, x) for i, x in track if x[0] <= t]
    if len(seen) < 2:
        return
    (p, z), (i, x) = seen[-2:]
    period = x[0]-z[0]
    if not 1500*MS <= period <= 8*SEC or any(
            u[0] == z[0] for _, u in seen[:-2]):
        return
    if any(x[0] <= v <= t for _, u in seen[:-1] for v in u):
        return
    return i, p, x[0], max(v for v in x if v <= t), period


def beat(origin, period, t):
    return origin + ((t-origin)//period+1)*period


def predict(left, right, t, wait):
    a, b = prefix(left, t), prefix(right, t)
    if not a or not b or abs(a[2]-b[2]) > 1500*MS or max(a[3], b[3])+wait != t:
        return
    phase, period = (a[2]+b[2])/2, (a[4]+b[4])/2
    clocks = [(beat(r[2], r[4], t), beat(r[2], period, t),
               beat(phase, r[4], t), beat(phase, period, t)) for r in (a, b)]
    return a[:2], b[:2], clocks, int(phase+period <= t)


def issue(left, right, ga, gb, wait, counts):
    # Every mark can start a timer. A newer mark cancels it.
    times = sorted({v for _, x in left+right for v in x})
    for k, v in enumerate(times):
        t = v+wait
        if k+1 < len(times) and times[k+1] <= t:
            continue
        guess = predict(left, right, t, wait)
        if guess is None:
            counts['no history or alignment'] += 1
            continue
        masked = [[(i, tuple(y for y in x if y <= t)) for i, x in track if x[0] <= t]
                  for track in (left, right)]
        assert guess == predict(*masked, t, wait)
        (i, p), (j, q), clocks, passed = guess
        a, b = ga.get(i), gb.get(j)
        if not a or not b or max(a.end, b.end) > t or min(a.resume, b.resume) <= t:
            counts['censored'] += 1
            continue
        counts['scored'] += 1
        actual = (a.resume, b.resume)
        errors = tuple(fmean(abs(u-v)/MS for u, v in zip(pred, actual))
                       for pred in zip(*clocks))
        yield (p, i, a.back, q, j, b.back, t), errors, passed, tuple((v-t)/MS for v in actual)


def collect(data, shift=0, details=False):
    members = set()
    edges, forecasts = defaultdict(list), defaultdict(list)
    tally = defaultdict(Counter)
    for rec, rows in sorted(data.items()):
        d = rec[2:5]
        tracks = defaultdict(list)
        for i, (label, xs) in rows.items():
            tracks[label].append((i, tuple(v + shift*(label != 1) for v in xs)))
        gaps = {}
        for role, track in tracks.items():
            track.sort(key=lambda r: (r[1][0], r[0]))
            gaps[role] = inventory(track, tally['gaps'])
        for x, y in combinations(sorted(tracks), 2):
            key = rec, x, y
            ga, gb = gaps[x], gaps[y]
            for a, b in product(ga.values(), gb.values()):
                overlap = min(a.resume, b.resume)-max(a.end, b.end)
                if overlap < SEC:
                    continue
                values = edge(a, b, ga.values(), gb.values(), SEC)
                members.add((*key, a.row, a.back, b.row, b.back))
                edges['all', d].append(values)
                if len(tracks) == 2:
                    edges['two', d].append(values)
                if all(abs(u-v) > 2*MS for i in (a.row, a.back) for j in (b.row, b.back)
                       for u in rows[i][1] for v in rows[j][1]):
                    edges['far', d].append(values)
                if overlap >= 2*SEC:
                    edges['long', d].append(edge(a, b, ga.values(), gb.values(), 2*SEC))
                if details:
                    print('edge', *key, a.row, a.back, b.row, b.back, overlap/SEC,
                          (a.end-b.end)/MS, (a.resume-b.resume)/MS, *values)
            for wait in (2, 4):
                for loc, errors, passed, targets in issue(
                        tracks[x], tracks[y], ga, gb, wait*SEC, tally[wait]):
                    members.add((*key, wait, *loc[:-1]))
                    forecasts[wait, d].append((errors, passed, targets, key+loc))
    print('clock ms', shift/MS, dict(tally))
    return edges, forecasts, members


def average(rows):
    return tuple(map(fmean, zip(*rows)))


def show(label, values):
    print(label, *(round(v, 6) for v in values))


def report(edges, forecasts, ref, full, details):
    days = sorted({d for _, d in edges} | {d for _, d in forecasts})
    drops = [()] + ([(d,) for d in days]+[('078', '085')] if full and len(days) > 2 else [])
    for omit in drops:
        suffix = ' omit '+'+'.join(omit) if omit else ''
        for group in (['all', 'long', 'two', 'far'] if full and not omit else ['all']):
            daily = []
            total = Counter()
            for d in days:
                rows = edges.get((group, d))
                if d in omit or not rows:
                    continue
                daily.append(average(rows))
                total.update(n=len(rows), end=sum(r[0] for r in rows), start=sum(r[3] for r in rows),
                             fixedE=sum(r[2] for r in rows), fixedS=sum(r[5] for r in rows))
                if full and not omit and group == 'all':
                    show(f'edges {d} {len(rows)}', daily[-1])
            if daily:
                show(f'{group}{suffix} {len(daily)}d {dict(total)}', average(daily))
        for w in ([2, 4] if full and not omit else [2]):
            daily, n, passed = [], 0, 0
            for d in days:
                rows = forecasts.get((w, d))
                if d in omit or not rows:
                    continue
                source = forecasts if ref is None else ref
                train = [v for (wait, day), examples in source.items()
                         if wait == w and day not in omit and (ref is not None or day != d)
                         for _, _, targets, _ in examples for v in targets]
                if not train:
                    print('no median', w, d, len(rows))
                    continue
                delay = median(train)
                scores = []
                for errors, late, targets, key in rows:
                    scores.append((*errors, fmean(abs(v-delay) for v in targets)))
                    passed += late
                    if details and not omit:
                        print('beat', w, *key, late, *targets, delay, *scores[-1])
                n += len(rows)
                daily.append(average(scores))
                if full and not omit:
                    show(f'clock{w} {d} {len(rows)}', daily[-1])
            if daily:
                show(f'wait{w}{suffix} {len(daily)}d n={n} passed={passed}', average(daily))


def diagnostic(data, edges, forecasts, training):
    print('both edges', sum(row[0]*row[3] for (g, _), cases in edges.items()
                            if g == 'all' for row in cases))
    def periods(key):
        rec, _, _, p, i, _, q, j, _, t = key
        for old, current in ((p, i), (q, j)):
            start = data[rec][current][1][0]
            yield start, start-data[rec][old][1][0], t

    if training is None:
        return median(period for (w, _), cases in forecasts.items() if w == 2
                      for *_, key in cases for _, period, _ in periods(key))
    for (w, day), cases in forecasts.items():
        if w == 2:
            errors = [abs((beat(start, (period+training)/2, t)-t)/MS - actual)
                      for _, _, targets, key in cases
                      for (start, period, t), actual in zip(periods(key), targets)]
            show('median pace '+day, (training/SEC, fmean(errors)))


def panel(name, data, ref=None, training=None):
    print(name, len(data), sum(map(len, data.values())))
    edges, forecasts, members = collect(data, details=args.details)
    report(edges, forecasts, ref, True, args.details)
    for shift in (-2*MS, 2*MS):
        e, f, changed = collect(data, shift)
        print('membership changes', len(members ^ changed))
        report(e, f, ref, False, False)
    return forecasts, diagnostic(data, edges, forecasts, training)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    root = args.root
    dev, pace = panel('S01', read(root/'dialogues.csv', DEV))
    panel('103a', read(root/'roles.csv', ['103a']), dev, pace)
    panel('May', may(root), dev, pace)
    alt = read(root/'roles.csv', DEV, retagged=True, collapse_zeros=True)
    for rec in ('sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'):
        print('omit', rec, len(alt.pop(rec)))
    panel('alternate', alt)
