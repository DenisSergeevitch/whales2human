"""What we counted after the reading, in no plan: the numbers under "Counted afterwards" on the result page and some more.

python3 after.py                                                     from the tables of this folder, of ../../day-intervals and of ../../whale-minutes, no sound, half a minute
python3 after.py clicks FIRST NEW sperm-whale-dialogues.csv BUZZES   writes last-clicks.csv: the last 13 clicks that the program takes, in the 45 real ends and in the 28 planted ones that the new labellers saw, and for the planted ones also the 12 clicks that were planted. Needs the sound, a minute"""
import csv
import datetime
import gzip
import importlib.util
import sys
import zlib
from collections import Counter, defaultdict
from multiprocessing import Pool

import numpy as np

import eyes
import net
import reader
from ends import both, follow
from four import HERE
from plants import CUT, plant, turned, voice
from score import KINDS, WAYS, Places, days_equal, say, sing

KEEP, NEAR = 13, .0021                  # clicks kept of each end; a sound on a sheet is a click of the program if they lie this near to each other, s
VISIT = 3                               # days: ends at one station not further apart than this are one visit


# ---- last-clicks.csv, from the sound

def sheets_as_drawn():
    """Name, id and planting of every sheet, in the order in which sheets.py drew them."""
    rng, want = np.random.default_rng(31), []
    for lot in (HERE / "sheets.txt").read_text().strip().split("\n\n"):
        lot = [(q[0], tuple(q[1:]) or None) for q in map(str.split, lot.splitlines())]
        want += [lot[i] for i in rng.permutation(len(lot))]
    return [(f"sheet_{n + 1:02d}", *w) for n, w in enumerate(want)]


def last(job):
    """The last clicks of one end. For a planted one the same end is planted again, with the random numbers of its sheet."""
    name, folder, r, how, nets, C, B, V = job
    s, middle, own, n, c = follow(folder, r, nets)
    new = []
    if how:
        import rulers
        rng, (way, kind) = np.random.default_rng(zlib.crc32((name + r["id"]).encode())), how
        call, buzz = rulers.rhythms(C, B, float(np.median(np.diff(middle))) / s.rate, s.deaf / s.rate, rng)
        L = call if kind == "calls" else buzz
        gaps, odd, levels = L[rng.integers(len(L))][1], 1 + int(rng.integers(3)), np.zeros(CUT)
        others = [v for i, _, v in V if i != r["id"]]
        v = turned(voice(s, c[:-CUT]), rng) if way == "turned" else others[rng.integers(len(others))] if way in ("other", "drift") else None
        if way in ("other", "turned"):
            levels[-odd:] = rng.uniform(-6, 6, odd)
        s, new = plant(s, c, gaps, rng, "strange" if way in ("other", "turned") else way, v, odd, levels)
        c = reader.Reader(s, own, nets).follow(c[:-CUT], len(c) + 25)
    return [(r["id"], " ".join(how or ""), who, k - len(q) + 1, round(int(t) / s.rate, 5)) for who, q in (("program", c[-KEEP:]), ("planted", new)) for k, t in enumerate(q)]


def write_clicks(first, new, calls, buzzes):
    import rulers
    N, series = net.Networks(), {r["id"]: (f, r) for f, r, _ in both(first, new)}
    real = [r["id"] for name in ("again.csv", "read.csv") for r in reader.rows(HERE / name)]
    C, B = rulers.calls(calls), rulers.buzzes(buzzes)
    with Pool(8) as p:
        V = [v for v in p.map(sing, [series[i] for i in sorted(series)[:143:6]], chunksize=1) if v]
        jobs = [("", i, None) for i in sorted(real)] + sorted((x for x in sheets_as_drawn() if x[2]), key=lambda x: x[1:])
        out = p.map(last, [(name, *series[i], how, N.of(reader.day(series[i][1])), C, B, V) for name, i, how in jobs], chunksize=1)
    with open(HERE / "last-clicks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id planted whose click time_in_piece_s".split())
        w.writerows(line for end in out for line in end)
    print(len(out), "ends")


# ---- the numbers, from the tables

def near(x, times):
    return min((abs(x - t) for t in times), default=9.)


