"""How long can a sperm whale be silent, set beside rules that wait for silence? plan-rules.md says what is counted

    python3 rules.py made            made-up whales and clicks whose answer is known
    python3 rules.py check FILES     do the tables fit together? Prints no length of any silence
    python3 rules.py count FILES     everything. Writes rules.csv: one row for each tag, minutes and numbers of silences, no time of any click
    python3 rules.py score           watches and delays again from rules.csv, without the tables

FILES, in this order: clall.txt, ListOfTagsUsed.txt and data_4_article_clickrates_deep_dive.rda (S429C), Manuscript_mtab_etab.Rd (S148M), Supplementary_data.Rdata (S160W), the folder of S06, the table of S19A.
Needs numpy and pandas, for FILES rdata and scipy too"""

import pathlib
import sys
import warnings

import numpy as np
import pandas as pd

import silence as S

HERE = S.HERE
WATCH, LONG, DELAY = [20, 30, 45, 60], [30, 60, 90, 120, 180], [20, 30, 45, 60, 90, 120]  # min
STEP = 10.0  # s between the moments at which we ask
FEW, OVER = 0.1, 300.0  # a dive cycle with under a tenth of its tag's usual clicks is a hole. Of the time since the last click no more than 300 s may lie in holes
SHALLOW = 15.0  # m, "at the surface"
FAILED = {"pm10_230a": [(226.3 * 60, 287.1 * 60)]}  # s: no sound was recorded (Oliveira and others 2016, Fig. 2)
DAMAGED = ("pm10_226a", "pm10_230a")  # errors in the sound files (Fais and others 2016)
AIRGUNS = ("sw02_253a", "sw02_254a", "sw02_254b", "sw02_254c", "sw03_164a", "sw03_165a", "sw03_165b", "sw03_173b")  # played to in the experiments of Miller and others 2009
COPIED, TWICE = "sw19_243a", "sw19_248a"  # a click list copied from 241a, and the second tag on the whale of 248b
SONAR = ("sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a", "sw19_255b", "sw19_255c")  # minutes called Baseline carry a mark of a sonar here (S23, tagged-course/norway): never counted as undisturbed
SEEN = ("sw05_196a", "sw09_153a", "sw10_147a", "sw10_149a", "sw10_150a", "sw16_131a", "sw16_134a", "sw19_253b", "sw19_259a")  # counted from depth by a reviewer before this plan
FAIS = ("pm10_211b", "pm10_222a", "pm10_222b", "pm10_226a", "pm10_228a", "pm10_228b", "pm10_230a")
WORN = {"sw14_119a": 0, "sw14_119b": 1870.17}, {"sw15_061b": 0, "sw15_061c": 3833.84}, {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84}, {"sw15_090a": 0, "sw15_090b": 1449.72}, {
    "sw15_091a": 0, "sw15_091b": 2011.47}  # worn at the same time. Seconds to add to the clock of each to get that of the first (#429), good to 20 s
SKIP = "sw15_091a", 6432, 11.23  # calls and pressure of this tag skip so many seconds here, its clicks do not (#429)
NAMES = ["m60", *(f"s{w}" for w in WATCH), "m180", *(f"l{w}" for w in LONG), "silences", *(f"d{w}" for w in DELAY)]


# ---- one tag

def merge(holes):
    out = []
    for a, b in sorted(holes):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def lost(a, b, holes):
    """Seconds between a and b that lie in a hole"""
    return sum(np.maximum(np.minimum(b, y) - np.maximum(a, x), 0) for x, y in merge(holes)) if len(holes) else np.zeros(np.shape(b))


def ago(now, t, holes=()):
    """Minutes since the last click at each moment, and whether the record is whole since then"""
    last = t[np.maximum(np.searchsorted(t, now, "right") - 1, 0)]
    return (now - last) / 60, (now >= t[0]) & (lost(last, now, holes) <= OVER)


