"""Reuse the published label screen and original random streams."""
from pathlib import Path
import hashlib
import math
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import reply_direction as rd

SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def read(path):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == SHA
    return rd.prepare(path)


def near(rows):
    w = [c['s'] for c in rows if c['spk'] == 'W']
    return [c for c in rows if c['spk'] == 'W' or
            not any(abs(c['s'] - t) <= .5 for t in w)]


def eligible(obs):
    return sorted(x for x in obs if min(sum(obs[x][d]) for d in 'WN') >= 10)


def qual(tags):
    from collections import defaultdict
    counts = defaultdict(lambda: dict(W=[0], N=[0]))
    for rows in tags.values():
        for d, nums in rd.classify(rows).items():
            counts[rows[0]['date']][d][0] += sum(nums)
    return eligible(counts)


def scores(r):
    w, n = (r[d][2] for d in 'WN')
    return w, n, math.log(w / n)


def show(obs, exp, dates):
    rng = random.Random(1)
    result = rd.ratios(obs, exp, dates)
    for d in 'WN':
        o, e, ratio, a, b, overlap = result[d]
        print(f'{d} turns {o}/{e:.3f} = {ratio:.5f}  overlaps {a}/{b:.3f} = {overlap:.5f}')
    boot = []
    for _ in range(2000):
        r = rd.ratios(obs, exp, [rng.choice(dates) for x in dates])
        if min(r[d][2] for d in 'WN') > 0:
            boot.append(scores(r))
    print('date interval W N delta', len(boot), 'draws')
    for col, point in zip(zip(*boot), scores(result)):
        x = sorted(col)
        print('%+.5f [%+.5f, %+.5f]' % (point, x[int(.025*len(x))], x[int(.975*len(x))-1]))


def run(path):
    tags, counts, blank = read(path)
    clean = {t: near(rows) for t, rows in tags.items()}
    print('Excluded tags', sorted(blank), 'remaining', len(tags))
    for key in sorted({k for c in counts.values() for k in c}):
        print(key, sum(c[key] for c in counts.values()))
    before = qual(tags)
    for which in ['all', 'kept']:
        selected = [t for t in tags if which == 'all' or tags[t][0]['date'] in before]
        n = sum(c['spk'] == 'O' for t in selected for c in tags[t])
        k = sum(len(tags[t]) - len(clean[t]) for t in selected)
        print(which, 'close O', k, '/', n, 'fraction %.6f' % (k/n))
    for label, table in [('unfiltered', tags), ('removed close O', clean)]:
        print('\n' + label)
        obs, exp = rd.per_date({t: rows for t, rows in table.items() if rows})
        dates = eligible(obs)
        print('dates', len(dates), 'of', len(obs), 'turns/overlaps/waits W N, expected turns W N, omit-date ratios W N')
        for x in sorted(obs):
            minus = [y for y in dates if y != x]
            print(x, *('/'.join(map(str, obs[x][d])) for d in 'WN'),
                  *('%.3f' % exp[x][d][0] for d in 'WN'),
                  ' '.join('%.4f' % v for v in scores(rd.ratios(obs, exp, minus))[:2])
                  if x in dates else 'abstain')
        show(obs, exp, dates)
        if before == dates:
            print('original dates unchanged')
        else:
            print('fixed dates', len(before))
            show(obs, exp, before)


if __name__ == '__main__':
    run(sys.argv[1])
