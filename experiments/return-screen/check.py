"""Recount with #1807's alternate CSV design, direct pair tests and BFGS."""

import runpy
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

alternate = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "recent-starts/check.py")
)
reader = alternate["reader"]
S = reader.SEC


def recount(root):
    # This implementation uses neither score.py nor the #1336 reader.
    X, start, event, days, targets, _, _ = alternate["reconstruct"](root)
    rows, dates = reader.load()
    reader.set_flags(rows, dates)
    clusters = reader.clusters(rows)
    cases, _, _ = reader.build_cases(rows, dates, clusters)
    flags = []
    boundary = []
    for tag, (group, _) in clusters.items():
        local = [c for c in cases if c["tag"] == tag]
        other = [r for r in group if r.role == "O"]
        own = [r for r in group if r.role == "W"]
        collisions = {}
        for a in other:
            collisions[a.line] = [
                (x, y, b.line)
                for b in own
                if b.start <= a.reach + reader.MS and a.start <= b.reach + reader.MS
                for x in a.clicks
                for y in b.clicks
                if abs(x - y) <= reader.MS
            ]
        for c in local:
            if not c["event"]:
                continue
            for m in local:
                if m["fu"] + S // 10**9 < c["fu"]:
                    continue
                t = m["E"] + c["fu"]
                recent = [collisions[a.line] for a in other if 0 < t - a.start <= S]
                h = any(
                    not any(x < t and y < t for x, y, _ in pairs) for pairs in recent
                )
                f = any(not pairs for pairs in recent)
                restored = c is m and any(
                    all(b == c["target"] for _, _, b in pairs) for pairs in recent
                )
                if (
                    h
                    and not f
                    and restored
                    and all(
                        # Including the cutoff removes all the restored candidates?
                        any(x <= t and y <= t for x, y, _ in pairs)
                        for pairs in recent
                        if all(b == c["target"] for _, _, b in pairs)
                    )
                ):
                    boundary.append(c["target"])
                flags.append((bool(recent), h, f, f or restored))
    flags = np.asarray(flags)
    np.testing.assert_array_equal(flags[:, 0], X[:, 5] > 0)
    print("members P H F restored", *flags.sum(0))
    print("returns P H F restored", *flags[event].sum(0))
    print("B lines restored", *(np.array(targets)[flags[event, 3] & ~flags[event, 2]]))
    print("post hoc: losses exactly at cutoff", len(boundary), "lines", *boundary)
    return np.column_stack((X[:, :5], np.log(2) * flags)), start, event, days, targets


def refit(X, start, event, days, omit):
    scores = np.zeros((len(event), 5))
    lengths = np.diff(np.r_[start, len(X)])
    for d in sorted(set(days) - {omit}):
        train = (days != d) & (days != omit)
        for k in range(4):
            mat = X[:, :5] if k == 0 else np.column_stack((X[:, :5], X[:, 4 + k]))

            def objective(beta, mat=mat, train=train):
                eta = mat @ beta
                ex = np.exp(eta)
                mass = np.add.reduceat(ex, start)
                loss = (np.log(mass) - eta[event])[train].sum() + beta @ beta / 2
                grad = (
                    mat.T @ (ex * np.repeat(train / mass, lengths))
                    - mat[event[train]].sum(0)
                    + beta
                )
                return loss, grad

            fit = minimize(
                objective, np.zeros(mat.shape[1]), method="BFGS", jac=True, tol=1e-8
            )
            assert abs(fit.jac).max() < 1e-5
            eta = mat @ fit.x
            for col in [3, 4] if k == 3 else [k]:
                if col == 4:
                    eta = eta + (X[:, 8] - X[:, 7]) * fit.x[-1]
                lp = eta[event] - np.log(np.add.reduceat(np.exp(eta), start))
                scores[days == d, col] = lp[days == d]
    gains = scores[:, 1:] - scores[:, [0]]
    print(
        "omit",
        omit,
        "P H F restored",
        *(f"{x:+.8f}" for x in gains[days != omit].mean(0)),
    )
    return gains


def main():
    X, start, event, days, targets = recount(Path(sys.argv[1]))
    primary = refit(X, start, event, days, None)
    refit(X, start, event, days, "2015-03-02")
    if len(sys.argv) > 2:
        detail = [
            s.split()
            for s in Path(sys.argv[2]).read_text().splitlines()
            if s.startswith("return ")
        ]
        assert [int(r[1]) for r in detail] == targets
        np.testing.assert_array_equal(
            X[event, 5:] > 0, [[int(r[i]) for i in (4, 5, 6, 8)] for r in detail]
        )
        expected = np.array([[float(r[i]) for i in (9, 10, 11, 13)] for r in detail])
        np.testing.assert_allclose(primary, expected, rtol=0, atol=1e-6)
        print("all", len(detail), "returns agree to 1e-6")


if __name__ == "__main__":
    main()
