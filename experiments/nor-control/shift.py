"""Count nearest start discrepancies across all matching target windows."""
import csv
from pathlib import Path
import runpy
from statistics import median
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
search = runpy.run_path(str(HERE/'search.py'))
S = search['S']
UNIT = 36000000*S


def clock(tag, t):
    if tag == '248a':
        return int(t)*36000000
    u = int(t)+65868326*(S//10000)
    return u*36000000 + 398*(u-7056*S)


def evaluate(tags, a, b):
    target = np.lib.stride_tricks.sliding_window_view(tags[b], 13)
    windows = target[search['eligible'](np.diff(target))]
    gaps = np.diff(windows)
    order = np.argsort(gaps[:, 0])
    first = gaps[order, 0]
    t = tags[a]
    chunks = t[:len(t)//13*13].reshape(-1, 13)
    eligible = chunks[search['eligible'](np.diff(chunks))]
    late = eligible[:, 0]-t[0] >= t[-1]-eligible[:, 0]
    tol = S//200
    for half in (1, 2):
        queries = eligible[late == half-1]
        hits = []
        for q in queries:
            x = np.diff(q)
            i = first.searchsorted(x[0]-tol)
            j = first.searchsorted(x[0]+tol, side='right')
            candidates = order[i:j]
            matched = candidates[(np.abs(gaps[candidates]-x) <= tol).all(axis=1)]
            if len(matched):
                offsets = [clock(b, windows[k, 0])-clock(a, q[0]) for k in matched]
                hits.append([min(abs(v+d*UNIT) for v in offsets) for d in (0,-60,60)])
        with (HERE/'pairs.csv').open() as f:
            row = next(r for r in csv.DictReader(f) if (r['query'], r['target'],
                       int(r['half'])) == (a, b, half))
        assert (len(queries), len(hits)) == (int(row['eligible']), int(row['hits']))
        print(a, half, len(queries), len(hits), *(sum(h[j] <= 2*UNIT for h in hits)
                                                   for j in range(3)))
        if hits:
            ds = [h[0]/UNIT for h in hits]
            misses = [h[0]/UNIT for h in hits if h[0] > 2*UNIT]
            print(f'median {median(ds):.6f} max {max(ds):.6f} s')
            if misses:
                print(f'miss range {min(misses):.2f} to {max(misses):.2f} s')


if __name__ == '__main__':
    data = search['read'](sys.argv[1])
    print('query half eligible hits within2 minus60 plus60')
    evaluate(data, '248a', '248b')
    evaluate(data, '248b', '248a')
