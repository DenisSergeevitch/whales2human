"""Small analytic checks for the independent density calculation. No source rows."""
import json
import math
from pathlib import Path
from runpy import run_path

import numpy as np

check = run_path(str(Path(__file__).with_name("check.py")))
direction = check["direction"]
components = check["components"]
density = check["density"]
means = check["means"]

# Multiplying all intervals of one row by an arbitrary tempo factor cancels.
a, b = [1, 2, 3, 4], [1, 2, 6, 8]
assert direction(a, [0.125*t for t in a]) is None
assert direction(a, b) == [0, -1, 0]
assert direction([2*t for t in b], a) == [0, 1, 0]

# Build the expected components from the finite difference matrix.
D = np.diff(np.eye(4), axis=0)
raw = np.array([2, 0.5, 5, 7, 2, 11])
theta = np.log(raw)
noise = D @ np.diag(np.r_[1, raw[:3]]) @ D.T
cases = []
for model in range(5):
    mixture = list(components(model, theta))
    assert len(mixture) == (9 if model == 3 else 1)
    for index, cov in enumerate(mixture):
        increment = np.zeros((3, 3))
        if model == 1:
            increment[:] = raw[3]
        elif model in {2, 4}:
            increment = np.diag(raw[3:])
        elif model == 3:
            for j in divmod(index, 3):
                increment[j, j] += 3*raw[3+j]/2
        np.testing.assert_allclose(cov, noise + increment, rtol=1e-13, atol=1e-13)
    cases.append(mixture)
np.testing.assert_allclose(np.mean(cases[3], axis=0), cases[4][0])

# Forward-map direction y through a symmetric square root B of covariance.
# The relative density there must be ||B y||^3 / det(B).
directions = np.array([[1., 0., 0.], [.6, .8, 0.], [-2/3, 1/3, -2/3]])
units = {"x": directions[:2], "y": directions[2:]}
for group in cases:
    for cov in group:
        values, vectors = np.linalg.eigh(cov)
        B = (vectors*np.sqrt(values)) @ vectors.T
        mapped = directions @ B
        radii = np.linalg.norm(mapped, axis=1)
        mapped = mapped/radii[:, None]
        analytic = radii**3 / np.linalg.det(B)
        np.testing.assert_allclose(density(cov, mapped), analytic, rtol=1e-12)
        np.testing.assert_allclose(density(11*cov, -mapped), analytic, rtol=1e-12)
np.testing.assert_allclose(density(np.eye(3), directions), 1.)
params = [theta[:n] for n in [3, 4, 6, 6]]
scores = means(params, units)
assert set(scores) == set(units)
for date, subset in units.items():
    for k, mixtures in enumerate(cases):
        direct = []
        for u in subset:
            terms = [1/math.sqrt(np.linalg.det(s)*(u @ np.linalg.solve(s, u))**3) for s in mixtures]
            direct.append(math.log(sum(terms)/len(terms)))
        assert abs(scores[date][k] - sum(direct)/len(direct)) < 1e-12
print("direction cancellation, all 13 component matrices, mapped densities and unit means agree")

# Ensure missing, duplicated and corrupted forecasts cannot pass by accident.
mock = {(a, p): units for a in ("S02", "S01") for p in ("random", "order")}
records = []
for test, panel in mock:
    other = "S01" if test == "S02" else "S02"
    for withheld in ([None, *units] if panel == "random" else [None]):
        records.append(dict(train=test if withheld else other, test=test, panel=panel, held=withheld,
                            theta=[list(t) for t in params],
                            scores={d:list(s) for d, s in scores.items() if not withheld or d == withheld}))


def verify(rows, valid):
    try:
        check["compare"]("\n".join(map(json.dumps, rows)), mock)
    except ValueError:
        assert not valid
    else:
        assert valid


verify(records, True)
verify(records[1:], False)
verify(records + records[:1], False)
records[-1]["scores"]["y"][4] += 1.1e-7
verify(records, False)
records[-1]["scores"]["y"][4] = float("nan")
verify(records, False)
print("missing, duplicate, wrong and nonfinite records rejected")

# Each independent jump count is Binomial(2, 1/3). Check all 27 masses.
check["moments"](theta)
independent = list(check["independent"](theta))
assert len(independent) == 27
for m, weight in independent:
    c = (np.diag(m)-np.diag(noise))/(1.5*raw[3:])
    counts = np.rint(c).astype(int)
    np.testing.assert_allclose(c, counts, atol=1e-13)
    assert set(counts).issubset({0, 1, 2})
    assert weight == math.prod((4, 4, 1)[k] for k in counts)
    np.testing.assert_allclose(m, noise + np.diag(1.5*counts*raw[3:]))
new_scores = check["independent_means"]([theta, theta], units)
for day, subset in units.items():
    direct = []
    for u in subset:
        weighted = sum(w/math.sqrt(np.linalg.det(s)*(u @ np.linalg.solve(s, u))**3)
                       for s, w in independent)
        direct.append(math.log(weighted/729))
    np.testing.assert_allclose(new_scores[day], np.mean(direct), atol=1e-12)
print("27 weights, fourth moments and independent jump scores agree")
