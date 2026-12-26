"""Compare single-sensor timing to multi-receiver delay labels by night."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anchor import sample, paired, label, exposed
from phase import score

MODES = ('close', 'all', 'far', 'minute', 'veto', 'linear', 'no_anchor', 'tempo')


def prepare(root):
    trains = sample(root)
    stats = defaultdict(Counter)
    changes = []
    present = defaultdict(set)
    rows = []
    for a, b in paired(trains):
        path = label(a, b)
        f = label(a, b, floating=True)
        if f != path:
            changes.append((a.line, b.line, path, f))
        ipi = abs(a.voice-b.voice)
        stat = stats[path, 'close' if ipi < 100 else 'far']
        stat['all'] += 1
        if a.clicks is None or b.clicks is None:
            stat['missing'] += 1
            continue
        if not exposed(a.clicks, b.clicks):
            stat['exposure'] += 1
            continue
        stat['timed'] += 1
        present[path, 'close' if ipi < 100 else 'far'].add(a.night)
        sans = label(a, b, skip=True)
        if path not in '+-' and sans not in '+-':
            continue
        s, m, v, linear, reason, contacts = score(a.clicks, b.clicks)
        stat['veto_'+reason] += 1
        stat['linear_drop'] += int(linear is None)
        modes = dict(close=s, all=s, far=s, minute=m, veto=v, linear=linear,
                     no_anchor=s, tempo=s)
        controls = -ipi, -a.n-b.n, -abs(a.gap-b.gap)
        tempo = 10*max(a.gap, b.gap) <= 11*min(a.gap, b.gap)
        rows.append((a, b, path, sans, modes, controls, tempo, contacts))
    print('clear trains', len(trains), 'anchor available', sum(a.clicks is not None for a in trains))
    print('floating classification changes line line exact float', changes)
    print('label band all missing exposure_loss timed nights veto_identity veto_support linear_loss')
    for k, st in sorted(stats.items()):
        print(*k, *(st[i] for i in ('all', 'missing', 'exposure', 'timed')),
              len(present[k]), st['veto_identity'], st['veto_short'], st['linear_drop'])
    print('last three columns evaluated when at least one geometry definition resolves the pair')
    return rows


def records(rows, mode):
    for a, b, path, sans, vals, controls, tempo, contacts in rows:
        y = sans if mode == 'no_anchor' else path
        if y not in '+-' or vals[mode] is None:
            continue
        if mode == 'tempo' and not tempo:
            continue
        if mode != 'all' and ((-controls[0] >= 100) != (mode == 'far')):
            continue
        yield a.night, a.site, y, (vals[mode], *controls), a.line, b.line, contacts


def auc(p, n):
    if not p or not n:
        return None
    return tuple(F(sum(1+int(u > v)-int(u < v) for u, v in product(x, y)), 2*len(x)*len(y))
                 for x, y in zip(zip(*p), zip(*n)))


def fmt(x):
    return ' '.join(f'{float(v):.8f}' for v in x) if x else 'NA'


def summarize(source, mode):
    pairs = list(records(source, mode))
    group = defaultdict(lambda: defaultdict(list))
    pool = defaultdict(list)
    for day, site, y, v, *_ in pairs:
        group[day, site][y].append(v)
        pool[y].append(v)
    nights = defaultdict(list)
    actual = Counter()
    for (day, site), z in sorted(group.items()):
        value = auc(z['+'], z['-'])
        if value is not None:
            nights[day].append(value)
            actual.update({y: len(z[y]) for y in '+-'})
    print(mode, 'all +/-', len(pool['+']), len(pool['-']), 'pooled', fmt(auc(pool['+'], pool['-'])))
    for y in '+-':
        print('  class', y, 'nights', len({d for d, _, k, *_ in pairs if k == y}),
              'means S minusIPI minusN minusGap', fmt(list(map(mean, zip(*pool[y])))))
    print('  matched +/- sites-by-night nights', actual['+'], actual['-'], sum(map(len, nights.values())), len(nights))
    dated = []
    for d, z in sorted(nights.items()):
        day = tuple(map(mean, zip(*z)))
        dated.append(day)
        if mode == 'close':
            print(' ', d, 'sites', len(z), fmt(day))
    if dated:
        avg = list(map(mean, zip(*dated)))
        print('  mean', fmt(avg), 'reverse N, gap', fmt([1-avg[2], 1-avg[3]]))
    if mode != 'close':
        return
    supported = len(nights) >= 4 and min(actual[y] for y in '+-') >= 10
    print('support', supported)
    if len(dated) > 1:
        n = len(dated)
        scores = [row[0] for row in dated]
        leave = [(sum(scores)-z)/(n-1) for z in scores]
        rng = Random(3335)
        draws = sorted(sum(scores[rng.randrange(n)] for _ in range(n))/n for _ in range(20000))
        print('  deletion range, bootstrap interval', fmt([min(leave), max(leave), draws[499], draws[19500]]))
        win = (avg[0] >= F(7, 10) and min(leave) > F(1, 2) and draws[499] > F(1, 2)
               and avg[0] > max(*avg[1:], 1-avg[2], 1-avg[3]))
        print('  verdict', 'insufficient' if not supported else 'lead' if win else 'retire')
    else:
        print('  verdict insufficient')
    print('  counterexamples night site label i j S contacts')
    for label, sign in [('-', -1), ('+', 1)]:
        lines = [r for r in pairs if r[2] == label]
        for d, site, y, v, i, j, c in sorted(lines, key=lambda z: (sign*z[3][0], z[4], z[5]))[:10]:
            print(' ', d, site, y, i, j, fmt([v[0]]), c)


if __name__ == '__main__':
    source = prepare(sys.argv[1])
    print('AUC order S minusIPI minusN minusGap')
    for case in MODES:
        summarize(source, case)
