"""Seven options per extra May 23 row, shared by every prefit model."""

from __future__ import annotations
import argparse
import itertools as it
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
import transfer as t

KEYS = ("own", "shift", "hard", "pooled")


def predictors(params):
    return np.array(
        [
            [0.0] * 5 + params["count"]["base"],
            params["count"]["full"],
            params["count"]["shift"],
            params["hard"]["full"],
            params["pooled"]["full"],
        ]
    )


def design(rows, group, durations, model):
    old = sorted(r.end for r in rows if r.role == "B")
    seq = sorted(r.clicks for r in rows if r.role == "A")
    ix, hits, vectors = [], [], []
    for o, length, event in group:
        for j, d in enumerate(durations):
            if d > length:
                break
            seen = t.visible(seq, o + d)
            count = t.features(seen, old, o, d, model, "count")
            shift = (
                t.features(
                    t.visible(seq, o + d - 10 * a.U),
                    old,
                    o - 10 * a.U,
                    d,
                    model,
                    "count",
                )[:5]
                + count[5:]
            )
            hard = t.features(seen, old, o, d, model, "hard")
            pooled = t.features(seen, old, o, d, model, "pooled")
            ix.append(j)
            hits.append(d == length and event)
            vectors.append((count, count, shift, hard, pooled))
    return np.asarray(ix, dtype=int), np.asarray(hits, dtype=bool), np.asarray(vectors)


def full_grid(fixed, extras, model, params):
    coef = predictors(params)
    scenarios = [a.scenarios(fixed[c], extras[c], a.OPTIONS) for c in sorted(fixed)]
    periods = sorted(
        {duration for v in scenarios for _, _, w in v for _, duration, ev in w if ev}
    )
    boxes = []
    for v in scenarios:
        n = np.zeros((len(v), len(periods)), dtype=int)
        z = np.zeros((*n.shape, len(coef)))
        num = np.zeros_like(z)
        for i, (_, rows, w) in enumerate(v):
            j, event, vec = design(rows, w, periods, model)
            if j.size:
                eta = np.einsum("ikd,kd->ik", vec, coef)
                np.add.at(n[i], j[event], 1)
                np.add.at(z[i], j, np.exp(eta))
                np.add.at(num[i], j[event], eta[event])
        boxes.append((n, z, num))
    out = {}
    switches = [j for j, v in enumerate(scenarios) if len(v) > 1]
    const = [
        sum(b[k][0] for j, b in enumerate(boxes) if j not in switches) for k in range(3)
    ]
    combos = it.product(*(range(len(scenarios[j])) for j in switches))
    for chunk in iter(lambda: list(it.islice(combos, 128)), []):
        n, z, num = [
            init + sum(boxes[j][k][list(col)] for j, col in zip(switches, zip(*chunk)))
            for k, init in enumerate(const)
        ]
        assert np.all(z[n > 0] > 0)
        counts = n.sum(axis=1)
        ll = (num - n[:, :, None] * np.log(np.where(z > 0, z, 1))).sum(axis=1) / counts[
            :, None
        ]
        differences = ll[:, 1:2] - ll[:, [0, 2, 3, 4]]
        for order, vals in zip(chunk, differences):
            key = tuple(
                val for j, h in zip(switches, order) for val in scenarios[j][h][0]
            )
            out[key] = vals
    assert len(out) == 7**5
    return out


def summarize(values):
    keys = list(values)
    arr = np.asarray(list(values.values()))
    worst = arr.min(axis=1)
    i = int(worst.argmin())
    failed = [k for k, v in zip(keys, worst) if v <= 0]
    return dict(
        states=len(keys),
        passes=int(sum(worst > 0)),
        bounds={k: [float(x.min()), float(x.max())] for k, x in zip(KEYS, arr.T)},
        worst=keys[i],
        smallest_failure=min(
            failed, key=lambda k: sum(c != "." for c in k), default=None
        ),
    )


def analysis(f, x, accepted, model, pr):
    results = full_grid(f, x, model, pr["weights"])
    plain = results[(".",) * 5]
    anchor = [pr["criteria"][a.DATE][k] for k in KEYS]
    assert np.allclose(plain, anchor, rtol=0, atol=1e-11)
    names = [r.name for i in sorted(x) for r in x[i]]
    groups = {}
    for name, cond in [
        ("all", lambda k: True),
        ("nonwearer_only", lambda k: all(c[0] != "B" for c in k)),
        (
            "approved_optional",
            lambda k: all(c == "." or label in accepted for label, c in zip(names, k)),
        ),
        (
            "approved_present",
            lambda k: all(
                (c != ".") == (label in accepted) for label, c in zip(names, k)
            ),
        ),
        ("one", lambda k: sum(c != "." for c in k) <= 1),
    ]:
        tab = {k: v for k, v in results.items() if cond(k)}
        groups[name] = {
            "grid": summarize(tab),
            "exact": summarize(
                {k: v for k, v in tab.items() if all(len(c) == 1 for c in k)}
            ),
        }
    return dict(
        order=names, unchanged=dict(zip(KEYS, map(float, plain))), groups=groups
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("data", "private", "gaps", "transfer"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    model = t.Estimate(g for d, g, z in t.inputs(args.gaps)["S19A"])
    out = analysis(
        *a.read_data(args.data, args.private),
        model,
        json.loads(args.transfer.read_text())["all"],
    )
    print(json.dumps(out, indent=2, allow_nan=False))
