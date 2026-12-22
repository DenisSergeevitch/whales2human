"""Do two whales dive in step only while they are close?

range_and_step.py D --plan   precision of the ranges and power; never relates range to diving
range_and_step.py D          the score

D holds clall.txt (S429C) and Supplementary_data.Rdata (S160W). Ranges need the makers named by ../click-maker (#1338).
Prints no click times. Rules: plan.md
"""
import hashlib
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "click-maker"))
import click_maker as m  # noqa: E402

TABLE = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
ORIGIN = 1567067565.2       # UTC seconds of 0 on tag a (#505)
SOUND = 1500.0
HALF = 1800                 # seconds of depth compared on each side of a range


def depths(folder):
    """Minute depths of both whales on tag a's clock, from the pressure sensors and not from clicks."""
    import rdata
    warnings.filterwarnings("ignore")
    path = Path(folder) / "Supplementary_data.Rdata"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == TABLE, "a different table"
    x = rdata.read_rda(path)
    base, x = np.asarray(x["fitBool_baseline"], bool), x["mtab"]
    out = []
    for tag in m.TEST[:2]:
        k = (x["ind"].astype(str) == tag).to_numpy()
        out.append((x["datetime"].to_numpy(float)[k] - ORIGIN, x["depth_first"].to_numpy(float)[k], base[k]))
    return out


def ranges(clicks):
    """Time, horizontal range (one column per clock) and depth difference of every named stretch.

    Clocks: every line within 1 s and 50 ppm of 4230 s on which each named maker is heard first and no sound
    beats the straight line between the two depths, give or take 20 ms."""
    label, told, when, delay = m.usable(clicks)
    label, when, delay = label[told], when[told], delay[told]
    (ta, za), (tb, zb) = clicks[m.TEST[0]], clicks[m.TEST[1]]
    tb = tb + m.TEST[2]
    found = [x for x, k in zip(m.bouts(ta, tb), told) if k]
    deep = np.array([np.nanmedian(np.abs(np.interp(x[:, 0], ta, za) - np.interp(x.sum(1), tb, zb))) for x in found])
    middle = (when.min() + when.max()) / 2
    o, p = (v.ravel() for v in np.meshgrid(np.arange(-1, 1.0001, .01), np.arange(-50, 50.1, 1) * 1e-6))
    travel = label[:, None] * (delay[:, None] - o - p * (when[:, None] - middle))
    for slack in (.02, .05, .1, .2):
        fit = (travel > np.maximum(0, deep[:, None] / SOUND - slack)).all(0)
        if fit.any():
            break
    return when, np.sqrt(np.maximum((travel[:, fit] * SOUND) ** 2 - deep[:, None] ** 2, 0)), deep, slack


def blocks(when, away):
    """One range per block of stretches less than ten minutes apart: median over stretches, then over clocks."""
    b = np.r_[0, np.cumsum(np.diff(when) > 600)]
    each = np.array([np.median(away[b == k], 0) for k in range(b[-1] + 1)])
    return np.array([np.median(when[b == k]) for k in range(b[-1] + 1)]), each


def in_step(when, a, b):
    """Correlation of the two depths over HALF seconds on each side of each moment, where three quarters of the minutes have both."""
    out = []
    for w in when:
        t = a[0][np.abs(a[0] - w) <= HALF]
        t = t[(t >= b[0][0]) & (t <= b[0][-1])]
        out.append(np.corrcoef(np.interp(t, a[0], a[1]), np.interp(t, b[0], b[1]))[0, 1] if len(t) >= .75 * 2 * HALF / 60 else np.nan)
    return np.array(out)


def rank(x):
    return np.argsort(np.argsort(x)).astype(float)


def score(far, step):
    """Spearman correlation and one-sided p for 'farther, less in step', against every rotation and mirror image of the ranges."""
    assert np.isfinite(far).all() and np.isfinite(step).all(), "missing values cannot be ranked"
    r, s, n = rank(far), rank(step), len(far)
    turns = [np.roll(x, k) for x in (r, r[::-1]) for k in range(n)]
    null = np.array([np.corrcoef(x, s)[0, 1] for x in turns])
    return null[0], (null <= null[0] + 1e-12).mean()


def verdict(r, p):
    return "closer, more in step" if p <= .05 and r <= -.3 else "no such link shown"


if __name__ == "__main__":
    folder = sys.argv[1]
    clicks = m.read(folder + "/clall.txt")
    when, away, deep, slack = ranges(clicks)
    t, each = blocks(when, away)
    far = np.median(each, 1)
    print(f"  {len(when)} named stretches in {len(t)} blocks, {away.shape[1]} clocks fit (slack {1000 * slack:.0f} ms)")
    print(f"  horizontal range: median {np.median(far):.0f} m, {far.min():.0f} to {far.max():.0f} m; "
          f"a block's range moves by {np.median(np.ptp(each, axis=1)):.0f} m (median) across the clocks")
    print(f"  change over the day, smallest any clock allows: {np.ptp(each, axis=0).min():.0f} m")
    a, b = depths(folder)
    step = in_step(t, a, b)
    ok = np.isfinite(step)
    if sys.argv[2:] == ["--plan"]:
        rng = np.random.default_rng(20261222)
        print(f"  {ok.sum()} blocks have an hour of both depths")
        z = (rank(far[ok]) - rank(far[ok]).mean()) / rank(far[ok]).std()
        for true in (0, -.4, -.6, -.8):
            runs = []
            for _ in range(1000):
                noise = rng.standard_normal(ok.sum() + 1)
                noise = (noise[1:] + .5 * noise[:-1]) / np.sqrt(1.25)      # neighbouring hours overlap
                runs.append(verdict(*score(far[ok], true * z + np.sqrt(1 - true ** 2) * noise)) != "no such link shown")
            print(f"  true link {true:+.1f}: passes in {np.mean(runs):.0%}")
        sys.exit()
    r, p = score(far[ok], step[ok])
    print(f"  in step (depth correlation over the hour): median {np.median(step[ok]):+.2f}")
    print(f"  range against being in step: Spearman {r:+.2f}, p {p:.3f}  -> {verdict(r, p)}")
    near = far[ok] <= np.median(far[ok])
    print(f"  nearer half {np.median(step[ok][near]):+.2f}, farther half {np.median(step[ok][~near]):+.2f}")
