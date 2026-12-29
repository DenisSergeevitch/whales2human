"""Audit the scope of the strict pace gate without refitting scores."""
from collections import Counter, defaultdict
import csv
import gzip
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'forecast'))
import forecast as F
import strict


def audit(name):
    with gzip.open(ROOT / 'leaders' / f'whales-{name}.csv.gz', 'rt') as f:
        rows = list(csv.DictReader(f))
    assert len({(r['recording'], r['whale']) for r in rows}) == len(rows)
    angle = np.array([float(r['bearing']) for r in rows])
    end = np.array([float(r['end']) for r in rows])
    v, b, _, rec, site = F.table('pace', name)
    assert np.array_equal(rec, [r['recording'] for r in rows])
    repeated = F.window(b, -2, -1)
    assert np.all(b == angle[:, None])
    assert np.all(repeated[:, 1:] == angle[:, None])

    # Share the source table and ended-track baseline only. Rebuild
    # minute availability with slices, and gate on raw track angles.
    residual = np.clip(v-strict.usual(v, F.stamp(rec), rec, site)[:, None], -.7, .7)
    groups = defaultdict(list)
    for i, record in enumerate(rec):
        groups[record].append(i)
    checks = Counter()
    coverage = np.zeros(6, dtype=int)
    for ids in groups.values():
        if len(ids) < 2:
            continue
        for m in range(1, 29):
            past = {}
            for i in ids:
                values = residual[i, max(0, m-2):m]
                if np.isfinite(values).any():
                    past[i] = np.nanmean(values)
            for i in past:
                if not np.isfinite(residual[i, m+1:m+3]).any():
                    continue
                peers = [j for j in past if abs((angle[j]-angle[i]+180) % 360-180) >= 15]
                if not peers:
                    continue
                coverage += [1, len(peers), end[i] > 60*m, end[i] > 60*(m+1),
                             max(end[peers]) > 60*m, max(end[peers]) > 60*(m+1)]
                for j in peers:
                    checks[i, m, 1/len(peers), past[j]] += 1
    original = strict.cases('pace', [name], ended=True, near=False)
    assert checks == Counter(zip(*(original[k] for k in ('whale', 'minute', 'share', 'another'))))
    assert coverage[0] == len(set(zip(original['whale'], original['minute'])))
    return coverage, set(original['day'])


if __name__ == '__main__':
    totals = np.zeros(6, dtype=int)
    days = set()
    print('table issues expanded target_start target_end peer_start peer_end recorder_days')
    for name in F.FILES['test'][1]:
        counts, labels = audit(name)
        print(name, *counts, len(labels), flush=True)
        totals += counts
        days.update(labels)
    print('total', *totals, len(days))
