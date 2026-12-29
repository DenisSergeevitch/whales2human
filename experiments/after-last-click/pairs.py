"""Two sperm whales with tags at the same time: of the watches in which one is not heard, in how many is the other? plan-pairs.md says what is counted

    python3 pairs.py made            made-up pairs whose answer is known
    python3 pairs.py cover FILES     hours of each encounter, nothing about silence. FILES and needs as for rules.py
    python3 pairs.py count FILES     the count of the plan -> pairs.csv, and the looks beside it
    python3 pairs.py score           the count of the plan again from pairs.csv, with numpy and pandas alone
    python3 pairs.py worn FILES      not planned, written after the count: off Dominica, from the moment the tag sat on the whale until it came off, with the depth as a witness"""

import pathlib
import sys

import numpy as np
import pandas as pd

import rules as R

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "head-start"))
import head_start as H  # T-2528: the clocks of the encounters, and the finder of clicks that stand on two lists

WATCH = [5, 10, 20, 30, 45, 60]  # min
FIRST = 60  # min after the later first click at which we begin to ask
GULF, GUNS = "2002-09-11", H.AIR_GUNS_UNTIL["sw02_254"]  # nothing before 15:20 local time counts, an hour after the last airgun
# date: place, block. Encounters that share a whale or lie on days that follow each other are one block
WHERE = {"2002-09-11": ("Gulf of Mexico", 1), "2003-07-16": ("US Atlantic", 2), "2003-07-25": ("US Atlantic", 3), "2003-09-10": ("Mediterranean", 4), "2010-08-10": ("Azores", 5), "2010-08-16": ("Azores", 6), "2014-04-16": ("Dominica", 7), "2014-04-24": ("Dominica", 8),
         "2014-04-29": ("Dominica", 9), "2015-03-02": ("Dominica", 10), "2015-03-19": ("Dominica", 9), "2015-03-31": ("Dominica", 9), "2015-04-01": ("Dominica", 9), "2015-04-10": ("Dominica", 8), "2018-05-20": ("Dominica", 11), "2021-08-03": ("Azores", 12)}
LOOKED = ("2014-04-29", "2015-03-02", "2015-03-19", "2015-03-31", "2015-04-01")  # the unplanned look in rules.txt
UNIT = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-04-01", "2015-04-10")  # both whales of one social unit
OLD = .77  # the overlap in use


# ---- one encounter

def since(now, t):
    """Minutes since the last click, without end if there was none yet"""
    return (now - np.r_[-np.inf, t][np.searchsorted(t, now, "right")]) / 60


def free(now, w, holes):
    """Is there no hole in the last w minutes?"""
    return np.all([(now <= a) | (now - 60 * w >= b) for a, b in holes], 0) if len(holes) else np.ones(len(now), bool)


def grid(whales, w, start=-np.inf, how="plan"):
    """The moments at which a watch of w minutes is asked, and which of them count for all whales. A whale: t clicks, holes, on and off (when the tag sat on it), all on the clock of the encounter"""
    if how == "worn":
        now = np.arange(max(x["on"] for x in whales) + 60 * w, min(x["off"] for x in whales), R.STEP)
    else:
        now = np.arange(max(start, *(x["t"][0] for x in whales)) + 60 * (w if how == "each" else FIRST), min(x["t"][-1] for x in whales), R.STEP)
    ok = np.all([R.ago(now, x["seen"] if how == "worn" else x["t"], x["holes"])[1] & (free(now, w, x["holes"]) if how == "strict" else True) for x in whales], 0)
    return now[ok]


def row(x, y, start=-np.inf, how="plan"):
    """For each watch: moments, those without a click of x, of y, of both"""
    out = []
    key = {"worn": "seen", "kept": "kept"}.get(how, "t")
    for w in WATCH:
        now = grid((x, y), w, start, how)
        a, b = since(now, x[key]) >= w, since(now, y[key]) >= w
        out += [len(now), a.sum(), b.sum(), (a & b).sum()]
    return out


