"""Pulse profiles in the four fixed overlaps and two-event controls."""
from collections import defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, combinations, groupby
from pathlib import Path
from statistics import median
import sys
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
TARGETS = [tuple(range(i, i + 3)) for i in (418, 859, 1169, 1357)]
ECHO = {899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799}
MS = 10_000
MODES = ('main', 'wide', 'above2.72', 'interior', 'grid')


class Row(NamedTuple):
    block: tuple
    times: tuple
    pulse: tuple

    @property
    def tag(self):
        return self.block[0]


class Link(NamedTuple):
    a: int
    b: int
    usual: bool


class Profile(NamedTuple):
    value: F
    low: F
    high: F
    count: int


def tick(field):
    return round(Decimal(field or '0') * 10**7)


def read(root):
    path = root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv'
    if sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError(path.name)
    rows, tags, bad = {}, defaultdict(list), []
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, d in enumerate(csv.DictReader(f), 2):
            key = d['Tag'], d['REC'], d['Bout']
            n = int(d['nClicks'])
            gaps = [tick(d[f'ICI{j}']) for j in range(1, 41)]
            t = tuple(accumulate((g for g in gaps if g > 0), initial=tick(d['TsTo'])))
            pulse = []
            if len(t) == n and all(g > 0 for g in gaps[:n-1]):
                for j in range(1, n+1):
                    v = Decimal(d[f'IPI{j}'] or '0')
                    pulse.append(F(v) if v.is_finite() and 1 <= v <= 10 else None)
            else:
                bad.append(i)
            rows[i] = Row(key, t, tuple(pulse))
            tags[key[0]].extend((u, i) for u in t)
    # Minimum distance to a mark belonging to another row, up to 10 ms.
    near, rates = {}, {}
    for tag, marks in sorted(tags.items()):
        marks.sort()
        lines = sorted({i for _, i in marks})
        values = [v for i in lines for v in rows[i].pulse if v is not None]
        rates[tag] = min((120, 125), key=lambda h: sum(abs(v - F(round(h*v), h)) for v in values))
        for k, (t, i) in enumerate(marks):
            j = k-1
            while j >= 0 and t-marks[j][0] <= 10*MS:
                u, other = marks[j]
                if i != other:
                    for m in ((t, i), (u, other)):
                        near[m] = min(near.get(m, 10*MS), t-u)
                j -= 1
        print('tag', tag, len(lines), marks[0][0]/1e7, marks[-1][0]/1e7, rates[tag])
    print('rows', len(rows), 'bad indexing', bad, 'near 1/10 ms',
          sum(d <= MS for d in near.values()), len(near))
    return rows, near, rates


def positions(i, r, near, mode):
    if i-2 in ECHO:
        return []
    cutoff = 10*MS if mode == 'wide' else MS
    keep = [j for j, t in enumerate(r.times) if near.get((t, i), 11*MS) > cutoff]
    return keep[1:-1] if mode == 'interior' else keep


def readings(i, r, near, rates, mode):
    if not r.pulse:
        return []
    keep = positions(i, r, near, mode)
    values = [r.pulse[j] for j in keep if r.pulse[j] is not None]
    if mode == 'above2.72':
        return [v for v in values if v > F('2.72')]
    if mode == 'grid':
        h = rates[r.tag]
        return [F(round(v*h), h) for v in values]
    return values


def profile(values):
    if len(values) < 3:
        return None
    v = sorted(values)
    # The smallest and largest medians follow deletion of an extreme.
    return Profile(median(v), median(v[:-1]), median(v[1:]), len(v))


def gaps(ids, profiles):
    if any(profiles[i] is None for i in ids):
        return None
    order = [profiles[i] for i in sorted(ids, key=lambda i: (profiles[i].value, i))]
    full = min(b.value - a.value for a, b in zip(order, order[1:]))
    worst = min(b.low - a.high for a, b in zip(order, order[1:]))
    return full, worst


def fmt(values):
    return '-' if values is None else ','.join(f'{float(v):.7f}' for v in values)


def tally(cases, profiles, cutoff=F('0.10')):
    scores = [gaps(ids, profiles) for ids in cases]
    known = [s for s in scores if s is not None]
    return (len(scores), len(scores)-len(known), sum(s[0] > cutoff for s in known),
            sum(s[1] > cutoff for s in known))


def overlap(rows, ids):
    return min(rows[i].times[-1] for i in ids) - max(rows[i].times[0] for i in ids)


def triples(rows):
    active = defaultdict(list)
    for i, r in sorted(rows.items(), key=lambda item: (item[1].times[0], item[0])):
        here = [j for j in active[r.block] if rows[j].times[-1] > r.times[0]]
        if r.times[-1] > r.times[0]:
            for j, k in combinations(here, 2):
                yield (j, k, i)
            here.append(i)
        active[r.block] = here


