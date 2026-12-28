"""Earliest-finish packing within each clip and equal-mixture contrasts."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean
import sys


def capacity(starts):
    n = end = 0
    for start in sorted(starts):
        if start >= end:
            end = start+6
            n += 1
    return n


def main(path):
    groups = defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            groups[int(r['pair']), r['side']].append(r)
    parent = Path(__file__).resolve().parents[1]/'weaker-arrivals'
    with (parent/'held-results.csv').open() as f:
        sites = {int(r['id']):r['site'] for r in csv.DictReader(f)}
    print('pair site eligible base recent level')
    results = {}
    for pair, site in sites.items():
        counts = []
        for field in (None, 'base','recent','level'):
            counts.append(sum(capacity(int(r['start']) for r in groups[pair, side]
                                       if not field or int(r[field])) for side in 'AB'))
        results[pair] = counts
        print(pair, site, *counts)
    print('total', *map(sum, zip(*results.values())))
    passed = all(d >= b for n,b,d,l in results.values())
    print('omit recent-base_pp recent-level_pp')
    for omit in ['none']+sorted(set(sites.values())):
        changes = [mean(100*(v[2]-v[j])/v[0] for i,v in results.items()
                        if sites[i] != omit) for j in (1,3)]
        print(omit, *(f'{x:+.5f}' for x in changes))
        passed &= min(changes) >= 1 if omit == 'none' else min(changes) > 0
    print('pass', passed)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
