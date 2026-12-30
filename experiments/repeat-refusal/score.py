"""Measure selection and naming errors separately. Python 3.10+."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
TAGS = {14: '106a 114a 119a', 15: '061b 078a 085a 090a 091a 097a 100a',
        16: '103a 115b 133a 134a'}
YEAR = {'sw'+tag: y for y, tags in TAGS.items() for tag in tags.split()}
HIDE = ('1+1+3', '5R1', '5R2', '5R3', '2+3')


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'wrong input: {path.name}')
    with path.open(encoding='latin1', newline='') as f:
        return list(csv.DictReader(f))


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    bout: str
    role: str
    start: Decimal
    end: Decimal
    duration: Decimal
    g: str
    x: tuple


def records(path):
    raw = read(path, '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    pairs = read(ROOT/'tools/coda-pairs.csv',
                 '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    bounds = read(ROOT/'experiments/behaviour-labels/deployments.csv',
                  'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    limits = {'sw'+r['tag'][-4:]: (Decimal(r['on_whale_s']), Decimal(r['off_whale_s']))
              for r in bounds}
    disputed = set()
    for r in pairs:
        if r['table'] == 'S19A':
            i, j = int(r['line']), int(r['other_line'])
            if raw[i-2]['Whale'] == raw[j-2]['Whale'] == '1':
                disputed.update((i, j))
    groups, tags = defaultdict(list), defaultdict(list)
    counts, usable = Counter(), []
    for line, r in enumerate(raw, 2):
        tag = r['Tag']
        if tag not in YEAR:
            counts['other_view'] += 1
            continue
        t = Decimal(r['TsTo'])
        gaps = [Decimal(r[f'ICI{i}'] or '0') for i in range(1, 41)]
        end = t + sum(gaps[:4])
        lo, hi = limits[tag]
        if r['nClicks'] != '5':
            why = 'count'
        elif min(gaps[:4]) < Decimal('.015') or max(gaps[4:]) > 0:
            why = 'gaps'
        elif not lo <= t <= end <= hi:
            why = 'bounds'
        elif line in disputed:
            why = 'disputed'
        else:
            why = 'ok'
        counts[why] += 1
        x = tuple(map(math.log, gaps[:4])) if why == 'ok' else ()
        mark = Mark(line, tag, r['Bout'], r['Whale'], t, end, Decimal(r['Duration']),
                    r['guy_coda_type'], x)
        groups[tag, r['REC'], mark.bout].append(mark)
        tags[tag].append(mark)
        if x:
            usable.append(mark)
    print('rows', len(raw), dict(counts))
    counts, triples, clear = Counter(), [], set()
    for rows in groups.values():
        rows.sort(key=lambda m: (m.start, m.line))
        counts_by_time = Counter(m.start for m in rows)
        for b, a, z in zip(rows, rows[1:], rows[2:]):
            tri = b, a, z
            if any(counts_by_time[m.start] > 1 for m in tri):
                why = 'tie'
            elif b.role != z.role or b.role == a.role:
                why = 'roles'
            elif max(a.start-b.start, z.start-a.start) > 10:
                why = 'delay'
            elif not all(m.x for m in tri):
                why = 'unusable'
            elif b.end >= a.start or a.end >= z.start:
                why = 'overlap'
            else:
                why = 'ok'
                triples.append(tri)
                if not any(m not in tri and b.start-2 <= m.start <= z.end and
                           (m.start >= b.start or m.start+m.duration >= b.start)
                           for m in tags[b.tag]):
                    clear.add(z.line)
            counts[why] += 1
    print('triples', sum(counts.values()), dict(counts), 'clear', len(clear))
    return usable, triples, clear


def neighbours(rows):
    # Store only the nearest example per label in each opposite year.
    result = {}
    for q in rows:
        by_year = defaultdict(dict)
        for r in rows:
            y = YEAR[r.tag]
            if y != YEAR[q.tag]:
                key = math.dist(q.x, r.x), r.line, r.g
                if r.g not in by_year[y] or key < by_year[y][r.g]:
                    by_year[y][r.g] = key
        result[q.line] = by_year
    return result


def classify(rows, near, test, hide):
    train = set(TAGS) - {test}
    library = [r for r in rows if YEAR[r.tag] in train and r.g != hide]
    vocab = {r.g for r in library}

    def nearest(q):
        return min(v for y in train for k, v in near[q.line].get(y, {}).items()
                   if k != hide)

    distances = sorted(nearest(q)[0] for q in library
                       if any(q.g in near[q.line].get(y, {}) for y in train))
    if not distances:
        raise ValueError('unsupported fold')
    cutoff = distances[(4*len(distances)-1)//5]
    output = {}
    counts = Counter()
    for q in rows:
        if YEAR[q.tag] == test:
            d, _, name = nearest(q)
            known = q.g in vocab
            output[q.line] = (name, d <= cutoff, known)
            counts[known, 'all'] += 1
            counts[known, 'issued'] += d <= cutoff
            counts[known, 'right'] += d <= cutoff and name == q.g
    print(test, hide, len(library), len(distances), round(cutoff, 6),
          *(counts[k, s] for k in (True, False) for s in ('all', 'issued', 'right')))
    return output


@dataclass(frozen=True)
class Case:
    tri: tuple
    hide: str
    names: tuple
    take: bool
    unknown: str

    @property
    def tag(self):
        return self.tri[0].tag

    @property
    def gold(self):
        return tuple(m.g for m in self.tri)


def make(tri, hide, output):
    names, accept, known = zip(*(output[m.line] for m in tri))
    unknown = ''.join(k for k, ok in zip('BAZ', known) if not ok)
    return Case(tri, hide, names, all(accept), unknown)


def repeat(forms):
    return forms[0] == forms[2]


def matches(forms):
    return forms[1] == forms[2]


def report(title, cases):
    kept = [c for c in cases if c.take]
    parts = defaultdict(list)
    for c in cases:
        parts[c.tag, c.hide].append(c)
    random = sum(sum(c.take for c in group)*mean(repeat(c.names) for c in group)
                 for group in parts.values())
    g, forced, selected, named = (sum(repeat(getattr(c, field)) for c in sample)
                                 for sample in (cases, kept) for field in ('gold', 'names'))
    print(title, len(cases), g, forced, len(kept), selected, named, round(random, 3),
          *(sum(matches(getattr(c, f)) for c in sample)
            for sample in (cases, kept) for f in ('gold', 'names')))
    if kept:
        truth = g/len(cases)
        return (forced/len(cases)-truth, selected/len(kept)-truth,
                (named-selected)/len(kept), named/len(kept)-truth, random/len(kept)-truth)


def diagnostics(cases, show_errors=True):
    cells = defaultdict(list)
    if show_errors:
        print('repeat errors: prior cue return CSV lines, deletion, forced error, issued')
    for c in cases:
        b, a, z = c.tri
        if show_errors and repeat(c.gold) != repeat(c.names):
            print(b.line, a.line, z.line, c.hide, 'miss' if repeat(c.gold) else 'false', int(c.take))
        if c.take:
            cells[c.tag, b.bout, c.hide, b.g].append(c)
    changed = shifted = 0
    for group in cells.values():
        group.sort(key=lambda c: (c.tri[1].start, c.tri[1].line))
        for i, c in enumerate(group):
            other = group[(i+len(group)//2) % len(group)].gold[1]
            changed += other != c.gold[1]
            shifted += other == c.gold[2]
    print('changed cues, shifted matches', changed, shifted)
    for sample in (cases, [c for c in cases if c.take]):
        print('unknown positions', dict(sorted(Counter(c.unknown for c in sample).items())))
        choices = [c for c in sample if c.gold[0] != c.gold[1]]
        print('G choices, own/A by G, own/A by predicted, predicted ties', len(choices),
              *(sum(score(getattr(c, f)) for c in choices)
                for f in ('gold', 'names') for score in (repeat, matches)),
              sum(c.names[0] == c.names[1] for c in choices))


def main(path):
    rows, triples, clear = records(path)
    near = neighbours(rows)
    print('held year, hide, fit, calibrate, cutoff, known/accepted/right, unknown/accepted/right')
    models = {hide: {i: p for y in TAGS for i, p in classify(rows, near, y, hide).items()}
              for hide in ('full', *HIDE)}
    cases = [make(tri, h, models[h]) for tri in triples for h in HIDE if h in {m.g for m in tri}]
    dates = sorted({c.tag for c in cases})
    print('unique triples, rows, dates', len({c.tri for c in cases}),
          len({m for c in cases for m in c.tri}), len(dates))
    print('sample N G forced kept keptG named random_expected A(G forced keptG named)')
    report('intact', [make(t, 'full', models['full']) for t in triples])
    report('paired_intact', [make(c.tri, c.hide, models['full']) for c in cases])
    errors = report('hidden', cases)
    print('signed errors forced, selection, naming, total, random', errors)
    report('clear', [c for c in cases if c.tri[2].line in clear])
    for h in HIDE:
        report(h, [c for c in cases if c.hide == h])
    for tag in YEAR:
        report(tag, [c for c in cases if c.tag == tag])
    for tag in dates:
        report('without_'+tag, [c for c in cases if c.tag != tag])
    diagnostics(cases)
    print('post hoc: intact, then every triple under each deletion')
    diagnostics([make(t, 'full', models['full']) for t in triples], False)
    all_cases = [make(t, h, models[h]) for t in triples for h in HIDE]
    report('all', all_cases)
    # A triple can survive several omissions. Count it once at each multiplicity.
    uses = Counter(c.tri for c in all_cases if c.take)
    print('post hoc: deletions survived, distinct triples, G repeats')
    for count in range(len(HIDE)+1):
        subset = [t for t in triples if uses[t] == count]
        print(count, len(subset), sum(b.g == z.g for b, a, z in subset))
    report('unexposed', [c for c in all_cases if not c.unknown])
    report('clear_all', [c for c in all_cases if c.tri[2].line in clear])
    diagnostics(all_cases, False)
    for h in HIDE:
        report(h, [c for c in all_cases if c.hide == h])
    for tag in dates:
        report(tag, [c for c in all_cases if c.tag == tag])
        report('without_'+tag, [c for c in all_cases if c.tag != tag])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
