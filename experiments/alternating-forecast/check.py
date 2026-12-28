"""One-clock and two-clock predictions. All times in milliseconds."""
import numpy as np

SHIFT = np.array([12., -9.])
BAND = .25
N = 512


def generate(seed, shared, difference, drift=None):
    rng = np.random.default_rng(seed)
    k = np.arange(52)
    period = rng.uniform(599, 601)
    slope = rng.uniform(-BAND, BAND) if difference is None else rng.choice([-1, 1])*difference
    if drift is not None:
        assert difference is None
        slope = drift
    jitter = rng.normal(0, 2, (2, 52))
    if difference is None:
        jitter[1] = jitter[0]
    times = period*k + np.array([0, 80])[:, None] + np.outer([0, slope], k) + jitter
    obs = times + rng.normal(0, 1, (2, 2, 52))
    obs[1] += SHIFT[:, None]
    coin = rng.random((2, 52))
    parity = (k + rng.integers(0, 2, (2, 1))) % 2
    if shared:
        coin[1], parity[1] = coin[0], parity[0]
    survives = rng.random(obs.shape) >= .15
    chosen = (parity[:, None, :] == np.arange(2)[None, :, None])
    return obs, coin, chosen, survives


def fit(paths):
    # Independent slopes and centred sums of squares.
    mx, my, ss, slope = [], [], [], []
    for k, t in paths:
        dx = k - k.mean()
        mx.append(k.mean())
        my.append(t.mean())
        ss.append(dx @ dx)
        slope.append((dx @ (t-t.mean())) / ss[-1])
    delta = np.clip(slope[1]-slope[0], -BAND, BAND)
    common = np.average([slope[0], slope[1]-delta], weights=ss)
    rates = np.array([[common, common+delta], slope])
    return np.array(my)-rates*mx, rates


def matrix_fit(paths):
    # Enumerate both edges of the feasible strip and the free optimum.
    p = np.repeat([0., 1.], [len(x) for x, _ in paths])
    k = np.concatenate([x for x, _ in paths])
    t = np.concatenate([y for _, y in paths])
    x = np.column_stack((1-p, p, k*(1-p), k*p))
    free = np.linalg.lstsq(x, t, rcond=None)[0]
    cand = []
    if abs(free[3]-free[2]) <= BAND:
        cand.append(free)
    for delta in (-BAND, BAND):
        z = np.column_stack((1-p, p, k))
        a, b, r = np.linalg.lstsq(z, t-delta*p*k, rcond=None)[0]
        cand.append(np.array([a, b, r, r+delta]))
    best = min(cand, key=lambda v: np.linalg.norm(t-x@v))
    both = np.stack([best, free])
    return both[:, :2], both[:, 2:]


def score(coeff, future, offsets):
    origins, rates = coeff
    err = np.zeros(2)
    for j, (k, t) in enumerate(future):
        pred = origins[:, j, None] + rates[:, j, None]*k + offsets[j]
        err += np.abs(pred-t).mean(axis=1)/2
    gain = err[0]-err[1]
    return int(gain > 1)-int(gain < -1), err


def trial(data, q):
    obs, coin, chosen, survives = data
    mask = survives & (chosen | (coin[:, None, :] >= q))
    blocks = []
    for r, sl in enumerate((slice(None, 40), slice(40, None))):
        rows = []
        for j in (0, 1):
            stamps = obs[r, j, sl][mask[r, j, sl]]
            if len(stamps) < (4 if r == 0 else 2):
                return None
            slots = np.rint((stamps-r*SHIFT[j])/600)
            if len(np.unique(slots)) != len(slots):
                raise ValueError("slot collision")
            rows.append((slots, stamps))
        blocks.append(rows)
    training, future = blocks
    model, alt = fit(training), matrix_fit(training)
    if np.max(np.abs(np.asarray(model)-np.asarray(alt))) > 1e-6:
        raise ValueError("fit")
    # Reconstruct the underlying grid across holes, including the extrapolation.
    k = np.arange(52)
    direct, reflected = model[0][0, :, None] + model[1][0, :, None]*k
    if not (np.diff(direct).min() > 0 and (reflected > direct).all()
            and np.abs(np.diff(reflected-direct)).max() < BAND+1e-7):
        raise ValueError("infeasible path")
    decisions = []
    for shift in (SHIFT, SHIFT[::-1]):
        call, loss = score(model, future, shift)
        again, other = score(alt, future, shift)
        if call != again or max(abs(loss-other)) > 1e-6:
            raise ValueError("prediction disagreement")
        decisions.extend([call, *loss])
    return decisions


def main():
    print("mask truth q split n one two abstain missed loss1 loss2 swapped-one swapped-two swapped-loss1 swapped-loss2")
    for shared in (True, False):
        for diff in (None, 0., .5, 2.):
            cases = [generate(167000+s, shared, diff) for s in range(N)]
            for q in (0., .25, .5, .75, 1.):
                rows = [trial(d, q) for d in cases]
                if trial(tuple(a.copy() for a in cases[0]), q) != rows[0]:
                    raise ValueError("same observations got different decisions")
                for split, subset in (("all", rows), ("first", rows[:N//2]), ("last", rows[N//2:])):
                    good = np.asarray([r for r in subset if r is not None])
                    if len(good) == 0:
                        print(shared, diff, q, split, "no support")
                        continue
                    a, b, c, x, y, z = good.T
                    n = len(subset)
                    missed = n-(a == 1).sum() if diff is not None else "-"
                    print("shared" if shared else "separate",
                          "one" if diff is None else f"two-{diff:g}", q, split,
                          len(a), (a == -1).sum(), (a == 1).sum(), n-np.count_nonzero(a), missed,
                          f"{b.mean():.4f}", f"{c.mean():.4f}", (x == -1).sum(), (x == 1).sum(),
                          f"{y.mean():.4f}", f"{z.mean():.4f}")


def review():
    """One simulated source with shared jitter at specified reflection slopes."""
    print("drift_ms_per_cycle q supported false_splits")
    for drift in (.25, .4, .5):
        cases = [generate(167000+s, True, None, drift) for s in range(N)]
        for q in (0., 1.):
            rows = [r for d in cases if (r := trial(d, q)) is not None]
            print(drift, q, len(rows), sum(row[0] == 1 for row in rows))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--review"]:
        review()
    else:
        main()
