"""Prospective Brier precision conditional on the observed feature library."""
import argparse
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from scipy.special import ndtr, stdtrit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import TARGET, before_stop, fit, read, write

GRID = [48, 96, 192, 384, 768, 1536, 3072]
SEED = 621221


@dataclass(frozen=True)
class Regime:
    visits: int
    loss: float
    keep: float
    group_var: float
    visit_var: float
    rate: float = 4.
    settle: float = .25
    burst: int = 4
    homogeneous: bool = False
    mix: str = "equal"
    same_profile: bool = False
    selective: bool = False
    coupled: bool = False


REGIMES = [Regime(1, .05, .85, 0, 0), Regime(2, .20, .60, .20, .20)]


def variants(r):
    return {
        "main": r,
        "slow": replace(r, rate=2.),
        "steady": replace(r, homogeneous=True),
        "no_setup": replace(r, settle=0.),
        "long_run": replace(r, burst=32),
        "shared_profile": replace(r, same_profile=True),
        "row_mix": replace(r, mix="pooled"),
        "omit_largest": replace(r, mix="061b"),
        "omit_single": replace(r, mix="119b"),
        "screen": r,
        "selective": replace(r, selective=True),
        "no_latent": replace(r, group_var=0., visit_var=0.),
        "separate": replace(r, visits=1),
    }


def laws(p, mix, compact):
    out = {"neutral": p.mid, "truth_b": p.b, "truth_a": p.a}
    levels = [.001, TARGET] if compact else [.0005, .001, .0025, TARGET, .0075]
    for delta in levels:
        q, _ = p.tilt(delta, mix)
        if q is not None:
            out[str(delta)] = q
    cap = p.mean(p.diff > 0, mix)
    if cap >= TARGET:
        out["mixture"] = p.mid + TARGET/cap*((p.diff > 0)-p.mid)
    if mix != "equal":
        out["same_tilt"] = p.tilt(TARGET)[0]
    return out


