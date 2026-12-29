"""Find candidate rows from observed times only, using two different clock gates."""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal as D
from itertools import accumulate, combinations
from pathlib import Path
import runpy
import sys

near = runpy.run_path(str(Path(__file__).with_name('near.py')))
window = D('.100')


def stamp(time, side, day):
    if side:
        return time
    anchor, base, ppm = map(D, near['clock'][day])
    return time-(base+ppm*(time-anchor)/1000000)


def index(pool, side, day, shared):
    entries = []
    for key, times in pool.items():
        for marks in combinations(times, 4):
            t = stamp(marks[0] if shared else times[0], side, day)
            entries.append((t, key, marks))
    entries.sort()
    return [t for t, _, _ in entries], entries


def retrieve(query, side, day, lookup):
    t = stamp(query[0], side, day)
    times, entries = lookup
    hits = set()
    for _, key, marks in entries[bisect_left(times, t-window):bisect_right(times, t+window)]:
        shifts = [a-b for a, b in zip(query, marks)]
        if max(shifts)-min(shifts) <= D('.001'):
            hits.add(key)
    return hits


def main(path):
    rows, refs = near['catalog'](path)
    ticks = {i: tuple(accumulate(r.gaps, initial=near['elapsed'](r))) for i, r in rows.items()}
    passed = True
    print('day side gate lost n correct other abstain absent_other')
    for day in near['clock']:
        for side in (0, 1):
            pairs = [(e[side], e[1-side]) for e in sorted(refs) if rows[e[0]].tag[:-1] == day]
            pool = {i: ticks[i] for i, r in rows.items() if r.tag == day+'ba'[side]}
            correct = []
            for shared in (False, True):
                lookup = index(pool, 1-side, day, shared)
                full = set(q for q, _ in pairs)
                wins = []
                for k in range(5):
                    stats = Counter()
                    for q, partner in pairs:
                        observed = ticks[q][:k]+ticks[q][k+1:]
                        hits = retrieve(observed, side, day, lookup)
                        if hits == {partner}:
                            stats['correct'] += 1
                        else:
                            full.discard(q)
                            stats['wrong' if len(hits) == 1 else 'skip'] += 1
                        stats['absent'] += len(hits-{partner}) == 1
                    wins.append(stats['correct'])
                    print(day, 'AB'[side], 'shared' if shared else 'start', k+1,
                          len(pairs), *(stats[j] for j in ('correct','wrong','skip','absent')))
                    if shared:
                        passed &= stats['wrong'] == stats['absent'] == 0
                print('correct every position', len(full))
                correct.append(wins)
            old, new = correct
            passed &= 2*(new[0]-old[0]) >= len(pairs)
            passed &= all(a <= b for a, b in zip(old[1:], new[1:]))
    print('pass', passed)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
