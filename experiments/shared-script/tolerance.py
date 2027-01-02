"""T-4299. Post hoc scan of every gap tolerance on registered usual-rule links."""
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import local
import script


def candidates(path):
    records = script.table(path, script.TABLE)
    register = script.table(HERE.parents[1]/'tools'/'coda-pairs.csv', script.REGISTRY, lf=True)
    lookup = {}
    for pair in register:
        if pair['table'] != 'S19A' or int(pair['part']) or not int(pair['usual_rule']):
            continue
        a, b = entries = sorted([records[int(pair[p+'line'])-2] for p in ('', 'other_')],
                                key=lambda row: row['Tag'].strip())
        block = (script.calendar(a), tuple(row['Tag'].strip() for row in entries),
                 tuple((row['REC'].strip(), row['Bout'].strip()) for row in entries))
        spans = []
        gaps = []
        for row in entries:
            start = Decimal(row['TsTo'])
            spans.append((start, start+Decimal(row['Duration'])))
            n = Decimal(row['nClicks'])
            assert n == int(n) and 2 <= n <= 41
            gaps.append(tuple(Decimal(row[f'ICI{j}']) for j in range(1, int(n))))
        assert min(gaps[0]+gaps[1]) > 0
        cutoff = 1000*max(abs(x-y) for x, y in zip(*gaps, strict=True))
        assert cutoff <= 2 and (block, *spans) not in lookup
        lookup[block, *spans] = cutoff

    batches = defaultdict(list)
    for block, items in script.read(path).items():
        for item in items:
            if item.usual:
                gate = lookup.pop((block, item.left, item.right))
                batches[gate].append((block, item))
    assert not lookup and sum(map(len, batches.values())) == 333
    return batches


def summarize(links):
    # All links fit the original interval orders. Deleting any subset preserves that.
    bad, _ = script.edges(links, 'main')
    assert not bad
    releases = len(links)-len(script.solve(links, bad)['both'])
    (lo, hi, _), _ = local.audit(links, 'main')
    return Counter(links=len(links), eligible=int(len({x.labels for x in links}) >= 2),
                   losses=releases, low=lo[4], high=hi[4])


def scan(batches):
    days = sorted({key[0] for group in batches.values() for key, _ in group})
    active, scores = defaultdict(list), {}
    assert len(days) == 5
    output = {}
    for gate in sorted(set(batches) | {Decimal(0), Decimal(1), Decimal(2)}):
        for key, item in batches.get(gate, []):
            active[key].append(item)
        for key in {key for key, item in batches.get(gate, [])}:
            scores[key] = summarize(active[key])
        daily = [sum((v for key, v in scores.items() if key[0] == day), Counter()) for day in days]
        values = sum(daily, Counter())
        support = (sum(v['links'] >= 10 for v in daily) >= 4
                   and sum(v['eligible'] > 0 for v in daily) >= 3)
        counts = tuple(sum(v[k] >= m for v in daily)
                       for k, m in (('losses', 1), ('low', 1), ('losses', 2)))
        assert all(v['low'] == 0 or v['losses'] > 0 for v in daily)
        output[gate] = (support, counts, daily, values)
    return output


def intervals(results, condition):
    hits, start = [], None
    for gate, row in results.items():
        if condition(*row[:2]):
            if start is None:
                start = gate
        elif start is not None:
            hits.append(f'[{start.normalize()}, {gate.normalize()})')
            start = None
    if start is not None:
        hits.append(f'[{start.normalize()}, 2]')
    return ', '.join(hits) or 'none'


def main(path):
    batches = candidates(path)
    results = scan(batches)
    print('distinct observed tolerances', len(batches))
    print('supported ms', intervals(results, lambda support, c: support))
    for j, label in enumerate(('release', 'one-sided change', 'release after any one deletion')):
        print('supported three dates', label, 'ms',
              intervals(results, lambda support, c: support and c[j] >= 3))
    first = next(t for t, (ok, c, _, _) in results.items() if ok and c[0] >= 3)
    print('ms links releases low_X high_X dates_with_cost dates_with_X dates_robust')
    for gate in sorted({Decimal(1), Decimal(2), first}):
        ok, counts, daily, total = results[gate]
        print(gate.normalize(), *(total[k] for k in ('links','losses','low','high')), *counts)
        print('  links by date', *(v['links'] for v in daily))
        print('  releases by date', *(v['losses'] for v in daily))
        print('  minimum X by date', *(v['low'] for v in daily))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O.')
    main(Path(sys.argv[1]))
