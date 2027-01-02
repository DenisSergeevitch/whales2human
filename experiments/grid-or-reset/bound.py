"""Hindsight envelope for all bounded attractions toward old and reset ticks."""

import runpy
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

g = runpy.run_path(str(Path(__file__).with_name("grid.py")))


def ranks(cs, old):
    vals = []
    for c in cs:
        width = c.pa + c.pb
        for center in g["T"]:
            r = (2 * (int(center) + (c.a if old else 0))) % width
            vals.append(Fraction(min(r, width - r), width))
    lookup = {a: i for i, a in enumerate(sorted(set(vals)))}
    return np.array([lookup[x] for x in vals]).reshape(-1, 32)


def solve(pr, y, w, orders):
    # s are added log2 offsets; each derivative is an observed-minus-expected mass.
    seen = np.zeros_like(pr)
    seen[np.arange(len(y)), y] = 1.0

    def obj(s):
        q = pr * np.exp2(s)
        norm = q.sum(1)
        gain = w @ (s[np.arange(len(y)), y] - np.log2(norm))
        return gain, w[:, None] * (seen - q / norm[:, None])

    atoms = []
    coeff = np.empty(0)

    def value(t):
        return np.einsum("i,ijk->jk", t, mask)

    def fit(t):
        val, delta = obj(value(t))
        return -val, -np.einsum("ijk,jk->i", mask, delta)

    for iteration in range(81):
        offset = value(coeff) if atoms else np.zeros_like(pr)
        gain, resid = obj(offset)
        slopes = []
        for grid in orders:
            mass = np.bincount(grid.ravel(), weights=resid.ravel()).cumsum()
            slopes.append((float(mass.max()), int(mass.argmax())))
        j = max(range(len(orders)), key=lambda i: slopes[i][0])
        peak, threshold = slopes[j]
        upper = gain + 4 * max(0, peak) - (offset * resid).sum()
        if upper < gain - 1e-10 or not np.isfinite(upper):
            raise ValueError("invalid tangent")
        if upper - gain <= 1e-5 or iteration == 80:
            return gain, upper, iteration, offset, list(zip(atoms, coeff, strict=True))
        atom = (j, threshold)
        if atom not in atoms:
            atoms.append(atom)
            coeff = np.r_[coeff, 0.0]
        mask = np.stack([orders[k] <= h for k, h in atoms]).astype(float)
        result = minimize(
            fit,
            coeff,
            method="SLSQP",
            jac=True,
            bounds=[(0.0, 4.0)] * len(coeff),
            constraints=[
                {
                    "type": "ineq",
                    "fun": lambda u: 4 - u.sum(),
                    "jac": lambda u: -np.ones_like(u),
                }
            ],
            options={"ftol": 1e-13, "maxiter": 500},
        )
        if not result.success:
            raise ValueError(result.message)
        coeff = np.maximum(result.x, 0.0)
        coeff *= 4 / max(4, coeff.sum())
    raise RuntimeError("unreachable")


def samples(groups, tail):
    v = []
    weights = []
    for group in groups:
        counts = Counter(f.day for f in group)
        if not counts:
            raise ValueError("empty panel")
        weights.extend(1 / (len(groups) * len(counts) * counts[f.day]) for f in group)
        v.extend(group)
    return (
        v,
        np.array(weights),
        np.stack([g["distribution"](f, tail) for f in v]),
        np.array([f.r.bin for f in v]),
    )


def groups(panels):
    train = g["complete"](g["build"](panels["fit"])[0])
    store = {}
    names = [n for n in ("fit", "later", "may") if n in panels]
    for name in names:
        for space in (False, True):
            rows = g["build"](panels[name], space=space)[0]
            store[name, space] = g["score"](rows, train, name == "fit")
    for view in ("all", "off", "pause", "spaced"):
        parts = {}
        for name in names:
            v = store[name, view == "spaced"]
            if view == "off":
                v = [f for f in v if g["displaced"](f.r.c)]
            if view == "pause":
                v = [f for f in v if f.r.paused]
            parts[name] = v
            yield name, view, samples([v], view == "pause")
        yield "combined", view, samples([parts["fit"], parts["later"]], view == "pause")


def run(root):
    print(
        "Fixed: gains over Own (plain, context, old, reset, sharedB): mean / winning dates / minimum omitting one date without refit"
    )
    print(
        "Hindsight: feasible gain, upper, gap, rounds in bits (4-bit budget); combined weights fit and later 1:1"
    )
    for name, view, (v, w, p, y) in groups(g["api"]["data"](root)):
        print(name, view, len(v), len(g["days"](v)))
        if name != "combined":
            raw = np.array([g["logscore"](f, view == "pause") for f in v])
            daily = g["dated"](v, raw[:, [1, 2, 3, 4, 7]] - raw[:, [0]])
            drop = (
                (daily.sum(0) - daily) / (len(daily) - 1)
                if len(daily) > 1
                else np.full_like(daily, np.nan)
            )
            print(
                " fixed",
                g["fmt"](daily.mean(0)),
                "/",
                *(daily > 1e-12).sum(0),
                "/",
                g["fmt"](drop.min(0)),
            )
        order = [ranks([f.r.c for f in v], old) for old in (True, False)]
        for index in (0, 2):
            gain, upper, n, _, _ = solve(p[:, index, :], y, w, order)
            print(
                " hindsight",
                g["NAMES"][index],
                f"{gain:.7f} {upper:.7f} {upper - gain:.7f}",
                n,
            )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
