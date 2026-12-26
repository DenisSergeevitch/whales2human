"""The score: how many real ends are steady, against two rulers in the same sound (rulers.py): ends of the long calls and ends of the hunting buzzes off Dominica, planted into the same places and read by the same program.

python3 score.py rulers PIECES S01.csv BUZZES    plants both rulers and reads them, writes rulers.csv (about four minutes on eight cores). Of the real ends it uses the signs only
python3 score.py table                           the two rulers in short
python3 score.py power                           what would the reading be if the truth were known? Uses rulers.csv only
python3 score.py rehearse PIECES S01.csv BUZZES calls|buzzes    the whole reading, with a planted end in the place of every real one
python3 score.py read PIECES                     reads the real ends, writes read.csv. Only after the plan is public"""
import csv
import os
import sys
import zlib
from collections import defaultdict
from datetime import date
from multiprocessing import Pool

import numpy as np

from clicks import pace, steady
from ends import HERE, OPEN, clicks_of, rows

FINISHED = 2.5                          # a finished end: its last gap is at least 2.5 times the pace
ENOUGH = .75                            # if fewer than three in four real ends are finished, the reading "uneven" becomes "open"
HALF = .5                               # a place is used if at least half of the ends planted there count
KINDS, WAYS = ("calls", "buzzes"), ("mean", "neighbours")


def look(s, clicks, middle):
    """Last gap in units of the pace, and steady or not."""
    at = np.array([k for k, _, _ in clicks])
    return round(float((at[-1] - at[-2]) / (pace(middle) * s.rate)), 2), int(steady(at))


def rhythms_for(r, way, s, middle, call, buzz):
    import rulers
    rng = np.random.default_rng(zlib.crc32(f"{r['id']} {way}".encode()))
    return rng, dict(zip(KINDS, rulers.rhythms(call, buzz, pace(middle), s.deaf / s.rate, rng)))


def plant_all(job):
    import rulers
    folder, r, call, buzz = job
    s, middle, c, _ = clicks_of(folder, r)
    out = []
    for way in WAYS:
        rng, items = rhythms_for(r, way, s, middle, call, buzz)
        for kind in KINDS:
            for who, gaps in items[kind]:
                z, f, new = rulers.plant(s, c, gaps, rng, way)
                out.append((r["id"], f"{r['station']} {r['date']}", way, kind, who, int((np.diff(gaps[-5:]) > 0).all()), int(z.silent(f)), round(z.open(f)[0], 3), *look(z, f, middle), int(abs(f[-1][0] - new[-1]) <= .0012 * z.rate)))
    return out


def read_one(job):
    """One real end, or a planted one in its place (rehearse)."""
    folder, r, source = job
    s, middle, c, _ = clicks_of(folder, r)
    if source:
        import rulers
        call, buzz, kind = source
        rng, items = rhythms_for(r, WAYS[zlib.crc32(r["id"].encode()) % 2], s, middle, call, buzz)
        for i in rng.permutation(len(items[kind])):
            z, f, _ = rulers.plant(s, c, items[kind][i][1], rng, WAYS[1])
            if z.silent(f) and z.open(f)[0] >= OPEN:
                break
        s, c = z, f
    last, yes = look(s, c, middle)
    at = np.array([k for k, _, _ in c])
    hidden = any(steady(np.sort(np.r_[at, k])) for k in s.open(c)[1])
    return dict(id=r["id"], last_gap_in_paces=last, finished=int(last >= FINISHED), steady=yes, steady_with_one_hidden_click=int(yes or hidden))


# The statistic. A day is a UTC date at one station.