def sample(rng, n, hours, h, p, r):
    """Flatten a batch of studies, each ordered by group, visit and retained pair."""
    visits = n*(hours//h)
    g = r.visits
    cv2 = p.cv2
    if r.coupled:
        # Post hoc sensitivity. Draw uniformly including the empty date.
        assert not r.same_profile and r.mix == "equal"
        counts_by_date = p.counts
        chosen = rng.integers(len(counts_by_date), size=visits)
        rate = counts_by_date[chosen]/counts_by_date.mean()
        profile = (np.cumsum(counts_by_date > 0)-1)[chosen]
    else:
        rate = np.ones(visits) if r.homogeneous else rng.gamma(1/cv2, cv2, visits)
    # Poisson thinning. Whole losses never become zero-gain observations.
    counts = rng.poisson(r.rate*(h-r.settle)*r.keep*rate)
    counts[rng.random(visits) < r.loss] = 0
    index = np.repeat(np.arange(visits), counts)
    within = np.arange(len(index)) - (np.cumsum(counts)-counts)[index]
    blocks = (within % r.burst == 0)
    # Each profile is one contiguous part of the chronologically sorted panel.
    first = np.r_[0, 1+np.flatnonzero(p.tag[1:] != p.tag[:-1])]
    size = np.diff(np.r_[first, len(p.y)])
    prob = size*np.array(p.weights(r.mix))[first]
    assert abs(prob.sum()-1.) < 1e-12
    mult = g if r.same_profile else 1
    if not r.coupled:
        profile = rng.choice(len(size), visits//mult, p=prob)
    block_day = profile[index[blocks]//mult]
    start = rng.integers(size[block_day])
    number = np.cumsum(blocks)-1
    day = block_day[number]
    row = first[day] + (start[number]+within % r.burst) % size[day]
    if r.group_var or r.visit_var:
        z = (np.sqrt(r.group_var)*rng.normal(size=visits//g)[index//g]
             + np.sqrt(r.visit_var)*rng.normal(size=visits)[index]
             + np.sqrt(1-r.group_var-r.visit_var)*rng.normal(size=len(index)))
        u = ndtr(z)
    else:
        u = rng.random(len(index))
    return counts, index, row, u


def sums(x, n, g, ends):
    # Sum group quantities over each fixed budget, without peeking at scores.
    return x.reshape(n, -1, g).sum(axis=2).cumsum(axis=1)[:, ends]


def support(index, rows, p, nv, n, r, ends):
    g = r.visits
    count = np.bincount(index, minlength=nv)
    fast = np.bincount(index, p.cue[rows], minlength=nv)
    visits = (count > 0).reshape(-1, g).sum(axis=1)
    both = (fast.reshape(-1, g).sum(axis=1) > 0) & ((count-fast).reshape(-1, g).sum(axis=1) > 0)
    ten = (count.reshape(-1, g).max(axis=1) >= 10)
    K = sums(visits > 0, n, 1, ends)
    N = sums(count, n, g, ends)
    quick = sums(fast, n, g, ends)
    enough = (sums(ten, n, 1, ends) >= 5) & (quick >= 10) & (N-quick >= 10)
    output = dict(groups=K, visits=sums(visits, n, 1, ends), pairs=N, quick=quick,
                  mixed=sums(both, n, 1, ends), supported=(K >= 12) & enough)
    return output, np.maximum(count, 1), np.maximum(visits, 1)


def statistics(index, values, y, design, n, g, ends):
    metrics, c, v = design
    total = np.bincount(index, values, minlength=len(c))
    per_group = (total/c).reshape(-1, g).sum(axis=1)/v
    K = np.maximum(1, metrics["groups"])
    avg = sums(per_group, n, 1, ends)/K
    ss = sums(per_group**2, n, 1, ends)-K*avg**2
    se = np.sqrt(np.maximum(ss, 0)/(K*np.maximum(1, K-1)))
    # Deliberately naive row-mean benchmark using the same support check.
    N = np.maximum(1, metrics["pairs"])
    pooled = sums(total, n, g, ends)/N
    sq = np.bincount(index, values**2, minlength=len(c))
    var = np.maximum(0, sums(sq, n, g, ends)-N*pooled**2)
    row_se = np.sqrt(var/(N*np.maximum(1, N-1)))
    events = sums(np.bincount(index, y, minlength=len(c)), n, g, ends)
    return dict(**metrics, avg=avg, se=se, pooled=pooled, row_se=row_se, events=events)


def experiment(p, r, h, grid, draws, stream, compact=False, batch=64, keys=None, custom=None):
    g = r.visits
    assert all(hours % (h*g) == 0 for hours in grid)
    ends = np.array(grid)//(h*g)-1
    rng = np.random.default_rng(np.random.SeedSequence([SEED, *stream]))
    qs = laws(p, r.mix, compact) if custom is None else custom
    if keys is not None:
        qs = {key: qs[key] for key in keys}
    results = {key: [] for key in qs}
    for start in range(0, draws, batch):
        n = min(batch, draws-start)
        c, index, row, u = sample(rng, n, max(grid), h, p, r)
        if not r.selective:
            design = support(index, row, p, len(c), n, r, ends)
        else:
            keep = rng.random(len(row)) < .5
        # Binary score at y=0 plus the increment on y=1.
        move = 2*p.diff[row]
        shift = -move*p.mid[row]
        for name, q in qs.items():
            y = u < q[row]
            val = shift+move*y
            if r.selective:
                ok = keep | ~y
                design = support(index[ok], row[ok], p, len(c), n, r, ends)
                block = statistics(index[ok], val[ok], y[ok], design, n, g, ends)
            else:
                block = statistics(index, val, y, design, n, g, ends)
            results[name].append(block)
    return {name: {key: np.concatenate([m[key] for m in values]) for key in values[0]}
            for name, values in results.items()}


def wilson(x):
    n = len(x)
    if not n:
        return 0., 1.
    z = 1.95996398454
    p = x.mean()
    r = z*np.sqrt(p*(1-p)*n+z*z/4)
    return ((n*p+z*z/2-r)/(n+z*z), (n*p+z*z/2+r)/(n+z*z))


def summarize(p, r, h, grid, sim, compact=False, critical=None):
    qs = laws(p, r.mix, compact)
    max_n = int(max(z["pairs"].max() for z in sim.values()))
    t = stdtrit(np.maximum(1, np.arange(max_n+1)-1), .975)
    for key, data in sim.items():
        for j, hours in enumerate(grid):
            x = {k: v[:, j] for k, v in data.items()}
            k, n, ok = x["groups"], x["pairs"], x["supported"]
            crit = t[k] if critical is None else critical
            lo, hi = x["avg"]-crit*x["se"], x["avg"]+crit*x["se"]
            above = (lo > 0) & ok
            below = (hi < 0) & ok
            exclude = (hi < TARGET) & ok
            row_reject = (abs(x["pooled"]) > t[n]*x["row_se"]) & ok
            pos_l, pos_u = wilson(above)
            ex_l, ex_u = wilson(exclude)
            neg_l, neg_u = wilson((above | below)[ok])
            row = dict(hours=hours, length=h, law=key, draws=len(ok),
                       attempted=hours//h, independent=hours//(h*r.visits),
                       delta=p.mean(qs[key], r.mix), quick_b_risk=p.weights(r.mix)@qs[key],
                       support=ok.mean(), mean_estimate=x["avg"][k > 0].mean(),
                       mean_se=x["se"][k >= 12].mean() if (k >= 12).any() else np.nan,
                       quick_a_share=x["quick"].sum()/n.sum(), quick_b_share=x["events"].sum()/n.sum(),
                       above_zero=above.mean(), positive_lo=pos_l, positive_hi=pos_u,
                       below_zero=below.mean(), exclude_useful=exclude.mean(),
                       exclude_lo=ex_l, exclude_hi=ex_u, exceed_useful=((lo > TARGET) & ok).mean(),
                       reject_zero=(above | below).mean(), size_upper=neg_u, size_lower=neg_l,
                       conditional=(above | below)[ok].mean() if ok.any() else np.nan,
                       only_group_floor=((lo > 0) & (k >= 12)).mean(), naive=row_reject.mean())
            for unit in ("groups", "visits", "pairs", "quick", "mixed"):
                vals = x[unit]
                row[unit+"_mean"] = vals.mean()
                for quant, v in zip(("p10", "p50", "p90"), np.quantile(vals, [.1, .5, .9])):
                    row[unit+"_"+quant] = v
            yield row


def simulate(agents, regime, h, variant, grid, draws, stream, compact=False, critical=None):
    r = variants(REGIMES[regime])[variant]
    p = agents[variant == "screen"]
    results = experiment(p, r, h, grid, draws, stream, compact)
    return [dict(regime=regime, variant=variant, **row)
            for row in summarize(p, r, h, grid, results, compact, critical)]


def screen(agents, regime, h, draws):
    rows = simulate(agents, regime, h, "main", GRID, draws, [1, regime, h])
    return rows


def candidates(rows):
    by = {(r["law"], r["hours"]): r for r in rows}
    return [hours for hours in GRID if ("0.005", hours) in by
            and by["neutral", hours]["size_upper"] <= .06
            and by["neutral", hours]["exclude_lo"] >= .8
            and by["0.005", hours]["positive_lo"] >= .8]


def panels(root):
    _, pairs = read(root)
    return fit(pairs), fit([x for x in pairs if before_stop(x)])


def run(args):
    agents = panels(args.inputs)
    regime, h = args.regime, args.hours
    if args.stage == "screen":
        rows = screen(agents, regime, h, args.draws or 12000)
    elif args.stage == "verify":
        with (args.out/f"screen-{regime}-{h}.csv").open() as f:
            import csv
            rows = [{k: v if k in ("law", "variant") else float(v) for k,v in x.items()}
                    for x in csv.DictReader(f)]
        passing = candidates(rows)
        grid = sorted(set([192, passing[0] if passing else GRID[-1]]))
        rows = simulate(agents, regime, h, "main", grid, args.draws or 40000, [2, regime, h])
    else:
        rows = []
        for code, name in enumerate(variants(REGIMES[regime])):
            if name == "main" or (regime == 0 and name in ("shared_profile", "no_latent", "separate")):
                continue
            rows.extend(simulate(agents, regime, h, name, [192], args.draws or 12000,
                                 [3, regime, h, code], True))
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out/f"{args.stage}-{regime}-{h}.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("stage", choices=["screen", "verify", "stress"])
    parser.add_argument("regime", type=int, choices=[0, 1])
    parser.add_argument("hours", type=int, choices=[1, 2, 4])
    parser.add_argument("--draws", type=int)
    run(parser.parse_args())
