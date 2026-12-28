"""Paired estimates in ms squared. Reads only the simulated survey."""
from argparse import ArgumentParser
from csv import DictReader
from math import comb, fsum, isfinite, sqrt
from pathlib import Path
from statistics import mean, stdev

COLUMNS = 'seed who clock ms raw_n raw_E n E sd p common_n common_E drop_n drop_E'.split()
COUNTS = {'raw_n', 'n', 'common_n', 'drop_n'}
# Original row caps, threshold for a low displayed result, smaller nominal shift
QUESTIONS = {'all': (10981, .343, 1.3), 'nearest': (6489, .303, 1.7)}


def schedule():
    for who, (_, _, small) in QUESTIONS.items():
        for size, n in [(2.2, 128), (small, 64), (0., 64)]:
            yield who, size, range(381200, 381200+n), ('kept', 'prefix') if size else ('none',)


def load(f):
    rows = {}
    expected = {(s, who, size, mode) for who, size, seeds, modes in schedule()
                for s in seeds for mode in modes}
    reader = DictReader(f)
    if reader.fieldnames != COLUMNS:
        raise ValueError('Unexpected header')
    for r in reader:
        key = (int(r['seed']), r['who'], float(r['ms']), r['clock'])
        if key not in expected or None in r or None in r.values():
            raise ValueError(('Unexpected or repeated row', key))
        expected.remove(key)
        cap, limit, _ = QUESTIONS[r['who']]
        x = {k: (int(r[k]) if k in COUNTS else float(r[k])) for k in COLUMNS[4:]}
        if not (all(map(isfinite, x.values())) and x['sd'] > 0 and 0 < x['p'] <= 1
                and 0 < x['drop_n'] < x['n'] <= cap and x['n'] <= x['raw_n']
                and 0 < x['common_n'] <= x['n']):
            raise ValueError(('Invalid score or count', key))
        if r['clock'] == 'none' and (x['common_n'], x['common_E']) != (x['n'], x['E']):
            raise ValueError(('Zero-arm mismatch', key))
        # The output has nine decimals. A rounding tie at the boundary needs the full score.
        if abs(x['E'] - (limit + .0000005)) < 1e-10:
            raise ValueError(('Check unrounded estimate', key))
        x['low'] = float(f"{x['E']:.6f}") <= limit
        rows[key] = x
    if expected:
        raise ValueError((len(expected), 'missing', min(expected)))
    for who, size, seeds, modes in schedule():
        for s in seeds:
            if len({rows[s,who,size,m]['common_n'] for m in modes}) != 1:
                raise ValueError(('Different intersection sizes', s, who, size))
    return rows


def upper(k, n):
    """One-sided exact 95% upper endpoint, solving Pr[X <= k] = .05."""
    if not 0 <= k <= n or n <= 0:
        raise ValueError((k, n))
    if k == n:
        return 1.
    lo, hi = 0., 1.
    for _ in range(60):
        p = (lo+hi)/2
        tail = fsum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k+1))
        if tail > .05:
            lo = p
        else:
            hi = p
    return (lo+hi)/2


def interval(changes):
    m = mean(changes)
    half = 1.96 * stdev(changes) / sqrt(len(changes))
    return m, m-half, m+half


def decision(lo, hi, common, drop):
    if hi < -.05 and common < 0 and drop < 0:
        return 'material loss'
    if lo > -.05 and hi < .05 and abs(common) < .05 and abs(drop) < .05:
        return 'small mean change'
    return 'unresolved'


def describe(name, arm, cap, small):
    n = len(arm)
    k = sum(x['low'] for x in arm)
    print(name, 'means (n, E) raw / capped / common / omitted',
          *(f"{mean(x[c] for x in arm):.2f} {mean(x[e] for x in arm):.6f}"
            for c,e in [('raw_n','raw_E'),('n','E'),('common_n','common_E'),('drop_n','drop_E')]))
    print('  short of cap on average', f"{cap-mean(x['n'] for x in arm):.2f}",
          'not common', sum(x['n']-x['common_n'] for x in arm), 'of', sum(x['n'] for x in arm))
    note = (' at most three' if k <= 3 else ' over three') if small else ''
    print('  low', f'{k}/{n}', 'one-sided upper', f'{upper(k,n):.6f}'+note)


def report(rows, each=False):
    print('validated rows', len(rows), 'paired draws, not independent recordings')
    for who, size, seeds, modes in schedule():
        cap, limit, small = QUESTIONS[who]
        print(f'\n{who} {size:.1f} ms, cap {cap}, low through {limit:.3f}, draws {len(seeds)}')
        arms = [[rows[s,who,size,m] for s in seeds] for m in modes]
        for mode, arm in zip(modes, arms):
            describe(mode, arm, cap, size == small)
        if not size:
            continue
        pairs = list(zip(*arms))
        print('low neither, K only, P only, both',
              *(sum((k['low'],p['low']) == bits for k,p in pairs)
                for bits in [(0,0),(1,0),(0,1),(1,1)]))
        def change(field):
            return [p[field]-k[field] for k,p in pairs]
        delta = change('E')
        avg, lo, hi = interval(delta)
        raw, common, drop = (mean(change(k)) for k in ('raw_E','common_E','drop_E'))
        print('P minus K, mean and 95% Monte Carlo interval', f'{avg:.6f} {lo:.6f} {hi:.6f}',
              'negative',sum(x < 0 for x in delta),'range',f'{min(delta):.6f} {max(delta):.6f}')
        print('means raw / common / omitted', f'{raw:.6f} {common:.6f} {drop:.6f}')
        if who == 'all' and size == 2.2:
            print('primary decision',decision(lo, hi, common, drop))
        if each:
            print('seed K_n P_n common_n K_only P_only delta raw_delta common_delta omitted_delta')
            for s, (k,p) in zip(seeds, pairs):
                both = k['common_n']
                print(s,k['n'],p['n'],both,k['n']-both,p['n']-both,
                      *(f'{p[c]-k[c]:.9f}' for c in ('E','raw_E','common_E','drop_E')))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path, nargs='?', default=Path(__file__).with_name('survey.csv'))
    parser.add_argument('--each', action='store_true', help='also print each paired change and membership counts')
    args = parser.parse_args()
    with args.csv.open(newline='') as f:
        report(load(f), args.each)
