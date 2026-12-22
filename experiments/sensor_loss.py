"""Audit availability of motion labels in the pinned CETI 2024 table."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path
from statistics import median
import csv
import sys


def read(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def score(values, missing):
    keep = values.keys() - missing
    wins = sum((values[i] > values[j]) + .5*(values[i] == values[j])
               for i in keep for j in missing)
    # Check via midranks and the Mann–Whitney statistic.
    pool = sorted(values.values())
    ranks = sum((pool.index(values[i])+1+len(pool)-pool[::-1].index(values[i]))/2
                for i in keep)
    assert ranks-len(keep)*(len(keep)+1)/2 == wins
    return wins/(len(keep)*len(missing))


def run(root):
    pins = read(root/'data/manifest.csv',
                'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d')
    path = 'data/ceti2024/buzz_features.csv'
    pin, = [r['sha256'] for r in pins if r['path'] == path]
    units = defaultdict(lambda: defaultdict(dict))
    flag = {}
    for r in read(root/path, pin):
        u = r['unit_id']
        d = units[u][r['dive_id']]
        k = int(r['buzz_order_in_dive'])
        assert k not in d
        d[k] = float(r['median_click_rate_hz'])
        assert isfinite(d[k]) and r['has_kinematics'] in ('True', 'False')
        assert flag.setdefault(u, r['has_kinematics']) == r['has_kinematics']
    missing = {u for u in units if flag[u] == 'False'}
    panels = defaultdict(dict)
    for u, dives in sorted(units.items()):
        rates = [r for d in dives.values() for r in d.values()]
        panels['all'][u] = median(rates)
        panels['dives'][u] = median(median(d.values()) for d in dives.values())
        panels['first'][u] = median(d[1] for d in dives.values())
        print(u, flag[u], len(rates), len(dives), median(rates))
    for name, values in panels.items():
        obs = score(values, missing)
        null = [score(values, set(idx)) for idx in combinations(units, len(missing))]
        print(name, 'ordered share', obs, 'tail', sum(x >= obs for x in null), len(null))
        for u in sorted(units):
            left = {i: v for i, v in values.items() if i != u}
            print(name, 'omit', u, score(left, missing-{u}))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
