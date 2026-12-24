"""Count errors forced by accepting a winner at its two nearest distances."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path
from statistics import median
from typing import NamedTuple

SOURCE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
# Suspected releases from dive.py, in tag seconds.
RELEASE = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
               sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)


def mad(a):
    center = median(a)
    return median(abs(x - center) for x in a)


def visits(path, batches=None):
    intervals = {}
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError('Check S19A file version and line endings')
    counts, marks, groups = Counter(), defaultdict(list), defaultdict(list)
    disputed = set()
    with path.open(encoding='utf-8', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            counts['all'] += 1
            if r['Focal'] != '1.0':
                continue
            counts['focal'] += 1
            tag, name, n = r['Tag'], r['Name'], int(r['nClicks'])
            d, m, y = r['Date'].replace('מרץ', '03').replace('מאי', '05').split('-')
            day, time = date(int(y), int(m), int(d)), F(r['TsTo'])
            # All focal credits can veto a call, even on an unnamed tag.
            gaps = [r[f'ICI{k}'] for k in range(1, min(n, 41))]
            if len(gaps) == n-1 and all(gaps):
                g = tuple(map(F, gaps))
                for j, other, h in marks[day, n]:
                    if tag != other and all(abs(a-b) <= F(1, 500) for a, b in zip(g, h)):
                        disputed.update((i, j))
                marks[day, n].append((i, tag, g))
            else:
                counts['incomplete gaps'] += 1
            if not name or name == 'UNID' or r['IDN'] in ('', '0', '9999'):
                counts['unnamed'] += 1
                continue
            if tag in RELEASE and time >= RELEASE[tag] - 30:
                counts['release'] += 1
                continue
            vals = [r[f'IPI{k}'] for k in range(1, min(n, 40)+1)]
            p = [F(v) for v in vals if v and isfinite(float(v)) and F(v) > 0 and F(v) != 65535]
            if len(p) < 3:
                counts['few IPIs'] += 1
                continue
            groups[day, tag, name].append((time, i, n, median(p), mad(p)))
            if batches is not None:
                intervals[i] = list(map(float, p))
    result = []
    for (day, tag, name), group in sorted(groups.items()):
        rows = sorted(r for r in group if r[1] not in disputed)
        counts['disputed rows'] += len(group) - len(rows)
        counts['after screen'] += len(rows)
        counts['reported clicks'] += sum(r[2] for r in rows)
        if len(rows) < 10:
            print('short', tag, len(rows))
            continue
        _, lines, clicks, centers, spreads = zip(*rows[:10])
        if batches is not None:
            batches[day, tag] = [intervals[i] for i in lines]
        profile = (median(centers), mad(centers), median(spreads))
        counts['selected clicks'] += sum(clicks)
        print('use', day, tag, name, *lines)
        result.append((day, tag, name, profile))
    print(dict(counts))
    return result


class Choice(NamedTuple):
    tag: str
    kind: str
    winner: str
    x: F
    y: F


def compare(data, width, verbose=False):
    choices = []
    for day, tag, name, q in data:
        refs = {}
        for earlier, _, who, p in data:
            if earlier < day:
                refs.setdefault(who, p)
        ranks = sorted((sum(abs(a-b) for a, b in zip(q[:width], p)), who)
                       for who, p in refs.items())
        known = name in refs
        for masked in range(1 + known):
            order = [(v, w) for v, w in ranks if not masked or w != name]
            kind = 'mask' if masked else ('return' if known else 'new')
            if len(order) < 2 or order[0][0] == order[1][0]:
                if verbose:
                    print('skip', tag, kind, len(order))
                continue
            (x, winner), (y, second) = order[:2]
            if kind == 'return':
                kind = 'hit' if winner == name else 'miss'
            choices.append(Choice(tag, kind, winner, x, y))
            if verbose:
                print(kind, tag, name, len(order), winner, second,
                      f'{float(x):.9f}', f'{float(y):.9f}', f'{float(x/y):.6f}')
            if verbose and masked:
                # Same query, equally many references, true name available.
                ratios = []
                for _, remove in order:
                    (u, first), (v, _) = [(a, b) for a, b in ranks if b != remove][:2]
                    if first == name and u < v:
                        ratios.append(u/v)
                print('matched', tag, 'correct', len(ratios), '/', len(order),
                      'masked ratio at least as convincing', sum(x/y <= r for r in ratios))
    return choices


RULES = {'nearest': lambda a, b: a.x <= b.x,
         'ratio': lambda a, b: a.x*b.y <= b.x*a.y,
         'both': lambda a, b: a.x <= b.x and a.y >= b.y}


def bounds(choices, verbose=False):
    hits = [q for q in choices if q.kind == 'hit']
    errors = [q for q in choices if q.kind != 'hit']
    result = []
    for label, stronger in RULES.items():
        # Each selected hit forces every stronger error. The union of
        # stronger regions is itself allowed, so this bound is attainable.
        forced = [{e for e in errors if stronger(e, h)} for h in hits]
        result.append(forced.count(set()))
        if verbose:
            curve = [min(len(set.union(*s)) for s in combinations(forced, k))
                     for k in range(1, len(hits)+1)]
            print(label, 'zero-error hits', result[-1], 'min errors by target', curve)
            if label == 'both':
                for h, group in zip(hits, forced):
                    print('forced by', h.tag, [(e.tag, e.kind) for e in sorted(group)])
    return result


def precision(choices):
    # Both ordered distances can move by at most epsilon. Allow opposite
    # shifts in every comparison and require the nearest name to stay fixed.
    twice = F(2, 1000)
    for h in choices:
        if h.kind in ('hit', 'miss'):
            block = [e.tag for e in choices if e.kind == 'new' and e.y-e.x > twice
                     and e.x + twice <= h.x and e.y >= h.y + twice]
            print('precision', h.tag, 'stable', h.y-h.x > twice, 'blockers', block)


def jitter(data, batches):
    """Retrospective sensitivity to the export grid, after reviewer feedback."""
    from random import Random

    def perturb(visit, rng):
        day, tag, name, _ = visit
        rate = 125 if tag == "sw134a" else 120
        calls = [[v + (rng.random() - 0.5) / rate for v in row]
                 for row in batches[day, tag]]
        centers = list(map(median, calls))
        profile = median(centers), mad(centers), median(map(mad, calls))
        return day, tag, name, profile

    returns = [q.tag for q in compare(data, 3) if q.kind in ('hit', 'miss')]
    print("seed tag miss abstain hit blocked_by_new blocked_by_any unblocked")
    for seed in (609, 634, 1634):
        rng = Random(seed)
        counts = defaultdict(Counter)
        ceilings = Counter()
        for _ in range(1000):
            choices = compare([perturb(v, rng) for v in data], 3)
            errors = [q for q in choices if q.kind != 'hit']
            free = 0
            for q in choices:
                if q.kind not in ('hit', 'miss'):
                    continue
                totals = counts[q.tag]
                totals[q.kind] += 1
                if q.kind == 'hit':
                    forced = [e for e in errors if RULES['both'](e, q)]
                    totals['new'] += any(e.kind == 'new' for e in forced)
                    totals['any'] += bool(forced)
                    free += not forced
            ceilings[free] += 1
        for tag in returns:
            c = counts[tag]
            print(seed, tag, c['miss'], 1000 - c['hit'] - c['miss'], c['hit'],
                  c['new'], c['any'], c['hit'] - c['any'])
        print(seed, 'zero-error ceilings', dict(sorted(ceilings.items())))


def main(path, stress=False):
    if stress:
        batches = {}
        data = visits(path, batches)
        return jitter(data, batches)
    data = visits(path)
    for width in [3, 1]:
        print('dimensions', width)
        choices = compare(data, width, True)
        print('twice as close', dict(Counter(q.kind for q in choices if 2*q.x <= q.y)))
        bounds(choices, True)
        if width == 3:
            precision(choices)
        print('unmasked')
        bounds([q for q in choices if q.kind != 'mask'], True)
        for day in sorted({r[0] for r in data}):
            left = compare([r for r in data if r[0] != day], width)
            print('omit', day, dict(Counter(q.kind for q in left)), bounds(left))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('table', type=Path)
    ap.add_argument('--jitter', action='store_true',
                    help='rebuild three-feature profiles under interval perturbations')
    args = ap.parse_args()
    main(args.table, args.jitter)
