"""Same-animal measurement audit. See two-depth-plan.md for the fixed rules."""

import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from math import inf
from pathlib import Path
from statistics import mean, median

import numpy as np
import rdata

SHA = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
MINUTE = 600  # integer tenths of seconds
HORIZON = 15
MARGIN = 3 * MINUTE


@dataclass(frozen=True)
class Sample:
    row: int
    time: int
    depth: float


@dataclass(frozen=True)
class Event:
    row: int
    time: int
    interior: bool
    shallow: tuple

    @property
    def count(self):
        return sum(self.shallow)

    @property
    def returned(self):
        return any(not a and b for a, b in zip(self.shallow, self.shallow[1:]))

    @property
    def departure(self):
        if self.returned or len(self.shallow) != HORIZON:
            raise ValueError('No simple exit interval')
        left = self.time + self.count * MINUTE
        return left, inf if self.count == HORIZON else left + MINUTE


def load(folder):
    path = folder / 'S160W' / 'Supplementary_data.Rdata'
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError(f'Check {path.name}')
    obj = rdata.read_rda(path)
    m = obj['mtab']
    tags = {}
    for name in ('248a', '248b', '250a', '250b'):
        pick = (m.ind == 'sw19_' + name).to_numpy(dtype=bool)
        block = m[pick].sort_values('datetime')
        ticks = block.datetime.to_numpy(dtype=float)*10
        depth = block.depth_first.to_numpy(dtype=float, na_value=np.nan)
        if (not len(block) or not block.index.is_unique or not np.isfinite(depth).all()
                or not np.all(ticks == np.rint(ticks)) or not np.all(np.diff(ticks) == MINUTE)):
            raise ValueError(f'Check rows or clock for {name}')
        tags[name] = [Sample(int(i), int(t), float(z)) for i, t, z in zip(block.index, ticks, depth)]
        masks = [int(np.count_nonzero(np.asarray(obj['fitBool_'+k])[pick]))
                 for k in ('baseline', 'exposures')]
        print(name, len(block), 'rows, baseline/exposures', *masks)
    return tags


def detect(samples, low, high, threshold):
    armed = False
    for i, sample in enumerate(samples):
        if sample.depth >= 100:
            armed = True
        elif armed and sample.depth <= threshold:
            armed = False
            interior = low+MARGIN <= sample.time <= high-MARGIN-HORIZON*MINUTE
            follow = samples[i+1:i+1+HORIZON]
            yield Event(sample.row, sample.time, interior,
                        tuple(s.depth <= threshold for s in follow))


def nearest(t, times):
    """Unique nearest index, with no arbitrary resolution of ties."""
    j = int(np.searchsorted(times, t))
    candidates = [i for i in (j-1, j) if 0 <= i < len(times)]
    order = sorted((abs(int(times[i])-t), i) for i in candidates)
    if not order or (len(order) == 2 and order[0][0] == order[1][0]):
        return None
    return order[0][1]


def depth_summary(a, b):
    clock = np.array([s.time for s in b])
    pairs = []
    for sample in a:
        j = nearest(sample.time, clock)
        if j is None:
            raise ValueError(f'No unique nearest reading for {sample.row}')
        pairs.append((sample, b[j]))
    gap = [abs(x.depth-y.depth) for x, y in pairs]
    print('nearest readings', len(gap), 'reuse', len(gap)-len({y.row for _, y in pairs}),
          'equal', gap.count(0), 'median gap', round(median(gap), 4))
    sync = [(x, y) for x, y in pairs if x.time == y.time]
    print('shared depth values', len({s.depth for s in a} & {s.depth for s in b}))
    for j, (x, y) in enumerate(sync):
        if (x.depth <= 10) != (y.depth <= 10):
            print('10 m conflict and neighbors, row pair and rounded depths')
            for u, v in sync[max(j-1, 0):j+2]:
                print(u.row, v.row, round(u.depth, 3), round(v.depth, 3))
    for threshold in (10, 5, 20):
        opposite = [(x.row, y.row) for x, y in sync
                    if (x.depth <= threshold) != (y.depth <= threshold)]
        print('sync threshold', threshold, len(sync), 'opposite', len(opposite), opposite)


def matches(events, other):
    out = {}
    times = [e.time for e in other]
    for e in events:
        closest = nearest(e.time, times)
        if closest is not None and abs(other[closest].time-e.time) <= MARGIN:
            out[e.row] = other[closest]
        elif closest is None and any(abs(t-e.time) <= MARGIN for t in times):
            print('tie', e.row)
    return out


def compatible(t, u):
    # Two half-open crossing brackets (t - one minute, t] and (u - one minute, u].
    return abs(u-t) < MINUTE


