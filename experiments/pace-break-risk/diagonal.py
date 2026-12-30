"""Optional diagonal search. The independent check needs only NumPy."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax


def optimize(q, diagonals=None):
    n = len(q)
    def obj(d, temp):
        vals, vecs = np.linalg.eigh(q-np.diag(d))
        if temp:
            g = temp*logsumexp(vals/temp)
            grad = vecs**2 @ softmax(vals/temp)
        else:
            g = vals[-1]
            grad = vecs[:, -1]**2
        return d.sum()+n*g, 1-n*grad
    d = np.zeros(n)
    for temp in (0., .001, .0001, .00001, .000001):
        result = minimize(obj, d, args=(temp,), jac=True, method='L-BFGS-B',
                          options={'maxiter': 300 if temp else 500, 'ftol': 1.e-13})
        d = result.x
        # This shift alone ensures feasibility, even after early termination.
        gap = np.linalg.eigvalsh(q-np.diag(d))[-1]
        if diagonals is not None:
            diagonals.append(d+gap)
        yield d.sum()+n*gap+1.e-6


def find_diagonal(q):
    diagonals = []
    values = list(optimize(q, diagonals))
    best = diagonals[np.argmin(values)]
    rounded = np.ceil((best + 1.e-6)*1.e7)/1.e7
    np.linalg.cholesky(np.diag(rounded) - q)
    return rounded
