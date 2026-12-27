"""Can whole labels, or whole marked series, share just two streams?"""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations, combinations_with_replacement
from pathlib import Path
import sys
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
FILES = {'S19A': 'S19A/dswp-2014-2016-retagged-maor-2025.csv',
         'S01': 'S01/sperm-whale-dialogues.csv'}
MS = 10000
ECHO = {899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799}
MODES = ('raw', 'screen', 'trim', 'both')


class Row(NamedTuple):
    line: int
    block: tuple
    role: int
    times: tuple

    @property
    def label(self):
        return self.block, self.role


def tick(s):
    return round(Decimal(s or '0') * 10**7)


def read(root, name):
    rel = FILES[name]
    path = root / rel
    digest = sha256(path.read_bytes()).hexdigest()
    pins = (ROOT / 'experiments/inputs.sha256').read_text().splitlines()
    if [digest, rel] not in [s.split() for s in pins]:
        raise ValueError(rel)
    blocks, tags, mismatch = defaultdict(list), defaultdict(list), []
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r.get('Tag', r['REC'][:6])
            key = tag, r['REC'], r.get('Bout', '')
            gaps = [tick(r['ICI'+str(j)]) for j in range(1, 41 if name == 'S19A' else 29)]
            times = tuple(accumulate((g for g in gaps if g > 0), initial=tick(r['TsTo'])))
            if len(times) != int(r['nClicks']):
                mismatch.append(i)
            blocks[key].append(Row(i, key, int(r['Whale']), times))
            tags[tag].extend((c, i) for c in times)
    shared = set()
    for marks in tags.values():
        marks.sort()
        for j, (c, i) in enumerate(marks):
            k = j-1
            while k >= 0 and c - marks[k][0] <= MS:
                if marks[k][1] != i:
                    shared.update([marks[k], (c, i)])
                k -= 1
    print(name, 'blocks', len(blocks), 'rows', sum(map(len, blocks.values())),
          'mismatched lines', mismatch, 'shared marks', len(shared))
    return blocks, shared


def intervals(rows, shared, mode, echoes):
    for r in rows:
        t = r.times
        if mode in ('screen', 'both'):
            if r.line-2 in echoes:
                continue
            t = [c for c in t if (c, r.line) not in shared]
        if mode in ('trim', 'both'):
            t = t[1:-1]
        if len(t) >= 2:
            yield t[0], r.line, t[-1]


def sweep(spans):
    """Inequalities and largest common triple. Greedy deletion runs separately."""
    edges, active, kept, deleted = [], {}, {}, []
    best = (0, ())
    depth = 0
    for start, i, end in sorted(spans):
        active = {j: t for j, t in active.items() if t > start}
        edges.extend((j, i, 1) for j in active)
        for j, k in combinations(active, 2):
            best = max(best, (min(end, active[j], active[k])-start, (j, k, i)))
        active[i] = end
        depth = max(depth, len(active))
        kept = {j: t for j, t in kept.items() if t > start}
        kept[i] = end
        if len(kept) > 2:
            drop = max(kept, key=lambda j: (kept[j], j))
            deleted.append(drop)
            del kept[drop]
    return edges, depth, best, deleted


def colour(edges):
    """An edge requires the same (0) or opposite (1) colour at its ends."""
    adj = defaultdict(list)
    for i, j, parity in edges:
        adj[i].append((j, parity))
        adj[j].append((i, parity))
    values = {}
    for start in adj:
        if start in values:
            continue
        values[start] = 0
        stack = [start]
        while stack:
            i = stack.pop()
            for j, parity in adj[i]:
                want = values[i] ^ parity
                if j in values and values[j] != want:
                    return None
                if j not in values:
                    values[j] = want
                    stack.append(j)
    return values


def classify(rows, edges, minimum=False):
    if colour(edges) is None:
        return 'impossible', ()
    labels = {r.line: r.label for r in rows}
    grouped = [(labels[i], labels[j], v) for i, j, v in edges]
    if colour(grouped) is not None:
        return 'whole', ()
    if not minimum:
        return 'split', ()
    counts = Counter(labels.values())
    keys = sorted(k for k in counts if counts[k] > 1)
    for size in range(1, len(keys)+1):
        for subset in combinations(keys, size):
            node = {i: i if label in subset else label for i, label in labels.items()}
            if colour((node[i], node[j], v) for i, j, v in edges) is not None:
                return 'split', tuple(k[1] for k in subset)
    raise AssertionError('free assignment was feasible')


class Result(NamedTuple):
    kind: str
    depth: int
    supported: int
    splits: tuple
    margin: int
    witness: tuple
    removed: list


