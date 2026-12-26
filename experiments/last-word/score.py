"""Does the last call before a silence differ from other late calls of the exchange? See plan.md.

Usage: python3 -I experiments/last-word/score.py S19A.csv --planted | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.stats

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MEASURES = ["opener", "switch", "slowness"]


def disputed(d):
    """Rows of one coda credited to the wearers of two tags on one date: same clicks, one clock offset."""
    own = d[d.Focal == 1]
    gaps, skip = own[[f"ICI{k}" for k in range(1, 41)]].fillna(0), set()
    for _, g in own.groupby(own.Tag.str[:-1]):
        tags = sorted(g.Tag.unique())
        for i, one in enumerate(tags):
            for two in tags[i + 1:]:
                a, b = g.index[g.Tag == one], g.index[g.Tag == two]
                r, c = np.nonzero(np.abs(gaps.loc[a].values[:, None] - gaps.loc[b].values).max(2) < .002)
                if len(r):
                    lag = d.TsTo[a[r]].values - d.TsTo[b[c]].values
                    ok = np.abs(lag - np.median(lag)) < 1
                    skip |= set(a[r[ok]]) | set(b[c[ok]])
    return sorted(skip)


def read(path):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    d = pd.read_csv(path)
    d = d[d.Tag != "sw133b"].copy()
    d["doubt"] = False
    d.loc[disputed(d), "doubt"] = True
    d["day"] = d.Tag.str[:-1]
    keep = d.groupby(["day", "Tag"]).size().reset_index(name="n").sort_values(["n", "Tag"]).groupby("day").tail(1).Tag
    d = d[d.Tag.isin(keep)].sort_values(["Tag", "TsTo"]).reset_index(drop=True)
    y = np.log(d.Duration.where((d.Duration > 0) & d.nClicks.between(3, 10) & ~d.doubt))
    g = y.groupby([d.Tag, d.Whale, d.guy_coda_type, d.nClicks])
    # against the mean of the other calls of the group, so that a slow call does not raise its own reference
    n = g.transform("count")
    d["slowness"] = ((y - g.transform("mean")) * n / (n - 1)).where(n >= 5)
    return d


def exchanges(d, silence=10, follow=600):
    """One array per exchange: rows of calls, columns of the three measures."""
    out = []
    for tag, g in d.groupby("Tag"):
        on, off = g.TsTo.values, np.maximum.accumulate(g.TsTo.values + g.Duration.values)
        cut = np.r_[0, np.flatnonzero(on[1:] - off[:-1] >= silence) + 1, len(on)]
        for a, b in zip(cut, cut[1:]):
            q = g.iloc[a:b]
            if len(q) < 6 or q.Whale.nunique() < 2 or b == len(on) or on[b] - off[b - 1] > follow:
                continue
            who, kind, doubt = q.Whale.values, q.guy_coda_type.astype(str).values, q.doubt.values
            opener = np.where(doubt | doubt[0], np.nan, who == who[0])
            switch, last = np.full(len(q), np.nan), {}
            for i, (w, k) in enumerate(zip(who, kind)):
                if not doubt[i]:
                    if w in last:
                        switch[i] = k != last[w]
                    last[w] = k
            out.append((tag[:-1], np.c_[opener, switch, q.slowness.values]))
    return out


class Test:
    """Exchanges whose last call has a value, with the values of their second half."""

    def __init__(self, sets, m, back=0):
        self.late, self.day = [], []
        for day, x in sets:
            v = x[len(x) // 2:, m]
            if back:
                v = np.r_[v[:-1 - back], v[-1 - back]] if len(v) > back + 1 else v[:0]
            if len(v) and np.isfinite(v[-1]) and np.isfinite(v).sum() >= 2:
                self.late.append(v[np.isfinite(v)])
                self.day.append(day)
        n = pd.Series(self.day).value_counts()
        ok = [n[q] >= 3 for q in self.day]
        self.late, self.day = [v for v, o in zip(self.late, ok) if o], [q for q, o in zip(self.day, ok) if o]
        code = pd.factorize(np.array(self.day))[0]
        self.weight = 1 / np.bincount(code)[code] / (code.max() + 1)
        self.code = code

    def gain(self, v, i):
        return (v[i] - v.mean()) * len(v) / (len(v) - 1)

    def null(self, rng, k=10000, late=None):
        late = late or self.late
        return np.sum([w * self.gain(v, rng.integers(len(v), size=k)) for v, w in zip(late, self.weight)], 0)

    def parts(self):
        return np.array([self.gain(v, len(v) - 1) for v in self.late])


def main():
    rng = np.random.default_rng(1)
    sets = exchanges(read(sys.argv[1]))
    print(f"exchanges {len(sets)}, dates {len({d for d, _ in sets})}, median calls {np.median([len(x) for _, x in sets]):.0f}")
    for m, name in enumerate(MEASURES):
        t = Test(sets, m)
        days = t.code.max() + 1
        if "--planted" in sys.argv:
            line = []
            for size in ((0, .05, .10, .20) if name == "slowness" else (0, .1, .2, .3)):
                hits = 0
                for _ in range(200):
                    late, got = [], []
                    for v in t.late:
                        v, j = v.copy(), rng.integers(len(v))
                        if name == "slowness":
                            v[j] += np.log(1 + size)
                        elif rng.random() < size:
                            v[j] = 1
                        late.append(v)
                        got.append(t.gain(v, j))
                    null, real = t.null(rng, 1000, late), np.array(got) @ t.weight
                    signs = np.bincount(t.code, np.array(got) * t.weight)
                    hits += np.mean(np.abs(null - null.mean()) >= abs(real - null.mean())) < .05 / 3 and np.mean(np.sign(signs) == np.sign(real)) >= 2 / 3
                line.append(f"{100 * size:.0f}% found {hits / 200:.2f}")
            print(f"{name:9} exchanges {len(t.late)}, dates {days}:", ", ".join(line), flush=True)
            continue
        for back in (0, 1, 2):
            t = Test(sets, m, back)
            real, null = t.parts() @ t.weight, t.null(rng)
            signs = np.bincount(t.code, t.parts() * t.weight)
            half = np.quantile(np.abs(null - null.mean()), .95)
            p = (1 + np.sum(np.abs(null - null.mean()) >= abs(real - null.mean()))) / 10001
            show = lambda v: f"{100 * (np.exp(v) - 1):+.1f}%" if name == "slowness" else f"{100 * v:+.1f} points"
            v = np.array([np.average(t.parts()[t.code == c]) for c in range(t.code.max() + 1)])
            wide = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
            print(f"{name:9} {'last call' if not back else f'{back} before the last':17} exchanges {len(t.late):3}  dates {t.code.max() + 1:2}  {show(real)} ({show(real - half)} to {show(real + half)})  p {p:.4f}  dates above zero {np.sum(signs > 0)}, t interval over dates {show(real - wide)} to {show(real + wide)}")


if __name__ == "__main__":
    main()
