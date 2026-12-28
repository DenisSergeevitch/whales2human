"""Half-cycle gap rotation on five selected S429C lists."""
import csv
from decimal import Decimal
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

PIN = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
TAGS = ('248a', '248b', '241a', '241b', '243a')


def load(path):
    lists = {f'"sw19_{tag}"'.encode(): [] for tag in TAGS}
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != PIN:
            raise ValueError('clall.txt digest')
        f.seek(0)
        for line in f:
            if b'"sw19_2' in line:
                _, time, tag, _ = line.split()
                if tag in lists:
                    lists[tag].append(Decimal(time.decode()))
    digits = max(3, max(-x.as_tuple().exponent for times in lists.values() for x in times))
    unit = 10 ** digits
    return {tag: np.array(sorted(int(t*unit) for t in times), dtype=np.int64)
            for tag, times in zip(TAGS, lists.values())}, unit


def compare(times, unit):
    tol = unit // 200
    queries = {}
    targets = {}
    for tag, t in times.items():
        gaps = np.lib.stride_tricks.sliding_window_view(np.diff(t), 12)
        valid = ((gaps >= 3*unit//10) & (gaps <= 2*unit)).all(axis=1)
        assert 2*unit < 2**53
        starts = np.arange(0, len(gaps), 13)
        starts = starts[valid[starts]]
        late = 2*t[starts] >= t[0]+t[-1]
        queries[tag] = gaps[starts], late
        targets[tag] = cKDTree(gaps[valid])
    for src, (x, late) in queries.items():
        for dst, tree in targets.items():
            if src == dst:
                continue
            raw, rotated = [tree.query_ball_point(u, tol, p=np.inf, return_length=True)>0
                            for u in (x, np.roll(x, 6, axis=1))]
            for half, mask in [('early', ~late), ('late', late)]:
                a, b = map(int, (raw[mask].sum(), rotated[mask].sum()))
                yield dict(source=src, target=dst, half=half, eligible=int(mask.sum()),
                           windows=tree.n, raw=a, rotated=b, both=int((raw & rotated & mask).sum()),
                           passes=int(a >= 10*max(b, 1)))


if __name__ == '__main__':
    rows = list(compare(*load(Path(sys.argv[1]))))
    assert len(rows) == 40
    with Path(__file__).with_suffix('.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
