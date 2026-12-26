"""Five-date field check by exhaustive enumeration of complete histories."""
import csv
from collections import Counter, defaultdict, namedtuple
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations, product
from math import lcm
from pathlib import Path
import sys

S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
DATES = ('sw119', 'sw078', 'sw090', 'sw091', 'sw133')
Report = namedtuple('Report', 'date left windows meta support counts views answers')
T = 10**7  # ticks per second in these two fields
LOSSES = ('order', 'tie', 'UV', 'VW', 'gap', 'U2', 'V2', 'sign', 'kept')


def read(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding='utf-8', newline='') as f:
        header, *records = csv.reader(f)
    return {i: dict(zip(header, r, strict=True)) for i, r in enumerate(records, 2)}


def ticks(value):
    # The pinned rows have nonnegative plain decimal starts and opening gaps.
    whole, _, part = value.partition('.')
    assert whole.isdigit() and len(part) <= 7 and (not part or part.isdigit())
    return int(whole)*T + int(part.ljust(7, '0'))


def inputs(folder):
    rows = read(folder/'s19a.csv', S19A)
    raw = defaultdict(list)
    for link in read(folder/'pairs.csv', PAIRS).values():
        if link['table'] != 'S19A':
            continue
        i, j = int(link['line']), int(link['other_line'])
        pair = link['tag'], link['other_tag']
        assert pair == (rows[i]['Tag'], rows[j]['Tag'])
        assert pair[0][:-1] == pair[1][:-1] in DATES
        raw[pair].append((i, j))
    assert sum(map(len, raw.values())) == 461
    kept, main = {}, {}
    for pair, links in raw.items():
        kept[pair] = [(i, j) for i, j in links
                      if sum(x == i or y == j for x, y in links) == 1]
    for date in DATES:
        pairs = sorted(p for p in kept if p[0][:-1] == date)
        main[date] = max(pairs, key=lambda p: len(kept[p]))
        for p in pairs:
            print('pair', *p, len(raw[p]), len(kept[p]), int(main[date] == p))

    def key(i):
        row = rows[i]
        return row['Tag'], row['REC'], row['Bout']

    local = defaultdict(list)
    start, gap = {}, {}
    tags = {t for pair in raw for t in pair}
    for i, r in rows.items():
        if r['Tag'] in tags:
            local[key(i)].append(i)
            start[i] = ticks(r['TsTo'])
            gap[i] = ticks(r['ICI1']) if int(r['nClicks']) >= 2 else 0
    clean, adjacent = set(), set()
    for group in local.values():
        order = sorted(group, key=lambda i: (start[i], i))
        count = Counter(start[i] for i in order)
        clean.update(i for i in order if count[start[i]] == 1)
        adjacent.update(zip(order, order[1:], order[2:]))

    blocks = {}
    for pair, links in kept.items():
        by_block = defaultdict(list)
        for i, j in links:
            by_block[key(i), key(j)].append((i, j))
        for edges in by_block.values():
            edges.sort(key=lambda p: (start[p[0]], p[0]))
            left, right = zip(*edges)
            assert (pair, left[0]) not in blocks
            blocks[pair, left[0]] = left, right
    labels = {i: int(rows[i]['Whale']) for i in start}
    return main, blocks, labels, (start, gap, clean, adjacent)


def screen(block, data, delay=0, side=None):
    start, gap, clean, adjacent = data
    counts = Counter()
    eligible = []
    for h in range(len(block[0])-2):
        rows = [col[h:h+3] for col in block]
        if any(triple not in adjacent for triple in rows):
            loss = 'order'
        elif any(i not in clean for triple in rows for i in triple):
            loss = 'tie'
        elif any(not 0 < start[v]-start[u] <= 7*T for u, v, w in rows):
            loss = 'UV'
        elif any(not 0 < start[w]-start[v] <= 4*T for u, v, w in rows):
            loss = 'VW'
        elif any(min(gap[u], gap[v]) <= 0 for u, v, w in rows):
            loss = 'gap'
        elif any(start[u]+gap[u] >= start[v] for u, v, w in rows):
            loss = 'U2'
        elif any(start[v]+gap[v]+delay >= start[w] for u, v, w in rows):
            loss = 'V2'
        else:
            delta = [gap[v]-gap[u] for u, v, w in rows]
            values = delta if side is None else [delta[side]]
            loss = 'sign'
            if min(values) > 0 or max(values) < 0:
                eligible.append((h, int(values[0] < 0)))  # choice 0=U, 1=V
                loss = 'kept'
        counts[loss] += 1
    return tuple(eligible), counts


