"""Does a listening whale roll or turn to one side? See plan.md.

Usage: python3 -I experiments/which-ear/score.py S19A.csv S06_DIR --planted | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
W, SHIFTS = 10, 1000


class Tag:
    def __init__(self, folder, name, day, calls):
        m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"sw??_{name[2:]}prh*.mat")), variable_names=["pitch", "roll", "head", "fs"])
        fs = float(m["fs"].squeeze())
        at = np.round(np.arange(0, int(len(m["pitch"]) / fs) * 10) * fs / 10).astype(int)
        at = at[at < len(m["pitch"])]
        at = at[:len(at) // 10 * 10]
        pitch, roll, head = (m[k].ravel()[at] for k in ("pitch", "roll", "head"))
        self.name, self.day, self.calls = name, day, calls
        self.raw = roll, pitch
        side = np.sin(roll) * np.cos(pitch)
        good = np.isfinite(side + head).reshape(-1, 10).all(1)
        side = np.where(np.isfinite(side), side, 0).reshape(-1, 10).mean(1)
        steep = np.abs(np.where(np.isfinite(pitch), pitch, 0)).reshape(-1, 10).max(1) > np.pi / 3
        h = np.where(np.isfinite(head), head, 0)[::10]
        step = np.degrees(np.angle(np.exp(1j * np.diff(h, append=h[-1]))))
        self.up = np.sin(np.where(np.isfinite(pitch), pitch, 0)[::10])
        self.step = step
        self.sums = {"Roll": np.r_[0, np.cumsum(side)], "Turn": np.r_[0, np.cumsum(step)]}
        n = len(side)
        t = np.arange(2 * W, n - W - 3)
        bad = {"Roll": np.r_[0, np.cumsum(~good)], "Turn": np.r_[0, np.cumsum(~good | steep)]}
        self.fine = {k: np.zeros(n, bool) for k in bad}
        for k, b in bad.items():
            self.fine[k][t] = b[t + W + 3] == b[t - 2 * W]
        near = np.zeros(n + 1200)
        for a in np.concatenate(list(calls.values())):
            near[max(0, int(a[0]) - 600):int(a[0]) + 600] = 1
        self.near = near[:n] > 0
        self.n, self.fit = n, {}
        for k in self.sums:
            self.refit(k)

    def refit(self, k):
        i = np.flatnonzero(self.near & self.fine[k])[::3]
        self.fit[k] = np.linalg.lstsq(self.before(k, i), self.after(k, i + 1), rcond=None)[0] if len(i) > 50 else None

    def planted(self, k, who, offset, degrees):
        """Score after a lean or turn is written into the record for the 10 s after every moved call."""
        old = self.sums[k], self.fit[k]
        c = self.calls[who]
        moved = np.zeros(self.n, bool)  # overlapping windows count once
        for a, b in c[:, :2] + offset:
            a, b = int(np.floor(a)), int(np.ceil(b))
            b = min(b, a + 3)
            if 0 <= a and b + W <= self.n:
                moved[b:b + W] = True
        if k == "Roll":
            roll, pitch = self.raw
            side = np.sin(roll + np.radians(degrees) * np.repeat(moved, 10)) * np.cos(pitch)
            self.sums[k] = np.r_[0, np.cumsum(np.where(np.isfinite(side), side, 0).reshape(-1, 10).mean(1))]
        else:
            self.sums[k] = np.r_[0, np.cumsum(self.step + moved * degrees / W)]
        self.refit(k)
        out = self.score(k, who, offset)
        self.sums[k], self.fit[k] = old
        return out

    def window(self, k, a, b):
        v = self.sums[k][b] - self.sums[k][a]
        return v / W if k == "Roll" else v

    def after(self, k, last):
        return self.window(k, last, last + W)

    def before(self, k, first):
        return np.c_[np.ones(len(first)), self.window(k, first - W, first), self.window(k, first - 2 * W, first - W), self.up[first]]

    def score(self, k, who, offset):
        """Mean of what is left at the calls after one shift; NaN with fewer than 10 calls."""
        c = self.calls[who]
        if not len(c) or self.fit[k] is None:
            return np.nan
        first, last = np.floor(c[:, 0] + offset).astype(int), np.ceil(c[:, 1] + offset).astype(int)
        ok = (first >= 2 * W) & (first < self.n - W - 3)
        first, last = first[ok], np.minimum(last[ok], first[ok] + 3)
        ok = self.fine[k][first]
        if ok.sum() < 10:
            return np.nan
        return (self.after(k, last[ok]) - self.before(k, first[ok]) @ self.fit[k]).mean()


def read(table, folder):
    if hashlib.sha256(pathlib.Path(table).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    d = pd.read_csv(table)
    d = d[(d.Tag != "sw133b") & d.Focal.notna()].sort_values("TsTo")
    out = []
    for tag, g in d.groupby("Tag"):
        calls = {w: np.c_[g.TsTo, g.TsTo + g.Duration][g.Focal == f] for w, f in (("others", 0), ("own", 1))}
        out.append(Tag(folder, tag, tag[:-1], calls))
    return out


def table(tags, k, who, rng):
    """Real score and shifted scores of every tag that has them."""
    out = []
    for t in tags:
        real = t.score(k, who, 0)
        if np.isfinite(real):
            null = np.array([t.score(k, who, o) for o in rng.uniform(60, 600, SHIFTS) * rng.choice([-1, 1], SHIFTS)])
            out.append((t.name, t.day, real, null[np.isfinite(null)]))
    return out


def mean_by_day(days, v):
    names = sorted(set(days))
    m = np.array([[d == n for d in days] for n in names], float)
    return (m / m.sum(1, keepdims=True) @ v).mean(0)


def draws(rows, rng, k=4000):
    return np.array([rng.choice(r[3], k) for r in rows])


def two_sided(real, fake):
    return (1 + np.sum(np.abs(fake - fake.mean()) >= abs(real - fake.mean()))) / (len(fake) + 1)


def planted(tags):
    """Movements are written into the record before any window is computed, and the regression is fitted again."""
    rng = np.random.default_rng(1)
    for k in ("Roll", "Turn"):
        rows = table(tags, k, "others", rng)
        use = {r[0]: r for r in rows}
        named = [t for t in tags if t.name in use]
        days = [t.day for t in named]
        null = mean_by_day(days, draws([use[t.name] for t in named], rng))
        unit = 180 / np.pi if k == "Roll" else 1
        for size in (0, 2, 5, 10, 15):
            hits, back = [], []
            for _ in range(150):
                v = []
                for t in named:
                    x = np.nan
                    while not np.isfinite(x):
                        x = t.planted(k, "others", rng.uniform(60, 600) * rng.choice([-1, 1]), size)
                    v.append(x)
                f = mean_by_day(days, np.array(v)[:, None])[0]
                hits.append(two_sided(f, null) < .0167)
                back.append(unit * (f - null.mean()))
            print(f"{k}: {size:2} degrees come back as {np.mean(back):+.1f}, found in {np.mean(hits):.2f} of sets", flush=True)


def real(tags):
    rng = np.random.default_rng(2)
    for who in ("others", "own"):
        both = {}
        for k in ("Roll", "Turn"):
            rows = table(tags, k, who, rng)
            days = [r[1] for r in rows]
            v, null = np.array([r[2] for r in rows]), draws(rows, rng)
            real_, fake = mean_by_day(days, v[:, None])[0], mean_by_day(days, null)
            scale, unit = (180 / np.pi, "degrees") if k == "Roll" else (1, "degrees")
            lo, hi = np.quantile(fake - fake.mean(), [.025, .975])
            print(f"{'E1' if k == 'Roll' else 'E2'} calls of {who:6} {k}: {scale * (real_ - fake.mean()):+.2f} {unit} ({scale * (real_ - fake.mean() - hi):+.2f} to {scale * (real_ - fake.mean() - lo):+.2f})  p {two_sided(real_, fake):.4f}  dates {len(set(days))} tags {len(rows)}  positive {np.sum(v > null.mean(1))}")
            for r in rows:
                both.setdefault(r[0], []).append(((r[2] - r[3].mean()) / r[3].std(), (rng.choice(r[3], 4000) - r[3].mean()) / r[3].std()))
        size = np.mean([np.mean([abs(a) for a, _ in v]) for v in both.values()])
        fake = np.mean([np.mean([np.abs(b) for _, b in v], 0) for v in both.values()], 0)
        print(f"E3 calls of {who:6} mean size of a tag's side {size:.3f}, shifted {fake.mean():.3f}  p {(1 + np.sum(fake >= size)) / 4001:.4f}  tags {len(both)}")


if __name__ == "__main__":
    found = read(sys.argv[1], sys.argv[2])
    planted(found) if "--planted" in sys.argv else real(found)
