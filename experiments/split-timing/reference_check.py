"""Recheck path labels, same-support comparisons and uncertain assignments."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import circle, fmt, load, rows


def measurements(root):
    blocks = load(root)
    fields = {i: d for group in blocks.values() for i, d, *_ in group}
    for group, (i, j), band, first, omit, _, status, a, b, controls, _ in rows(blocks):
        if band != 'close' or first == 'short' or status != 'ok':
            continue
        site = group[1]
        # At the other site plus C, there are at most four possible values.
        sensors = ('C',) + tuple(('B' if site == 'A' else 'A')+str(k) for k in range(1, 4))
        x, y = fields[i], fields[j]
        d = [F(x[h])-F(y[h]) for h in sensors if x[h] and y[h]]
        if len(d) < 4:
            remote = 'short'
        elif max(d)-min(d) <= F(3, 2):
            remote = '+'
        elif any(max(g)-min(g) <= F(3, 2) for g in combinations(d, 3)):
            remote = '?'
        else:
            remote = '-'
        yield group, (first, omit, remote), (circle(a, b, 100000)[0], controls[0])


def outcome(x, y):
    return 2 if x > y else int(x == y)


def auc(rows_):
    pos = [v for k, v in rows_ if k == '+']
    neg = [v for k, v in rows_ if k == '-']
    if not pos or not neg:
        return None
    return [F(sum(outcome(p[j], n[j]) for p in pos for n in neg), 2*len(pos)*len(neg)) for j in range(2)]


def by_night(ordered):
    agg = defaultdict(list)
    for (day, _), values in ordered.items():
        agg[day].append(values)
    per_day = []
    for day, values in sorted(agg.items()):
        r = list(map(mean, zip(*values)))
        per_day.append(r)
        print(' ', day, len(values), fmt(r))
    return list(map(mean, zip(*per_day)))


def compare(data, indices):
    groups = defaultdict(list)
    for group, labs, pair in data:
        if all(labs[i] in '+-' for i in indices):
            groups[group].append((labs, pair))
    scores = {}
    for g, observed in groups.items():
        r = [auc([(labs[i], pair) for labs, pair in observed]) for i in indices]
        if all(r):
            scores[g] = sum(r, [])
    print('compare', indices, 'binary', sum(map(len, groups.values())),
          'qualifying', sum(len(groups[k]) for k in scores), 'site-nights', len(scores))
    if scores:
        print('  equal-night timing and -IPI by definition', fmt(by_night(scores)))


def endpoints(pairs):
    # Enumerate all assignments within this site-night, then combine
    # extrema across independent choices, never across the two scores.
    fixed = [(k, v) for k, v in pairs if k != '?']
    unknown = [v for k, v in pairs if k == '?']
    values = []
    for labels in product('+-', repeat=len(unknown)):
        timing, spacing = auc(fixed + list(zip(labels, unknown)))
        values.append((timing, spacing, timing-spacing))
    return [f(col) for col in zip(*values) for f in (min, max)]


def bounds(data, i):
    groups = defaultdict(list)
    table = Counter()
    for g, labs, pair in data:
        if labs[i] != 'short':
            groups[g].append((labs[i], pair))
        if labs[i] in '+-':
            table[labs[i], pair[0] >= F(9, 10)] += 1
    tp, fp, fn, tn = [table[k, p] for p in (True, False) for k in '+-']
    print('definition', i, 'TP FP FN TN', tp, fp, fn, tn, 'precision prevalence',
          fmt([F(tp, tp+fp), F(tp+fn, tp+fp+fn+tn)]))
    ranges = {}
    total = 0
    for g, pairs in groups.items():
        counts = Counter(k for k,_ in pairs)
        if counts['+'] and counts['-']:
            ranges[g] = endpoints(pairs)
            total += counts['?']
            print(' ', *g, '+ - ?', *(counts[k] for k in '+-?'), fmt(ranges[g]))
    print('uncertain', total, 'assignments', 2**total)
    print('bounds of timing, -IPI, paired difference', fmt(by_night(ranges)))


def main(root):
    data = list(measurements(root))
    print('eligible pairs', len(data))
    for j in [1, 2]:
        print('original x definition', j, sorted(Counter((x[0], x[j]) for _, x, _ in data).items()))
    for ix in [(0,), (1,), (0, 1), (2,), (0, 2), (1, 2), (0, 1, 2)]:
        compare(data, ix)
    for i in range(2):
        bounds(data, i)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
