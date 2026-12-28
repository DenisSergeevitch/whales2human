"""Independent check of the four-centre panel and refits. No import of after.py."""
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify
import numpy as np


def model(t, y, hinge):
    # Fit two basis paths once, then combine their slopes and residual
    # sums of squares analytically for every imposed angular velocity.
    X = np.column_stack((np.ones(len(t)), t))
    paths = np.column_stack((y, hinge))
    coef = np.linalg.lstsq(X, paths, rcond=None)[0]
    residual = paths-X@coef
    (aa, ab), (_, bb) = residual.T@residual
    err2 = 2*np.linalg.inv(X.T@X)[1, 1]

    def slope(delta):
        b = coef[1, 0]+delta*coef[1, 1]
        sse = aa+delta*(2*ab+delta*bb)
        error = np.sqrt(err2*np.maximum(sse/(len(t)-2), .05**2))
        return b, error, np.clip(b/error, -3, 3)
    return slope


def rows_for(folder, pairs, grouped, strict):
    lengths = {}
    for year in ("2022", "2024"):
        with (folder/(year+"-recordings.csv")).open() as f:
            lengths.update({r["recording"]: int(r["seconds"]) for r in csv.DictReader(f)})
    for j, (_, week, side, _, _, key, onset, _) in enumerate(pairs):
        _, x, y, _ = grouped[key]
        x, y = np.array(x), np.array(y)
        later = x > onset
        if strict:
            later = (x > onset+3000) & (x+3000 <= lengths[key[0]]*100)
        if later.sum() < 4:
            continue
        t = (x-onset)/6000
        bearing = (y-y[0])/100
        full = model(t, bearing, t.clip(min=0))
        tail = model(t[later], bearing[later], t[later])
        prior = (x >= 3000) & (x+3000 < onset)
        contrast = None
        if strict and prior.sum() >= 2:
            coef = np.polyfit(t[prior], bearing[prior], 1)
            contrast = side*(tail(0)[0]-coef[0])
        yield j, week, side, key, full, tail, contrast


def draws(weeks, n):
    keys, idx = np.unique(weeks, return_inverse=True)
    order = np.random.default_rng(0).choice(len(keys), (n, len(keys)))
    return np.eye(len(keys))[idx], order


def direct_score(values, groups, orders):
    totals = values@groups
    amounts = abs(values)@groups
    den = amounts[..., orders].sum(axis=-1)
    assert np.all(den > 0)
    return totals[..., orders].sum(axis=-1)/den


def recorded(rows, pairs, drifts, strict):
    w = [r[1] for r in rows]
    tracks = {r[3] for r in rows}
    dates = {verify.time_id(key[0])//1440 for key in tracks}
    print("H" if strict else "G", "pairs tracks days weeks", len(rows), len(tracks), len(dates), len(set(w)))
    side = np.array([r[2] for r in rows])
    z = np.array([r[5](0)[2] for r in rows])
    score = np.sum(side*z)/np.sum(abs(z))
    ci = np.quantile(direct_score(side*z, *draws(w, 4000)), [.025, .975])
    at = [verify.time_id(r[3][0]) for r in rows]
    angle = [verify.scale(drifts[pairs[r[0]][0]]["bearing"]) for r in rows]
    rng = np.random.default_rng(1)
    pool = [[j for j, (t, b) in enumerate(zip(at, angle))
             if abs(t-s) > 4320 and abs(verify.delta(b-a)) < 2000] for s, a in zip(at, angle)]
    assert all(pool)
    selected = np.array([[p[rng.integers(len(p))] for p in pool] for _ in range(2000)])
    null = (z[selected]*side).sum(axis=1)/abs(z[selected]).sum(axis=1)
    tail = np.count_nonzero(abs(null-null.mean()) >= abs(score-null.mean()))
    print("S and week interval", *(f"{v:+.6f}" for v in (score, *ci)), "rank", tail+1, "/ 2001")
    expected = [-.020863, -.186002, .160692] if strict else [-.001757, -.161128, .165512]
    assert np.allclose([score, *ci], expected, atol=5.1e-7, rtol=0)
    assert tail+1 == (1374 if strict else 1806)
    if strict:
        ww, zz = zip(*[(r[1], r[-1]) for r in rows if r[-1] is not None])
        groups, order = draws(ww, 4000)
        means = (np.array(zz)@groups)[order].sum(1)/groups.sum(0)[order].sum(1)
        delta = [np.mean(zz), *np.quantile(means, [.025, .975])]
        assert len(zz) == 31 and np.allclose(delta, [-.059555, -.269874, .122614], atol=5.1e-7, rtol=0)
        print("Paired raw slope check", len(zz), *(f"{v:+.6f}" for v in delta))


def hits(values, book):
    parts = [direct_score(v, *book) for v in np.array_split(values, 40)]
    return np.quantile(np.vstack(parts), .025, axis=1) > 0


def simulate(rows, n):
    # Original order from the independent integer table reader.
    idx = [r[0] for r in rows]
    book = draws([r[1] for r in rows], 500)
    gen = np.random.default_rng(3626)
    expected = [(30, 31, 31), (202, 185, 222), (538, 514, 631), (834, 812, 899)]
    for share, truth in zip([0, .1, .2, .3], expected):
        sides, flags, errors = [], [], []
        for _ in range(1000):
            s = gen.choice([-1, 1], n)
            flag = gen.uniform(size=n) < share
            noise = np.zeros(n)
            noise[flag] = gen.standard_normal(flag.sum())
            sides.append(s[idx])
            flags.append(flag[idx])
            errors.append(noise[idx])
        a, b, c = [], [], []
        for row, side, take, eps in zip(rows, np.array(sides).T, np.array(flags).T, np.array(errors).T):
            full, tail = row[4:6]
            m, e, _ = full(0)
            delta = take*(side*abs(m)+e*eps-m)
            a.append(side*full(delta)[2])
            b.append(side*tail(delta)[2])
            later = tail(0)[2]
            c.append(side*np.where(take, np.clip(side*abs(later)+eps, -3, 3), later))
        f, p, z = [hits(np.array(arm).T, book) for arm in (a, b, c)]
        result = (int(f.sum()), int(p.sum()), int(z.sum()))
        print(share, "angular full, later, own-scale", *result)
        assert result == truth
        if share == .2:
            assert (sum(p & ~f), sum(f & ~p)) == (84, 108)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    folder = Path(sys.argv[1])
    verify.check_files(folder)
    pairs, drifts, grouped = verify.rebuild(folder)
    assert len(pairs) == 356
    for strict in (False, True):
        sample = list(rows_for(folder, pairs, grouped, strict))
        recorded(sample, pairs, drifts, strict)
        if not strict:
            simulate(sample, len(pairs))
    print("Independent roster, observations, other-day ranks and simulations agree.")
