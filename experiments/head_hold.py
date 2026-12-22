"""Conditional timing of annotated switches. See head-hold-plan.md."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import masked
from recipient_turn import PRIMARY, sensors

T = masked.T
SCALE = np.array([30, 5, 20, 15, 2, .5, .2, 3, 3, 5])


def classify(pitch, i):
    first = pitch[i-20:i-10].mean()
    last = pitch[i-10:i].mean()
    if first < 10:
        return 'low'
    if last >= 10:
        return 'hold'
    return 'return' if abs(last) <= 5 else 'other'


def check(seq, pitch, limit, lag):
    """Second pass over all ordered caller/entrant combinations."""
    found, before = {}, Counter()
    for c in seq:
        end = c.us[-1]
        i = (end - 1) // 100000 + 1 - lag
        if not (c.good and c.role == 1 and 100 < i <= limit):
            continue
        if min(x.start for x in seq) > c.start - 10*T:
            continue
        if any(x != c and x.start <= end and max(x.us) >= c.start for x in seq):
            continue
        a, b = [sum(map(float, pitch[k-10:k])) / 10 for k in (i-10, i)]
        if a < 10 or (b < 10 and abs(b) > 5):
            continue
        before['hold' if b >= 10 else 'return'] += 1
        for y in seq:
            if y.good and y.role > 1 and 100000 <= y.start-end <= 5*T:
                if sum(end < x.start <= y.start for x in seq) == 1:
                    found[c.key] = ('hold' if b >= 10 else 'return', (y.start-end)/T)
    return found, before


def select(seq, depth, pitch, lag, counts, support):
    rows, prior_states = {}, Counter()
    for j, c in enumerate(seq):
        end = c.us[-1]
        i = (end + 99999) // 100000 - lag
        if c.role != 1:
            counts['nonwearer'] += 1
        elif not c.good:
            counts['invalid'] += 1
        elif i <= 100 or i > len(depth) or c.start-seq[0].start < 10*T:
            counts['history'] += 1
        elif (any(max(x.us) >= c.start for x in seq[:j])
              or (j+1 < len(seq) and seq[j+1].start <= end)):
            counts['overlap'] += 1
        else:
            state = classify(pitch, i)
            if state in ('low', 'other'):
                counts[state] += 1
                continue
            prior_states[state] += 1
            support['before', state] += 1
            if j+1 == len(seq):
                counts['end'] += 1
                continue
            y = seq[j+1]
            wait = (y.start-end)/T
            if not y.good or (j+2 < len(seq) and seq[j+2].start == y.start):
                counts['ambiguous'] += 1
            elif y.role == 1:
                counts['repeat'] += 1
            elif not .1 <= wait <= 5:
                counts['time'] += 1
            else:
                counts[state] += 1
                support['after', state] += 1
                prior = [x for x in seq[:j] if c.start-x.start <= 10*T]
                others = [x for x in prior if x.role > 1]
                features = np.array([
                    depth[i-1], depth[i-1]-depth[i-101],
                    pitch[i-20:i-10].mean(), pitch[i-100:i-20].std(),
                    len(c.us), (end-c.start)/T, (end-c.us[-2])/T,
                    sum(x.role == 1 for x in prior), len(others),
                    (c.start-others[-1].start)/T if others else 10])
                rows[c.key] = state, wait, features
    found, before = check(seq, pitch, len(depth), lag)
    assert prior_states == before and found == {k: v[:2] for k, v in rows.items()}
    return rows


def match(rows, diagnostics):
    edges = []
    shifted = dict(zip(rows, np.roll([r[1] for r in rows.values()], 1)))
    for a, b in combinations(rows, 2):
        if rows[a][0] == rows[b][0]:
            continue
        diagnostics['opposite'] += 1
        d = abs(rows[a][2]-rows[b][2])/SCALE
        if max(d) <= 1:
            edges.append((sum(d), a, b))
        else:
            diagnostics[tuple(np.flatnonzero(d > 1).tolist())] += 1
    used = set()
    for _, a, b in sorted(edges):
        if a in used or b in used:
            continue
        used.update((a, b))
        h, r = (a, b) if rows[a][0] == 'hold' else (b, a)
        print(h, r, rows[h][1], rows[r][1])
        yield rows[r][1]-rows[h][1], shifted[r]-shifted[h]


def run(root, recordings, lag):
    counts, diagnostics = Counter(), Counter()
    daily = []
    print('lag samples', lag)
    for tag, date in PRIMARY.items():
        p, pitch, _ = sensors(root, tag, date)
        pitch = np.degrees(pitch)
        dz = np.diff(p[::100])
        tilt = pitch[:len(dz)*100].reshape(-1, 100).mean(axis=1)
        up, down = tilt[dz <= -5], tilt[dz >= 5]
        ok = len(up) and len(down) and np.median(up) > 0 > np.median(down)
        print(tag, 'up/down', len(up), round(np.median(up), 2),
              len(down), round(np.median(down), 2), 'calibration', bool(ok))
        # Post-score coverage audit. Count grid positions, not independent events.
        means = np.convolve(pitch, np.ones(10) / 10, 'valid')
        is_return = (means[:-10] >= 10) & (abs(means[10:]) <= 5)
        print('sensor grid returns', np.count_nonzero(is_return), len(is_return))
        support, pairs = Counter(), []
        for (_, rec), seq in recordings.items():
            if rec[2:6] != tag:
                continue
            for c in seq:
                t = (c.us[-1]-1)//100000 - lag
                if c.role == 1 and 19 <= t < len(pitch) and is_return[t-19]:
                    print('raw return', c.key, 'valid', c.good)
            rows = select(seq, p, pitch, lag, counts, support)
            support['rec'] += 1
            support['mixed'] += int(len({v[0] for v in rows.values()}) == 2)
            if ok:
                pairs.extend(match(rows, diagnostics))
        print(tag, support, 'pairs', len(pairs))
        if pairs:
            daily.append(np.mean(pairs, axis=0))
            print('gain, rotated', daily[-1])
    assert counts.total() == sum(map(len, recordings.values()))
    print(counts, diagnostics)
    if daily:
        print('mean', np.mean(daily, axis=0))
        if len(daily) > 1:
            print('deletions', [np.delete(daily, j, axis=0).mean(axis=0)[0]
                                for j in range(len(daily))])


if __name__ == '__main__':
    root = Path(sys.argv[1])
    recordings = masked.data(root, False)
    print(len(recordings), 'REC', sum(len(c.us) for seq in recordings.values()
                                      for c in seq), 'click marks')
    for lag in (0, 2):
        run(root, recordings, lag)
