"""T-3008: challenge the unequal lengths of earlier tags and May excerpts."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import read, group
from composition import bounds, fmt


def report(rows, label, mode):
    keys = {'unit': lambda r: r.unit}
    if mode == 'main':
        keys['tag'] = lambda r: r.unit[:6]
        for field in ('cluster', 'minute', 'shifted'):
            keys[field] = lambda r, f=field: (r.unit, getattr(r, f))
    for scale, key in keys.items():
        data = [replace(r, unit=key(r)) for r in rows]
        known = [r for r in data if r.outcome >= 0]
        groups = group(known, lambda r: r.unit)
        num, den, count, support = F(), F(), 0, 0
        for g in groups.values():
            a = [r.outcome for r in g if r.x]
            b = [r.outcome for r in g if not r.x]
            if a and b:
                count += 1
                support += len(g)
                num += F(sum(y-z for y in a for z in b), len(g))
                den += F(len(a)*len(b), len(g))
        slope = num/den if den else None
        assert bounds(known) == (slope, slope)
        print(mode, label, scale, len(known), len(groups), count, support,
              fmt(slope, *bounds(data)))


def flips(rows, sign):
    """Minimum beneficial label changes at fixed weights, checked by sheet."""
    margin, gains, by_sheet = F(), [], []
    for g in group(rows, lambda r: r.unit).values():
        n = len(g)
        nx = sum(r.x for r in g)
        for r in g:
            w = sign*(r.x-F(nx, n))
            if r.outcome < 0:
                margin += min(w, 0)
            else:
                margin += w*r.outcome
                if w*(2*r.outcome-1) > 0:
                    gains.append(abs(w))
        if 0 < nx < n:
            for x, size in [(1, nx), (0, n-nx)]:
                target = x if sign > 0 else 1-x
                count = sum(r.x == x and r.outcome == target for r in g)
                by_sheet.extend([F(n-size, n)]*count)
    assert sorted(gains) == sorted(by_sheet)
    i = 0
    for gain in sorted(gains, reverse=True):
        if margin <= 0:
            break
        margin -= gain
        i += 1
    assert margin <= 0
    return i


def fragility(data):
    for tag, rr in sorted(group(data, lambda r: r.unit[:6]).items()):
        report(rr, tag, 'by-tag')
    for day, rr in sorted(group(data, lambda r: r.day).items()):
        known = [r for r in rr if r.outcome >= 0]
        sign = 1 if bounds(known)[0] > 0 else -1
        print('flips', day, 'known', flips(known, sign), 'after unknowns', flips(rr, sign))


if __name__ == '__main__':
    print('mode panel scale known groups informative matched_N slope low high')
    for early in [True, False]:
        for mode in (['main'] if early else ['main', 'clean', 'views']):
            data = read(Path(sys.argv[1]), early, mode)
            report(data, 'early' if early else 'May', mode)
            if not early:
                for day, rr in sorted(group(data, lambda r: r.day).items()):
                    report(rr, day, mode)
            if not early and mode == "main":
                fragility(data)
