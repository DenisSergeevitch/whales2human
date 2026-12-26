"""One rule for both places: whales that swim at some speed and are carried in full by the water of the model. How alike are two of them at the entrance of the
Gulf, and how alike inside? After the score, no vote

    python3 both.py currents.csv.gz

Neither the speed of whales there nor their distance is known, only the drift of their bearings. So for each speed the distances are chosen so that the
made-up drifts are as large as the real ones (quartiles). The entrance then shows which speeds fit, and the same speeds are used inside."""
import sys

import numpy as np

import carry as C

MIDDLES, WIDTHS, TRIES = [500 * 1.25 ** k for k in range(20)], (0.2, 0.4, 0.6, 0.8, 1.0, 1.2), 300


def distances(P, water, speed, rng):
    """middle and width of log-normal distances that give the quartiles of the real drifts, water and errors included"""
    e, n = P.pool[:, 2], len(P.pool)
    want = np.percentile(abs(P.pool[:, 1]), [25, 50, 75])
    w = water[rng.integers(len(water), size=n), 1:]
    h, q, g, x = rng.uniform(0, 2 * np.pi, n), rng.uniform(0, 2 * np.pi, n), rng.normal(size=n), rng.normal(size=n)
    v = (w[:, 1] + speed * np.sin(h)) * np.cos(q) - (w[:, 0] + speed * np.cos(h)) * np.sin(q)
    best = min(((abs(np.log(np.percentile(abs(C.DEG * v / (m * np.exp(s * g)) + x * e), [25, 50, 75]) / want)).sum(), m, s) for m in MIDDLES for s in WIDTHS))
    return best


def alike(P, water, speed, mid, wide, rng):
    """likeness of made-up whales in the places, seasons and errors of the real pairs"""
    c = np.array([r[1] for r in P.rows])
    g = np.radians([[r[2][0], r[3][0]] for r in P.rows])
    err = np.array([[r[2][2], r[3][2]] for r in P.rows])
    key = {k: i for i, k in enumerate(dict.fromkeys(r[0] for r in P.rows))}
    rec = np.array([key[r[0]] for r in P.rows])
    place = {i: C.PLACE[k[1][:5]] for k, i in key.items()}
    season = dict(zip(rec, P.season))
    near = {i: np.flatnonzero(abs((water[place[i]][:, 0] - season[i] + 182) % 365 - 182) <= C.SEASON) for i in place}
    site = np.unique([k[1][:-8] for k in key], return_inverse=True)[1]
    out = np.zeros(TRIES)
    for t in range(TRIES):
        w = np.array([water[place[i]][near[i][rng.integers(len(near[i]))], 1:] for i in range(len(key))])[rec]
        q = g + rng.uniform(0, 2 * np.pi, site.max() + 1)[site][rec][:, None]
        h = rng.uniform(0, 2 * np.pi, q.shape)
        v = (w[:, 1:2] + speed * np.sin(h)) * np.cos(q) - (w[:, 0:1] + speed * np.cos(h)) * np.sin(q)
        z = C.z((C.DEG * v / (mid * np.exp(wide * rng.normal(size=q.shape))) + rng.normal(size=q.shape) * err) / err)
        y = c * z[:, 0] * z[:, 1]
        out[t] = y.sum() / abs(y).sum()
    return out


if __name__ == "__main__":
    W = C.model(sys.argv[1])
    G = {"entrance": C.Pairs(C.ENTRANCE), "inside": C.Pairs(C.INSIDE)}
    for site, name in (("aeon4", "jordan"), ("aeon2", "second")):
        P = C.Pairs(C.INSIDE)
        m = [r[0][1][:5] == site for r in P.rows]
        P.rows, P.season = [r for r, q in zip(P.rows, m) if q], P.season[m]
        y = np.array([c * C.z(a[1] / a[2]) * C.z(b[1] / b[2]) for _, c, a, b, _ in P.rows])
        P.likeness, G[name] = y.sum() / abs(y).sum(), P
    print("real whales: " + ", ".join(f"{k} {P.likeness:+.3f}, {len(P.rows)} pairs" for k, P in G.items()))
    for layer, name in (("mean", "mean of 100 to 200 m"), ("top", "strongest level below 50 m")):
        print(f"water of the model, {name}")
        for speed in (0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5):
            text = []
            for k, P in G.items():
                rng = np.random.default_rng(7)
                miss, mid, wide = distances(P, W[layer][{"inside": "jordan"}.get(k, k)], speed, rng)
                x = alike(P, W[layer], speed, mid, wide, rng)
                text.append(f"    {k:8s} distances {mid / 1000:4.1f} km (misfit {miss:.2f}), alike {x.mean():+.3f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), "
                            f"as high as the whales in {(x >= P.likeness).mean():.1%}")
            print(f"  whales swim {speed} m/s", *text, sep="\n", flush=True)
