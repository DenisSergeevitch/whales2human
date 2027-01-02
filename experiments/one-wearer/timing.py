"""Secondary test of B persistence at A-selected times. See TIMING.md."""
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, fsum, prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import PAIR, PAIRS, OFF, NOR, Record, labels, load, norway, ref, train, panel
import numpy as np


def allocation(ev, weights, delta, rule, condition_a):
    cells = defaultdict(list)
    for i, z in enumerate(ev):
        if rule == 'P' and not z['distinct']:
            assert not z['P']
            continue
        key = z['key'][:2], ref.sign(z['row']['h'][1]), z['direction'] if condition_a else None
        cells[key].append(i)
    choices = [(idx, sum(ev[i][rule] for i in idx)) for idx in cells.values()]
    size = prod(comb(len(idx), n) for idx, n in choices)
    movable = sum(len(idx) for idx, n in choices if 0 < n < len(idx))
    costs = [w*d for w, d in zip(weights, delta)]
    mean_gain = fsum(costs[i]*n/len(idx) for idx, n in choices for i in idx)
    better = 'NA'
    if size <= 1000000:
        actual = fsum(x for x, z in zip(costs, ev) if z[rule])
        groups = [[fsum(costs[i] for i in subset) for subset in combinations(idx, n)]
                  for idx, n in choices]
        gains = np.fromiter((fsum(values) for values in product(*groups)), dtype=float)
        assert len(gains) == size and abs(gains.mean()-mean_gain) < 1e-12
        better = int(np.count_nonzero(gains >= actual-1e-12))
        assert better >= 1
    return size, movable, mean_gain, better


def inspect(label, ev):
    assert ev
    sides = Counter(z['key'][:2] for z in ev)
    days = Counter(b[:-1] for g, b in sides)
    weights = [1/(len(days)*days[z['b'][:-1]]*sides[z['key'][:2]]) for z in ev]
    assert abs(sum(weights)-1) < 1e-12
    baseline = [z['p']['C'] for z in ev]
    new = [ref.log_odds_update(p, ref.sign(z['row']['h'][1])) for p, z in zip(baseline, ev)]
    delta = [z['losses']['C']-(p-z['y'])**2 for p, z in zip(new, ev)]
    flips = [(p >= .5) != (old >= .5) for p, old in zip(new, baseline)]
    scores = {}
    print(label, 'rows', len(ev))
    for rule in ('C', 'always', 'pressure', 'G', 'P'):
        which = [i for i, z in enumerate(ev)
                 if rule == 'always' or (rule == 'pressure' and z['distinct']) or z.get(rule, False)]
        gain = fsum(weights[i]*delta[i] for i in which)
        scores[rule] = gain
        print(rule, 'selected/flip/fixed/gain', len(which), sum(flips[i] for i in which),
              sum(flips[i] and (new[i] >= .5) == ev[i]['y'] for i in which), f'{gain:+.8f}')
        if rule in ('G', 'P'):
            for extra in (False, True):
                n, free, avg, better = allocation(ev, weights, delta, rule, extra)
                print('  signs', 'AB' if extra else 'B', 'N/free/mean/at_least',
                      n, free, f'{avg:+.8f}', better)
                scores[rule+str(extra)] = avg
    for m in ['H', 'persistence']:
        scores[m] = fsum(w*(z['losses']['C']-z['losses'][m]) for w, z in zip(weights, ev))
        print(m, 'gain', f'{scores[m]:+.8f}')
    scores['pass'] = scores['P'] > max(scores[m] for m in
                                        ('C', 'H', 'persistence', 'always', 'pressure', 'PFalse', 'PTrue'))
    return scores


def main(folder):
    assert __debug__
    depth, cut, fit, check = norway(folder/'Supplementary_data.Rdata')
    rc = labels()
    raw, lists = load(folder, rc)
    clicks = {k: np.asarray(ts, dtype=np.int64) for k, ts in lists.items()}
    tags = sorted(k for k in rc if k in clicks and k[:4] <= 'sw16')
    model = train(tags, rc, clicks)
    end = {k: len(v)*100 for k, v in raw.items()}
    end.update({k: depth[k][-1].available-off for k, off in NOR.items()})
    for method, detector in [('learned', model), ('rigid', None)]:
        print(method)
        records = {k: Record(clicks[k], max(int(clicks[k][-1]), end[k])+21000, detector) for k in end}
        for name, pair in PAIR.items():
            _, _, ev = panel(name, pair, (depth, cut, fit, check), records)
            stats = inspect(name, ev)
            if name == '241':
                positive = stats['P'] > 0
        stress = []
        for phase in (0, 15, 30, 45):
            pressure = {k: [ref.DepthRow(OFF[k]+100*j, OFF[k]+100*j, float(x[j]), j, True)
                            for j in range(10*phase, len(x), 600)] for k, x in raw.items()}
            data = pressure, {k: [] for k in OFF}, fit, check
            ev = []
            for g, pair in PAIRS.items():
                ev.extend(panel(g, pair, data, records, trim=False)[2])
            test = inspect('phase '+str(phase), ev)
            stress.append(test['pass'])
            if not phase:
                if method == 'learned':
                    assert round(test['P'], 8) == .00565165 and round(test['G'], 8) == .00614469
                for d in sorted({k[:-1] for k in OFF}):
                    kept = [z for z in ev if not z['b'].startswith(d)]
                    stress.append(inspect('drop '+d, kept)['pass'])
        print('all timing checks pass', positive and all(stress))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
