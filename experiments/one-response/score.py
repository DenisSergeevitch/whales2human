"""Joint sensitivity under one credit per first B row. See plan.md for the estimand."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import REVIEW, exchanges, split

DAY = {tag: 1 << i for i, tag in enumerate(REVIEW)}


def credits(group, reuse):
    by_b = defaultdict(list)
    for i, c in enumerate(group):
        if c.reply is not None:
            by_b[c.reply].append(i)
    if reuse:
        yield {i for slots in by_b.values() for i in slots}
    else:
        yield from map(set, product(*by_b.values()))


def cell_options(cell):
    # Count labels by strict status and endpoint category, avoiding equivalent choices.
    # Category 0 = no credited B, 1 = B after another A, 2 = B first.
    counts = Counter(cell)
    n = len(cell)
    totals = [sum(kind >= j for _, kind in cell) for j in (1, 2)]
    strict = [counts[True, j] for j in range(3)]
    for kvec in product(*(range(counts[False, j]+1) for j in range(3))):
        for miss in [None] + [j for j in range(3) if strict[j]]:
            pos = [strict[j] + kvec[j] - (j == miss) for j in range(3)]
            p = sum(pos)
            # In opposite-label pairs: (n-p)*positive_hits - p*negative_hits.
            a, b = (n*sum(pos[j:]) - p*totals[j-1] for j in (1, 2))
            yield sum(kvec), int(miss is not None), a, b, p*(n-p)


def local(group, prior=True, reuse=False):
    for assigned in credits(group, reuse):
        cells = defaultdict(list)
        for i, c in enumerate(group):
            kind = 1 + c.first if i in assigned else 0
            cells[prior and c.prior].append((c.strict, kind))
        for choices in product(*(cell_options(cell) for cell in cells.values())):
            k, miss, a, b, pairs = map(sum, zip(*choices))
            if miss <= 1:
                yield k, miss, a, b, pairs


def extend(table, key, lo, hi):
    if key in table:
        x, y = table[key]
        lo, hi = min(x, lo), max(y, hi)
    table[key] = lo, hi


def zero_block(g, pool, drops, heard):
    # All hits are absent, prior=0. A gap >60 after removal can split the block.
    movable = [c for c in g if c in pool]
    options = set()
    for d in range(min(drops, len(movable))+1):
        for gone in combinations(movable, d):
            h = sum(c.stats[1] for c in gone)
            if h <= heard:
                kept = exchanges([c for c in g if c not in gone])
                sizes = tuple(sorted((len(u), sum(c.strict for c in u)) for u in kept))
                options.add((d, h, sizes))
    out = defaultdict(dict)
    for d, h, sizes in options:
        def labels(n, s):
            for k in range(n-s+1):
                for w in range(min(1, s)+1):
                    p = s+k-w
                    yield k, w, p*(n-p)
        for choice in product(*(labels(n, s) for n, s in sizes)):
            k, w, m = (tuple(map(sum, zip(*choice))) if choice else (0, 0, 0))
            if w <= 1:
                extend(out[d, h], (k, w, bool(m)), m, m)
    return out


def zero_options(variable, pool, drops=10, heard=94):
    # Preserve the mask's two global budgets and support, not just the total size.
    blocks = [zero_block(g, pool, drops, heard) for g in variable]
    blocks.sort(key=len, reverse=True)
    remaining = [{(0, 0)}]
    for b in reversed(blocks):
        remaining.append({(i+d, j+h) for i, j in remaining[-1] for d, h in b
                          if i+d <= drops and j+h <= heard})
    table = {(0, 0): {(0, 0, False): (0, 0)}}
    for b in blocks:
        remaining.pop()
        nxt = defaultdict(dict)
        for (i, j), prev in table.items():
            for (d, h), opt in b.items():
                if (drops-i-d, heard-j-h) not in remaining[-1]:
                    continue
                dest = nxt[i+d, j+h]
                for (k, w, active), (lo, hi) in prev.items():
                    for (u, v, more), (a, z) in opt.items():
                        if w+v <= 1:
                            extend(dest, (k+u, w+v, active or more), lo+a, hi+z)
        table = nxt
    assert set(table) == {(drops, heard)}
    return {(k, w, DAY['090'] if active else 0, 0, 0): limits
            for (k, w, active), limits in table[drops, heard].items()}


def joint(stable, zeros, days, prior=True, reuse=False, baseline=False):
    # State: k, strict failures, supported dates, any-B numerator, B-first numerator.
    # Only denominator extremes need to be carried within such a state.
    blocks = []
    for g in stable:
        day = DAY[g[0].tag[:3]]
        if days & day:
            b = {}
            for k, w, a, f, m in local(g, prior, reuse):
                extend(b, (k, w, day if m else 0, a, f), m, m)
            blocks.append(b)
    if zeros and days & DAY['090']:
        blocks.append(zeros)
    table = {(0, 0, 0, 0, 0): (0, 0)}
    for block in sorted(blocks, key=len, reverse=True):
        nxt = {}
        if baseline:
            block = {key: v for key, v in block.items() if key[:2] == (0, 0)}
        for (k, w, mask, a, f), (lo, hi) in table.items():
            for (u, v, more, x, y), (l, h) in block.items():
                if w+v <= 1:
                    extend(nxt, (k+u, w+v, mask | more, a+x, f+y), lo+l, hi+h)
        table = nxt
    return table


def sign(x):
    return '+' if x > 0 else '-' if x < 0 else '0'


def summarize(table, days):
    groups = defaultdict(list)
    for (k, w, mask, a, b), (lo, hi) in table.items():
        groups[k, w].append((mask == days, a, b, lo, hi))
    for k, w in sorted(groups, key=lambda key: key[::-1]):
        cases = groups[k, w]
        ok = [row for row in cases if row[0]]
        pairs = {sign(a)+sign(b) for _, a, b, _, _ in ok}
        alone = {x[0]+y[1] for x in pairs for y in pairs}
        rng = lambda i, j: f'{min(r[i] for r in cases)}..{max(r[j] for r in cases)}'
        signs = lambda q: ','.join(sorted(q)) or '.'
        print(k, w, rng(3, 4), 'partial' if len(ok) < len(cases) else 'full',
              signs(pairs), signs(alone-pairs), end='')
        if k == w == 0:
            print(' numerators', rng(1, 1), rng(2, 2), 'distinct', len(cases), end='')
        print()
        if days == 7 and w == 0 and k in (3, 4, 5):
            witness = {}
            for _, a, b, lo, hi in ok:
                key = sign(a)+sign(b)
                row = (a*a+b*b, a, b, lo, hi)
                witness[key] = min(witness.get(key, row), row)
            print('  Examples (any, first, min pairs, max pairs)', [witness[key][1:] for key in sorted(pairs)])


def main(csv_path):
    stable, variable, pool = split(csv_path)
    print('Before exclusive assignment or stratification (any, first)')
    for flag, n in [(True, 118), (False, 42)]:
        hits = [z for g in stable for z in g if z.strict == flag and z.reply is not None]
        print('strict', flag, len(hits), sum(c.first for c in hits), 'of', n)
    zero = zero_options(variable, pool)
    print('Dates in bits 1=119, 2=090, 4=091. Sign order: any B, B first.')
    print('k strict-fail pair-range date-support feasible excluded-from-product')
    summarize(joint(stable, zero, 7), 7)
    for days in range(1, 8):
        for prior, reuse in product([True, False], [False, True]):
            print('dates', days, 'split-prior', prior, 'reuse', reuse, end=': ')
            summarize(joint(stable, zero, days, prior, reuse, baseline=True), days)


if __name__ == '__main__':
    main(sys.argv[1])
