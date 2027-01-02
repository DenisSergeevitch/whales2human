"""T-5685. Only forecast decisions change. Loss arithmetic uses exact fractions."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = HERE.parent/'rise-clock'
MARCH = 'sw15_090'
STARTS = {MARCH+'a': 2922, MARCH+'b': 2778}


def verify(folder):
    for dest, name in [(ROOT, 'repo'), (folder, 'inputs')]:
        for line in (HERE/f'{name}.sha256').read_text().splitlines():
            digest, file = line.split()
            with (dest/file).open('rb') as f:
                if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                    raise ValueError('Check version of '+file)


def table(file):
    with file.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def rebuild(folder):
    verify(folder)
    sys.path.insert(0, str(PARENT))
    import clockdata
    import forecast

    _, samples, flow = clockdata.build(folder)
    rows = samples['main']
    _, p = forecast.predict(rows)
    cases = {(r[1], int(r[2])): r for line in (PARENT/'results.txt').read_text().splitlines()
             if line.startswith('case sw') for r in [line.split()]}
    assert len(rows) == len(cases) == 194
    # Group before any restriction so that deletions never join separate runs.
    data = {}
    for j, tick in enumerate(rows):
        tag, k = tick.tag, tick.i//100
        fields = cases.pop((tag, k))
        assert (int(fields[3]), int(fields[4]), int(fields[5])) == (tick.cue, tick.side, tick.low_gain)
        assert fields[7] == f'{p[j, 3]:.7f}'
        run = data[tag, k-1].run if (tag, k-1) in data else (tag, k)
        data[tag, k] = Case(run, tick.side == 1, tick.low_gain, int(tick.cue),
                            F(fields[7]), F(f'{p[j, 2]:.7f}'))
    print('clock', *(f'{n}={flow[n]}' for n in
                     ('grid', 'history', 'band', 'moving', 'main-inactive', 'main-lost-0', 'main-lost-1')))
    return data


@dataclass(frozen=True)
class Case:
    run: tuple
    y: int
    low: bool
    other: int
    B: F
    A: F


def marks(folder):
    csv_file, = [s.split()[1] for s in (HERE/'inputs.sha256').read_text().splitlines()
                 if s.endswith('.csv')]
    suspect = {int(r['line']) for r in table(HERE.parent/'s19a-rows/rows.csv')}
    by = defaultdict(list)
    for line, r in enumerate(table(folder/csv_file), 2):
        if line not in suspect and r['Focal'] and float(r['nClicks']) >= 3:
            end = float(r['TsTo'])+float(r['Duration'])
            by[r['Tag']].append((line, end, int(float(r['Focal']))))
    return by


def at(by, key, shift=0, skip=()):
    tag, k = key
    t = 10*k
    return {line: role for line, end, role in by['sw'+tag[5:]]
            if t-10 < end+shift <= t and line not in skip}


def flag(ends):
    return int(0 in ends.values())


def weights(keys):
    counts = Counter(t for t, k in keys)
    tags = Counter(t[:-1] for t in counts)
    return {key: F(1, len(tags)*tags[key[0][:-1]]*counts[key[0]]) for key in keys}


def shifts(keys, data, occupied, other):
    r, k = {}, {}
    mixed = []
    for run, group in groupby(sorted(keys), key=lambda x: data[x].run):
        group = list(group)
        u, m = sum(occupied[i] for i in group), sum(other[i] for i in group)
        assert 0 <= m <= u
        if 0 < m < u:
            mixed.append((run, len(group), u, m))
        for i in group:
            r[i] = F(m, len(group))
            k[i] = F(m, u) if occupied[i] else F(0)
    return r, k, mixed


def fmt(x):
    return f'{float(x):.8f}'


def compare(name, data, by, shift=0, skip=()):
    current = {i: at(by, i, shift, skip) for i in data}
    older = {i: flag(at(by, (i[0], i[1]-6), shift, skip)) for i in data}
    o = {i: flag(v) for i, v in current.items()}
    u = {i: int(bool(v)) for i, v in current.items()}
    if not shift and not skip:
        assert all(o[i] == data[i].other for i in data)
    r, k, mix = shifts(data, data, u, o)
    w = weights(data)
    print('support', name, len(data), sum(u.values()), sum(o.values()), sum(x.y for x in data.values()),
          len(mix), len({t[:-1] for (t, _), *_ in mix}), sum(n for _, n, _, _ in mix),
          sum(j for _, _, j, _ in mix), sum(o[i] != data[i].other for i in data))
    if name == 'all':
        for (tag, start), n, a, m in mix:
            print('mixed run', tag, start, n, a, m)
    for model in ('B', 'A'):
        p = {i: getattr(x, model) for i, x in data.items()}
        h = {i: (p[i]-x.y)**2 for i, x in data.items()}
        change = {i: (F(4, 5)*p[i]-x.y)**2-h[i] for i, x in data.items()}

        def score(schedule):
            return sum(w[i]*(h[i]+change[i]*schedule[i]) for i in data)

        fixed = {'H': dict.fromkeys(data, 0), 'E': dict.fromkeys(data, 1),
                 'L': older, 'U': u, 'O': o}
        vals = [score(z) for z in [*fixed.values(), r, k]]
        H, E, L, U, O, R, K = vals
        print('loss', model, name, *map(fmt, vals+[R-O, R-K, K-O, U-O]))
        if name != 'all':
            continue
        for what, z in fixed.items():
            counts = Counter((int(p[i]*(1-F(z[i], 5)) >= F(1, 2)), int(x.y))
                             for i, x in data.items())
            print('calls', model, what, *(counts[q] for q in ((1, 1), (1, 0), (0, 1), (0, 0))))
        for i in sorted(data):
            if u[i] != o[i] or k[i] != o[i]:
                print('effect', model, *i, int(data[i].y), u[i], o[i], f'{float(p[i]):.7f}',
                      fmt(w[i]*(k[i]-o[i])*change[i]), fmt(w[i]*(u[i]-o[i])*change[i]))


def paired(key):
    t, k = key
    return t in STARTS and 0 <= k-STARTS[t] < 7


def extrema(gains, edges, forced=()):
    """Include fixed wearer-only bins, then choose flexible ones with no edge inside."""
    left = sorted(i for i in gains if i[0].endswith('a'))
    right = sorted(set(gains)-set(left))
    for sign in (-1, 1):
        best, witness = None, None
        for bits in range(1 << len(left)):
            use = set(forced) | {i for j, i in enumerate(left) if bits >> j & 1}
            blocked = {b for a, b in edges if a in use}
            use.update(i for i in right if i not in blocked and sign*gains[i] > 0)
            value = sum((gains[i] for i in use), F(0))
            if best is None or sign*value > sign*best:
                best, witness = value, use
        yield best, sorted(witness)


def link_check(data, by):
    rows = [r for r in table(ROOT/'tools/coda-pairs.csv')
            if (r['table'], r['tag'], r['other_tag']) == ('S19A', 'sw090a', 'sw090b')]
    assert len(rows) == 256
    offsets = [float(r['other_tag_later_s']) for r in rows]
    overlaps = [max(0., 10-abs(1440+d)) for d in (min(offsets), max(offsets))]
    print('offsets and equal-rank overlaps (s)', *(f'{x:.6f}' for x in
          (min(offsets), max(offsets), *overlaps)))
    marks90 = {j: (tag, end, role) for tag in STARTS for j, end, role in by['sw'+tag[5:]]}
    group = {i: at(by, i) for i in data if paired(i)}
    where = {line: i for i in group for line in group[i]}
    for drop in (False, True):
        pairs = [(int(r['line']), int(r['other_line'])) for r in rows
                 if (not drop or int(r['part']) == 0)
                 and int(r['line']) in marks90 and int(r['other_line']) in marks90]
        linked = {j for pair in pairs for j in pair}
        print('links', 'full' if drop else 'all', len(pairs),
              'in-pair', sum(a in where and b in where for a, b in pairs))
        for i in sorted(group):
            print('views', *i, len(group[i]), 'unlinked', len(group[i].keys()-linked))
        for a, b in pairs:
            if a in where or b in where:
                print('match', where[a][1] if a in where else '-', where[b][1] if b in where else '-',
                      a, b, marks90[a][2], marks90[b][2])
    if len(linked) != 2*len(pairs):
        print('abstain, ambiguous full links')
        return
    for name in ('March31', 'two-runs'):
        sub = {i: x for i, x in data.items() if i[0] in STARTS and (name == 'March31' or paired(i))}
        w = weights(sub)
        bins = {i: at(by, i) for i in sub}
        # Only full links vary. A fixed other mark forces the bin on.
        candidate = {i for i, v in bins.items() if v and
                     all(j in linked or role for j, role in v.items())}
        # If every entry is fixed and credited to the wearer, U always
        # triggers here and O never does, whatever happens in linked bins.
        forced = {i for i in candidate if not bins[i].keys() & linked}
        pos = {j: i for i in candidate for j in bins[i]}
        edges = {(pos[a], pos[b]) for a, b in pairs if a in pos and b in pos}
        gains = {i: w[i]*((F(4, 5)*sub[i].A-sub[i].y)**2-(sub[i].A-sub[i].y)**2)
                 for i in candidate}
        print('bounds', name, len(sub), 'flexible', len(candidate-forced),
              'forced wearer-only', len(forced), 'conflicts', len(edges))
        for side, (value, use) in zip(('min', 'max'), extrema(gains, edges, forced)):
            print(side, name, fmt(value), 'wearer-only', *(f'{t}/{k}' for t, k in use))


def main(folder):
    data = rebuild(folder)
    by = marks(folder)
    skip = {int(r[c]) for r in table(ROOT/'tools/shared-clicks.csv') if r['table'] == 'S19A'
            for c in ('line', 'other_line')}
    print('support name ticks occupied other up mixed_runs mixed_dates mixed_ticks mixed_occupied O_changes')
    print('loss model name history always older any other R K R-O R-K K-O U-O')
    print('calls model trigger hits false_alarms misses correct_negatives')
    print('effect model tag tick up U O p weighted_K-O weighted_U-O')
    compare('all', data, by)
    for day in sorted({tag[:-1] for tag, k in data}):
        compare(day, {i: x for i, x in data.items() if i[0][:-1] == day}, by)
        compare('omit-'+day, {i: x for i, x in data.items() if i[0][:-1] != day}, by)
    compare('low', {i: x for i, x in data.items() if x.low}, by)
    compare('two-runs', {i: x for i, x in data.items() if paired(i)}, by)
    compare('drop-runs', {i: x for i, x in data.items() if not paired(i)}, by)
    compare('early', data, by, shift=-1)
    compare('late', data, by, shift=1)
    compare('clean', data, by, skip=skip)
    link_check(data, by)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