COLUMNS = [f"{what}{w}" for w in WATCH for what in ("m", "a", "b", "none")]


def whales(date, listed, moved=None):
    """moved: (tag, seconds)"""
    clocks, error = H.NEAR[date]
    out = {}
    for tag, s in clocks.items():
        s += moved[1] if moved and moved[0] == tag else 0
        t = np.unique(listed[tag]["t"])
        gap = np.r_[np.inf, np.diff(t), np.inf]
        t, usual = t + s, t[(gap[:-1] > .2) & (gap[1:] > .2)] + s  # as in T-2528 only usual clicks can stand on two lists, more than .2 s from the next
        out[tag] = dict(t=t, usual=usual, holes=[(a + s, b + s) for a, b in listed[tag]["holes"]])
        if tag in WORN.index:
            on, off = WORN.on_whale_s[tag] + s, WORN.off_whale_s[tag] + s
            out[tag] |= dict(on=on, off=off, seen=np.concatenate([[on], t[(t > on) & (t <= off)]]))  # nothing listed since the tag sat on it: silent since then
    for tag, x in out.items():
        x["kept"] = own(x, [y for other, y in out.items() if other != tag], error)
    return out


def own(x, others, error):
    """The clicks of a whale less those that also stand on the list of a companion"""
    return x["t"][~np.isin(x["t"], np.concatenate([H.listed_twice(x["usual"], y["usual"], error) for y in others]))]


WORN = pd.read_csv(R.HERE.parent / "behaviour-labels/deployments.csv").set_index("tag").astype(dict(on_whale_s=float, off_whale_s=float))
WORN.loc["sw15_091a", "off_whale_s"] += 11.23  # read from the sensors, which skip so many seconds that the clicks do not (T-429)


def rows(listed, dates=tuple(WHERE), how="plan", moved=None):
    out = []
    for date in dates:
        w = whales(date, listed, moved)
        w = {tag: x for tag, x in w.items() if how != "worn" or "on" in x}
        two = [(i, j) for n, i in enumerate(w) for j in list(w)[n + 1:]]
        out += [(date, *WHERE[date], i[-1] + j[-1], len(two), *row(w[i], w[j], GUNS if date == GULF else -np.inf, how)) for i, j in two]
    return pd.DataFrame(out, columns=["date", "place", "block", "pair", "pairs", *COLUMNS])


# ---- many

def weigh(k):
    """All pairs of an encounter together weigh as one. one: mean of the two whales. chance: if the timing of the two had nothing to do with each other, at the rates of this pair"""
    out = {"block": k.block}
    for w in WATCH:
        m, a, b, none = (k[f"{what}{w}"].to_numpy(float) for what in ("m", "a", "b", "none"))
        out |= {f"m{w}": m, f"one{w}": (a + b) / 2, f"none{w}": none, f"chance{w}": a * b / np.maximum(m, 1)}
    k = pd.DataFrame(out).div(k.pairs, axis=0).assign(block=k.block)
    return k[k[f"m{WATCH[0]}"] > 0]


def shares(k, each=False):
    """one, none, chance: the share of moments for each watch. Of all rows together, or of each row"""
    k = k if each else k.drop(columns="block").sum().to_frame().T
    v = np.stack([k[[f"{what}{w}" for w in WATCH]].to_numpy(float) / k[[f"m{w}" for w in WATCH]].replace(0, np.nan).to_numpy(float) for what in ("one", "none", "chance")], 1)
    return v if each else v[0]


def ends(k, f):
    """f of the shares, and the 2.5 and 97.5% points when whole blocks are drawn anew"""
    b, _ = R.draws(k, lambda s, each: f(shares(s, each)))
    return f(shares(k)[None])[0], *np.nanpercentile(b, [2.5, 97.5], 0)


def left(s):
    """What the second whale leaves of the silence of one, less a half of it: below 0 it takes away more than half"""
    return s[:, 1] - s[:, 0] / 2


