"""Do two companions off Norway leave the surface within two minutes of each other? two_minutes.py Supplementary_data.Rdata [--plan S06]

Depth is given once a minute. The moment of leaving 10 m is read from the line through the first two samples of the dive.
--plan S06   how well that works on six Dominica tags with fine depth, and the power. No departure is compared with a companion's.
Rules: plan.md"""
import hashlib
import sys
import warnings
from pathlib import Path

import numpy as np

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIR = ("sw19_241a", "sw19_241b")
SURFACE, DEEP, NEAR, SHIFT, HOUR, FIRST = 10.0, 200.0, 120.0, 2400.0, 3600.0, 3


def leave(t, z):
    """seconds at which each dive below DEEP leaves SURFACE, from depth at whole minutes"""
    down, out = z >= SURFACE, []
    a = np.flatnonzero(down[1:] & ~down[:-1]) + 1
    for i in a:
        j = i + np.argmax(~down[i:]) if (~down[i:]).any() else len(z)
        if np.nanmax(z[i:j]) < DEEP or i + 1 >= len(z):
            continue
        speed = max((z[i + 1] - z[i]) / (t[i + 1] - t[i]), .2)
        out.append(np.clip(t[i] - (z[i] - SURFACE) / speed, t[i - 1], t[i]))
    return np.array(out)


def load(path):
    import rdata
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA, "another file"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x = rdata.read_rda(path)
    m = x["mtab"].copy()
    m["base"] = x["fitBool_baseline"]
    out = {}
    for k, d in m.groupby(m["ind"].astype(str)):
        if len(d):
            d = d.sort_values("datetime")
            out[k] = d["datetime"].to_numpy(float), d["depth_first"].to_numpy(float), d["base"].to_numpy(bool)
    return out


def test(a, b, rng, near=NEAR, shift=SHIFT, n=9999, least=0.0):
    """departures a with one of b within `near`; chance: the record of b slides by `least` to `shift` seconds either way"""
    real = (abs(a[:, None] - b).min(1) <= near).sum()
    move = rng.uniform(least, shift, n) * rng.choice([-1, 1], n)
    null = np.array([(abs(a[:, None] - b - s).min(1) <= near).sum() for s in move])
    return real, null, (1 + (null >= real).sum()) / (n + 1)


def pick(D, x, y, first=FIRST, base=True):
    """departures of x from hour `first` after the later tagging, while both records run, in minutes without sonar; all of y"""
    (t, z, k), (u, w, _) = D[x], D[y]
    a, b = leave(t, z), leave(u, w)
    keep = (a >= max(t[0], u[0]) + first * HOUR) & (a <= min(t[-1], u[-1]))
    if base:
        keep &= k[np.clip(np.searchsorted(t, a) - 1, 0, len(t) - 1)]
    return a[keep], b


def plan(D, folder):
    from scipy.io import loadmat
    err = []
    for name in ("sw14_119a", "sw15_061b", "sw15_078a", "sw15_090a", "sw15_091b", "sw16_133a"):
        m = loadmat(next(Path(folder).glob(name + "prh*.mat")), variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        down = p >= SURFACE
        a = np.flatnonzero(down[1:] & ~down[:-1]) + 1
        b = np.flatnonzero(~down[1:] & down[:-1]) + 1
        true = np.array([i / fs for i in a if p[i:b[np.searchsorted(b, i)] if b[-1] > i else None].max() >= DEEP])
        for start in range(0, 60, 7):
            i = np.arange(int(start * fs), len(p), int(60 * fs))
            got = leave(i / fs, p[i])
            err += [g - true[abs(true - g).argmin()] for g in got]
    err = np.array(err)
    print(f"leaving 10 m from depth once a minute, Dominica: error median {np.median(err):+.0f} s, 90% within {np.percentile(abs(err), 90):.0f} s, over 60 s in {(abs(err) > 60).mean():.1%}")
    a, b = pick(D, *PAIR)
    print(f"{PAIR[0]}: {len(a)} departures that count, {PAIR[1]}: {len(b)} departures in all, median from one to the next {np.median(np.diff(b)) / 60:.0f} min")
    rng = np.random.default_rng(20261223)
    for q in (0, .1, .2, .3, .5):
        hit = []
        for _ in range(300):
            c = b + rng.uniform(-SHIFT, SHIFT)
            for k in range(len(c)):
                j = abs(a - c[k]).argmin()
                if abs(a[j] - c[k]) < 900 and rng.random() < q:
                    c[k] = a[j] + rng.uniform(-90, 90)
            hit.append(test(a, c, rng, n=299)[2] <= .05)
        print(f"  if a companion due within 15 min joins in {q:.0%} of cases: passes in {np.mean(hit):.0%}")
    for wide in (5, 10, 15):
        both = [[], []]
        for _ in range(300):
            c = np.sort(a + rng.uniform(-wide * 60, wide * 60, len(a)))
            both[0].append(test(a, c, rng, n=299)[2] <= .05)
            both[1].append(test(a, c, rng, n=299, least=180, shift=480)[2] <= .05)
        print(f"  whales that dive in step, but only to within {wide} min: passes in {np.mean(both[0]):.0%}, the stricter comparison in {np.mean(both[1]):.0%}")


def main():
    D = load(sys.argv[1])
    if "--plan" in sys.argv:
        plan(D, sys.argv[3])
        return
    rng = np.random.default_rng(20261223)
    a, b = pick(D, *PAIR)
    r, null, p = test(a, b, rng)
    print(f"{len(a)} departures of {PAIR[0]}: {r} with one of {PAIR[1]} within 2 min, by chance {null.mean():.1f}, p {p:.4f}")
    r, null, q = test(a, b, rng, least=180, shift=480)
    print(f"  against the companion's record slid by only 3 to 8 min: by chance {null.mean():.1f}, p {q:.4f}")
    print("->", "not repeated" if p > .05 else "repeated" if q <= .05 else "in step, but no closer than that")


if __name__ == "__main__":
    main()
