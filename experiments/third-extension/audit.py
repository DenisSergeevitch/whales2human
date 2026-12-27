"""Independent recount of the primary 2173_full calibration and plant statistics."""
from collections import Counter
import csv
from decimal import Decimal, localcontext
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import U, CSV, JOINT, checked
from test_controls import feasible

CENTER = -14496740074 * 10**12


def data(path, parent):
    checked(path, CSV)
    with open(path, encoding='utf-8-sig', newline='') as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    old = json.loads(checked(Path(parent)/'joint.json', JOINT))['2173_full']['two']
    for side, marker in enumerate((2173, 2460)):
        with localcontext() as ctx:
            ctx.prec = 60
            records = []
            for row_index, row in rows.items():
                if any(row[k] != rows[marker][k] for k in ('Tag', 'Bout', 'REC')):
                    continue
                stamp = Decimal(row['TsTo'])
                for k in range(int(row['nClicks'])):
                    if k:
                        gap = Decimal(row[f'ICI{k}'] or 0)
                        assert gap.is_finite() and gap > 0
                        stamp += gap
                    ticks = stamp*(U*1000)
                    assert int(ticks) == ticks
                    records.append((int(ticks), row_index, k))
        times = [v[0] for v in sorted(records)]
        missing = sorted(set(range(311))-{p[side] for path in old for p in path})
        assert len(times) == 311 and len(missing) == 6 and 0 < missing[0] < missing[-1] < 310
        assert all(j-i > 1 for i, j in zip(missing, missing[1:]))
        yield (times[0], times[-1]), [times[i-1:i+2] for i in missing]


def counts(values, truth=()):
    """Search by A index. Check the reachable lag interval on every prefix."""
    a, b = values[:6], values[6:]
    best = [(0, 0), (0, 0)]

    def go(path, start, free, finite=True, overlap=0):
        for i in range(start, 6):
            for j in free:
                trial = path+[(i, j)]
                if not feasible(a, b, trial):
                    continue
                near = finite and abs(b[j]-a[i]-CENTER) <= 500*U
                hits = overlap+((i, j) in truth)
                # Maximize length, then minimize truth recovered.
                best[1] = max(best[1], (len(trial), -hits))
                if near:
                    best[0] = max(best[0], (len(trial), -hits))
                go(trial, i+1, free-{j}, near, hits)
    go([], 0, set(range(6)))
    return tuple((r, -m) for r, m in best)


def main(path, parent):
    (lim_a, x), (lim_b, y) = data(path, parent)
    brackets = x+y
    summary = Counter()

    def tally(key, v, truth=()):
        for width, (length, recovered) in zip(('500', 'inf'), counts(v, truth)):
            summary[key, width, 'n'] += 1
            summary[key, width, 'triples'] += length >= 3
            summary[key, width, 'recovery'] += recovered >= 2

    # All twelve runs are singletons. A permutation reflects the mark in its bracket.
    for draw in product(*[(t, lo+hi-t) for lo, t, hi in brackets]):
        tally('permute', draw)
    for r in range(4096):
        def rng(model):
            payload = f'extension-v1|2173_full|joint|{model}|{r}'
            return Random(int(sha256(payload.encode('utf8')).hexdigest(), 16))

        for model in ('translate', 'background'):
            stream = rng(model)
            draw = [stream.randint(lo, hi) for lo, _, hi in brackets]
            if model == 'translate':
                tally(model, draw)
        prefix = 'AB'[r % 2]
        tally(prefix+'0', draw)
        anchors = draw[6:] if r % 2 else draw[:6]
        lo, hi = lim_a if r % 2 else lim_b
        placements = []
        shift = -1 if r % 2 else 1
        for indices in combinations(range(6), 3):
            low, high = -20*U, 20*U
            for i in indices:
                left = shift*(lo+4*U//10-anchors[i])-CENTER
                right = shift*(hi-4*U//10-anchors[i])-CENTER
                low, high = max(low, min(left, right)), min(high, max(left, right))
            if low <= high:
                placements.append((list(indices), low, high))
        stream = rng('plant')
        order, low, high = stream.choice(placements)
        stream.shuffle(order)
        partners = stream.sample(range(6), k=3)
        lag = CENTER+stream.randint(low, high)
        truth = []
        for i, j in zip(order, partners):
            y = lag+stream.randint(-4*U//10, 4*U//10)
            draw[j if r % 2 else j+6] = anchors[i]+shift*y
            truth.append((j, i) if r % 2 else (i, j))
            if len(truth) >= 2:
                tally(prefix+str(len(truth)), draw, truth)
    for model in ('permute', 'translate', 'A0', 'A2', 'A3', 'B0', 'B2', 'B3'):
        for w in ('500', 'inf'):
            print(model, w, *(summary[model, w, k] for k in ('n', 'triples', 'recovery')))


if __name__ == '__main__':
    main(*sys.argv[1:])