def answer(k):
    """The rule of the plan. k: weighed rows"""
    i = WATCH.index(30)
    v, low, high = (x[i] for x in ends(k, left))
    out = [left(shares(k[k.block != b])[None])[0, i] for b in k.block.unique()]
    enough = (k.groupby("block").one30.sum() > 0).sum() > 5 and all(np.sign(x) == np.sign(v) for x in out)
    said = "CANNOT TELL" if not enough or low <= 0 <= high else "MORE THAN HALF" if high < 0 else "LESS THAN HALF"
    return said, f"{100 * v:+.1f} points ({100 * low:+.1f} to {100 * high:+.1f}), any one block left out {100 * min(out):+.1f} to {100 * max(out):+.1f}"


def five(s):
    """Watches of five minutes: P a click of one, Q of at least one of two, 1.23 P, chance, overlap"""
    one, none, chance = (s[:, n, WATCH.index(5)] for n in range(3))
    old = np.minimum((2 - OLD) * (1 - one), 1)
    return np.stack([1 - one, 1 - none, old, 1 - chance, (1 - 2 * one + none) / (1 - one), old - (1 - none)], 1)


def show(name, k):
    k = weigh(k)
    v, low, high = ends(k, lambda s: s.reshape(len(s), -1))
    n, silent = k.block.nunique(), (k.groupby("block").one30.sum() > 0).sum()
    print(f"{name}: {n} blocks, {k.m5.sum() * R.STEP / 3600:.1f} h, {silent} blocks with a silence of 30 min")
    for i, what in enumerate(("no click of one, mean of the two", "no click of either", "   if the timing of the two were independent")):
        s = slice(i * len(WATCH), (i + 1) * len(WATCH))
        print(f"   {what:<46}" + " ".join(f"{100 * x:4.1f} ({100 * p:4.1f}-{100 * q:4.1f})" if n > 5 else f"{100 * x:4.1f}            " for x, p, q in zip(v[s], low[s], high[s])))
    one, none, _ = shares(k)
    print(f"   {'left by the second whale':<46}" + " ".join(f"{100 * y / x:4.0f}%            " if x else "   -             " for x, y in zip(one, none)))


def numbers(k):
    """What the second whale leaves at 30 minutes, Q and the overlap at 5"""
    s = shares(k)
    one, neither = s[:2, WATCH.index(30)]
    return neither / one if one else np.nan, *five(s[None])[0, [1, 4]]


def short(name, k):
    k = weigh(k)
    s, (part, q, over) = shares(k), numbers(k)
    one, neither = s[:2, WATCH.index(30)]
    print(f"   {name:<69} 30 min: one {one:5.1%}, neither {neither:5.1%}, left {part:4.0%}   5 min: P {1 - s[0, WATCH.index(5)]:.2f} Q {q:.2f} overlap {over:.2f}")


def score(k=None):
    k = pd.read_csv(R.HERE / "pairs.csv") if k is None else k
    new = k[~k.date.isin(LOOKED)]
    print("TWO WHALES WITH TAGS AT THE SAME TIME, moments inside both lists of clicks. Share of them, %, without a click in the last so many minutes. In brackets where 95% lie when blocks are drawn anew")
    print(f"   {'minutes':<46}" + " ".join(f"{w:>16d}" for w in WATCH))
    show("THE TEN ENCOUNTERS NOT COUNTED FOR JOINT SILENCE BEFORE", new)
    said, numbers = answer(weigh(new))
    print(f"ANSWER. How many of the quiet watches of 30 minutes of one whale does the list of the second remove? {said}. No click of either less half of no click of one: {numbers}")
    print("WATCHES OF 5 MINUTES, no rule. P: a click of one whale. Q: of at least one of the two. 1.23 P: what the formula with an overlap of .77 makes of P")
    for name, x in (("the ten", new), ("all fifteen", k), ("Gulf of Mexico alone, where .77 comes from", k[k.date == GULF]), ("all without it", k[k.date != GULF])):
        x = weigh(x)
        v, low, high = ends(x, five)
        print(f"   {name:<43}" + "  ".join(f"{what} {a:.2f}" + (f" ({p:.2f}-{q:.2f})" if x.block.nunique() > 5 else "") for what, a, p, q in zip(("P", "Q", "1.23 P", "independent", "overlap", "1.23 P less Q"), v, low, high)))
    show("ALL FIFTEEN, no verdict", k)
    print("ENCOUNTERS")
    for date, x in k.groupby("date"):
        if x.m5.sum():
            short(f"{date} {x.place.iloc[0]}, block {x.block.iloc[0]}, {(x.m5 / x.pairs).sum() * R.STEP / 3600:.1f} h", x)


