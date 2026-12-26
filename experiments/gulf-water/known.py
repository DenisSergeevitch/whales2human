"""Is carry.py right about the water? Made-up whales whose distances, velocities and water are known, after the score, no vote

    python3 known.py currents.csv.gz

Whales keep their bearings and errors. Each gets a distance, swims SPEED in a random direction and is carried by the water of the model. The distances are
chosen so that the made-up drifts are as large as the real ones. Then carry.py is asked, as for real whales, how alike the water would make strangers."""
import sys

import numpy as np

import carry as C


def distances(P, rng):
    """log-normal distances whose drifts, with the errors of the whales, have the quartiles of the real ones"""
    d, e = abs(P.pool[:, 1]), P.pool[:, 2]
    want = np.percentile(d, [25, 50, 75])
    best = None
    for mid in (1000, 1500, 2000, 3000, 4000, 5000, 6000, 8000, 10000):
        for wide in (0.2, 0.4, 0.6, 0.8, 1.0):
            r = mid * np.exp(rng.normal(0, wide, len(d)))
            m = abs(C.SPEED * np.sin(rng.uniform(0, 2 * np.pi, len(d))) * C.DEG / r + rng.normal(0, 1, len(d)) * e)
            miss = abs(np.log(np.percentile(m, [25, 50, 75]) / want)).sum()
            if best is None or miss < best[0]:
                best = (miss, mid, wide, np.percentile(m, [25, 50, 75]))
    return best, want


if __name__ == "__main__":
    W = C.model(sys.argv[1])
    for name, group in (("inside the Gulf", C.INSIDE), ("entrance", C.ENTRANCE)):
        P = C.Pairs(group)
        rng = np.random.default_rng(3)
        (miss, mid, wide, got), want = distances(P, rng)
        print(f"{name}: drifts of the whales, quartiles {want.round(2)} degrees a minute. Distances of {mid} m in the middle, two thirds within a factor {np.exp(wide):.1f}, give {got.round(2)}")
        rows, pool = P.rows, P.pool.copy()
        for key, f in (("mean", 1), ("top", 1.5)):
            true, said = [], []
            for t in range(60):
                turn, moment, new = {}, {}, []
                for (k, c, a, b, near), s in zip(rows, P.season):
                    w = W[key][C.PLACE[k[1][:5]]]
                    if k not in moment:
                        m = np.flatnonzero(abs((w[:, 0] - s + 182) % 365 - 182) <= C.SEASON)
                        moment[k] = w[m[rng.integers(len(m))], 1:] * f
                    q0, e = turn.setdefault(k[1][:-8], rng.uniform(0, 2 * np.pi)), moment[k]
                    ab = []
                    for g, _, err in (a, b):
                        q, h = np.radians(g) + q0, rng.uniform(0, 2 * np.pi)
                        v = e + C.SPEED * np.array([np.cos(h), np.sin(h)])
                        ab.append((g, C.DEG * (v[1] * np.cos(q) - v[0] * np.sin(q)) / (mid * np.exp(rng.normal(0, wide))) + rng.normal() * err, err))
                    new.append((k, c, *ab, near))
                y = np.array([c * C.z(a[1] / a[2]) * C.z(b[1] / b[2]) for _, c, a, b, _ in new])
                true.append(y.sum() / abs(y).sum())
                if t < 12:
                    # strangers: made-up whales without company, in the water of their own moment
                    q = np.radians(P.pool[:, 0])
                    site = W[key]["jordan" if group is C.INSIDE else "entrance"]
                    e = site[rng.integers(len(site), size=len(pool)), 1:] * f
                    h, r = rng.uniform(0, 2 * np.pi, len(pool)), mid * np.exp(rng.normal(0, wide, len(pool)))
                    vx, vy = e[:, 0] + C.SPEED * np.cos(h), e[:, 1] + C.SPEED * np.sin(h)
                    P.pool = np.column_stack([P.pool[:, 0], C.DEG * (vy * np.cos(q) - vx * np.sin(q)) / r + rng.normal(size=len(pool)) * pool[:, 2], pool[:, 2]])
                    P.rows = new
                    said.append(P.tries(W[key], f, C.SPEED, 12, 100 + t).mean())
                    P.rows, P.pool = rows, pool
            print(f"    water of the model, {key}, times {f}: made-up whales are alike by {np.mean(true):+.3f}, carry.py says {np.mean(said):+.3f}", flush=True)
    P = C.Pairs(C.INSIDE)
    print("one place at a time, water as in the model")
    y = np.array([c * C.z(a[1] / a[2]) * C.z(b[1] / b[2]) for _, c, a, b, _ in P.rows])
    rows, season, site = P.rows, P.season, np.array([r[0][1][:5] for r in P.rows])
    for s in ("aeon4", "aeon2"):
        m = site == s
        P.rows, P.season, P.likeness = [r for r, q in zip(rows, m) if q], season[m], y[m].sum() / abs(y[m]).sum()
        for key in ("mean", "top"):
            C.show(f"only {C.PLACE[s]}, {m.sum()} pairs, likeness {P.likeness:+.2f}, {key}", P.tries(W[key], 1, C.SPEED, 1000, 21), P.likeness)
