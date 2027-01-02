"""One observation per opening. The scorer sees neither final labels nor durations."""

import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from math import floor, log1p
from pathlib import Path

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as base
from bearings import audit
from check_four import recount
from odds import ceiling, compare, report

S = 1_000_000_000
PROMPTS = {52, 129, 356, 695, 1044, 1056, 1061, 1065, 1067, 1210, 2298, 2547, 3906}


@dataclass(frozen=True, slots=True)
class Mark:
    line: int
    role: str | None
    clicks: tuple

    @property
    def t(self):
        return self.clicks[0]


@dataclass(frozen=True, slots=True)
class Trial:
    group: str
    piece: tuple
    a: Mark
    fast: bool
    b: int | None
    history: tuple
    concurrent: bool
    edge: bool

    @property
    def key(self):
        return self.piece[0], self.a.line

    @property
    def interior(self):
        return not self.edge and not self.concurrent


def streams(raw, may):
    groups = defaultdict(list)
    for i, row in raw.items():
        name = row['Tag']
        if name not in base.ROSTER:
            continue
        role = row['Whale']
        if row['Focal'] != ('1.0' if role == '1' else '0.0'):
            role = None
        t = round(float(row['TsTo']) * S)
        epoch = bisect_right((15000*S, 24000*S), t) if name == 'sw061b' else 0
        times = [t]
        for k in range(1, min(int(row['nClicks']), 41)):
            v = row[f'ICI{k}'].strip()
            if v in ('', 'NA') or float(v) <= 0:
                break
            times.append(times[-1] + round(float(v)*S))
        groups[name, row['REC'], row['Bout'], epoch].append(Mark(i, role, tuple(times)))
    print('S19A: total / roster / outside / wearer / other')
    rows = [a for g in groups.values() for a in g]
    print(len(raw), len(rows), sum(a.role not in (None, '1') for a in rows),
          sum(a.role == '1' for a in rows), sum(a.role is None for a in rows))
    manifest = base.checked(HERE.parent/'inputs.sha256',
                            'a5ac70a7d170560b7b7ffa17e479515363461c64238eccfc7d166a0eb38af30d')
    counts = Counter()
    for line in manifest.read_text().splitlines():
        if not line.endswith('.xls'):
            continue
        pin, path = line.split()
        if not path.startswith('S04/'):
            continue
        file = base.checked(may/Path(path).name, pin)
        sheet = xlrd.open_workbook(str(file)).sheet_by_index(0)
        counts['sheets'] += 1
        for i in range(1, sheet.nrows):
            count, role = sheet.row_values(i, 0, 2)
            if not count:
                continue
            counts['rows'] += 1
            if file.stem in ('sw140b_Coda_27', 'sw143a_Coda_8'):
                counts['disputed'] += 1
            elif role == '':
                counts['no role'] += 1
            else:
                times = tuple(round(v*S) for v in sheet.row_values(i, 4, 4+int(count)))
                counts['wearer' if role == 1 else 'outside'] += 1
                groups[file.stem, '', '', 0].append(Mark(i+1, str(int(role)), times))
    print('S04:', dict(counts))
    assert counts['sheets'] == 27
    for key, block in sorted(groups.items()):
        start = 0
        block.sort(key=lambda c: (c.t, c.line))
        for j in range(1, len(block)+1):
            if j == len(block) or block[j].t - block[j-1].t > 20*S:
                yield (*key, start), block[start:j]
                start = j


