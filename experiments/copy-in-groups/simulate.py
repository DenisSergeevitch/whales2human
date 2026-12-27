"""Fixed-table calibration. Use Python 3.11+ and NumPy 2.x."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from statistics import NormalDist
import sys
import numpy as np

spec = spec_from_file_location("exact", Path(__file__).with_name("exact.py"))
e = module_from_spec(spec)
spec.loader.exec_module(e)
N = 100_000
BATCH = 2_000
RNG = np.random.Generator(np.random.PCG64(27091443))


def interval(hits, family):
    p = hits/N
    z = NormalDist().inv_cdf(1-.025/family)
    center = p+z*z/(2*N)
    half = z*(p*(1-p)/N + (z/(2*N))**2)**.5
    return '/'.join(f'{v/(1+z*z/N):.5f}' for v in (center-half, center+half))


def describe(name, yes):
    hits = int(yes.sum())
    print(f"  {name:13} {hits:6} {hits/N:.5f} {interval(hits, 1)} {interval(hits, 100)}")


def partition(cases, mode):
    index, prev, ids = {}, {}, []
    for i, o in enumerate(cases):
        t = o['tag']
        if mode in ('20s', '60s'):
            last, run = prev.get(t, (-np.inf, 0))
            run += int(o['t'] - last > int(mode[:-1]))
            prev[t] = (o['t'], run)
            key = t, run
        elif mode == 'tag':
            key = t
        elif mode == 'iid':
            key = i
        else:
            key = o['grp']
        ids.append(index.setdefault(key, len(index)))
    return np.array(ids), len(index)


def design(cases, by_p):
    types = sorted({o[k] for k in ('H', 'X') for o in cases})
    blocks = []
    obs = 0
    for ix in e.buckets(range(len(cases)), lambda i:
                        (cases[i]['tag'], cases[i]['P'] if by_p else None)):
        x, h = (np.array([types.index(cases[i][v]) for i in ix]) for v in ('X', 'H'))
        f = np.bincount(h, minlength=len(types))/len(ix)
        obs += ((x == h)-f[x]).sum()
        blocks.append((ix, x, h, f))
    return blocks, obs


def simulate(cases, blocks, obs, mode, q, invert=False):
    ids, g = partition(cases, mode)
    scores, crossings = [], []
    for _ in range(N//BATCH):
        # Score before plants and change for each forced copy. Recompute
        # the X margin by subtracting the frequency of the new type.
        delta = np.empty((BATCH, len(cases)))
        base = np.zeros(BATCH)
        for ix, x, h, f in blocks:
            v = RNG.permuted(np.broadcast_to(h, (BATCH, len(ix))), axis=1)
            before = (x == v) - f[x]
            base += before.sum(axis=1)
            delta[:, ix] = 1 - f[v] - before
        if mode.startswith('beta'):
            k = int(mode[4:])
            rates = RNG.beta(q*k, (1-q)*k, (BATCH, g))
            on = RNG.random(delta.shape) < rates[:, ids]
        else:
            u = RNG.random((BATCH, g))
            on = (u < q)[:, ids]
        scores.append(base + (on*delta).sum(axis=1))
        if invert:
            # Couple the independent-row simulations at all q. The score
            # cannot decrease as more X are overwritten. Locate first exit.
            assert mode == 'iid' and np.min(delta) >= -1e-12
            order = u.argsort(axis=1)
            gain = np.take_along_axis(delta, order, axis=1).cumsum(axis=1)
            high = base[:, None]+gain > obs+1e-9
            first = np.take_along_axis(order, high.argmax(axis=1)[:, None], axis=1)
            at = np.take_along_axis(u, first, axis=1).ravel()
            at[~high.any(axis=1)] = np.inf
            at[base > obs+1e-9] = 0.
            crossings.append(at)
    scores = np.concatenate(scores)
    if invert:
        thresholds = np.sort(np.concatenate(crossings))
        assert (thresholds >= q).sum() == (scores <= obs+1e-9).sum()
        print("independent q boundary (empirical)", f"{thresholds[19*N//20-1]:.6f}")
    return scores, g


def table(cases, by_p, full):
    blocks, obs = design(cases, by_p)
    print("\nshuffle", "tag+P" if by_p else "tag", "n", len(cases), "observed", f"{obs:.6f}")
    train, _ = simulate(cases, blocks, obs, 'iid', .30, True)
    values, counts = np.unique(train.round(10), return_counts=True)
    cutoff = values[counts.cumsum() <= N//20][-1]
    print("independent cutoff", f"{cutoff:.10f}", "training mass", (train.round(10) <= cutoff).mean())
    print("  event           hits fraction Wilson95        Wilson95/100")
    models = ['iid', '20s', '60s', 'tag', 'beta9', 'beta3', 'beta1', 'group'] if full else ['iid', 'group']
    for mode in models:
        score, g = simulate(cases, blocks, obs, mode, .30)
        print(mode, "units", g, "q=.30")
        describe("<=observed", score <= obs+1e-9)
        describe("<=cutoff", score.round(10) <= cutoff)
    for q in (0., .10):
        score, _ = simulate(cases, blocks, obs, 'iid', q)
        describe(f"cut q={q:.2f}", score.round(10) <= cutoff)


if __name__ == '__main__':
    sample = e.select(sys.argv[1])
    fewer = e.thin(sample)
    for by_p in (True, False):
        table(sample, by_p, True)
        table(fewer, by_p, False)
