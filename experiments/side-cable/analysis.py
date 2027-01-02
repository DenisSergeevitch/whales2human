"""Recompute the comparisons in the adjacent plan from the pinned release."""

from collections import Counter, defaultdict
from csv import DictReader
from itertools import combinations
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('layered-clock/side-marks.tsv',
            'd58b066cc47fc84fb041f7e603577257af29abed5170046691de85c8f814bdd7')


channels = ['ab', 'ac', 'bc']
marks = defaultdict(dict)
for r in DictReader(rows, delimiter='\t'):
    cell = (r['day'], r['arm'], r['pair'], int(r['shift_ms']))
    support = {edge for edge in channels if float(r['rho_'+edge]) >= .55
               and all(float(r['r_'+c]) >= 3 for c in edge)}
    assert r['mark'] not in marks[cell]
    marks[cell][r['mark']] = support
assert len(marks) == 158*3


def audit(arm, shift, days, label):
    counts = Counter()
    for (day, kind, pair, offset), slots in marks.items():
        if kind != arm or day not in days or offset != shift:
            continue
        assert len(slots) == 8
        counts['total'] += 1
        sets = list(slots.values())
        counts['absent'] += sum(not s for s in sets)
        common = set.intersection(*sets)
        for edge in common:
            counts[edge] += 1
        covered = {e: {m for m, s in slots.items() if e in s} for e in channels}
        cost = next((k for k in [1, 2, 3] for c in combinations(channels, k)
                     if len(set.union(*(covered[e] for e in c))) == 8), 0)
        assert bool(cost) == all(sets) and (cost == 1) == bool(common)
        counts[cost] += 1
    complete = counts['total']-counts[0]
    print(arm, shift, label, counts['total'], counts['absent'], complete,
          counts[1], counts[2], counts[3], *[counts[e] for e in channels])
    return complete


days = {r[0] for r in marks}
print('arm shift sample pairs empty_slots complete need_1 need_2 need_3 ab ac bc')
for arm, expected in [('original', 8), ('other', 46)]:
    assert audit(arm, 0, days, 'all') == expected
    for shift in (-137, 137):
        audit(arm, shift, days, 'all')
    for d in sorted(days):
        audit(arm, 0, {d}, d)
        audit(arm, 0, days-{d}, 'omit-'+d)
