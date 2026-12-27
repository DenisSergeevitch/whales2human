"""Descriptive challenges following the two-stream census."""
from collections import Counter, defaultdict, deque
from functools import cache
import csv
from itertools import permutations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def label_maps(rows):
    # First preference fixed at zero since reversing both colours costs nothing.
    labels = sorted({r.label for r in rows})
    for tail in product((0, 1), repeat=len(labels)-1):
        m = dict(zip(labels, (0,) + tail))
        yield {r.line: m[r.label] for r in rows}


def whole_maps(rows, diff):
    for m in label_maps(rows):
        if all(m[i] != m[j] for i, j, _ in diff):
            yield m


def exceptions(rows, edges):
    """Minimum row exceptions over all preferences and feasible row flips."""
    colours = run.colour(edges)
    if colours is None:
        return None
    adj = defaultdict(set)
    for i, j, _ in edges:
        adj[i].add(j)
        adj[j].add(i)
    remaining = set(colours)
    components = []
    while remaining:
        group = {remaining.pop()}
        todo = list(group)
        while todo:
            new = adj[todo.pop()] & remaining
            todo.extend(new)
            group.update(new)
            remaining.difference_update(new)
        components.append(group)

    def cost(prefs):
        # Isolated rows can take their preference without any exception.
        score = 0
        for group in components:
            n = sum(prefs[i] != colours[i] for i in group)
            score += min(n, len(group)-n)
        return score

    return min(map(cost, label_maps(rows)))


def spans(rows, shared, mode):
    return run.intervals(rows, shared, mode, run.ECHO)


def reconcile(rows, diff, matches):
    """Can any number of voices satisfy all equalities and inequalities?"""
    names = {r.line: r.label for r in rows}
    forbidden, bundles = {}, defaultdict(list)
    for i, j, _ in diff:
        forbidden.setdefault((names[i], names[j]), (i, j))
    for i, j, _ in matches:
        bundles[tuple(sorted([names[i], names[j]]))].append((i, j))

    def conflict(active):
        adj = defaultdict(list)
        for u, v in sorted(active):
            adj[u].append((v, (u, v)))
            adj[v].append((u, (u, v)))
        shortest = None
        for (u, v), edge in forbidden.items():
            queue = deque([(u, ())])
            seen = {u}
            while queue:
                current, path = queue.popleft()
                if current == v:
                    if shortest is None or len(path) < len(shortest[0]):
                        shortest = path, edge
                    break
                for other, link in adj[current]:
                    if other not in seen:
                        seen.add(other)
                        queue.append((other, path + (link,)))
        return shortest

    @cache
    def cost(active):
        found = conflict(active)
        if found is None:
            return 0
        # All copies of at least one equality in this path must be removed.
        return min(len(bundles[e]) + cost(active - {e}) for e in found[0])

    active = frozenset(bundles)
    bad = conflict(active)
    if bad:
        path, edge = bad
        return 'inconsistent', cost(active), edge, [bundles[e][0] for e in path]
    if run.classify(rows, diff + matches)[0] == 'whole':
        return 'two suffice', 0
    labels = sorted(set(names.values()))
    for tail in product(range(3), repeat=len(labels)-1):
        m = dict(zip(labels, (0,) + tail))
        if all(m[u] != m[v] for u,v in forbidden) and all(m[u] == m[v] for u,v in active):
            return 'three suffice', 0
    return 'more than three', 0


def certificate(rows, diff, matches, discarded):
    """Match each discarded link to a different kept link it contradicts."""
    label = {r.line: r.label for r in rows}
    forbidden = {frozenset((label[i], label[j])) for i, j, _ in diff}
    names = {(i, j): {label[i], label[j]} for i, j, _ in matches}
    kept = sorted(set(names) - set(discarded))
    # Two links sharing one label force the other two labels to agree.
    options = {e: [f for f in kept if (names[e] ^ names[f]) in forbidden]
               for e in discarded}
    paired = {}

    def augment(e, seen):
        for f in options[e]:
            if f not in seen:
                seen.add(f)
                if f not in paired or augment(paired[f], seen):
                    paired[f] = e
                    return True
        return False

    for e in discarded:
        if not augment(e, set()):
            raise ValueError('No matching lower bound from two-link conflicts')
    return sorted((e, f) for f, e in paired.items())


def fewest_violations(maps, matches):
    return min(([(i, j) for i, j, _ in matches if m[i] != m[j]] for m in maps), key=len)


