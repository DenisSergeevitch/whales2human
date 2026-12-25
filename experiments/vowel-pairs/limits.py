"""Study 3. Count distinct calls, excluding overlap before maximum matching."""
import csv
from collections import Counter
from itertools import product

from minimal_vowels import TAGS, match

BASE = (10, 20, 5, 15, 10)
GRID = ((0, 5, 10, 15, 20, 30), (5, 10, 20, 40, 60), (1, 2, 5, 10),
        (5, 10, 15, 30), (10, 30, 60))
LEVELS = ('all', 'isolated', 'follow', 'discordant')


def eligible(a, b):
    if not (a.isolated and b.isolated):
        return 0
    known = ('wearer', 'other')
    if a.target not in known or b.target not in known or a.history != b.history:
        return 1
    return 2 + int(a.target != b.target)


def sweep(cues, edges, path):
    options = []
    for e in edges:
        if e['labels'] != 'ai' or e['gap'] > 30 or e['dur'] > 60:
            continue
        i, j = e['left'], e['right']
        options.append((i, j, e, eligible(cues[i], cues[j])))

    def filter_edges(limits):
        g, d, z, p, t = limits
        return {(i, j): level for i, j, e, level in options
                if e['gap'] <= g and e['dur'] <= d and e['depth'] <= z
                and e['pitch'] <= p and e['dt'] >= t}

    original = set(match(filter_edges(BASE)))
    assert original == {(1683, 1717), (1691, 1721)}
    results = {}
    for limits in product(*GRID):
        allowed = filter_edges(limits)
        stats = dict(zip(('gap_ms', 'duration_ms', 'depth_m', 'pitch_deg', 'minimum_s'), limits))
        stats['edges'] = len(allowed)
        stats['original_eligible'] = len(original.intersection(allowed))
        for k, level in enumerate(LEVELS):
            # Each maximum can choose a different assignment. match checks a
            # second solution using linear assignment, including zero fillers.
            chosen = match([(i, j) for (i, j), n in allowed.items() if n >= k])
            counts = Counter(cues[i].tag for i, j in chosen)
            stats[level] = len(chosen)
            stats[level+'_dates'] = len(counts)
            stats[level+'_recurrent'] = int(sum(n >= 2 for n in counts.values()) >= 3)
            stats[level+'_omit_largest'] = len(chosen)-max(counts.values(), default=0)
            for tag in TAGS:
                stats[level+'_'+tag] = counts[tag]
            if not k:
                stats['original_selected'] = len(original.intersection(chosen))
        results[limits] = stats
    assert len(results) == 1440
    for dims, stats in results.items():
        for k, values in enumerate(GRID):
            j = values.index(dims[k]) + (1 if k < 4 else -1)
            if 0 <= j < len(values):
                wider = results[dims[:k]+(values[j],)+dims[k+1:]]
                for level in LEVELS:
                    assert wider[level] >= stats[level]
        if sum(a != b for a, b in zip(dims, BASE)) <= 1 or (
                dims[1] == 2*dims[0] and dims[2:] == BASE[2:]):
            print(dims, [stats[k] for k in LEVELS], 'selected', stats['original_selected'])
    for level in LEVELS:
        best = max(results.values(), key=lambda r: r[level])
        print(level, 'max', best[level], [best[level+'_'+t] for t in TAGS],
              'any', sum(r[level] > 0 for r in results.values()),
              'recurrent', sum(r[level+'_recurrent'] for r in results.values()))
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(results[BASE]))
        writer.writeheader()
        writer.writerows(results.values())
