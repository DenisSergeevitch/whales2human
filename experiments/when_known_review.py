"""T-562 post hoc support, clustered intervals and model-based sensitivity."""
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.special import expit

ref = runpy.run_path(str(Path(__file__).with_name("when_known.py")))


def bootstrap(gains):
    # Each array holds the returns in one excerpt. Weight dates equally.
    records = defaultdict(list)
    for (tag, rec), v in sorted(gains.items()):
        records[tag].append(v)
    daily = [np.mean(np.concatenate(v)) for v in records.values()]
    d = len(daily)
    print("date means", dict(zip(records, map(float, daily))))
    print("first two share", sum(daily[:2])/sum(daily))
    dist = np.mean(list(product(daily, repeat=d)), axis=1)
    print("date percentile", np.quantile(dist, [.025, .975]))
    rng = np.random.default_rng(56201)
    draws = rng.integers(d, size=(50000, d))
    estimates = np.empty_like(draws, dtype=float)
    for j, pool in enumerate(records.values()):
        use = draws == j
        ids = rng.integers(len(pool), size=(use.sum(), len(pool)))
        estimates[use] = (np.array([sum(v) for v in pool])[ids].sum(axis=1)
                          / np.array([len(v) for v in pool])[ids].sum(axis=1))
    print("nested percentile", np.quantile(estimates.mean(axis=1), [.025, .975]))
    mass = {g:sum(map(len,v)) for g,v in records.items()}
    drop = sorted(gains, key=lambda k: -sum(gains[k])/mass[k[0]])[:3]
    left = defaultdict(list)
    for k, v in gains.items():
        if k not in drop:
            left[k[0]].extend(v)
    print("selected deletion", drop, "removed", sum(len(gains[k]) for k in drop),
          "remaining dates", len(left), "gain", np.mean([np.mean(v) for v in left.values()]))


def simulate(blocks, scale):
    # With shifts held fixed per excerpt, the full loss difference is
    # affine in the labels. Invariant steps cancel for every offset.
    rng = np.random.default_rng(56210+scale)
    wins = 0
    for _ in range(20):
        margin = np.zeros((500, 999))
        for fixed, effect, weight in blocks:
            y = rng.random((500,len(fixed))) < expit(fixed + scale*effect[0])
            logits = fixed + effect
            normal = np.logaddexp(0., logits)
            # Control loss minus actual loss in bits per equal-date return.
            loss = (normal.sum(axis=1) - y @ logits.T)*weight/np.log(2)
            diff = loss-loss[:, :1]
            draw = rng.integers(len(logits), size=margin.shape)
            margin += np.take_along_axis(diff, draw, axis=1)
        wins += np.sum((margin > 1e-12).sum(axis=1) >= 975)
    rate = wins/10000
    print("scale pass n rate MCSE", scale, wins, 10000, rate, np.sqrt(rate*(1-rate)/10000))


