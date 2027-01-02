"""Recompute the comparisons in the adjacent plan from the pinned release."""

from functools import lru_cache
from itertools import permutations
from statistics import mean
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('ear-vote/results.txt',
            '76519940169993a58421e8a02ba7e52f34c78af86ea8e42b695d07c863041312')


phones = 'ABCEF'
scores = {}
for row in rows[1:21]:
    label, *_, base, fourth, shifted, gain = row.split()
    s, j = label.split('/')[1]
    scores[s, j] = tuple(round(float(x)*10000) for x in (base, fourth, shifted))
assert len(scores) == 20


def compare(active, ref):
    n = len(active)
    gain = {(s, j): x[1] - x[ref] for (s, j), x in scores.items()
            if s in active and j in active}

    @lru_cache(None)
    def bound(remaining, sign):
        if not remaining:
            return 0
        s = active[n - len(remaining)]
        return min(sign * gain[s, j] + bound(remaining.replace(j, ''), sign)
                   for j in remaining if s != j) if remaining != s else float('inf')

    totals = sorted((sum(gain[e] for e in zip(active, perm)), ''.join(perm))
                    for perm in permutations(active)
                    if all(a != b for a, b in zip(active, perm)))
    assert totals[0][0] == bound(active, 1)
    assert totals[-1][0] == -bound(active, -1)
    assert abs(mean(t for t, _ in totals)/n - mean(gain.values())) < 1e-8
    print(active, ('emissions' if ref == 0 else 'shifted'),
          len(totals), sum(t < -n for t, _ in totals),
          sum(abs(t) <= n for t, _ in totals),
          round(totals[0][0]/n/10000, 6), totals[0][1],
          round(mean(gain.values())/10000, 6),
          round(totals[-1][0]/n/10000, 6), totals[-1][1])


print('selectors reference N negative unresolved min judges mean max judges (points)')
for omit in ['', *phones]:
    for ref in (0, 2):
        compare(phones.replace(omit, ''), ref)
