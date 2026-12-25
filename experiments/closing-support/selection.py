"""Post hoc stress. What if group effect varies with the shared yield rate?"""
from functools import cache
from itertools import combinations
from math import comb, exp, log, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad
from scipy.stats import binom

sys.path.insert(0, str(Path(__file__).resolve().parent))
from summary import SCENARIOS, moments, table


@cache
def composition(regime, hours):
    m, q, keep, _, _ = SCENARIOS[regime]
    lam = (hours-.25)*keep
    g = 768//(hours*m)

    def joint(t):
        # Probability of contributing AND having a latent rate above t.
        inactive = sum(comb(m, j)*q**j*(1-q)**(m-j)*exp(-(1+j*lam)*t)/(1+j*lam)
                       for j in range(m+1))
        integrand = lambda r: exp(-r)*(1-(1-q+q*exp(-lam*r))**m)
        value = exp(-t)-inactive
        assert abs(quad(integrand, t, np.inf, epsabs=1e-12, epsrel=1e-12)[0]-value) < 1e-11
        return value

    p = joint(0)
    k = np.arange(1, g+1)
    prob = binom.pmf(k, g, p)
    return p, joint(log(2))/p, (prob/k).sum()/prob.sum()


def exact(regime, hours, d):
    # Half the social groups have +d, the other half -d. Both have
    # the same conditional pair variance and shared sign covariance.
    m = SCENARIOS[regime][0]
    p, b, inv = composition(regime, hours)
    rate, _, coeff = moments(regime, hours, d)
    assert abs(rate-p) < 1e-12
    within = coeff*p/(m*hours)
    bias = d*(2*b-1)
    variance = inv*(within+d*d-bias*bias)
    return bias, variance, variance+bias*bias


def simulate(regime, h, d):
    # Independently draw actual indexed pairs and sharing indicators.
    m, q, c, u, s = SCENARIOS[regime]
    rng = np.random.default_rng([998, 314159, h, m])
    groups = 768//(m*h)
    means = []
    for _ in range(40):
        trials = 250
        rates = rng.exponential(size=trials*groups)
        p = .5+d*np.where(rates > log(2), 1, -1)/(1.5*u)
        common = rng.random(len(p)) < p
        active = np.zeros(len(p))
        total = np.zeros(len(p))
        for _ in range(m):
            counts = rng.poisson((h-.25)*rates*c)*(rng.random(len(p)) < q)
            k = np.repeat(np.arange(len(p)), counts)
            plus = np.where(rng.random(k.size) < s, common[k], rng.random(k.size) < p[k])
            val = (2*plus-1)*rng.choice([.5, 1.], k.size)*(rng.random(k.size) < u)
            total += np.bincount(k, weights=val, minlength=len(p))/np.maximum(1, counts)
            active += counts > 0
        a = (active > 0).reshape(trials, groups).sum(1)
        z = (total/np.maximum(1, active)).reshape(trials, groups).sum(1)
        means.extend(z[a > 0]/a[a > 0])
    z = 1000*np.array(means)
    bias, var, mse = exact(regime, h, d)
    assert abs(z.mean()-1000*bias) < 4*z.std()/sqrt(len(z))
    assert abs(z.std()-1000*sqrt(var)) < .04*1000*sqrt(var)
    return z.mean(), z.std(), np.sqrt((z*z).mean())


def main(out):
    rows, cuts = [], []
    for regime in SCENARIOS:
        lines = {}
        for h in (1, 2, 4):
            p, b, _ = composition(regime, h)
            bias, var, mse = exact(regime, h, .1)
            mu, sd, rms = simulate(regime, h, .1)
            a = exact(regime, h, 0)[2]
            slope = (mse-a)/.01
            lines[h] = a, slope
            for d in (.025, .075, .15):
                assert abs(a+slope*d*d-exact(regime, h, d)[2]) < 1e-12
            rows.append(dict(regime=regime, hours=h, active=round(p, 8), high_share=round(b, 8),
                             zero_high=round(1000*bias, 4), zero_low=round(-1000*bias, 4),
                             hundred_high=round(50+100*b, 4), hundred_low=round(150-100*b, 4),
                             sd_ms=round(1000*sqrt(var), 4), rmse_ms=round(1000*sqrt(mse), 4),
                             mc_bias=round(mu, 4), mc_sd=round(sd, 4), mc_rmse=round(rms, 4),
                             intercept_ms2=round(1e6*a, 8), slope=round(slope, 10)))
        for h, k in combinations(lines, 2):
            a, b = lines[h]
            c, e = lines[k]
            d = sqrt((c-a)/(b-e))
            y = exact(regime, h, d)[2]
            assert abs(y-exact(regime, k, d)[2]) < 1e-12
            best = min(exact(regime, t, d)[2] for t in lines)
            cuts.append(dict(regime=regime, shorter=h, longer=k, d_ms=round(1000*d, 4),
                             feasible=int(d <= .15), best_at_crossing=int(y-best < 1e-12)))
    table(out/"selection.csv", rows)
    table(out/"selection-cuts.csv", cuts)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
