"""Full decision, response shapes and re-selection stresses for the timing audit."""
from pathlib import Path
import json
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
import numpy as np


def wilson(p, n):
    q = 1.96
    half = q * np.sqrt(p*(1-p)/n + q*q/(4*n*n))
    limits = (p + q*q/(2*n) + np.array([-half, half])) / (1 + q*q/n)
    return np.clip(limits, 0, 1)


def intervals(book, side, values):
    # Limit memory while preserving the original bootstrap schedule per trial.
    parts = []
    for lo in range(0, len(values), 250):
        group = slice(lo, lo+250)
        s = side[group] if side.ndim == 2 else side
        score, bounds, valid = book.evaluate(s, values[group])
        parts.append(np.vstack([score, bounds, valid.astype(float)]))
    score, low, high, valid = np.hstack(parts)
    return score, low, high, valid.astype(bool)


def classify(book, side, values, null):
    score, low, high, valid = intervals(book, side, values)
    valid &= np.isfinite(null).all(axis=1)
    center = null.mean(axis=1)
    tail = abs(null-center[:, None]) >= abs(score-center)[:, None]
    p = (1 + tail.sum(axis=1))/(1 + null.shape[1])
    ok = valid & (p <= .05)
    towards = (low > 0) & ok
    away = (high < 0) & ok
    small = valid & ~(towards | away) & (low > -.25) & (high < .25)
    unresolved = valid & ~(towards | away | small)
    n = len(towards)
    return dict(trials=n, positive_intervals=int(((low > 0) & valid).sum()),
                towards=int(towards.sum()), towards_rate=towards.mean(),
                towards_wilson=wilson(towards.mean(), n),
                away=int(away.sum()), no_strong=int(small.sum()),
                open=int(unresolved.sum()), invalid=int((~valid).sum())), towards


def positive_bound(book, side, values):
    _, low, _, valid = intervals(book, side, values)
    possible = (~valid | (low > 0))
    return dict(max_hits=int(possible.sum()), trials=len(possible), rate=possible.mean(),
                wilson=wilson(possible.mean(), len(possible)), invalid=int((~valid).sum()))


def coefficients(cases):
    w = np.array([a.fraction(c.x, c.t) for c in cases])
    short = np.array([a.fraction(c.x, c.t+60) for c in cases])
    end = np.array([a.fraction(c.x, c.end) for c in cases])
    ramp = []
    for c in cases:
        x = c.x - c.x.mean()
        y = np.maximum(c.x-c.t, 0)**2 - np.maximum(c.x-c.t-60, 0)**2
        ramp.append((x @ y)/(120*(x @ x)))
    return dict(timed=w, pre_only=1-w, brief60=w-short, ramp60=np.array(ramp), bout_end=end)


def pair_comparison(cases, pool, sides, target, clean=None, extra=False):
    z = np.array([c.z for c in cases])
    book = a.Weeks([c.week for c in cases], 4000)
    sampled = pool[a.stranger_indices(pool, cases), 2]
    null = (sides @ sampled.T) / abs(sampled).sum(axis=1)
    shape = coefficients(cases)
    results, flags = {}, {}

    def perform(key, values):
        results[key], flags[key] = classify(book, sides, values, null)

    perform('full', target)
    for label, w in shape.items():
        if extra or label == 'timed':
            perform(label, z + (target-z)*w)
    results['loss'] = a.contrast(flags['full'], flags['timed'])
    if extra:
        perform('clean_full', clean)
        perform('clean_timed', z + (clean-z)*shape['timed'])
        for name, t in [('best_nonnegative', target), ('best_no_noise', clean)]:
            best = z + shape['timed'] * sides * np.maximum(0, sides*(t-z))
            results[name] = positive_bound(book, sides, best)
    return results


def coverage(cases, pool, lengths, sides, target):
    """Check the role of tracks with no observed post-onset centre."""
    z = np.array([c.z for c in cases])
    later = np.array([c.x[-1] > c.t for c in cases])
    both = np.array([c.x[0]+30 <= c.t <= c.x[-1]-30 for c in cases])
    out = {}
    null_s, null_z, _ = a.draws(a.rng(2039), z, 0, 2000)
    for label, mask in [('has_later_centre', later), ('two_sided_windows', both)]:
        subset = [c for c,ok in zip(cases,mask) if ok]
        weeks = [c.week for c in subset]
        score, ci, ok = a.Weeks(weeks, 4000).evaluate(np.array([c.side for c in subset]),z[mask])
        assert ok
        out[label] = dict(pairs=len(subset), files=len({c.name for c in subset}),
                          weeks=len(set(weeks)), score=score, week_ci=ci,
                          outside_span=sum(c.x[0]-30<0 or c.x[-1]+30>lengths[c.name]
                                           for c in subset),
                          at_20=pair_comparison(subset, pool, sides[:,mask], target[:,mask]),
                          at_zero=pair_comparison(subset, pool, null_s[:,mask], null_z[:,mask]))
    gen, move = a.rng(2038), a.rng(2717)
    shifted = np.zeros_like(target)
    assigned = transferred = invalid = 0
    for row in range(len(target)):
        direction = gen.choice([-1,1], len(z))
        mark = gen.random(len(z)) < .2
        noise = np.zeros_like(z)
        noise[mark] = gen.normal(size=mark.sum())
        assert np.array_equal(direction, sides[row])
        assert np.array_equal(target[row],np.where(mark,np.clip(direction*abs(z)+noise,-3,3),z))
        old = np.flatnonzero(mark & ~later)
        avail = np.flatnonzero(~mark & later)
        if len(avail) < len(old):
            invalid += 1
            shifted[row] = np.nan
            continue
        new = move.choice(avail, size=len(old), replace=False)
        assigned += int(mark.sum())
        transferred += len(old)
        mark[old] = False
        mark[new] = True
        noise[new] = noise[old]
        shifted[row] = np.where(mark, np.clip(direction*abs(z)+noise,-3,3), z)
    moved = pair_comparison(cases, pool, sides, shifted)
    assert moved['full']['invalid'] == moved['timed']['invalid'] == invalid
    out['reassigned'] = dict(total=assigned, moved=transferred, unsupported=invalid, at_20=moved)
    return out


