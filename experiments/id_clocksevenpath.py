"""Probe only the original corresponding ordinals in each synthetic train."""
from collections import Counter
import csv
from itertools import product
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ARMS = ('first', 'last', 'interior', 'random')
RULES = ('interior', 'seven', 'union', 'restricted')
STATE = ('missing', 'ineligible', 'timing', 'cap', 'pass')


def test(x, z, mixed, omit):
    idx = np.delete(np.arange(8), omit)
    source = x[idx]
    gaps = np.diff(source if omit in (0, 7) else x)
    if min(gaps) < .1 or max(gaps) > 2 or gaps.std() <= .025:
        return 1
    dst = z[idx]
    u = source[1:]-source[0]
    diff = dst[1:]-dst[0]-u
    invalid = max(-.001, max((diff-.002)/u)) > min(.001, min((diff+.002)/u))
    assert invalid == (np.any(abs(diff) > .002+.001*u) or
                       np.any(np.outer(diff-.002, u) > np.outer(u, diff+.002)))
    if invalid:
        return 2
    ranks = mixed.searchsorted(dst)
    assert np.array_equal(mixed[ranks], dst) and min(np.diff(ranks)) > 0
    return 3 if np.any(np.diff(ranks) > 3*np.diff(idx)) else 4


def support(groups):
    # First offsets for all options are checked within one second of the plant.
    best = 0
    for chosen in product(*[[None, *g] for g in groups]):
        times = sorted(m for m in chosen if m is not None)
        if all(b >= a+2 for a, b in zip(times, times[1:])):
            best = max(best, len(times))
    return best


def evaluate(plant, y, dropped, locations):
    counts = Counter()
    groups = {k: [] for k in RULES}
    if plant is not None:
        lag, source, copied = plant
        keep = np.arange(8) != np.array(dropped)[:, None]
        mixed = np.union1d(y, copied[keep])
        assert len(mixed) == len(y)+keep.sum()
        counts['planted'] = 1
        for x, z, lost in zip(source, copied, dropped):
            states = {j: test(x, z, mixed, j) for j in range(8) if lost in (-1, j)}
            flags = {}
            for rule, allowed in [('interior', range(1, 7)), ('seven', (0, 7)),
                                  ('union', range(8)), ('restricted', range(0 if lost == 0 else 1, 8))]:
                best = max((states.get(j, 0) for j in allowed), default=0)
                counts[rule+'_'+STATE[best]] += 1
                flags[rule] = best == 4
                starts = {int(j == 0) for j in allowed if states.get(j) == 4}
                assert all(abs(x[k]-z[k]-lag) <= 1 for k in starts)
                groups[rule].append({int(x[k]//60) for k in starts})
            locations[lost]['trains'] += 1
            locations[lost][STATE[max(states.values())]] += 1
            for name, flag in flags.items():
                locations[lost][name] += int(flag)
            counts['both'] += flags['interior'] and flags['seven']
            counts['added'] += flags['seven'] and not flags['interior']
    for rule in RULES:
        n = support(groups[rule])
        counts[rule+'_separated'] = n
        counts[rule+'_hit'] = int(n >= 3)
    return counts


def run(old, api, pairs):
    rows = []
    locations = {arm: {i: Counter() for i in range(-1, 8)} for arm in ARMS}
    for i, (x, y, _, _) in enumerate(pairs):
        if i in (27, 37):
            continue
        plant = api.plant(old, x, y, 364100+i, minimum=3)
        if plant is not None:
            lag, _, _, starts, z = plant
            source = x[np.array(starts)[:, None]+np.arange(8)]
            plant = lag, source, z+.0005*(source-source[:, :1])
        random = np.random.default_rng(364300+i).integers(0, 8, 4)
        for arm, lost in zip(ARMS, [[0,0,-1,-1], [7,7,-1,-1], [3,3,-1,-1], random]):
            counts = evaluate(plant, y, lost, locations[arm])
            rows.append(dict(pair=i, arm=arm, **counts))
    assert len(rows) == 4*38
    detail = [dict(arm=arm, removed="none" if i == -1 else i+1, **c)
              for arm in ARMS for i, c in locations[arm].items() if c]
    write("locations", detail, ["arm", "removed", "trains", *STATE, *RULES])
    return rows


def write(suffix, rows, fields):
    with (HERE/f'id-clocksevenpath-{suffix}.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, restval=0, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(root):
    m = runpy.run_path(str(HERE/'id_clocktransfer.py'))
    rows = run(*m['load'](root))
    keys = ['planted', 'both', 'added'] + [r+'_'+k for r in RULES for k in (*STATE, 'separated', 'hit')]
    write('pairs', rows, ['pair','arm',*keys])
    summary = []
    for arm in ARMS:
        sample = [r for r in rows if r['arm'] == arm]
        row = dict(arm=arm, attempts=len(sample))
        for k in keys:
            row[k] = sum(r.get(k, 0) for r in sample)
        for rule in RULES:
            assert sum(row[rule+'_'+k] for k in STATE) == 4*row['planted']
            hits = rule+'_hit'
            omit = [row[hits]-r[hits] for r in sample]
            row[hits+'_omit_min'], row[hits+'_omit_max'] = min(omit), max(omit)
        summary.append(row)
    write('summary', summary, list(summary[0]))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