@cache
def repair(left, right, forbid):
    """Inject the paired right labels into left ones. Negate unpaired symbols."""
    x, y = sorted(set(left)), sorted(set(right))
    assert min(x+y) > 0
    solutions = []
    lowest, count = len(left), 0
    for n in range(min(len(x), len(y))+1):
        for subset in combinations(y, n):
            for names in permutations(x, n):
                pairing = dict(zip(subset, names))
                if forbid and pairing.get(1) == 1:
                    continue
                count += 1
                assert count <= 2_000_000
                translated = tuple(pairing.get(t, -t) for t in right)
                cost = sum(a != b for a, b in zip(left, translated))
                if cost < lowest:
                    lowest, solutions = cost, []
                if cost == lowest:
                    solutions.append(translated)
    return lowest, count, solutions


def code(history, heads):
    """Bits 1 and 2 indicate hits by U and V. Code 4 means three labels."""
    result = []
    for h in heads:
        u, v, w = history[h:h+3]
        hit = int(u == w) + 2*int(v == w)
        result.append(4 if not hit and u != v else hit)
    return tuple(result)


@cache
def histories(left, right, heads, forbid):
    """Enumerate full histories before projecting to windows. Keep joint answers."""
    cost, count, solutions = repair(left, right, forbid)
    states = set()
    total = 0
    for target in solutions:
        choices = [(x,) if x == y else (x, y) for x, y in zip(left, target)]
        for seq in product(*choices):
            total += 1
            states.add(code(seq, heads))
    assert total == len(solutions)*2**cost
    return states, (count, len(solutions), cost, total)


def score(state, calls):
    u = sum(t in (1, 3) for t in state)
    v = sum(t in (2, 3) for t in state)
    hits = sum(t in (1+p, 3) for t, p in zip(state, calls))
    return hits-v, hits-u, state.count(4), state.count(1), hits


def extent(values):
    return min(values), max(values)


def outcomes(block, labels, data, windows, forbid=False):
    # The union covers every issue schedule, including either one-sided rule.
    heads = sorted({h for side in (0, 1) for h, _ in screen(block, data, side=side)[0]})
    left, right = [tuple(labels[i] for i in r) for r in block]
    states, meta = histories(left, right, tuple(heads), forbid)
    ids = [heads.index(h) for h, p in windows]
    calls = [p for h, p in windows]
    answers = {tuple(s[i] for i in ids) for s in states}
    scores = {score(s, calls) for s in answers}
    views = [score(code(x, [h for h, p in windows]), calls) for x in (left, right)]
    support = {s[:2] for s in scores}
    counts = [extent([s[i] for s in scores]) for i in (2, 3)]
    counts.append(tuple(sum(f(t == 4 for t in col) for col in zip(*answers))
                        for f in (all, any)))
    return meta, support, counts, views, answers


def pairsum(sets):
    # Enumerate all products, including dominated outcomes.
    return {tuple(map(sum, zip(*group))) for group in product(*sets)}


def aggregate(group):
    n = sum(len(b.windows) for b in group)
    support = pairsum([b.support for b in group])
    raw = [tuple(map(sum, zip(*(b.views[t] for b in group)))) for t in (0, 1)]
    return n, support, raw


def interval(values):
    lo, hi = extent(values)
    return f'{lo}..{hi}'


