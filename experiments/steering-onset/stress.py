"""Check donor re-matching, actual sign reversals and nonconstant responses."""
from pathlib import Path
import json
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
import decisions as d
import numpy as np


def recalculate_bearings(pool, times, rows, pair, side, drifts, bearings, score):
    """Redraw from scratch after moving both target and donor bearings."""
    angles = pool[:,1].copy()
    angles[rows] = bearings
    z = pool[:,2].copy()
    z[rows] = drifts
    eligible = times & (abs(a.wrap(angles-angles[rows[pair],None])) < 20)
    sizes = eligible.sum(1)
    if not sizes.all():
        return False, True
    # Stack the selected pools in CSV order to avoid 356 Python loops.
    shifts = np.cumsum(sizes) - sizes
    idx = np.nonzero(eligible)[1]
    draws = a.rng(1).integers(0, sizes, size=(2000, len(pair)))
    donor = z[idx[draws + shifts]]
    null = (donor @ side)/abs(donor).sum(1)
    center = null.mean()
    p = (1 + int((abs(null-center) >= abs(score-center)).sum()))/2001
    return bool(p <= .05), False


def dynamic_donors(cases, pool):
    names, keys, pair, recorder, modes, table, _ = a.track_templates(cases)
    gen = a.rng(2570)
    for share in (0, .1, .2):
        orient, chosen = a.track_assignments(gen, share, 2000, names, recorder)
    cols = np.arange(len(keys))
    lookup = {(int(year), int(line)): i for i, (year,line) in enumerate(pool[:,3:])}
    book = a.Weeks([c.week for c in cases], 4000)
    side = np.array([c.side for c in cases])
    first = [min((c for c in cases if c.key==k), key=lambda c: (c.t,c.bout)) for k in keys]
    rows = np.array([lookup[c.year,c.drift] for c in first])
    times = abs(pool[:,0]-pool[rows[pair],0,None]) > 4320
    out = dict(assigned=int(chosen.sum()))
    for mode in ('full','timed'):
        use = modes.index(mode)*chosen
        z = table[use,orient,cols]
        angles = np.repeat(pool[rows,1][None,:], len(chosen), axis=0)
        jumps = []
        changed = np.zeros_like(chosen)
        for j, c in enumerate(first):
            x, y = c.x, c.y
            h = x-x.min() if mode=='full' else np.maximum(x-c.t, 0)
            for sign_id, sign in enumerate((-1, 1)):
                original = y.mean() + sign*(y-y.mean())
                m = a.fit(x, original)[0]
                displacement = (c.side * abs(m) - m)*h
                new = original + displacement
                jumps.append(max(abs(np.diff(new))))
                pick = chosen[:,j] & (orient[:,j] == sign_id)
                changed[pick,j] = bool(max(abs(displacement)) > 1e-12)
                angles[pick,j] = float(f'{a.wrap(c.bearing+displacement.mean()):.1f}')
        score, lower, _, valid = d.intervals(book, side, z[:,pair])
        hits = missing = 0
        for i in np.flatnonzero(valid & (lower > 0)):
            passed, empty = recalculate_bearings(pool,times,rows,pair,side,z[i],angles[i],score[i])
            hits += passed
            missing += empty
        out[mode] = dict(trials=len(score), positive_intervals=int(((lower > 0) & valid).sum()),
                         towards=hits, missing=missing+int((~valid).sum()),
                         towards_wilson=d.wilson(hits/len(score),len(score)),
                         trajectories_with_changed_angles=int(changed.sum()),
                         max_jump_warnings={str(cut):int((np.array(jumps)>=cut).sum())
                                            for cut in (2.99, 3., 3.01)},
                         path_orientation_templates=len(jumps))
    return out


def actual_reversals(cases, pool, z, side, w):
    out = {}
    for name, condition in [('opposing', np.ones(len(z),bool)), ('opposing_with_followup', w>0)]:
        gen = a.rng(6813)
        target = np.tile(z,(len(side),1))
        invalid = 0
        for i, s in enumerate(side):
            slots = np.flatnonzero((s*z < 0) & condition)
            if len(slots) < 71:
                target[i] = np.nan
                invalid += 1
                continue
            target[i,gen.choice(slots, 71, replace=False)] *= -1
        scores = d.pair_comparison(cases, pool, side, target)
        assert invalid == scores['full']['invalid'] == scores['timed']['invalid']
        out[name] = scores
    return out


def envelope(cases, z, side, target, w):
    """Fit integrated time-varying gains and compare with the analytic bound."""
    gen = a.rng(4271)
    book = a.Weeks([c.week for c in cases], 4000)
    delta = np.maximum(0, side*(target-z))
    top = delta*w
    changes = {k: np.zeros_like(delta) for k in ('uniform','zero_first','one_first')}
    for i,c in enumerate(cases):
        x = c.x-c.x.mean()
        dt = np.diff(np.maximum(0,c.x-c.t))
        odd = np.arange(len(dt))%2
        factors = (gen.uniform(size=(len(side),len(dt))), odd, 1-odd)
        for fraction, values in zip(factors, changes.values()):
            # The first sample's constant offset is immaterial to a slope.
            increments = np.cumsum(dt*fraction, axis=-1)
            values[:,i] = delta[:,i] * ((increments @ x[1:])/(x @ x))
    out = {}
    for name, shift in changes.items():
        assert shift.min() > -1e-11 and (shift-top).max() < 1e-11
        result = d.positive_bound(book,side,z+side*shift)
        event = result['max_hits']
        assert event <= 857
        out[name] = dict(positive_intervals=event, trials=len(side), invalid=result['invalid'],
                         maximum_excess=float((shift-top).max()))
    return out


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    a.validate(root)
    cases, _, _, _, pool = a.assemble(root)
    z = np.array([c.z for c in cases])
    w = np.array([a.fraction(c.x,c.t) for c in cases])
    side, target, _ = a.draws(a.rng(2038),z,.20,2000)
    result = dict(envelope=envelope(cases,z,side,target,w),
                  reversals=actual_reversals(cases,pool,z,side,w),
                  donor_rematch=dynamic_donors(cases,pool))
    print(json.dumps(result, indent=2, default=lambda v: v.tolist(), allow_nan=False))
