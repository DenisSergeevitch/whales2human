"""Ears and eyes: how often does a watch of so many minutes meet neither a click nor the whale at the surface? plan-cues.md says what is counted

    python3 cues.py made            a made-up whale whose answer is known
    python3 cues.py count FILES     FILES and needs as for rules.py
    python3 cues.py after FILES     not planned, written after the count: the bare numbers, the dives without listed clicks put back, and how good the eyes must be
    python3 cues.py gulf clall.txt data_article_cue_rate_depth_profile_sw02_254c.rda      not planned: the one depth record from the Gulf that we found (github.com/TiagoAMarques/DeepDiverCueRates)"""

import sys

import numpy as np
import pandas as pd

import rules as R
import silence as S

WATCH = [5, 10, 15, 20, 30, 45, 60]  # min
TOP, ENOUGH = 2.0, 60  # a whale with so many seconds of the watch above so many metres can be seen by somebody who looks
NAMES = [f"{who}{w}" for who in ("ears", "eyes", "both") for w in WATCH]


def tag_row(now, at, t, holes, up, per, enough):
    """now: moments on the clock of the clicks, `at` the same as rows of the depth record, which has `per` rows a minute. up: is the whale high enough? It is seen if `enough` rows of the watch say so"""
    a, ok = R.ago(now, t, holes)
    ok &= at + 1 >= WATCH[-1] * per
    a, at, total = a[ok], at[ok], np.concatenate([[0], np.cumsum(up)])
    ears = [a >= w for w in WATCH]
    eyes = [total[at + 1] - total[at + 1 - w * per] < enough for w in WATCH]
    return [ok.sum(), *(x.sum() for x in ears), *(x.sum() for x in eyes), *((x & y).sum() for x, y in zip(ears, eyes))]


def dominica(listed, deep, top=TOP, enough=ENOUGH):
    out = []
    b = R.blocks({tag: "Dominica" for tag in deep})
    for tag, p in deep.items():
        t = listed[tag]["t"]
        last = np.flatnonzero(np.isfinite(p))[-1]
        at = np.arange(int(t[0]) + 3600, int(min(t[-1], last)), 10)
        now = at + R.SKIP[2] * (at >= R.SKIP[1]) if tag == R.SKIP[0] else at.astype(float)
        out.append((b[tag], *tag_row(now, at, t, listed[tag]["holes"], np.nan_to_num(p, nan=1e9) < top, 60, enough)))
    return pd.DataFrame(out, columns=["block", "m", *NAMES])


def norway(data, calm=False, top=TOP):
    out = []
    b = R.blocks({tag: "Norway" for tag in data})
    for tag, x in data.items():
        at = np.flatnonzero((x["u"] >= x["t"][0] + 3600) & (x["u"] < x["t"][-1]) & (x["calm"] if calm else True))
        if len(at):
            out.append((b[tag], *tag_row(x["u"][at], at, x["t"], x["holes"], x["depth"] < top, 1, 1)))
    return pd.DataFrame(out, columns=["block", "m", *NAMES])


def shares(k, each=False):
    """Of all rows together, or of each row"""
    k = k if each else k[["m", *NAMES]].sum().to_frame().T
    ears, eyes, both = (k[NAMES].to_numpy(float) / k[["m"]].to_numpy(float)).reshape(len(k), 3, -1).transpose(1, 0, 2)
    v = np.concatenate([ears, eyes, ears * eyes, both, both - ears * eyes], 1)
    return v if each else v[0]


def show(name, k):
    v, (b, n) = shares(k), R.draws(k, shares)
    low, high = np.nanpercentile(b, [2.5, 97.5], 0)
    print(f"{name}: {len(k)} tags in {n} blocks")
    for i, what in enumerate(("ears miss it", "eyes miss it", "both, if one had nothing to do with the other", "BOTH MISS IT, counted")):
        s = slice(i * len(WATCH), (i + 1) * len(WATCH))
        print(f"   {what:<46}" + " ".join(f"{100 * x:5.1f} ({100 * a:4.1f}-{100 * z:4.1f})" for x, a, z in zip(v[s], low[s], high[s])))
    d = slice(4 * len(WATCH), None)
    return high[d]


def count(*files):
    listed, off = R.load(*files)
    deep = R.pressure(files[5])
    print(f"THE WHALE IS THERE. Share of watches of so many minutes, %, in which it did not click (ears), was not {ENOUGH} s in all above {TOP:.0f} m (eyes), or neither. Ranges of 95%, blocks of days drawn anew")
    print("   minutes" + " " * 37 + " ".join(f"{w:>17d}" for w in WATCH))
    dom, nor = show("DOMINICA", dominica(listed, deep)), show("NORWAY, one mark of depth a minute, one of them above 2 m", norway(off))
    i = [WATCH.index(w) for w in (10, 20, 30)]
    print("ANSWER: eyes and ears fill each other's gaps, both miss less than if they were strangers, at 10, 20 and 30 min in both seas:", "yes" if (dom[i] < 0).all() and (nor[i] < 0).all() else "not shown")
    print("OTHER READINGS")
    show("Norway before any sonar", norway(off, calm=True))
    show("Dominica, above 1 m", dominica(listed, deep, top=1.0))
    show("Dominica, five minutes in all above 2 m", dominica(listed, deep, enough=300))
    show("Dominica, a single second above 2 m", dominica(listed, deep, enough=1))
    show("Norway, above 5 m", norway(off, top=5.0))


