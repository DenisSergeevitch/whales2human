"""Synthetic effort for the capped-wait endpoint. Independent social groups."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from math import sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
from matching import table

# visits per group, whole visit survival, pair retention, non-ties, shared fraction
SCENARIOS = {"opt": (1, .95, .85, .30, .20), "con": (2, .80, .60, .20, .60)}
BUDGETS = [96, 192, 384, 768, 1536, 3072]
LAWS = ["main", "slow", "setup", "uneven", "selection", "archive", "cluster", "reverse"]
MAGS = np.array([.129275, .546325, .9904833])  # three observed absolute differences


def sample(rng, n, groups, hours, regime, delta, law):
    m, survive, retain, nt, shared = SCENARIOS[regime]
    live = hours-(.5 if law == "setup" else .25)
    lam = retain*live*(.5 if law == "slow" else 1)
    rates = rng.exponential(lam, (n, groups))
    magn = MAGS.mean() if law == "archive" else .75
    prob = (1+delta/(nt*magn))/2
    if prob > 1+1e-12:
        raise ValueError("target above the law's maximum")
    prob = min(prob, 1.)
    if law == "uneven":
        assert delta == 0
        prob = 1/3  # +1 with probability 1/3, -.5 with probability 2/3
    chance = (1-shared)*prob+shared*(rng.random(rates.shape) < prob)
    if law == "cluster":
        assert regime == "con"
        nt = .60*(rng.random(rates.shape) < 1/3)
        chance = .20*prob+.80*(rng.random(rates.shape) < prob)
    raw, sq, count, info = np.zeros((4, n))
    score = np.zeros_like(rates)
    defended = np.zeros_like(score)
    original = np.zeros_like(score)
    active = np.zeros_like(rates, dtype=np.int8)
    for _ in range(m):
        # Conditional gamma-Poisson yield, after independent per-pair thinning.
        size = rng.poisson(rates)*(rng.random(rates.shape) < survive)
        unequal = rng.binomial(size, nt)
        pos = rng.binomial(unequal, chance)
        neg = unequal-pos
        total = size.copy() if law in {"selection", "reverse"} else size
        if law in {"selection", "reverse"}:
            lost = rng.binomial(neg if law == "selection" else pos, .5)
            if law == "selection":
                neg -= lost
            else:
                pos -= lost
            unequal -= lost
            size -= lost
        if law == "archive":
            def arm(k):
                small = rng.binomial(k, 1/3)
                medium = rng.binomial(k-small, .5)
                counts = [small, medium, k-small-medium]
                return tuple(sum(w*v**j for w, v in zip(counts, MAGS)) for j in (1, 2))
            pa, pa2 = arm(pos)
            pb, pb2 = arm(neg)
            outcome, squares = pa-pb, pa2+pb2
        else:
            hi_pos, hi_neg = (pos, 0) if law == "uneven" else (
                rng.binomial(pos, .5), rng.binomial(neg, .5))
            outcome = .5*(pos-neg+hi_pos-hi_neg)
            squares = .25*(unequal+3*(hi_pos+hi_neg))
        if law in {"selection", "reverse"}:
            # Impute -2 when claiming a positive contrast and +2 when ruling
            # out .10. The original denominator must be observable for this.
            worst = -2 if law == "selection" else 2
            defended += (outcome+worst*lost)/np.maximum(total, 1)
            original += (total > 0)
        raw += outcome.sum(1)
        sq += squares.sum(1)
        count += size.sum(1)
        info += unequal.sum(1)
        score += outcome/np.maximum(size, 1)
        active += (size > 0)
    score /= np.maximum(active, 1)
    guard = np.zeros(n, bool)
    if law in {"selection", "reverse"}:
        defended /= np.maximum(original, 1)
        test = defended if law == "selection" else (.10-defended)*(original > 0)
        guard = np.log1p(.45*test).sum(1) >= np.log(20)
    return score, (active > 0).sum(1), count, info, raw, sq, guard


def interval(n, total, ss, cutoff):
    m = total/np.maximum(n, 1)
    se = np.sqrt(np.maximum(ss-m*total, 0)/np.maximum(n*(n-1), 1))
    radius = np.where(se > 1e-10, cutoff*se, np.inf)
    return m, m-radius, m+radius


def wilson(k, n):
    if n < 1:
        return np.nan, np.nan
    z, p = 1.95996398454, k/n
    a = (p+.5*z*z/n)/(1+z*z/n)
    b = z*sqrt((p*(1-p)+.25*z*z/n)/n)/(1+z*z/n)
    return a-b, a+b


def flips(rng, score, draws=999):
    # Monte Carlo one-sided randomization of whole groups. Ignore zero groups.
    values = []
    for row in score:
        x = row[np.abs(row) > 1e-12]
        if len(x) < 5:
            values.append(False)
            continue
        signs = 2*rng.integers(0, 2, (draws, len(x)), dtype=np.int8)-1
        above = ((signs*x).sum(1) >= x.sum()-1e-10).sum()
        values.append((1+above)/(draws+1) <= .05)
    return np.array(values)


def study(job):
    law, regime, budget, hours, delta, trials, seed = job
    groups = budget//(hours*SCENARIOS[regime][0])
    rng = np.random.default_rng([seed, LAWS.index(law), int(regime == "con"), budget, hours, round(delta*1e6)])
    cfg = dict(law=law, regime=regime, budget=budget, hours=hours, attempts=budget//hours,
               groups=groups, delta=delta, trials=trials, seed=seed)
    if law == "archive" and delta > SCENARIOS[regime][3]*MAGS.mean():
        return {**cfg, "status": "unreachable"}
    tab = t.ppf(.95, np.maximum(1, np.arange(12*budget+1)-1))
    batches = []
    step = max(32, 140000//groups)
    for j in range(0, trials, step):
        x, n, count, info, raw, sq, guard = sample(rng, min(step, trials-j), groups, hours, regime, delta, law)
        ok = (n >= 5) & (count >= 10)
        m, lo, hi = interval(n, x.sum(1), (x*x).sum(1), tab[n])
        _, naive, _ = interval(count, raw, sq, tab[count.astype(int)])
        if seed >= 50105:
            # Product over active groups. A noncontributing group has x=0,
            # indistinguishable from a tie here, so subtract its log factor.
            gain = np.log1p(.45*x).sum(1) >= np.log(20)
            small = np.log1p(.45*(.1-x)).sum(1)-(groups-n)*np.log1p(.045) >= np.log(20)
        else:
            gain = small = np.zeros_like(ok)
        direction = flips(rng, x) if seed == 50102 else np.zeros_like(ok)
        batches.append(np.stack((n, count, info, (abs(x)>1e-12).sum(1), ok, m,
                                 lo > 0, hi < .1, m > .1, lo > .1, naive > 0, direction, gain, small, guard)))
    n, count, info, nonzero, ok, m, detect, exclude, point, certify, naive, flip, gain, small, guard = np.hstack(batches)
    ok = ok.astype(bool)
    result = dict(**cfg, status="run", active_med=np.median(n), pairs_med=np.median(count),
                  unequal_med=np.median(info), active_mean=n.mean(), pairs_mean=count.mean(),
                  support=ok.mean(), five_nonzero=(nonzero>=5).mean(), mean_supported=m[ok].mean(),
                  sd_supported=m[ok].std(ddof=1))
    for label, success in (("detect", detect), ("exclude", exclude), ("point", point),
                           ("certify", certify), ("naive", naive), ("flip", flip)):
        k = int(success[ok].sum())
        if label == "flip" and seed != 50102:
            result[label] = ""
            continue
        result[label] = k/trials
        if label in ("detect", "exclude", "naive", "flip"):
            result[label+"_cond"] = k/ok.sum()
        if label in ("detect", "exclude"):
            result[label+"_lo"] = wilson(k, trials)[0]
            result[label+"_cond_hi"] = wilson(k, ok.sum())[1]
    if seed >= 50105:
        result["imputed_error"] = guard[ok].sum()/trials if law in {"selection", "reverse"} else ""
        for label, success in (("positive", gain), ("small", small)):
            k = int(success[ok].sum())
            result[label] = k/trials
            result[label+"_lo"] = wilson(k, trials)[0]
            result[label+"_cond_hi"] = wilson(k, ok.sum())[1]
    return result


def jobs(mode):
    if mode == "primary":
        return product(["main"], SCENARIOS, BUDGETS, [1, 2, 4], [0, .05, .10, .15], [20000], [50101])
    if mode == "flip":
        return product(["main"], SCENARIOS, [96, 384], [1, 2, 4], [0, .10], [2500], [50102])
    if mode == "verify":
        return product(["main"], SCENARIOS, [384, 768, 1536, 3072], [1, 2, 4], [0, .10], [50000], [50103])
    if mode == "validation":
        return (j for j in product(["main", "cluster"], SCENARIOS, [384, 768, 1536], [1, 2, 4],
                                   [0, .10], [50000], [50106])
                if j[0] == "main" or j[1] == "con")
    if mode == "missing":
        return (j for j in product(["slow", "setup", "archive", "uneven", "selection", "reverse"],
                                   SCENARIOS, [768], [1, 2, 4], [0, .10], [20000], [50107])
                if (j[0] not in ("selection", "uneven", "reverse")
                    or j[4] == (.10 if j[0] == "reverse" else 0)))
    if mode == "bounded":
        return (j for j in product(["main", "cluster"], SCENARIOS, BUDGETS, [1, 2, 4],
                                   [0, .10], [20000], [50105])
                if j[0] == "main" or j[1] == "con")
    if mode == "stress":
        return (j for j in product(LAWS[1:6], SCENARIOS, [384, 768], [1, 2, 4],
                                   [0, .10, .15], [20000], [50104])
                if j[0] not in ("selection", "uneven") or j[4] == 0)
    raise ValueError(mode)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["primary", "flip", "stress", "verify", "bounded", "validation", "missing"])
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(study, jobs(args.mode)))
    table(args.out/(args.mode+".csv"), results)
    print(args.mode, len(results), "scenarios")
