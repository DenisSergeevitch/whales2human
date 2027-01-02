"""Check whether four decisions admit coherent two-track rank orders."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import comb, prod
from pathlib import Path
from typing import NamedTuple
import csv

FILE = Path(__file__).resolve().parents[1] / 'ble-pulse-transfer/pulse.csv'
HASH = '30fcb407b2b43c8c066fe14ebda91fd8b43707706cf777e535a42f9ce70ae1f7'
EDGES = ('AB', 'BA', 'AA', 'BB')


class Minute(NamedTuple):
    utc: str
    line: int
    observed: tuple
    peak: tuple

    @property
    def date(self):
        return self.utc[:10]

    @property
    def cross(self):
        return self.observed[0] * self.observed[1]

    @property
    def own(self):
        return self.observed[2] * self.observed[3]


def edges(signs):
    x, y, z, w = signs
    return x*w, y*z, x*z, y*w


def changes(signs):
    return min(sum(a != b for a,b in zip(edges(rank), signs))
               for rank in product((-1,1), repeat=4))


def load():
    assert sha256(FILE.read_bytes()).hexdigest() == HASH
    with FILE.open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({r['utc'] for r in rows}) == 143
    assert Counter(r['short'] for r in rows) == {'0':126, '1':17}
    groups = defaultdict(list)
    for line, r in enumerate(rows, 2):
        if not int(r['ok']):
            continue
        lag = list(map(int, r['lags'].split()))
        assert len(lag) == 8
        ranks = [(a > b)-(a < b) for a,b in zip(lag[:4], lag[4:])]
        for key in ('pulse','spectrum'):
            v = tuple(int(r[key+e]) for e in EDGES)
            assert set(v) <= {-1,0,1}
            groups[int(r['short']),key].append(Minute(r['utc'], line, v, edges(ranks)))
    for short, target in enumerate(((82,64,53), (10,7,7))):
        m = groups[short, 'pulse']
        assert (len(m), *(sum(r.observed[i] == 1 for r in m) for i in range(2))) == target
    return groups


def distribution(own, cross):
    n, a, b = len(own), own.count(1), cross.count(1)
    # Choose b positions for the positive cross-products. With k of them
    # at positive own-products, n-a-b+k negatives also coincide.
    count = {n-a-b+2*k: comb(a,k)*comb(n-a,b-k) for k in range(max(0,a+b-n), min(a,b)+1)}
    assert sum(count.values()) == comb(n,b)
    # Independent subset count tracking placements and matches.
    ways = {(0,0): 1}
    for sign in own:
        new = Counter()
        for (placed, hits), freq in ways.items():
            for x in (1,-1):
                if placed + (x == 1) <= b:
                    new[placed+(x == 1), hits+(x == sign)] += freq
        ways = new
    assert {k:w for (i,k),w in ways.items() if i == b} == count
    cyclic = Counter(sum(a == b for a,b in zip(own, cross[i:]+cross[:i])) for i in range(n))
    expectation = F(a*b+(n-a)*(n-b), n)
    for table in (count, cyclic):
        assert sum(k*w for k,w in table.items()) == sum(table.values())*expectation
    return count, cyclic


def combine(distributions):
    total = Counter({0:1})
    for d in distributions:
        new = Counter()
        for x,y in product(total, d):
            new[x+y] += total[x]*d[y]
        total = new
    return total


def show(label, groups):
    n = sum(len(g) for g in groups.values())
    if n == 0:
        print(label, 'no cases')
        return False
    obs = sum(r.cross == r.own for g in groups.values() for r in g)
    equal = sum(F(sum(r.cross == r.own for r in g), len(g)) for g in groups.values())/len(groups)
    ref = [distribution([r.own for r in g], [r.cross for r in g]) for g in groups.values()]
    full, cyclic = [combine(cases) for cases in zip(*ref)]
    expected = F(sum(k*w for k,w in full.items()), sum(full.values()))
    tail, rot = [F(sum(w for k,w in d.items() if k >= obs), sum(d.values())) for d in (full, cyclic)]
    gain = (obs-expected)/n
    print(label, len(groups), n, obs, f'{100*obs/n:.3f}', f'{100*float(equal):.3f}',
          f'{float(expected):.4f}', f'{100*float(gain):.4f}', f'{float(tail):.8g}', f'{float(rot):.8g}')
    return 4*obs >= 3*n and gain >= F(1,10) and (label != 'all' or tail <= F(1,20))


def examine(rows, peaks):
    clean = sorted((m for m in rows if all(m.observed)), key=lambda m:m.utc)
    group = defaultdict(list)
    for m in clean:
        group[m.date].append(m)
        assert changes(m.observed) == (prod(m.observed) == -1)
        assert (prod(m.observed[1:]) == m.observed[0]) == (m.own == m.cross)
    odd = [m for m in clean if m.cross != m.own]
    n, hits = len(clean), len(clean)-len(odd)
    print('Eligible, complete, ties, simultaneous lower upper of eligible',
          len(rows), n, len(rows)-n, hits, hits+len(rows)-n)
    print('Minimum changes, AB by other signs, assigned AB', len(odd), hits,
          sum(m.observed[0] == 1 for m in clean))
    print('Contradictory lines', *(m.line for m in odd))
    if odd:
        print('Example', odd[0].utc, odd[0].line, odd[0].observed)
    print('slice dates complete compatible percent equal_date_percent',
          'expected excess_pp permutation_upper cyclic_upper')
    pass_all = show('all', group)
    passed = [show('omit_'+day, {d:g for d,g in group.items() if d != day})
              for day in sorted(group)]
    show('before_5_Nov', {d:g for d,g in group.items() if d < '2019-11-05'})
    if peaks:
        for i,e in enumerate(EDGES):
            use = [m for m in clean if m.peak[i]]
            print('Peak', e, 'ties comparable correct', n-len(use), len(use),
                  sum(m.observed[i] == m.peak[i] for m in use))
        full = [m for m in clean if all(m.peak)]
        print('All peak orders available, all four decisions agree',
              len(full), sum(m.peak == m.observed for m in full))
    if n < 40 or len(group) < 5:
        return 'insufficient'
    return 'pass' if pass_all and all(passed) else 'miss'


def check():
    for obs in product((-1,1), repeat=4):
        k = changes(obs)
        assert k == (prod(obs) < 0)
        for i in range(4):
            relabel = edges([1 if j != i else -1 for j in range(4)])
            assert changes(tuple(a*b for a,b in zip(obs,relabel))) == k
    assert changes((1,1,-1,1)) == 1
    count, cyclic = distribution([1,1,-1,-1], [1,-1,1,-1])
    assert count == {0:1,2:4,4:1} and cyclic == {2:4}
    print('All binary patterns, relabelings and reference toy passed')


def contrast(groups):
    print('Post hoc on wider panel, joint consistency vs all-correct, by date')
    dated = defaultdict(Counter)
    for pulse, spectrum in zip(groups[0,'pulse'],groups[0,'spectrum'],strict=True):
        assert pulse.line == spectrum.line
        if all(pulse.observed) and all(spectrum.observed):
            row = dated[pulse.date]
            row['n'] += 1
            row['pulse'] += pulse.cross == pulse.own
            row['spectrum'] += spectrum.cross == spectrum.own
            row['all_pulse'] += min(pulse.observed) == 1
            row['all_spectrum'] += min(spectrum.observed) == 1
    print('date n pulse_consistent spectrum_consistent pulse_all_correct spectrum_all_correct')
    for day, d in sorted(dated.items()):
        print(day, d['n'], d['pulse'], d['spectrum'], d['all_pulse'], d['all_spectrum'])
    print('total', sorted(sum(dated.values(), Counter()).items()))
    gaps = [F(d['spectrum']-d['pulse'],d['n']) for d in dated.values()]
    count = sum(sum(a*b for a,b in zip(signs,gaps)) >= sum(gaps)
                for signs in product((-1,1), repeat=len(gaps)))
    print('One-sided date sign reference', count, 2**len(gaps))


def main():
    check()
    groups = load()
    for short in (0,1):
        for feature in ('pulse','spectrum'):
            print('Short', short, feature)
            result = examine(groups[short,feature], feature == 'pulse')
            if not short and feature == 'pulse':
                print('Primary', result)
    contrast(groups)


if __name__ == '__main__':
    main()