def cross_tag(blocks, shared, multi, pairs):
    with (run.ROOT / 'tools/coda-pairs.csv').open() as f:
        usual = {frozenset([int(r['line']), int(r['other_line'])]) for r in csv.DictReader(f)
                 if r['table'] == 'S19A' and int(r['usual_rule'])}
    for group, selected in run.families(multi, pairs):
        if not selected:
            continue
        rows = [r for k in group for r in blocks[k]]
        eq = [(a.line, b.line, 0) for a, b in selected]
        narrow = [e for e in eq if frozenset(e[:2]) in usual]
        first = sorted(blocks[k][0].line for k in group)
        kinds = []
        for mode in ('both', 'screen', 'raw'):
            diff = [e for k in group for e in run.sweep(spans(blocks[k], shared, mode))[0]]
            kinds.append(run.classify(rows, diff + eq)[0])
        print('family', first, 'raw screen both', kinds[::-1])
        if kinds[-1] == 'impossible':
            continue
        if kinds[-1] == 'split':
            trimmed = [e for k in sorted(group)
                       for e in run.sweep(spans(blocks[k], shared, 'both'))[0]]
            for mode, constraints in [('raw', sorted(diff)), ('both', trimmed)]:
                for subset in (eq, narrow):
                    result = reconcile(rows, constraints, subset)
                    print('chain', first[0], mode, len(subset), result)
                    # Verify the upper bound with a two-stream map and the
                    # lower bound with disjoint pairs, even for unlimited streams.
                    dropped = fewest_violations(whole_maps(rows, constraints), subset)
                    proof = certificate(rows, constraints, subset, dropped)
                    assert len(proof) == result[1]
                    print('disjoint pairs', len(proof), proof)
        maps = list(whole_maps(rows, diff))
        for matches in (eq, narrow):
            best = fewest_violations(maps, matches)
            print('links', len(matches), 'minimum removed', len(best), 'one solution', best)
        print('row exceptions', exceptions(rows, diff+eq), 'of', len(rows))


def minimum_trim(series):
    best = min(len(t)-1 for t in series)
    for a, b in permutations(series, 2):
        for i in range(len(a)-1):
            for j in range(len(b)-1):
                if a[-1-i] <= b[j]:
                    best = min(best, i+j)
    return best


def individual(root, blocks, shared, index, multi):
    durations, bad = {}, set()
    with (root / run.FILES['S19A']).open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            durations[i] = run.tick(r['Duration'])
            if int(r['nClicks']) != len(index[i].times):
                bad.add(i)
            if i == 3608:
                print('stray', r['ICI40'], durations[i], index[i].times[-2]-index[i].times[0])
    with (run.ROOT / 'tools/coda-pairs.csv').open() as f:
        paired = {int(r[k]) for r in csv.DictReader(f) if r['table'] == 'S19A'
                  for k in ('line', 'other_line')}
    counts, totals = Counter(), Counter()
    for k, rows in blocks.items():
        if len({r.role for r in rows}) < 2:
            continue
        raw = list(spans(rows, shared, 'raw'))
        edges, depth, witness, _ = run.sweep(raw)
        kind = run.classify(rows, edges)[0]
        if k in multi:
            n = sum(1 for _ in whole_maps(rows, edges))
            counts[n] += 1
            if kind == 'split':
                groups = defaultdict(list)
                for i, j, _ in edges:
                    groups[tuple(sorted([index[i].role, index[j].role]))].append((i,j))
                print('split', rows[0].line, exceptions(rows, edges),
                      [(roles, len(v), v[0]) for roles, v in groups.items()])
            ms, lines = run.sweep(spans(rows, shared, 'both'))[2]
            if lines:
                series = [[c for c in index[i].times if (c,i) not in shared] for i in lines]
                print('triple', lines, [index[i].role for i in lines], ms/run.MS,
                      'linked', sorted(paired.intersection(lines)), 'minimum trims', minimum_trim(series))
        elif depth >= 3:
            print('control triple', rows[0].line, witness)
        for option, data in [
            ('raw', raw),
            ('no-stray', [(a,i,b if i != 3608 else index[i].times[-2]) for a,i,b in raw]),
            ('no-mismatch', [(a,i,b) for a,i,b in raw if i not in bad]),
            ('duration', [(r.times[0],r.line,r.times[0]+durations[r.line]) for r in rows
                          if durations[r.line] > 0])]:
            result = run.classify(rows, run.sweep(data)[0])[0]
            totals[option, 'multi' if k in multi else 'pair', result] += 1
            if result != kind:
                print('changed', option, rows[0].line, kind, result)
    print('maps', counts)
    print('totals', sorted(totals.items()))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    blocks, shared = run.read(root, 'S19A')
    index = {r.line: r for group in blocks.values() for r in group}
    multi = {k for k, rows in blocks.items() if len({r.role for r in rows}) >= 3}
    cross_tag(blocks, shared, multi, list(run.links(index, 4)))
    individual(root, blocks, shared, index, multi)