def silent(now, t, holes, waits):
    """Moments that count, in minutes, and at how many of them the whale has not clicked for so long"""
    a, ok = ago(now, t, holes)
    return [ok.sum() * STEP / 60, *((a[ok] >= w).sum() * STEP / 60 for w in waits)]


def row(t, holes, since=-np.inf):
    """Watches of up to an hour are asked at moments an hour and more after the first click, long ones after three hours, so that each length of watch meets the same moments"""
    t = t[t >= since]
    if len(t) < 2:
        return [0.0] * len(NAMES)
    d = np.diff(t)
    i = np.flatnonzero(d >= 60 * S.LEAST)
    d = d[i][lost(t[i], t[i + 1], holes) <= OVER] / 60 if len(i) else d[:0]
    at = lambda first: np.arange(t[0] + 60 * first, t[-1], STEP)
    return [*silent(at(60), t, holes, WATCH), *silent(at(180), t, holes, LONG), len(d), *((d > w).sum() for w in DELAY)]


def blocks(place):
    """tag -> a number. Tags of one place whose days follow each other without a gap are one block: they may sit on the same whales"""
    out, last, n = {}, None, 0
    for tag in sorted(place, key=lambda x: (place[x], x[2:4], x[5:8])):
        now = place[tag], tag[2:4], int(tag[5:8])
        n += not (last and now[:2] == last[:2] and now[2] - last[2] <= 1)
        out[tag], last = n, now
    return out


# ---- many tags

def draws(k, count, times=100_000, seed=1):
    """`count` of whole blocks drawn anew. It asks for sums of columns alone, so a draw is a sum of blocks. With 2,000 draws the lower end for the Gulf jumped between 1 and 4% (@YevgeniyMovsesov)"""
    g = k.groupby("block").sum(numeric_only=True)
    s = np.random.default_rng(seed).multinomial(len(g), np.full(len(g), 1 / len(g)), size=times) @ g.to_numpy(float)
    return count(pd.DataFrame(s, columns=g.columns), each=True), len(g)


def line(name, k, count):
    v = count(k)
    b, n = draws(k, count)
    low, high = np.nanpercentile(b, [2.5, 97.5], 0)
    print(f"   {name:<58}" + " ".join(f"{100 * x:3.0f} ({100 * a:3.0f}-{100 * z:3.0f})" if n > 5 else f"{100 * x:3.0f}          " for x, a, z in zip(v, low, high)))
    return v, low, high


def ratio(first, names):
    """Of all rows together, or of each row"""
    def f(k, each=False):
        k = k if each else k[[first, *names]].sum().to_frame().T
        v = k[names].to_numpy(float) / k[[first]].replace(0, np.nan).to_numpy(float)
        return v if each else v[0]

    return f


def head(name, waits):
    print(f"   {name:<58}" + " ".join(f"{w:>13d}" for w in waits))


