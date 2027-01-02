"""Retrospective matched changes in the wearer's absolute vertical speed."""

from collections import defaultdict
from itertools import product
from math import floor, fsum, isclose
from statistics import fmean
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np


class _Motion(NamedTuple):
    row: object
    depth: float
    older: float
    recent: float
    future: float | None

    @property
    def y(self):
        return None if self.future is None else abs(abs(self.future) - abs(self.recent))

    @property
    def z(self):
        return abs(abs(self.recent) - abs(self.older))


def _motion(row, sensor, shift):
    p, fs, lo, hi, faults = sensor
    t, end = row.a.t + shift, row.a.end + shift

    def covered(i, j, stop):
        # Protect both the nominal interval and the earlier floor sample.
        start = i / fs
        return (0 <= i < j < len(p) and lo <= start and stop <= hi - 30
                and not any(start <= right + 1 and stop >= left - 1 for left, right in faults)
                and np.isfinite(p[i:j + 1]).all())

    def slope(i, j):
        speed = (float(p[j]) - float(p[i])) / ((j - i) / fs)
        increments = fsum(float(p[k + 1]) - float(p[k]) for k in range(i, j))
        if not isclose(speed, increments * fs / (j - i), abs_tol=1e-12, rel_tol=1e-12):
            raise ArithmeticError((row.a.line, i, j, speed, increments))
        return speed

    a, b, c, d = (floor((t - s) * fs) for s in (11, 7, 6, 2))
    if not (a < b and c < d and covered(a, d, t - 2)):
        return None
    u, v = (floor((end + s) * fs) for s in (1, 5))
    future = slope(u, v) if covered(u, v, end + 5) else None
    return _Motion(row, float(p[d]), slope(a, b), slope(c, d), future)


def _key(r):
    return r.a.piece, r.a.role, r.p.form


def _match(entries, controls):
    # Entries are in tag/time/line order. Only history enters the choice.
    pool = defaultdict(list)
    for c in controls:
        pool[_key(c.row)].append(c)
    used = set()
    pairs, misses = [], []
    reasons = ('no piece/role/P-form control', 'shared A or P', 'onset gap', 'depth',
               'recent signed speed', 'control already used')
    for e in entries:
        r = e.row
        lines = (r.a.line, r.p.line)
        best, stage = None, 0
        for c in pool.get(_key(r), ()):
            s = c.row
            dt = abs(r.a.t - s.a.t)
            dd = abs(e.depth - c.depth)
            dv = abs(e.recent - c.recent)
            if s.a.line in lines or s.p.line in lines:
                stage = max(stage, 1)
            elif not 6 <= dt <= 120:
                stage = max(stage, 2)
            elif dd > 10:
                stage = max(stage, 3)
            elif dv > .15:
                stage = max(stage, 4)
            elif s.a.line in used:
                stage = 5
            else:
                rank = (dt / 120 + dd / 10 + dv / .15, s.a.line)
                if best is None or rank < best[0]:
                    best = rank, c
        if best is None:
            misses.append((e, reasons[stage]))
        else:
            used.add(best[1].row.a.line)
            pairs.append((e, best[1]))
    return pairs, misses


def _fmt(x):
    return 'NA' if x is None else f'{x:.6f}'


def _lines(lines):
    return ','.join(map(str, lines)) or '-'


def _groups(pairs):
    by_group = defaultdict(list)
    for e, c in pairs:
        if e.y is not None and c.y is not None:
            by_group[e.row.a.group].append((e.y - c.y, e.z - c.z))
    return {g: tuple(map(fmean, zip(*by_group[g]))) for g in sorted(by_group)}


def _summary(label, values):
    n = len(values)
    if not n:
        print(f'  {label}: no usable groups')
        return
    mean = fmean(values.values())
    flips = [fmean(s * v for s, v in zip(signs, values.values()))
             for signs in product((-1, 1), repeat=n)]
    upper = sum(x >= mean - 1e-12 for x in flips)
    print(f'  {label}: G={n} positive={sum(x > 0 for x in values.values())} '
          f'mean={_fmt(mean)} upper={upper}/{len(flips)} group:mean/drop')
    for g, value in values.items():
        drop = fmean(x for h, x in values.items() if h != g) if n > 1 else None
        print(f'    {g}:{_fmt(value)}/{_fmt(drop)}')
    print('    flips (- then +, last G varies fastest):', _lines(map(_fmt, flips)))


