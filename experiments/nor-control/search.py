"""Count matching trains without sharing times or fitting a clock."""
import csv
import hashlib
from decimal import Decimal
import sys
from collections import defaultdict

import numpy as np
from scipy.spatial import cKDTree


S = 10**13


def read(path):
    tags = defaultdict(list)
    digest = hashlib.sha256()
    with open(path, 'rb') as f:
        for line in f:
            digest.update(line)
            if b'"sw19_' in line:
                _, time, tag, _ = line.split()
                stamp = Decimal(time.decode()) * S
                assert stamp == int(stamp)
                tags[tag[6:-1].decode()].append(int(stamp))
    assert digest.hexdigest() == '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
    assert len(tags) == 19
    return {k: np.sort(tags[k]) for k in sorted(tags)}


def eligible(d):
    return (d.min(axis=1) >= 3*S//10) & (d.max(axis=1) <= 2*S)


def groups(t):
    x = t[:len(t)//13*13].reshape(-1, 13)
    d = np.diff(x)
    keep = eligible(d)
    late = x[:, 0]-t[0] >= t[-1]-x[:, 0]
    return d[keep & ~late], d[keep & late]


def run(tags, tol):
    # Integer gap coordinates fit exactly in the tree. Compare sums for pace.
    assert 24*S < 2**53
    tol = round(tol*S)
    queries = {(k, h): d for k, t in tags.items()
               for h, d in enumerate(groups(t), 1)}
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow('query target half eligible windows hits reverse pace'.split())
    for name, t in tags.items():
        w = np.lib.stride_tricks.sliding_window_view(np.diff(t), 12)
        w = w[eligible(w)]
        tree = cKDTree(w)
        pace = np.sort(w.sum(axis=1))

        def count(x):
            dist = tree.query(x, p=np.inf, distance_upper_bound=tol+1)[0]
            return np.count_nonzero(dist <= tol)

        for (k, h), x in queries.items():
            if k == name:
                continue
            span = x.sum(axis=1)
            any_pace = pace.searchsorted(span-12*tol) < pace.searchsorted(span+12*tol, side='right')
            out.writerow([k, name, h, len(x), len(w), count(x), count(x[:, ::-1]),
                          any_pace.sum()])


if __name__ == '__main__':
    run(read(sys.argv[1]), float(sys.argv[2]))
