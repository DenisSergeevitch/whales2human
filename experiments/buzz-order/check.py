"""Rebuild T-1180 from the alternate T-368 reader, going forward from A."""
import csv
import hashlib
import itertools
import runpy
import sys
from collections import Counter
from pathlib import Path

import numpy as np


directory, report = map(Path, sys.argv[1:])
parent = Path(__file__).resolve().parents[1] / "buzz-direction"
for filename, digest in runpy.run_path(str(parent / "score.py"))["FILES"]:
    if hashlib.sha256((directory / filename).read_bytes()).hexdigest() != digest:
        raise ValueError(filename)
reader = runpy.run_path(str(parent / "check.py"))
tags = reader["records"](directory)
samples = [s.split() for s in reader["SAMPLES"]]


def rebuild(groups, shift, audit=None):
    data = {}
    for names in groups:
        for a, b in itertools.permutations(names, 2):
            src, dst = tags[a], tags[b]
            for j, time in enumerate(src.t):
                i = reader["first"](dst, time + shift + 90)
                if not (j >= 4 and 5 <= i < len(dst.t) and dst.z[i] >= 20):
                    continue
                u, v = slice(j-4, j+1), slice(i-5, i)
                if not (all(src.u[u]) and all(dst.u[v]) and dst.u[i]):
                    continue
                az, ast, flags = src.z[u], src.s[u], src.x[u]
                bz, bst, marks = dst.z[v], dst.s[v], dst.x[v]
                z, y = dst.z[i], dst.x[i]
                if not np.isfinite([*az, *ast, *flags, *bz, *bst, *marks, z, y]).all():
                    continue
                lag = round(dst.t[i] - time - shift - 60, 1)
                assert 30 <= lag < 90
                key = (b, int(dst.row[i]), a, int(src.row[j]))
                if audit is not None:
                    prior = np.searchsorted(dst.t + 60, time + shift + 1e-5, side="right") - 1
                    audit[key] = (lag, dst.x[prior], int(not marks[-2:].any()))
                data[key] = [sum(marks), marks[-2], marks[-1], z, z-bz[0], z-bz[-1],
                             bst[-1], sum(bst)/5, lag, abs(z-az[-1]), ast[-1], sum(ast)/5,
                             az[-1], az[-1]-az[0], az[-1]-az[-2], sum(flags[:-1]), flags[-2],
                             *flags, y]
    return data


def sigmoid(logits):
    return 1/(1+np.exp(-logits))


def model(train, columns, target):
    # Weighted least squares with penalty rows, as in the T-547 recount.
    counts = Counter(key[:2] for key in train)
    w = np.array([1/counts[key[:2]] for key in train])
    d = np.array(list(train.values()))
    x, y = d[:, :columns], d[:, target]
    center = np.average(x, axis=0, weights=w)
    scale = np.sqrt(np.average((x-center)**2, axis=0, weights=w))

    def design(v):
        return np.column_stack([np.ones(len(v)), (v[:, :columns]-center)/scale])

    a = design(d)
    penalty = np.eye(columns, columns+1, k=1)*np.sqrt(10)
    eta = np.zeros(len(a))
    for _ in range(60):
        p = sigmoid(eta)
        var = p*(1-p)
        z, s = eta + (y-p)/var, np.sqrt(w*var)
        beta = np.linalg.lstsq(np.vstack([a*s[:, None], penalty]), np.r_[s*z, np.zeros(columns)],
                               rcond=None)[0]
        if np.max(abs(a @ beta - eta)) < 1e-10:
            return lambda v: design(v) @ beta
        eta = a @ beta
    raise ArithmeticError("Independent fit failed")


train = rebuild(samples[:3], 0)
own, joint, expected = model(train, 8, -1), model(train, 17, -1), model(train, 17, -2)
with report.open(encoding="utf-8-sig", newline="") as stream:
    rows = list(csv.DictReader(stream))
assert set(int(r["offset"]) for r in rows) == {0, -15, 15}
orders = np.array(list(itertools.permutations(range(5))))
for shift in (0, -15, 15):
    audit = {}
    tests = rebuild(samples[3:], shift, audit)
    subset = [r for r in rows if int(r["offset"]) == shift]
    keys = [(r["b"], int(r["br"]), r["a"], int(r["ar"])) for r in subset]
    assert len(keys) == len(tests) and set(keys) == set(tests)
    checks = np.array([[r[name] for name in ("lag", "pre", "clear")] for r in subset], dtype=float)
    np.testing.assert_allclose(checks, [audit[key] for key in keys], rtol=0, atol=1e-9)
    data = np.array([tests[key] for key in keys])
    flags, y = data[:, 17:22], data[:, -1]
    h, c = own(data), sigmoid(joint(data))
    # Enumerate all 5! orders, including repeats, rebuilding q's two inputs.
    mix = []
    for order in orders:
        v = data.copy()
        f = flags[:, order]
        v[:, 15], v[:, 16] = f[:, :4].sum(axis=1), f[:, -2]
        mix.append(sigmoid(h + np.log(1.5)*(f[:, -1]-sigmoid(expected(v)))))
    mix = np.array(mix)
    d, rev, m = mix[0], mix[-1], np.mean(mix, axis=0)

    def loss(p):
        return -np.log(np.where(y, p, 1-p))

    gain = loss(m)-loss(d)
    slope = np.where(y, d/m-1, (1-d)/(1-m)-1)
    rebuilt = np.column_stack([flags.sum(axis=1), flags[:, -1], y, sigmoid(h), c, d, rev, m,
                               loss(mix).mean(axis=0), gain, slope, loss(sigmoid(h)), loss(c),
                               loss(d), loss(rev), loss(m)])
    fields = "k x y h c d rev m random_loss gain slope h_loss c_loss d_loss rev_loss m_loss".split()
    observed = np.array([[r[name] for name in fields] for r in subset], dtype=float)
    np.testing.assert_allclose(rebuilt, observed, rtol=0, atol=1e-9)
    means = []
    for names in samples[3:]:
        ids = [i for i, key in enumerate(keys) if key[0] in names]
        assert all(subset[i]["group"] == names[-1][:3] for i in ids)
        means.append([metric[ids].mean() for metric in (loss(d), loss(m), gain, slope)])
    print("verified", shift, len(keys), "max error", abs(rebuilt-observed).max(),
          "equal pair D/M/gain/slope", *np.mean(means, axis=0))
