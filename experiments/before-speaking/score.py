"""Does a whale start to move before it calls? See plan.md.

Usage: python3 -I experiments/before-speaking/score.py S19A.csv S06_DIR --planted | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
NAMES = ("M1 tilt", "M2 slow push")


def slow(acc):
    """Two measures per second from acceleration in blocks of 10 samples a second."""
    mean = acc.reshape(-1, 10, 3).mean(1)
    size = np.linalg.norm(mean, axis=1)
    unit = mean / size[:, None]
    tilt = np.degrees(np.arccos(np.clip((unit[1:] * unit[:-1]).sum(1), -1, 1)))
    return np.array([np.r_[0, tilt], np.r_[0, np.abs(np.diff(size))]])


def change(v, t):
    """v[:, s] is the step from second s-1 to second s, so the last one used ends at t-1."""
    s = np.cumsum(np.c_[np.zeros(2), v], 1)
    return np.log((s[:, t - 1] - s[:, t - 6]) / 5) - np.log((s[:, t - 10] - s[:, t - 30]) / 20)


class Tag:
    def __init__(self, path, g):
        m = scipy.io.loadmat(path, variable_names=["p", "Aw", "fs"])
        fs, p = float(m["fs"].squeeze()), m["p"].ravel()
        self.n = n = int(len(p) / fs) - 1
        at = np.minimum(np.round(np.arange(n * 10) * fs / 10).astype(int), len(p) - 1)
        self.acc = m["Aw"][at]
        self.depth = p[at[::10]]
        self.v = slow(self.acc)
        bad = np.r_[0, np.cumsum((self.depth < 2) | ~np.isfinite(self.v).all(0))]
        self.v = np.nan_to_num(self.v)
        t = np.arange(32, n - 8)
        count = lambda on: np.r_[0, np.cumsum(np.bincount(on.astype(int), minlength=n + 60))]
        own, other = count(g.TsTo.values[g.Focal == 1]), count(g.TsTo.values[g.Focal == 0])
        under = np.zeros(n, bool)
        under[t] = bad[t + 1] == bad[t - 31]
        self.fresh, self.quiet, self.busy = (np.zeros(n, bool) for _ in range(3))
        self.fresh[t] = under[t] & (own[t] == own[t - 32])
        self.quiet[t] = self.fresh[t] & (own[t + 7] == own[t])
        self.busy[t] = other[t] > other[t - 15]
        self.q = np.flatnonzero(self.quiet)
        self.c = np.full((2, n), np.nan)
        self.c[:, t] = change(self.v, t)
        self.g = g

    def around(self, a):
        q = self.q[np.searchsorted(self.q, a - 300):np.searchsorted(self.q, a + 301)]
        return q[(np.abs(q - a) > 40) & (np.abs(self.depth[q] - self.depth[a]) <= 100) & (self.busy[q] == self.busy[a])]

    def calls(self, own):
        g = self.g[(self.g.Focal == own) & ~(self.g.double & (own == 1))]
        a = np.unique(g.TsTo.values.astype(int))
        a = a[(a > 32) & (a < self.n - 8)]
        a = a[self.fresh[a] if own else self.quiet[a]]
        return [x for x in a if len(self.around(x)) >= 15]

    def rolled(self, a, degrees):
        """Score at a after a roll of some degrees over the last 6 s."""
        r = self.acc[10 * (a - 31):10 * (a + 1)]
        angle = np.radians(degrees) * np.clip((np.arange(len(r)) - 250) / 60, 0, 1)
        y = r[:, 1] * np.cos(angle) - r[:, 2] * np.sin(angle)
        z = r[:, 1] * np.sin(angle) + r[:, 2] * np.cos(angle)
        return change(slow(np.c_[r[:, 0], y, z]), np.array([31]))[:, 0]


def read(table, folder):
    if hashlib.sha256(pathlib.Path(table).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    d = pd.read_csv(table)
    d = d[d.Tag != "sw133b"].sort_values("TsTo").reset_index(drop=True)
    gaps, day = d.filter(regex=r"^ICI\d+$").values, d.Tag.str[:-1]
    d["double"] = False
    for _, g in d[d.Focal == 1].groupby(day):
        for i in g.index:
            other = g.index[(g.Tag != d.Tag[i]) & (g.nClicks == d.nClicks[i])]
            if len(other) and (np.abs(gaps[other] - gaps[i]).max(1) < .002).any():
                d.loc[i, "double"] = True
    files = {t: next(pathlib.Path(folder).glob(f"sw??_{t[2:]}prh*.mat"), None) for t in d.Tag.unique()}
    return {t: Tag(files[t], g) for t, g in d.groupby("Tag") if files[t]}


def rank(v, others):
    s = np.sort(others)
    return (np.searchsorted(s, v, "left") + np.searchsorted(s, v, "right")) / 2 / len(s) - .5


def test(rows, rng, k=10000):
    real = np.mean([rank(v, o) for v, o in rows])
    null = np.mean([rng.choice(rank(o, o), k) for _, o in rows], 0)
    return real, np.quantile(null, .975), (1 + np.sum(np.abs(null) >= abs(real))) / (k + 1), (1 + np.sum(null >= real)) / (k + 1)


def main():
    tags, rng = read(*sys.argv[1:3]), np.random.default_rng(1)
    if "--planted" in sys.argv:
        # a planted moment meets the conditions of a real call: 15 quiet moments, none within 40 s of it
        places = [(t, [x for x in t.around(a) if len(t.around(x)) >= 15]) for t in tags.values() for a in t.calls(1)]
        places = [(t, q) for t, q in places if q]
        for size in (0, 5, 10, 20, 40):
            hits, seen = np.zeros(2), []
            for _ in range(200):
                new = [(t.rolled(x, size), t.c[:, t.around(x)]) for t, q in places for x in [rng.choice(q)]]
                r = [test([(v[i], o[i]) for v, o in new], rng, 800) for i in range(2)]
                hits += [p < .025 and s > 0 for s, _, p, _ in r]
                seen.append([s for s, *_ in r])
            print(f"calls {len(places)}, roll of {size:2} degrees: " + " | ".join(f"{m} {100 * s:+.1f} found {h / 200:.2f}" for m, s, h in zip(NAMES, np.mean(seen, 0), hits)), flush=True)
        return
    for own, label in ((1, "own calls"), (0, "calls of others, guard")):
        rows = [(name, t.c[:, a], t.c[:, t.around(a)]) for name, t in tags.items() for a in t.calls(own)]
        print(f"{label}: {len(rows)}, tags {len({r[0] for r in rows})}")
        for i, m in enumerate(NAMES):
            real, half, p, _ = test([(v[i], o[i]) for _, v, o in rows], rng)
            less = test([(v[i], o[i]) for n, v, o in rows if n != "sw061b"], rng)
            days = {}
            for n, v, o in rows:
                days.setdefault(n[:-1], []).append(rank(v[i], o[i]))
            print(f"   {m:12} {100 * real:+5.1f} rank points ({100 * (real - half):+.1f} to {100 * (real + half):+.1f})  p {p:.4f}  dates above zero {sum(np.mean(x) > 0 for x in days.values())}/{len(days)}  without sw061b {100 * less[0]:+.1f} one-sided p {less[3]:.4f}")


if __name__ == "__main__":
    main()
