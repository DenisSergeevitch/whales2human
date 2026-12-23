"""T-300. Sound-blind pressure alarms, then a fixed mark update on held-out dates."""
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

from . import buzz_origins as origins
from . import buzz_slowing as slow
from . import buzz_turn as turn


@dataclass
class Alarm:
    day: str
    row: turn.Trial
    features: np.ndarray
    pitch: float
    base: float = np.nan


def alarms(day, name, p, fs, start, low, high, pitch, spacing, guard, *, trigger="Quarter"):
    # Absolute seconds on the chart or seconds from the start of the calf file.
    step = 3 if start else 1
    first = low+240+(-(low+240-start)) % step
    counts = Counter()
    chosen = []

    def tick(s):
        return (s-start)//3 if start else int(s*fs)

    assert tick(first-240) >= 0 and tick(high) < len(p)
    assert np.isfinite(p[tick(first-240):tick(high)+1]).all()
    for t in range(first, high-59, step):
        counts['covered'] += 1
        i = tick(t)
        q = i-tick(t-15)
        m = int(60*fs)
        d = p[i]-p[i-m]
        j = t-step
        prior = p[tick(j)]-p[tick(j-60)]
        if trigger == 'Quarter':
            if (abs(prior) < 20 or prior*d <= 0 or
                    4*abs(p[tick(j)]-p[tick(j-15)]) < abs(prior) or
                    4*abs(p[i]-p[i-q]) >= abs(d)):
                continue
        elif trigger == 'Minute':
            earlier = p[tick(j-60)]-p[tick(j-120)]
            if (min(abs(prior), abs(earlier)) < 20 or min(prior*d, earlier*d) <= 0
                    or abs(prior) < abs(earlier) or abs(d) >= abs(p[i-m]-p[i-2*m])):
                continue
        elif trigger != 'Travel':
            raise ValueError(trigger)
        counts['crossings'] += 1
        r = turn.travel(name, t, p, i, fs, counts, quarter=q)
        if not r:
            continue
        f = slow.before(r, p, i, fs, quarter=q)
        if guard and not f:
            counts['pre'] += 1
            continue
        if chosen and t-chosen[-1].row.t < spacing:
            counts['spacing'] += 1
            continue
        x = [r.depth/100, r.prev/40, r.last/40, r.recent/10, 10*abs(r.recent/r.last)]
        if guard:
            x.append(10*f[0])
        angle = np.nan if pitch is None else np.median(pitch[tick(t-10)+1:i+1])
        chosen.append(Alarm(day, r, np.array(x), angle))
    print('screen', name, dict(counts), 'kept', len(chosen))
    return chosen


def predict(rows):
    for a in rows:
        donors = [b for b in rows if a.day != b.day and a.row.last*b.row.last > 0]
        donors.sort(key=lambda b: (np.abs(b.features-a.features).sum(), b.day, b.row.who, b.row.t))
        near = donors[:10]
        if near:
            a.base = (1+sum(b.row.turn() for b in near))/(2+len(near))


def evaluate(day, rows, times, low, high, verbose):
    # Circular shift of whole streams, including bursts. Never shift the alarm.
    width = high-low
    marks = {k: x[(x >= low) & (x < high)] for k, x in times.items()}
    base = np.array([a.base for a in rows])
    y = np.array([a.row.turn() for a in rows], dtype=int)
    before = (y-base)**2
    after = (y-1.5*base/(1+.5*base))**2

    def evaluate_shift(delta, show):
        streams = {k: low+(x-low+delta) % width for k, x in marks.items()}
        labels = []
        for a in rows:
            r = a.row
            hits = [k for k, x in streams.items() if k != r.who
                    and np.any((x >= r.t-180) & (x < r.t-120))]
            labels.append(len(hits))
            if delta == 0:
                print('alarm', day, r.who, r.t, ','.join(hits) or '-', r.turn(),
                      round(a.base, 6), round(r.depth, 2), round(r.last, 2),
                      round(r.recent/r.last, 4), round(a.pitch, 4), r.peak_s)
        z = np.array(labels)
        use = (z < 2) & np.isfinite(base)
        marked = use & (z == 1)
        loss = np.where(marked, after, before)

        def report(sel):
            if not sel.any():
                return (0, 0, 'NA', 'NA')
            return (int(sel.sum()), int(y[sel].sum()), round(before[sel].mean(), 6),
                    round(loss[sel].mean(), 6))

        if show:
            print('score', day, delta, 'two, no donor', int((z == 2).sum()),
                  int(((z < 2) & ~np.isfinite(base)).sum()), 'all', *report(use),
                  'marked', *report(marked), 'unmarked', *report(use & ~marked))
        if delta == 0 and verbose:
            for name in sorted({a.row.who for a in rows}):
                own = np.array([a.row.who == name for a in rows])
                print('recipient', name, 'all', *report(use & own), 'marked', *report(marked & own))
            if day != 'Gulf':
                tilted = np.array([a.pitch*a.row.last > 0 for a in rows], bool)
                for flag in (0, 1):
                    g = use & (z == flag)
                    print('opposing pitch', day, flag, 'all, turns, tilted, tilted turns',
                          int(g.sum()), int(y[g].sum()), int(tilted[g].sum()), int(y[g & tilted].sum()))
            if day == 'May':
                keep = np.array([origins.novel(0, a.row.t) for a in rows], bool)
                print('omit known', *report(use & keep), 'marked', *report(marked & keep))
        return (before[use]-loss[use]).mean() if use.any() else np.nan

    gain = evaluate_shift(0, True)
    for dt in (-300, 300):
        evaluate_shift(dt, True)
    null = np.array([evaluate_shift(k, False) for k in range(60, width, 60)])
    print('shift comparison', day, 'gain, at least as good, defined, total',
          round(gain, 8), int((null >= gain-1e-12).sum()) if np.isfinite(gain) else 'NA',
          int(np.isfinite(null).sum()), len(null))
    return gain