def ends():
    """Every end with its sheet, the clicks of the program and what they say: the program alone, the labellers alone, and both together, the clicks of the program and those that both labellers named and the program had not taken."""
    clicks, out = defaultdict(list), []
    for r in reader.rows(HERE / "last-clicks.csv"):
        clicks[r["id"], r["planted"], r["whose"]].append(float(r["time_in_piece_s"]))
    read = {r["id"]: r for name in ("again.csv", "read.csv") for r in reader.rows(HERE / name)}
    fresh = {r["id"] for r in reader.rows(HERE / "read.csv")}
    for name in ("labels.csv", "new-labels.csv"):
        for (i, planted), q in eyes.sheets(HERE / name).items():
            if planted and name == "labels.csv":            # the planted ends of the first labellers were made by an earlier version of the programs
                continue
            t, c, true = lambda r: float(r["time_in_piece_s"]), clicks[i, planted, "program"], clicks[i, planted, "planted"]
            named = [t(r) for r in q if r["eyes_1"] == r["eyes_2"] == "own"]
            more = [x for x in named if near(x, c) >= eyes.PULSE]
            if not planted:
                assert int(read[i]["steady"]) == eyes.steady(c), i
            out.append(dict(id=i, planted=planted, new=i in fresh, clicks=c, sheet=[t(r) for r in q], named=named, more=more, true=true, finished=not planted and read[i]["finished"] == "1",
                            program=eyes.steady(c), eyes=eyes.steady(eyes.clicks(q, eyes.both)), together=eyes.steady(sorted(c + more)), truth=eyes.steady(true) if true else None, steps=np.diff(np.diff(c[-6:])) > 0))
    return out


