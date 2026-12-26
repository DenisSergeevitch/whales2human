"""T-3008: separate the composition of recordings from within-unit contrasts."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import read, group


def avg(a):
    return sum(a, F())/len(a)


def fmt(*v):
    return ' '.join(f'{float(a):+.8f}' if a is not None else '-' for a in v)


def means(rows, keys):
    out = {}
    for key in keys:
        sums = Counter(key(r) for r in rows if r.x)
        n = Counter(map(key, rows))
        out[key] = {k: F(sums[k], n[k]) for k in n}
    return [[out[key][key(r)] for r in rows] for key in keys]


def levels(label, rows, may):
    keys = [lambda r: r.unit]
    if may:
        keys.append(lambda r: r.unit[:6])
    keys += [lambda r: r.day, lambda r: None]
    x = [r.x for r in rows]
    m = [x]+means(rows, keys)
    denom = sum((a-m[-1][0])**2 for a in x)
    if not denom:
        return
    within = sum((a-b)**2 for a, b in zip(x, m[1]))
    for clock, y in [('b', [r.first for r in rows]), ('E', [r.outcome for r in rows])]:
        terms = [sum((a-b)*z for a, b, z in zip(left, right, y))/denom
                 for left, right in zip(m, m[1:])]
        raw = avg([z for a, z in zip(x, y) if a])-avg([z for a, z in zip(x, y) if not a])
        assert sum(terms) == raw
        # Independently telescope the group totals, without individual residuals.
        sums = [F(sum(a*z for a, z in zip(x, y)))]
        for key in keys:
            cells = group(list(zip(rows, y)), lambda p: key(p[0]))
            sums.append(sum(F(sum(r.x for r, _ in cell)*sum(z for _, z in cell), len(cell))
                            for cell in cells.values()))
        assert terms == [(a-b)/denom for a, b in zip(sums, sums[1:])]
        slope = terms[0]*denom/within if within else None
        print('parts', label, clock, fmt(raw, *terms, within/denom, slope))


def bounds(rows, listed=False):
    """Residual weights and a separate group-count calculation."""
    m, = means(rows, [lambda r: r.unit])
    weights = [r.x-p for r, p in zip(rows, m)]
    den = sum(w*w for w in weights)
    if not den:
        return None, None
    ys = [0 if listed and r.span and r.outcome < 0 else r.outcome for r in rows]
    ans = tuple(sum(w*y if y >= 0 else op(w, 0) for w, y in zip(weights, ys))/den
                for op in (min, max))
    low = high = total = F()
    for cell in group(list(zip(rows, ys)), lambda p: p[0].unit).values():
        n0, n1 = [[z for r, z in cell if r.x == a] for a in (0, 1)]
        if not n0 or not n1:
            continue
        w = F(len(n0)*len(n1), len(cell))
        total += w
        low += w*(F(n1.count(1), len(n1))-F(len(n0)-n0.count(0), len(n0)))
        high += w*(F(len(n1)-n1.count(0), len(n1))-F(n0.count(1), len(n0)))
    assert den == total and ans == (low/total, high/total)
    return ans


def report(label, rows, may, pooled):
    known = [r for r in rows if r.outcome >= 0]
    levels(label, known, may)
    units = group(known, lambda r: r.unit)
    matched = [g for g in units.values() if len(set(r.x for r in g)) == 2]
    equal = avg([bounds(g)[0] for g in matched]) if matched else None
    print('within', label, len(known), len(units), len(matched), sum(map(len, matched)),
          fmt(bounds(known)[0], equal, *bounds(rows), *(bounds(rows, True) if may else ())))
    if pooled:
        for unit in sorted(units):
            part = [r for r in known if r.unit != unit]
            print('omit', unit, fmt(bounds(part)[0]))


if __name__ == '__main__':
    print('parts: label clock raw within [sheets_in_tag] tags_in_day days X_share_within slope')
    print('within: label known units informative matched_N slope equal low high [listed_lo hi]')
    for early in [True, False]:
        data = read(Path(sys.argv[1]), early)
        report('early' if early else 'May', data, not early, True)
        for day, rr in sorted(group(data, lambda r: r.day).items()):
            report(day, rr, not early, False)