def _show(label, pairs):
    missing_e = sum(e.y is None for e, _ in pairs)
    missing_c = sum(c.y is None for _, c in pairs)
    complete = sum(e.y is not None and c.y is not None for e, c in pairs)
    print(f' {label}: pairs={len(pairs)} missing Y E/C={missing_e}/{missing_c} complete={complete}')
    for e, c in pairs:
        a, b = e.row.a, c.row.a
        dy = None if e.y is None or c.y is None else e.y - c.y
        print(f'  {a.group} {a.tag} A={a.line}/{b.line} P={e.row.p.line}/{c.row.p.line} '
              f'dt={a.t-b.t:.3f} depth_diff={e.depth-c.depth:.3f} pre_diff={e.recent-c.recent:.4f} '
              f'Y={_fmt(e.y)}/{_fmt(c.y)} dY={_fmt(dy)} '
              f'Z={_fmt(e.z)}/{_fmt(c.z)} dZ={_fmt(e.z-c.z)}')
    groups = _groups(pairs)
    for i, score in enumerate(('dY', 'dZ')):
        _summary(score, {g: values[i] for g, values in groups.items()})
    if complete < len(pairs):
        placebo = defaultdict(list)
        for e, c in pairs:
            placebo[e.row.a.group].append(e.z - c.z)
        _summary('dZ including missing follow-up', {g: fmean(placebo[g]) for g in sorted(placebo)})


def _compare(label, entries, controls):
    pairs, misses = _match(entries, controls)
    print(f' {label}: history E/C={len(entries)}/{len(controls)} '
          f'unmatched E={len(misses)} unused C={len(controls)-len(pairs)}')
    for e, reason in misses:
        print(f'  unmatched {e.row.a.line} Y={_fmt(e.y)} Z={_fmt(e.z)} last filter: {reason}')
    _show(label, pairs)
    return pairs


def _originals(rows, special, entries):
    by_line = {e.row.a.line: e for e in entries}
    names = {r.a.line: f'{r.kind} role={r.a.role}' for r in rows if r.a.line in special}
    for line in sorted(special):
        e = by_line.get(line)
        if e is None:
            print(' original', line, names.get(line, 'outside comparison rows'), 'no eligible history')
        else:
            print(f' original {line} depth={_fmt(e.depth)} older/recent/future='
                  f'{_fmt(e.older)}/{_fmt(e.recent)}/{_fmt(e.future)} Y={_fmt(e.y)} Z={_fmt(e.z)}')


def _sanity():
    # A reversal at equal magnitude ties the control; acceleration does not.
    p = np.arange(100) / 10
    sensor = p, 1., 0., 100., ()

    def sample(t):
        a = SimpleNamespace(t=t, end=t+1, line=t, piece=(), role='2', group='G1')
        return _motion(SimpleNamespace(a=a, p=SimpleNamespace(line=t-1, form='x')), sensor, 0)

    control = sample(15)
    for future, expected in ((-.1, 0.), (.3, .2)):
        p[41] = p[37] + 4 * future
        pairs, _ = _match([sample(35)], [control])
        dy, dz = _groups(pairs)['G1']
        assert isclose(dy, expected, abs_tol=1e-12) and abs(dz) < 1e-12


def omit_incomplete(rows, sensors, incomplete):
    # Rebuild the eligible pools without either incomplete row in a measured role.
    pools = {'entry': [], 'control': []}
    for r in sorted(rows, key=lambda x: (x.a.tag, x.a.t, x.a.line)):
        if r.kind not in pools or r.a.role == '1':
            continue
        if any(c is not None and c.line in incomplete for c in (r.a, r.p, r.b)):
            continue
        value = _motion(r, sensors[r.a.tag], 0.)
        if value is not None:
            pools[r.kind].append(value)
    _compare('without incomplete marks', pools['entry'], pools['control'])


def pressure(rows, special, sensors):
    """Print flow and matched entry/control contrasts; shifts add seconds to lookups."""
    _sanity()
    print('Pressure (m, s, m/s); synthetic grouped dY reversal=0 acceleration=.2, dZ=0')
    sensors = {tag: (p, fs, lo, hi, tuple(faults))
               for tag, (p, fs, lo, hi, faults) in sensors.items()}
    outside = sorted((r for r in rows if r.a.role != '1' and r.kind in ('entry', 'control')),
                     key=lambda r: (r.a.tag, r.a.t, r.a.line))
    ne = sum(r.kind == 'entry' for r in outside)
    print(f'Outside E/C={ne}/{len(outside)-ne}; all slopes checked by summed increments')
    for shift in (0., -.5, .5):
        entries, controls, lost = [], [], []
        for r in outside:
            x = _motion(r, sensors[r.a.tag], shift)
            if x is None:
                if r.kind == 'entry':
                    lost.append(r.a.line)
            elif r.kind == 'entry':
                entries.append(x)
            else:
                controls.append(x)
        print(f'Lookup {shift:+.1f}s: missing history E/C={len(lost)}/{len(outside)-ne-len(controls)} '
              f'E lines={_lines(lost)} missing future among covered E/C='
              f'{sum(e.y is None for e in entries)}/{sum(c.y is None for c in controls)}')
        pairs = _compare('all', entries, controls)
        if shift == 0:
            _originals(rows, special, entries)
            _compare('excluding originals', [e for e in entries if e.row.a.line not in special],
                     [c for c in controls if c.row.a.line not in special])
            _show('both separated and unoverlapped', [pair for pair in pairs if all(
                x.row.status == 'separated' and not x.row.overlap for x in pair)])
