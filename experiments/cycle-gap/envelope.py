"""Hindsight bounds for a nonnegative additive shift. See envelope.md."""
from fractions import Fraction as Q
from itertools import pairwise, product
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import score as s


def gain(r, d, endpoint):
    y, p = Q(getattr(r, endpoint)), Q(r.f.clock)
    return abs(y-p) - abs(y-min(4, p+d))


def bends(rows, endpoint):
    points = {Q(0), Q(4)}
    for r in rows:
        if r.f.arm == 3:
            p = Q(r.f.clock)
            points.update([max(Q(0), Q(getattr(r, endpoint))-p), 4-p])
    return sorted(points)


def best_mean(groups, d, endpoint):
    # For each number of selected three-slot cues, best total gain.
    top = {0: Q(0)}
    for g in groups:
        nxt = {}
        for r in g:
            active = r.f.arm == 3
            value = gain(r, d, endpoint) if active else Q(0)
            for n, v in top.items():
                k = n+active
                nxt[k] = max(nxt.get(k, v+value), v+value)
        top = nxt
    return max((v/n, n) for n, v in top.items() if 0 < n < len(groups))


def ticks(x):
    v = Q(x)*1000000
    assert v.denominator == 1
    return int(v)


def enumerator(reference, endpoint):
    """Directly enumerate distinct sets of three-slot cues from check.py."""
    groups = s.by(reference, lambda z: z.prior.line)
    options = []
    for group in groups.values():
        choices = set()
        for z in group:
            choices.add(None if z.arms == 2 else (ticks(z.base), ticks(getattr(z, endpoint))))
        if choices != {None}:
            options.append(choices)
    possible = [tuple(u for u in values if u is not None) for values in product(*options)]
    return [g for g in possible if 0 < len(g) < len(groups)]


def tick_gain(cases, delay):
    # Using twice the distance inside the improving part of the step.
    def total(g):
        result = 0
        for p, y in g:
            step = min(4000000-p, delay)
            result += 2*min(step, max(0, y-p))-step
        return Q(result, 1000000*len(g))
    return max(map(total, cases))


def seconds(v):
    return f'{float(v):.7f}'


def analyze(label, rows, reference, endpoint='y'):
    days = sorted(s.PAIR)
    points = bends(rows, endpoint)
    curves = []
    for tag in days:
        groups = list(s.intervals([r for r in rows if r.x.tag == tag]).values())
        cases = enumerator([r for r in reference if r.x.block[0] == tag], endpoint)
        curve = {d: best_mean(groups, d, endpoint) for d in points}
        for d in points:
            assert tick_gain(cases, ticks(d)) == curve[d][0]
        for l, h in pairwise(points):
            mid = (l+h)/2
            value = best_mean(groups, mid, endpoint)[0]
            assert tick_gain(cases, ticks(mid)) == value
            chord = (curve[l][0]+curve[h][0])/2
            assert value <= chord
            if len(cases) == 1:
                assert value == chord
        curves.append(curve)
    scores = {d: mean(c[d][0] for c in curves) for d in points}
    peak = max(scores.values())
    best = [d for d in points if scores[d] == peak]
    print(label, endpoint, 'bends', len(points), 'peak', seconds(peak),
          'at', ' '.join(seconds(d) for d in best))
    print('  maximizing counts at first such d', *(c[best[0]][1] for c in curves))
    per_day = [max(v[0] for v in c.values()) for c in curves]
    print('  separate maxima 19, 26, average', *map(seconds, per_day+[mean(per_day)]))
    if label == 'first' and endpoint == 'y':
        print('  d, gain19, gain26, mean')
        for d in sorted(set(points) | {Q(1, 2)}):
            a, b = [mean(gain(r, d, endpoint) for r in rows
                         if r.f.arm == 3 and r.x.tag == tag) for tag in days]
            print(' ', *map(seconds, [d, a, b, (a+b)/2]))
    return peak


def run(root):
    a, b, _, spans = check.inputs(root)
    sources, _, limits = s.inputs(root)
    for (name, raw), source in zip(sources, [a, b], strict=True):
        print(name)
        all_rows = [r for r in s.extract(raw, limits)[0] if r.x.tag in s.PAIR]
        alt = [z for z in check.reconstruct(check.ordered(source), spans)
               if z.x.block[0] in s.PAIR]
        kept, ref = s.first_only(all_rows), list(check.first(alt))
        sets = [('first', kept, ref),
                ('supported', [r for r in kept if r.f.support], [z for z in ref if z.support])]
        if name == 'S19A':
            sets.append(('unflagged', [r for r in kept if not (r.shared or r.f.uncertain)],
                         [z for z in ref if not z.flags]))
        sets.append(('hindsight cue selection', all_rows, alt))
        for title, rows, reference in sets:
            hi = analyze(title, rows, reference)
            lo = analyze(title, rows, reference, 'low')
            assert lo <= hi


if __name__ == '__main__':
    run(Path(sys.argv[1]))