def ranks(rows, test, cue, y, base, new):
    # All edges are diagnostic. Matching only bounds support.
    day = rows[0].day
    for together, gap in [(False, 0), (False, 300), (True, 0)]:
        edges = np.zeros((len(rows), len(rows)), bool)
        wins = 0
        for i in np.flatnonzero(cue):
            for j in np.flatnonzero(test & ~cue):
                a, b = rows[i].row, rows[j].row
                if (a.who != b.who and not together) or abs(a.t-b.t) < gap:
                    continue
                if a.last*b.last > 0 and base[i] == base[j] and y[i] != y[j]:
                    edges[i, j] = True
                    wins += int(y[i])
                    if not together and not gap:
                        print('tied risk', day, a.who, a.t, b.t, int(y[i]), round(base[i], 6))
        bound = (maximum_bipartite_matching(csr_matrix(edges)) >= 0).sum()
        print('rank', day, 'across recipients', together, 'gap', gap,
              'marked, blank, ceiling', wins, edges.sum()-wins, bound)
    if day == 'May':
        for p in (base, new):
            d = p[test & y, None]-p[test & ~y]
            print('May rank wins, ties, losses', (d > 0).sum(), (d == 0).sum(), (d < 0).sum())


def challenge(rows, times, low, high, tracks):
    day = rows[0].day
    base = np.array([a.base for a in rows])
    extra = 1.5*base/(1+.5*base)-base
    y = np.array([a.row.turn() for a in rows], bool)
    marks = {k: x[(x >= low) & (x < high)] for k, x in times.items()}

    def sources(r, off):
        a, b = r.t-180-off, r.t-120-off
        if a < low or b > high:
            return None
        return tuple(k for k, x in marks.items() if k != r.who and np.any((a <= x) & (x < b)))

    loss = (base-y)**2
    stable, shifts = [], []
    initial = [sources(a.row, 0) for a in rows]
    for off in range(-20, 21):
        assignments = [sources(a.row, off) for a in rows]
        use = np.array([k is not None and len(k) < 2 for k in assignments]) & np.isfinite(base)
        marked = np.array([k is not None and len(k) == 1 for k in assignments]) & use
        updated = base+extra*marked
        shifts.append([use.sum(), marked.sum(), y[marked].sum(),
                       np.mean((loss-(updated-y)**2)[use])])
        stable.append([k == l for k, l in zip(assignments, initial)])
        if off == 0:
            test, cue, new = use, marked, updated
    fixed = cue & np.all(stable, axis=0)
    print('timing range', day, np.round(np.min(shifts, axis=0), 7),
          np.round(np.max(shifts, axis=0), 7), 'fixed', fixed.sum(), y[fixed].sum())

    for s in (1, 5, 20):
        support = cue & np.all(stable[20-s:21+s], axis=0)
        print('stable', day, s, support.sum(), y[support].sum())
    for j in np.flatnonzero(cue):
        t = rows[j].row.t
        for x in marks[initial[j][0]]:
            if t-180 <= x < t-120:
                print('margin', day, rows[j].row.who, t, int(y[j]), initial[j][0],
                      np.round([x, x-t+180, t-120-x], 3))

    def mse(p, target=y, sel=test):
        return round(np.mean((p[sel]-target[sel])**2), 8)

    ranks(rows, test, cue, y, base, new)
    delta = (new-base)[test].mean()
    print('calibration', day, 'base, cue, all, spread', mse(base), mse(new),
          mse(base+extra), mse(base+delta))
    if day == 'May':
        # Translating circle centres by .229 PDF point shifts all onsets equally.
        # Every May alarm uses an interior cue window on either reading.
        for label, off in [('literal', -.229*21600/305.8), ('short', -.24), ('long', -.38)]:
            flagged = np.array([bool(sources(a.row, off)) for a in rows])
            print('clock', label, 'labels and loss', flagged.astype(int), mse(base+extra*flagged))
        votes = Counter()
        for choice in combinations(np.flatnonzero(test), int(cue.sum())):
            label = np.zeros(len(y), bool)
            label[list(choice)] = True
            win = mse(base+extra*label) <= mse(new)
            votes['any', win] += 1
            if np.array_equal(sorted(base[label]), sorted(base[cue])):
                votes['same risks', win] += 1
        print('assignments', votes)
        hits = np.flatnonzero(y & cue)
        for n in range(1, len(hits)+1):
            for group in combinations(hits, n):
                keep = test.copy()
                keep[list(group)] = False
                print('omit hit', [rows[i].row.t for i in group], mse(base, sel=keep),
                      mse(new, sel=keep))
    advance = np.zeros(len(y))
    for j in np.flatnonzero(y & test):
        r = rows[j].row
        p, fs, start = tracks[r.who]
        def index(t):
            return (t-start)//3 if start else int(t*fs)
        i = index(r.t)
        z = (p-p[i])*np.sign(r.last)
        past, future = z[index(r.t-15):i+1], z[i:index(r.t+60)+1]
        advance[j] = max(future)-max(past)
        t0 = start+(index(r.t-15)+past.argmax())/fs
        t1 = start+(i+future.argmax())/fs
        print('extreme', day, r.who, r.t, initial[j], 'past, future, relative m, last 3 s',
              np.round([t0, t1, past.max(), future.max(), advance[j], -z[index(r.t-3)]], 5))
    for label, ok in [('new', advance > 0), ('2m', advance >= 2)]:
        target = y & ok
        print('fresh', day, label, 'turns, marked, base, cue', target[test].sum(),
              target[cue].sum(), mse(base, target), mse(new, target))


