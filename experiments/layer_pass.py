"""A two-minute layer crossing forecast on Norwegian paired tags."""
from collections import Counter, namedtuple
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata

FILES = (
    ('S148M/Manuscript_mtab_etab.Rd',
     '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb',
     [('sw05_199a', 'sw05_199b'), ('sw17_182a', 'sw17_182b'), ('sw17_186a', 'sw17_186b')]),
    ('S160W/Supplementary_data.Rdata',
     'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8',
     [('sw19_241a', 'sw19_241b'), ('sw19_244a', 'sw19_245a'),
      ('sw19_255b', 'sw19_255c'), ('sw19_259a', 'sw19_259b')]))
CUTOFF = {'182': '2017-07-01T22:18', '186': '2017-07-06T04:12'}
Track = namedtuple('Track', 'ticks rows depth marks')
Case = namedtuple('Case', 'pair b time b_row a_row x y projected')


def records(root):
    for later, (path, pin, pairs) in enumerate(FILES):
        file = root / path
        if sha256(file.read_bytes()).hexdigest() != pin:
            raise ValueError('Check input for ' + path)
        data = rdata.read_rda(file)
        m = data['mtab']
        if later:
            tag, time, buzz = 'ind', 'datetime', 'BUZZ_pres'
            m['usable'] = data['fitBool_baseline']
        else:
            tag, time, buzz = 'Tag_ID', 'Start_UTC', 'nBUZZ'
            m['usable'] = m.Session == 'Baseline'
        for names in pairs:
            group = names[0][-4:-1]
            tracks = {}
            for name in names:
                table = m[m[tag] == name].sort_values(time)
                t, z, x = table[[time, 'depth_first', buzz]].to_numpy(float, na_value=np.nan).T
                ticks = np.rint(10 * t).astype(int)
                if not len(t) or np.any(np.diff(ticks) != 600) or max(abs(ticks - 10*t)) > 1e-4:
                    raise ValueError(name)
                ok = table.usable.to_numpy(bool, na_value=False)
                if group in CUTOFF:
                    stop = datetime.fromisoformat(CUTOFF[group]).replace(tzinfo=timezone.utc)
                    ok &= t + 60 <= stop.timestamp()
                depth = np.where(ok, z, np.nan)
                marks = np.where(ok & np.isfinite(x), x > 0, np.nan)
                tracks[name[-4:]] = Track(ticks, table.index.to_numpy(int), depth, marks)
            yield later, group, tracks


def directed(pair, who, b, a, reasons):
    # A's last completed cue minute must end at least 60 seconds before t.
    align = np.searchsorted(a.ticks, b.ticks - 600, side='right') - 1
    for i, j in enumerate(align):
        reasons['rows'] += 1
        if i < 3 or j < 3 or b.ticks[i] - a.ticks[j] >= 1200:
            reasons['clock or edge'] += 1
            continue
        dz = np.r_[b.depth[i-3:i+1], a.depth[j-3:j+1]]
        flags = np.r_[b.marks[i-3:i], a.marks[j-3:j]]
        if not np.isfinite(dz).all() or not np.isfinite(flags).all():
            reasons['masked or incomplete history'] += 1
            continue
        offset = a.depth[j] - b.depth[i]
        distance = abs(offset)
        sign = np.sign(offset)
        if min(b.depth[i], a.depth[j]) < 30 or not 10 <= distance <= 150:
            reasons['depth or distance'] += 1
            continue
        vb = sign * np.diff(b.depth[i-2:i+1])
        va = sign * np.diff(a.depth[j-2:j+1])
        if vb[-1] < 10:
            reasons['not approaching'] += 1
            continue
        if i + 2 >= len(b.ticks) or not np.isfinite(b.depth[i+1:i+3]).all():
            reasons['no follow-up'] += 1
            continue
        age = (b.ticks[i] - a.ticks[j]) / 10
        margin = 2 * vb[-1] - distance
        x = [b.depth[i], sign, distance, age, *vb, *va, abs(margin), *flags]
        y = sign * (b.depth[i+2] - a.depth[j]) >= 10
        yield Case(pair, who, b.ticks[i], b.rows[i], a.rows[j-1], x, int(y), int(margin >= 10))


def weights(rows):
    per_tag = Counter(r.b for r in rows)
    groups = {(r.pair, r.b) for r in rows}
    per_group = Counter(pair for pair, _ in groups)
    return np.array([1 / (len(per_group) * per_group[r.pair] * per_tag[r.b]) for r in rows])


