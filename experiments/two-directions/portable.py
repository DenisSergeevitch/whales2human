"""Refit from group summaries. Only the 16 S08K tables are read from outside this tree."""

import json
import sys
from itertools import islice, product
from math import factorial
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from composition import compositions, gather


def recover(groups):
    sizes = np.array([g["n"] for g in groups])
    mean = np.array([g["mean"] for g in groups])
    upper = np.array([g["upper"] for g in groups])
    cov = np.empty((len(groups), 15, 15))
    j, k = np.triu_indices(15)
    cov[:, j, k] = cov[:, k, j] = upper
    return sizes, mean, cov


def fit(data, multiplicity, n):
    _, means, cov = data
    weight = multiplicity / multiplicity.sum(axis=1, keepdims=True)
    mu = weight @ means
    # Total covariance, centred before summing for nearly constant columns.
    diff = means[None, :, :] - mu[:, None, :]
    v = np.einsum("bg,gij->bij", weight, cov) + np.einsum("bg,bgi,bgj->bij", weight, diff, diff)

    def solve(p):
        gram = v[:, :p, :p].copy()
        d = np.arange(p)
        variance = gram[:, d, d]
        gram[:, d, d] += (10 / n) * np.where(variance < 1e-16, 1, variance)
        b = np.linalg.solve(gram, v[:, :p, 13, None]).squeeze(-1)
        return b, mu[:, 13] - (mu[:, :p] * b).sum(1)

    b, i = solve(13)
    top = v[:, 13, 14] - (b * v[:, :13, 14]).sum(1)
    bot = 1.05 * (v[:, 14, 14] + mu[:, 14] ** 2)
    slope = np.divide(top, bot, out=np.zeros_like(top), where=bot > 0)
    return solve(8), (b, i), slope


def costs(model, rows, swap=False):
    x = np.stack([r["x"] for r in rows])
    delta = np.array([r["xa"] - r["xc"] for r in rows])
    y = np.array([r["target"] for r in rows])
    e = np.array([r["event"] for r in rows])
    day = np.array([(e == k) / (e == k).sum() for k in sorted(set(e))])
    own, scene, beta = model

    def apply(pair):
        b, i = pair
        return b @ x[:, : b.shape[1]].T + i[:, None]

    s = apply(scene)
    u = beta[:, None] * delta

    def score(p):
        return abs(p - y) @ day.T

    a = score(s)
    b = score(s + u)
    if swap:
        gains = list(product(*np.stack([a[0] - b[0], a[0] - score(s - u)[0]], axis=1)))
        print(
            "sign swaps beaten",
            sum(np.mean(g) < np.mean(gains[0]) - 1e-14 for g in gains),
            len(gains),
        )
    return day @ abs(y), score(apply(own)), a, b


def replay(data, real, mix):
    sizes = data[0]
    n = int(sizes.sum())
    g = len(sizes)
    print("sizes", sizes, "total", n)
    model = fit(data, np.ones((1, g)), n)
    print("slope", model[2][0])
    samples = [
        ("real", real),
        ("disjoint", list(gather.disjoint(real))),
    ]
    if mix is not None:
        samples += [
            ("strict", [r for r in mix if r["strictok"]]),
            ("loose", [r for r in mix if r["looseok"]]),
        ]
    for name, sample in samples:
        h, o, a, b = costs(model, sample, name == "real")
        print(
            name,
            len(sample),
            "carry own scene update",
            np.round([h.mean(), o.mean(), a.mean(), b.mean()], 9),
            "daily gain",
            (a - b)[0].round(9),
        )
    for k in range(g):
        omit = np.ones((1, g))
        omit[0, k] = 0
        _, _, a, b = costs(fit(data, omit, n - sizes[k]), real)
        print("omit group", k + 1, "size", sizes[k], "gain", round((a - b).mean(), 9))
    facts = np.array([factorial(i) for i in range(g + 1)])
    iterator = compositions(g, g)
    total = np.zeros(4, dtype=np.int64)
    count = 0
    while chunk := list(islice(iterator, 1024)):
        m = np.array(chunk)
        count += len(m)
        model = fit(data, m, n)
        h, o, a, b = costs(model, real)
        daily = a - b
        good = daily.min(1) > 1e-12
        joint = (
            good
            & (model[2] > 1e-12)
            & (h.mean() - b.mean(1) > 1e-12)
            & ((o - b).mean(1) > 1e-12)
        )
        copies = facts[g] // facts[m].prod(1)
        total += copies @ np.column_stack(
            [np.ones(len(m), bool), daily.mean(1) > 1e-12, good, joint]
        )
    assert total[0] == g**g
    print("improving draws / all ordered draws", total[1], total[0])
    print(
        "compositions",
        count,
        "mass improving mean, all days, joint",
        (total[1:] / total[0]).round(7),
    )
    return int(total[1]), int(total[0])


if __name__ == "__main__":
    repo, folder = map(Path, sys.argv[1:])
    rows = gather.gather(repo, folder, True)
    real = [r for r in rows if "/" not in r["file"]]
    mix = [r for r in rows if "/" in r["file"]]
    assert len(real) == 137 and sum(r["strictok"] for r in mix) == 74
    for name, groups in json.loads((here / "moments.json").read_text()).items():
        print(name, flush=True)
        replay(recover(groups), real, mix)
