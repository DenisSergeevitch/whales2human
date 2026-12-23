"""Does the tagged whale move before another whale breaks a silence? See plan.md.

Usage: python3 -I experiments/moved-first/score.py S19A.csv S06_DIR --planted | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
NAMES = ("M1 turning", "M2 effort", "M3 depth")
SILENCE, W = 10, 8


class Tag:
    def __init__(self, path, g):
        m = scipy.io.loadmat(path, variable_names=["p", "pitch", "head", "Aw", "fs"])
        fs = float(m["fs"].squeeze())
        p = m["p"].ravel()
        n = int(len(p) / fs) - 1
        fine = np.minimum(np.round(np.arange(n * 5 + 1) * fs / 5).astype(int), len(p) - 1)
        whole = fine[::5]
        pitch, head = m["pitch"].ravel()[whole], m["head"].ravel()[whole]
        axis = np.c_[np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head), np.sin(pitch)]
        turning = np.degrees(np.arccos(np.clip((axis[1:] * axis[:-1]).sum(1), -1, 1)))
        effort = np.linalg.norm(np.diff(m["Aw"][fine], axis=0), axis=1).reshape(n, 5).mean(1)
        self.depth, self.n = p[whole], n
        self.series = [turning, effort, np.abs(np.diff(self.depth))]
        self.sums = [np.r_[0, np.cumsum(np.nan_to_num(v))] for v in self.series]
        self.gaps = np.r_[0, np.cumsum(~np.isfinite(sum(self.series)))]
        self.on = g.TsTo.values
        self.off = self.on + g.Duration.values
        last = np.full(n, np.nan)
        for end in np.sort(self.off):
            last[min(n, int(np.ceil(end))):] = end
        self.since = np.arange(n) - last
        self.quiet = np.flatnonzero(self.since >= SILENCE)
        self.focal, self.double = g.Focal.values, g.double.values
        self.strong = []
        for s in self.sums:
            v = (s[self.quiet] - s[self.quiet - 3]) / 3
            self.strong.append(self.quiet[v >= np.quantile(v, .9)])

    def window(self, first):
        """Three means over W seconds from `first`; NaN where the record has a hole."""
        first = np.asarray(first)
        a = np.clip(first, 0, self.n - W)
        out = np.array([(s[a + W] - s[a]) / W for s in self.sums])
        out[:, (a != first) | (self.gaps[a + W] != self.gaps[a])] = np.nan
        return out

    def starts(self, who):
        ok = (self.focal == who) & (self.on > 20) & (self.on < self.n - 20)
        if who:
            ok &= ~self.double
        at, end = np.floor(self.on[ok]).astype(int), np.ceil(self.off[ok]).astype(int)
        keep = self.since[at] >= SILENCE
        return at[keep], end[keep]

    def matched(self, t):
        q = self.quiet
        q = q[np.searchsorted(q, t - 300):np.searchsorted(q, t + 301)]
        ok = (np.abs(q - t) > 15) & (np.abs(self.depth[q] - self.depth[t]) <= 100)
        return q[ok & (np.abs(np.log(self.since[q] / self.since[t])) <= np.log(2))]

    def ranks(self, t, end=None):
        """Rank of the start and of each of its quiet moments, for three measures."""
        q = self.matched(t)
        shift = -1 - W if end is None else 1
        here = self.window([t + shift if end is None else end + shift])
        there = self.window(q + shift)
        good = np.isfinite(there).all(0)
        there = there[:, good]
        if there.shape[1] < 30 or not np.isfinite(here).all():
            return None
        order = np.sort(there, 1)
        mid = lambda row, v: (np.searchsorted(row, v, "left") + np.searchsorted(row, v, "right")) / 2 / len(row) - .5
        return np.array([mid(r, v)[0] for r, v in zip(order, here)]), np.array([mid(r, v) for r, v in zip(order, there)])


def read(table, folder):
    if hashlib.sha256(pathlib.Path(table).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    d = pd.read_csv(table)
    d = d[d.Tag != "sw133b"].sort_values("TsTo").reset_index(drop=True)
    d["day"] = d.Tag.str[:-1]
    gaps = d.filter(regex=r"^ICI\d+$").values
    d["double"] = False
    for _, g in d[d.Focal == 1].groupby("day"):
        for i in g.index:
            other = g.index[(g.Tag != d.Tag[i]) & (g.nClicks == d.nClicks[i])]
            if len(other) and (np.abs(gaps[other] - gaps[i]).max(1) < .002).any():
                d.loc[i, "double"] = True
    print("wearer codas credited to two wearers", int(d.double.sum()), "rows")
    out = {}
    for tag, g in d.groupby("Tag"):
        path = next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat"), None)
        if path:
            out[tag] = Tag(path, g)
    return out


def test(rows, rng, k=10000):
    real = np.array([r[0] for r in rows]).mean(0)
    null = np.zeros((k, 3))
    for _, there in rows:
        null += there[:, rng.integers(there.shape[1], size=k)].T
    null /= len(rows)
    p = (1 + np.sum(np.abs(null) >= np.abs(real), 0)) / (k + 1)
    return real, np.quantile(null, .975, axis=0), p


def show(name, found, rng):
    rows = [r for v in found.values() for r in v]
    real, half, p = test(rows, rng)
    without = test([r for t, v in found.items() if t != "sw061b" for r in v], rng)
    days = {}
    for t, v in found.items():
        days.setdefault(t[:-1], []).extend(r[0] for r in v)
    by_day = np.array([np.mean(v, 0) for v in days.values()])
    print(f"{name}: starts {len(rows)}, tags {len(found)}, dates {len(days)}")
    for i, m in enumerate(NAMES):
        print(f"   {m:10} {100 * real[i]:+5.1f} rank points ({100 * (real[i] - half[i]):+.1f} to {100 * (real[i] + half[i]):+.1f})  p {p[i]:.4f}   dates above zero {np.sum(by_day[:, i] > 0)}/{len(days)}   without sw061b {100 * without[0][i]:+.1f} p {without[2][i]:.4f}")


def main():
    tags = read(*sys.argv[1:3])
    rng = np.random.default_rng(1)
    if "--real" in sys.argv:
        for who, label in ((0, "another whale's call"), (1, "the wearer's own call")):
            for after in (False, True):
                found = {}
                for name, t in tags.items():
                    v = [r for a, b in zip(*t.starts(who)) if (r := t.ranks(a, b if after else None))]
                    if v:
                        found[name] = v
                show(("after " if after else "before ") + label, found, rng)
        return
    real = [(t, a) for t in tags.values() for a in t.starts(0)[0] if t.ranks(a)]
    print("starts", len(real))
    for i, m in enumerate(NAMES):
        line = []
        for share in (0, .2, .4, .6):
            hits, size = 0, []
            for _ in range(60):
                rows = []
                for t, a in real:
                    near = t.strong[i][np.abs(t.strong[i] - a) <= 300]
                    r = None
                    for _ in range(20):
                        if rng.random() < share and len(near):
                            x = rng.choice(near) + rng.integers(2, 9)
                        else:
                            x = rng.choice(t.matched(a))
                        if x < t.n and t.since[x] >= SILENCE and (r := t.ranks(x)):
                            break
                    if r:
                        rows.append(r)
                got, _, p = test(rows, rng, 1500)
                hits += p[i] < .0167
                size.append(got[i])
            line.append(f"{100 * share:.0f}%: {100 * np.mean(size):+.1f} points, found {hits / 60:.2f}")
        print(m, " | ".join(line), flush=True)


if __name__ == "__main__":
    main()
