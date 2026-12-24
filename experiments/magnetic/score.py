"""Do call length and click count follow magnetic activity? See plan.md.

Usage: python3 -I experiments/magnetic/score.py S02.csv S782M.csv S01.csv experiments/magnetic/ap.csv.gz --planted | --real
Needs NumPy and pandas. Reads dates and values with experiments/moon/score.py.
"""
import gzip
import hashlib
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("moon", pathlib.Path(__file__).parents[1] / "moon" / "score.py")
moon = importlib.util.module_from_spec(spec)
spec.loader.exec_module(moon)
SHA = "b4a7cafca01441e3fb6c84789d5505830d75c392d73042140aba12d213a7765f"  # of the unpacked table
RANGE = np.log(51) - np.log(5)  # Ap 4 to Ap 50


def table(path):
    """Daily Ap and eight three-hour values for every day since 1932-01-01."""
    if hashlib.sha256(gzip.open(path).read()).hexdigest() != SHA:
        sys.exit("unexpected version of the magnetic table")
    t = pd.read_csv(path, parse_dates=["date"])
    assert t.date.iloc[0] == pd.Timestamp("1932-01-01") and (t.date.diff().dt.days.iloc[1:] == 1).all()
    return t.iloc[:, 1:].values.astype(float)


def activity(path):
    """ln(1 + Ap) for every day since 1932-01-01."""
    return np.log1p(np.maximum(table(path)[:, 0], 0))


class Set:
    def __init__(self, r, seas):
        self.part = moon.Part(r, seas)
        r = r[r.sea.isin(seas)]
        self.day = (r.date - pd.Timestamp("1932-01-01")).dt.days.values
        self.first = np.array([self.day[self.part.code == b].min() for b in range(self.part.blocks)])

    def real(self, a):
        return self.part.center(a[self.day][None])

    def null(self, a, rng, k):
        """The same calendar days of another year for every expedition."""
        years = rng.integers(0, 94, (k, self.part.blocks))
        start = np.round(years * 365.2425).astype(int) + np.mod(self.first, 365.2425).astype(int)
        return self.part.center(a[np.minimum(start[:, self.part.code] + self.day - self.first[self.part.code], len(a) - 1)])


def main():
    rng = np.random.default_rng(1)
    r, a = moon.read(sys.argv[1:4]), activity(sys.argv[4])
    for seas in ([["Pacific"]] if "--planted" in sys.argv else [["Pacific"], ["Mediterranean"], ["Dominica"], moon.NAMES[1:], moon.NAMES]):
        s = Set(r, seas)
        null = s.null(a, rng, 20000 if "--real" in sys.argv else 4000)
        for k, y in s.part.y.items():
            if "--planted" in sys.argv:
                line = []
                for change in (0, .05, .10, .20):
                    hits = []
                    for x in s.null(a, rng, 300):
                        z = y + np.log(1 + change) / RANGE * x
                        hits.append(abs(moon.link(x[None], z)[0][0]) > np.quantile(np.abs(moon.link(null, z)[0]), .975))
                    line.append(f"{100 * change:.0f}% found {np.mean(hits):.2f}")
                print("Pacific", k, ", ".join(line))
                continue
            now = s.real(a)
            (rho,), (slope,) = moon.link(now, y)
            wrong, slopes = moon.link(null, y)
            half = np.quantile(np.abs(slopes - slopes.mean()), .95) * RANGE
            pct = [100 * (np.exp(v) - 1) for v in (slope * RANGE, slope * RANGE - half, slope * RANGE + half)]
            print(f"{' + '.join(seas):36} {k:5} dates {len(y):3} storms (Ap 30 or more) {np.sum(np.expm1(a[s.day]) >= 29.5):2}  r {rho:+.3f}  quiet to storm {pct[0]:+.1f}% ({pct[1]:+.1f} to {pct[2]:+.1f})"
                  f"  p {(1 + np.sum(np.abs(wrong) >= abs(rho))) / 20001:.4f}  one-sided {(1 + np.sum(np.sign(rho) * wrong >= abs(rho))) / 20001:.4f}")


if __name__ == "__main__":
    main()