def score(k=None):
    k = pd.read_csv(HERE / "rules.csv") if k is None else k
    a = k[k.kind == "main"]
    hour = ratio("m60", [f"s{w}" for w in WATCH])
    print("NOT ONE LISTED CLICK IN THE LAST SO MANY MINUTES, although the whale is there all the time: share of all moments, %")
    print("Ranges of 95%: blocks of days drawn anew, none where there are five blocks or fewer")
    head("minutes", WATCH)
    parts = [("GULF OF MEXICO", ["GoM"]), ("Azores", ["Azores"]), ("Dominica", ["Dominica"]), ("the three, groups of females", S.GROUPS), ("NORWAY", ["Norway"]), ("Kaikoura", ["Kaikoura"]), ("South of Georges Bank", ["Delaware"]),
             ("the three, grown males", S.MALES), ("Mediterranean", ["Mediterranean"])]
    for name, places in parts:
        x = a[a.place.isin(places)]
        v, *_ = line(f"{name}, {len(x)} tags, {x.block.nunique()} blocks, {x.m60.sum() / 60:.0f} h", x, hour)
        if x.block.nunique() > 5:
            out = [hour(x[x.block != b])[1] for b in x.block.unique()]
            print(f"      30 min with any one block left out: {100 * min(out):.0f} to {100 * max(out):.0f}. Another 30 min would hear {100 * (1 - v[3] / v[1]) if v[1] else np.nan:.0f}% of those missed")
    print("OTHER READINGS")
    for name, x in (("Gulf, nothing left out as a hole", k[(k.kind == "kept") & (k.place == "GoM")]), ("the three groups, nothing left out as a hole", k[(k.kind == "kept") & k.place.isin(S.GROUPS)]),
                    ("Norway, nothing left out as a hole", k[(k.kind == "kept") & (k.place == "Norway")]),
                    ("Gulf, without the first hour on the whale", k[(k.kind == "late") & (k.place == "GoM")]), ("the three groups, without the first hour on the whale", k[(k.kind == "late") & k.place.isin(S.GROUPS)]),
                    ("Gulf, without the eight whales of the airgun experiments", a[(a.place == "GoM") & (a.note != "airguns")]), ("Azores, without the two tags with damaged sound", a[(a.place == "Azores") & (a.note != "damaged")]),
                    ("Norway, more tags, which met sonar", k[k.kind == "sonar"])):
        line(f"{name}, {len(x)} tags", x, hour)
    print("LONGER WATCHES, at moments three hours and more after the first click")
    head("minutes", LONG)
    for name, places in parts:
        x = a[a.place.isin(places) & (a.m180 > 0)]
        line(f"{name}, {len(x)} tags, {x.m180.sum() / 60:.0f} h", x, ratio("m180", [f"l{w}" for w in LONG]))
    print("STILL SILENT SO MANY MINUTES AFTER THE LAST CLICK: share of all silences of six minutes or more that ended with a click")
    head("minutes", DELAY)
    for name, places in parts:
        x = a[a.place.isin(places)]
        line(f"{name}, {x.silences.sum():.0f} silences", x, ratio("silences", [f"d{w}" for w in DELAY]))


# ---- the tables

def clock(u, depth, t, z):
    """Seconds to add to the minute marks of S148M or S160W to get the clock of the click table: where the two depths agree"""
    def apart(h):
        i = np.clip(np.searchsorted(t, u + h), 0, len(t) - 1)
        ok = np.abs(t[i] - h - u) < 3
        return np.nanmedian(np.abs(z[i[ok]] - depth[ok])) if ok.sum() > 30 else np.inf
    best = 0.0
    for grid in (np.arange(-1200, 4200, 5.0), np.arange(-6, 6.1, 0.5)):
        best += grid[int(np.argmin([apart(best + g) for g in grid]))]
    return best, apart(best)


def place_cycles(t, length, n):
    """The table of dive cycles has no times. Where along the record do its numbers of regular clicks fit?"""
    assert n.sum() > 0
    edge, best = np.concatenate([[0], np.cumsum(length)]), (np.inf, 0)
    for least in (0, 0.2, 0.25, 0.3, 0.35):  # s: some lists hold the clicks of buzzes too
        r = t[np.concatenate([[True], np.diff(t) >= least])]
        grid = np.arange(min(r[0], 0) - 3600, max(r[-1] - edge[-1], r[0]) + 3600, 2.0)
        cost = [np.abs(np.diff(np.searchsorted(r, g + edge)) - n).sum() for g in grid]
        best = min(best, (min(cost), grid[int(np.argmin(cost))]))
    return best[1] + edge, best[0] / n.sum()