def count(*files):
    listed, _ = R.load(*files)
    k = rows(listed)
    k.to_csv(R.HERE / "pairs.csv", index=False)
    score(k)
    new = k[(k.m5 > 0) & ~k.date.isin(LOOKED)].date.unique().tolist()
    print("LOOKS BESIDE IT, no verdict")
    short("the ten", k[k.date.isin(new)])
    short("   without the Mediterranean, where there may have been sonar", k[k.date.isin(new) & (k.place != "Mediterranean")])
    short("   each watch asked as soon as it fits after the start", rows(listed, new, "each"))
    short("   no hole at all in a watch", rows(listed, new, "strict"))
    short("   clicks that stand on two lists taken out of both", rows(listed, new, "kept"))
    moved = {(date, tag, s): rows(listed, [date], moved=(tag, s)) for date in k[k.m5 > 0].date.unique() for tag in H.NEAR[date][0] for s in (-60, 60)}
    for name, x in (("the ten", new), ("all fifteen", k[k.m5 > 0].date.unique())):
        v = np.array([numbers(weigh(pd.concat([k[k.date.isin(x) & (k.date != date)], y]))) for (date, *_), y in moved.items() if date in x])
        print(f"   {name}, one clock at a time a minute off, {len(v)} times: left {v[:, 0].min():.0%} to {v[:, 0].max():.0%}, Q {v[:, 1].min():.2f} to {v[:, 1].max():.2f}, overlap {v[:, 2].min():.2f} to {v[:, 2].max():.2f}")
    worn = [d for d in WHERE if WHERE[d][1] in (7, 8, 9, 10)]
    three = k[k.date.isin(worn) & ~k.pair.str.contains("d")].assign(pairs=lambda x: x.groupby("date").pair.transform("size"))
    short("the eight dates off Dominica of which we know how long the tags sat", three)
    short("   the same, while both tags sat on the whales", rows(listed, worn, "worn"))
    short("both whales of one social unit, five dates", k[k.date.isin(UNIT)])
    for date in (GULF, "2003-09-10", "2015-03-19"):
        w = list(whales(date, listed).values())
        now = grid(w, 5, GUNS if date == GULF else -np.inf)
        if len(now):
            c = sum((since(now, x["t"]) < 5).astype(int) for x in w)
            p, both = c.mean() / len(w), (c * (c - 1)).mean() / (len(w) * (len(w) - 1))
            print(f"   {date}, all {len(w)} on common moments, {len(now) * R.STEP / 3600:.1f} h, 5 min: P {p:.2f}, a click of at least one of two {2 * p - both:.2f}, of all {(c > 0).mean():.2f}, overlap {both / p:.2f}")
    alone(listed)


