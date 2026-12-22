"""Fixed-hour operating characteristics. See plan.md and addendum.md."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import t

SEED = 50261221
Z = 1.959963984540054
STUDENT = t.ppf(.975, np.maximum(1, np.arange(2001)-1))
GAUSS = [*range(24,481,24), 600,720,960,1200,1440,1920]
BOUNDS = [24,48,72,96,120,144,192,240,288,384,480,576,768]
TESTS = ["main", "tau_cross", "moment", "flat_rate", "no_settle", "slow", "t5", "select"]
REGIMES = ["optimistic","conservative"]


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def envelope(out, cal):
    # Stratified empirical spacings. Within each Unit, weight dates equally.
    days = read(out/"dates.csv")
    freq = Counter(r["unit"] for r in days)
    prob = {r["tag"]:1/(len(freq)*freq[r["unit"]]*int(r["n"])) for r in days}
    cases = read(out/"paired.csv")
    w = np.array([prob[r["tag"]] for r in cases])
    c = np.array([float(r["ceiling"]) for r in cases])
    assert np.isclose(w.sum(), 1) and np.isclose(w @ c, cal["unit_ceiling"])
    return c, np.cumsum(w)/w.sum(), w @ c, w @ (c*c)


def wilson(p, n):
    mid = p + Z*Z/(2*n)
    radius = Z*np.sqrt(p*(1-p)/n + Z*Z/(4*n*n))
    return (mid-radius)/(1+Z*Z/n), (mid+radius)/(1+Z*Z/n)


def interval(d, n):
    # Nonempty encounters -> equally weighted group means -> group t interval.
    ok = n > 0
    k = ok.sum(axis=2)
    groups = k > 0
    g = groups.sum(axis=1)
    averages = (d*ok).sum(axis=2)/np.maximum(k,1)
    center = averages.sum(axis=1)/np.maximum(g,1)
    ss = (((averages-center[:,None])*groups)**2).sum(axis=1)
    half = STUDENT[g]*np.sqrt(ss/np.maximum(g*(g-1),1))
    return center, half, g


def gaussian(rng, shape, n, cons, tau, var, check):
    f = .5 if cons else 0.
    latent = tau*(np.sqrt(f)*rng.normal(size=shape[:2]+(1,))
                  + np.sqrt(1-f)*rng.normal(size=shape))
    if check == "select":
        # Informative whole-encounter loss, contrary to the primary assumption.
        n *= (rng.random(shape) < np.where(latent < 0, .2, .8))
    cycles, rem = divmod(n, 4)
    group_cov = .20*(12*cycles + rem*(rem-1)) if cons else 0.
    error = (rng.standard_t(5, size=shape)*np.sqrt(.6) if check == "t5"
             else rng.normal(size=shape))
    d = latent + error*np.sqrt(var*(n+group_cov))/np.maximum(n,1)
    return d


def bounded(rng, shape, n, cons, env, shifts):
    vals, cuts, mean, _ = env
    total = int(n.sum())
    c = vals[np.searchsorted(cuts, rng.random(total))]
    # All uniforms are marginally U(0,1); sharing induces sign dependence.
    u = rng.random(total)
    if cons:
        enc_u = np.where(rng.random(shape)<np.sqrt(.5),
                         rng.random(shape[:2]+(1,)), rng.random(shape))
        u = np.where(rng.random(total)<.70, np.repeat(enc_u.ravel(), n.ravel()), u)
    starts = np.r_[0,np.cumsum(n.ravel())]
    for mu in shifts:
        assert abs(mu) <= mean
        sign = 2*(u < .5*(1+mu/mean)).astype(float) - 1
        sums = np.r_[0.,np.cumsum(c*sign)]
        d = np.diff(sums[starts]).reshape(shape)/np.maximum(n,1)
        yield d


def simulate(cal, env, kind, regime, hours, length, check="main", verify=False):
    reps = 40000 if verify else 12000
    cons = regime == "conservative"
    bounded_case = kind == "bounded"
    tau = max(cal["upper_Q"], 2.5) if (cons != (check == "tau_cross")) else 0.
    if check == "moment":
        tau = cal["tau"]
    cv2 = 0. if check == "flat_rate" else cal["rate_cv2"]
    rate = 2 if check == "slow" else 4
    settle = 0 if check == "no_settle" else .25
    keep, loss, m = (.60, .20, 2) if cons else (.85, .05, 1)
    mean_n = (length-settle)*rate*keep
    attempts = hours//length
    assert attempts*length == hours and attempts % m == 0
    shifts = [0,1,2.5] if bounded_case else [0,1,2.5,5,7.5]
    idx = [SEED, int(bounded_case), int(cons), hours, length, TESTS.index(check), int(verify)]
    rng = np.random.default_rng(idx)
    values = []
    for start in range(0, reps, 500):
        shape = (min(reps-start,500), attempts//m, m)
        rate_draw = mean_n*rng.gamma(1/cv2,cv2,shape) if cv2 else mean_n
        n = rng.poisson(rate_draw, size=shape)
        if check != "select":
            n *= rng.random(shape) >= loss
        if bounded_case:
            gains = bounded(rng, shape, n, cons, env, shifts)
            var0 = env[3]
        else:
            d = gaussian(rng, shape, n, cons, tau, cal["within_var"], check)
            gains = (d+mu for mu in shifts)
            var0 = cal["within_var"] + tau*tau
        episodes = n.sum(axis=(1,2))
        cols = [(n>0).sum(axis=(1,2)), episodes]
        for i, score in enumerate(gains):
            center, half, g = interval(score,n)
            if not i:
                z0 = (score*n).sum(axis=(1,2))/np.sqrt(np.maximum(episodes,1)*var0)
                cols.extend([g,z0])
            cols.extend([center,half])
        values.append(np.column_stack(cols))
    data = np.vstack(values).T
    encounters, episodes, g, z0 = data[:4]
    valid = g >= 10
    meta = dict(model=kind, regime=regime, check=check, stage="verify" if verify else "grid",
                hours=hours, length=length, attempts=attempts, planned_groups=attempts//m,
                reps=reps, tau0=.70*env[2]*int(cons) if bounded_case else tau,
                cv=cv2**.5, seed=".".join(map(str,idx)))
    for var, arr in [("groups",g),("encounters",encounters),("episodes",episodes)]:
        meta[var+"_mean"] = arr.mean()
        for pct, value in zip([10,50,90],np.percentile(arr,[10,50,90],method="inverted_cdf")):
            meta[var+str(pct)] = int(value)
    meta["abstain"] = 1-valid.mean()
    meta["naive_null"] = ((abs(z0)>Z)&valid).mean()
    rows = []
    for i, mu in enumerate(shifts):
        center, half = data[4+2*i:6+2*i]
        lo, hi = center-half, center+half
        record = dict(meta, delta=mu, avg=center[valid].mean() if valid.any() else "",
                      empirical_sd=center[valid].std(ddof=1) if valid.sum()>1 else "",
                      median_halfwidth=np.median(half[valid]) if valid.any() else "")
        flags = dict(positive=lo>0, negative=hi<0, exclude5=hi<5, confirm5=lo>5,
                     small_positive=(lo>0)&(hi<5), neither=(lo<=0)&(hi>=5),
                     outside_truth=(lo>mu)|(hi<mu))
        for key, flag in flags.items():
            p = (valid&flag).mean()
            record[key] = p
            record[key+"_lo"],record[key+"_hi"] = wilson(p, reps)
        record["conditional_error"] = flags["outside_truth"][valid].mean() if valid.any() else ""
        rows.append(record)
    return rows


def summary(rows):
    null = rows[0]
    alt = rows[2 if null["model"]=="bounded" else 3]
    keys = list(null)[:list(null).index("delta")]
    return dict({k:null[k] for k in keys}, detect_at=alt["delta"],
                detect=alt["positive"], detect_lo=alt["positive_lo"],
                exclude5_null=null["exclude5"], exclude_lo=null["exclude5_lo"],
                false_two=null["outside_truth"], false_hi=null["outside_truth_hi"],
                false_up=null["positive"], conditional_error=null["conditional_error"],
                passes=int(alt["positive_lo"]>=.80 and null["exclude5_lo"]>=.80
                           and null["outside_truth_hi"]<=.06))


def main(out):
    cal = json.loads((out/"calibration.json").read_text())
    env = envelope(out, cal)
    print("Envelope first & second moments", env[2:])
    full, selected, grid, checks = [], [], [], []
    for kind, points in [("gaussian",GAUSS),("bounded",BOUNDS)]:
        for regime in REGIMES:
            for length in (1,2,4):
                pick = None
                for hours in points:
                    rows = simulate(cal,env,kind,regime,hours,length)
                    full.extend(rows)
                    row = summary(rows)
                    grid.append(row)
                    if row["passes"] and pick is None:
                        pick = hours
                    if hours >= 96 and pick is not None:
                        break
                if pick is None:
                    print("No passing grid cell",kind,regime,length)
                    continue
                fresh = simulate(cal,env,kind,regime,pick,length,verify=True)
                full.extend(fresh)
                sel = summary(fresh)
                selected.append(sel)
                print(kind,regime,length,pick,sel["passes"],sel["detect"],sel["false_two"],flush=True)
        save(out/"scenarios.csv",full)
        save(out/"thresholds.csv",selected)
        save(out/"grid.csv",grid)
    for regime in REGIMES:
        for length in (1,2,4):
            for check in TESTS[1:]:
                checks.extend(simulate(cal,env,"gaussian",regime,96,length,check))
    save(out/"sensitivity.csv",checks)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