def factor(weights):
    """By how much an interval from days drawn again has to be widened, experiments/day-intervals (T-2716)."""
    path = HERE.parents[1] / "day-intervals" / "cover.py"
    if not path.exists():
        return float("nan")
    spec = importlib.util.spec_from_file_location("cover", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return float(m.factor(np.array(weights, float)))


def visits(P, E):
    """Ends at one station on days not further than VISIT apart, one after the other, are one visit."""
    at = {}
    for station in {P.day[r["id"]][:-11] for r in E}:
        days, k = sorted({P.day[r["id"]][-10:] for r in E if P.day[r["id"]][:-11] == station}), 0
        for a, d in enumerate(days):
            k += a > 0 and (datetime.date.fromisoformat(d) - datetime.date.fromisoformat(days[a - 1])).days > VISIT
            at[f"{station} {d}"] = station, k
    return {r["id"]: at[P.day[r["id"]]] for r in E}


def grid(rows_, who, ids):
    """Shares by place and source, ways of planting counted equally: rows_ yields (place, way, source, hits, all)."""
    t = defaultdict(lambda: np.zeros(2))
    for i, way, k, hits, n in rows_:
        t[i, way, k] += hits, n
    out = np.full((len(ids), len(who)), np.nan)
    for a, i in enumerate(ids):
        for b, k in enumerate(who):
            q = [x[0] / x[1] for way in WAYS if (x := t.get((i, way, k))) is not None and x[1]]
            out[a, b] = np.mean(q) if q else np.nan
    return np.where(np.isnan(out), np.nanmean(out, 1, keepdims=True), out)


def drawn(P, F, y, sides, days_equal=False, draws=10000):
    """y: what is averaged over the real ends. sides: {name: grid}, its columns are dates of the calls or whales. Gives for each draw of days, dates and whales the means of y and of every grid, first the plain means."""
    rng, days = np.random.default_rng(5), sorted({P.day[r["id"]] for r in F})
    d = np.array([days.index(P.day[r["id"]]) for r in F])
    n = np.bincount(d)
    w0, sizes = 1 / n[d] if days_equal else np.ones(len(F)), {t.shape[1] for t in sides.values()}
    mean = lambda w, c: [np.average(y, weights=w)] + [np.average(t @ c[t.shape[1]], weights=w) for t in sides.values()]
    out = [mean(w0, {k: np.ones(k) / k for k in sizes})]
    for _ in range(draws):
        out.append(mean(w0 * rng.multinomial(len(days), np.ones(len(days)) / len(days))[d], {k: rng.multinomial(k, np.ones(k) / k) / k for k in sorted(sizes)}))
    return np.array(out), len(days), n


def show(v, wide=None):
    m, (a, b) = v[0], np.quantile(v[1:], [.025, .975])
    return f"{100 * m:.0f} ({100 * a:.0f} to {100 * b:.0f}" + (f", wider {100 * (m - wide * (m - a)):.0f} to {100 * (m + wide * (b - m)):.0f})" if wide else ")")


def in_truth(P, F, days_equal=False):
    """How many of these ends are steady in truth? We look for the mixture of planted calls and buzzes that is read as steady as often as the real ends, and take the same mixture of what the planted ends are in truth."""
    ids, sides = [r["id"] for r in F], {}
    for kind in KINDS:
        for what, (a, b) in dict(read=(4, 3), true=(1, 0)).items():
            sides[kind, what] = grid(((i, w, k, v[a], v[b]) for (i, w, q, k), v in P.t.items() if q == kind and i in ids), P.who[kind], ids)
    for what in ("program", "together"):
        V, days, n = drawn(P, F, np.array([r[what] for r in F], float), sides, days_equal)
        x, c, C, b, B = V.T
        T, wide = B + (x - b) / (c - b) * (C - B), factor(np.ones(days) if days_equal else n)
        if what == "program":
            print(f"   {'days' if days_equal else 'ends'} count equally: {len(F)} ends on {days} days, worth {n.sum() ** 2 / (n ** 2).sum():.1f} equal ones, intervals to be widened {wide:.2f} times by T-2716. Planted calls {100 * c[0]:.0f}% read as steady, {100 * C[0]:.0f}% in truth. Planted buzzes {100 * b[0]:.0f}% and {100 * B[0]:.0f}%")
        print(f"      {what:8s}: read as steady {show(x, wide)}%. In truth {show(T, wide)}%, less the calls {show(T - C, wide)} points")


def lost(P, F, what):
    """Clicks that nobody notices break steady ends, those of whales that end like the calls and those of whales that end like the buzzes. What share of the steady ends would they have to break, on top of what the planted ends show, until the odds for the buzzes fall to 10 to 1, and to 1 to 1?"""
    y, c, b = np.array([r[what] for r in F]), *(np.array([P.share(r["id"], k) for r in F]) for k in KINDS)
    fit = lambda p: np.where(y, np.log(p), np.log(1 - p)).sum()
    f = np.arange(0, .951, .001)
    odds = np.exp([fit(b * (1 - x)) - fit(c * (1 - x)) for x in f])
    word = lambda k: f"{f[np.argmax(odds <= k)]:.0%}"
    return f"{say(odds[0])}, 10 to 1 if {word(10)} more are lost, even at {word(1)}"


def odds_drawn(P, yes, draws=2000):
    """The odds of the second plan, if the dates of the calls and the whales are drawn again."""
    rng, ids, out = np.random.default_rng(3), list(yes), []
    y = np.array([yes[i] for i in ids], bool)
    t = {k: np.array([[[(v[4] / v[3]) if (v := P.t.get((i, way, k, who))) and v[3] else np.nan for who in P.who[k]] for way in WAYS] for i in ids]) for k in KINDS}
    for _ in range(draws):
        p = {}
        for k, x in t.items():
            w = np.where(np.isnan(x), 0, rng.multinomial(x.shape[2], np.ones(x.shape[2]) / x.shape[2]))
            with np.errstate(invalid="ignore"):
                p[k] = np.clip(np.nanmean((np.nan_to_num(x) * w).sum(2) / w.sum(2), 1), .1, .9)
        c, b = p["calls"], p["buzzes"]
        out.append(np.exp(np.where(y, np.log(b / c), np.log((1 - b) / (1 - c))).sum()))
    return np.quantile(out, [.025, .975])


def second_test(P, new, old, V):
    F = [r for r in new if r["finished"]]
    yes, by_eyes = {r["id"]: r["program"] for r in F}, {r["id"]: r["eyes"] for r in F}
    print("THE SECOND TEST")
    print(f"   {say(P.odds(yes))}, 95% {odds_drawn(P, yes)[0]:.0f} to {odds_drawn(P, yes)[1]:.0f} if the dates of the calls and the whales are drawn again. Without A099 {say(P.odds({i: v for i, v in yes.items() if i != 'A099'}))}, with A099 steady {say(P.odds(yes | {'A099': 1}))}")
    print(f"   by the labellers {say(P.odds(by_eyes))}, 95% {odds_drawn(P, by_eyes)[0]:.0f} to {odds_drawn(P, by_eyes)[1]:.0f}. With B002 steady, too, {say(P.odds(by_eyes | {'B002': 1}))}")
    print("   by the measure of the first plan:")
    for text, what in (("as read", "program"), ("with A099 steady", "together")):
        print("     ", text)
        days_equal(P, [dict(id=r["id"], day=P.day[r["id"]], finished=1, steady=r[what]) for r in F])
    series = {r["id"]: r for r in reader.rows(HERE.parent / "series.csv") + reader.rows(HERE / "series.csv")}

    def when(r):
        s = series[r["id"]]
        return datetime.datetime.strptime(s["recording"].split(".")[1], "%Y%m%dT%H%M%SZ").timestamp() + int(s["first_sample"]) / 16000 + r["clicks"][-1]
    gap = {r["id"]: min((abs(when(r) - when(q)), q["id"]) for q in old if P.day[q["id"]][:-11] == P.day[r["id"]][:-11]) for r in new}
    print("   ends less than 20 minutes from an end of the first test: " + ", ".join(f"{i} {t:.0f} s from {q}" for i, (t, q) in gap.items() if t < 1200))
    print(f"   ends on a visit without one of the first test: {', '.join(r['id'] for r in new if V[r['id']] not in {V[q['id']] for q in old})}")


def labellers(E, S):
    new = [r for r in E if r["new"]]
    print("\nPROGRAM AND LABELLERS")
    took = [(r, t) for r in new for t in r["clicks"] if near(t, r["sheet"]) <= NEAR and t >= min(r["sheet"]) - NEAR]
    print(f"   in the 14 new ends {len(took)} clicks of the program on the sheets, {sum(near(t, r['named']) <= NEAR for r, t in took)} of them named by both. Named by both and not taken: "
          + ", ".join(f"{r['id']} {1000 * (x - r['clicks'][-1]):+.0f} ms from the last click of the program" for r in new for x in r["more"]))
    L = [(r, t) for r in S for t in r["true"] if near(t, r["sheet"]) <= NEAR]
    print(f"   in the {len(S)} planted ends {len(L)} planted clicks are on the sheets, {sum(t > min(r['sheet']) and near(t, r['sheet']) > NEAR for r in S for t in r['true'])} more were too weak or too near to another sound for a picture of their own. Of the {len(L)} the program lost {sum(near(t, r['clicks']) > NEAR for r, t in L)}, the labellers {sum(near(t, r['named']) > NEAR for r, t in L)}, both {sum(near(t, r['clicks']) > NEAR and near(t, r['named']) > NEAR for r, t in L)}. "
          f"Other sounds named by both: {sum(near(t, r['true']) > NEAR for r in S for t in r['named'])}, {sum(t < min(r['true']) - NEAR for r in S for t in r['named'])} of them before the first planted click, where the clicks of the whale itself are")
    K = [(r, t) for r in S for t in r["true"] if near(t, r["sheet"]) <= NEAR or t > min(r["sheet"])]
    gone = [(r, t) for r, t in K if near(t, r["clicks"]) > NEAR]
    print(f"   of all {len(K)} planted clicks since the beginning of the sheets the program lost {len(gone)}. The labellers named {sum(near(t, r['named']) <= NEAR for r, t in gone)} of these")
    for name, Q in (("steady in truth", [r for r in S if r["truth"]]), ("not steady", [r for r in S if not r["truth"]])):
        print(f"   {len(Q)} planted ends are {name}: read as steady by the program {sum(r['program'] for r in Q)}, by the labellers {sum(r['eyes'] == 1 for r in Q)}, by both together {sum(r['together'] for r in Q)}")
    for name, Q in (("planted", S), ("real", [r for r in E if r["finished"]])):
        print(f"   {name} ends that the clicks of the labellers make steady: {', '.join(r['id'] for r in Q if r['together'] > r['program']) or 'none'}. That they break: {', '.join(r['id'] for r in Q if r['together'] < r['program']) or 'none'}")
    after_last = lambda q: [r for r in q if any(x > r["clicks"][-1] for x in r["more"])]
    print(f"   ends in which they name a click after the last one of the program: real {len(after_last(E))} of {len(E)}, planted {len(after_last(S))} of {len(S)}")


def all_ends(P, E, V):
    old, new = [r for r in E if not r["new"]], [r for r in E if r["new"]]
    print("\nALL ENDS TOGETHER")
    for name, Q in (("first test, read again", old), ("second test", new), ("all", E)):
        Q = [r for r in Q if r["finished"]]
        print(f"   {name}: {len(Q)} finished, steady by the program {sum(r['program'] for r in Q)}, by the labellers {sum(r['eyes'] for r in Q)}, by both together {sum(r['together'] for r in Q)}. Read without error the calls would give {sum(P.mean(r['id'], 'calls', WAYS, 1, 0) for r in Q):.1f}, the buzzes {sum(P.mean(r['id'], 'buzzes', WAYS, 1, 0) for r in Q):.1f}")
        for what in ("program", "together"):
            print(f"      odds, {what}: {lost(P, Q, what)}")
    F = [r for r in E if r["finished"]]
    print("   How many are steady in truth?")
    in_truth(P, F)
    in_truth(P, F, days_equal=True)
    print("   The 13 ends of the second test alone")
    in_truth(P, [r for r in F if r["new"]])
    in_truth(P, [r for r in F if r["new"]], days_equal=True)
    print("   The ends in places that keep the three rules of the second plan")
    in_truth(P, [r for r in F if P.passes(r["id"])])

    def plain(Q, what):
        m = lambda kind, a, b: np.mean([P.mean(r["id"], kind, WAYS, a, b) for r in Q])
        c, b, C, B = m("calls", 4, 3), m("buzzes", 4, 3), m("calls", 1, 0), m("buzzes", 1, 0)
        return B + (np.mean([r[what] for r in Q]) - b) / (c - b) * (C - B)
    for what in ("program", "together"):
        z = [plain([r for r in F if V[r["id"]] != v], what) for v in sorted(set(V.values()))]
        print(f"   without any one of the {len(set(V.values()))} visits, {what}: {min(z):.0%} to {max(z):.0%}")
    print(f"   {len(E)} ends on {len({P.day[r['id']] for r in E})} days and {len(set(V.values()))} visits (days up to {VISIT} apart)")


def steps(P, E):
    """Where in the last four steps do the ends go back? From steps.csv, planted anew (steps.py)."""
    F, R = [r for r in E if r["finished"]], reader.rows(HERE / "steps.csv")
    print("\nWHERE DO THE ENDS GO BACK? A step is a gap against the one before it")
    for name, Q in (("all", F), ("second test", [r for r in F if r["new"]])):
        print(f"   {name}: steps back in {len(Q)} ends, from the fourth last to the last: {', '.join(str(int(x)) for x in (~np.array([r['steps'] for r in Q])).sum(0))}. Ends with none, one, more: {', '.join(str(sum((~r['steps']).sum() == k for r in Q)) for k in (0, 1))}, {sum((~r['steps']).sum() > 1 for r in Q)}")
    ids = [r["id"] for r in F]
    print(f"   steps that go up in all {len(F)} ends, from the fourth last to the last: real {', '.join(f'{x:.0%}' for x in np.mean([r['steps'] for r in F], 0))}; " + "; ".join(f"planted {kind} " + ", ".join(f"{grid(((r['id'], r['way'], r['source'], int(r['read']) * (r['steps'][k] == '1'), int(r['read'])) for r in R if r['kind'] == kind and r['id'] in ids), P.who[kind], ids).mean():.0%}" for k in range(4)) for kind in KINDS))
    pace = {r["id"]: float(r["last_gap_in_paces"]) for name in ("again.csv", "read.csv") for r in reader.rows(HERE / name)}
    slow = [(g := np.diff(r["clicks"][-6:]))[k] / (g[-1] / pace[r["id"]]) for r in F for k in range(4) if not r["steps"][k]]
    print(f"   {len(slow)} steps back in the real ends. In {sum(x >= 1.5 for x in slow)} of them the gap before the step is at least 1.5 times the usual gap of the buzz, in {sum(x >= 2 for x in slow)} at least twice")
    earlier = np.array([(np.diff(np.diff(r["clicks"])) > 0)[-7:-4] for r in F])
    print(f"   the three steps before these in the real ends: {', '.join(f'{x:.0%}' for x in earlier.mean(0))}")
    parts = (("the last two up", slice(2, 4)), ("the two before up", slice(0, 2)), ("all four up", slice(0, 4)))
    for name, Q in (("all", F), ("second test", [r for r in F if r["new"]])):
        ids = [r["id"] for r in Q]
        wide = factor(list(Counter(P.day[i] for i in ids).values()))
        for text, part in parts:
            hit, sides = lambda r: set(r["steps"][part]) == {"1"}, {}
            for kind in KINDS:
                q = [r for r in R if r["kind"] == kind and r["id"] in ids]
                for what in ("read", "planted"):
                    sides[kind, what] = grid(((r["id"], r["way"], r["source"], int(r[what]) * hit(r), int(r[what])) for r in q), P.who[kind], ids)
            x, c, C, b, B = drawn(P, Q, np.array([r["steps"][part].all() for r in Q], float), sides, draws=4000)[0].T
            print(f"   {name}, {text}: real {sum(r['steps'][part].all() for r in Q)} of {len(Q)}, {show(x)}%. Planted calls {100 * c[0]:.0f}%, real less these {show(x - c, wide)}. Planted buzzes {100 * b[0]:.0f}%, real less these {show(x - b, wide)}. In truth calls {100 * C[0]:.0f}%, buzzes {100 * B[0]:.0f}%")


def hidden():
    R = reader.rows(HERE / "hidden.csv")
    print("\nCOULD ONE HIDDEN CLICK HAVE BROKEN THEM? Copies at all places where one more click would make an unsteady end steady (hidden.py)")
    for kind in ("usual", "weaker", "changed"):
        q = [(int(r["places"]), int(r["found"])) for r in R if r["copy"] == kind]
        some = [f / n for n, f in q if n]
        print(f"   {kind}: {len(q)} unsteady ends, {len(q) - len(some)} without any such place. In the other {len(some)} the program finds the copy at {np.mean(some):.0%} of the places on average, in {sum(f == 1 for f in some)} of them at all")
    print("   The yardstick, the usual copy in planted ends whose truth we know (hidden-yardstick.csv)")
    for kind, text in (("broken", "steady calls broken by one lost click"), ("uneven", "buzzes that are uneven in truth and read without error")):
        q = [(int(r["places"]), int(r["found"])) for r in reader.rows(HERE / "hidden-yardstick.csv") if r["kind"] == kind]
        some = [f / n for n, f in q if n]
        print(f"   {len(q)} {text}: {len(q) - len(some)} without any such place, in the other {len(some)} found at {np.mean(some):.0%} of the places")


def minutes(E):
    """What the tables of who clicked when (T-2986) say about our days, and where else whales are as loud."""
    W = HERE.parents[1] / "whale-minutes"
    if not W.exists():
        return
    series = {r["id"]: r for r in reader.rows(HERE.parent / "series.csv") + reader.rows(HERE / "series.csv")}
    where = {r["recorder"]: r for r in reader.rows(W / "recorders.csv")}
    ours = {("Blake Escarpment", "AMAR384"): "BLE2018-384", ("Blake Escarpment", "AMAR705"): "BLE2019-705", ("Savannah Deep", "AMAR509"): "SAV2018-509", ("Savannah Deep", "AMAR679"): "SAV2019-679"}
    kind = {(r["recorder"], r["day"]): r["kind"] for r in reader.rows(W / "days.csv")}
    name = lambda station, recording: (ours[station, recording.split(".")[0]], recording.split(".")[1])
    at = {r["id"]: name(series[r["id"]]["station"], series[r["id"]]["recording"]) for r in E}
    print("\nBY THE TABLES OF T-2986")
    print("   kind of day for our 45 ends:", dict(Counter(kind.get((a, b[:8]), "not listed") or "cannot tell" for a, b in at.values())))
    loud = defaultdict(float)
    for path in sorted((W / "whales").glob("*.csv.gz")):
        with gzip.open(path, "rt") as f:
            for r in csv.DictReader(f):
                k = path.name[:-7], r["recording"]
                if kind.get((k[0], k[1][:8])) != "other" and .5 <= float(r["uneven"] or 99) < 10:
                    loud[k] = max(loud[k], float(r["loud"] or 0))
    searched = {name(r["station"], r["recording"]) for r in reader.rows(HERE / "recordings.csv") if r["searched"]}
    for text, keep in (("at our four recorders", lambda k: k in ours.values()), ("at others, 16 kHz", lambda k: k not in ours.values() and where[k]["samples_per_s"] == "16000"), ("at others, 8 kHz", lambda k: where[k]["samples_per_s"] == "8000")):
        q = {k for k, v in loud.items() if v >= 25 and keep(k[0])}
        print(f"   recordings with a whale of 25 dB or more {text}: {len(q)} on {len({(a, b[:8]) for a, b in q})} days" + (f". We searched {len(q & searched)} of them, and {sum(k in q for k in at.values())} of our 45 ends lie there" if q & searched else ""))


if __name__ == "__main__":
    if sys.argv[1:2] == ["clicks"]:
        write_clicks(*sys.argv[2:6])
    else:
        P, all_ = Places(), ends()
        E, S = [r for r in all_ if not r["planted"]], [r for r in all_ if r["planted"]]
        V = visits(P, E)
        second_test(P, [r for r in E if r["new"]], [r for r in E if not r["new"]], V)
        labellers(E, S)
        all_ends(P, E, V)
        if (HERE / "steps.csv").exists():
            steps(P, E)
        hidden()
        minutes(E)
