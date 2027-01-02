from pathlib import Path
import numpy as np
import pandas as pd


def recount():
    rng = np.random.default_rng(358)
    items = []
    events = pd.read_csv(Path(__file__).with_name("arrivals.csv"))
    for (site, f, b), g in events.groupby(["site", "file", "block"], sort=False):
        items.append((site, f, b, g.track.values, g.ms.values))
    rows = []
    for site, f, b, s, t in items:
        for period in (10000, 1000):
            bins = (t // period).astype(int)
            shifts = rng.uniform(0, period, (1000, 10000 // period, int(max(s)) + 1))
            shifts[0] = 0
            tm = bins * period + (t + shifts[:, bins, s]) % period
            order = tm.argsort(1)
            v = s[order]
            dt = np.diff(np.take_along_axis(tm, order, axis=1), axis=1)
            valid = (
                (v[:, :-2] != v[:, 1:-1])
                & (v[:, 1:-1] != v[:, 2:])
                & (v[:, :-2] != v[:, 2:])
            )
            for a, c in [(85, 78), (78, 85), (85, 85), (78, 78)]:
                count = (
                    valid & (abs(dt[:, :-1] - a) <= 15) & (abs(dt[:, 1:] - c) <= 15)
                ).sum(1)
                rows.append([site, f, b, period, a, c, *count])
    z = pd.DataFrame(rows)
    out = []
    for keys, h in z.groupby([0, 3, 4, 5]):
        first = h[6].sum()
        rest = h.iloc[:, 7:].sum().values
        out.append(
            [*keys, len(h), first, rest.mean(), (1 + (rest >= first).sum()) / 1000]
        )
    x = pd.DataFrame(
        out, columns="site period step1 step2 windows observed expected p".split()
    )
    print(x.round(3).to_string(index=False))
    return x


if __name__ == "__main__":
    recount()