def load():
    """The planted ends, and the ends to be scored: four signs, and at least half of the ends planted there are silent, finished and open."""
    signs = {r["id"]: r for r in rows("ends.csv")}
    good = [k for k, r in signs.items() if r["all_signs"] == "1"]
    table, all_, counted = [], defaultdict(int), defaultdict(int)
    for r in rows("rulers.csv"):
        if r["id"] in good:
            counts = r["silent"] == "1" and float(r["open"]) >= OPEN
            finished = float(r["last_gap_in_paces"]) >= FINISHED
            table.append((r["id"], r["way"], r["kind"], r["source"], counts, finished, int(r["steady"]), int(r["truly_steady"]), int(r["last_click_right"]), float(r["last_gap_in_paces"])))
            all_[r["id"]] += 1
            counted[r["id"]] += counts and finished
    names = [k for k in good if counted[k] >= HALF * all_[k]]
    return [t for t in table if t[0] in names], names, [f"{signs[k]['station']} {signs[k]['date']}" for k in names]


def number(labels):
    order = sorted(set(labels))
    return np.array([order.index(x) for x in labels])


def ruler(table, names, way, kind):
    """ends x sources (dates of the calls or whales): share read as steady among the planted ends that count"""
    who, at = sorted({t[3] for t in table if t[2] == kind}), {k: i for i, k in enumerate(names)}
    n, k = np.zeros((len(names), len(who))), np.zeros((len(names), len(who)))
    for t in table:
        if t[1] == way and t[2] == kind and t[4] and t[5]:
            n[at[t[0]], who.index(t[3])] += 1
            k[at[t[0]], who.index(t[3])] += t[6]
    return np.where(n > 0, k / np.maximum(n, 1), np.nan)


def day_means(days, x):
    """Mean over the ends of each day; nan where nothing can be said."""
    return np.array([[np.mean(c[~np.isnan(c)]) if (~np.isnan(c)).any() else np.nan for c in x[days == d].T] for d in range(days.max() + 1)])


def against(days, real, C, T, draws=10000, seed=5):
    """real: 1 steady, 0 not, nan not finished. Days count equally, and so do the dates of the calls and the Dominica whales. For the intervals days, dates and whales are drawn with repeats;
    the same drawn days serve the real ends and the rulers. Returns the three shares and the 95% intervals of real, real minus calls, real minus buzzes."""
    rng = np.random.default_rng(seed)
    r, c, t = day_means(days, real[:, None])[:, 0], day_means(days, C), day_means(days, T)
    use = ~np.isnan(r)
    r, c, t = r[use], c[use], t[use]
    c, t = np.where(np.isnan(c), np.nanmean(c), c), np.where(np.isnan(t), np.nanmean(t), t)

    def pick(n):
        return rng.multinomial(n, np.ones(n) / n, draws) / n
    D = pick(len(r))
    R, X, Y = D @ r, ((D @ c) * pick(c.shape[1])).sum(1), ((D @ t) * pick(t.shape[1])).sum(1)
    return r.mean(), c.mean(), t.mean(), *(np.quantile(v, [.025, .975]) for v in (R, R - X, R - Y))


def reading(days, real, table, names, draws=10000):
    """UNEVEN: the whole interval below the calls and not below the buzzes. STEADY: the whole interval above the buzzes and not above the calls. Everything else is OPEN, also if the two ways of planting disagree."""
    out, words = [], set()
    for way in WAYS:
        o = against(days, real, ruler(table, names, way, "calls"), ruler(table, names, way, "buzzes"), draws)
        (_, a), (b, c) = o[4], o[5]
        words.add("UNEVEN" if a < 0 and b <= 0 <= c else "STEADY" if b > 0 and o[4][0] <= 0 <= a else "OPEN")
        out.append(o)
    word = words.pop() if len(words) == 1 else "OPEN"
    return ("OPEN" if word == "UNEVEN" and np.mean(~np.isnan(real)) < ENOUGH else word), out


def percent(v):
    return f"{100 * v:.0f}%"


