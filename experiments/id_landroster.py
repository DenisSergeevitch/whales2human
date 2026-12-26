"""Form both BLE rosters separately. Keep the candidate JSON outside git."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import csv
import json
import runpy
import sys


def build(m, *, late=False):
    counts = defaultdict(Counter)
    rows = []
    seen = set()
    for t, a, ax, b, by in sorted(m['windows']()):
        day = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
        if (day >= '2019-11-05') != late:
            continue
        c = counts[day]
        c['minutes'] += 1
        left = m['groups'](*m['early'](m['A'], a, ax))
        right = m['groups'](*m['early'](m['B'], b, by))
        edges = [(i, j) for i, (_, x) in enumerate(left)
                 for j, (_, y) in enumerate(right) if m['link'](x, y) is not None]
        da = Counter(i for i, j in edges)
        db = Counter(j for i, j in edges)
        unique = [(i, j) for i, j in edges if da[i] == db[j] == 1]
        for side, groups, degree in [('a', left, da), ('b', right, db)]:
            c[side] += len(groups)
            c[side + '_unlinked'] += len(groups) - len(degree)
            c[side + '_ambiguous'] += len(degree) - len(unique)
        c['links'] += len(unique)
        for i, j in unique:
            rows.append(dict(day=day, a=a, b=b, t=t, i=i, x=left[i][0].tolist(),
                             ys=[v.tolist() for v, _ in right], j=j))
            if len(right) < 2:
                continue
            c['eligible'] += 1
            if (a, b) in seen:
                continue
            seen.add((a, b))
            c['tests'] += 1
            c['alternatives'] += len(right) - 1
            c['alt_unlinked'] += len(right) - len(db)
            c['alt_ambiguous'] += len(db) - len(unique)
    return rows, counts


def write_counts(counts, path):
    fields = ('minutes a a_unlinked a_ambiguous b b_unlinked b_ambiguous links '
              'eligible tests alternatives alt_unlinked alt_ambiguous').split()
    with path.open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['utc', *fields])
        for day, c in sorted(counts.items()) + [('all', sum(counts.values(), Counter()))]:
            out.writerow([day, *(c[k] for k in fields)])


if __name__ == '__main__':
    driver = runpy.run_path(str(Path(__file__).with_name('id_bandnull_approach.py')))
    rows, counts = build(driver)
    (Path(sys.argv[1]) / 'roster.json').write_text(json.dumps(rows, allow_nan=False))
    write_counts(counts, Path(__file__).with_name('id-landroster.csv'))
