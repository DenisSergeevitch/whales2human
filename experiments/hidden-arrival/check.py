"""Independent reconstruction with rational times and exact block rotation scores."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import median, mean

DATES = dict(sw119='2014-04-29', sw078='2015-03-19', sw090='2015-03-31',
             sw091='2015-04-01', sw133='2016-05-12')
FOCUS = (2092, 2093, 2094, 2095, 2173, 2174, 2175, 2176, 2184, 2193)
N = 20000


def csv_rows(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8-sig', newline='') as stream:
        yield from csv.DictReader(stream)


def number(v):
    try:
        return Q(v or 0)
    except ValueError:
        return Q(0)


def read(root):
    records = csv_rows(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                       '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    start, end, feature, group, streams = {}, {}, {}, {}, defaultdict(list)
    for i, r in enumerate(records, 2):
        tag = r['Tag']
        if tag[:5] not in DATES:
            continue
        group[i] = tag, r['REC'], r['Bout']
        t = start[i] = Q(r['TsTo'])
        n = int(r['nClicks'])
        gaps = [number(r.get(f'ICI{k}')) for k in range(1, n)]
        streams[tag].append((t, i))
        for gap in gaps:
            if gap <= 0:
                break
            t += gap
            streams[tag].append((t, i))
        else:
            end[i] = t
        if i not in end or n < 3:
            continue
        ipi = {k: Q(int(120*v+Q(1, 2))) for k in range(1, n+1)
               if (v := number(r.get(f'IPI{k}'))) > Q('2.72') and v != 65535}
        for skip in (False, True):
            values = [p for k, p in ipi.items() if not skip or k > 1]
            if len(values) >= 3:
                feature[i, skip] = median(values), median(gaps)
    close = set()
    for stream in streams.values():
        stream.sort()
        # A run of same-row neighbours is affected iff a boundary is within 1 ms.
        for (t, i), (u, j) in zip(stream, stream[1:]):
            if i != j and (u-t)*1000 <= 1:
                close.update((i, j))
    catalogue = csv_rows(root/'pairs.csv',
                         '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    links = [(int(r['line']), int(r['other_line'])) for r in catalogue if r['table'] == 'S19A']
    return start, end, feature, group, close, links


def issue(i, past, start, f, lag, trend):
    """Only A's features and the four complete history lags enter this call."""
    s = median((lag[u]-lag[v])/(start[u]-start[v]) for u, v in combinations(past, 2)) if trend else 0
    centers = tuple(lag[u]+s*(start[i]-start[u]) for u in past)
    p, r = (min(range(4), key=lambda j: abs(f[i][k]-f[past[j]][k])) for k in range(2))
    return centers+(median(centers), centers[r]), p, r


def design(data, reverse, test):
    start, end, features, group, close, links = data
    def identity(i, j):
        return i, None if test == 'global' else group[j][0]
    degree = Counter(identity(i, j) for a, b in links for i, j in [(a, b), (b, a)])
    f = {i: z for (i, skip), z in features.items() if skip == (test == 'skip1')}
    samples, eligible, focus, counts = defaultdict(list), defaultdict(dict), {}, Counter()
    for a, b in links:
        i, j = (b, a) if reverse else (a, b)
        day = DATES[group[i][0][:5]]
        key = day, *group[i], *group[j]
        if day == '2015-03-31' and test == 'no090':
            continue
        if degree[identity(i, j)] != 1 or degree[identity(j, i)] != 1:
            counts['multiple'] += 1
        elif i not in f or (test == 'collision' and i in close):
            counts['A_screen'] += 1
        else:
            eligible[key][i] = j
    for key, pairs in sorted(eligible.items()):
        rows = sorted(pairs, key=lambda i: (start[i], i))
        for i in rows:
            past = [u for u in reversed(rows)
                    if end[u] < start[i] and start[u] >= start[i]-30][:4]
            j = pairs[i]
            a = j if reverse else i
            if len({start[u] for u in past}) < 4:
                counts['history'] += 1
                if a in FOCUS:
                    focus[a] = ('history', len(past))
                continue
            lags = {u: 1000*(start[pairs[u]]-start[u]) for u in past}
            forecasts, p, r = issue(i, past, start, f, lags, test != 'flat')
            if test == 'main':
                # Replace all hidden B times in this catalogue block, then refit.
                hidden = dict(start)
                for u in rows:
                    if start[u] >= start[i]:
                        hidden[pairs[u]] += 7+Q(pairs[u], 10)
                reformed = {u: 1000*(hidden[pairs[u]]-hidden[u]) for u in past}
                assert issue(i, past, hidden, f, reformed, True) == (forecasts, p, r)
                # Shift only the measured lags, holding training eligibility fixed.
                def drift(u):
                    return Q('523.51')-Q('0.011')*start[u]
                changed = {u: lags[u]+drift(u) for u in past}
                shifted, s, t = issue(i, past, start, f, changed, True)
                assert (s, t) == (p, r)
                assert all(y-x == drift(i) for x, y in zip(forecasts, shifted))
            # A nonpositive or missing gap on B does not certify completion.
            complete = all(pairs[u] in end and end[pairs[u]] < start[j] for u in past)
            if not complete:
                counts['B_incomplete'] += 1
                if test == 'complete':
                    continue
            errors = tuple(y-1000*(start[j]-start[i]) for y in forecasts)
            samples[key].append((errors, p))
            if a in FOCUS:
                focus[a] = (i, j, [1+p, 1+r], past, fmt([abs(errors[p]), *map(abs, errors)]))
    if test == 'main':
        for i in FOCUS:
            print(' focus', i, *focus.get(i, ('A screen',)))
    return samples, counts