def show(table, names, labels):
    print(f"{len(names)} ends on {len(set(labels))} days, {len(table)} planted ends")
    for way in WAYS:
        for kind in KINDS:
            t = [x for x in table if x[1] == way and x[2] == kind]
            f = np.array([x[6:9] for x in t if x[4] and x[5]], float)
            truth = ruler([(*x[:6], x[7], *x[7:]) for x in t], names, way, kind)
            d = number(labels)
            print(f"{way:10s} {kind:6s}: silent and open {percent(np.mean([x[4] for x in t]))}, of these finished {percent(np.mean([x[5] for x in t if x[4]]))}. Read as steady, days and sources equal: {percent(np.nanmean(day_means(d, ruler(table, names, way, kind))))}"
                  f" (truth {percent(np.nanmean(day_means(d, truth)))}). Steady ones read as steady {percent(f[f[:, 1] == 1, 0].mean())}, uneven ones {percent(f[f[:, 1] == 0, 0].mean())}. Last gap {np.median([x[9] for x in t if x[4]]):.1f} paces")
    lean = [percent(np.mean([x[4] for x in table if x[7] == k])) for k in (1, 0)]
    print(f"do the signs silence and open prefer one kind of end? Both hold for {lean[0]} of the planted steady ends and {lean[1]} of the uneven ones")


def power(table, names, labels, runs=1000):
    """Made-up score sheets. For each day one date of the calls or one Dominica whale is drawn, then for each end of that day one end planted there from that source. The first two rows mix the two ways of planting."""
    rng, days, pool, cut = np.random.default_rng(3), number(labels), defaultdict(list), defaultdict(list)
    for t in table:
        if t[4]:
            pool[t[0], t[1], t[2], t[3]].append(t[6] if t[5] else np.nan)
    source = {kind: sorted({t[3] for t in table if t[2] == kind}) for kind in KINDS}
    print(f"{len(names)} ends on {len(set(labels))} days, {runs} made-up score sheets a row\nIn truth | read as steady | STEADY | UNEVEN | OPEN")
    for text, share, ways in (("all days like the calls", 1., WAYS), ("all days like the calls, all ends read as in the neighbours way", 1., WAYS[1:]), ("three quarters of the days like the calls", .75, WAYS), ("half of the days", .5, WAYS),
                              ("one quarter of the days", .25, WAYS), ("all days like the Dominica buzzes", 0., WAYS), ("all days like the Dominica buzzes, only three whales behind them", -3., WAYS)):
        words, mean = [], []
        for _ in range(runs):
            few = rng.choice(source["buzzes"], 3) if share < 0 else None
            kind = [KINDS[0] if rng.random() < share else KINDS[1] for _ in range(days.max() + 1)]
            who = [rng.choice(few if few is not None else source[k]) for k in kind]
            real = np.full(len(names), np.nan)
            for i, d in enumerate(days):
                way = ways[rng.integers(len(ways))]
                v = pool.get((names[i], way, kind[d], who[d])) or [x for w in source[kind[d]] for x in pool.get((names[i], way, kind[d], w), [])]
                real[i] = v[rng.integers(len(v))] if v else np.nan
            word, out = reading(days, real, table, names, 400)
            words.append(word)
            mean.append(out[0][0])
        print(f"{text} | {percent(np.mean(mean))} | " + " | ".join(percent(np.mean([w == k for w in words])) for k in ("STEADY", "UNEVEN", "OPEN")), flush=True)


def visits(labels):
    """Days at one station not more than three days apart are one visit."""
    out, last = {}, None
    for x in sorted(set(labels), key=lambda x: (x[:-11], x[-10:])):
        day = date.fromisoformat(x[-10:])
        new = last is None or last[0] != x[:-11] or (day - last[1]).days > 3
        out[x] = x if new else out[last[2]]
        last = x[:-11], day, x
    return [out[x] for x in labels]


