"""Export inferred file-local marks or recount support using only the two CSVs."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent


def export(pairs, root):
    import numpy as np
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['file', 'seconds', 'track'])
    for row in pairs:
        for key, folder in [('first', 'twoarrays-asymmetric'), ('second', 'twoarrays-reverse')]:
            name = row[key]
            with np.load(root/folder/(Path(name).stem+'.npz'), allow_pickle=False) as data:
                if not len(data['times']):
                    out.writerow([name, '', ''])
                for t, k in zip(data['times'], data['labels'], strict=True):
                    out.writerow([name, repr(float(t)), int(k)])


def recount(pairs):
    marks = defaultdict(list)
    empty = set()
    with (HERE/'id-asymmetric-marks.csv').open() as f:
        for row in csv.DictReader(f):
            name = row['file']
            if not row['seconds']:
                assert not row['track'] and name not in empty
                empty.add(name)
            else:
                marks[name].append((float(row['seconds']), int(row['track'])))
    assert not empty.intersection(marks)
    assert empty.union(marks) == {row[k] for row in pairs for k in ('first', 'second')}
    print('instrument date files empty_files marks no_seed singleton competing represented outside')
    for key in ('first', 'second'):
        counts = defaultdict(Counter)
        for row in pairs:
            name = row[key]
            day = row['first'].split('.')[1][:8]
            offset = int(row['offset'])-51 if key == 'second' else 0
            c = counts[day]
            c.update(files=1, empty_files=int(name in empty), marks=len(marks[name]))
            for start in range(offset, offset+180, 20):
                freq = Counter(k for t, k in marks[name] if 2 <= t-start < 7)
                seeds = {k for k in freq if freq[k] >= 5}
                c[('no_seed', 'singleton', 'competing')[min(len(seeds), 2)]] += 1
                if seeds:
                    for t, k in marks[name]:
                        if 12.02 <= t-start < 16:
                            c['represented' if k in seeds else 'outside'] += 1
        counts['all'] = sum(counts.values(), Counter())
        for day in sorted(counts):
            print(key, day, *(counts[day][v] for v in
                  'files empty_files marks no_seed singleton competing represented outside'.split()))


if __name__ == '__main__':
    with (HERE/'id-asymmetric.csv').open() as f:
        pairs = list(csv.DictReader(f))
    assert len(pairs) == 30
    if len(sys.argv) == 2:
        export(pairs, Path(sys.argv[1]))
    else:
        recount(pairs)