def load(clall, known, cycles, s148m, s160w, *_):
    """listed: tag -> place, clicks, holes. norway: tag -> the same from both records, with the minute marks of depth"""
    import rdata

    warnings.filterwarnings("ignore")
    c = pd.read_csv(clall, names=["row", "sss", "tag", "z"], usecols=["sss", "tag", "z"], skiprows=1, sep=" ").sort_values("sss")
    c = {tag: (x.sss.to_numpy(), x.z.to_numpy()) for tag, x in c.groupby("tag")}
    y = rdata.read_rda(cycles)["ddata1"].rename(columns=str)
    y = {str(tag): x for tag, x in y.groupby(y.tag.astype(str))}
    listed, norway, fit = {}, {}, []
    for tag, where in pd.read_csv(known, sep=" ")[["tag", "location"]].itertuples(index=False):
        t, n = c[tag][0], y[tag].nclick.to_numpy(float)
        at, off = place_cycles(t, y[tag].durations.to_numpy(float), n)
        fit.append(off)
        listed[tag] = dict(place=where, t=t, holes=[(at[i], at[i + 1]) for i in np.flatnonzero(n < FEW * np.median(n[n > 0]))] + FAILED.get(tag, []))
    print(f"dive cycles laid on {len(fit)} tags. Summed difference in the numbers of clicks: {np.median(fit):.1%} of all in the middle, {max(fit):.1%} at most")
    q = rdata.read_rda(s148m)["mtab"].rename(columns=str)
    j = rdata.read_rda(s160w)["mtab"].rename(columns=str)
    calm = ["Baseline", "Tagging", "Post Tagging"]
    marks = [(str(tag), x.sfromtot, x.depth_first, x.RC_prop.add(x.BUZZ_prop, fill_value=0), ~x.Session.astype(str).isin(calm)) for tag, x in q.sort_values("sfromtot").groupby(q.Tag_ID.astype(str))]
    marks += [(str(tag), x.datetime - x.datetime.min(), x.depth_first, x.BUZZ_pres, (x.SEL_max_incr.fillna(0) > 0) | x.NS.fillna(False).astype(bool) | x.TS.fillna(False).astype(bool)) for tag, x in j.sort_values("datetime").groupby(j.ind.astype(str))
              if str(tag) in c and str(tag) not in (COPIED, TWICE)]
    for tag, u, depth, clicking, loud in marks:
        u, depth, clicking, loud = (x.to_numpy(float) for x in (u, depth, clicking, loud))
        t, z = c.get(tag, (np.empty(0), np.empty(0)))
        shift, off = clock(u, depth, t, z) if len(t) else (0.0, np.nan)
        u = u + shift
        has = np.histogram(t, np.append(u, u[-1] + 60))[0] > 0 if len(t) else np.zeros(len(u), bool)
        add = u[(np.nan_to_num(clicking) > 0) & ~has] + 30  # minutes that the field team marked as clicking and the click table lacks: one click in the middle
        dark = np.isnan(clicking) & ~((u >= t[0]) & (u <= t[-1]) if len(t) else np.zeros(len(u), bool))  # neither the team nor the table knows
        first = -np.inf if tag in SONAR else u[loud > 0][0] if loud.any() else np.inf
        norway[tag] = dict(place="Norway", t=np.sort(np.concatenate([t, add])), holes=listed.get(tag, {}).get("holes", []) + [(x, x + 60) for x in u[dark]], u=u, depth=depth, calm=u < first, apart=off, added=len(add), dark=dark.sum())
    return listed, norway


def pressure(folder):
    sys.path.insert(0, str(HERE.parents[1] / "tools"))
    import s06

    return {tag: np.ravel(s06.loadmat(str(pathlib.Path(folder) / f"{tag}prh10.mat"))["p"]).astype(float)[::10] for tag in S.DOMINICA}