def alone(listed):
    """One whale, all tags of the page"""
    b, out = R.blocks({tag: x["place"] for tag, x in listed.items()}), []
    for tag, x in listed.items():
        now = grid([x], 5)
        out.append((x["place"], b[tag], len(now), *((since(now, x["t"]) < w).sum() for w in (5, 10))))
    k = pd.DataFrame(out, columns=["place", "block", "m", "w5", "w10"])
    print("ONE WHALE, all tags of the page: watches of 5 and of 10 minutes with a click, %")
    for name, places in (*((p, [p]) for p in k.place.unique()), ("the three, groups of females", R.S.GROUPS), ("the three, grown males", R.S.MALES)):
        x = k[k.place.isin(places) & (k.m > 0)]
        R.line(f"{name}, {len(x)} tags, {x.block.nunique()} blocks, {x.m.sum() * R.STEP / 3600:.0f} h", x, R.ratio("m", ["w5", "w10"]))


def unlisted(p, t):
    """Ten minutes and more below 300 m without a listed click: a hunt that nobody listed, no rest. p: depth, second by second"""
    low = np.diff(np.r_[False, np.nan_to_num(p) > 300, False].astype(int))
    out = []
    for a, b in zip(np.flatnonzero(low == 1), np.flatnonzero(low == -1)):
        cut = np.r_[a, t[(t > a) & (t < b)], b]
        out += [(cut[i], cut[i + 1]) for i in np.flatnonzero(np.diff(cut) >= 600)]
    return out


def worn(*files):
    listed, _ = R.load(*files)
    deep = R.pressure(files[5])
    b, late = R.blocks({tag: "Dominica" for tag in deep}), {}
    table = {"from an hour after the first listed click to the last": [], "while the tag sat on the whale": [], "   the same, without the first hour": []}
    for tag, p in deep.items():
        skip = R.SKIP[2] if tag == R.SKIP[0] else 0
        holes = [(x + skip * (x >= R.SKIP[1]), y + skip * (y >= R.SKIP[1])) for x, y in unlisted(p, listed[tag]["t"] - skip * (listed[tag]["t"] >= R.SKIP[1] + skip))]
        late[tag] = dict(listed[tag], holes=sorted([*listed[tag]["holes"], *holes]))
        on, off, t = WORN.on_whale_s[tag], WORN.off_whale_s[tag], np.unique(listed[tag]["t"])
        x = dict(late[tag], t=t, on=on, off=off, seen=np.r_[on, t[(t > on) & (t <= off)]])
        up = np.r_[0, np.cumsum(np.nan_to_num(p, nan=1e9) < 2)]
        for name in table:
            out = []
            for w in WATCH:
                now = grid([dict(x, holes=listed[tag]["holes"])], w) if "listed" in name else grid([x], w, how="worn")
                now = now[now >= on + 3600] if "first hour" in name else now
                at = (now - skip * (now >= R.SKIP[1] + skip)).astype(int)
                now, at = now[(at + 1 >= 60 * w) & (at < len(p))], at[(at + 1 >= 60 * w) & (at < len(p))]
                quiet, hidden = since(now, x["t"] if "listed" in name else x["seen"]) >= w, up[at + 1] - up[at + 1 - 60 * w] < 60
                out += [len(now), quiet.sum(), hidden.sum(), (quiet & hidden).sum()]
            table[name].append((b[tag], *out))
    print("OFF DOMINICA, 23 tags. Share of watches, %, without a click, without a minute above 2 m, without both. Dives below 300 m of ten minutes without a listed click are left out as holes")
    print(f"   {'minutes':<75}" + " ".join(f"{w:>16d}" for w in WATCH))
    for name, k in table.items():
        k = pd.DataFrame(k, columns=["block", *COLUMNS])
        f = lambda k, each=False: (k if each else k.sum().to_frame().T)[[c for c in COLUMNS if c[0] != "m"]].to_numpy(float) / (k if each else k.sum().to_frame().T)[[f"m{w}" for w in WATCH for _ in range(3)]].to_numpy(float)
        v = f(k)[0]
        low, high = np.nanpercentile(R.draws(k, f)[0], [2.5, 97.5], 0)
        for i, what in enumerate(("no click", "no minute above 2 m", "neither")):
            print(f"   {name if not i else '':<55}{what:<20}" + " ".join(f"{100 * x:4.1f} ({100 * p:4.1f}-{100 * q:4.1f})" for x, p, q in zip(v[i::3], low[i::3], high[i::3])))
        print(f"   {'':<55}{'moments of 30 min':<20} {k.m30.sum():,}, no click {k.a30.sum():,}, neither {k.none30.sum():,}")
    dates = [d for d in WHERE if WHERE[d][1] in (7, 8, 9, 10)]
    print("TWO WHALES, the eight dates of which we know how long the tags sat")
    short("while both tags sat on the whales", rows(listed, dates, "worn"))
    k = rows({**listed, **late}, dates, "worn")
    short("   the same, dives without listed clicks left out by the depth too", k)
    for date, x in k.groupby("date"):
        short(f"      {date}, {(x.m30 / x.pairs).sum() * R.STEP / 3600:.1f} h", x)