def after(*files):
    listed, off = R.load(*files)
    deep = R.pressure(files[5])
    for name, k in (("Dominica, moments", dominica(listed, deep)), ("Dominica, nothing left out as a hole", dominica({tag: {**listed[tag], "holes": []} for tag in deep}, deep)), ("Norway, minute marks", norway(off))):
        print(f"{name}: {k.m.sum():,}, " + ", ".join(f"{w} min ears {k[f'ears{w}'].sum():,} eyes {k[f'eyes{w}'].sum():,} both {k[f'both{w}'].sum():,}" for w in (10, 20, 30)))
        if "hole" in name:
            show(name, k)
    gone = pd.read_csv(R.HERE.parent / "behaviour-labels/deployments.csv").set_index("tag").off_whale_s
    late = [np.arange(int(listed[tag]["t"][0]) + 3600, int(min(listed[tag]["t"][-1], np.flatnonzero(np.isfinite(p))[-1])), 10) - gone[tag] for tag, p in deep.items()]
    print(f"Dominica, moments after the tag came off its whale: {sum((x > 0).sum() for x in late)}, at most {max(x.max() for x in late):.0f} s after")
    weak(listed, deep)


def weak(listed, deep):
    """Eyes that notice a whale in only some of the minutes that it spends above 2 m, and ears that notice it in only some of the minutes in which it clicks. Each minute is a new chance"""
    b, by = R.blocks({tag: "Dominica" for tag in deep}), {}
    for tag, p in deep.items():
        t, last = listed[tag]["t"], np.flatnonzero(np.isfinite(p))[-1]
        at = np.arange(max(int(t[0]), 0) + 3600, int(min(t[-1], last)), 10)
        now = at + R.SKIP[2] * (at >= R.SKIP[1]) if tag == R.SKIP[0] else at.astype(float)
        a, ok = R.ago(now, t, listed[tag]["holes"])
        up = np.concatenate([[0], np.cumsum(np.nan_to_num(p, nan=1e9) < TOP)]) / 60
        a, at, now = a[ok], at[ok], now[ok]
        clicks = np.diff(np.searchsorted(t, now[:, None] - 60 * np.arange(60, -1, -1), "right")) > 0  # was there a click in each of the last 60 minutes?
        by[tag] = [(a >= w, up[at + 1] - up[at + 1 - 60 * w], clicks[:, 60 - w :].sum(1)) for w in (10, 20, 30, 60)]
        assert all(((heard == 0) == silent).all() for silent, _, heard in by[tag])
    print("DOMINICA, 23 tags. Share of watches, %, in which a whale that is there is not noticed. Not planned")
    print("   minutes                                                             " + " ".join(f"{w:>15d}" for w in (10, 20, 30, 60)))
    for ear in (1.0, 0.1, 0.03):
        for eye in (0, 0.01, 0.03, 0.1, 0.3):
            miss = {tag: [((silent if ear == 1 else (1 - ear) ** heard) * (1 - eye) ** high).sum() for silent, high, heard in x] for tag, x in by.items()}
            k = pd.DataFrame([(b[tag], len(by[tag][0][0]), *v) for tag, v in miss.items()], columns=["block", "m", *"abcd"])
            f = R.ratio("m", list("abcd"))
            low, high = np.nanpercentile(R.draws(k, f)[0], [2.5, 97.5], 0)
            print(f"   ears notice {ear:4.0%} of the minutes with clicks, eyes {eye:4.0%} of those above 2 m " + " ".join(f"{100 * v:4.1f} ({100 * x:4.1f}-{100 * y:4.1f})" for v, x, y in zip(f(k), low, high)))


def gulf(clall, record):
    import rdata

    p, c = rdata.read_rda(record)["depthprof1"].depth.to_numpy(float), S.clicks(clall)
    t = np.sort(c.sss[c.tag == "sw02_254c"].to_numpy())
    k = dominica({"sw02_254c": dict(t=t, holes=[])}, {"sw02_254c": p})
    v = 100 * shares(k).reshape(5, -1)
    print(f"GULF OF MEXICO, sw02_254c alone, {k.m[0] / 360:.0f} h. Not planned. Minutes {WATCH}\n   ears miss it", v[0].round(1), "\n   eyes miss it", v[1].round(1), "\n   both miss it", v[3].round(1))


def made():
    """A whale that dives for 45 min, is up for 9, clicks from 3 min after it leaves until 6 min before it is back. In a cycle of 54 min: ears miss 18 - w min, eyes 47 - w, both 7 - w"""
    p, t = [], []
    for i in range(200):
        a = i * 54 * 60
        p.append(np.concatenate([np.full(45 * 60, 500.0), np.zeros(9 * 60)]))
        t.append(np.arange(a + 180, a + 39 * 60 + 1, 1.0))
    p, t = np.concatenate(p), np.concatenate(t)
    k = dominica({"sw15_100a": dict(t=t, holes=[])}, {"sw15_100a": p})
    v = 100 * shares(k).reshape(5, -1)
    w = np.array(WATCH)
    for name, true, read in (("ears", np.maximum(18 - w, 0) / 54, v[0]), ("eyes", np.maximum(47 - w, 0) / 54, v[1]), ("both", np.maximum(7 - w, 0) / 54, v[3])):
        print(f"{name}: put in {np.round(100 * true, 1)} read {np.round(read, 1)}")
        assert np.abs(100 * true - read).max() < 1
    u = np.arange(0, len(p), 60)
    k = norway({"sw16_100a": dict(t=t, holes=[], u=u.astype(float), depth=p[u], calm=np.ones(len(u), bool))})
    v = np.round(100 * shares(k).reshape(5, -1), 1)
    print("one mark of depth a minute: ears", v[0], "eyes", v[1], "both", v[3])


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    todo = {("made", 0): made, ("count", 7): count, ("after", 7): after, ("gulf", 2): gulf}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
