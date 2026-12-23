"""How much of the likeness of two whales is the hour of the day? Each place with its own daily curve, fitted with the week in question left out. Added after the score."""
import numpy as np

import daylight as D

for n in ("Northeast Channel 2023 to 2025", "Inside the Gulf of Maine", "Off Virginia to Florida", "Pacific"):
    d = D.load(n)
    y = D.usual(d)
    ok = np.isfinite(y)
    _, g = np.unique([f"{u} {int(t // 168)}" for u, t in zip(d["unit"], d["t"])], return_inverse=True)
    place = np.array([u.split("AMAR")[0].split("-")[0] for u in d["unit"]]) if n != "Pacific" else np.full(len(y), "Pacific")
    left = np.full(len(y), np.nan)
    for p in np.unique(place):
        for w in np.unique(g[(place == p) & ok]):
            k, m = ok & (g == w), ok & (g != w) & (place == p)
            left[k] = y[k] - (D.curve(d["solar"][k], D.curve(d["solar"][m], y=y[m])) if m.sum() >= 50 else 0)
    i, j = np.nonzero(np.tri(len(y), k=-1, dtype=bool) & (d["unit"][:, None] == d["unit"]) & ok & ok[:, None])
    apart = np.ones(len(i), bool) if n == "Pacific" else abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180) >= 12
    lag, clock = abs(d["t"][i] - d["t"][j]), abs((d["solar"][i] - d["solar"][j] + 12) % 24 - 12)
    kinds = (("one recording", (d["rec"][i] == d["rec"][j]) & apart), ("other recordings up to 1.5 hours", (d["rec"][i] != d["rec"][j]) & (lag <= 1.5) & apart),
             ("one to seven days apart, same hour of the day", (lag >= 23) & (lag < 168) & (clock < 1.5)), ("one to seven days apart, 9 to 12 hours off", (lag >= 23) & (lag < 168) & (clock > 9)))
    print(f"{n}: the daily curve foretells {100 * (1 - np.nansum(left ** 2) / np.nansum(y[ok] ** 2)):.1f}% of the spread in weeks left out")
    rng = np.random.default_rng(0)
    weeks = g.max() + 1
    for lab, k in kinds:
        a, b = i[k], j[k]
        out = []
        for z in (y, left):
            N = np.zeros((weeks, 2))
            np.add.at(N, g[a], np.stack([z[a] * z[b], (z[a] ** 2 + z[b] ** 2) / 2], 1))
            r = rng.integers(weeks, size=(2000, weeks))
            B = N[r].sum(1)
            out.append((N[:, 0].sum() / N[:, 1].sum(), *np.nanpercentile(B[:, 0] / B[:, 1], [2.5, 97.5])))
        print(f"  {lab:46s} {out[0][0]:+.2f} ({out[0][1]:+.2f} to {out[0][2]:+.2f}), without the hour of the day {out[1][0]:+.2f} ({out[1][1]:+.2f} to {out[1][2]:+.2f}), {k.sum()} pairs")
