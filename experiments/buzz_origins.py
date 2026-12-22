"""T-300. Move cue and decision together over all integer minute origins."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pymupdf
from scipy.io import loadmat

from . import buzz_arrival as arrival
from . import buzz_slowing as slow
from . import buzz_turn as turn
from . import trio_choice


def read(gulf, dominica):
    report = gulf/'swss.pdf'
    slow.check(report, 'd63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3')
    tracks = turn.latte(gulf/'latte.pdf')
    columns = {}
    turn.align(tracks, trio_choice.gulf(report, columns=columns))
    for name, digest in arrival.SHA.items():
        slow.check(dominica/name, digest)

    def track(tag):
        mat = loadmat(dominica/f'sw16_{tag}.mat', variable_names=['p', 'fs'])
        return mat['fs'].item(), mat['p'].ravel()

    with pymupdf.open(dominica/'calves.pdf') as pdf:
        fig, zoom = pdf[3].get_drawings(), pdf[5].get_drawings()
    rate, other = track('115bprh10')
    april = arrival.april(fig, zoom, 10, len(other)/rate)
    _, (may, _) = arrival.may(fig, track('133aprh10'), 1, (2342, 16308))
    return tracks, columns, [('April', *track('115aprh10'), 10, 16803, april),
                             ('May', *track('133bprh13'), 2342, 16308, may)]


def gulf_grid(phase, tracks, columns):
    plots = {}
    for who, (left, right, cols) in columns.items():
        # Fig. 5.7.6 has 717 pixels per 14400 s. Bin before rounding.
        marks = set(660+((cols-249)*14400-phase*717)//(60*717))
        plots[who] = {t*60: (None, int(t in marks), t) for t in range(600, 960)
                      if left <= round(249+((t-660)*60+phase)*717/14400) <= right}
    trials, streams, first = turn.gulf_trials(tracks, plots, 37732-phase, False)
    depth = dict(zip(plots, (tracks[k] for k in 'BCA')))
    rows = []
    for r in trials:
        i = (60*r.t+phase-40182)//3
        f = slow.before(r, depth[r.who], i, 1/3)
        if f:
            rows.append((r, *f))

    def flags(shift):
        return [sum(int(z[(r.t-3-first-shift) % len(z)]) for k, z in streams.items()
                    if k != r.who) for r, _, _ in rows]

    return 'Gulf', len(streams['top'])*3, len(trials), rows, flags


def calf_grid(phase, name, fs, p, low, high, marks):
    # Only complete minutes on the plotted interval enter the circular control.
    first = (low-phase+59)//60
    stop = (high-phase)//60
    bins = set(np.floor((marks-phase)/60).astype(int))
    rows, excluded, passed = [], Counter(), 0
    for t in range(first+4, stop):
        sec = 60*t+phase
        i = int(sec*fs)
        q = i-int((sec-15)*fs)  # 187 or 188 samples at 12.5 Hz
        assert np.isfinite(p[i-int(240*fs):i+1]).all()
        r = turn.travel(name, t, p, i, fs, excluded, quarter=q)
        if r:
            passed += 1
            f = slow.before(r, p, i, fs, quarter=q)
            if f:
                rows.append((r, *f))

    def flags(shift):
        return [int(first+(r.t-3-first-shift) % (stop-first) in bins) for r, _, _ in rows]

    return name, stop-first+1, passed, rows, flags


def novel(t, phase):
    return all(abs(60*(t-known)+phase) >= 300 for known in (83, 254))


def subsets(phase, grid):
    name, total, passed, rows, flags = grid
    yield grid
    for drop in {'Gulf': ['top', 'mid', 'low'], 'May': ['known'], 'April': []}[name]:
        ids = [i for i, (r, _, _) in enumerate(rows)
               if (novel(r.t, phase) if drop == 'known' else r.who != drop)]

        def reduced(k, ids=ids):
            labels = flags(k)
            return [labels[i] for i in ids]

        # First two counts describe the grid before the omission.
        yield name+'-'+drop, total, passed, [rows[i] for i in ids], reduced


def difference(errors):
    if not errors:
        return None
    a, b = np.mean(errors, axis=0)
    return round(a-b, 9)


def score(phase, grid, shift, details, windows, may):
    name, total, passed, rows, flags = grid
    z = flags(shift)
    pairs, errors = [], []
    opposing, omit = Counter(), []
    n, discordant, ceiling = slow.compare(rows, z, False, selected=pairs)
    for i, j in pairs:
        a, _, x = rows[i]
        b, _, y = rows[j]
        rank = int(x < y)-int(y < x)
        if details:
            print('pair', phase, name, shift, a.who, a.t, b.t, a.turn(), b.turn(),
                  round(x, 6), round(y, 6))
        if a.turn() == b.turn():
            continue
        p = np.array([.5+.1*rank, 1/(1+1.5**(-1-rank))])
        errors.append((p-a.turn())**2)
        if rank == -1:
            opposing['mark' if a.turn() else 'pace'] += 1
        if name == 'May' and novel(a.t, phase) and novel(b.t, phase):
            omit.append(errors[-1])
        winner = a if a.turn() else b
        windows[name, shift, winner.who].add(60*winner.t+phase)
        if details and not shift and name == 'May-known':
            fs, marks = may[1], may[-1]
            t = 60*a.t+phase
            cue = marks[(t-180 <= marks) & (marks < t-120)]
            tick = int((60*winner.t+phase)*fs)+round(winner.peak_s*fs)
            print('locator', phase, a.t, b.t, winner.t, tick/fs, *cue.round(2))
    assert len(errors) == discordant <= ceiling
    loss = np.mean(errors, axis=0) if errors else (np.nan, np.nan)
    gain = round(loss[0]-loss[1], 9)
    sign = 'NA' if not errors else '+' if gain > 0 else '-' if gain < 0 else '='
    print('score', phase, name, shift, total, passed, len(rows), z.count(1), z.count(2),
          n, discordant, ceiling, *[f'{v:.6f}' for v in loss], sign)
    return sign, difference(errors), opposing, difference(omit)


def contrast(gains, opposing):
    for date in ('Gulf', 'April', 'May'):
        base = gains[date, 0]
        print('opposed', date, dict(opposing[date]))
        for k in (-5, 5):
            delta = [base[t]-gains[date, k][t] for t in base.keys() & gains[date, k].keys()]
            print('gain vs shift', date, k, Counter(np.sign(delta).astype(int).tolist()))
        print('both phases better', date, sum(base.get(i, 0) > 0 and base.get(i+30, 0) > 0
                                              for i in range(30)))
    for other in ('May', 'May-known'):
        positive = {i for i in range(60) if gains['Gulf', 0].get(i, 0) > 0
                    and gains[other, 0].get(i, 0) > 0}
        print('both dates better', other, sorted(positive), 'also opposite',
              sorted(positive & {i-30 for i in positive}))


def replay(gulf, dominica, passes, details):
    tracks, columns, calves = read(gulf, dominica)
    signs, windows = defaultdict(Counter), defaultdict(set)
    gains, opposing, omitted = defaultdict(dict), defaultdict(Counter), Counter()
    print('score origin date shift grid travel pre one two pairs discordant ceiling slow combined sign')
    for j in passes:
        print('pass', j, flush=True)
        for phase in (j-1, j+29):
            original = [gulf_grid(phase, tracks, columns), *(calf_grid(phase, *d) for d in calves)]
            for grid in (g for date in original for g in subsets(phase, date)):
                for shift in (0, -5, 5):
                    sign, gain, votes, omit = score(phase, grid, shift, details, windows, calves[1])
                    name = grid[0]
                    signs[name, shift][sign] += 1
                    if gain is not None:
                        gains[name, shift][phase] = gain
                    if shift == 0:
                        opposing[name].update(votes)
                        if name == 'May':
                            omitted['NA' if omit is None else int(np.sign(omit))] += 1
    contrast(gains, opposing)
    print('May omit known', dict(omitted))
    for key, tally in signs.items():
        print('origins', *key, dict(tally))
    for key, times in sorted(windows.items()):
        # Earliest finish maximizes non-overlapping equal-length intervals.
        kept = []
        for t in sorted(times):
            if not kept or t-kept[-1] >= 300:
                kept.append(t)
        print('turn windows', *key, len(times), len(kept), kept)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('gulf', 'dominica'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--pass-number', type=int, choices=range(1, 31))
    parser.add_argument('--pairs', action='store_true')
    args = parser.parse_args()
    replay(args.gulf, args.dominica, [args.pass_number] if args.pass_number else range(1, 31),
           args.pairs)
