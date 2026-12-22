"""Exploratory model checks after the primary forecast. See partner-bits-checks.md."""
import argparse
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_bits as p


def losses(turns, clip=False, mix=False):
    """Key each test decision by date, focal source row and step."""
    results = defaultdict(dict)
    for k in p.STEPS:
        at_risk = [u for u in turns if u.b.n >= k]
        for day in sorted({u.day for u in at_risk}):
            train = [u for u in at_risk if u.day not in (p.EXTRA, day)]
            test = [u for u in at_risk if u.day == day]
            y = np.array([u.b.n > k for u in test], dtype=int)
            for m in 'HF':
                if clip and train:
                    n = Counter(u.day for u in train)
                    w = np.array([len(train)/(len(n)*n[u.day]) for u in train])
                    x = np.array([p.features(u, k, m) for u in train])
                    mu = np.average(x, axis=0, weights=w)
                    sd = np.sqrt(np.average((x-mu)**2, axis=0, weights=w))
                    sd[sd < p.TOL] = 1.
                    t = np.array([u.b.n > k for u in train], dtype=int)
                    beta, *_ = p.newton((x-mu)/sd, t, w)
                    z = np.array([p.features(u, k, m) for u in test])
                    z = np.clip(z, x.min(axis=0), x.max(axis=0))
                    logits = ((z-mu)/sd) @ beta[:-1] + beta[-1]
                else:
                    logits = p.predict(train, test, k, m, None, Counter())
                loss = np.logaddexp(0., (1-2*y)*logits)/np.log(2)
                if mix:
                    loss = -np.log2(.99*np.exp2(-loss)+.005)
                for u, v in zip(test, loss):
                    results[day, u.b.row, k][m] = float(v)
    return [dict(day=d, b=b, k=k, gain=z['H']-z['F'], **z)
            for (d, b, k), z in results.items()]


def display(label, records):
    for sub, flag in [('S01', False), ('sw103a', True)]:
        part = [r for r in records if (r['day'] == p.EXTRA) == flag]
        s = p.summary(part, 'HF')
        d = s['equal_date']
        print(label, sub, s['turns'], *(f'{d[k]:.9f}' for k in ('H', 'F', 'gain')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('s01', type=Path)
    parser.add_argument('s19a', type=Path)
    args = parser.parse_args()
    dev, _ = p.load(args.s01, p.S01, {tag[:5]: tag for tag in p.DAYS if p.DAYS[tag] != p.EXTRA})
    extra, _ = p.load(args.s19a, p.S19A, {'sw103': 'sw103a'})
    turns = dev + extra
    base = losses(turns)
    print('scope sample turns H F gain (equal date weights)')
    display('primary', base)
    display('omit_pair_fixed', [r for r in base if (r['day'], r['b']) != ('2015-03-26', 1686)])
    filtered = [u for u in turns if (u.day, u.a.row, u.b.row) != ('2015-03-26', 1685, 1686)]
    if len(filtered) != len(turns)-1:
        raise ValueError('Check the disputed pair')
    display('omit_pair_refit', losses(filtered))
    for day in sorted({u.day for u in dev}):
        display('refit_without_'+day, losses([u for u in turns if u.day != day]))
    display('train_range', losses(turns, clip=True))
    display('coin_mixture', losses(turns, mix=True))
    e = [r for r in base if r['day'] == p.EXTRA]
    by_b = defaultdict(float)
    for r in e:
        by_b[r['b']] += r['gain']
    best = max(by_b, key=by_b.get)
    total = fsum(by_b.values())
    print('sw103a top B, top1 and top3 share', best, by_b[best]/total,
          sum(sorted(by_b.values(), reverse=True)[:3])/total)
    print('sw103a omit best fixed', (total-by_b[best])/(len(by_b)-1))
    print('sw103a step four share', sum(r['gain'] for r in e if r['k'] == 4)/total)


if __name__ == '__main__':
    main()
