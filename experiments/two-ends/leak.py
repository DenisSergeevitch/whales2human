"""Returning whales that could still pass the rule of the second step, and what is left without them. Made after all scores, no vote.

    python3 leak.py          # leak.txt

The rule calls one whale two in 1% of single tracks, and in up to 3% of tracks that broke (broken.py). If every pair that fails it were one whale, 1 / 99 (3 / 97) as many
pairs would have passed wrongly. They are taken out
twice: those nearest to the limit, where returning whales are likeliest, and those that speak loudest for a likeness, a hard case and not a likely one. It is no
lower bound: weights change when pairs go, so another choice can do more."""
import numpy as np

import again as G
import more as M

A = G.A


def one(P, y, c, drop):
    m = np.isfinite(y[P.i]) & np.isfinite(y[P.j])
    m[drop] = False
    i, j, k, e = P.i[m], P.j[m], P.day[m], c[m]
    w = 1 / np.bincount(j, minlength=len(y))[j]
    n = len(P.names)
    return np.bincount(k, w * e * y[i] * y[j], n), np.bincount(k, w * e ** 2 * (y[i] ** 2 + y[j] ** 2) / 2, n)


def get(season, what):
    if what == "depth":
        P = G.Later(season, "sure")
        return P, P.W.plain(), np.ones(len(P.i))
    return M.values(season, what, "sure")


def main():
    rng = np.random.default_rng(6)
    for share in (.01, .03):
        print(f"one whale called two in {share:.0%}")
        for what in ("depth", "pace", "sideways"):
            ways = {"all pairs": [], "less those nearest to the limit": [], "less the loudest": []}
            n_all = n_out = n_fail = 0
            for season in A.SEASONS:
                P, y, c = get(season, what)
                every = G.Later(season, "ends", -1e9)                                # no limit at all: every pair 60 s to 45 minutes apart
                good = np.isfinite(y[every.i]) & np.isfinite(y[every.j])
                have = np.isfinite(y[P.i]) & np.isfinite(y[P.j])
                fail = good.sum() - have.sum()
                n = int(np.ceil(fail * share / (1 - share)))
                n_all, n_out, n_fail = n_all + have.sum(), n_out + n, n_fail + fail
                w = 1 / np.maximum(np.bincount(P.j[have], minlength=len(y)), 1)[P.j]
                over, loud = np.where(have, P.over, np.inf), np.where(have, np.where(have, w, 0) * c * np.nan_to_num(y[P.i] * y[P.j]), -np.inf)
                for name, drop in zip(ways, ([], np.argsort(over)[:n], np.argsort(-loud)[:n])):
                    ways[name].append(one(P, y, c, np.array(drop, int)))
            print(f"{what}, all seasons: {n_fail} pairs fail the rule, so at most {n_out} of the {n_all} that pass are returning whales")
            for name, v in ways.items():
                a, b = (np.concatenate([x[k] for x in v]) for k in (0, 1))
                a, b = a[b > 0], b[b > 0]
                k = rng.integers(len(a), size=(A.REPS, len(a)))
                lo, hi = np.percentile(a[k].sum(1) / b[k].sum(1), [2.5, 97.5])
                print(f"  {name}: {a.sum() / b.sum():+.2f} ({lo:+.2f} to {hi:+.2f}), {len(a)} days")


if __name__ == "__main__":
    main()
