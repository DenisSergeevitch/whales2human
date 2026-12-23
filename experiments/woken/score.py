"""Does a silent listener swim harder after another whale breaks the silence? See plan.md.

Usage: python3 -I experiments/woken/score.py S19A.csv S06_DIR --planted | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Tag:
    def __init__(self, path, g):
        m = scipy.io.loadmat(path, variable_names=["p", "Aw", "fs"])
        fs, p = float(m["fs"].squeeze()), m["p"].ravel()
        self.n = n = int(len(p) / fs) - 1
        fine = np.minimum(np.round(np.arange(n * 5 + 1) * fs / 5).astype(int), len(p) - 1)
        self.effort = np.linalg.norm(np.diff(m["Aw"][fine], axis=0), axis=1).reshape(n, 5).mean(1)
        self.depth = p[fine[::5]]
        self.on, self.off, self.focal = g.TsTo.values, g.TsTo.values + g.Duration.values, g.Focal.values
        last = np.full(n, np.nan)
        for end in np.sort(self.off):
            last[min(n, int(np.ceil(end))):] = end
        self.since = np.arange(n) - last
        self.busy = np.zeros(n, bool)
        for a, e in zip(self.on, self.off):
            self.busy[int(np.ceil(a)):int(np.ceil(e))] = True
        bad = np.r_[0, np.cumsum((self.depth[:n] < 2) | ~np.isfinite(self.effort))]
        t = np.arange(17, n - 36)
        self.under = np.zeros(n, bool)
        self.under[t] = bad[t + 34] == bad[t - 17]
        mine = np.zeros(n + 60)
        for a in self.on[self.focal == 1]:
            mine[int(a)] += 1
        c = np.r_[0, np.cumsum(mine)]
        self.mine = c[np.arange(n) + 35] - c[np.maximum(np.arange(n) - 10, 0)]
        self.usable = self.under & (self.since >= 10) & ~self.busy & (self.mine == 0)
        self.q = np.flatnonzero(self.usable)
        self.sum = np.r_[0, np.cumsum(np.nan_to_num(self.effort))]

    def change(self, a, b, total=None):
        s = self.sum if total is None else total
        a, b = np.asarray(a), np.asarray(b)
        return np.log((s[np.minimum(b + 33, self.n)] - s[b + 1]) / 32) - np.log((s[a - 1] - s[a - 17]) / 16)

    def around(self, a):
        q = self.q[np.searchsorted(self.q, a - 300):np.searchsorted(self.q, a + 301)]
        ok = (np.abs(q - a) > 40) & (np.abs(self.depth[q] - self.depth[a]) <= 100) & (np.abs(np.log(self.since[q] / self.since[a])) <= np.log(2))
        return q[ok]

    def starts(self, reply):
        out = []
        for k, (a, e, f) in enumerate(zip(self.on, self.off, self.focal)):
            if np.any((np.arange(len(self.on)) != k) & (self.on <= a) & (self.off > a - 10)):
                continue
            a, e = int(a), int(np.ceil(e))
            if f != 0 or a < 30 or e > self.n - 40 or not self.since[a] >= 10 or not (self.under[a] and self.under[e]):
                continue
            own = np.any((self.focal == 1) & (self.on > a - 10) & (self.on < e + 34))
            if own == reply and len(self.around(a)) >= 15:
                out.append((a, e))
        return out


def read(table, folder):
    if hashlib.sha256(pathlib.Path(table).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    d = pd.read_csv(table)
    d = d[d.Tag != "sw133b"].sort_values("TsTo")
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
        # a planted moment meets the conditions of a real start: 15 quiet moments, none within 40 s of it
        places = []
        for t in tags.values():
            for a, _ in t.starts(False):
                own = [x for x in t.around(a) if len(t.around(x)) >= 15]
                if own:
                    places.append((t, own))
        for size in (1, 1.1, 1.2, 1.4):
            hits, seen = 0, []
            for _ in range(300):
                rows = []
                for t, q in places:
                    x = rng.choice(q)
                    others = t.around(x)
                    e = np.nan_to_num(t.effort).copy()
                    e[x + 1:x + 34] *= size
                    rows.append((t.change(x, x, np.r_[0, np.cumsum(e)]), t.change(others, others)))
                r, _, p, _ = test(rows, rng, 1000)
                hits += p < .05 and r > 0
                seen.append(r)
            print(f"starts {len(places)}, effort times {size}: {100 * np.mean(seen):+.1f} rank points, found {hits / 300:.2f}", flush=True)
        return
    for reply in (False, True):
        rows, tag = [], []
        for name, t in tags.items():
            for a, e in t.starts(reply):
                q = t.around(a)
                rows.append((t.change(a, e), t.change(q, q)))
                tag.append(name)
        tag = np.array(tag)
        days = {d: np.mean([rank(*r) for r, n in zip(rows, tag) if n[:-1] == d]) for d in sorted({n[:-1] for n in tag})}
        real, half, p, _ = test(rows, rng)
        ratio = np.exp(np.mean([v - np.mean(o) for v, o in rows]))
        less = test([r for r, n in zip(rows, tag) if n != "sw061b"], rng)
        print(f"{'wearer replies' if reply else 'silent listener':16} starts {len(rows)}  {100 * real:+.1f} rank points ({100 * (real - half):+.1f} to {100 * (real + half):+.1f})  p {p:.4f}  effort x{ratio:.2f}"
              f"  dates above zero {sum(v > 0 for v in days.values())}/{len(days)}  without sw061b {100 * less[0]:+.1f} one-sided p {less[3]:.4f} (n {np.sum(tag != 'sw061b')})")


if __name__ == "__main__":
    main()
