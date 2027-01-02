"""Exhaustive tiny counterchecks, without input files."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import DAY, joint, local, zero_options
from roster import Cue


def brute(group, prior, reuse):
    # Give credit by binary vector. Compare pairs directly, without marginal identities.
    indices = range(len(group))
    targets = Counter(c.reply for c in group if c.reply is not None)
    if not reuse:
        targets = Counter(targets.keys())
    for hits in product([0, 1], repeat=len(group)):
        if Counter(group[i].reply for i in indices if hits[i]) != targets:
            continue
        for pos in product([0, 1], repeat=len(group)):
            k = sum(pos[i] and not group[i].strict for i in indices)
            w = sum(not pos[i] and group[i].strict for i in indices)
            if w > 1:
                continue
            a = b = m = 0
            for i, j in product(indices, repeat=2):
                if pos[i] and not pos[j] and (not prior or group[i].prior == group[j].prior):
                    a += hits[i] - hits[j]
                    b += hits[i]*group[i].first - hits[j]*group[j].first
                    m += 1
            yield k, w, a, b, m


def toy():
    # Shared first B across prior strata. Include pure and empty cells, ties, strict errors.
    n = 0
    for flags in product([0, 1], repeat=4):
        for order in product([0, 1], repeat=3):
            g = [Cue('119a', i, flags[i], i % 2, (), False, b, early)
                 for i, (b, early) in enumerate(zip([1, 1, 2, None], order+(0,)))]
            for p, r in product([False, True], repeat=2):
                assert set(local(g, p, r)) == set(brute(g, p, r))
                n += 1
    print('Label and credit checks', n)

    # Removing the middle row of the first group splits two retained rows 99 s apart.
    def row(time, strict):
        return Cue('090a', time, strict, 0, (0, 5), False, None, False)

    a, b, c, d, e = [row(t, t in (50, 99, 202)) for t in (0, 50, 99, 201, 202)]
    z = zero_options([[a, b, c], [d, e]], {b, e}, 1, 5)
    direct = {}
    fixed = [Cue('119a', i, i < 2, i % 2, (), False, b, i == 0)
             for i, b in enumerate((1, 1, 2, None))]
    for split in [[[a], [c], [d, e]], [[a, b, c], [d]]]:
        for entries in product(*(brute(q, True, False) for q in [fixed]+split)):
            k, w, u, v, m = map(sum, zip(*entries))
            if w > 1:
                continue
            days = (DAY['119'] if entries[0][4] else 0) + (DAY['090'] if m > entries[0][4] else 0)
            key = k, w, days, u, v
            direct.setdefault(key, []).append(m)
    assert joint([fixed], z, 3) == {k: (min(v), max(v)) for k, v in direct.items()}
    print('Two-day joint states', len(direct))


if __name__ == '__main__':
    toy()
