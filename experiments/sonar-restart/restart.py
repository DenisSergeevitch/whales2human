"""Replay three-minute buzz restart predictions. See plan.md. Times in UTC."""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path
from statistics import mean

import numpy as np
import rdata


S148 = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
S160 = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
GROUPS = ('05_199a 05_199b 05_199c', '17_182a 17_182b', '17_186a 17_186b',
          '19_241a 19_241b', '19_244a 19_245a', '19_255b 19_255c', '19_259a 19_259b')
MIN = 600  # integer deciseconds


@dataclass
class Wearer:
    name: str
    time: np.ndarray
    depth: np.ndarray
    flag: np.ndarray
    stroke: np.ndarray
    baseline: np.ndarray
    level: np.ndarray
    exposures: list


def read_tables(early, later):
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, 'POSIXct': lambda x, attrs: x}
    out = {}
    for path, digest in [(early, S148), (later, S160)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Checksum failed for {path.name}')
        old = digest == S148
        obj = rdata.read_rda(path, constructor_dict=classes)
        m = obj['mtab']
        m['baseline'] = (m.Session == 'Baseline' if old else obj['fitBool_baseline'])
        for name in ' '.join(GROUPS).split():
            if name.startswith('19') == old:
                continue
            tag = 'sw' + name
            clock = 'Start_UTC' if old else 'datetime'
            g = m.loc[(m.Tag_ID if old else m.ind) == tag].sort_values(clock)
            t = np.rint(g[clock].to_numpy(dtype=float)*10).astype(np.int64)
            if not len(t) or not np.all(np.diff(t) == MIN):
                raise ValueError(f'Irregular clock {name}')

            def field(key):
                return g[key].to_numpy(dtype=float, na_value=np.nan)

            z = field('nBUZZ' if old else 'BUZZ_pres')
            flag = np.where(np.isfinite(z), (z > 0).astype(float), np.nan)
            level = field('SELmax_incr' if old else 'SEL_max_incr')
            if old:
                exp = [(round(r.Start_UTC*10), round(r.End_UTC*10), r.Session)
                       for r in obj['etab'].itertuples()
                       if r.Tag_ID == tag and r.Session in ('MPAS', 'HPAS', 'CAS')]
            else:
                # Positive runs date exposure episodes retrospectively.
                # This field cannot identify the precise last received pulse.
                edges = np.diff(np.r_[0, (level > 0).astype(int), 0])
                exp = [(t[i], t[j-1]+MIN, 'PAS') for i, j in
                       zip(np.where(edges == 1)[0], np.where(edges == -1)[0])]
            out[name] = Wearer(name, t, field('depth_first'), flag,
                               field('fl_rate' if old else 'fluken'),
                               g.baseline.to_numpy(bool), level, exp)
    return [[out[k] for k in group.split()] for group in GROUPS]


def weighted(rows, key):
    """Average over opportunities within each field experiment, then over experiments."""
    return mean(mean(float(r[key]) for r in rows if r['group'] == g)
                for g in sorted({r['group'] for r in rows}))


def session_ends(a, b, pseudo):
    if pseudo:
        step = 30*MIN
        t0 = max(a.time[0], b.time[0])
        for end in range(((t0+step-1)//step)*step, min(a.time[-1], b.time[-1]), step):
            yield end, 'pseudo', [None, None]
    else:
        for x, y in product(a.exposures, b.exposures):
            if (x[2] == y[2] and max(abs(x[i]-y[i]) for i in [0, 1]) <= 2*MIN
                    and all(35*MIN <= e-s <= 45*MIN for s, e, _ in (x, y))):
                yield max(x[1], y[1]), x[2], [x, y]


def window(a, end, exposure, pause):
    # i is the first full post-end minute. All minutes before q have
    # already finished at the boundary. q:i can straddle the boundary.
    i = np.searchsorted(a.time, end)
    q = np.searchsorted(a.time, end-MIN, side='right')
    if q < 10 or i+20 > len(a.time):
        return 'coverage'
    if exposure is None and not a.baseline[q-10:i+20].all():
        return 'not baseline'
    if not np.isfinite(a.flag[q-10:i+20]).all():
        return 'missing'
    if a.flag[q:i].any():
        return 'straddle'
    if pause and a.flag[q-5:q].any():
        return 'prior'
    peak = 0.
    if exposure is not None:
        start, stop, _ = exposure
        levels = a.level[(a.time >= start) & (a.time+MIN <= min(stop, end))]
        if not np.isfinite(levels).any():
            return 'missing level'
        peak = max(levels[np.isfinite(levels)])
    marks = np.flatnonzero(a.flag[i:i+20])
    first = i+marks[0] if len(marks) else None
    return (a, i, first, a.flag[q-10:q].mean(), peak)


def features(w, decision):
    a, _, _, prior, peak = w
    j = np.searchsorted(a.time, decision, side='right')-1
    assert a.time[j] <= decision < a.time[j]+MIN
    # Depth is the initial reading. Stroke measurements require full bins.
    assert a.time[j-1]+MIN <= decision
    return [a.depth[j], a.depth[j]-a.depth[j-2], a.stroke[j-2:j].mean(), prior, peak]


def decisions(group, end, wa, wb, counts):
    a, _, first, *_ = wa
    b, start, ret, *_ = wb
    ta = a.time[first] if first is not None else None
    if ret is None:
        counts['no return'] += 1
    elif ta is not None and ta < b.time[ret] < ta+MIN:
        counts['overlap'] += 1
    for i in range(start, start+18):
        if ret is not None and i > ret:
            break
        t = b.time[i]
        # Only the first B decision after completion of A's marked bin.
        cue = ta is not None and ta+MIN <= t < ta+2*MIN
        # Diagnostic only, never a predictor or eligibility rule.
        future = ta is not None and t <= ta < t+3*MIN
        y = int(b.flag[i:i+3].any())
        x = [(t-end)/MIN, *features(wa, t), *features(wb, t), int(b.name.startswith('19'))]
        yield dict(group=group, name=b.name, i=int(i), x=x, cue=int(cue),
                   future=int(future), y=y)


def ridge(train, test):
    x = np.array([r['x'] for r in train])
    z = np.array([r['x'] for r in test])
    y = np.array([r['y'] for r in train])
    if not (np.isfinite(x).all() and np.isfinite(z).all()):
        raise ValueError('Missing predictor in a retained window')
    if len(set(y)) == 1:
        return np.full(len(test), (y.sum()+1)/(len(y)+2))
    loc, scales = x.mean(axis=0), x.std(axis=0)
    scales[scales < 1.e-10] = 1

    def design(m):
        return np.column_stack([np.ones(len(m)), (m-loc)/scales])

    def prob(u):
        return 1/(1+np.exp(-np.clip(u, -50, 50)))

    X = design(x)
    w = np.zeros(X.shape[1])
    pen = 2*np.eye(len(w))
    pen[0, 0] = 0
    for _ in range(100):
        p = prob(X@w)
        step = np.linalg.solve(X.T@((p*(1-p))[:, None]*X)+pen, X.T@(p-y)+pen@w)
        w -= step
        if abs(step).max() < 1.e-9:
            return prob(design(z)@w)
    raise RuntimeError('No logistic convergence')


def held_out(rows, details=False):
    for g in sorted({r['group'] for r in rows}):
        test = [r for r in rows if r['group'] == g]
        train = [r for r in rows if r['group'] != g]
        for r, p in zip(test, ridge(train, test)):
            q = 2*p/(1+p)
            for k, v in [('base', p), ('update', q if r['cue'] else p),
                         ('always', q), ('placebo', q if r['future'] else p)]:
                r[k] = (r['y']-v)**2
            if details and r['cue']:
                print('cue B, bin, y, base, update', r['name'], r['i'],
                      r['y'], round(float(p), 6), round(float(q), 6))
        if details:
            print('experiment, count, Brier base and update', g, len(test),
                  *[round(weighted(test, k), 8) for k in ('base', 'update')])
    return [round(weighted(rows, k), 8) for k in ('base', 'update', 'always', 'placebo')]


def score(groups, shift=0, pause=True, pseudo=False, details=False):
    print('shift', shift, 'pause', pause, 'pseudo', pseudo)
    counts, rows = Counter(), []
    for no, group in enumerate(groups, 1):
        for a, b in combinations(group, 2):
            for e, label, exposures in session_ends(a, b, pseudo):
                counts['pairs'] += 1
                end = e+shift*MIN
                wins = [window(tag, end, ex, pause) for tag, ex in zip((a, b), exposures)]
                problems = [w for w in wins if isinstance(w, str)]
                if problems:
                    if details:
                        print('excluded group, session, reasons', no, label, *problems)
                    counts[problems[0]] += 1
                    continue
                counts['sessions'] += 1
                subset = list(decisions(no, end, *wins, counts))
                subset += list(decisions(no, end, *wins[::-1], counts))
                n = sum(r['cue'] for r in subset)
                assert n <= 1
                if details:
                    print('group, label, post-end bins, windows, positives, cues', no, label,
                          *[int(w[1]) for w in wins], len(subset), sum(r['y'] for r in subset), n)
                rows.extend(subset)
    ids = sorted({r['group'] for r in rows})
    print(dict(counts), 'groups', ids, 'decisions', len(rows), 'positive',
          sum(r['y'] for r in rows), 'cue', sum(r['cue'] for r in rows), 'hit',
          sum(r['cue']*r['y'] for r in rows))
    if len(ids) >= 2:
        print('Brier base, update, always, future', *held_out(rows, details))
        if len(ids) >= 3:
            for no in ids:
                print('refit without', no, *held_out([r.copy() for r in rows if r['group'] != no]))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('early', type=Path)
    parser.add_argument('later', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    groups = read_tables(args.early, args.later)
    rows = score(groups, details=args.details)
    # Post hoc timing check. The first minute may precede completion
    # of the other tag's straddling bin or confirmation of a 2019 reset.
    # Do not reassign any early cues to later opportunities.
    delayed = [r.copy() for r in rows if r['x'][0] >= 1]
    print('After one minute, windows, positives, cues, hits', len(delayed),
          sum(r['y'] for r in delayed), sum(r['cue'] for r in delayed),
          sum(r['cue']*r['y'] for r in delayed))
    print('Delayed Brier base, update, always, future', *held_out(delayed))
    score(groups, shift=-1)
    score(groups, shift=1)
    score(groups, pause=False)
    score(groups, pseudo=True)