def rows(listed, norway):
    on = pd.read_csv(HERE.parent / "behaviour-labels/deployments.csv").set_index("tag").on_whale_s  # some tags off Dominica began to record before they sat on the whale
    more = {tag: x for tag, x in norway.items() if tag not in listed}
    block = blocks({tag: x["place"] for tag, x in (listed | more).items()})
    note = lambda tag: "airguns" if tag in AIRGUNS else "damaged" if tag in DAMAGED else ""
    out = []
    for number, (tag, x) in enumerate((listed | more).items(), 1):
        about = (x["place"], block[tag], number, note(tag))
        if tag in more:
            out.append(("sonar", *about, *row(x["t"], x["holes"])))
            continue
        out.append(("main", *about, *row(x["t"], x["holes"])))
        out.append(("kept", *about, *row(x["t"], ())))
        out.append(("late", *about, *row(x["t"], x["holes"], on.get(tag, 0) + 3600)))
    return pd.DataFrame(out, columns=["kind", "place", "block", "tag", "note", *NAMES])


# ---- the group, and measured depth

def group(listed, calls):
    """Off Dominica, at the same moments: its clicks, or also every call listed on its tag. Its clicks, or those of the whales that wore tags with it"""
    coda = pd.read_csv(calls, low_memory=False, usecols=["Tag", "TsTo"])
    print("DOES THE GROUP GIVE IT AWAY? Off Dominica, the same moments in each pair of lines, %")
    head("minutes", WATCH)
    b = blocks({tag: "Dominica" for tag, x in listed.items() if x["place"] == "Dominica"})
    one, also, alone, any_ = [], [], [], []
    for tag in S.DOMINICA:
        t, holes = listed[tag]["t"], listed[tag]["holes"]
        s = coda.TsTo[coda.Tag == tag[:2] + tag[5:]].to_numpy(float)
        s = s + SKIP[2] * (s >= SKIP[1]) if tag == SKIP[0] else s
        if len(s):
            now = np.arange(t[0] + 3600, t[-1], STEP)
            now = now[ago(now, t, holes)[1]]
            one.append((b[tag], *silent(now, t, (), WATCH)))
            also.append((b[tag], *silent(now, np.sort(np.concatenate([t, s])), (), WATCH)))
    for day in WORN:
        x = [listed[tag]["t"] + h for tag, h in day.items()]
        holes = [(a + h, b + h) for tag, h in day.items() for a, b in listed[tag]["holes"]]
        now = np.arange(max(t[0] for t in x) + 3600, min(t[-1] for t in x), STEP)
        now = now[np.all([ago(now, t, holes)[1] for t in x], 0)]
        first = b[next(iter(day))]
        alone.append((first, *np.mean([silent(now, t, (), WATCH) for t in x], 0)))
        any_.append((first, *silent(now, np.sort(np.concatenate(x)), (), WATCH)))
    for name, r in ((f"its clicks, {len(one)} tags with a list of calls", one), ("its clicks or any call listed on its tag", also), (f"its clicks, mean of those worn together, {len(alone)} days", alone), ("a click of any of them", any_)):
        k = pd.DataFrame(r, columns=["block", "m", *map(str, WATCH)])
        line(f"{name}, {k.m.sum() / 60:.0f} h", k, ratio("m", list(map(str, WATCH))))
    for day, x, y in zip(WORN, alone, any_):
        print(f"      {', '.join(day)}: {x[1] / 60:.1f} h, 30 min without a click of one {x[3] / max(x[1], 1e-9):.0%}, of any {y[3] / max(y[1], 1e-9):.0%}")


