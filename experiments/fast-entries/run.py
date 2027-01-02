"""An audit of changes into the 10i label; no role is assumed to identify a listener."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from hashlib import file_digest
from pathlib import Path
from statistics import median

from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'tools')]
import s06
from pressure import omit_incomplete, pressure
from recount import recount

ROSTER = {'sw'+s: f'G{i}' for i, tags in enumerate((
    '106a', '114b 100b 133a 134a', '119b 078a 085a 090b 091b 097a', '061b', '103a', '115b'), 1)
    for s in tags.split()}
FAST = '10i'
TOL = .1 + 1e-12


def checked(path, expected):
    with path.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(f'Unexpected version of {path.name}')
    return path


def table(path, expected):
    with checked(path, expected).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def inputs(retag, dialogues, folder):
    raw = dict(enumerate(table(retag, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'), 2))
    original = table(dialogues, '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    special = {}
    for i in (360, 702, 2332, 3813):
        c = original[i-2]
        distance = {j: abs(float(c['TsTo'])-float(r['TsTo'])) for j, r in raw.items()
                    if c['REC'][:6] == r['Tag'] and c['nClicks'] == r['nClicks']
                    and float(c['ICI1']) == float(r['ICI1'])}
        exact = [j for j, dt in distance.items() if not dt]
        matches = exact if len(exact) == 1 else [j for j, dt in distance.items() if dt < .05]
        print('S01', i, 'role', c['Whale'], 'S19A candidates (line, offset magnitude)',
              [(j, distance[j]) for j in matches])
        if len(matches) == 1:
            special[matches[0]] = i
    flags = {}
    for rel, digest in [('tools/shared-clicks.csv', '6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2'),
                        ('tools/coda-pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')]:
        for r in table(ROOT / rel, digest):
            if r['table'] != 'S19A':
                continue
            pair = int(r['line']), int(r['other_line'])
            if rel.endswith('shared-clicks.csv') or all(raw[i]['Focal'] == '1.0' for i in pair):
                flags.update(dict.fromkeys(pair, Path(rel).stem))
    for r in table(HERE.parent/'s19a-rows/rows.csv', 'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494'):
        flags[int(r['line'])] = 'repair'
    src = HERE.parent/'behaviour-labels'
    limits = {r['tag']: (float(r['on_whale_s']), float(r['off_whale_s']))
              for r in table(src/'deployments.csv', 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')}
    sensors = {}
    manifest = checked(src/'inputs.sha256', '81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f')
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        full = name.split('prh')[0]
        tag = 'sw'+full[5:]
        if tag in ROSTER:
            m = loadmat(checked(folder/name, digest), variable_names=['p', 'fs'], squeeze_me=True)
            lo, hi = limits[full]
            sensors[tag] = (m['p'].ravel(), float(m['fs']), lo, min(hi, s06.END.get(full, hi)),
                            s06.FAULTS.get(full, ()))
    assert sensors.keys() == ROSTER.keys()
    return raw, special, flags, sensors, original


@dataclass(slots=True)
class Call:
    line: int
    tag: str
    group: str
    role: str
    form: str
    t: float
    end: float
    gaps: tuple
    pulse: tuple
    bad: str
    piece: tuple = ()


@dataclass(frozen=True, slots=True)
class Comparison:
    a: Call
    p: Call
    b: Call | None
    kind: str
    status: str
    overlap: bool
    stable: bool
    intervene: Call | None
    fast_between: bool


def streams(raw, flags, sensors):
    blocks = defaultdict(list)
    for i, r in raw.items():
        tag = r['Tag']
        if tag not in ROSTER:
            continue
        role = r['Whale']
        form = r['guy_coda_type'].strip()
        t = float(r['TsTo'])
        end = t+float(r['Duration'])
        n = int(r['nClicks'])
        lo, hi = sensors[tag][2:4]
        gaps = tuple(float(v) if (v := r[f'ICI{k}'].strip()) not in ('', 'NA') else 0.
                     for k in range(1, min(n, 41)))
        pulse = tuple(x for k in range(1, 41) if (v := r[f'IPI{k}'].strip()) not in ('', 'NA')
                      and (x := float(v)) > 0 and x != 65535)
        bad = flags.get(i, '')
        if not (r['REC'] and r['Bout'] and form) or 'NOISE' in form.upper():
            bad = 'label'
        elif r['Focal'] != ('1.0' if role == '1' else '0.0'):
            bad = 'role'
        elif not 3 <= n <= 41 or not all(.015 <= x <= .6 for x in gaps):
            bad = 'gaps'
        elif t < lo or end > hi:
            bad = 'wear'
        split = int(t >= 15000) + int(t >= 24000) if tag == 'sw061b' else 0
        blocks[tag, r['REC'], r['Bout'], split].append(Call(
            i, tag, ROSTER[tag], role, form, t, end, gaps, pulse, bad))
    pieces = []
    for key, block in sorted(blocks.items()):
        block.sort(key=lambda c: (c.t, c.line))
        ties = Counter(c.t for c in block)
        for i, c in enumerate(block):
            if i == 0 or c.t-block[i-1].t > 20:
                pieces.append([])
            c.piece = (*key, len(pieces))
            if ties[c.t] > 1:
                c.bad = 'tie'
            pieces[-1].append(c)
    return pieces


def source(p, a, b):
    if min(len(c.pulse) for c in (p, a)) < 3:
        return 'missing PA', False
    x, y = median(p.pulse), median(a.pulse)
    if abs(x-y) > TOL:
        return 'mixed PA', False
    if a.role == '1':
        return 'wearer consistent', False
    if b is None:
        return 'no anchor', False
    if len(b.pulse) < 3:
        return 'missing B', False
    z = median(b.pulse)
    if min(abs(x-z), abs(y-z)) <= TOL:
        return 'conflicting', False
    for k, c in enumerate((p, a, b)):
        if len(c.pulse) == 3:
            return 'separated', False
        values = [x, y, z]
        for j in range(len(c.pulse)):
            values[k] = median(c.pulse[:j]+c.pulse[j+1:])
            u, v, w = values
            if abs(u-v) > TOL or min(abs(u-w), abs(v-w)) <= TOL:
                return 'separated', False
    return 'separated', True


def history(p, t):
    if p is None:
        return 'absent'
    if p.bad:
        return 'flagged'
    if p.t < t-30:
        return 'old'
    if p.end >= t:
        return 'unfinished'
    return 'continuation' if p.form == FAST else 'entry'


def rebuild(pieces):
    rows, kinds, first = [], {}, Counter()
    for seq in pieces:
        previous = {}
        fast = [c for c in seq if c.form == FAST]
        starter = next((c for c in fast if not c.bad), None)
        if starter:
            first['unresolved' if starter is not fast[0] else starter.role] += 1
        for a in seq:
            p = previous.get(a.role)
            b = previous.get('1') if a.role != '1' else None
            previous[a.role] = a
            if a.bad:
                continue
            label = history(p, a.t)
            if a.form == FAST:
                kinds[a.line] = label
            if label != 'entry':
                continue
            if b and (b.bad or b.t < a.t-30 or b.end >= a.t):
                b = None
            inter = [c for c in seq if c.role != a.role and p.t < c.t < a.t]
            overlap = any(c.line != a.line and c.t <= a.end and c.end >= a.t for c in seq)
            status, stable = source(p, a, b)
            kind = 'entry' if a.form == FAST else 'control' if a.form == p.form else 'other'
            rows.append(Comparison(a, p, b, kind, status, overlap, stable, inter[-1] if inter else None,
                                   any(c.form == FAST for c in inter)))
    print('First clean 10i per piece (role)', first.total(), dict(first))
    return rows, kinds


def show(rows, kinds, pieces, special):
    all_calls = [c for seq in pieces for c in seq]
    fast = [c for c in all_calls if c.form == FAST]
    clean = [c for c in fast if not c.bad]
    print('Roster', len(all_calls), 'pieces', len(pieces), 'clean calls', sum(not c.bad for c in all_calls),
          '10i', len(fast), '10i exclusions', dict(Counter(c.bad for c in fast if c.bad)))
    print('10i breakdown (role 1, outside)')
    for name in ('all', *sorted(ROSTER)):
        calls = [c for c in clean if name == 'all' or c.tag == name]
        print(name, len(calls), 'pieces', len({c.piece for c in calls}),
              *(dict(Counter(kinds[c.line] for c in calls if (c.role == '1') == focal)) for focal in (True, False)))
    for label, sample in [('10i', clean), ('other', [c for c in all_calls if not c.bad and c.form != FAST])]:
        counts = [len(c.gaps)+1 for c in sample]
        print(label, len(sample), 'clicks min/median/max', min(counts), median(counts), max(counts),
              'median duration', f'{median(c.end-c.t for c in sample):.6f}',
              'creak definition', sum(sum(g < .1 for g in c.gaps) > 2 for c in sample))
    for i, origin in special.items():
        c = next(c for c in all_calls if c.line == i)
        print('S01', origin, 'S19A', i, c.tag, 'role', c.role, c.form, 'n', len(c.gaps)+1,
              'start/end', f'{c.t:.6f}', f'{c.end:.6f}', c.bad or kinds.get(i, 'not 10i'))
    print('All next starts with valid ordinary P:', dict(Counter(r.kind for r in rows)))
    for kind in ('entry', 'control'):
        sample = [r for r in rows if r.kind == kind]
        print(kind, dict(Counter(r.status for r in sample)), 'stable', sum(r.stable for r in sample),
              'overlap', sum(r.overlap for r in sample))
    print('Entry tag A(role) P:form latest-other:form prior10i B PA/B medians ms status stable overlap')
    for r in rows:
        if r.kind != 'entry':
            continue
        q = r.intervene
        print(r.a.tag, f'{r.a.line}({r.a.role})', f'{r.p.line}:{r.p.form}',
              f'{q.line}:{q.form}' if q else '-', int(r.fast_between), r.b.line if r.b else '-',
              *(f'{median(c.pulse):.4f}' if c and len(c.pulse)>=3 else '-' for c in (r.p, r.a, r.b)),
              r.status, int(r.stable), int(r.overlap))
    print('10i/all next starts: intervening different role, none; same pair after 1+1+3 P')
    for name, targets in [('all', rows), ('outside four', [r for r in rows if r.a.line not in special]),
                          *((tag, [r for r in rows if r.a.tag == tag]) for tag in sorted(ROSTER))]:
        def frac(intervene, common):
            ss = [r for r in targets if bool(r.intervene) == intervene and (not common or r.p.form == '1+1+3')]
            return f'{sum(r.kind == "entry" for r in ss)}/{len(ss)}'
        print(name, *(frac(x, y) for y in (False, True) for x in (True, False)))


def prefix(row, lag):
    times = list(accumulate((Decimal(row[f'ICI{k}']) for k in range(1, int(row['nClicks']))),
                            initial=Decimal(0)))
    return (len(times), sum(t < lag for t in times), sum(t < lag + Decimal('.1') for t in times),
            lag-times[-1], times[-1]-Decimal(row['Duration']))


def timing(pieces, rows, raw, original):
    def key(r):
        return r.get('Tag', r['REC'][:6]), Decimal(r['TsTo']), Decimal(r['ICI1']), int(r['nClicks'])

    index = defaultdict(list)
    for i, record in enumerate(original, 2):
        index[key(record)].append(i)
    seqs = {seq[0].piece: seq for seq in pieces}
    print('Timing: A B B-status onset-lag n before before+100ms margin sum-minus-duration (seconds); S01 A B check')
    for r in rows:
        a = r.a
        if r.kind != 'entry' or a.role == '1':
            continue
        b = next((c for c in seqs[a.piece] if c.role == '1' and a.t < c.t <= a.end+5), None)
        if b is None:
            print(a.line, 'no listed wearer start in window')
            continue
        x, y = raw[a.line], raw[b.line]
        lag = Decimal(y['TsTo'])-Decimal(x['TsTo'])
        values = prefix(x, lag)
        left, right = index[key(x)], index[key(y)]
        print(a.line, b.line, b.bad or 'ok', f'{lag:.7f}', *values[:3], f'{values[3]:.9f}',
              f'{values[4]:.9g}', left, right, end=' ')
        if len(left) != 1 or len(right) != 1:
            print('nonunique or absent')
            continue
        u, v = original[left[0]-2], original[right[0]-2]
        if (u['Whale'], v['Whale']) != (a.role, b.role):
            print('role conflict')
            continue
        # Independently sum every prefix of S01 from scratch, starting from the recorder clock.
        d = float(v['TsTo'])-float(u['TsTo'])
        marks = [sum(float(u[f'ICI{j}']) for j in range(1, k+1)) for k in range(int(u['nClicks']))]
        before = sum(t < d for t in marks)
        stress = sum(t < d+.1 for t in marks)
        error = d-marks[-1]-float(values[3])
        print('S01', before, stress, 'margin-difference', f'{error:+.9f}',
              'same' if (before, stress) == values[1:3] and abs(error) < 1e-9 else 'differs')


def boundaries():
    p = Call(1, 'sw061b', 'G4', '2', 'X', 1., 2., (), (3.,)*4, '')
    a = Call(2, 'sw061b', 'G4', '2', FAST, 31., 32., (), (3.1,)*4, '')
    b = Call(3, 'sw061b', 'G4', '1', 'X', 20., 21., (), (4.,)*4, '')
    assert history(p, 31.) == 'entry' and history(p, 31.001) == 'old'
    assert history(p, 2.) == 'unfinished' and history(a, 33.) == 'continuation'
    assert source(p, a, b) == ('separated', True)
    b.pulse = (3.2,)*4
    assert source(p, a, b) == ('conflicting', False)
    p.bad = 'bad mark'
    assert history(p, 31.) == 'flagged'
    marks = {'nClicks': '3', 'ICI1': '.1', 'ICI2': '.1', 'Duration': '.2'}
    assert prefix(marks, Decimal('.1'))[:3] == (3, 1, 2)


def main(retag, dialogues, sensors):
    boundaries()
    raw, special, flags, data, original = inputs(retag, dialogues, sensors)
    print('Raw S19A', len(raw), '10i by tag (duplicate views possible)',
          dict(Counter(r['Tag'] for r in raw.values() if r['guy_coda_type'].strip() == FAST)))
    pieces = streams(raw, flags, data)
    rows, kinds = rebuild(pieces)
    recount(pieces, raw, rows, kinds)
    print('Independent clocks, transitions and pulse separation agree')
    show(rows, kinds, pieces, special)
    pressure(rows, set(special), data)
    timing(pieces, rows, raw, original)
    omit_incomplete(rows, data, {52, 129})


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ('retag', 'dialogues', 'sensors'):
        cli.add_argument(name, type=Path)
    main(**vars(cli.parse_args()))
