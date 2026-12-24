"""Recording days needed to notice a reaction to another whale's coda.

Usage: python3 -I experiments/listener-days/power.py S19A.csv S06_DIR [--drop DATE] [--first N] [--quiet] [--pick K] [--seed N]
Needs NumPy and SciPy. See plan.md. The real response to a call is never scored:
all noise comes from cues moved away from their true times. Reactions are planted in
the movement record itself, so a reaction to one call also reaches the windows of its
neighbors. --first uses the first N calls of a date. --quiet scores only calls with no
coda in the 21 s before, neither from another whale nor from the wearer; every call can
still provoke a reaction. --pick scores K random calls of each date that has as many.
"""
import collections
import csv
import hashlib
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.stats

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTH = {"מרץ": "03", "מאי": "05"}
NAMES = ["Voice", "Dive", "Turn", "Effort"]
RATES = [0, .05, .10, .20, 1 / 3]
W, HZ, OFFSETS, DRAWS, MOST = 10, 10, 200, 4000, 200


def codas(path):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    out = collections.defaultdict(lambda: ([], []))
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        if r["Tag"] == "sw133b" or r["Focal"] == "":
            continue
        d, m, y = r["Date"].split("-")
        key = f"{y}-{MONTH.get(m, m)}-{d}", r["Tag"]
        start = float(r["TsTo"])
        if float(r["Focal"]) == 1:
            out[key][1].append(start)
        else:
            out[key][0].append(start + float(r["Duration"]))
    return {k: (np.sort(a), np.sort(b)) for k, (a, b) in sorted(out.items())}


def frames(pitch, roll, head):
    cp, sp, cr, sr, ch, sh = (f(a) for a in (pitch, roll, head) for f in (np.cos, np.sin))
    return np.stack([np.stack([cp * ch, cp * sh, sp], -1),
                     np.stack([sr * sp * ch - cr * sh, sr * sp * sh + cr * ch, -sr * cp], -1),
                     np.stack([-cr * sp * ch - sr * sh, -cr * sp * sh + sr * ch, cr * cp], -1)], -2)