def depths(listed, norway, deep):
    print("THE SHIP: share of the time above 15 m that comes within so many minutes of the last click, from measured depth, %")
    head("minutes", S.HOLD)
    names = list(map(str, S.HOLD))
    f = ratio("m", names)

    def table(parts, place):
        b = blocks({tag: place for tag in parts})
        return pd.DataFrame([(b[tag], len(a), *((a <= h).sum() for h in S.HOLD)) for tag, a in parts.items()], columns=["block", "m", *names])

    dom = {}
    for tag, p in deep.items():
        t, now = listed[tag]["t"], np.arange(len(p), dtype=float)
        now = now + SKIP[2] * (now >= SKIP[1]) if tag == SKIP[0] else now
        a, ok = ago(now, t, listed[tag]["holes"])
        dom[tag] = a[ok & (p < SHALLOW)]
    line(f"Dominica, {len(dom)} tags, {sum(map(len, dom.values())) / 3600:.0f} h", table(dom, "Dominica"), f)

    def off(tags, top=SHALLOW, calm=False):
        out = {}
        for tag in tags:
            x = norway[tag]
            a, ok = ago(x["u"], x["t"], x["holes"])
            out[tag] = a[ok & (x["depth"] < top) & (x["calm"] if calm else True)]
        return table({k: v for k, v in out.items() if len(v)}, "Norway")

    b = blocks({tag: "Norway" for tag in norway})
    fresh = [tag for tag, x in norway.items() if b[tag] not in {b[s] for s in SEEN} and x["calm"].any()]
    x = off(fresh, calm=True)
    v, low, high = line(f"NORWAY, not seen before, before any sonar, {len(x)} tags, {x.block.nunique()} blocks, {x.m.sum() / 60:.0f} h", x, f)
    i = S.HOLD.index(30)
    word = "yes" if low[i] >= 0.9 else "no" if high[i] < 0.9 else "cannot tell"
    out = [f(x[x.block != b])[i] for b in x.block.unique()]
    print(f"      30 min with any one block left out: {100 * min(out):.0f} to {100 * max(out):.0f}")
    whole = pd.read_csv(HERE.parent / "buzz-marks/recordings.csv").query("whole == 'yes'").recording.tolist()
    for name, tags, more in (("the same tags, all the time", fresh, {}), ("Norway, all tags, before any sonar", norway, dict(calm=True)), ("Norway, all tags, all the time", norway, {}),
                             ("   above 10 m", norway, dict(top=10)), ("   above 20 m", norway, dict(top=20)), ("   only the click lists found whole (#2964)", [t for t in norway if t in whole], {})):
        x = off(tags, **more)
        line(f"{name}, {len(x)} tags, {x.m.sum() / 60:.0f} h", x, f)
    print(f"ANSWER to the forecast that 30 minutes cover 90% for undisturbed males off Norway: {word}")


def check(*files):
    listed, norway = load(*files)
    k = rows(listed, norway)
    m = k[k.kind == "main"]
    print(len(listed), "listed tags,", {p: (len(x), f"{x.block.nunique()} blocks") for p, x in m.groupby("place")})
    print("holes:", sum(len(merge(x["holes"])) for x in listed.values()), "on", sum(bool(x["holes"]) for x in listed.values()), "tags. Silences left out for them:", int(k[k.kind == "kept"].silences.sum() - m.silences.sum()), "of", int(k[k.kind == "kept"].silences.sum()))
    b = blocks({tag: "Norway" for tag in norway})
    fresh = [tag for tag, x in norway.items() if b[tag] not in {b[s] for s in SEEN} and x["calm"].any()]
    print(f"Norway with depth: {len(norway)} tags in {len(set(b.values()))} blocks. For the forecast {len(fresh)} in {len({b[t] for t in fresh})}, {sum(norway[t]['calm'].sum() for t in fresh) / 60:.0f} h before any sonar: {', '.join(fresh)}")
    for tag, x in norway.items():
        print(f"  {tag}: depths {x['apart']:.2f} m apart, {x['added']} minutes of clicking added, {x['dark']} minutes unknown, {len(merge(listed.get(tag, {}).get('holes', [])))} holes of the click table, {x['calm'].sum() / 60:.1f} of {len(x['u']) / 60:.1f} h before any sonar")


def count(*files):
    listed, norway = load(*files)
    k = rows(listed, norway)
    k.to_csv(HERE / "rules.csv", index=False)
    score(k)
    x = {tag: listed[tag] for tag in FAIS}
    v = np.sum([silent(np.arange(y["t"][0] + 3600, y["t"][-1], STEP), y["t"], y["holes"], [43]) for y in x.values()], 0)
    print(f"The seven whales of Fais and others 2016: 43 min without a click at {v[1] / v[0]:.1%} of the moments")
    group(listed, files[6])
    depths(listed, norway, pressure(files[5]))


