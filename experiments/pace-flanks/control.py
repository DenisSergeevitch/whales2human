"""Same file and same inventory row, a descriptive check after the primary result."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import mean
from collections import defaultdict
import csv
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimate import panel


def group(rows):
    return np.asarray([sum(r[j] for r in rows) for j in (0,1,2)])


def controls(folder):
    cells, meta, _ = panel(folder)
    with (folder/'starts.csv').open(newline='') as f:
        starts = [(int(i), int(line), np.array([x, y, n], float), np.array([u, v, m], float))
                  for i, line, x, y, n, u, v, m in csv.reader(f)]
    if len({r[1] for r in starts}) != len(starts):
        raise ValueError('Duplicate start')
    by_rec = np.zeros((len(meta), 2, 3))
    by_enc = defaultdict(list)
    for i, _, true, moved in starts:
        by_rec[i] += (true, moved)
        by_enc[meta[i][0]].append(moved)
    for k, totals in enumerate((cells[:,0], cells[:,1:].sum(axis=1))):
        np.testing.assert_allclose(by_rec[:,k,:2], totals[:,2:,0], atol=1e-9, rtol=0)
        np.testing.assert_array_equal(by_rec[:,k,2], totals[:,2,1])
    for i, line, true, moved in starts:
        if true[2]:
            e = meta[i][0]
            yield e, line, [true, group(by_enc[e]), by_rec[i,1], moved]


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('work', type=Path)
    p.add_argument('--export', type=Path, help='optional output CSV path')
    args = p.parse_args()
    rows = list(controls(args.work))
    kept = [r for r in rows if min(cell[2] for cell in r[2]) > 0]
    print('actual, supported by all references', len(rows), len(kept))
    print('unsupported row lines', [b for _, b, counts in rows if not all(c[2] for c in counts)])
    if not kept:
        raise ValueError('No common starts')
    labels = ['actual','encounter','recording','start']
    if args.export:
        with args.export.open('w', newline='') as f:
            out = csv.writer(f, lineterminator='\n')
            out.writerow(['encounter','row_line']+[k+'_'+c for k in labels for c in ('X','Y','n')])
            for e, line, counts in rows:
                out.writerow([e, line]+[v for a,b,n in counts for v in (
                    f'{a/n:.12f}' if n else '', f'{b/n:.12f}' if n else '', int(n))])
    for j, name in enumerate(labels[1:],1):
        n = [int(stats[j][2]) for _,_,stats in kept]
        print(name, 'controls per start', min(n), max(n))
        for part, k in [('X',0),('Y',1),('outer',None)]:
            def value(row):
                return (sum(row[:2]) if k is None else row[k])/row[2]
            actual = [value(a[0]) for _,_,a in kept]
            ref = [value(a[j]) for _,_,a in kept]
            by_enc = defaultdict(list)
            for (e,_,_), r in zip(kept,ref):
                by_enc[e].append(r)
            omitted = [mean(x-y for (e,_,_), x, y in zip(kept, actual, ref) if e!=drop)
                       for drop in by_enc]
            print(part,'actual / shifted / difference / deletion range',
                  *(f'{x:+.6f}' for x in (mean(actual), mean(ref), mean(actual)-mean(ref),
                                         min(omitted), max(omitted))))
            if part=='outer':
                print('negative control means', sum(mean(a)<0 for a in by_enc.values()),
                      'of',len(by_enc))


if __name__=='__main__':
    main()
