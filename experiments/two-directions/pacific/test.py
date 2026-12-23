"""Portable timing-only forecast. Arguments: repository root and data root."""

import sys
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent / "ade")]
import gather
import online
import predict as sc


def reduce(rows):
    take = [0, 1, 2, 3, 7, 8, 9, 10, 19, 20, 25, 26, 31]
    out = [
        dict(r, x=r["x"][take])
        for r in rows
        if r["c"] is not None and r["ok"] and not r["risky"]
    ]
    for r in out:
        assert r["x"][-1] == (r["xa"] + r["xc"]) / 2
    return out


def estimates(train, test):
    y, e, x, a, c = sc.arrays(train)
    _, _, z, u, v = sc.arrays(test)
    assert x.shape[1] == z.shape[1] == 13
    w = sc.weights(e)
    b, i = sc.fit(x[:, :8], y, w)
    own = z[:, :8] @ b + i
    b, i = sc.fit(x, y, w)
    r = y - x @ b - i
    s = z @ b + i
    slope = np.array([sc.offset(q, r, w) for q in (a - c, a, c)])
    return np.column_stack(
        [np.zeros(len(s)), own, s, s + (u - v) * slope[0], s + u * slope[1], s + v * slope[2]]
    ), slope


def validate(name, test, train=None):
    y, e, x, a, c = sc.arrays(test)
    cross = train is None
    if cross:
        p = np.empty((len(y), 6))
        betas = []
        for k in sorted(set(e)):
            p[e == k], b = estimates(
                [r for r in test if r["event"] != k], [r for r in test if r["event"] == k]
            )
            betas.append(b[0])
        print(name, "beta range", min(betas), max(betas))
    else:
        p, b = estimates(train, test)
        print(name, "beta", b)
    loss = abs(p - y[:, None])

    def report(key, mask):
        w = sc.weights(e[mask]) / mask.sum()
        m = w @ loss[mask]
        print(
            name,
            key,
            mask.sum(),
            "mae",
            m.round(8),
            "gain",
            round(m[2] - m[3], 9),
            "rms",
            np.sqrt(w @ (loss[mask] ** 2)).round(8),
        )

    report("all", np.ones(len(y), bool))
    for k in sorted(set(e)):
        report(k, e == k)
    if "2017-07-31" in e:
        report("3days", e != "2017-07-31")
    if cross:
        return
    gains = []
    for k in sorted(set(e)):
        sub = e == k
        gains.append(
            [
                np.mean(loss[sub, 2] - abs(y[sub] - p[sub, 2] - sgn * (p[sub, 3] - p[sub, 2])))
                for sgn in [1, -1]
            ]
        )
    perms = np.array(list(product(*gains))).mean(axis=1)
    print(
        name,
        "exchanges beaten",
        sum(perms < perms[0] - 1e-14),
        len(perms),
        "range",
        min(perms),
        max(perms),
    )


if __name__ == "__main__":
    repo, data = map(Path, sys.argv[1:3])
    allrows = gather.gather(repo, data / "S08K", True)
    test = [r for r in allrows if "/" not in r["file"]]
    mix = [r for r in allrows if "/" in r["file"]]
    train = reduce(sc.win["build"](data / "ade", True))
    assert len(train) == 1046 and len(test) == 137
    validate("transfer", test, train)
    validate("Atlantic", train)
    validate("Hawaii", test)
    validate("disjoint", list(gather.disjoint(test)), train)
    biggest = Counter(r["event"] for r in train).most_common(1)[0][0]
    validate("omit", test, [r for r in train if r["event"] != biggest])
    for sub in ["strict", "loose", "all"]:
        validate("mix-" + sub, [r for r in mix if sub == "all" or r[sub + "ok"]], train)
    other = reduce(online.build(data / "ade"))
    assert len(other) == 1959
    validate("past", test, other)
