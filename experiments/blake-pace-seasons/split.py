"""T-2150's likeness of click pace, each season by itself.    python3 split.py        (needs numpy; reads ../moves-together/range-fix/test-whales.csv)

The functions of T-2150 (../moves-together/reach.py, review.py) are used unchanged. See plan.md."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "moves-together"))
from reach import FAR, NEAR, distance, interval, products  # noqa: E402
from review import pairs, read  # noqa: E402

PACE = 3


def show(name, p, level=97.5):
    (x, lo, hi), *_ = interval([p], level)
    print(f"    {name:34s} {x:+.2f} ({lo:+.2f} to {hi:+.2f})  {p[2].sum()} pairs, {(p[2] > 0).sum()} station-days")


def more(p):
    """without the heaviest day, and every day alike"""
    top = np.argmax(p[2])
    show(f"  without its heaviest day ({p[2][top]})", tuple(np.where(np.arange(len(p[2])) == top, 0, z) for z in p))
    show("  every day alike", alike(p))


def alike(p):
    """every station-day the same weight"""
    k = p[2] > 0
    return np.where(k, p[0] / np.where(k, p[1], 1), 0), k.astype(float), p[2]


def difference(a, b, days):
    """each season draws from all its own station-days, with pairs or without, as T-2150 does"""
    r = np.random.default_rng(0)

    def draw(p, m):
        i = m[r.integers(len(m), size=(10000, len(m)))]
        s = p[1][i].sum(1)
        return p[0][m].sum() / p[1][m].sum(), p[0][i].sum(1) / np.where(s > 0, s, np.nan)
    (x, u), (y, v) = draw(a, days[0]), draw(b, days[1])
    gap = v - u
    print(f"    {'2019-2020 less 2017-2018':34s} {y - x:+.2f} ({np.nanpercentile(gap, 1.25):+.2f} to {np.nanpercentile(gap, 98.75):+.2f})")


def main():
    D = read(Path(__file__).resolve().parents[1] / "moves-together/range-fix/test-whales.csv")
    D["index"] = np.unique(D["day"], return_inverse=True)[1]
    date = np.array([d[-8:] for d in D["day"]])
    late = date >= "20191101"
    assert not ((date > "20181031") & ~late).any()
    ok, _ = pairs(D, False)
    d, n = distance(D), np.arange(len(date))
    together = ok & (D["file"][:, None] == D["file"]) & (n[:, None] > n)
    y = D["y"][PACE]
    for m, known in ((d < NEAR, "+0.35 +0.15 +0.62"), (d >= FAR, "+0.41 +0.16 +0.92")):
        got = " ".join(f"{v:+.2f}" for v in interval([products(D, together & m, PACE)], 97.5)[0])
        assert got == known, f"T-2150 has {known}, here {got}"
    print("T-2150's two rows for pace come back: +0.35 (+0.15 to +0.62) near, +0.41 (+0.16 to +0.92) far\n")
    days = [np.unique(D["index"][t]) for t in (~late, late)]
    own = y.copy()
    for s in np.unique(D["site"]):
        for t in (late, ~late):
            k = (D["site"] == s) & t & np.isfinite(y)
            if k.sum():
                print(f"{s} {'2019-2020' if t is late else '2017-2018'}: {k.sum()} whales with a pace, mean {y[k].mean():+.3f}, spread {y[k].std():.3f}")
                own[k] = (y[k] - y[k].mean()) / y[k].std()
    unit = y.copy()
    unit_of = np.array([f.split(".")[0] for f in D["file"]])
    for s in np.unique(D["site"]):
        for u in np.unique(unit_of[D["site"] == s]):
            k = (D["site"] == s) & (unit_of == u) & np.isfinite(y)
            if k.sum() > 1 and y[k].std() > 0:
                print(f"  {s} {u}: {k.sum()} whales, mean {y[k].mean():+.3f}")
                unit[k] = (y[k] - y[k].mean()) / y[k].std()
    for title, v in (("AS SCORED BY T-2150", y), ("EACH STATION AND SEASON FROM ITS OWN MEAN (decides)", own), ("EACH RECORDER FROM ITS OWN MEAN (added after the score)", unit)):
        D["y"][PACE] = v
        for where, g in (("all three stations", np.ones(len(n), bool)), ("Blake Escarpment alone", D["site"] == "ble")):
            print(f"\n{title} · {where}")
            for name, m in (("closer than 1.5 km", d < NEAR), ("3 km apart or more", d >= FAR), ("all distances", d >= 0)):
                print("  " + name)
                use = together & m & g[:, None]
                p = products(D, use, PACE)
                show("both seasons", p)
                more(p)
                two = []
                for t, label in ((~late, "2017-2018"), (late, "2019-2020")):
                    p = products(D, use & t[:, None], PACE)
                    two.append(p)
                    show(label, p)
                    more(p)
                difference(*two, days)


if __name__ == "__main__":
    main()