def trials(piece, calls, counts, clock='four'):
    name = piece[0]
    group = base.ROSTER.get(name, 'M20' if name.startswith('sw140') else 'M23')
    bucket = counts['S19A' if group.startswith('G') else 'S04']
    bs = [c for c in calls if c.role == '1']
    starts = [c.t for c in bs]
    marks = sorted(t for c in bs for t in c.clicks)
    outside = [c for c in calls if c.role not in (None, '1')]
    other = [c.t for c in outside]
    for a in outside:
        gaps = [y-x for x, y in pairwise(a.clicks[:4])]
        if len(gaps) != 3 or min(gaps) < 15_000_000 or max(gaps) > 600_000_000:
            bucket['prefix unavailable'] += 1
            continue
        fast = max(gaps) < 100_000_000
        arm = 'fast' if fast else 'other'
        t, fourth = a.t, a.clicks[3]
        if clock == 'common' and fourth > t + 600_000_000:
            bucket['late fourth'] += 1
            continue
        issue = t + 600_000_000 if clock == 'common' else fourth
        concurrent = bisect_right(starts, issue) > bisect_left(starts, t)
        edge = calls[-1].t < issue + S
        if clock == 'before':
            if concurrent or edge or t-S < calls[0].t:
                continue
            issue = t-S
        j = bisect_right(starts, issue)
        b = bs[j].line if j < len(bs) and starts[j] <= issue + S else None
        status = 'concurrent' if concurrent else 'edge' if edge else 'interior'
        bucket[f'{arm} {status}'] += 1
        bucket[f'{arm} {status} hits'] += b is not None

        def recent(times, width):
            return bisect_right(times, issue) - bisect_right(times, issue-width)

        k = bisect_right(marks, issue)
        age = issue - starts[j-1] if j else 20*S
        last = issue - marks[k-1] if k else 20*S
        pace = starts[j-1] - starts[j-2] if j >= 2 else 20*S
        x = tuple(log1p(min(v/S, 20)) for v in (age, last, pace))
        for width in (5*S, 20*S):
            x += (recent(starts, width), recent(other, width) - (issue >= t))
        x += (recent(marks, S//4), recent(marks, S), min(20, (issue-calls[0].t)/S))
        if clock != 'before':
            x += ((fourth-t)/S,)
        yield Trial(group, piece, a, fast, b, x, concurrent, edge)


def motion(row, data):
    p, fs, lo, hi, faults = data[row.piece[0]]
    stop = row.a.t/S-2
    i, j = floor((stop-4)*fs), floor(stop*fs)
    if (0 <= i < j < len(p) and lo <= i/fs and stop <= hi-30
            and not any(i/fs <= right+1 and stop >= left-1 for left, right in faults)
            and np.isfinite(p[i:j+1]).all()):
        return float(p[j]), (float(p[j])-float(p[i]))*fs/(j-i)
    return None


def main(retag, dialogues, folder, may, stereo):
    raw, _, flags, sensors, _ = base.inputs(retag, dialogues, folder)
    pieces = list(streams(raw, may))

    def population(clock):
        counts = defaultdict(Counter)
        rows = [r for p, calls in pieces for r in trials(p, calls, counts, clock)]
        for name, count in counts.items():
            print(clock, name, dict(sorted(count.items())))
        return rows

    all_rows = population('four')
    primary = [r for r in all_rows if r.interior]
    expected = recount(raw, may)
    actual = {r.key: (r.fast, r.b) for r in primary}
    if actual != expected or len(actual) != len(primary):
        raise ValueError(sorted(actual.items() ^ expected.items(), key=str)[:10])
    print('Independent recount agrees:', len(actual), 'keys, fast bits, first B or none')
    for prefix in ('G', 'M'):
        for fast in (True, False):
            rows = [r for r in all_rows if r.group.startswith(prefix) and r.fast == fast and not r.concurrent]
            if rows:
                hits = sum(r.b is not None for r in rows)
                unknown = sum(r.edge and r.b is None for r in rows)
                print(prefix, 'fast' if fast else 'other', 'range with edges:',
                      f'{hits}..{hits+unknown}/{len(rows)}')
    first = compare('four', primary, detail=True)
    compare('including edges', [r for r in all_rows if not r.concurrent])
    compare('including concurrent', [r for r in all_rows if not r.edge])
    compare('at .600', [r for r in population('common') if r.interior])
    before = population('before')
    same = {r.key for r in before}
    compare('paired after', [r for r in primary if r.key in same])
    compare('paired before', before)
    compare('without sw140b', [r for r in primary if not r.piece[0].startswith('sw140b')])

    earlier = [r for r in primary if r.group.startswith('G')]
    compare('without prompts', [r for r in earlier if r.a.line not in PROMPTS])
    compare('without 10i', [r for r in earlier if raw[r.a.line]['guy_coda_type'].strip() != '10i'])
    bad = set(flags) | {52, 129}
    print('S19A flagged B hits:', sum(r.b in bad for r in earlier))
    clean = []
    for r in earlier:
        lo, hi = sensors[r.piece[0]][2:4]
        if r.a.line not in bad and lo <= r.a.t/S and r.a.clicks[3]/S+1 <= hi:
            clean.append(r)
    compare('screened A', clean)
    extra = {r.key: x for r in earlier if (x := motion(r, sensors)) is not None}
    covered = [r for r in earlier if r.key in extra]
    compare('pressure subset', covered)
    pressure = compare('plus depth/speed', covered, extra=extra)
    audit(raw, stereo, [(r.a.line, r.b, r.fast) for r in earlier if r.b is not None])

    print('Post hoc: four, then pressure')
    ceiling(primary, first)
    ceiling(covered, pressure)
    report(covered, np.array([int(r.b is not None) for r in covered]),
           np.array([r.fast for r in covered]), pressure, detail=True)
    print('Prompt: A first 3 gaps (ms) fast concurrent edge B in next second')
    prompts = {r.a.line: r for r in all_rows if r.group.startswith('G') and r.a.line in PROMPTS}
    for line in sorted(PROMPTS):
        r = prompts.get(line)
        if r is None:
            print(line, 'prefix unavailable')
        else:
            print(line, *(f'{(v-u)/1e6:.4f}' for u, v in pairwise(r.a.clicks[:4])),
                  int(r.fast), int(r.concurrent), int(r.edge), r.b or '-')


if __name__ == '__main__':
    if len(sys.argv) != 6:
        sys.exit('usage: early.py S19A.csv dialogues.csv S06 S04 S07')
    main(*map(Path, sys.argv[1:]))
