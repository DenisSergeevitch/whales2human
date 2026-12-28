"""Reassign paired later peaks to fixed slots within recording blocks."""
from collections import defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from math import comb
from pathlib import Path
import random
from statistics import median, mean
import sys

DIGEST = '499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b'
LIMIT = Decimal('0.15')


def blocks(path):
    data = path.read_bytes().replace(b'\r\n', b'\n')
    assert sha256(data).hexdigest() == DIGEST
    groups = defaultdict(dict)
    for r in csv.DictReader(data.decode().splitlines(), delimiter='\t'):
        g = groups[r['file_name'], int(r['block_idx'])]
        i = int(r['track_idx'])
        assert i not in g
        g[i] = r
    for _, tracks in sorted(groups.items()):
        rows = [tracks[i] for i in sorted(tracks)]
        ocean, = set(r['ocean'] for r in rows)
        n = len(rows)
        x = [[Decimal(r[k]) for k in ('med_ici_s','d1_ipi_ms','e2_ipi_ms',
                                       'e1_ipi_ms','d2_ipi_ms')] for r in rows]
        assert all(v.is_finite() for row in x for v in row)
        queries = []
        for i, row in enumerate(x):
            rivals = [j for j in range(n) if j != i and abs(row[0]-x[j][0]) <= LIMIT]
            if rivals:
                for a in (1, 3):
                    hit = [abs(row[a]-other[a+1]) <= LIMIT for other in x]
                    queries.append((i, rivals, hit))
        if queries:
            yield ocean, n, queries


def main(path):
    rng = random.Random(3412)
    panels = list(blocks(path))
    totals = defaultdict(lambda: [0]*1000)
    counts, expected = defaultdict(int), defaultdict(Fraction)
    for ocean, n, queries in panels:
        counts[ocean] += len(queries)
        for _, rivals, hit in queries:
            k, m = len(rivals)+1, sum(hit)
            expected[ocean] += Fraction(m*comb(n-m, k-1), k*comb(n, k))
    for draw in range(1000):
        for ocean, n, queries in panels:
            perm = list(range(n))
            if draw:
                rng.shuffle(perm)
            totals[ocean][draw] += sum(hit[perm[i]] and not any(hit[perm[j]] for j in rivals)
                                       for i, rivals, hit in queries)
    oceans = sorted(totals)
    totals['pooled'] = list(map(sum, zip(*totals.values())))
    counts['pooled'] = sum(counts.values())
    expected['pooled'] = sum(expected.values())
    print('ocean blocks queries correct exact_mean simulated_mean median min max ge fraction')
    for o in oceans + ['pooled']:
        observed, *samples = totals[o]
        ge = sum(v >= observed for v in samples)
        print(o, sum(o in (name,'pooled') for name,_,_ in panels), counts[o], observed,
              float(expected[o]), mean(samples), median(samples), min(samples),
              max(samples), ge, (ge+1)/1000)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
