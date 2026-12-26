"""T-3222. Chronological forecasts and exact one-cue sensitivity."""
from collections import Counter, defaultdict, deque
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from itertools import pairwise
from math import prod
from pathlib import Path
from statistics import median
import sys

FORK = {'sw078a', 'sw085a', 'sw090b'}
PAIR = FORK - {'sw090b'}
HALF = D('.5')
H = D(4)


def read(path, ref, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != ref:
        raise ValueError(f'Unexpected version of {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def inputs(root):
    table = read(root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                 '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    other = read(root / 'S01/sperm-whale-dialogues.csv',
                 '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    cat = read(root / 'S01/DominicaCodas.csv',
               '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    wear = read(Path('experiments/behaviour-labels/deployments.csv'),
                'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee', True)
    by_id = {r['codaNUM2018'].removesuffix('.0'): r['Date'].replace('/', '-') for r in cat}
    votes = defaultdict(Counter)
    owner = {}
    for r in table:
        tag = r['Tag']
        date = by_id.get(r['codaNUM2018'].removesuffix('.0'))
        if date:
            votes[tag][date] += 1
        if r['Whale'] == '1':
            assert D(r['Focal']) == 1
            assert owner.setdefault(tag, r['IDN']) == r['IDN']
    assert FORK == {tag for tag, code in owner.items() if int(code) == 5151}
    day = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    span = {r['tag']: (D(r['on_whale_s']), D(r['off_whale_s'])) for r in wear}
    limits = {tag: span['sw' + date[-2:] + '_' + tag[2:]] for tag, date in day.items()}
    return [('S19A', table), ('S01', other)], day, limits


@dataclass(frozen=True)
class Mark:
    line: int
    block: tuple
    t: D
    slot: int
    unknown: bool
    clicks: tuple

    @property
    def tag(self):
        return self.block[0]


def parse(rows):
    for line, r in enumerate(rows, 2):
        t = D(r['TsTo'])
        clicks = [t]
        for i in range(1, int(r['nClicks'])):
            gap = D(r.get(f'ICI{i}') or 0)
            if gap <= 0:
                break
            clicks.append(clicks[-1] + gap)
        rec = r['REC']
        key = (r.get('Tag', rec[:6]), rec, int(r.get('Bout', -1)))
        yield Mark(line, key, t, int(r['Whale']), r.get('Focal') == '', tuple(clicks))


@dataclass(frozen=True)
class Forecast:
    b: Mark
    arm: int
    fresh: bool
    count: int
    age: D
    support: int
    clock: D
    latest: D
    uncertain: bool


def issue(x, recent, starts, seen, on, off, ties):
    """Only the start and number of X enter the clock and roster."""
    if x.slot == 1:
        return 'B'
    if ties:
        return 'tie'
    if x.t-7 < on or x.t+H >= off:
        return 'bounds'
    other = {r.slot: r for r in recent if r.slot != x.slot}
    if 1 not in other:
        return 'no B'
    if len(other) > 2:
        return 'crowd'
    times = Counter(r.t for r in recent)
    if any(times[z.t] > 1 for z in other.values()):
        return 'tied prior'
    b = other[1]
    age = x.t-b.t
    assert starts[-1] == b.t
    left = [v-u-age for u, v in pairwise(starts) if v-u > age]
    return Forecast(b, 1+len(other), x.slot not in seen,
                    sum(r.slot != 1 for r in recent), age, len(left),
                    min(H, median(left)) if left else D(2),
                    min(H, left[-1]) if left else D(2),
                    x.unknown or any(r.unknown for r in recent))


@dataclass(frozen=True)
class Trial:
    x: Mark
    f: Forecast
    y: D
    low: D
    hit: bool
    first: bool
    shared: bool

    def gain(self, y):
        p = self.f.clock
        return abs(y-p) - abs(y-min(H, p+HALF))


def close(x, z):
    return any(abs(a-b) <= D('.001') for a in x.clicks for b in z.clicks)


def label(x, f, after, end):
    events = [z for z in after if z.t <= x.t+H]
    b = next((r for r in events if r.slot == 1), None)
    y = b.t-x.t if b else H
    low = y if b else min(H, end-x.t)
    first = b is not None and sum(r.t <= b.t for r in events) == 1
    shared = close(x, f.b) or (b is not None and close(x, b))
    return Trial(x, f, y, low, b is not None, first, shared)


def by(trials, key):
    groups = defaultdict(list)
    for r in trials:
        groups[key(r)].append(r)
    return groups


def extract(raw, limits):
    blocks = by(parse(raw), lambda r: r.block)
    counts = Counter((r.tag, r.t) for g in blocks.values() for r in g)
    flow, out = Counter(), []
    for key, group in blocks.items():
        on, off = limits[key[0]]
        group.sort(key=lambda r: (r.t, r.line))
        recent, seen, starts = deque(), set(), deque(maxlen=6)
        for i, x in enumerate(group):
            while recent and recent[0].t <= x.t-7:
                recent.popleft()
            f = issue(x, recent, starts, seen, on, off, counts[x.tag, x.t] > 1)
            if isinstance(f, str):
                flow[f] += 1
            else:
                # Rebuild each issued forecast on a truncated block.
                past = group[:i]
                prev = [z for z in past if x.t-7 < z.t < x.t]
                times = [z.t for z in past if z.slot == 1 and on <= z.t][-6:]
                assert f == issue(x, prev, times, {z.slot for z in past}, on, off, False)
                out.append(label(x, f, group[i+1:], group[-1].t))
            seen.add(x.slot)
            recent.append(x)
            if x.slot == 1 and x.t >= on:
                starts.append(x.t)
    assert len(raw) == sum(flow.values()) + len(out)
    return out, dict(flow)


def intervals(trials):
    return by(trials, lambda r: r.f.b.line)


def first_only(trials):
    return [g[0] for g in intervals(trials).values()]


def avg(values):
    v = list(values)
    return sum(v, D(0))/len(v)


def fmt(*values):
    return ' '.join(f'{v:.6f}' for v in values)


def measures(g):
    return (avg(abs(r.y-r.f.clock) for r in g),
            avg(abs(r.y-2) for r in g),
            avg(abs(r.y-r.f.latest) for r in g),
            avg(r.y-r.f.clock for r in g),
            avg(r.gain(r.y) for r in g),
            avg(r.gain(r.low) for r in g))


def counts(g):
    return (len(g), sum(r.first for r in g), sum(r.hit for r in g),
            sum(r.f.support > 0 for r in g), sum(r.f.fresh for r in g),
            sum(r.low < r.y for r in g))


def report(label, trials, day, verbose=False):
    print(label, 'N', len(trials))
    paired = {}
    for date, group in sorted(by(trials, lambda r: day[r.x.tag]).items()):
        arms = by(group, lambda r: r.f.arm)
        if verbose:
            for a, rows in sorted(arms.items()):
                print(' ', date, a, *counts(rows), fmt(*measures(rows)))
        if len(arms) == 2:
            two, three = [measures(arms[a]) for a in (2, 3)]
            paired[date] = (*measures(group)[:3], three[4], two[4],
                            three[4]-two[4], three[5], three[5]-two[4], three[4]-two[5])
    if not paired:
        print('  no paired dates')
        return

    def score(exclude=None):
        rows = [v for k, v in paired.items() if k != exclude]
        return fmt(*(avg(col) for col in zip(*rows)))
    print('  equal dates', len(paired), score())
    if verbose and len(paired) > 1:
        for omit in paired:
            print('  omit', omit, score(omit))


def activity(trials):
    strata = by(trials, lambda r: (r.x.block, r.f.count, int(r.f.age)))
    n, tied, mixed, movable = 0, 0, 0, 0
    actual = expected = D(0)
    for g in strata.values():
        k = sum(r.f.arm == 3 for r in g)
        if not 0 < k < len(g):
            continue
        mixed += 1
        n += k
        if len({r.gain(r.y) for r in g}) == 1:
            tied += 1
        else:
            movable += k
        actual += sum(r.gain(r.y) for r in g if r.f.arm == 3)
        expected += k * avg(r.gain(r.y) for r in g)
    print('  activity: mixed strata, tied, threes, movable, actual, expected',
          mixed, tied, n, movable, fmt(actual/n, expected/n) if n else '-')


def bounds(rows):
    """Each point records n3, hits3, hits2. Shared prefixes collapse."""
    groups = list(intervals(rows).values())
    print('  cues, gaps, multiple, changed arm/next/return, selections',
          len(rows), len(groups), sum(len(g) > 1 for g in groups),
          *(sum(len({value(r) for r in g}) > 1 for g in groups)
            for value in [lambda r: r.f.arm, lambda r: r.first, lambda r: r.hit]),
          prod(map(len, groups)))
    for name in ('first', 'hit'):
        states = {(0, 0, 0)}
        for g in groups:
            new = set()
            for r in g:
                h = int(getattr(r, name))
                for k, a, b in states:
                    new.add((k+1, a+h, b) if r.f.arm == 3 else (k, a, b+h))
            states = new
        possible = [(D(a)/k-D(b)/(len(groups)-k), f'{a}/{k} - {b}/{len(groups)-k}')
                    for k, a, b in states if 0 < k < len(groups)]
        if possible:
            print(' ', name, len(possible), 'states, min and max (points)',
                  ' to '.join(f'{s} = {v*100:.5f}' for v, s in (min(possible), max(possible))))
        else:
            print(' ', name, 'no two-arm comparison')


def run(root):
    sources, day, limits = inputs(root)
    print('day slots N next return supported new-X truncated MAE clock/two/recent residual gain low')
    print('equal dates or omit: MAE clock/two/recent gain3 gain2 difference low3 lowDiff highDiff')
    for name, raw in sources:
        all_x, flow = extract(raw, limits)
        kept = first_only(all_x)
        fork = [r for r in all_x if r.x.tag in FORK]
        sample = first_only(fork)
        paired = [r for r in fork if r.x.tag in PAIR]
        print(name, len(raw), flow, 'eligible', len(all_x), 'retained', len(kept),
              'tags', len({r.x.tag for r in kept}), 'blocks', len({r.x.block for r in kept}))
        report('FORK', sample, day, True)
        activity(sample)
        report('FORK supported', [r for r in sample if r.f.support], day, True)
        if name == 'S19A':
            print('FORK flags missing/shared/both',
                  sum(r.f.uncertain for r in sample), sum(r.shared for r in sample),
                  sum(r.shared and r.f.uncertain for r in sample))
            report('FORK unflagged', [r for r in sample if not r.shared and not r.f.uncertain],
                   day, True)
        report('FORK all windows', fork, day, True)
        long_cues = [r for r in fork if len(r.x.clicks) >= 3]
        for title, sel in [('parent', long_cues), ('parent first', first_only(long_cues)),
                           ('all', fork), ('first', sample)]:
            for a in (2, 3):
                print('  19+26', title, a, *counts([r for r in sel
                                                   if r.x.tag in PAIR and r.f.arm == a]))
        for tag in sorted(FORK):
            print('FORK', day[tag])
            bounds([r for r in fork if r.x.tag == tag])
        print('FORK pooled 19+26')
        bounds(paired)
        print('FORK retained threes: X line, B line, support, new-X, next, return, age, Y, clock, gain')
        for r in sample:
            if r.f.arm == 3:
                print(' ', r.x.line, r.f.b.line, r.f.support, int(r.f.fresh),
                      int(r.first), int(r.hit), fmt(r.f.age, r.y, r.f.clock, r.gain(r.y)))
        report('All tags', kept, day, True)
        activity(kept)
        report('All tags supported', [r for r in kept if r.f.support], day, True)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
