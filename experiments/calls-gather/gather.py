#!/usr/bin/env python3
"""After more calling, does a pilot whale group swim closer together at the next look?

python3 gather.py TABLE.xlsx --power    shifted sound only, never the true alignment
python3 gather.py TABLE.xlsx --score    the planned score
Needs numpy and openpyxl.
"""
import argparse, collections, hashlib, sys
import numpy as np
import openpyxl

SHA = "229dac59b64dca1d2a6abf5ed207fd020c1ed37e713d1bf72eafc2afc5577dcb"
STEP = {"VTight": 0, "Tight": 1, "Loose": 2, "VLoose": 3, "Solitary": 4}
LIMIT = 0.20                                   # SD of the target per SD of calling
T975 = {7: 2.447, 6: 2.571}                    # Student's t, tags less one
MAXGAP = 10                                    # minutes between looks


def read(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA:
        sys.exit("input differs from the pinned file")
    rows = list(openpyxl.load_workbook(path, data_only=True).active.iter_rows(values_only=True))
    tags = collections.OrderedDict()
    for r in (dict(zip(rows[0], x)) for x in rows[1:] if x[1]):
        call = r["NONINFL_sec"] + r["INFL_sec"] + r["HIGHLYINFL_sec"]
        total = call + r["CLICKS_sec"] + r["SILENCE_sec"]
        tags.setdefault(r["TAG_ID"], []).append((r["DATETIME"].timestamp() / 60, call / total if total else np.nan,
            r["CLICKS_sec"] / total if total else np.nan, STEP[r["IND_SPACING_cat"]], r["MAX_DEPTH_BIN"],
            float(r["FORAGING_NONFORAGING_period"] == "FOR"), float(r["GROUP_SIZE"])))
    return {k: np.array(v, float) for k, v in tags.items()}


class Cases:
    """Look t: sound heard in the bin that ends at look t. Target: spacing at look t+1 less spacing at look t."""

    def __init__(self, tags):
        self.tags, X, y, self.at = tags, [], [], []
        for k, (name, a) in enumerate(tags.items()):
            for t in range(1, len(a) - 1):
                if a[t + 1, 0] - a[t, 0] > MAXGAP or a[t, 0] - a[t - 1, 0] > MAXGAP or np.isnan(a[t - 1:t + 2, 1:3]).any():
                    continue
                now = np.eye(5)[int(a[t, 3])][[0, 2, 3, 4]]
                X.append([*now, a[t - 1, 3], a[t, 2], np.log1p(a[t, 4]), a[t, 5], np.log(a[t, 6]), a[t + 1, 0] - a[t, 0],
                          *(float(k == j) for j in range(len(tags)))])
                y.append(a[t + 1, 3] - a[t, 3]); self.at.append((k, t))
        X, y = np.array(X), np.array(y, float)
        self.tag = np.array([k for k, _ in self.at])
        u, s, _ = np.linalg.svd(X, full_matrices=False)
        self.Q = u[:, s > s[0] * 1e-9]
        self.sd = np.sqrt(np.mean([(v - y[self.tag == k].mean()) ** 2 for v, k in zip(y, self.tag)]))
        self.y = self.clean(y / self.sd)
        c = self.column([a[:, 1] for a in tags.values()])
        self.unit = np.sqrt(np.mean([(v - c[self.tag == k].mean()) ** 2 for v, k in zip(c, self.tag)]))

    def clean(self, a):
        return a - self.Q @ (self.Q.T @ a)

    def column(self, sound, lag=0):
        return np.array([sound[k][t + lag] for k, t in self.at])

    def cue(self, sound, lag=0):
        c = np.nan_to_num(self.column(sound, lag), nan=0.0)
        return self.clean(c / getattr(self, "unit", 1))

    def slope(self, h, y=None, keep=slice(None)):
        y = self.y if y is None else y
        return h[keep] @ y[keep] / (h[keep] @ h[keep])

    def interval(self, h, y=None):
        """One tag left out at a time, Student's t."""
        n = len(self.tags)
        one = np.array([self.slope(h, y, self.tag != k) for k in range(n)])
        se = np.sqrt((n - 1) / n * ((one - one.mean()) ** 2).sum())
        b = self.slope(h, y)
        return b, b - T975[n] * se, b + T975[n] * se, one


def shifted(sound, rng):
    """The sound of each tag turned round by at least three looks."""
    return [np.roll(s, rng.integers(3, len(s) - 2)) for s in sound]


def chance(C, h, sound, rng, draws, y=None):
    b = abs(C.slope(h, y))
    n = [abs(C.slope(C.cue(shifted(sound, rng)), y)) for _ in range(draws)]
    return (1 + sum(v >= b - 1e-12 for v in n)) / (draws + 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("table"); ap.add_argument("--power", action="store_true"); ap.add_argument("--score", action="store_true")
    a = ap.parse_args()
    tags = read(a.table); C = Cases(tags); sound = [v[:, 1] for v in tags.values()]
    print(f"{len(C.y)} looks, {len(tags)} tags, 1 SD of the change = {C.sd:.2f} steps, 1 SD of calling = {C.unit:.3f} of the time")
    if a.power:
        rng = np.random.default_rng(1)
        for plant in (0, .1, .15, .2, .3):
            hit = small = cover = 0
            for _ in range(300):
                s = shifted(sound, rng); h = C.cue(s); y = C.y + plant * h
                b, lo, hi, _ = C.interval(h, y)
                hit += chance(C, h, s, rng, 199, y) <= .05 and (lo > 0 or hi < 0)
                small += -LIMIT < lo and hi < LIMIT; cover += lo <= plant <= hi
            print(f"planted {plant:.2f}: found {hit / 300:.0%}, 'smaller than {LIMIT}' {small / 300:.0%}, interval holds it {cover / 300:.0%}")
    elif a.score:
        rng = np.random.default_rng(20261226)
        h = C.cue(sound); b, lo, hi, one = C.interval(h)
        print(f"calling before look t      {b:+.3f} SD per SD ({lo:+.3f} to {hi:+.3f}), p {chance(C, h, sound, rng, 9999):.4f}")
        print("  one tag left out         " + "  ".join(f"{n} {v:+.3f}" for n, v in zip(tags, one)))
        for lag, name in ((1, "calling between the looks"), (2, "calling after look t+1   ")):
            if lag == 2 and any(t + 2 >= len(list(tags.values())[k]) for k, t in C.at):
                sub = np.array([t + 2 < len(list(tags.values())[k]) for k, t in C.at])
                s2 = [np.append(s, 0.0) for s in sound]
            else:
                sub, s2 = np.ones(len(C.y), bool), sound
            print(f"{name}  {C.slope(C.cue(s2, lag), None, sub):+.3f}")
    else:
        sys.exit("choose --power or --score")
