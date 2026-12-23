"""Brackets for correct singletons with zero erroneous singleton suggestions."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path

here = Path(__file__).resolve().parent


def read(suffix):
    with (here / f'id-sourcefrontier-{suffix}.csv').open() as f:
        return list(csv.DictReader(f))


def bounds(groups, error):
    # Half-open intervals include equality on admission only. An absent
    # rival means the right endpoint is infinite. Score tied events once.
    events = defaultdict(lambda: [0]*4)
    for group in groups:
        for i, (distance, correct) in enumerate(group):
            other = min((d for j, (d, _) in enumerate(group) if j != i), default=None)
            for forced in (0, 1):
                sign = 1 if forced else -1
                start = max(0, distance + sign*error)
                stop = other - sign*error if other is not None else None
                if stop is not None and stop <= start:
                    continue
                column = 2*forced + correct
                events[start][column] += 1
                if stop is not None:
                    events[stop][column] -= 1
    counts = [0]*4
    low = high = 0
    for radius in sorted(events):
        counts = [a+b for a,b in zip(counts, events[radius])]
        possible_bad, possible_good, forced_bad, forced_good = counts
        if not forced_bad:
            high = max(high, possible_good)
        if not possible_bad:
            low = max(low, forced_good)
    return low, high


def main():
    distances = read('distances')
    rows = []
    for r in read('summary'):
        if r['batch'] not in ('original','repeat'):
            continue
        groups = defaultdict(list)
        for z in distances:
            if (z['mode'] == r['mode'] and z['batch'] == r['batch']
                    and z['day'] != r['drop_day'] and int(z['valid']) >= int(r['cutoff'])):
                groups[z['tag']].append((F(z['distance']), int(z['correct'])))
        exact = int(r['wrong_max'])
        for error in (F(0), F(1,100000), F(1,120)):
            low, high = bounds(groups.values(), error)
            assert low <= exact <= high
            if not error:
                assert low == high == exact
            row = {k:r[k] for k in ('cutoff','mode','batch','drop_day','known')}
            rows.append(dict(**row,error_ms=str(error),low=low,exact=exact,high=high))
            if not r['drop_day']:
                print(*row.values(), error, low, exact, high)

    with (here/'id-sourceprecision-bounds.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