def report(out, table, names, labels):
    info, signs = {r["id"]: r for r in rows()}, {r["id"]: r for r in rows("ends.csv")}
    o = {x["id"]: x for x in out}
    real = np.array([o[k]["steady"] if o[k]["finished"] else np.nan for k in names], float)
    days = number(labels)
    word, both = reading(days, real, table, names)
    print(f"{len(names)} ends on {len(set(labels))} days, {int((~np.isnan(real)).sum())} finished, {int(np.nansum(real))} of these steady")
    for way, (r, c, t, ir, ic, it) in zip(WAYS, both):
        print(f"{way:10s}: steady {percent(r)} ({100 * ir[0]:.0f} to {100 * ir[1]:.0f}), ruler of the calls {percent(c)}, of the buzzes {percent(t)} | real minus calls {100 * ic[0]:+.0f} to {100 * ic[1]:+.0f}, real minus buzzes {100 * it[0]:+.0f} to {100 * it[1]:+.0f} points")
    print("READING:", word, "\n\nReported only, these change nothing")

    def line(text, keep, value=None):
        i = [k for k in range(len(names)) if keep(names[k])]
        v = np.array([(o[names[k]]["steady"] if o[names[k]]["finished"] else np.nan) if value is None else value(o[names[k]]) for k in i], float)
        if i and (~np.isnan(v)).any():
            d = day_means(number([labels[k] for k in i]), v[:, None])
            print(f"  {text}: {int(np.nansum(v))} of {int((~np.isnan(v)).sum())}, days equal {percent(np.nanmean(d))}")
    loud = np.median([float(info[k]["loud_end_db"]) for k in names])
    line("all ends, unfinished ones too", lambda k: True, lambda x: x["steady"])
    line("one hidden click allowed at a place where a copy is not found", lambda k: True, lambda x: x["steady_with_one_hidden_click"] if x["finished"] else np.nan)
    line("ends where both programs stop at the same click", lambda k: signs[k]["same_last_click"] == "1")
    line("ends where ours goes on", lambda k: signs[k]["same_last_click"] == "0")
    line("louder half", lambda k: float(info[k]["loud_end_db"]) >= loud)
    line("quieter half", lambda k: float(info[k]["loud_end_db"]) < loud)
    for place in sorted({info[k]["station"] for k in names}):
        line(place, lambda k: info[k]["station"] == place)
    v = visits(labels)
    word, both = reading(number(v), real, table, names)
    print(f"  visits in place of days ({len(set(v))}): " + "; ".join(f"{way} real minus calls {100 * b[4][0]:+.0f} to {100 * b[4][1]:+.0f}, minus buzzes {100 * b[5][0]:+.0f} to {100 * b[5][1]:+.0f}" for way, b in zip(WAYS, both)) + f", would read {word}")
    print("  last gap in paces, median: " + f"real {np.median([o[k]['last_gap_in_paces'] for k in names]):.1f}, " + ", ".join(f"planted {kind} {np.median([t[9] for t in table if t[2] == kind and t[4]]):.1f}" for kind in KINDS))


def pool_map(f, jobs):
    with Pool(max(1, (os.cpu_count() or 2) - 2)) as pool:
        return pool.map(f, jobs, chunksize=1)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "rulers":
        import rulers
        good = {r["id"] for r in rows("ends.csv") if r["all_signs"] == "1"}
        call, buzz = rulers.calls(sys.argv[3]), rulers.buzzes(sys.argv[4])
        with open(HERE / "rulers.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow("id day way kind source truly_steady silent open last_gap_in_paces steady last_click_right".split())
            w.writerows(x for y in pool_map(plant_all, [(sys.argv[2], r, call, buzz) for r in rows() if r["id"] in good]) for x in y)
    table, names, labels = load()
    if what in ("rulers", "table"):
        show(table, names, labels)
    if what == "power":
        power(table, names, labels)
    if what in ("read", "rehearse"):
        source = None
        if what == "rehearse":
            import rulers
            source = rulers.calls(sys.argv[3]), rulers.buzzes(sys.argv[4]), sys.argv[5]
        out = pool_map(read_one, [(sys.argv[2], r, source) for r in rows() if r["id"] in names])
        if what == "read":
            with open(HERE / "read.csv", "w", newline="") as f:
                w = csv.DictWriter(f, list(out[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(out)
        report(out, table, names, labels)
