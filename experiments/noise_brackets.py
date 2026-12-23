"""Audit transfer of a binary label using two local clocks (see noise-brackets-plan.md)."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path

import openpyxl

HASH = 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29'


@dataclass(frozen=True)
class Mark:
    row: int
    code: int
    rec: str
    day: str
    tag: str
    t: D
    n: int
    gaps: tuple
    role: int | None
    label: int | None

    def before(self, other):
        return bool(self.gaps) and self.t + sum(self.gaps) <= other.t


def load(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError('Use the S82R version in SOURCES.md')
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = book['allcodas']
    for i, r in enumerate(sheet.values, 1):
        if not isinstance(r[0], int) or not r[60]:
            continue
        gaps = tuple(D(str(v or 0)) for v in r[4:4+min(40, r[2]-1)])
        if not gaps or min(gaps) <= 0 or len(gaps) != r[2]-1:
            gaps = ()
        yield Mark(i, r[0], r[1], r[49].date().isoformat(), r[60], D(str(r[58])),
                   r[2], gaps, r[61], r[57] if r[57] in (0, 1) else None)
    book.close()


def pair_views(marks, tolerance):
    # Keep all same-day views through the ambiguity and double-credit screens.
    eligible, possible = defaultdict(list), defaultdict(list)
    disputed = set()
    for a in marks:
        if a.n >= 4 and a.gaps:
            eligible[a.day, a.n].append(a)
    for group in eligible.values():
        for a, b in combinations(group, 2):
            if a.tag == b.tag or any(abs(x-y) > tolerance for x, y in zip(a.gaps, b.gaps)):
                continue
            possible[a, b.tag].append(b)
            possible[b, a.tag].append(a)
            if a.role == b.role == 1:
                disputed.update([a, b])
    pairs = defaultdict(list)
    for (a, tag), matches in possible.items():
        if len(matches) == 1 and len(possible[matches[0], a.tag]) == 1:
            pairs[a.day, a.tag, tag].append((a, matches[0]))
    return pairs, disputed


def align(a, b, pairs, shift=0, limit=D('.1')):
    anchors = {}
    for x, y in pairs:
        u, v = x.t-a.t, y.t-b.t
        if u*v <= 0 or max(abs(u), abs(v)) > 60 or abs(v-u-shift) > limit:
            continue
        side = u > 0
        if side not in anchors or abs(u) < abs(anchors[side][0].t-a.t):
            anchors[side] = x, y
    return [anchors[False], anchors[True]] if len(anchors) == 2 else []


def bracket(mark, focal, span, banned):
    sides = []
    group = [x for x in focal[mark.day, mark.tag] if x != mark]
    if any(x.t == mark.t for x in group):
        return None
    for sign in (-1, 1):
        nearby = [x for x in group if 0 < sign*(x.t-mark.t) <= span]
        if not nearby:
            return None
        x = min(nearby, key=lambda y: abs(y.t-mark.t))
        if x in banned or x.label is None or sum(y.t == x.t for y in nearby) != 1:
            return None
        sides.append(x)
    return tuple(sides) if sides[0].label == sides[1].label else None


def separated(x, flank):
    return flank and flank[0].before(x) and x.before(flank[1])


def contexts(focal, cases):
    # Post hoc. Runs ignore nonfocal rows and stop at any missing or changed label.
    runs, blocks, margins = {}, {}, defaultdict(list)
    tags = {x.tag for a, b, *_ in cases for x in (a, b)}
    for (_, tag), group in sorted(focal.items()):
        if tag not in tags:
            continue
        print('full-tag labels', tag, dict(Counter(x.label for x in group)))
        prior = None
        for i, x in enumerate(sorted(group, key=lambda m: (m.t, m.row))):
            if not i or x.label is None or x.label != prior:
                run = tag, x.row
            runs[x], prior = run, x.label
    for a, b, home, away in cases:
        assert runs[home[0]] == runs[a] == runs[home[1]]
        assert runs[away[0]] == runs[away[1]]
        blocks[tuple(sorted((runs[a], runs[away[0]])))] = a.label != away[0].label
        margins[a.tag, b.tag].append((a.label, away[0].label))
    print('both brackets', len(cases), 'source clicks', sum(a.n for a, *_ in cases),
          'distinct receiver brackets', len({r for _, _, _, r in cases}))
    print('run pairs', [(key, int(miss)) for key, miss in sorted(blocks.items())])
    # Mismatches = total number of ones on both sides minus twice the paired ones.
    low = high = 0
    for pair, labels in sorted(margins.items()):
        x, y = map(sum, zip(*labels))
        n = len(labels)
        print('directional counts', pair, 'source ones, receiver ones, total', x, y, n)
        low += abs(x-y)
        high += x+y-2*max(0, x+y-n)
    print('mismatch range', low, high, 'run-level misses', sum(blocks.values()), 'of', len(blocks))


def witness(a, b, home, away, anchors, miss):
    print('strict pair', a.day, a.tag, b.tag, 'miss', miss,
          'peak gap error ms', 1000*max(abs(x-y) for x, y in zip(a.gaps, b.gaps)))
    for q, f in ((a, home), (b, away)):
        for m in (f[0], q, f[1]):
            print('row ID tag onset role URN', m.row, m.code, m.tag, m.t, m.role, m.label)
    print('anchors, relative error ms',
          [(x.row, y.row, float(1000*((y.t-b.t)-(x.t-a.t)))) for x, y in anchors])


def audit(marks, tol='0.002', span=15, guard=False, details=False, strict=False):
    print('gap tolerance', tol, 'bracket', span, 'exclude disputed flanks', guard, 'strict', strict)
    groups, disputed = pair_views(marks, D(tol))
    focal = defaultdict(list)
    for m in marks:
        if m.role == 1:
            focal[m.day, m.tag].append(m)
    banned = disputed if guard else set()
    if strict:
        banned = pair_views(marks, D('.002'))[1]
    limit = D('.01') if strict else D('.1')
    stats, seen, cases = Counter(), set(), []
    days = defaultdict(Counter)
    for (day, src, dst), pairs in sorted(groups.items()):
        c = Counter()
        for a, b in pairs:
            if a.role != 1 or b.role != 0 or a.label is None or a in disputed:
                continue
            c['links'] += 1
            for delta in (-5, 5):
                c[f'decoy{delta}'] += bool(align(a, b, pairs, delta, limit))
            anchors = align(a, b, pairs, limit=limit)
            if not anchors:
                continue
            c['aligned'] += 1
            home = bracket(a, focal, span, banned)
            if home:
                c['home'] += 1
                c['home_miss'] += home[0].label != a.label
            away = bracket(b, focal, span, banned)
            if not away:
                continue
            seen.add(away)
            c['away'] += 1
            miss = away[0].label != a.label
            c['away_miss'] += miss
            if details and not strict:
                print('case', day, src, dst, a.row, b.row, a.label, away[0].label,
                      'home', [x.row for x in home or ()], 'away', [x.row for x in away],
                      'anchors', [(x.row, y.row) for x, y in anchors])
            if not home or home[0].label != a.label:
                continue
            cases.append((a, b, home, away))
            c['both'] += 1
            c['witness'] += miss
            if not (separated(a, home) and separated(b, away)):
                continue
            c['separated'] += 1
            c['separated_miss'] += miss
            if strict:
                same = all(x.rec == a.rec for x in home) and all(y.rec == b.rec for y in away)
                c['same_rec'] += same
                c['same_rec_miss'] += same and miss
                if same and details:
                    witness(a, b, home, away, anchors, miss)
        if c['links']:
            if details:
                print('direction', day, src, dst, dict(c))
            days[day].update(c)
            stats.update(c)
    print('both cases', len(cases), 'distinct source rows', len({a.row for a, *_ in cases}),
          'five-click', sum(a.n == 5 for a, *_ in cases))
    print('reciprocal pairs', sum(map(len, groups.values()))//2,
          'disputed focal marks', len(disputed), 'distinct brackets', len(seen))
    print('total', dict(stats))
    if tol == '0.002' and span == 15 and not guard:
        contexts(focal, cases)
    if details:
        num, den = ('same_rec_miss', 'same_rec') if strict else ('witness', 'both')
        for day, c in sorted(days.items()):
            print('omit', day, stats[num]-c[num], 'of', stats[den]-c[den])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xlsx', type=Path)
    p.add_argument('--details', action='store_true')
    args = p.parse_args()
    marks = list(load(args.xlsx))
    print('marks', len(marks), 'tags', len({m.tag for m in marks}),
          'dates', len({m.day for m in marks}), 'eligible', sum(m.n >= 4 and bool(m.gaps) for m in marks))
    audit(marks, details=args.details)
    audit(marks, tol='0.0002')
    audit(marks, span=5)
    audit(marks, guard=True)
    audit(marks, tol='0.0002', span=5, guard=True, strict=True, details=args.details)


if __name__ == '__main__':
    main()