def links(rows):
    path = ROOT / 'tools/coda-pairs.csv'
    if sha256(path.read_bytes()).hexdigest() != '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b':
        raise ValueError(path.name)
    with path.open(newline='') as f:
        for d in csv.DictReader(f):
            if d['table'] != 'S19A' or int(d['part']) or int(d['together']) < 4:
                continue
            a, b = sorted((int(d['line']), int(d['other_line'])), key=lambda i: rows[i].tag)
            assert rows[a].tag < rows[b].tag and rows[a].tag[2:5] == rows[b].tag[2:5]
            yield Link(a, b, bool(int(d['usual_rule'])))


def controls(rows, matches):
    groups = defaultdict(list)
    for link in matches:
        groups[rows[link.a].block, rows[link.b].block].append(link)
    for group in groups.values():
        for x, y in combinations(sorted(group), 2):
            ids = x.a, x.b, y.a, y.b
            if len(set(ids)) == 4 and min(overlap(rows, ids[::2]), overlap(rows, ids[1::2])) > 0:
                yield ids, x.usual and y.usual


def omit(ids, k):
    return ids[:k] + ids[k+1:]


def summarize(cases, profiles, cutoff=F('0.10')):
    variants = [[omit(ids, k) for k in range(4)] for ids in cases]
    complete = [tally(v, profiles, cutoff) for ids, v in zip(cases, variants)
                if all(profiles[i] for i in ids)]
    # Each complete group gives four choices. Report any / all / none.
    summary = [(sum(t[j] > 0 for t in complete), sum(t[j] == 4 for t in complete),
                sum(t[j] == 0 for t in complete)) for j in (2, 3)]
    return tally([s for v in variants for s in v], profiles, cutoff), len(complete), summary


def repeats(ids, rows, profiles):
    start, end = min(rows[i].times[0] for i in ids), max(rows[i].times[-1] for i in ids)
    candidates = [i for i, r in rows.items() if r.block == rows[ids[0]].block and profiles[i]]
    sides = [[i for i in candidates if 0 < start-rows[i].times[-1] <= 30*10**7],
             [i for i in candidates if 0 < rows[i].times[0]-end <= 30*10**7]]
    counts = [tuple(sum(abs(profiles[i].value-profiles[j].value) <= F('.05') for j in side)
                    for side in sides) if profiles[i] else None for i in ids]
    return tuple(map(len, sides)), counts


def report(rows, near, rates):
    raw = list(triples(rows))
    matches = list(links(rows))
    singles = [(x.a, x.b) for x in matches]
    groups = dict(controls(rows, matches))
    panels = {'all': list(groups), 'usual': [g for g in groups if groups[g]],
              'clocks': [g for g in groups if not {rows[i].tag for i in g} & {'sw078c', 'sw091a'}]}
    for ids in TARGETS:
        spans = [[rows[i].times[j] for j in positions(i, rows[i], near, 'interior')] for i in ids]
        margin = min(s[-1] for s in spans) - max(s[0] for s in spans)
        assert margin > 0 and not any(set(ids).intersection(pair) for pair in singles)
        print('common ms', ids, margin/MS)
    print('tallies: total, unknown, intact, robust. Then complete groups and any/all/none.')
    for mode in MODES:
        values = {i: readings(i, r, near, rates, mode) for i, r in rows.items()}
        p = {i: profile(v) for i, v in values.items()}
        print('mode', mode, 'usable rows', sum(bool(x) for x in p.values()))
        for ids in TARGETS:
            result = gaps(ids, p)
            print('target', mode, ids[0], [len(values[i]) for i in ids],
                  [fmt(p[i][:3]) if p[i] else '-' for i in ids], 'gaps', fmt(result),
                  'radius', fmt([result[0]/2]) if result else '-', 'flanks', repeats(ids, rows, p))
        for cutoff in ([F('.10'), F('.05'), F('.20')] if mode == 'main' else [F('.10')]):
            print('summary', mode, float(cutoff), 'targets', tally(TARGETS, p, cutoff),
                  'raw', tally(raw, p, cutoff), 'links', tally(singles, p, cutoff))
            for panel, cases in panels.items():
                print('panel', mode, float(cutoff), panel, summarize(cases, p, cutoff))
        if mode != 'main':
            continue
        def day(ids):
            return rows[ids[0]].tag[2:5]
        for label, cases in [('targets', TARGETS), ('raw', raw), ('links', singles), *panels.items()]:
            score = summarize if label in panels else tally
            for d, group in groupby(sorted(cases, key=day), day):
                print('day', label, d, score(list(group), p),
                      'omit', score([g for g in cases if day(g) != d], p))
        for k in range(4):
            print('omit position', k, tally([omit(g, k) for g in groups], p))
        for g in groups:
            print('group', day(g), g, groups[g], [fmt(gaps(omit(g, k), p)) for k in range(4)])
        for ids in raw:
            print('triple', day(ids), ids, fmt(gaps(ids, p)))


if __name__ == '__main__':
    report(*read(Path(sys.argv[1])))
