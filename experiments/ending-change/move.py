"""Attacks on the link between a stretched ending and the caller's own descent. See plan-2.md.

Usage: python3 -I experiments/ending-change/move.py S19A.csv S06_DIR
"""
import importlib.util
import pathlib
import sys

import numpy as np
import scipy.io

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def depth(folder, tag):
    m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["p", "fs"])
    fs = float(m["fs"].squeeze())
    return m["p"].ravel()[np.round(np.arange(0, int(len(m["p"]) / fs)) * fs).astype(int)]


def speed(p, a, b):
    """Mean downward speed between whole seconds a and b."""
    return (p[b] - p[a]) / (b - a)


def left(p, first, last, w):
    """Speed after the call without what the state before it predicts."""
    y = speed(p, last, last + w)
    x = np.c_[np.ones(len(first)), speed(p, first - w, first), speed(p, first - w, first) - speed(p, first - 2 * w, first - w), np.log1p(np.maximum(p[first], 0))]
    return y - x @ np.linalg.lstsq(x, y, rcond=None)[0]


def tag_link(p, t, dur, z, w, shifts, how):
    """Correlation at each shift of one tag's calls."""
    out = np.full(len(shifts), np.nan)
    for i, o in enumerate(shifts):
        first = np.floor(t + o).astype(int)
        last = np.ceil(t + dur + o).astype(int)
        ok = (first >= 2 * w) & (last + w < len(p))
        if ok.sum() < 10:
            continue
        f, l = first[ok], last[ok]
        y = left(p, f, l, w) if how == "left" else speed(p, l, l + w) - speed(p, f - w, f)
        if y.std() > 1e-9:
            out[i] = np.corrcoef(z[ok], y)[0, 1]
    return out


def test(tags, w, rng, how="left", weight=False, drop=None):
    real, null, size = [], [], []
    for name, (p, t, dur, z) in tags.items():
        if name != drop:
            r = tag_link(p, t, dur, z, w, np.r_[0, rng.uniform(60, 600, 400) * rng.choice([-1, 1], 400)], how)
            if np.isfinite(r[0]):
                real.append(r[0])
                null.append(r[1:][np.isfinite(r[1:])])
                size.append(len(z))
    a = np.sqrt(size) if weight else np.ones(len(size))
    a = a / a.sum()
    fake = np.sum([k * rng.choice(n, 4000) for k, n in zip(a, null)], 0)
    total = a @ np.array(real)
    return total, (1 + np.sum(np.abs(fake - fake.mean()) >= abs(total - fake.mean()))) / 4001, np.array(real), fake.mean(), sum(size)


def main():
    rng = np.random.default_rng(4)
    d = s.read(sys.argv[1])
    p = {t: depth(sys.argv[2], t) for t in d.Tag.unique()}
    sets = {}
    for who, use in (("own", d.Focal == 1), ("other", d.Focal == 0)):
        for name in s.NAMES:
            sets[who, name] = {t: (p[t], g.TsTo.values, g.Duration.values, g[name].values) for t, g in d[use & d[name].notna()].groupby("Tag") if len(g) >= 10}
    line = lambda v: f"r {v[0]:+.3f}  p {v[1]:.4f}  shifted {v[3]:+.3f}  tags {len(v[2])}  above 0 {np.sum(v[2] > 0)}  calls {v[4]}"
    own = sets["own", "Ending"]
    print("C3 again, change of speed:", line(test(own, 30, rng, "change")))
    for label, who in (("M1 own calls", "own"), ("M4 calls of others", "other")):
        for name in s.NAMES:
            for w in (30, 15, 60):
                print(f"{label}, {name}, {w} s:", line(test(sets[who, name], w, rng)))
    print("M1 by tag", {t: (round(float(r), 2), len(own[t][1])) for t, r in zip(own, test(own, 30, rng)[2])})
    print("M3 weighted", line(test(own, 30, rng, weight=True)))
    for t in own:
        v = test(own, 30, rng, drop=t)
        print(f"M3 without {t}: r {v[0]:+.3f} p {v[1]:.4f}")
    steps = np.arange(-300, 301, 15)
    for label, how in (("change of speed", "change"), ("M1 rest", "left")):
        curve = np.nanmean([tag_link(*own[t], 30, steps, how) for t in own], 0)
        top = steps[np.nanargmax(curve)]
        print(f"M2 {label}: at 0 {curve[steps == 0][0]:+.3f}, largest {np.nanmax(curve):+.3f} at {top:+} s, smallest {np.nanmin(curve):+.3f}")
        print("   ", " ".join(f"{a}:{c:+.2f}" for a, c in zip(steps, curve)))


if __name__ == "__main__":
    main()