def census(name, blocks, shared):
    raw_edges = {}
    roster = {k: Counter(r.role for r in rows) for k, rows in blocks.items()}
    multi = [k for k in blocks if len(roster[k]) >= 3]
    samples = {'multi': multi, 'repeated': [k for k in multi if sum(n>=2 for n in roster[k].values())>=3],
               'pair': [k for k in blocks if len(roster[k]) == 2],
               'no061': [k for k in multi if k[0][2:5] != '061']}
    if name == 'S19A':
        samples['tags'] = [k for k in multi if k[0] not in ('sw061b','sw078c','sw133b')
                           and k[0][2:5] not in ('119','090','091')]
    print('roster', Counter(map(len, roster.values())))
    for mode in MODES:
        results = {}
        for key, rows in blocks.items():
            spans = list(intervals(rows, shared, mode, ECHO if name == 'S19A' else set()))
            edges, depth, (margin, witness), removed = sweep(spans)
            kind, splits = classify(rows, edges, True)
            assert (kind == 'impossible') == (depth >= 3) == bool(removed) == bool(witness)
            if mode == 'raw':
                raw_edges[key] = edges
            present = {i for _, i, _ in spans}
            supported = len({r.role for r in rows if r.line in present})
            results[key] = Result(kind, depth, supported, splits, margin, witness, removed)
            if key in multi:
                print('block', name, mode, rows[0].line, key, len(rows), len(roster[key]), kind,
                      depth, supported, 'split', splits, 'ms', margin/MS, witness, 'drop', removed)
        for label, keys in samples.items():
            summary(label, name, mode, [results[k] for k in keys])
        for day in sorted({k[0][2:5] for k in multi}):
            summary(day, name, mode, [results[k] for k in multi if k[0][2:5] == day])
            summary('omit'+day, name, mode, [results[k] for k in multi if k[0][2:5] != day])
    return raw_edges, set(multi)


def summary(label, name, mode, cases):
    print(label, name, mode, len(cases), Counter(q.kind for q in cases),
          'one', sum(q.depth <= 1 for q in cases), '3+ supported', sum(q.supported >= 3 for q in cases),
          'splits', Counter(len(q.splits) for q in cases if q.splits),
          'drops', sum(len(q.removed) for q in cases))


def links(rows, minimum):
    path = ROOT / 'tools/coda-pairs.csv'
    if sha256(path.read_bytes()).hexdigest() != '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b':
        raise ValueError(path.name)
    with path.open() as f:
        for r in csv.DictReader(f):
            if r['table'] == 'S19A' and not int(r['part']) and int(r['together']) >= minimum:
                a, b = rows[int(r['line'])], rows[int(r['other_line'])]
                assert a.block[0][2:5] == b.block[0][2:5]
                yield tuple(sorted([a, b], key=lambda z: z.block))


def lag_edges(pairs, shared, allowance):
    tracks = defaultdict(list)
    for a, b in pairs:
        matches = [(x, y) for x in a.times for y in b.times
                   if abs((x-a.times[0]) - (y-b.times[0])) <= MS]
        left, right = Counter(x for x, y in matches), Counter(y for x, y in matches)
        points = [(x+y, y-x) for x, y in matches if left[x] == right[y] == 1
                  and (x, a.line) not in shared and (y, b.line) not in shared]
        if len(points) >= 3:
            tracks[a.block, b.block].append((a.line, points))
    edges = []
    for group in tracks.values():
        for (i, p), (j, q) in combinations_with_replacement(group, 2):
            # Stored midpoint is doubled. 0.006 times midpoint = 3/1000 times its double.
            if any(1000 * (abs(v-w) - allowance*MS) > 3*abs(s-t) for s,v in p for t,w in q):
                edges.append((i, j, 1))
    return edges, sum(map(len, tracks.values()))


def families(multi, pairs):
    adjacent = defaultdict(set)
    for a, b in pairs:
        adjacent[a.block].add(b.block)
        adjacent[b.block].add(a.block)
    seen = set()
    for seed in sorted(multi):
        if seed in seen:
            continue
        group, stack = {seed}, [seed]
        while stack:
            new = adjacent[stack.pop()] - group
            group.update(new)
            stack.extend(new)
        seen.update(group)
        yield group, [(a,b) for a,b in pairs if a.block in group]


def compare(blocks, shared, edges, multi, minimum):
    rows = {r.line: r for group in blocks.values() for r in group}
    pairs = list(links(rows, minimum))
    counts = Counter()
    for group, selected in families(multi, pairs):
        local = [r for k in sorted(group) for r in blocks[k]]
        diff = [edge for k in group for edge in edges[k]]
        linked = diff + [(a.line, b.line, 0) for a,b in selected]
        outcomes = [classify(local, e)[0] for e in (diff, linked)]
        extra = []
        if minimum == 4:
            for allowance in (2, 4):
                more, usable = lag_edges(selected, shared, allowance)
                extra.append((usable, len(more), [i for i,j,_ in more if i == j]))
                outcomes.append(classify(local, linked + more)[0])
        counts[bool(selected), *outcomes] += 1
        if selected:
            print('family', minimum, [blocks[k][0].line for k in sorted(group)],
                  'multi', len(group & multi), 'links', len(selected), outcomes, extra)
    print('families', minimum, 'all links', len(pairs), 'counts', counts)


if __name__ == '__main__':
    data = Path(sys.argv[1])
    blocks, shared = read(data, 'S19A')
    edges, multi = census('S19A', blocks, shared)
    for threshold in (4, 3):
        compare(blocks, shared, edges, multi, threshold)
    census('S01', *read(data, 'S01'))
