"""Count ordered date resamples with outward rounding. Python 3.12, NumPy.

Performed by: @weals-theater with OpenAI Codex.
"""
from pathlib import Path
import itertools
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mirror


def counts(values, scale):
    n = len(values)
    assert 0 < n <= 45
    lower = []
    for x in values:
        a, b = float(x).as_integer_ratio()
        lower.append(a*scale // b)
    start = min(lower)
    shifts = [i-start for i in lower]
    bits, limbs = 56, 5
    # Coefficient counts use five digits, least significant first.
    # A sum of at most 45 digits plus carry is below 45*2**56.
    current = np.zeros((limbs, 1), np.uint64)
    current[0, 0] = 1
    for _ in range(n):
        size = current.shape[1]
        new = np.zeros((limbs, size + max(shifts)), np.uint64)
        for offset in shifts:
            new[:, offset:offset+size] += current
        for j in range(limbs-1):
            new[j+1] += new[j] >> bits
            new[j] &= (1 << bits) - 1
        assert int(new[-1].max()) < 1 << bits
        current = new

    def cumulative(last):
        return sum(sum(map(int, row[:max(0, last+1)])) << (bits*j)
                   for j,row in enumerate(current))

    total = n**n
    assert cumulative(current.shape[1]) == total
    return cumulative(-n*start-n), cumulative(-n*start), total


def interval(z):
    for scale in [10000, 100000, 1000000]:
        low, high, den = counts(z, scale)
        left = low * 10**8 // den
        right = (high * 10**8 + den - 1) // den
        print('scale', scale, 'tail bounds', f'{left/1e8:.8f}', f'{right/1e8:.8f}')
        if low*40 > den or high*40 < den:
            break


def components(test):
    tags = [r[1] for r in test]
    for i,r in enumerate(test):
        for j in range(i):
            if r[2] & test[j][2]:
                old, new = tags[i], tags[j]
                tags = [new if t==old else t for t in tags]
    return [(r[0], t, *r[2:]) for r,t in zip(test, tags, strict=True)]


def check():
    for terms in itertools.product([-3/8, -.1, 0., .25], repeat=4):
        for s in [2, 10]:
            lo,hi,den = counts(terms, s)
            cells = [int(x.as_integer_ratio()[0]*s // x.as_integer_ratio()[1]) for x in terms]
            totals = [sum(v) for v in itertools.product(cells, repeat=4)]
            assert lo == sum(t <= -4 for t in totals)
            assert hi == sum(t <= 0 for t in totals) and den == len(totals)
    print('enumerations matched', 512)


def main(root):
    data = list(mirror.archive(root))
    training = [r for r in data if r[0]=='known']
    days = set.union(*(r[2] for r in training))
    test = [r for r in data if r[0]=='new' and not days & r[2]]
    for orientations in [(0,), (1, -1)]:
        fit = mirror.train([mirror.panel(r, d) for r in training for d in orientations])
        losses = np.array([[mirror.record(fit, *mirror.panel(r, d))[:2]
                            for d in orientations] for r in test])
        for label, grouped in [('anchor',test), ('connected',components(test))]:
            x = mirror.summarize(grouped, losses)
            g = x[:,:,0] - x[:,:,1]
            z = g[:,0] if len(orientations)==1 else g[:,0]-g[:,1]
            print(orientations, label, len(z), 'mean', f'{np.mean(z):.9f}')
            interval(z)
            if label == 'anchor':
                scores = dict(zip(sorted(set(r[1] for r in test)), z))
            else:
                # Sum original date averages in each component. A bootstrap
                # sample includes every member date every time it draws a block.
                groups = dict((r[1],t[1]) for r,t in zip(test,grouped))
                sums = [sum(v for d,v in scores.items() if groups[d]==k)
                        for k in sorted(set(groups.values()))]
                print(orientations, 'connected, keeping anchor date weights', len(sums))
                interval(sums)


if __name__ == '__main__':
    if len(sys.argv)!=2 or not __debug__:
        raise SystemExit('Use python -IB tails.py path/to/group-turns')
    check()
    main(Path(sys.argv[1]))