def made():
    m = lambda *x: np.array(x, float) * 60
    # single cases
    r = dict(zip(NAMES, row(np.array([0, 1201.0, 1201 + 1802, 1201 + 1802 + 1800]), ())))
    assert [r["d20"], r["d30"]] == [3, 1], "1,201 s is longer than 20 min, 1,802 s longer than 30, 1,800 s is not"
    assert lost(0, 600, [(120, 300), (240, 420)]) == 300 and lost(0, 100, [(100, 200)]) == 0, "holes that overlap count once, one that only touches does not"
    t = m(0, 100, 101, 200)
    assert row(t, ())[-len(DELAY) - 1] == 2 and row(t, [(60 * 20, 60 * 60)])[-len(DELAY) - 1] == 1, "a silence with a hole in it is left out"
    now = m(10, 21, 30, 100.5, 150)
    a, ok = ago(now, t, [(60 * 20, 60 * 60)])
    assert ok.tolist() == [True, True, False, True, True] and np.allclose(a, [10, 21, 30, 0.5, 49]), "in it a moment counts until five minutes of the hole have passed, and again after the next click"
    a, b = m(0, 60, 120), m(20, 100)
    now = np.arange(20 * 60, 100 * 60, STEP)
    one, two, both = silent(now, a, (), [20, 30]), silent(now, b, (), [20, 30]), silent(now, np.sort(np.concatenate([a, b])), (), [20, 30])
    assert one[0] == two[0] == both[0] and both[1] <= min(one[1], two[1]) and both[2] <= min(one[2], two[2]), "the same moments for one whale and for both"
    assert len(set(blocks({"sw02_253a": "G", "sw02_254a": "G", "sw02_254b": "G", "sw02_256a": "G", "sw02_255a": "X"}).values())) == 3
    print("single cases: as they should be")
    # whales that click for 40 min on average and fall silent for 9 min and a rest: 8 min on average, one time in twenty two hours longer. The shares have a formula
    rng = np.random.default_rng(4)
    over = lambda w: np.array([0.95 * (8 * np.exp(-(x - 9) / 8) if x > 9 else 17 - x) + 0.05 * (8 * np.exp(-(x - 129) / 8) if x > 129 else 137 - x) for x in w])  # mean of what goes beyond x
    out = []
    for i in range(60):
        d, c = 9 + rng.exponential(8, 1000) + np.where(rng.random(1000) < 0.05, 120, 0), rng.exponential(40, 1000)
        on = np.cumsum(np.concatenate([[0], (d + c)[:-1]]))
        t = np.unique(np.concatenate([on, on + c, *(np.arange(a, a + b, 5) for a, b in zip(on, c) if b > 5)])) * 60
        out.append(("main", "GoM", i, i, "", *row(t, ())))
    k = pd.DataFrame(out, columns=["kind", "place", "block", "tag", "note", *NAMES])
    mean = 40 + 9 + 8 + 6
    print("watches to an hour, put in", np.round(100 * over(WATCH) / mean, 1), "read", np.round(100 * ratio("m60", [f"s{w}" for w in WATCH])(k), 1))
    print("longer watches,     put in", np.round(100 * over(LONG) / mean, 1), "read", np.round(100 * ratio("m180", [f"l{w}" for w in LONG])(k), 1))
    tail = [0.95 * np.exp(-(w - 9) / 8) + 0.05 * (np.exp(-(w - 129) / 8) if w > 129 else 1) for w in DELAY]
    print("delays,             put in", np.round(100 * np.array(tail), 1), "read", np.round(100 * ratio("silences", [f"d{w}" for w in DELAY])(k), 1))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    todo = {("made", 0): made, ("score", 0): score, ("check", 7): check, ("count", 7): count}.get((step, len(rest)))
    todo(*rest) if todo else sys.exit(__doc__)
