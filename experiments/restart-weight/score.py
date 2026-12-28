"""T-170: test the entire interval of smaller positive buzz updates."""
import argparse
import csv
import io
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction as F
from pathlib import Path
from statistics import mean

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stroke_repair as repair
import stroke_restart as study

LIMIT = F(1, 10)
FLOOR = F(1, 1000)


def terms(p, y, f, cue):
    """Brier saving over history is w*(L - K*w) until clipping."""
    delta = cue - f
    if not 0 <= p + LIMIT*delta <= 1:
        raise ValueError('Clipping inside the interval: split before scoring')
    return 2*(y - p)*delta, delta**2


def passes(linear, penalty, t, j):
    """Can gain reach FLOOR while the advantage over shifts w*(t-j*w) > 0?"""
    lo, hi = F(0), LIMIT
    if j > 0:
        hi = min(hi, F(t)/j)
    elif j < 0:
        lo = max(lo, F(t)/j)
    elif t <= 0:
        return False
    if hi <= lo:
        return False
    # Maximize on the closure. A strict excess also holds just inside an
    # excluded boundary, but equality only at that boundary is not enough.
    gain, w = best(0, linear, -penalty, lo, hi)
    return gain > FLOOR or (gain == FLOOR and t > j*w)


def best(a, b, c, lo, hi):
    """Maximum of a + b*w + c*w² on a closed interval; prefer less change."""
    points = [lo, hi]
    if c < 0 and lo < (v := -F(b) / (2*c)) < hi:
        points.append(v)
    return max(((a + w*(b + w*c), w) for w in points), key=lambda x: x[0])


def samples(data, pdf):
    """Use #3347's registration and eligibility, reading just its ten plot pages."""
    tags = study.read(data)  # checks the archive pin before parsing
    repair.plots.pinned(pdf, 'plots')
    arrays = {}
    for numbers in repair.PAGES.values():
        for n in numbers:
            _, buzz, line, info = repair.plots.page((pdf, n))
            arrays.update({f'{n}_buzz': buzz, f'{n}_line': line, f'{n}_info': info})
    pages = io.BytesIO()
    np.savez(pages, **arrays)
    pages.seek(0)
    fill, drop = repair.masks(data, pages, tags)
    for name, restore, remove in [('filled', fill, set()), ('published', set(), set()),
                                  ('dropped', set(), drop)]:
        yield name, study.sample(repair.changed(tags, restore, remove))


def fit(rows):
    """Return probabilities and the actual peer IDs for a separate count."""
    results = []
    for r in rows:
        pool = [s for s in rows if s.exp != r.exp]
        if len(pool) < 25:
            continue
        x = np.array([s.features for s in pool])
        distances = (abs(x - r.features) / study.SCALE).sum(axis=1)
        nearest = np.lexsort(([s.b for s in pool], distances))[:25]
        peers = [pool[i] for i in nearest]
        results.append((r, F(sum(s.target for s in peers), 25),
                        F(sum(s.cue for s in peers), 25), tuple(sorted(s.b for s in peers))))
    return results


def components(rows):
    """History loss, L,K for history minus actual, T,J for shifted minus actual."""
    flags = defaultdict(list)
    for r, *_ in rows:
        flags[r.tag].append(r.cue)
    pieces = []
    for r, p, f, _ in rows:
        a, b = terms(p, r.target, f, r.cue)
        # Every other flag in this direction visits this row once. Average
        # losses, not predictions, so that the quadratic term is preserved.
        others = flags[r.tag].copy()
        others.remove(r.cue)
        shifted = [terms(p, r.target, f, c) for c in others or [r.cue]]
        u, v = map(mean, zip(*shifted))
        pieces.append(((p-r.target)**2, a, b, a-u, b-v, r.exp, r.cue))
    return pieces


def average(pieces):
    counts = Counter(x[5] for x in pieces)
    return tuple(sum(x[i]/counts[x[5]] for x in pieces)/len(counts) for i in range(5))


def panels(groups):
    present = sorted(set(groups))
    if set(present) == set(study.PAIRS):
        yield 'all', present
        for e in present:
            yield f'omit{e}', [g for g in present if g != e]
    for e in present:
        yield str(e), [e]


def summaries(version, rows):
    pieces = components(rows)
    for label, groups in panels([r.exp for r, *_ in rows]):
        part = [x for x in pieces if x[5] in groups]
        hist, linear, penalty, t, j = average(part)
        top, step = best(0, linear, -penalty, F(0), LIMIT)
        gain = LIMIT*(linear - LIMIT*penalty)
        actual = hist - gain
        shifted = actual + LIMIT*(t - LIMIT*j)
        counts = Counter(x[5] for x in part)
        marked = sum(LIMIT*(a-LIMIT*b)/counts[e] for _, a, b, _, _, e, c in part if c)
        marked /= len(groups)
        outcomes = Counter((r.cue, r.target) for r, *_ in rows if r.exp in groups)
        result = {'marks': version, 'panel': label, 'n': len(part),
                  'starts': sum(x[6] for x in part), 'restart_marked': outcomes[1, 1],
                  'restart_unmarked': outcomes[0, 1]}
        for name, value in zip(('history', 'actual', 'shifted', 'marked_gain',
                                'unmarked_gain', 'best_w', 'max_gain'),
                               (hist, actual, shifted, marked, gain-marked, step, top),
                               strict=True):
            result[name] = f'{float(value):.9f}'
        result.update(L=linear, K=penalty, T=t, J=j, joint=passes(linear, penalty, t, j))
        yield result


def details(version, rows):
    for r, p, f, peers in sorted(rows, key=lambda x: x[0].b):
        q = p + LIMIT*(r.cue-f)
        print(version, r.b, r.a, r.cue, r.target, p, f, ' '.join(map(str, peers)),
              q, (p-r.target)**2, (q-r.target)**2, sep=',', file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('--details', action='store_true', help='local row diagnostics on stderr')
    args = parser.parse_args()
    expected = {'filled': ('0.255311', '0.260513', '0.256312'),
                'published': ('0.253701', '0.251708', '0.252041')}
    output = []
    with redirect_stdout(sys.stderr):
        for version, cases in samples(args.data, args.pdf):
            rows = fit(cases)
            print(version, 'eligible', len(cases), 'scored', len(rows))
            report = list(summaries(version, rows))
            if version in expected:
                first = report[0]
                losses = tuple(f'{float(first[k]):.6f}' for k in ('history', 'actual', 'shifted'))
                if first['panel'] != 'all' or len(rows) != 53 or losses != expected[version]:
                    raise ValueError(f'{version}: check #3347 replay')
            if args.details:
                details(version, rows)
            output.extend(report)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(output[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(output)


if __name__ == '__main__':
    main()