def rotation(rows, turn=0, h=Q(0)):
    # Every choice appears as often in the rotations including identity
    # as in the original sequence. Subtract the one current contribution.
    n = len(rows)
    hist = Counter(p for _, p in rows)
    for k, (errors, _) in enumerate(rows):
        p = rows[(k+turn) % n][1]
        injection = h*(errors[p]-errors[4])
        losses = [abs(z-injection) for z in errors]
        shifted = (sum(m*losses[j] for j, m in hist.items())-losses[p])/(n-1) if n > 1 else None
        yield (losses[p], *losses, shifted)


def fmt(seq):
    return ' '.join(f'{float(z):.9f}' for z in seq)


def summarize(blocks, all_rows, report):
    days = defaultdict(list)
    for key, block in blocks.items():
        if len(block) > 1 or all_rows:
            days[key[0]].extend(z[:-1] if all_rows else z for z in rotation(block))
    result = {d: list(map(mean, zip(*v))) for d, v in sorted(days.items())}
    if report:
        for d, v in result.items():
            print(' ', d, len(days[d]), fmt(v))
    print('all' if all_rows else 'primary', sum(map(len, days.values())), fmt(map(mean, zip(*result.values()))))
    if report and not all_rows:
        for d in result:
            z = [v for k, v in result.items() if k != d]
            print(' drop', d, fmt(map(mean, zip(*z))))
    return Counter({d: len(v) for d, v in days.items()}), result


def decision(matrix):
    # Draw x date x (IPI, ranks 1–4, median, rhythm, shifted).
    import numpy as np
    margins = matrix[:, :, 1:]-matrix[:, :, :1]
    wins = margins.mean(axis=1).round(9) > 0
    drop = (margins.sum(axis=1, keepdims=True)-margins)/(matrix.shape[1]-1)
    majority = (margins[:, :, [0, 6]].round(9) > 0).sum(axis=1)*2 > matrix.shape[1]
    gates = (wins.all(axis=1), (drop.round(9) > 0).all(axis=(1, 2)), majority.all(axis=1))
    return (*gates, np.logical_and.reduce(gates))


def simulate(blocks, support):
    import numpy as np
    rng = Random(33271)
    groups = [(k[0], v) for k, v in sorted(blocks.items()) if len(v) > 1]
    draws = np.array([[rng.randrange(len(v)) for _, v in groups] for _ in range(N)]).T
    dates = sorted(support)
    print('dates blocks draws', dates, len(groups), N)
    for h in (Q(0), Q(1, 4), Q(1, 2), Q(1)):
        vals = np.zeros((N, len(dates), 8))
        for (d, rows), idx in zip(groups, draws):
            # Sum exact fractional errors once per block and shift.
            table = np.array([list(map(sum, zip(*rotation(rows, t, h))))
                              for t in range(len(rows))], dtype=float)
            vals[:, dates.index(d)] += table[idx]
        vals /= np.array([support[d] for d in dates])[None, :, None]
        print(' h', float(h), 'means, deletions, majority, all', *(z.sum() for z in decision(vals)))


def run(data):
    import numpy as np
    print('MAE ms: IPI, latest to fourth, median, rhythm, rotations (primary only)')
    print('focus: original A line, predictor, response, [IPI rank, rhythm rank], past, errors')
    for condition in ('main', 'flat', 'complete', 'collision', 'skip1', 'global', 'no090'):
        results = []
        for reverse in (False, True):
            print(condition, 'reverse' if reverse else 'forward')
            blocks, counts = design(data, reverse, condition)
            print(' blocks', len(blocks), 'singletons', sum(len(b) == 1 for b in blocks.values()),
                  'exclusions and B audit', sorted(counts.items()))
            counts, scores = summarize(blocks, False, condition == 'main')
            summarize(blocks, True, condition == 'main')
            print(' primary counts', dict(counts))
            results.append((blocks, counts, scores))
        enough = sum(all(row[1][d] >= 5 for row in results) for d in DATES.values()) >= 3
        print('coverage', enough)
        for blocks, counts, scores in results:
            print(' pass', bool(enough and decision(np.array([list(scores.values())], dtype=float))[-1][0]))
            if condition == 'main' and enough:
                simulate(blocks, counts)


if __name__ == '__main__':
    run(read(Path(sys.argv[1])))
