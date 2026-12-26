"""Controlled splits of actual timing lists. Label generation never sees directions."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from random import Random
from statistics import mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anchor import BLOCK, MINUTE, exposed, sample
from phase import counts, rank


def accepted(x):
    if len(x) < 15:
        return False
    gap = np.diff(x)
    return (np.count_nonzero(gap < 3000)*10 < len(gap) and 3500 < np.median(gap) < 25000)


def run(root):
    x, y = np.arange(1000, MINUTE, 12000), np.arange(7000, MINUTE, 12000)
    combined = np.arange(1000, MINUTE, 6000)
    assert np.array_equal(combined[::2], x) and np.array_equal(combined[1::2], y)
    c = counts(x, y)[0]
    print('identical lists, A B contacts S', len(x), len(y), c[0], float(rank(c)))
    coin, offset = Random(33351), Random(33352)
    stats = [Counter(), Counter()]
    values = [defaultdict(lambda: defaultdict(list)) for _ in range(2)]
    for row in sample(root):
        t = row.clicks
        if t is None or len(t) < 36:
            continue
        for rep in range(33):
            kind = int(rep > 0)
            all_n = stats[kind]
            all_n['attempt'] += 1
            flag = (np.arange(len(t)) % 2 == 0 if not rep
                    else np.array([coin.randrange(2) == 0 for _ in t]))
            a, b = t[flag], t[~flag]
            if not (accepted(a) and accepted(b)):
                all_n['pace_or_count'] += 1
                continue
            if not exposed(a, b):
                all_n['blocks'] += 1
                continue
            all_n['used'] += 1
            p = offset.randrange(BLOCK)
            c = counts(a, b)[0]
            real, fake = rank(c), rank(c, p)
            result = (1 if real > fake else Fraction(1, 2) if real == fake else 0,
                      int(real >= Fraction(9, 10)), int(fake >= Fraction(9, 10)))
            values[kind][row.night][row.line].append(result)
    for name, stat, data in zip(('alternating', 'random'), stats, values):
        print(name, 'attempt count_or_pace blocks used trains nights',
              *(stat[k] for k in ('attempt', 'pace_or_count', 'blocks', 'used')),
              sum(map(len, data.values())), len(data))
        print('night trains win high_split high_shift')
        nights = []
        for night, rows in sorted(data.items()):
            per_train = [[mean(v) for v in zip(*batch)] for batch in rows.values()]
            z = list(map(mean, zip(*per_train)))
            nights.append(z)
            print(night, len(per_train), *(f'{float(x):.9f}' for x in z))
        print('equal night', *(f'{float(mean(z)):.9f}' for z in zip(*nights)))


if __name__ == '__main__':
    run(sys.argv[1])
