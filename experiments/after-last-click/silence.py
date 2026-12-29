"""For how long after its last click can a sperm whale still be at the surface? plan.md says what is counted

    python3 silence.py gaps clall.txt ListOfTagsUsed.txt      every silence of six minutes or more: silences.csv (place, a number for the tag, minutes)
    python3 silence.py made                                   made-up tags through the same count
    python3 silence.py score                                  how much of the time at the surface a warning covers that stays on for so many minutes, place by place
    python3 silence.py depth clall.txt S06 S19A               the same from measured depth, 23 tags off Dominica, and with calls as well as clicks

Needs numpy and pandas, for `depth` scipy too. The click table and the tag list are those of S429C, no row of them is in this repository"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
LEAST, UP, DOWN = 6.0, 6.0, 3.0  # min: a silence that is a visit to the surface (T-2438), from the last click to the surface, from the surface to the first click
HOLD = [10, 15, 20, 30, 45, 60, 90, 120, 180]
MALES, GROUPS = ("Norway", "Kaikoura", "Delaware"), ("Dominica", "Azores", "GoM")
DOMINICA = ["sw14_106a", "sw14_106b", "sw14_114a", "sw14_114b", "sw14_119a", "sw14_119b", "sw15_061a", "sw15_061b", "sw15_061c", "sw15_078a", "sw15_078b", "sw15_078c", "sw15_085a", "sw15_090a",
            "sw15_090b", "sw15_090c", "sw15_091a", "sw15_091b", "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a", "sw16_133a"]
LOST = {"sw14_119b": [(9653, 13086), (13650, 17300)], "sw15_078c": [(27720, 30156)]}  # whole dives whose clicks the table lacks (T-2438)


def clicks(path):
    return pd.read_csv(path, names=["row", "sss", "tag", "z"], usecols=["sss", "tag"], skiprows=1, sep=" ")


def gaps(path, tags):
    known = pd.read_csv(tags, sep=" ")
    c = clicks(path)
    out = []
    for number, (tag, place, sex) in enumerate(known[["tag", "location", "sex"]].itertuples(index=False), 1):
        t = np.sort(c.sss[c.tag == tag].to_numpy()) / 60
        if tag in LOST:  # as if the whale had clicked through the dives that are missing, from three minutes after it left the surface to six before it was back
            t = np.sort(np.concatenate([t, *(np.arange(a / 60 + DOWN, b / 60 - UP, 0.02) for a, b in LOST[tag])]))
        d = np.diff(t)
        out += [(place, sex, number, round(x, 1)) for x in d[d >= LEAST]]
        if not (d >= LEAST).any():
            out.append((place, sex, number, np.nan))
    pd.DataFrame(out, columns=["place", "sex", "tag", "minutes"]).to_csv(HERE / "silences.csv", index=False)
    print(len(known), "tags,", sum(x[3] == x[3] for x in out), "silences")


def share(d, hold):
    """Of the time at the surface inside silences of d minutes, how much lies within `hold` minutes of the last click"""
    top = np.maximum(d - UP - DOWN, 0)
    return np.minimum(np.maximum(np.asarray(hold, float)[..., None] - UP, 0), top).sum(-1) / top.sum()


def needed(d, want):
    """The shortest hold, in whole minutes, that covers so much of it"""
    h = np.arange(1, 1441)
    return int(h[np.argmax(share(d, h) >= want)])


def tell(name, k, rng):
    by = [x.minutes.dropna().to_numpy() for _, x in k.groupby("tag")]
    d = np.concatenate(by)
    draws = [np.concatenate([by[i] for i in rng.integers(len(by), size=len(by))]) for _ in range(2000)]
    draws = [x for x in draws if (x > UP + DOWN).any()]
    s, b = share(d, HOLD), np.array([share(x, HOLD) for x in draws])
    n90 = np.percentile([needed(x, 0.9) for x in draws], [2.5, 97.5])
    print(f"{name}: {len(by)} tags, {len(d)} silences, middle {np.median(d):.0f} min, {np.maximum(d - UP - DOWN, 0).sum() / 60:.0f} h at the surface")
    print("   hold, min   " + " ".join(f"{h:>13d}" for h in HOLD))
    print("   covered     " + " ".join(f"{100 * v:3.0f} ({100 * a:3.0f}-{100 * z:3.0f})" for v, a, z in zip(s, *np.percentile(b, [2.5, 97.5], 0))))
    print(f"   for 90% it takes {needed(d, 0.9)} min ({n90[0]:.0f} to {n90[1]:.0f}). Without silences of an hour or more, as if each hid a dive: {needed(d[d < 60], 0.9)} min")
    at = HOLD.index(30)
    return s[at], *np.percentile(b[:, at], [2.5, 97.5])


def score():
    rng = np.random.default_rng(1)
    k = pd.read_csv(HERE / "silences.csv")
    print("A WARNING THAT STAYS ON FOR SO MANY MINUTES AFTER THE LAST CLICK OF THE WHALE COVERS SO MUCH OF ITS TIME AT THE SURFACE, %")
    m, g = tell("Grown males (Norway, Kaikoura, south of Georges Bank)", k[k.place.isin(MALES)], rng), tell("Places with groups of females (Dominica, Azores, Gulf of Mexico)", k[k.place.isin(GROUPS)], rng)
    say = lambda s, above: "yes" if (s[1] >= 0.9 if above else s[2] < 0.9) else "no" if (s[2] < 0.9 if above else s[1] >= 0.9) else "cannot tell"
    print("ANSWER: 30 minutes cover 90% for grown males:", say(m, True) + ". They do not where there are groups of females:", say(g, False))
    print("place by place")
    for place, x in k.groupby("place"):
        tell(place, x, rng)
    for name, x in (("Females, known", k[k.sex.isin(["F", "AF"])]), ("Males, known", k[k.sex.isin(["M", "PM", "JM"])])):
        tell(name, x, rng)


def depth(path, folder, calls):
    """From the pressure: how long ago was the last click of the wearer, second by second, while it is above 15 m? And the last click or listed call of anybody"""
    sys.path.insert(0, str(HERE.parents[1] / "tools"))
    import s06

    c, coda = clicks(path), pd.read_csv(calls, low_memory=False, usecols=["Tag", "TsTo"])
    rows, first = [], []
    for tag in DOMINICA:
        m = s06.loadmat(str(pathlib.Path(folder) / f"{tag}prh10.mat"))
        p = np.ravel(m["p"]).astype(float)[::10]  # each second, as long as the tag was on
        t = np.sort(c.sss[c.tag == tag].to_numpy())
        if tag in LOST:
            t = np.sort(np.concatenate([t, *(np.arange(a + 60 * DOWN, b - 60 * UP, 1.0) for a, b in LOST[tag])]))
        s = np.sort(np.concatenate([t, coda.TsTo[coda.Tag == tag[:2] + tag[5:]].to_numpy(float)]))
        now = np.arange(len(p), dtype=float)
        ok = (now > t[0]) & np.isfinite(p)
        ago = lambda x: (now - x[np.maximum(np.searchsorted(x, now, "right") - 1, 0)]) / 60
        for top in (10, 15, 20):
            k = ok & (p < top)
            rows.append((tag, top, k.sum(), [(ago(t)[k] <= h).sum() for h in HOLD], [(ago(s)[k] <= h).sum() for h in HOLD]))
        for i in np.flatnonzero(np.diff(t) >= 60 * LEAST):  # from the last click to 15 m
            up = np.flatnonzero(p[int(t[i]) : int(t[i + 1])] < 15)
            if len(up) and p[int(t[i])] >= 15:
                first.append(up[0] / 60)
    rng = np.random.default_rng(1)
    print("FROM MEASURED DEPTH, 23 tags off Dominica, until each tag came off. Share of the seconds above so many metres that come within so many minutes of")
    print("   hold, min " + " " * 41 + " ".join(f"{h:>13d}" for h in HOLD))
    for top in (10, 15, 20):
        for name, i in (("the last click of the wearer", 3), ("its last click or any call on its tag", 4)):
            q = [r for r in rows if r[1] == top]
            a, n = np.array([r[i] for r in q], float), np.array([r[2] for r in q], float)
            j = rng.integers(len(q), size=(5000, len(q)))
            low, high = np.percentile(a[j].sum(1) / n[j].sum(1)[:, None], [2.5, 97.5], 0)
            print(f"   {top} m, {name:<39}" + " ".join(f"{100 * v:3.0f} ({100 * x:3.0f}-{100 * y:3.0f})" for v, x, y in zip(a.sum(0) / n.sum(), low, high)))
    f = np.array(first)
    print(f"from the last click to 15 m: {len(f)} times, middle {np.median(f):.1f} min, nine of ten between {np.percentile(f, 5):.1f} and {np.percentile(f, 95):.1f}, under 5 min {np.mean(f < 5):.0%}")


def made():
    """Silences drawn from a known law: 9 min and an exponential rest of 8 min, one in twenty two hours longer. The share has a formula, and the count must give it back"""
    rng = np.random.default_rng(4)
    rest = lambda n: rng.exponential(8, n) + np.where(rng.random(n) < 0.05, 120, 0)
    d = UP + DOWN + rest(400000)
    e = lambda x: 8 * (1 - np.exp(-np.maximum(x, 0) / 8))  # mean time at the surface up to x
    true = [(0.95 * e(h - UP) + 0.05 * (min(max(h - UP, 0), 120) + e(h - UP - 120))) / 14 for h in HOLD]
    print("put in", np.round(100 * np.array(true), 1), "\nread  ", np.round(100 * share(d, HOLD), 1), "\n90% after", needed(d, 0.9), "min")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    todo = {("gaps", 2): gaps, ("made", 0): made, ("score", 0): score, ("depth", 3): depth}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
