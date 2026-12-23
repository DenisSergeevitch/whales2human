"""Rebuild T-1612 support in either receiver direction from the T-1600 caches."""
from collections import Counter
import csv
from pathlib import Path
import sys
import numpy as np


def blocks(root, name, offset):
    with np.load(root/'twoarrays'/(Path(name).stem+'.npz'), allow_pickle=False) as data:
        t, labels = data['times']-offset, data['labels']
    for start in range(0, 180, 20):
        local = t-start
        visible = (local >= 0) & (local < 20)
        yield local[visible], labels[visible]


def trials(src, root):
    sys.path.insert(0, str(src.resolve()))
    from id_twoarrays import best_match
    seen = set()
    with (src/'id-twoarrays.csv').open() as f:
        for row in csv.DictReader(f):
            stamp = row['first'].split('.')[1]
            directions = ('forward', 'reverse') if stamp[:8] in seen else ('screen',)
            seen.add(stamp[:8])
            assert float(row['seconds'])+51 >= 180
            for direction in directions:
                anchor = (row['first'], 0)
                receiver = (row['second'], int(row['offset'])-51)
                if direction == 'reverse':
                    anchor, receiver = receiver, anchor
                name, offset = receiver
                pairs = set()
                for j, ((x, a), (y, b)) in enumerate(zip(blocks(root, *anchor), blocks(root, *receiver))):
                    early = {int(k): y[(b == k) & (y < 10)] for k in np.unique(b[y < 10])}
                    links = {}
                    for k in np.unique(a):
                        train = x[(a == k) & (x >= 2) & (x < 7)]
                        if len(train) >= 5:
                            match = best_match(train, early)
                            if match is not None:
                                links[int(k)] = (int(match[-1]), train)
                    freq = Counter(k for k, _ in links.values())
                    late = (y >= 9.01) & (y < 19)
                    candidates = {k for k, n in Counter(b[late]).items() if n >= 3}
                    if len(candidates) < 2:
                        continue
                    for ka, (kb, train) in links.items():
                        test = x[(a == ka) & (x >= 11.02) & (x < 16)]
                        if len(test) < 5 or kb not in candidates or freq[kb] > 1:
                            continue
                        target = y[late & (b == kb)]
                        others = y[late & (b != kb)]
                        first = (ka, kb) not in pairs
                        pairs.add((ka, kb))
                        yield direction, stamp, j, ka, kb, [train, test], target, others, offset, name, first