def record(mat, own):
    """One tag at one value a second: depth, body axis, rotation, the wearer's calls."""
    m = scipy.io.loadmat(mat)
    fs = float(m["fs"].squeeze())
    near = np.round(np.arange(int(len(m["p"]) / fs * HZ)) * fs / HZ).astype(int)
    near = near[near < len(m["p"])]
    near = near[:len(near) // HZ * HZ]
    p, pitch, roll, head = (m[k].astype(float).ravel()[near] for k in ("p", "pitch", "roll", "head"))
    bad = ~np.isfinite(p + pitch + roll + head)
    R = frames(*(np.where(bad, 0, a) for a in (pitch, roll, head)))
    cos = (np.einsum("nij,nij->n", R[:-HZ], R[HZ:]) - 1) / 2
    rate = np.concatenate([np.degrees(np.arccos(np.clip(cos, -1, 1))), np.zeros(HZ)])
    second = lambda v: v.reshape(-1, HZ).mean(1)
    level = second(R[:, 0, 0]) + 1j * second(R[:, 0, 1])
    holes = np.concatenate([[0], np.cumsum(bad.reshape(-1, HZ).any(1))])
    n = len(holes) - 1
    t = np.arange(W, n - W - 1)
    fine = np.zeros(n, bool)
    fine[t] = holes[t + W + 1] == holes[t - W]
    return dict(p=np.where(bad, 0, p)[::HZ], level=level, up=second(R[:, 0, 2]), rate=second(rate), own=own, fine=fine)


def sums(v):
    return np.concatenate([np.zeros(1, v.dtype), np.cumsum(v)])


def measure(rec, t):
    """The four measures at times t (whole seconds) of a record."""
    voice = np.searchsorted(rec["own"], t + W, "right") > np.searchsorted(rec["own"], t, "right")
    dive = (rec["p"][t + W] - 2 * rec["p"][t] + rec["p"][t - W]) / W
    ha, hb, va, vb = halves(rec, t)
    size = np.sqrt((abs(ha) ** 2 + va ** 2) * (abs(hb) ** 2 + vb ** 2))
    turn = np.degrees(np.arccos(np.clip(((ha * np.conj(hb)).real + va * vb) / size, -1, 1)))
    total = rec["sum_rate"]
    effort = np.log((total[t + W - 1] - total[t] + 1e-6) / (total[t - 1] - total[t - W] + 1e-6))
    return np.stack([voice, dive, turn, effort])


def halves(rec, t):
    level, up = rec["sum_level"], rec["sum_up"]
    return level[t] - level[t - W], level[t + W] - level[t], up[t] - up[t - W], up[t + W] - up[t]


def totals(rec):
    return dict(rec, sum_level=sums(rec["level"]), sum_up=sums(rec["up"]), sum_rate=sums(rec["rate"]))


def react(rng, rec, z, y, top):
    """The record after clear reactions to the calls at z, whose undisturbed outcomes are y."""
    n = len(rec["p"])
    late = z[:, None] + np.arange(W)
    factor, extra = np.ones(n), np.zeros(n)
    np.maximum.at(factor, late, np.exp(np.maximum(top[3] - y[3], 0))[:, None])
    np.maximum.at(extra, late, np.maximum(top[1] - y[1], 0)[:, None])
    ha, hb, va, vb = halves(rec, z)
    size = np.sqrt((abs(ha) ** 2 + va ** 2) * (abs(hb) ** 2 + vb ** 2))
    want = np.clip((np.cos(np.radians(top[2])) * size - va * vb) / np.maximum(abs(ha) * abs(hb), 1e-9), -1, 1)
    now = np.angle(hb * np.conj(ha))
    step = np.where(y[2] < top[2], np.arccos(want) * np.where(now >= 0, 1, -1) - now, 0)
    swing = np.zeros(n)
    np.add.at(swing, z, step)
    own = np.sort(np.concatenate([rec["own"], z + rng.uniform(1e-3, W, len(z))]))
    return totals(dict(rec, p=rec["p"] + np.concatenate([[0], np.cumsum(extra)[:-1]]), own=own,
                       rate=rec["rate"] * factor, level=rec["level"] * np.exp(1j * np.cumsum(swing))))


def places(rng, rec, cues, offset):
    """Times of moved calls and up to 10 matched moments for each."""
    p, n = rec["p"], len(rec["p"])
    z = np.round(cues + offset).astype(int)
    z = z[(z >= W) & (z < n - W - 1)]
    z = z[rec["fine"][z]]
    c = z[:, None] + rng.integers(10, 301, (len(z), 60)) * rng.choice([-1, 1], (len(z), 60))
    inside = (c >= W) & (c < n - W - 1)
    c = np.where(inside, c, W)
    ok = inside & rec["fine"][c] & (np.abs(p[c] - p[z][:, None]) <= np.maximum(5, .25 * np.abs(p[z]))[:, None])
    ok &= np.cumsum(ok, 1) <= 10
    has = ok.any(1)
    return z, has, c[has], ok[has]


def library(tags, rng, first=None, quiet=False, pick=None):
    """Date scores (dates, offsets, measures, rates, uniform or half reacting twice as often)."""
    chances = sorted({q for r in RATES for q in (r, 2 * r)})
    out, dates, used = [], sorted({k[0] for k in tags}), {}
    for date in dates:
        rows, counts = [], []
        for _ in range(OFFSETS):
            got = []
            for (d, _tag), (rec, top, cues) in tags.items():
                if d != date:
                    continue
                z, has, c, ok = places(rng, rec, cues, rng.uniform(30, 600) * rng.choice([-1, 1]))
                if not has.any():
                    continue
                if quiet:
                    own = rec["own"]
                    calm = np.concatenate([[True], np.diff(z) >= 21])
                    calm &= np.searchsorted(own, z, "right") == np.searchsorted(own, z - 21)
                    c, ok = c[calm[has]], ok[calm[has]]
                    has = np.flatnonzero(has & calm)
                at, y, u = z[has], measure(rec, z), rng.random(len(z))
                scores = []
                for q in chances:
                    now = react(rng, rec, z[u < q], y[:, u < q], top) if (u < q).any() else rec
                    scores.append(measure(now, at) - np.where(ok, measure(now, c), 0).sum(2) / ok.sum(1))
                got.append((np.array(scores), at))
            each = np.concatenate([g[0] for g in got], 2) if got else np.empty((len(chances), 4, 0))
            if first and got:
                each = each[:, :, np.argsort(np.concatenate([g[1] for g in got]), kind="stable")[:first]]
            counts.append(each.shape[2])
            if pick and each.shape[2] >= pick:
                each = each[:, :, rng.choice(each.shape[2], pick, replace=False)]
            if each.shape[2] < (pick or 5):
                rows.append(np.full((4, len(RATES), 2), np.nan))
                continue
            mean = dict(zip(chances, each.mean(2)))
            rows.append(np.stack([np.stack([mean[r], mean[2 * r]], -1) for r in RATES], 1))
        used[date] = int(np.median(counts))
        out.append(rows)
    out = np.array(out)
    keep = np.isfinite(out[:, :, 0, 0, 0]).mean(1) >= .5
    return out[keep], [d for d, k in zip(dates, keep) if k], used


def curves(lib, rng, half=False, signed=True):
    """Power at every N for each measure and rate."""
    dates = lib.shape[0]
    who = rng.integers(0, dates, (DRAWS, MOST))
    valid = [np.flatnonzero(np.isfinite(lib[d, :, 0, 0, 0])) for d in range(dates)]
    pick = np.empty_like(who)
    for d in range(dates):
        pick[who == d] = rng.choice(valid[d], (who == d).sum())
    x = lib[who, pick]
    if half:
        react = rng.random(who.shape) < .5
        x = np.where(react[..., None, None], x[..., 1], x[..., :1, 0])
    else:
        x = x[..., 0]
    n = np.arange(1, MOST + 1)[None, :, None, None]
    s, q = np.cumsum(x, 1), np.cumsum(x * x, 1)
    with np.errstate(all="ignore"):
        t = s / n / np.sqrt(np.maximum(q - s * s / n, 1e-30) / (n - 1) / n)
    limit = np.full(MOST, np.inf)
    limit[1:] = scipy.stats.t.ppf(.975, np.arange(1, MOST))
    limit = limit[None, :, None, None]
    return ((t > limit) if signed else (np.abs(t) > limit)).mean(0)


def n80(power):
    """Smallest N from 4 with at least 80% power there and at every larger N."""
    low = np.flatnonzero(power[3:] < .8)
    first = 4 if not len(low) else low[-1] + 5
    return int(first) if first <= MOST else None


def load(table, folder):
    tags = {}
    for (date, tag), (cues, own) in codas(table).items():
        if not len(cues):
            continue
        rec = totals(record(next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat")), own))
        near = np.arange(max(W, int(cues[0]) - 600), min(len(rec["p"]) - W - 1, int(cues[-1]) + 600))
        top = np.percentile(measure(rec, near[rec["fine"][near]]), 90, axis=1)
        top[0] = 1
        tags[date, tag] = rec, top, cues
    return tags


def main():
    option = lambda name: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None
    tags = {k: v for k, v in load(*sys.argv[1:3]).items() if k[0] != option("--drop")}
    rng = np.random.default_rng(int(option("--seed") or 20261222))
    lib, dates, used = library(tags, rng, int(option("--first") or 0), "--quiet" in sys.argv, int(option("--pick") or 0))
    have = len(dates)
    print("calls scored per date", {d: used[d] for d in dates}, "left out", {d: c for d, c in used.items() if d not in dates})
    print("dates", have)
    if "--quiet" in sys.argv:
        real = collections.Counter()
        for (date, _tag), (rec, _top, cues) in tags.items():
            calm = np.concatenate([[True], np.diff(cues) >= 21])
            real[date] += int((calm & (np.searchsorted(rec["own"], cues, "right") == np.searchsorted(rec["own"], cues - 21))).sum())
        print("calls after silence at their true times", dict(real))
    alarm = curves(lib, rng, signed=False)[have - 1, :, 0]
    print("false alarms", dict(zip(NAMES, alarm.round(4).tolist())))
    for label, power in (("every date reacts", curves(lib, rng)), ("half of dates react", curves(lib, rng, True))):
        print(label)
        for i, name in enumerate(NAMES):
            for j, q in enumerate(RATES[1:], 1):
                print(f"  {name:6} q {q:.2f}  N80 {n80(power[:, i, j])}  power at 3 6 9 {have} 30 dates",
                      *power[[2, 5, 8, have - 1, 29], i, j].round(3))


if __name__ == "__main__":
    main()
