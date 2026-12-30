"""Fit two joint forecasts with identical marginal probabilities."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def cells(p, q, odds):
    """Proportions in RM, R without M, NM, N without M, conditional on non-E."""
    # x(1 - p - q + x) = odds (p - x)(q - x). Rationalise the
    # smaller root so the expression behaves well near odds equal to one.
    b = 1 + (odds - 1) * (p + q)
    x = 2 * odds * p * q / (b + np.sqrt(b*b - 4 * (odds - 1) * odds * p * q))
    probs = np.stack((x, p - x, q - x, 1 - p - q + x), axis=-1)
    assert np.all(probs > 0)
    return probs


def six(margins, odds):
    """Cell order in cells(), followed by EM and E without M."""
    e, em, p, q = margins.T
    rest = (1-e[:, None]) * cells(p, q, odds)
    return np.column_stack((rest, e*em, e*(1-em)))


def logistic(x, y, train):
    """One ridge regression with an unpenalised intercept."""
    fit = x[train]
    target = y[train].astype(float)
    if not len(target) or target.min() == target.max():
        return np.full(len(x), (target.sum()+1) / (len(target)+2))
    mu, sd = fit.mean(0), fit.std(0)
    sd[np.ptp(fit, axis=0) == 0] = np.inf
    all_x = np.column_stack((np.ones(len(x)), (x-mu)/sd))
    design = all_x[train]

    def objective(w):
        z = design @ w
        cost = np.sum(np.logaddexp(0., z) - target*z) + 2 * (w[1:] @ w[1:])
        grad = design.T @ (expit(z) - target)
        grad[1:] += 4 * w[1:]
        return cost, grad

    fit = minimize(objective, np.zeros(design.shape[1]), method='L-BFGS-B',
                   jac=True, options=dict(ftol=1e-14, gtol=1e-9, maxiter=500))
    if not fit.success and np.max(np.abs(fit.jac)) > 1e-5:
        raise ArithmeticError(fit.message)
    return expit(all_x @ fit.x)


def fit_fold(x, category, moved, cue, train):
    """Category codes are 0 R, 1 N, 2 E. Training also determines the common odds."""
    e = category == 2
    m = np.column_stack([logistic(x, y, subset)
                         for y, subset in ((e, train), (moved, train & e),
                                          (category == 0, train & ~e),
                                          (moved, train & ~e))]).clip(.01, .99)
    base = train & ~e & ~cue
    p, q = m[base, 2:].T
    y = (2 * category + 1 - moved.astype(int))[base]
    idx = np.arange(len(y))
    choices = []
    for j in range(-12, 13):
        likelihood = cells(p, q, 2**(j/4))[idx, y]
        choices.append((-np.log(likelihood).sum(), abs(j), j))
    j = min(choices)[2]
    return m, 2**(j/4)
