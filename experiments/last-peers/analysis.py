"""One-to-one same-recording comparisons with catalogue fragments."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

SHA = {
    'gulf': ('d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d',
             '525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41'),
    'pacific': ('f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944',
                '26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3')
}


def data(sea):
    groups = defaultdict(lambda: [[], []])
    day = {}
    for side, (file, grade) in enumerate([('codas', 'clear'), ('left-out', 'piece of a row')]):
        raw = Path(f'experiments/coda-catalogue/{file}-{sea}.csv').read_bytes()
        if sha256(raw).hexdigest() != SHA[sea][side]:
            raise ValueError('Expected #5722 tables')
        stats = Counter()
        chance = Fraction()
        for row in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
            rec, stem = row['recorder'], row['recording']
            start_day = stem[:8]
            n = int(row['nClicks'])
            if rec == 'dep04_s9' and start_day >= '20200402':
                stats['repeated release'] += 1
                continue
            if row['grade'] != grade:
                stats['other grade'] += 1
                continue
            if not 5 <= n <= 8:
                stats['other length'] += 1
                continue
            gaps = [Decimal(row[f'ICI{k}']) for k in range(1, n)]
            if min(gaps) <= 0:
                stats['bad gaps'] += 1
                continue
            start = Decimal(row['start_s'])
            level = Decimal(row['level_db'])
            hit = int(gaps[-1] > max(gaps[:-1]))
            assert hit == int(gaps.index(max(gaps)) == n-2)
            groups[rec, stem, n][side].append(
                (start, start+sum(gaps), sum(gaps[:2]), level, hit, row['coda']))
            d = row['utc'][:10].replace('-', '') or start_day
            day.setdefault(start_day, set()).add(d)
            day.setdefault(d, set()).add(start_day)
            stats['rows'] += 1
            stats['hits'] += hit
            chance += Fraction(1, n-1)
        ratio = float(stats['hits']/chance)
        print(sea, grade, dict(stats), 'times chance', f'{ratio:.6f}')
        if side == 0:
            assert round(ratio, 2) == (1.92 if sea == 'gulf' else 3.22)
    roots = {}
    for d in sorted(day):
        if d not in roots:
            todo = [d]
            while todo:
                q = todo.pop()
                if q not in roots:
                    roots[q] = d
                    todo += sorted(day[q])
    return groups, roots


def cardinality(allowed):
    """Independent augmenting paths, no scores."""
    seen_by = {}
    graph = [np.flatnonzero(row) for row in allowed]

    def add(i, visited):
        for j in graph[i]:
            if j not in visited:
                visited.add(j)
                if j not in seen_by or add(seen_by[j], visited):
                    seen_by[j] = i
                    return True
        return False

    return sum(add(i, set()) for i in range(len(graph)))


def exhaustive(allowed, diff):
    scores = defaultdict(list)

    def walk(i, used, score):
        if i == len(allowed):
            scores[len(used)].append(score)
            return
        walk(i+1, used, score)
        for j in np.flatnonzero(allowed[i]):
            if j not in used:
                walk(i+1, used | {j}, score+int(diff[i, j]))

    walk(0, set(), 0)
    n = max(scores)
    return n, min(scores[n]), max(scores[n])


def extrema(allowed, diff):
    # A partial matching extends to a full rectangular assignment with
    # filler edges. Each extra real pair outweighs a full score swing.
    k = cardinality(allowed)
    solutions = []
    for sign in (-1, 1):
        weight = allowed * (2*min(allowed.shape)+1 + sign*diff)
        i, j = linear_sum_assignment(weight, maximize=True)
        actual = [(x, y) for x, y in zip(i, j) if allowed[x, y]]
        assert len(actual) == k
        solutions.append((sum(int(diff[x, y]) for x, y in actual), actual))
    result = (k, solutions[0][0], solutions[1][0])
    if max(allowed.shape) <= 6:
        assert result == exhaustive(allowed, diff)
    return result, solutions


def compare(groups, roots, strict):
    tally = Counter()
    blocks = defaultdict(Counter)
    examples = {}
    recorders, recordings, dates = set(), set(), set()
    for (rec, stem, n), (a, b) in sorted(groups.items()):
        tally['clear'] += len(a)
        tally['piece'] += len(b)
        if not a or not b:
            continue
        g = np.zeros((len(a), len(b)), dtype=bool)
        diff = np.zeros(g.shape, dtype=int)
        tally['same recording and length edges'] += g.size
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                if abs(x[0]-y[0]) <= Decimal('.6') or min(x[1], y[1]) > max(x[0], y[0]):
                    continue
                tally['separated'] += 1
                if strict and 100*max(x[2], y[2]) > 115*min(x[2], y[2]):
                    continue
                tally['pace'] += 1
                if strict and abs(x[3]-y[3]) > 4:
                    continue
                tally['edges'] += 1
                g[i, j] = True
                diff[i, j] = x[4]-y[4]
        tally['clear with edge'] += int(g.any(axis=1).sum())
        tally['piece with edge'] += int(g.any(axis=0).sum())
        if not g.any():
            continue
        if max(g.shape) <= 6:
            tally['exhaustive cells'] += 1
        (k, low, high), sol = extrema(g, diff)
        block = roots[stem[:8]]
        blocks[block].update(k=k, low=low, high=high)
        recorders.add(rec)
        recordings.add((rec, stem))
        dates.add(stem[:8])
        for label, (_, pairs) in zip(('low', 'high'), sol):
            for i, j in pairs:
                tally[label+' clear wins'] += int(diff[i, j] > 0)
                tally[label+' piece wins'] += int(diff[i, j] < 0)
                if diff[i, j]:
                    examples.setdefault(int(diff[i, j]), (a[i][5], b[j][5]))
            if low < high and 'alternative sets' not in examples and k <= 5:
                examples['alternative sets'] = [
                    [(a[i][5], b[j][5]) for i, j in p] for _, p in sol]
    print('With pace and level' if strict else 'No pace or level screens')
    print(dict(tally))
    print('Recorders, recordings, file dates, blocks',
          len(recorders), len(recordings), len(dates), len(blocks))
    print('Clear and piece witnesses', examples)
    k, lo, hi = [sum(v[q] for v in blocks.values()) for q in ('k', 'low', 'high')]
    print('Unmatched clear / piece', tally['clear']-k, tally['piece']-k)
    print('Maximum pairs, min, max', k, lo, hi)
    if k:
        print(f'Difference bounds {lo/k:+.6f} {hi/k:+.6f}')
    if len(blocks) < 2:
        return
    heavy = min(blocks, key=lambda d: (-blocks[d]['k'], d))
    print('Day block, pairs, low, high, bounds after deleting this block')
    for d in sorted(blocks):
        v = blocks[d]
        a, b = (lo-v['low'])/(k-v['k']), (hi-v['high'])/(k-v['k'])
        print(d, v['k'], v['low'], v['high'], f'{a:+.6f}', f'{b:+.6f}',
              'largest' if d == heavy else '-')


if __name__ == '__main__':
    assert extrema(np.ones((2, 1), bool), np.array([[0], [1]]))[0] == (1, 0, 1)
    assert extrema(np.array([[1, 0], [1, 1]], bool),
                   np.array([[0, -1], [1, 0]]))[0] == (2, 0, 0)
    for region in ('gulf', 'pacific'):
        cells, calendar = data(region)
        for match in (True, False):
            compare(cells, calendar, match)
