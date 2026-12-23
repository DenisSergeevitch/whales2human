#!/usr/bin/env python3
"""Blind synthetic-form power and 30-day temporal-drift simulation for companion overlap.

Never reads or scores real coda-form distances. Uses only the surviving date/companion
structure (H, A) from companion_support.py and simulates synthetic feature vectors under
null, 30-day drift, and 1 SD companion-effect scenarios at 100%, 70%, and 35% listing.
"""

from __future__ import annotations

import argparse
import importlib.util
import pathlib
from datetime import date
from itertools import combinations

import numpy as np


def _load_support():
    p = pathlib.Path(__file__).with_name("companion_support.py")
    spec = importlib.util.spec_from_file_location("companion_support", p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def norm_residual(x: np.ndarray, z: np.ndarray) -> np.ndarray:
    """Center each row, project out unit-norm log-days-apart vector z, and L2-normalize."""
    x = x - x.mean(axis=1, keepdims=True)
    x = x - (x @ z)[:, None] * z
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-10)


def run_simulation(
    H: dict,
    A: dict,
    *,
    seed: int = 20261220,
    n_perm: int = 999,
    n_trials: int = 2000,
    verbose: bool = True,
) -> list[tuple[float, float, bool, int, int, float]]:
    rng = np.random.default_rng(seed)
    tables = []
    for g, dates in sorted(H.items()):
        d = np.array([q.toordinal() for q in dates])
        i, j = np.array(list(combinations(range(len(d)), 2))).T
        a = [A[(g, q)] for q in dates]
        members = sorted(set.union(*a))
        member = np.array([[b in s for b in members] for s in a], float)
        years = np.array([q.year for q in dates])
        idx = np.tile(np.arange(len(d)), (n_perm + 1, 1))
        for yr in sorted(set(years)):
            sub = np.where(years == yr)[0]
            idx[1:, sub] = sub[rng.random((n_perm, len(sub))).argsort(axis=1)]
        jac = np.array([[len(x & y) / len(x | y) for x in a] for y in a])
        z = np.log1p(np.abs(d[i] - d[j]))
        z -= z.mean()
        z /= np.linalg.norm(z)
        y = norm_residual(jac[idx[:, i], idx[:, j]], z)
        if verbose:
            print(g, "distinct simulated overlap vectors", len(np.unique(np.round(y, 10), axis=0)), "dates", len(d))
        tables.append((g, d, i, j, member, z, y))

    results = []
    for effect, keep, drift in [
        (0, 1.0, False),
        (0, 1.0, True),
        (1, 1.0, False),
        (1, 0.7, False),
        (1, 0.35, False),
    ]:
        score = np.zeros((n_trials, n_perm + 1))
        for g, d, i, j, M, z, y in tables:
            n = g[-1]
            x = 0.85 * rng.normal(size=(n_trials, len(d), n))
            if drift:
                cov = np.exp(-np.abs(d[:, None] - d[None, :]) / 30.0)
                x = np.linalg.cholesky(cov) @ x
            if effect:
                hidden = rng.poisson(M.sum(1) * (1.0 - keep) / keep, size=(n_trials, len(d)))
                h = np.zeros((n_trials, len(d), 12))
                k, l = np.where(hidden)
                if len(k):
                    counts = hidden[k, l]
                    k = np.repeat(k, counts)
                    l = np.repeat(l, counts)
                    np.add.at(h, (k, l, rng.integers(0, 12, len(k))), 1)
                x += (
                    effect
                    * (M @ rng.normal(size=(n_trials, M.shape[1], n)) + h @ rng.normal(size=(n_trials, 12, n)))
                    / (M.sum(1) + hidden)[:, :, None]
                )
            score += norm_residual(np.linalg.norm(x[:, i] - x[:, j], axis=2), z) @ y.T
        p = (score <= score[:, [0]] + 1e-10).mean(axis=1)
        passes = int(np.sum(p <= 0.05))
        share = round(float((p <= 0.05).mean()), 4)
        results.append((effect, keep, drift, n_trials, passes, share))
        if verbose:
            print("effect listed drift30 trials passes share", effect, keep, drift, n_trials, passes, share, flush=True)
    return results


def run_self_test() -> None:
    """Verify null calibration under 30-day drift and monotone power drop with missing companions."""
    g = ("1001", "F", "4D", 4)
    dates = [date(2010, 3, d) for d in (1, 4, 8, 12, 16, 20, 24, 28)]
    H = {g: dates}
    A = {
        (g, dates[0]): {"1002"},
        (g, dates[1]): {"1003"},
        (g, dates[2]): {"1002", "1004"},
        (g, dates[3]): {"1003", "1004"},
        (g, dates[4]): {"1002"},
        (g, dates[5]): {"1003"},
        (g, dates[6]): {"1004"},
        (g, dates[7]): {"1002", "1003"},
    }
    res = run_simulation(H, A, seed=20261220, n_perm=199, n_trials=400, verbose=False)
    null_indep, null_drift, sig_100, sig_70, sig_35 = [r[5] for r in res]
    assert null_indep <= 0.09, f"independent null inflated: {null_indep}"
    assert null_drift <= 0.09, f"drift-controlled null inflated: {null_drift}"
    assert sig_100 > sig_70 > sig_35 > null_drift, (
        f"expected monotone power drop: {sig_100}, {sig_70}, {sig_35}, null={null_drift}"
    )
    print(
        f"companion_power self-test PASSED (indep={null_indep}, drift={null_drift}, "
        f"1SD@100%={sig_100}, 70%={sig_70}, 35%={sig_35})"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", nargs="?", type=pathlib.Path, help="Folder containing DominicaCodas.csv and Results.xlsx")
    parser.add_argument("--self-test", action="store_true", help="Run fast synthetic drift-calibration check")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0
    if not args.input_dir:
        parser.error("Provide input_dir or --self-test")

    support = _load_support()
    records = support.load_pinned_inputs(args.input_dir)
    res = support.audit_rows(records)
    run_simulation(res["H"], res["A"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
