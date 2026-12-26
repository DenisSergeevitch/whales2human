"""Reconstruct age checks on paired unseeded decisions. Export totals only."""
import csv
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np


here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
with (here / 'id-bandcopy-adeondays-cache.csv').open() as f:
    hashes = {r['name']: r['sha256'] for r in csv.DictReader(f)}


@lru_cache(None)
def load(folder, key):
    path = root / folder / (key + '.npz')
    if sha256(path.read_bytes()).hexdigest() != hashes[key]:
        raise ValueError('Unexpected cache')
    with np.load(path, allow_pickle=False) as a:
        return a['times'], {q[-1]: q[:4].reshape(2, 2) for q in a['q']}


def eligible(t, seeds, start, prior):
    j = start + len(prior)
    for k in (0, 1):
        history = list(reversed(seeds[k]))
        history.extend(start + i for i, choice in enumerate(prior) if choice == str(k))
        if not (t[j] - t[history[-2]] <= 2.50 and t[j] - t[history[-1]] >= .05):
            return False
    return True


def evaluate(r, gate):
    repeat = r['site'] == 'repeat'
    t, pairs = load('ble-rep' if repeat else 'adeonline-data',
                    Path(r['filename']).stem if repeat else r['date'])
    start = int(r['start'])
    truth, own, assisted = r['truth'], r[gate], r[gate + '_oracle']
    assert len(truth) == len(own) == len(assisted) == 5
    assert set(truth + own + assisted) <= set('016')
    counts = Counter(blocks=1)
    for i, y in enumerate(truth):
        a = eligible(t, pairs[start], start, own[:i])
        b = eligible(t, pairs[start], start, truth[:i])
        u, v = own[i] != '6', assisted[i] != '6'
        assert (not u or a) and (not v or b)
        if own[:i] == truth[:i]:
            assert own[i] == assisted[i]
        if y != '6':
            # Post-result check of why assisted hits fell on the repeat panel.
            if own[i] == y != assisted[i]:
                counts['hit_lost_score' if b else 'hit_lost_age'] += 1
            if assisted[i] == y != own[i]:
                counts['hit_gained_score' if a else 'hit_gained_age'] += 1
            continue
        counts['outside'] += 1
        if u == v:
            counts['both' if u else 'neither'] += 1
        elif u:
            counts['removed_score' if b else 'removed_age'] += 1
        else:
            counts['added_score' if a else 'added_age'] += 1
    return counts


totals = defaultdict(Counter)
seen = set()
log = root / 'daytruth-blocks.csv'
if sha256(log.read_bytes()).hexdigest() != 'a2557479739fd16364ead420c2f33339ba1d59053af197c5357fee7922160347':
    raise ValueError('Unexpected paired history log')
with log.open() as f:
    for row in csv.DictReader(f):
        key = row['filename'], row['start']
        assert row['k'] == '2' and key not in seen
        seen.add(key)
        for policy in ('baseline', 'calibrated'):
            totals[row['site'], policy].update(evaluate(row, policy))
assert len(seen) == 2292
columns = 'blocks outside both neither removed_age removed_score added_age added_score'.split()
hits = 'hit_lost_age hit_lost_score hit_gained_age hit_gained_score'.split()
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow(['site', 'policy', *columns, *hits])
for (site, policy), counts in sorted(totals.items()):
    assert counts['outside'] == sum(counts[k] for k in columns[2:])
    writer.writerow([site, policy, *(counts[k] for k in columns + hits)])