def extend(v):
    """Allow continued waiting. The 89th uncertain tick starts at 9.8 s."""
    tick = np.arange(10,99)
    now = v.first.start + tick*ref["STEP"]
    # Use only the unchanged previous gap, empty flag and history count.
    prior, absent = v.b[0,37:39]
    gap = abs(tick/10-prior*5)
    seen = np.searchsorted(v.first.marks, now)
    age = (now-np.asarray(v.first.marks)[seen-1])/ref["S"]
    b = np.column_stack((np.ones(len(tick)), np.eye(40)[tick*2//5,4:],
                         np.tile([prior,absent],(len(tick),1)),
                         np.minimum(4,gap),gap<.5,np.full(len(tick),v.b[0,41]),
                         seen/5,np.minimum(4,age)))
    return v._replace(now=now,b=b)


def stopped(trials, rows, other, totals, x, z, edges, w):
    # Precompute loss by possible first hit, ending with all survival.
    schedules = []
    for key, indices in sorted(rows.items()):
        records = ref["release"](other[key])
        releases = np.array([r for r,s,_ in records],dtype=int)
        delays = np.array([r-s for r,s,_ in records],dtype=int)
        pool = []
        for j in indices:
            v = extend(trials[j])
            a,b,_ = ref["design"]([v], other, "three", {})
            size = len(trials[j].now)
            original = slice(edges[j],edges[j+1])
            np.testing.assert_allclose(a[:size],x[original],rtol=0,atol=1e-12)
            np.testing.assert_array_equal(b[:size],z[original])
            if len(records)<2:
                continue
            fixed = a@w[:-7]
            effect = np.stack([ref["available"](v.now,releases,releases-np.roll(delays,k))
                               @ w[-7:] for k in range(len(records))])
            if not (effect!=effect[0]).any():
                continue
            logits = fixed+effect
            wait = np.cumsum(np.logaddexp(0.,logits), axis=1)
            losses = np.column_stack((wait-logits,wait[:,-1]))/np.log(2)
            delta = (losses-losses[0]).T/(len(totals)*totals[key[0]])
            pool.append((fixed,effect[0],delta))
        if pool:
            schedules.append(pool)
    for scale in (1,4,8):
        rng = np.random.default_rng(56220+scale)
        wins = 0
        for _ in range(20):
            margin = np.zeros((500,999))
            for pool in schedules:
                diffs = np.zeros((500,pool[0][2].shape[1]))
                for fixed, effect, delta in pool:
                    survival = np.cumprod(expit(-fixed-scale*effect))
                    first = np.searchsorted(1-survival, rng.random(500))
                    diffs += delta[first]
                draw = rng.integers(diffs.shape[1],size=margin.shape)
                margin += np.take_along_axis(diffs,draw,axis=1)
            wins += np.sum((margin>1e-12).sum(axis=1)>=975)
        rate = wins/10000
        print("stopped scale pass n rate MCSE", scale,wins,10000,rate,np.sqrt(rate*(1-rate)/10000))


def main(root):
    trials, other = ref["select"](*ref["read"](root))
    x,z,_ = ref["design"](trials, other, "three", {})
    size = [len(t.now) for t in trials]
    edges = np.r_[0,np.cumsum(size)]
    y = np.concatenate([v.next.start-v.now <= ref["STEP"] for v in trials]).astype(float)
    train = np.repeat([v.tag in ref["DEV"] for v in trials],size)
    full = np.column_stack((x,z))
    w = ref["fit"](full[train], y[train])
    baseline = x@ref["fit"](x[train], y[train])
    fixed = x@w[:-7]
    gain = ref["bits"](baseline,y)-ref["bits"](full@w,y)
    rows = defaultdict(list)
    totals = Counter()
    for j, v in enumerate(trials):
        if v.tag in ref["HIST"]:
            rows[v.tag,v.rec].append(j)
            totals[v.tag] += 1
    blocks, delays, by_rec = [], [], {}
    n, saved = np.zeros((2,2),int), np.zeros((2,2))
    for key,a in sorted(other.items()):
        if key[0] not in ref["HIST"]:
            continue
        records = ref["release"](a)
        delays.extend(r-s for r,s,_ in records)
        if key not in rows:
            continue
        idx = np.concatenate([np.arange(edges[j],edges[j+1]) for j in rows[key]])
        t = np.concatenate([trials[j].now for j in rows[key]])
        by_rec[key] = [gain[edges[j]:edges[j+1]].sum() for j in rows[key]]
        weight = 1/(len(totals)*totals[key[0]])
        r = np.array([e[0] for e in records],dtype=int)
        lag = np.array([e[0]-e[1] for e in records],dtype=int)
        variants = np.stack([ref["available"](t,r,r-np.roll(lag,i))
                             for i in range(max(1,len(r)))])
        np.testing.assert_array_equal(z[idx], variants[0])
        mutable = (variants != variants[0]).any(axis=(0,2))
        if mutable.any():
            blocks.append((fixed[idx][mutable], variants[:,mutable,:]@w[-7:], weight))
        for i,j in product((0,1), repeat=2):
            selected = idx[(mutable==i) & (y[idx]==j)]
            n[i,j] += len(selected)
            saved[i,j] += weight*gain[selected].sum()
    print("scored mutable excerpts", len(rows), len(blocks))
    print("delay n quartiles seconds", len(delays), np.quantile(delays,[.25,.5,.75])/ref["S"])
    print("rows fixed mutable, columns waiting hit", n)
    print("gain", saved, "total", saved.sum(), "fixed share", saved[0].sum()/saved.sum())
    print("fixed mutable", saved.sum(axis=1), "waiting hit", saved.sum(axis=0))
    bootstrap(by_rec)
    for scale in (1,4,8):
        simulate(blocks, scale)
    stopped(trials, rows, other, totals, x, z, edges, w)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
