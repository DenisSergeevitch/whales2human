"""Looks after the count, none of them planned

    python3 after.py long                      how many silences of an hour or more, on how many tags, and how much of the time at the surface they hold
    python3 after.py lost                      if some of the long silences are dives whose clicks are missing in the table
    python3 after.py pairs clall.txt S06       would a station that hears a companion too do better? Tags worn at the same time off Dominica
    python3 after.py on clall.txt S06          the count from measured depth once more, only while the tag was on the whale
    python3 after.py seen FILES                a whale that has been silent for half an hour: would somebody who looks have had a chance? FILES as for rules.py"""

import pathlib
import sys

import numpy as np
import pandas as pd
import silence as S

SURFACE = 15  # m

# Seconds to add to the clock of each tag to get that of the first one, from shared calls (#429, as in experiments/pace_transfer.py)
DAYS = [{"sw14_119a": 0, "sw14_119b": 1870.17}, {"sw15_061b": 0, "sw15_061c": 3833.84}, {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84}, {"sw15_090a": 0, "sw15_090b": 1449.72},
        {"sw15_091a": 0, "sw15_091b": 2011.47}]


def long():
    k = pd.read_csv(S.HERE / "silences.csv")
    k["top"] = np.maximum(k.minutes - S.UP - S.DOWN, 0)
    for name, x in [("all", k), *k.groupby("place")]:
        n = x[x.minutes >= 60]
        print(f"{name}: {len(n)} of {x.minutes.notna().sum()} silences last an hour or more, on {n.tag.nunique()} of {x.tag.nunique()} tags. They hold {n.top.sum() / x.top.sum():.0%} of the time at the surface. Longest {x.minutes.max() / 60:.1f} h")


def lost(times=1000):
    """Off Dominica two of eleven silences of an hour or more hid a dive whose clicks are not listed (T-1326). What if it is so elsewhere?"""
    rng = np.random.default_rng(1)
    k = pd.read_csv(S.HERE / "silences.csv").dropna()
    for name, places in (("places with groups of females", S.GROUPS), ("grown males", S.MALES)):
        x = k[k.place.isin(places)]
        doubt = ((x.minutes >= 60) & (x.place != "Dominica")).to_numpy()
        c = [S.share(x.minutes.to_numpy()[~(doubt & (rng.random(len(x)) < 2 / 11))], [30, 60]) for _ in range(times)]
        print(f"{name}: with 2 of 11 long silences outside Dominica left out by lot 30 min cover {np.mean(c, 0)[0]:.0%} ({np.percentile(c, 2.5, 0)[0]:.0%} to {np.percentile(c, 97.5, 0)[0]:.0%}), 60 min {np.mean(c, 0)[1]:.0%}")


def load(path, folder):
    sys.path.insert(0, str(S.HERE.parents[1] / "tools"))
    import s06

    c, out = S.clicks(path), {}
    for tag in S.DOMINICA:
        t = np.sort(c.sss[c.tag == tag].to_numpy())
        if tag in S.LOST:
            t = np.sort(np.concatenate([t, *(np.arange(a + 60 * S.DOWN, b - 60 * S.UP, 1.0) for a, b in S.LOST[tag])]))
        out[tag] = t, np.ravel(s06.loadmat(str(pathlib.Path(folder) / f"{tag}prh10.mat"))["p"]).astype(float)[::10]
    return out


def ago(now, x):
    return (now - x[np.maximum(np.searchsorted(x, now, "right") - 1, 0)]) / 60


def pairs(path, folder):
    data = load(path, folder)
    rows = []
    for day in DAYS:
        for tag, shift in day.items():
            t, p = data[tag]
            now = np.arange(len(p)) + shift
            others = [data[o][0] + s for o, s in day.items() if o != tag]
            # while both records run, from the first to the last click of each
            both = np.any([(now > o[0]) & (now < o[-1]) for o in others], 0)
            k = (now > t[0] + shift) & (p < 15) & both
            if k.sum() < 60:
                continue
            alone = ago(now[k], t + shift)
            group = np.minimum(alone, np.min([np.where(now[k] > o[0], ago(now[k], o), np.inf) for o in others], 0))
            rows.append((tag, k.sum(), [(alone <= h).sum() for h in S.HOLD], [(group <= h).sum() for h in S.HOLD]))
            print(f"  {tag}: {k.sum() / 3600:.1f} h above 15 m, 30 min cover {np.mean(alone <= 30):.0%} by its own clicks, {np.mean(group <= 30):.0%} with {'those of the other two' if len(others) > 1 else 'those of the other'}")
    n = sum(r[1] for r in rows)
    print("hold, min       ", " ".join(f"{h:>5d}" for h in S.HOLD))
    for name, i in (("its own clicks  ", 2), ("with companions ", 3)):
        print(name, " ".join(f"{100 * v:4.0f}%" for v in np.sum([r[i] for r in rows], 0) / n))


def on(path, folder):
    known = pd.read_csv(S.HERE.parent / "behaviour-labels/deployments.csv").set_index("tag")
    total, seen = 0, np.zeros(len(S.HOLD))
    for tag, (t, p) in load(path, folder).items():
        now = np.arange(len(p), dtype=float)
        k = (now > max(t[0], known.on_whale_s[tag])) & (now < known.off_whale_s[tag]) & (p < 15)
        total, seen = total + k.sum(), seen + [(ago(now[k], t) <= h).sum() for h in S.HOLD]
        if t[0] < known.on_whale_s[tag]:
            print(f"  {tag}: {np.sum(t < known.on_whale_s[tag])} listed clicks before the tag was on the whale")
    print("hold, min", " ".join(f"{h:>5d}" for h in S.HOLD), "\ncovered  ", " ".join(f"{100 * v:4.0f}%" for v in seen / total))


def seen(*files):
    """Off Dominica, at the moments of the second count with 30 min of silence behind them: how deep is the whale, and for how much of these 30 min was its tag less than 2 m deep?"""
    import rules as R

    listed, _ = R.load(*files)
    rows = []
    for tag, p in R.pressure(files[5]).items():
        x = listed[tag]
        now = np.arange(x["t"][0] + 3600, min(x["t"][-1], len(p) - 1), R.STEP)
        a, ok = R.ago(now, x["t"], x["holes"])
        for s in now[ok & (a >= 30)].astype(int):
            w = p[s - 1800 : s]
            rows.append((tag, p[s], np.nanmin(w), np.mean(w < 2), np.mean(w < SURFACE)))
    k = pd.DataFrame(rows, columns=["tag", "now", "least", "top", "shallow"])
    print(f"{len(k) / 6:.0f} min of such moments on {k.tag.nunique()} of 23 tags")
    print(f"now above 2 m {np.mean(k.now < 2):.0%}, above 15 m {np.mean(k.now < 15):.0%}, deeper than 50 m {np.mean(k.now > 50):.0%}")
    print(f"came above 2 m at least once in the 30 min: {np.mean(k.least < 2):.0%}. Part of the 30 min above 2 m: middle {k.top.median():.0%}, one in ten under {k.top.quantile(0.1):.0%}. Above 15 m: middle {k.shallow.median():.0%}")
    print("tag by tag, minutes of such moments and the middle part of the 30 min above 2 m:", ", ".join(f"{tag} {len(x) / 6:.0f} ({x.top.median():.0%})" for tag, x in k.groupby("tag")))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    todo = {("long", 0): long, ("lost", 0): lost, ("pairs", 2): pairs, ("on", 2): on, ("seen", 7): seen}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