def cover(*files):
    listed, _ = R.load(*files)
    total, blocks = 0, set()
    for date in WHERE:
        w = whales(date, listed)
        n = [len(grid((w[i], w[j]), 5, GUNS if date == GULF else -np.inf)) for k, i in enumerate(w) for j in list(w)[k + 1:]]
        hours = np.mean(n) * R.STEP / 3600
        total, blocks = total + hours, blocks | ({WHERE[date][1]} if hours else set())
        print(f"   {date} {WHERE[date][0]:<16} block {WHERE[date][1]:>2}, {len(w)} tags, {hours:5.1f} h, clicks that stand on two lists: " + ", ".join(f"{tag[-1]} {len(x['t']) - len(x['kept'])} of {len(x['t'])}" for tag, x in w.items()))
    print(f"{total:.1f} h in {len(blocks)} blocks")


def made():
    """A whale that clicks for 40 minutes and is silent for 20, again and again: (20 - w) / 60 of its hours are without a click for w minutes"""
    def whale(shift, hours=60):
        t = np.arange(0, 3600 * hours, 1.0)
        t = t[(t - shift) % 3600 < 2400]
        return dict(t=t, holes=[])

    def table(*pairs, start=-np.inf):
        return pd.DataFrame([(f"d{i}", "sea", i, "ab", 1, *row(x, y, start)) for i, (x, y) in enumerate(pairs)], columns=["date", "place", "block", "pair", "pairs", *COLUMNS])

    want = lambda silence: [100 * max(silence - w, 0) / 60 for w in WATCH]
    print("made-up whales, clicks for 40 min, silent for 20. Put in and read: one, neither")
    for name, shift, both in (("the same rhythm", 0, 20), ("ten minutes later", 600, 10), ("half a cycle later", 1800, 0)):
        one, none, _ = 100 * shares(weigh(table((whale(0), whale(shift)))))
        print(f"   {name:<20} one {np.round(want(20), 1)} {one.round(1)}   neither {np.round(want(both), 1)} {none.round(1)}")
        assert np.allclose(one, want(20), atol=0.6) and np.allclose(none, want(both), atol=0.6)
    rng = np.random.default_rng(5)

    def loose(mean_on, mean_off, hours=4000):
        t, out = 0.0, []
        while t < 3600 * hours:
            end = t + rng.exponential(mean_on)
            out.append(np.arange(t, end, 5.0))
            t = end + rng.exponential(mean_off)
        return dict(t=np.concatenate(out), holes=[])

    _, none, chance = 100 * shares(weigh(table((loose(2400, 1200), loose(2400, 1200)))))
    print("   independent timing   neither", none.round(1), "by the product", chance.round(1))
    assert np.allclose(none, chance, atol=0.6)

    # the rule: silent together, never together, and one block that holds all the silence
    def silences(shift, seed, off=5400):
        cut = np.sort(np.random.default_rng(seed).uniform(3600, 3600 * 40, 4))
        t = np.arange(0, 3600 * 44, 1.0)
        return dict(t=t[~np.any([(t > c + shift) & (t < c + shift + off) for c in cut], 0)], holes=[])

    for name, pairs, expected in (("silent together", [(silences(0, s), silences(300, s)) for s in range(9)], "LESS THAN HALF"), ("one after the other", [(silences(0, s, 3000), silences(20000, s + 50, 3000)) for s in range(9)], "MORE THAN HALF"),
                                ("all silence in one block", [(silences(0, 1), silences(0, 1))] + [(whale(0), whale(0))] * 8, "CANNOT TELL")):
        said, numbers = answer(weigh(table(*pairs)))
        print(f"   {name:<26} {said}, {numbers}")
        assert said == expected
    # a hole of 20 min: a silence with more than R.OVER s of it does not count, with the strict rule nothing whose watch touches it does
    x, hole = whale(0), dict(whale(0), holes=[(3600 * 5 + 2400, 3600 * 6)])
    n = [len(grid((x, y), 5, how=how)) for y, how in ((x, "plan"), (hole, "plan"), (hole, "strict"))]
    print(f"   one silence of 20 min called a hole: {n[0] - n[1]} moments fewer, {(1200 - R.OVER) / R.STEP:.0f} put in, strict {n[0] - n[2]}, {(1200 + 300) / R.STEP:.0f} put in")
    assert abs(n[0] - n[1] - (1200 - R.OVER) / R.STEP) <= 2 and abs(n[0] - n[2] - 150) <= 2
    # clicks of one whale that also stand on the list of the other, 0.4 s off, while that one is silent. Buzzes stay
    u, v = np.cumsum(rng.uniform(0.4, 0.9, 3000)), np.cumsum(rng.uniform(0.4, 0.9, 3000))
    buzz = u[2000] + 0.05 + 0.02 * np.arange(10)
    x, y = np.sort(np.r_[u, buzz]), np.sort(np.r_[v[v < u[1000] - 60], u[1000:1100] + 0.4, v[v > u[1100] + 60], buzz])
    a, b = (whales("2014-04-29", {"sw14_119a": dict(t=x, holes=[]), "sw14_119b": dict(t=y - 1870.17, holes=[])})[t] for t in ("sw14_119a", "sw14_119b"))
    p, q = a["kept"], b["kept"]
    print(f"   100 clicks and a buzz put on both lists: {len(x) - len(p)} and {len(y) - len(q)} clicks taken out, {np.isin(u[1000:1100], p).sum()} of the 100 left, buzz of {np.isin(buzz, p).sum()} left")
    assert len(x) - len(p) == len(y) - len(q) == 100 and not np.isin(u[1000:1100], p).any()
    assert (since(np.array([5.0, 100.0]), np.array([40.0])) == [np.inf, 1]).all() and np.isinf(since(np.array([5.0]), np.array([]))).all()
    # a dive of 15 min below 300 m with clicks in its first 3 min, and one of 8 min without any
    p = np.zeros(4000)
    p[1000:1900] = p[3000:3480] = 500
    print("   dives without listed clicks:", unlisted(p, np.arange(900.0, 1180.0)))
    assert unlisted(p, np.arange(900.0, 1180.0)) == [(1179, 1900)]
    # while the tag sat on the whale: silent for 30 min before its first and after its last click
    t = np.arange(5400.0, 3600 * 5, 1.0)
    x = dict(t=t, holes=[], on=3600.0, off=3600 * 5 + 1800.0, seen=np.concatenate([[3600.0], t]))
    now = grid((x, x), 10, how="worn")
    print(f"   tag on 30 min before the first click and off 30 min after the last: {100 * (since(now, x['seen']) >= 10).mean():.1f}% of the watches of 10 min silent, {100 * 2400 / (3600 * 4.5 - 600):.1f} put in")
    assert abs((since(now, x["seen"]) >= 10).mean() - 2400 / (3600 * 4.5 - 600)) < 0.002


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    todo = {("made", 0): made, ("cover", 7): cover, ("count", 7): count, ("score", 0): score, ("worn", 7): worn}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
