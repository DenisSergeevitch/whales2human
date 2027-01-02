"""Post hoc checks specified in extra.md. See also the two standalone programs."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s
import check


def verify(rows, raw, spans):
    reference = list(check.reconstruct(check.ordered(raw), spans))
    index = {r.x.line: r for r in reference}
    assert len(index) == len(reference) == len(rows)
    for r in rows:
        z = index.pop(r.x.line)
        f = r.f
        assert (f.b.line, f.arm, f.count, f.fresh, f.support, f.clock, f.latest,
                r.first, r.hit, r.y, r.low, r.shared or f.uncertain) == (
                    z.prior.line, z.arms, z.count, z.novel, z.support, z.base, z.recent,
                    z.win, z.back, z.y, z.low, z.flags)
        assert r.gain(r.y) == z.gain(z.y) and r.gain(r.low) == z.gain(z.low)
    assert not index
    assert {z.x.line for z in check.first(reference)} == {r.x.line for r in s.first_only(rows)}
    print('identical decisions and labels', len(rows), 'retained', len(s.first_only(rows)))


def joint(rows):
    groups = list(s.intervals(rows).values())
    states = {(0, 0, 0, 0, 0)}
    for g in groups:
        choices = {(1, r.first, 0, r.hit, 0) if r.f.arm == 3 else
                   (0, 0, r.first, 0, r.hit) for r in g}
        states = {tuple(a+b for a, b in zip(old, new))
                  for old in states for new in choices}
    diffs = []
    for k, next3, next2, ret3, ret2 in states:
        if 0 < k < len(groups):
            d = Q(next3, k)-Q(next2, len(groups)-k)
            e = Q(ret3, k)-Q(ret2, len(groups)-k)
            diffs.append((d, e, e-d))
    result = [(min(col), max(col)) for col in zip(*diffs)]
    print('joint states', len(diffs), 'next / return / return but not next', ranges(result))
    return result


def ranges(pairs):
    return ' | '.join(f'{float(lo*100):.5f} to {float(hi*100):.5f}' for lo, hi in pairs)


def first_vs_last(rows):
    for i, name in [(0, 'first'), (-1, 'last (hindsight)')]:
        rr = [g[i] for g in s.intervals(rows).values()]
        arms = s.by(rr, lambda r: r.f.arm)
        print(name, 'N next return', *(s.counts(arms[a])[:3] for a in (2, 3)))


def competition(fork, raw):
    blocks = s.by(s.parse(raw), lambda z: z.block)
    def mark_list(x):
        return sorted(blocks[x.block], key=lambda z: (z.t, z.line))
    kept = s.first_only(fork)
    threes = [r for r in kept if r.f.arm == 3]
    result = Counter()
    print('three slots, X line, new, previous B unfinished, first other, B next, after ignoring C, return')
    for r in threes:
        x = r.x
        marks = mark_list(x)
        c, = {z.slot for z in marks if x.t-7 < z.t < x.t and z.slot not in (1, x.slot)}
        future = [z for z in marks if x.t < z.t <= x.t+4]
        revised = [z for z in future if z.slot != c]
        win = bool(revised and revised[0].slot == 1 and
                   (len(revised) == 1 or revised[0].t < revised[1].t))
        assert r.first <= win <= r.hit
        first = 'none'
        if future:
            first = {1: 'B', c: 'C', x.slot: 'X'}.get(future[0].slot, 'other')
            if len(future) > 1 and future[1].t == future[0].t:
                first = 'tie'
        during = r.f.b.clicks[-1] >= x.t
        print(' ', x.line, int(r.f.fresh), int(during), first, int(r.first), int(win), int(r.hit))
        result.update(N=1, during=during, next=r.first, revised=win, returned=r.hit)
    print(dict(result))
    for fresh in (True, False):
        selected = [r for r in threes if r.f.fresh == fresh]
        print('new' if fresh else 'repeat', s.counts(selected)[:3],
              'gain', s.fmt(s.avg(r.gain(r.y) for r in selected)))
    print('all three-slot next wins: X line, first X line, support, wait, forecast, absolute error')
    for g in s.intervals(fork).values():
        for r in g:
            if r.f.arm == 3 and r.first:
                print(' ', r.x.line, g[0].x.line, r.f.support, s.fmt(r.y, r.f.clock, abs(r.y-r.f.clock)))
            if r.x.line in (1395, 1396, 1412, 1413) and r.x.tag == 'sw078a':
                b = next(z for z in mark_list(r.x) if z.t > r.x.t and z.slot == 1)
                print('  example X line, arm, B line, elapsed and uncapped remaining',
                      r.x.line, r.f.arm, b.line, s.fmt(r.f.age, b.t-r.x.t))


def drop_blocks(rows):
    blocks = s.by(rows, lambda r: r.x.block)
    print('leave out a block: block count', len(blocks))
    results = Counter()
    for block in blocks:
        subset = [r for r in rows if r.x.block != block and r.f.arm == 3]
        if {r.x.tag for r in subset} != s.PAIR:
            results['lost date'] += 1
            print('  lost date dropping block containing X line', blocks[block][0].x.line)
            continue
        gain = s.avg(s.avg(r.gain(r.y) for r in subset if r.x.tag == tag)
                     for tag in sorted(s.PAIR))
        results[s.fmt(gain)] += 1
    print('  gain3 or lost date to number of omissions', dict(sorted(results.items())))


def run(root):
    a, b, days, spans = check.inputs(root)
    sources, day, limits = s.inputs(root)
    assert day == days and spans == limits
    for (name, raw), alternative in zip(sources, (a, b), strict=True):
        print(name)
        rows, _ = s.extract(raw, limits)
        verify(rows, alternative, spans)
        fork = [r for r in rows if r.x.tag in s.PAIR]
        first_vs_last(fork)
        joint(fork)
        left, right = [joint([r for r in fork if r.x.tag == tag]) for tag in sorted(s.PAIR)]
        print('equal dates', ranges([((a+c)/2, (b+d)/2)
                                    for (a, b), (c, d) in zip(left, right)]))
        competition(fork, raw)
        drop_blocks(s.first_only(fork))
        kept = s.first_only(rows)
        common = {day[r.x.tag] for r in kept if r.f.arm == 3 and r.f.support}
        s.report('Common dates retaining fallback', [r for r in kept if day[r.x.tag] in common], day)
        s.report('Common dates with support', [r for r in kept
                                               if day[r.x.tag] in common and r.f.support], day)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