def summary(name, selection):
    by_day = defaultdict(list)
    for b in selection:
        by_day[b.date].append(b)
    days = [aggregate(group) for group in by_day.values()]
    kept = [(n, values, raw) for n, values, raw in days if n]
    counts = [n for n, _, _ in kept]
    D, N = len(kept), sum(counts)
    if not N:
        print(name, 0, 0, 'undefined')
        return None
    unit = lcm(*counts)
    weights = [unit//n for n in counts]
    den = unit*D

    def mean(pair_list):
        return min(sum(w*x for w, x in zip(weights, axis)) for axis in zip(*pair_list))

    vectors = list(product(*(values for n, values, raw in kept)))
    daily = [mean(choices) for choices in vectors]
    pooled = [min(map(sum, zip(*choices))) for choices in vectors]
    equal = [Fraction(t, den) for t in extent(daily)]
    raw = [Fraction(mean([z[t][:2] for n, values, z in kept]), den) for t in (0, 1)]
    extras = [interval([sum(b.counts[q][end] for b in selection) for end in (0, 1)])
              for q in range(3)]
    print(name, D, N, sum(b.meta[2] for b in selection), interval(equal),
          interval([Fraction(t, N) for t in extent(pooled)]), *raw, *extras)
    return equal


def detail(block, b, labels):
    left, right = block
    print('block', left[0], right[0], len(left), *b.meta, len(b.support),
          *(str(left[h])+'UV'[p] for h, p in b.windows))
    if b.counts[0] != b.counts[2]:
        local = [i for i, col in enumerate(zip(*b.answers)) if 4 in col]
        flags = {''.join(str(int(s[i] == 4)) for i in local) for s in b.answers}
        print('conflict', left[0], *(left[b.windows[i][0]] for i in local),
              'possible', *sorted(flags))
        a, z = [tuple(labels[i] for i in col) for col in block]
        _, _, (mapped,) = repair(a, z, False)
        used = sorted({b.windows[i][0]+j for i in local for j in range(3)})
        names, choices = {}, []
        for j in used:
            letters = ''.join(names.setdefault(x, chr(65+len(names)))
                              for x in sorted({a[j], mapped[j]}))
            choices.append(str(left[j])+'='+letters)
        print('allowed', *choices)


def report_raw(name, selection):
    n, support, raw = aggregate(selection)
    bounds = [interval(t) for t in zip(*support)]
    hits = [x for a, b, d, r, h in raw for x in (h, h-a, h-b, d, r)]
    print('raw', name, n, len(support), *bounds, *hits)


def run(folder):
    main, blocks, labels, data = inputs(folder)

    def analyze(pick=main, delay=0, side=None, forbid=False, mode=None, rotation=0, primary=False):
        records = []
        losses = defaultdict(Counter)
        for (pair, _), block in sorted(blocks.items()):
            date = pair[0][:-1]
            if pair != pick[date]:
                continue
            windows, lost = screen(block, data, delay, side)
            losses[date].update(lost)
            if mode == 'disjoint':
                new = []
                for h, p in windows:
                    if not new or h >= new[-1][0]+3:
                        new.append((h, p))
                windows = tuple(new)
            if mode == 'reverse':
                windows = tuple((h, 1-p) for h, p in windows)
            if rotation:
                windows = tuple((h, windows[(i-rotation) % len(windows)][1])
                                for i, (h, p) in enumerate(windows))
            entry = Report(date, block[0], windows, *outcomes(block, labels, data, windows, forbid))
            records.append(entry)
            if primary:
                detail(block, entry, labels)
        if primary:
            print('losses', *LOSSES)
            for date in DATES:
                print(date, *(losses[date][x] for x in LOSSES))
            print('all', *(sum(ct[x] for ct in losses.values()) for x in LOSSES))
        return records

    base = analyze(primary=True)
    print('blocks links terminal_maps optimal_maps edits complete_histories')
    print(len(base), sum(len(b.left) for b in base),
          *map(sum, zip(*(b.meta for b in base))))
    days = {date: [b for b in base if b.date == date] for date in DATES}
    print('raw date n joint_pairs gV gU L_rule L_V L_U L_three L_return',
          'R_rule R_V R_U R_three R_return')
    report_raw('all', base)
    for date in DATES:
        report_raw(date, days[date])

    print('test dates n edits equal pooled left right three return local_three')
    lo, hi = summary('primary', base)
    deleted = []
    for date in DATES:
        summary(date, days[date])
        deleted.append(summary('without_'+date, [b for b in base if b.date != date])[0])
    late = summary('delay_0.2', analyze(delay=T//5))[0]
    summary('delay_0.5', analyze(delay=T//2))
    summary('left_sign', analyze(side=0))
    summary('right_sign', analyze(side=1))
    summary('forbid_1_1', analyze(forbid=True))
    for p in sorted({p for p, _ in blocks}):
        if p[0][:-1] == 'sw078' and p != main['sw078']:
            summary('_'.join(p), analyze(pick={**main, 'sw078': p}))
    summary('disjoint', analyze(mode='disjoint'))
    summary('reverse', analyze(mode='reverse'))
    shifts = [summary('forward_'+str(i), analyze(rotation=i))[0] for i in range(1, 21)]
    for line in (2092, 2173):
        b, = [entry for entry in base if line in entry.left]
        summary('only_'+str(line), [b])
        summary('without_'+str(line), [x for x in base if x is not b])
    n = [sum(len(b.windows) for b in group) for group in days.values()]
    supported = sum(n) >= 30 and sum(x > 0 for x in n) >= 3
    wins = sum(lo > x for x in shifts)
    checks = [supported, lo >= Fraction(1, 20), min(deleted) > 0, late > 0, wins >= 19]
    print('support guaranteed_target deletions delay rotation all best_target rotation_wins')
    print(*map(int, checks), int(all(checks)), int(hi >= Fraction(1, 20)), wins)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
