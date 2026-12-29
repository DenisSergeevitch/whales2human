"""Compare nested constraints without fitting forecasts or scoring outcomes."""
from collections import defaultdict
from itertools import product
import sys

import score
from overlap import adjacent, extend


def summary(w, age, lag):
    delays = [5-i for i, value in enumerate(w) if value]
    return len(delays), min(delays) if age else None, sum(delays) if lag else None


def maximum(ends, pools, cues):
    # Best path ending in each six-minute string. Retain links for a witness.
    layers = []
    for i, pool in enumerate(pools):
        step = min(6, ends[i]-ends[i-1]) if i else 6
        layer = {}
        for w in pool:
            if i:
                options = [(v, u) for u, (v, _) in layers[-1].items()
                           if u[step:] == w[:6-step]]
                if not options:
                    continue
                value, parent = max(options)
            else:
                value, parent = 0, None
            layer[w] = value + (adjacent(w) != cues[i]), parent
        layers.append(layer)
    best, w = max((v, u) for u, (v, _) in layers[-1].items())
    flags = {}
    for t, layer in reversed(list(zip(ends, layers))):
        for j, bit in enumerate(w, t-5):
            assert flags.setdefault(j, bit) == bit
        w = layer[w][1]
    changes = 0
    for t, pool, cue in zip(ends, pools, cues):
        history = tuple(flags[j] for j in range(t-5, t+1))
        assert history in pool
        changes += adjacent(history) != cue
    assert changes == best
    return best


def count(rows, age, lag):
    candidates = defaultdict(set)
    for w in product((0, 1), repeat=6):
        if 2 <= sum(w) <= 4:
            candidates[summary(w, age, lag)].add(w)
    possible = simultaneous = 0
    for events in rows.values():
        ends, pools, cues = [], [], []
        for t, e in sorted(events, key=lambda item: item[0]):
            key = (e['k'], e['age'] if age else None,
                   round(e['k'] * e['x'][-5]) if lag else None)
            ends.append(t)
            pools.append(candidates[key])
            cues.append(e['cue'])
        for pool, cue in zip(extend(ends, pools), cues):
            values = {adjacent(w) for w in pool}
            assert cue in values
            possible += len(values) > 1
        simultaneous += maximum(ends, pools, cues)
    assert simultaneous <= possible
    return possible, simultaneous


def run(name, data):
    rows = defaultdict(list)
    cases = score.select(data)[0]
    for tag in {e['a'] for e in cases}:
        times = score.tag_rows(data, tag)
        index = {v: i for i, v in enumerate(times['row'])}
        rows[tag] = [(index[e['arow']], e) for e in cases if e['a'] == tag]
    for mode in ('both', 'age', 'lag', 'count'):
        result = count(rows, mode in ('age', 'both'), mode in ('lag', 'both'))
        if mode == 'both':
            assert result == (0, 0)
        print(name, len(cases), mode, *result)


if __name__ == '__main__':
    print('selection rows count_plus individually simultaneously')
    for name, opts in [('primary', {}), ('original', {'original': True}),
                       ('omit_fault_windows', {'omit': True})]:
        run(name, score.load(*sys.argv[1:3], **opts))
