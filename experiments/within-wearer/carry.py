"""T-3022 post-score checks. Keep all exposure switches separate from Y."""
from collections import Counter, defaultdict
import csv
from dataclasses import replace
from itertools import combinations, groupby, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import L, M, read, counts, effects, fmt, summary, group, unit, chronology


def nonoverlap(rows):
    possible = feasible = 0
    for block in group(rows, lambda r: (r.unit, r.cluster)).values():
        choices = []
        for _, spell in groupby(block, lambda r: r.g):
            known = [r for r in spell if r.y >= 0]
            choices.append([(a, b) for a, b in combinations(known, 2) if a.x != b.x])
        for trip in zip(choices, choices[1:], choices[2:]):
            if not all(trip):
                continue
            possible += 1
            last = None
            for pairs in trip:
                stops = [b.stop for a, b in pairs if a.stop < b.begin
                         and (last is None or a.begin > last)]
                if not stops:
                    break
                last = min(stops)
            else:
                feasible += 1
            exhaustive = any(all(a.stop < b.begin for a, b in zip(seq, seq[1:]))
                             for t in product(*trip) for seq in [sum(t, ())])
            assert bool(stops) == exhaustive
    print('original-triples known feasible', possible, feasible)


def delta(rr):
    score = effects(counts(rr))
    return None if score is None else score[0][::2]


def flips(rr):
    d = delta(rr)
    if d is None or d[0]*d[1] >= 0:
        return '-'
    n = 0
    for i, r in enumerate(rr):
        a, b, _ = delta(rr[:i]+[replace(r, y=1-r.y)]+rr[i+1:])
        n += (a*d[0] <= 0 or b*d[1] <= 0)
    return n


def build(root, may, rows):
    if may:
        raw = M.load(root)
    else:
        L.U = L.SEC = 10**22
        raw, _ = L.load(root)
        with (root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv').open(encoding='utf-8-sig') as f:
            meta = dict(enumerate(csv.DictReader(f), 2))
    inputs = group(raw, lambda r: r.unit)
    sec = L.SEC
    links = defaultdict(Counter)
    immediate, past, multiple = [], [], []
    switches = Counter()
    for (u, _), block in group(rows, lambda r: (r.unit, r.cluster)).items():
        a = {w.line: w for w in inputs[u] if w.focal == 0}
        bs = sorted([w for w in inputs[u] if w.focal == 1], key=lambda r: (r.start, r.line))
        prior = None
        last, used = set(), set()
        for r in block:
            b, e = r.begin+7*sec, r.stop-4*sec
            j, = [j for j, w in enumerate(bs) if w.start == b and w.end == e]
            hist = {i for i, w in a.items() if b-7*sec < w.start <= b-sec}
            x = {i for i, w in a.items() if b-sec < w.start <= b and
                 any(b <= t <= e for t in w.clicks)}
            assert bool(hist) == r.g and bool(x) == r.x and not hist & x
            if prior is not None:
                real = j == prev_index+1
                if real:
                    assert (b <= prior.stop) == (prior.y == 1) or prior.y < 0
                assert last & hist == {i for i in last if sec <= b-a[i].start < 7*sec}
                if real and prior.y == 1:
                    forced = sec <= r.begin-prior.begin <= 6*sec
                    if forced:
                        assert last <= hist
                    switches['forced among previous X'] += int(forced and bool(last))
                    old = not prior.g and r.g
                    new = not immediate[-1].g and bool(hist-last)
                    switches['old', int(old), 'new', int(new)] += 1
                for lab, keep in [('adjacent', True), ('actual', real),
                                  ('actual-hit', real and prior.y == 1),
                                  ('low-high', not prior.g and r.g),
                                  ('actual-hit-low-high', real and prior.y == 1 and
                                   not prior.g and r.g)]:
                    if keep:
                        links[lab].update(n=1, X=int(bool(last)), shared=int(bool(last & hist)),
                                          sole=int(bool(hist) and hist <= last))
            immediate.append(replace(r, g=bool(hist-last)))
            past.append(replace(r, g=bool(hist-used)))
            if not may:
                z = meta[bs[j].line]
                slots = {int(meta[i]['Whale']) for i in hist
                         if meta[i]['REC'] == z['REC'] and meta[i]['Bout'] == z['Bout']
                         and int(meta[i]['Whale']) > 1}
                if not hist or len(slots) >= 2:
                    multiple.append(r)
            used.update(x)
            prior, last, prev_index = r, x, j
    print('links total priorX priorX-in-G sole-source-of-G')
    for lab, c in sorted(links.items()):
        print(lab, *(c[k] for k in ('n', 'X', 'shared', 'sole')))
    print('actual-hit forced if X', switches['forced among previous X'])
    print('actual-hit low-to-high old/new 00 01 10 11',
          *(switches['old', i, 'new', j] for i in (0, 1) for j in (0, 1)))
    return immediate, past, multiple


def same_weights(before, after):
    weights, base, changed = [], [], []
    candidate = group(after, unit)
    for u, rr in group(before, unit).items():
        a, b = effects(counts(rr)), effects(counts(candidate[u]))
        if a and b:
            weights.append(a[1])
            base.append(a[0][::2])
            changed.append(b[0][::2])
    for name, values in [('original', base), ('relabelled', changed)]:
        print('common units', len(weights), name,
              fmt(*(sum(w*v for w, v in zip(weights, col))/sum(weights) for col in zip(*values))))


def run(root, may):
    rows = read(root, may)
    now, past, several = build(root, may, rows)
    nonoverlap(rows)
    for name, data in [('delete-previous', now), ('delete-all', past)]:
        print(name, 'lost-G', sum(r.g for r in rows)-sum(r.g for r in data))
        summary(name, data)
        chronology(data)
        same_weights(rows, data)
    if not may:
        print('multi-slot total', len(several), 'miss/hit/unknown', counts(several))
        summary('multi-slot', several)
        summary('multi-slot-three', several, minimum=3)
    full = {u: rr for u, rr in group(rows, unit).items() if delta(rr) is not None}
    reps = Counter(rr[0].ident for rr in full.values())
    for u, rr in sorted(full.items()):
        if may:
            summary('omit-'+u, [r for r in rows if r.unit != u])
        if not may and reps[rr[0].ident] < 2:
            continue
        clean = [replace(r, g=r.clean[0], x=r.clean[1]) for r in rr]
        for lab, g in [('main', rr), ('screen', clean), ('previous', [r for r in now if r.unit == u]),
                       ('all', [r for r in past if r.unit == u])]:
            known = [r for r in g if r.y >= 0]
            d = delta(known)
            print(u, lab, len(known), 'breaks', flips(known), fmt(*d) if d else 'unsupported')


if __name__ == '__main__':
    for panel in [False, True]:
        run(Path(sys.argv[1]), panel)
