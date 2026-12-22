"""Do calls change with wind? See plan.md.

Usage: python3 -I experiments/wind/score.py S02.csv S782M.csv S01.csv experiments/wind/wind.csv.gz --planted | --real
Needs NumPy and pandas. --planted never uses the true wind.
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("days", pathlib.Path(__file__).with_name("days.py"))
days = importlib.util.module_from_spec(spec)
spec.loader.exec_module(days)
SPAN = np.log(10 / 3)
MEASURES = ["count", "tempo", "repeats"]


class Part:
    """Dates of some seas with one measure, its wind and the wind of other years."""

    def __init__(self, r, w, seas, k):
        r = r[r.sea.isin(seas) & r[k].notna()]
        r = r[r.groupby(["sea", "block"]).date.transform("size") >= 3]
        self.code = pd.factorize(r.sea + r.block)[0]
        self.blocks, self.size = self.code.max() + 1, np.bincount(self.code)
        self.y = self.center(r[k].values[None])[0]
        # wind[back + 6, move + 7, date]
        self.wind = np.full((12, 15, len(r)), np.nan)
        rows = list(zip(r.sea, r.block, r.date))
        for back in range(-6, 6):
            for move in range(-7, 8):
                at = [(s, b, back, d + pd.DateOffset(years=back) + pd.Timedelta(days=move)) for s, b, d in rows]
                self.wind[back + 6, move + 7] = w.reindex(at).values
        self.wind = np.log(np.maximum(self.wind, 1))
        assert np.isfinite(self.wind).all()

    def center(self, x):
        total = np.stack([np.bincount(self.code, row, self.blocks) for row in x])
        return x - (total / self.size)[:, self.code]

    def real(self):
        return self.center(self.wind[6, 7][None])

    def null(self, rng, k):
        back = rng.choice([q for q in range(12) if q != 6], (k, self.blocks))[:, self.code]
        move = rng.integers(0, 15, (k, self.blocks))[:, self.code]
        return self.center(self.wind[back, move, np.arange(len(self.code))])


def link(x, y):
    top, size = x @ y, (x * x).sum(1)
    return top / np.sqrt(size * (y @ y)), top / size


def say(k, v):
    return f"{100 * v * SPAN:+.1f} points" if k == "repeats" else f"{100 * (np.exp(v * SPAN) - 1):+.1f}%"


def main():
    rng, r = np.random.default_rng(1), days.read(sys.argv[1:4])
    w = pd.read_csv(sys.argv[4], parse_dates=["date"]).set_index(["sea", "block", "year_shift", "date"]).wind_ms
    if "--planted" in sys.argv:
        for k in MEASURES:
            p = Part(r, w, ["Pacific"], k)
            null, line = p.null(rng, 4000), []
            for change in ((0, .05, .10) if k == "repeats" else (0, .05, .10, .20)):
                hits = []
                for x in p.null(rng, 400):
                    z = p.y + (change if k == "repeats" else np.log(1 + change)) / SPAN * x
                    hits.append(abs(link(x[None], z)[0][0]) > np.quantile(np.abs(link(null, z)[0]), 1 - .05 / 3))
                line.append(f"{100 * change:.0f}{' points' if k == 'repeats' else '%'} found {np.mean(hits):.2f}")
            print(f"Pacific {k:8} dates {len(p.y)}:", ", ".join(line), flush=True)
        return
    for seas in (["Pacific"], ["Mediterranean"], ["Dominica"], ["Mediterranean", "Dominica"], days_all):
        for k in MEASURES:
            if k == "repeats" and "Dominica" in seas:
                continue
            p = Part(r, w, seas, k)
            (rho,), (slope,) = link(p.real(), p.y)
            wrong, slopes = link(p.null(rng, 20000), p.y)
            half = np.quantile(np.abs(slopes - np.median(slopes)), .95)
            ms = np.exp(p.wind[6, 7])
            print(f"{' + '.join(seas):36} {k:8} dates {len(p.y):3}  wind {np.quantile(ms, .1):.1f} to {np.quantile(ms, .9):.1f} m/s  r {rho:+.3f}  3 to 10 m/s {say(k, slope)} ({say(k, slope - half)} to {say(k, slope + half)})"
                  f"  p {(1 + np.sum(np.abs(wrong) >= abs(rho))) / 20001:.4f}  one-sided {(1 + np.sum(np.sign(rho) * wrong >= abs(rho))) / 20001:.4f}")


days_all = ["Pacific", "Mediterranean", "Dominica"]
if __name__ == "__main__":
    main()
