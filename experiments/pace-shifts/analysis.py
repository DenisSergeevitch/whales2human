"""Hold #3198's draws fixed. Permute only their pairing across encounters."""
import csv
import gzip
import hashlib
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

DATA = Path(__file__).resolve().parents[1] / "coda-answer/scored/encounters.csv.gz"
SHA = "c27150c13db35ee8e17ea0756c1d3fc6e951b5781acfe2704a0e8caba6d2f863"
OUTCOMES = ("silent", "pace", "head", "course")
N = 999


def load():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == SHA
    with gzip.open(DATA, "rt", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    days = sorted({r["encounter"] for r in rows})
    assert len(rows) == 68250 and len(days) == 21
    data = np.zeros((21, N+1, 4, 2))
    for r in rows:
        j = (days.index(r["encounter"]), int(r["shift"]), OUTCOMES.index(r["outcome"]))
        assert data[j][1] == 0 and int(r["cases"]) > 0
        data[j] = float(r["sum"]), int(r["cases"])
    total, count = data.sum(axis=1).transpose(2, 0, 1)
    centre = total / np.maximum(count, 1)
    data[..., 0] -= data[..., 1] * centre[:, None, :]
    assert np.max(np.abs(data[..., 0].sum(axis=1))) < 1e-8
    return days, data


def absolute(x):
    return np.abs(x[..., 0]) / np.maximum(1, x[..., 1])


def holm(ranks):
    """Keep integer counts of rows out of 1000 throughout."""
    order = np.argsort(ranks, axis=-1, kind="stable")
    ordered = np.take_along_axis(ranks, order, axis=-1)
    step = np.maximum.accumulate(ordered * [4, 3, 2, 1], axis=-1)
    reverse = np.argsort(order, axis=-1)
    return np.take_along_axis(np.minimum(step, N+1), reverse, axis=-1)


def rank(truth, shifted):
    return 1 + (absolute(shifted) >= absolute(truth)[..., None, :] - 1e-12).sum(axis=-2)


def pair(matrix, maximize):
    """Find a permutation by matching cells of the desired kind first."""
    desired = matrix if maximize else ~matrix
    perm = maximum_bipartite_matching(csr_matrix(desired), perm_type="column")
    holes = np.flatnonzero(perm < 0)
    perm[holes] = np.setdiff1d(np.arange(len(perm)), perm)
    assert np.array_equal(np.sort(perm), np.arange(len(perm)))
    exact = int(matrix[np.arange(len(perm)), perm].sum())
    rows, cols = linear_sum_assignment(matrix, maximize=maximize)
    assert exact == matrix[rows, cols].sum()
    return exact, perm


def extremes(days, data):
    full = data.sum(axis=0)
    cutoff = absolute(full[0, 1]) - 1e-12
    print("block true_pace_cases / low then high: raw adjusted pace ranks, distance from identity")
    for day, block in zip(days, data):
        other = full[1:] - block[1:]
        matrix = absolute(other[:, None, 1] + block[None, 1:, 1]) >= cutoff
        counts = []
        for high in (False, True):
            n, perm = pair(matrix, high)
            shuffled = other + block[1:][perm]
            assert np.all(shuffled[..., 1] > 0)
            result = rank(full[0], shuffled)
            assert result[1] == n+1
            counts.extend([n+1, holm(result)[1], int(np.count_nonzero(perm != np.arange(N)))])
        print(day, int(block[0, 1, 1]), *counts)


def wilson(x, n):
    p, z = x/n, 1.96
    centre = p + z*z/(2*n)
    delta = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return [(centre + s*delta) / (1 + z*z/n) for s in (-1, 1)]


def randomise(days, data):
    rng = np.random.default_rng(319858)
    totals = data.sum(axis=0)
    samples = np.empty((5000, 1+len(days)), dtype=int)
    zeros = np.zeros((len(days)+1, 4), dtype=int)
    # In each batch, rows of a block move together across the four outcomes.
    for start in range(0, len(samples), 32):
        stop = min(start+32, len(samples))
        idx = np.array([[rng.permutation(N) for _ in days] for _ in range(stop-start)])
        moved = data[np.arange(len(days))[None, :, None], idx+1]
        shifted = moved.sum(axis=1)
        for j in range(len(days)+1):
            truth = totals[0] if not j else totals[0] - data[j-1, 0]
            trial = shifted if not j else shifted - moved[:, j-1]
            assert np.all(truth[:, 1] > 0)
            zeros[j] += (trial[..., 1] == 0).sum(axis=(0, 1))
            samples[start:stop, j] = holm(rank(truth, trial))[:, 1]

    print("omit original-adjusted / min q025 median q975 max mean / <=50 of 5000 / Wilson / zero rows s,p,h,c")
    for j, label in enumerate(["none", *days]):
        original = totals if not j else totals-data[j-1]
        before = holm(rank(original[0], original[1:]))[1]
        values = np.sort(samples[:, j])
        hits = int(np.sum(values <= 50))
        print(label, before, *values[[0, 124, 2499, 4874, -1]], f"{values.mean():.4f}",
              hits, *(f"{x:.6f}" for x in wilson(hits, len(values))), *zeros[j])


def run():
    days, data = load()
    full = data.sum(axis=0)
    raw = rank(full[0], full[1:])
    assert raw.tolist() == [523, 16, 234, 148]
    assert holm(raw).tolist() == [523, 64, 468, 444]
    print("outcome, cases, groups, raw and Holm / 1000, unsupported shifts")
    for j, name in enumerate(OUTCOMES):
        print(name, int(full[0, j, 1]), np.count_nonzero(data[:, 0, j, 1]),
              raw[j], holm(raw)[j], np.count_nonzero(full[1:, j, 1] == 0))
    extremes(days, data)
    randomise(days, data)


if __name__ == "__main__":
    run()