def direction(label, events, other, used):
    inside = [e for e in events if e.interior]
    print(label, 'starts', len(events), 'interior', len(inside), 'edge excluded',
          [e.row for e in events if not e.interior and e.row not in used],
          'unpaired interior', [e.row for e in inside if e.row not in used])
    hits = [sum(any(compatible(e.time, f.time+shift*MINUTE) for f in other) for e in inside)
            for shift in (0, -1, 1, -5, 5)]
    misses = [e.row for e in inside if not any(compatible(e.time, f.time) for f in other)]
    print(label, 'hits at 0,-1,+1,-5,+5 minutes', hits, 'misses at zero', misses)


def offset_window(first, second):
    """Open interval of shifts added to second that permit a common instant."""
    return first[0]-second[1], first[1]-second[0]


def report_offsets(label, windows):
    if not windows:
        print(label, 'no matched brackets')
        return
    lo = max(x for x, _ in windows)
    hi = min(y for _, y in windows)
    print(label, 'open offset bounds (s)', lo/10, hi/10,
          'admissible at -1,0,1 s', [lo < offset < hi for offset in (-10, 0, 10)])


def pair_rows(name, threshold, a, b):
    forward, back = matches(a, b), matches(b, a)
    rows, windows = [], []
    for x in a:
        y = forward.get(x.row)
        if y is None or back.get(y.row) != x or not (x.interior or y.interior):
            continue
        if min(len(x.shallow), len(y.shallow)) != HORIZON:
            raise ValueError('Incomplete follow-up despite margin')
        entry = compatible(x.time, y.time)
        windows.append(offset_window((x.time-MINUTE, x.time), (y.time-MINUTE, y.time)))
        if not (x.returned or y.returned):
            windows.append(offset_window(x.departure, y.departure))
        exit_ok = None
        if entry and not (x.returned or y.returned):
            left, right = x.departure, y.departure
            exit_ok = int(max(left[0], right[0]) < min(left[1], right[1]))
        rows.append(dict(pair=name, limit=threshold, a=x.row, b=y.row,
                         inside_a=int(x.interior), inside_b=int(y.interior),
                         seconds=(y.time-x.time)/10, entry=int(entry),
                         count_a=x.count, count_b=y.count, difference=abs(y.count-x.count),
                         return_a=int(x.returned), return_b=int(y.returned), exit_ok=exit_ok))
    direction('a', a, b, {r['a'] for r in rows})
    direction('b', b, a, {r['b'] for r in rows})
    return rows, windows


def summary(label, rows):
    if not rows:
        print(label, 'no pairs')
        return
    exits = [r['exit_ok'] for r in rows if r['exit_ok'] is not None]
    error = [r['difference'] for r in rows]
    print(label, len(rows), 'same time', sum(r['seconds'] == 0 for r in rows),
          'compatible entry', sum(r['entry'] for r in rows), 'exit', sum(exits), 'of', len(exits),
          'counts exact', error.count(0), 'within one', sum(g <= 1 for g in error),
          'MAE', round(mean(error), 5), 'maximum', max(error),
          'censored a/b', *(sum(r[k] == HORIZON for r in rows) for k in ('count_a', 'count_b')),
          'returns a/b', *(sum(r[k] for r in rows) for k in ('return_a', 'return_b')))
    if len(rows) > 1:
        for metric in ('entry', 'exit_ok', 'difference'):
            omitted = []
            for r in rows:
                values = [p[metric] for p in rows if p is not r and p[metric] is not None]
                if values:
                    omitted.append(mean(values))
            if omitted:
                print('omit one', metric, round(min(omitted), 5), round(max(omitted), 5))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('--details', type=Path)
    args = p.parse_args()
    tags = load(args.folder)
    results = []
    for name in ('248', '250'):
        both = [tags[name+s] for s in 'ab']
        low = max(x[0].time for x in both)
        high = min(x[-1].time for x in both)
        a, b = [[s for s in tag if low <= s.time <= high] for tag in both]
        print('deployment', name, 'overlap seconds', (high-low)/10, 'samples', len(a), len(b))
        depth_summary(a, b)
        depth_summary(b, a)
        all_windows = []
        for threshold in (10, 5, 20):
            print('deployment', name, 'limit', threshold)
            rows, windows = pair_rows(name, threshold,
                                      list(detect(a, low, high, threshold)),
                                      list(detect(b, low, high, threshold)))
            report_offsets(threshold, windows)
            all_windows.extend(windows)
            summary('main', rows)
            summary('both interior', [r for r in rows if r['inside_a'] and r['inside_b']])
            print('rows a b offset_s entry counts_a_b returns_a_b exit')
            for r in rows:
                print(*(r[k] for k in ('a', 'b', 'seconds', 'entry', 'count_a', 'count_b',
                                      'return_a', 'return_b', 'exit_ok')))
            results.extend(rows)
        report_offsets('across limits', all_windows)
    if args.details and results:
        with args.details.open('x', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=results[0], delimiter='\t')
            writer.writeheader()
            writer.writerows(results)


if __name__ == '__main__':
    main()