def fit(train, test):
    w = weights(train)
    x = np.array([r.x for r in train])
    u = np.array([r.x for r in test])
    y = np.array([r.y for r in train])
    mu = w @ x
    sd = np.sqrt(w @ np.square(x - mu))
    keep = np.ptp(x, axis=0) > 0
    if not keep[-1]:
        raise ValueError('Cue constant')
    a = (x[:, keep] - mu[keep]) / sd[keep]
    b = (u[:, keep] - mu[keep]) / sd[keep]
    freq = w @ y

    def solve(v, future):
        beta = np.linalg.solve(v.T @ (w[:, None] * v) + .01 * np.eye(v.shape[1]),
                               v.T @ (w * (y - freq)))
        return freq + future @ beta, beta[-1]

    base, _ = solve(a[:, :-1], b[:, :-1])
    full, slope = solve(a, b)
    print('prevalence', freq, 'standardized slope', slope)
    pred = np.column_stack([np.full(len(u), freq), [r.projected for r in test], base, full])
    return pred, slope, slope / sd[-1]


def report(rows, losses, key):
    w = weights(rows)
    scores = w @ losses
    gain = scores[2] - scores[3]
    print(key, len(rows), 'tags', len({r.b for r in rows}),
          'positive/total by flag', [(sum(r.y for r in rows if r.x[-1] == flag),
                                     int(sum(r.x[-1] == flag for r in rows))) for flag in (0, 1)],
          'prevalence projection base update', *scores, 'gain', gain)
    return scores, gain


def evaluate(test, raw, slope, unit_slope, train_count):
    y = np.array([r.y for r in test])
    pred = np.clip(raw, 0, 1)
    losses = np.square(y[:, None] - pred)
    pairs = np.array([r.pair for r in test])
    support = 0
    gains = {}
    for pair in sorted(set(pairs)):
        rows = [r for r in test if r.pair == pair]
        support += len({r.x[-1] for r in rows}) == len({r.y for r in rows}) == 2
        gains[pair] = report(rows, losses[pairs == pair], pair)[1]
    avg, gain = report(test, losses, 'all')
    print('delete one', {str(p): float((sum(gains.values()) - g) / (len(gains) - 1))
                         for p, g in gains.items()})
    w = weights(test)
    contribution = w * (losses[:, 2] - losses[:, 3])
    print('wins/tied/worse', sum(contribution > 0), sum(contribution == 0), sum(contribution < 0))
    for i in (range(len(test)) if '--cases' in sys.argv
              else [np.argmin(contribution), np.argmax(contribution)]):
        r = test[i]
        print('case', r.pair, r.b, r.b_row, r.a_row, int(r.x[-1]), r.y, *pred[i], contribution[i])

    kept, last = [], {}
    for i, r in enumerate(test):
        if r.b not in last or r.time - last[r.b] >= 1200:
            kept.append(i)
            last[r.b] = r.time
    report([test[i] for i in kept], losses[kept], 'nonoverlap')
    rng = np.random.default_rng(624)
    null = np.zeros(9999)
    for pair, b in sorted({(r.pair, r.b) for r in test}):
        idx = [i for i, r in enumerate(test) if r.pair == pair and r.b == b]
        flags = np.array([test[i].x[-1] for i in idx])
        offsets = rng.integers(0, len(idx), size=len(null))
        shifts = np.array([np.roll(flags, j) - flags for j in range(len(idx))])
        shifted = np.clip(raw[idx, 3] + unit_slope * shifts, 0, 1)
        null += ((losses[idx, 2] - (shifted - y[idx])**2) @ w[idx])[offsets]
    tail = (1 + sum(null >= gain - 1e-12)) / 10000
    print('rotation tail', tail)
    drops = [sum(gains.values()) - g for g in gains.values()]
    if min(train_count, len(test)) < 50 or support < 3:
        print('inconclusive coverage')
    elif slope >= 0 or gain <= 0:
        print('retire')
    elif (gain / avg[2] >= .01 and avg[3] < min(avg[:2]) and gains.get('241', 0) > 0
          and min(drops) > 0 and tail <= .05):
        print('candidate')
    else:
        print('inconclusive')


if __name__ == '__main__':
    sets = [[], []]
    for later, pair, tracks in records(Path(sys.argv[1])):
        for who, other in (tuple(tracks), tuple(reversed(tracks))):
            reasons = Counter()
            rows = list(directed(pair, who, tracks[who], tracks[other], reasons))
            print(who, dict(reasons), 'kept', len(rows))
            sets[later].extend(rows)
    train, test = sets
    print('training', len(train), 'positive', sum(r.y for r in train), 'test', len(test))
    evaluate(test, *fit(train, test), len(train))