def pair_challenges(cases, pool, lengths):
    z = np.array([c.z for c in cases])
    out = {}
    gen = a.rng(3)
    for share in (0, .1, .2):
        side, target, _ = a.draws(gen, z, share, 300)
    out['old_20'] = pair_comparison(cases, pool, side, target)
    gen = a.rng(2039)
    for share in (0, .1):
        side, target, _ = a.draws(gen, z, share, 2000)
        out[str(share)] = pair_comparison(cases, pool, side, target)
    side, target, clean = a.draws(a.rng(2038), z, .2, 2000)
    out['0.2'] = pair_comparison(cases, pool, side, target, clean, extra=True)
    keep = np.array([q.x[0]-30 >= 0 and q.x[-1]+30 <= lengths[q.name] for q in cases])
    assert int((~keep).sum()) == 18
    out['complete_windows_20'] = pair_comparison([q for q, ok in zip(cases, keep) if ok],
                                                pool, side[:,keep], target[:,keep])
    out['coverage'] = coverage(cases, pool, lengths, side, target)
    return out


class RefittedDonors:
    """Exactly substitute updated local drift z values in the sampled donor rows."""
    def __init__(self, pool, cases, keys, side):
        sample = a.stranger_indices(pool, cases)
        z = pool[sample, 2]
        self.base_num, self.base_den = z @ side, abs(z).sum(axis=1)
        first = {c.key: c for c in cases}
        minute = np.array([a.minute(first[k].name) for k in keys])
        lookup = {(int(year), int(line)): i for i, (year, line) in enumerate(pool[:, 3:5])}
        rows = np.array([lookup[first[k].year, first[k].drift] for k in keys])
        assert len(set(rows)) == len(keys) and np.array_equal(pool[rows,0], minute)
        assert np.array_equal(pool[rows,1], [first[k].bearing for k in keys])
        self.z = pool[rows,2]
        assert np.array_equal(self.z, [first[k].z for k in keys])
        index = np.full(len(pool), -1)
        index[rows] = np.arange(len(rows))
        links = index[sample]
        rep, pair = np.nonzero(links >= 0)
        slot = (links[rep,pair], rep)
        self.signed = np.zeros((len(rows), len(sample)))
        self.counts = np.zeros_like(self.signed)
        np.add.at(self.signed, slot, side[pair])
        np.add.at(self.counts, slot, 1)
        self.hits = len(rep)

    def null(self, changed):
        return ((self.base_num + (changed-self.z) @ self.signed) /
                (self.base_den + (abs(changed)-abs(self.z)) @ self.counts))


def track_challenges(cases, pool):
    names, keys, pair, recorder, modes, table, broken = a.track_templates(cases)
    cols, gen = np.arange(len(keys)), a.rng(2570)
    side = np.array([c.side for c in cases])
    book = a.Weeks([c.week for c in cases], 4000)
    other_days = RefittedDonors(pool, cases, keys, side)
    report = dict(donor_updates=other_days.hits)
    for share in (0, .1, .2):
        orient, chosen = a.track_assignments(gen, share, 2000, names, recorder)
        if share == .1:
            continue
        scores, flags, paths = {}, {}, {}
        warning = np.zeros_like(chosen)

        def evaluate(label, paths_z):
            null = other_days.null(paths_z)
            scores[label], flags[label] = classify(book, side, paths_z[:,pair], null)

        for name in ('full', 'timed', 'late90') if share else ('full', 'timed'):
            mode = modes.index(name)*chosen
            paths[name] = table[mode, orient, cols]
            evaluate(name, paths[name])
            if name in ('full', 'timed'):
                warning |= broken[mode, orient, cols]
        scores['loss'] = a.contrast(flags['full'], flags['timed'])
        if share:
            scores['affected_paths'] = dict(total=int(warning.sum()),
                                             trials=int(warning.any(1).sum()),
                                             max_per_trial=int(warning.sum(1).max()))
            for name in ('full', 'timed'):
                fixed = np.where(warning, table[0, orient, cols], paths[name])
                evaluate(name+'_keep_baseline', fixed)
                extreme = (3 if name=='timed' else -3) * side
                bad = np.where(warning[:,pair], extreme, paths[name][:,pair])
                score, low, _, valid = intervals(book, side, bad)
                count = ((low > 0) & valid) if name=='full' else ((low > 0) | ~valid)
                scores[name+'_hostile'] = dict(positive_intervals=int(count.sum()),
                                                trials=len(count), invalid=int((~valid).sum()))
            scores['paired_restore_loss'] = a.contrast(flags['full_keep_baseline'],
                                                      flags['timed_keep_baseline'])
        report[str(share)] = scores
    return report


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    a.validate(root)
    cases, _, _, lengths, pool = a.assemble(root)
    print(json.dumps(dict(pair=pair_challenges(cases, pool, lengths),
                          track=track_challenges(cases, pool)),
                     indent=2, default=lambda x: x.tolist(), allow_nan=False))
