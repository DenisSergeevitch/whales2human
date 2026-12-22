import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from partner_shape import TAGS, disputed, read
from partner_shape_release import FLAGS


def position(c):
    g = c.gaps
    return np.mean([i for i, x in enumerate(g) if x == max(g)]) / (len(g) - 1)


def shape(c):
    g = c.gaps
    half = len(g) // 2
    late = sum(g[-half:]) + (g[half] / 2 if len(g) % 2 else 0)
    return [len(g) + 1, sum(g), max(g) * len(g) / sum(g), late / sum(g)]


def copy(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x-y) <= D('.002') for x, y in zip(a.gaps, b.gaps))


def opportunities(rows, bad):
    groups = defaultdict(list)
    for c in rows:
        if c.rec[:6] in TAGS:
            groups[c.rec].append(c)
    counts = Counter()
    trials = []
    for rec, calls in sorted(groups.items()):
        seq = sorted(calls, key=lambda c: (c.start, c.row))
        times = Counter(c.start for c in seq)
        flag = FLAGS.get(rec[:6], D('Infinity'))
        issued = []
        counts['marks'] += len(seq)
        for i, a in enumerate(seq):
            if a.role != 2:
                continue
            t = a.end + D('.5')
            p = seq[i-1]
            if not i or p.role != 1 or a.start - p.start > 20 or p.end >= a.start:
                counts['history'] += 1
            elif times[p.start] > 1 or times[a.start] > 1 or (
                    i+1 < len(seq) and seq[i+1].start <= t):
                counts['competition'] += 1
            elif t >= flag:
                counts['release'] += 1
            elif p.row in bad:
                counts['prior_disputed'] += 1
            elif min(len(a.gaps), len(p.gaps)) < 2 or copy(a, p):
                counts['short_or_copy'] += 1
            else:
                old = next((c for c in reversed(seq[:i-1]) if c.role == 1), None)
                if old and (old.end >= p.start or old.row in bad or len(old.gaps) < 2):
                    old = None
                recent = [c for c in seq[:i+1] if c.start >= t-30]
                x = [position(p), position(old or p), old is None, len(recent),
                     a.start-p.start, *shape(p), *shape(a)]
                issued.append((i, p, a, t, x, all(c.role in (1, 2) for c in recent)))
        for j, (i, p, a, t, x, pair) in enumerate(issued):
            b = next((c for c in seq[i+1:] if c.role == 1), None)
            if not b or b.start > t+10:
                counts['missing'] += 1
            elif times[b.start] > 1:
                counts['target_tie'] += 1
            elif b.end >= flag:
                counts['target_release'] += 1
            elif b.row in bad:
                counts['target_disputed'] += 1
            elif len(b.gaps) < 2:
                counts['target_short'] += 1
            elif copy(a, b):
                counts['target_copy'] += 1
            else:
                clear = all(sorted(c.gaps)[-1]-sorted(c.gaps)[-2] > D('.010')
                            for c in (p, a, b))
                trials.append((rec, (p.row, a.row, b.row), x, position(a),
                               position(issued[j-1][2]), position(b), clear,
                               len(p.gaps) == len(a.gaps), pair, len(issued) > 1))
    print(counts)
    return trials


def score(trials, detail):
    rec, ids, x, cue, shift, y, clear, same, pair, movable = zip(*trials)
    assert len(set(i[2] for i in ids)) == len(ids)
    day = np.array([TAGS[r[:6]] for r in rec])
    y = np.array(y)
    base = np.array(x, float)
    pred = np.zeros((len(y), 4))
    pred[:, 0] = base[:, 0]
    slopes = []
    for d in np.unique(day):
        test = day == d
        for k, matrix in enumerate((base, np.column_stack((base, cue)),
                                    np.column_stack((base, shift))), 1):
            train = matrix[~test]
            sd = train.std(0)
            z = (matrix-train.mean(0)) / np.where(sd > 1e-12, sd, 1)
            w = z[~test]
            mu = y[~test].mean()
            coef = np.linalg.solve(w.T @ w + 10*np.eye(w.shape[1]), w.T @ (y[~test]-mu))
            pred[test, k] = np.clip(mu + z[test] @ coef, 0, 1)
            if k == 2:
                slopes.append(coef[-1])
    loss = (pred-y[:, None])**2
    if detail:
        for i, key in enumerate(ids):
            print(rec[i], key, cue[i], y[i], pred[i], loss[i])
    print('slopes', slopes)
    for label, mask in [('all', day != ''), ('clear', clear), ('same', same),
                        ('pair', pair), ('movable', movable)]:
        scores = []
        for d in np.unique(day[list(mask)]):
            use = (day == d) & mask
            scores.append(loss[use].mean(0))
            if label == 'all':
                print(d, sum(use), scores[-1])
        print(label, sum(mask), len(scores), np.mean(scores, axis=0))
        if label == 'all':
            delta = np.array(scores)[:, 1] - np.array(scores)[:, 2]
            draws = np.random.default_rng(524).choice(delta, (20000, len(delta)))
            print('interval', np.quantile(draws.mean(1), [.025, .975]),
                  'omit', (sum(delta)-delta)/(len(delta)-1))
            print('REC', len(set(rec)), 'pooled', loss.mean(0))


if __name__ == '__main__':
    marks = read(Path(sys.argv[1]))
    print('marks', len(marks), 'disputed', len(disputed(marks)))
    score(opportunities(marks, disputed(marks)), True)
    score(opportunities(marks, set()), False)
    print('Post hoc refit without the largest date')
    reduced = [c for c in marks if not c.rec.startswith('sw061')]
    score(opportunities(reduced, disputed(reduced)), False)