def replay(gulf, dominica):
    depths, columns, calves = origins.read(gulf, dominica)
    def clock(col):
        return 39600+(col-249)*14400/717
    left = int(np.ceil(clock(max(u for u, v, cols in columns.values()))))
    right = int(np.floor(clock(min(v for u, v, cols in columns.values()))))
    marks = {'Gulf': ({k: clock(cols) for k, (_, _, cols) in columns.items()}, left, right)}
    tracks = [('Gulf', k, depths[id_], 1/3, 40182, left, right, None)
              for k, id_ in zip(columns, 'BCA')]
    for (day, fs, p, lo, hi, times), tag in zip(calves, ['115aprh10', '133bprh13']):
        pitch = loadmat(dominica/f'sw16_{tag}.mat', variable_names=['pitch'])['pitch'].ravel()
        assert np.max(abs(pitch)) <= np.pi/2 and len(pitch) == len(p)
        m = int(fs*30)
        changes = [(p[i]-p[i-m], np.median(pitch[i-m:i])) for i in range(m, len(p), m)
                   if abs(p[i]-p[i-m]) >= 20]
        print('pitch check', day, sum(d*v < 0 for d, v in changes), len(changes))
        within = [(p[i]-p[i-m], np.median(pitch[i-m:i]))
                  for i in range(int(lo*fs)+m, int(hi*fs)+1, m) if abs(p[i]-p[i-m]) >= 20]
        print('pitch in plot', day, sum(d*v < 0 for d, v in within), len(within))
        marks[day] = ({'adult': times}, lo, hi)
        tracks.append((day, day, p, fs, 0, lo, hi, pitch))
    for spacing, guard in [(60, True), (300, True), (60, False)]:
        print('setting', spacing, guard)
        rows = [a for track in tracks for a in alarms(*track, spacing, guard)]
        predict(rows)
        gains = []
        for day, args in marks.items():
            subset = [a for a in rows if a.day == day]
            gains.append(evaluate(day, subset, *args, spacing == 60 and guard))
            if spacing == 60 and guard:
                challenge(subset, *args, {k: (p, fs, start) for _, k, p, fs, start, *_ in tracks})
            if day == 'May':
                print('peak alarms', [a.row.t for a in subset if a.row.t <= 2727.52 <= a.row.t+60])
            if day == 'April':
                for i, x in enumerate(args[0]['adult'], 1):
                    print('April mark', i, [a.row.t for a in subset if 120 < a.row.t-x <= 180])
        print('equal date and leave-one-out', round(np.mean(gains), 8),
              np.round([np.mean(np.delete(gains, i)) for i in range(3)], 8))


if __name__ == '__main__':
    replay(*map(Path, sys.argv[1:]))
