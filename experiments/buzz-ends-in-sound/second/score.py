"""The second test: ends that nobody has read, against two rulers planted in the same places, read by the same program.

python3 score.py rulers FIRST NEW sperm-whale-dialogues.csv BUZZES    plants both rulers into every place with all three signs and reads them, writes rulers.csv and foreign.csv (about two hours on eight cores). Of the real ends it uses the signs only
python3 score.py power                                                which places count, and what would the answer be if the truth were known? Uses rulers.csv and foreign.csv only
python3 score.py read FIRST NEW LABELS.csv public                     reads the ends, writes read.csv. Only after the plan and the labels of the eyes are public
python3 score.py again FIRST                                          the ends of the first test, read again by this program, against its rulers. Not blind"""
import csv
import sys
import zlib
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import eyes
import net
import reader
from clicks import steady
from ends import SIGNS, both, follow
from four import HERE
from learn import settle
from plants import CUT, plant, turned, voice

FINISHED = 2.5                          # as in the first test: the last gap is at least 2.5 times the pace
ENOUGH = .75                            # as in the first test: if fewer than three in four ends are finished, the answer is open
APART = 25                              # a place counts if its two rulers lie at least 25 points apart,
TRUE = 1 / 5                            # if of the planted ends that count (silent and finished) at least one in five is read exactly as planted, by its last six clicks, for both rulers,
FOREIGN = 1 / 4                         # and if the program does not take one and the same foreign sound for a click in more than a quarter of all planted ends
TURNS, NEAR = 3, 20                     # where the rulers lie at least 20 points apart after the first turn, two more turns follow with other random numbers, and all three count together
SURE = 10.                              # the answer needs odds of 10 to 1, and the eyes must not point the other way
SAME = 115                              # samples of 96 kHz, 1.2 ms: so near a found click is the planted one
KINDS, OWN, CHANGED, BUZZES = ("calls", "buzzes"), ("mean", "neighbours"), ("other", "turned", "drift"), 40
WAYS = OWN + CHANGED


def last_gap(c, middle):
    return float((c[-1] - c[-2]) / np.median(np.diff(middle)))


def sing(job):
    folder, r = job
    z = reader.ready(folder, r)
    return (r["id"], reader.day(r), voice(z[0], settle(z[0], z[1]))) if z else None


def plant_all(job):
    """Both rulers in one place, five ways of planting. mean and neighbours: every click has the voice of this whale, as in the first test.
    other, turned, drift: the last one to three clicks change to the voice of another whale or to the own voice through a random filter, up to 8 dB louder or weaker, or the voice changes step by step over the last four."""
    import rulers
    folder, r, nets, C, B, V, heap, turn = job
    s, middle, own, n, c = follow(folder, r, nets)
    day, mine, out, foreign = reader.day(r), voice(s, c[:-CUT]), defaultdict(lambda: np.zeros(6, int)), []
    voices = [v for i, d, v in V if i != r["id"] and (day not in heap or heap.get(d) == heap[day])]
    planted = 0
    for way in WAYS:
        rng = np.random.default_rng(zlib.crc32(f"{r['id']} {way} second{turn or ''}".encode()))
        call, buzz = rulers.rhythms(C, B, float(np.median(np.diff(middle))) / s.rate, s.deaf / s.rate, rng)
        for kind, L in zip(KINDS, (call, [buzz[i] for i in rng.permutation(len(buzz))[:BUZZES]])):
            for who, gaps in L:
                odd, v, levels = 1 + int(rng.integers(3)), None, None
                if way in CHANGED:
                    v, levels = turned(mine, rng) if way == "turned" else voices[rng.integers(len(voices))], np.zeros(CUT)
                    levels[-odd:] = rng.uniform(-8, 8, odd)
                z, new = plant(s, c, gaps, rng, "strange" if way in ("other", "turned") else way, v, odd, levels)
                q = reader.Reader(z, own, nets)
                g = np.array(q.follow(c[:-CUT], len(c) + 25))
                true = np.r_[c[:-CUT], new]
                silent = q.silent(list(g))
                counts = silent and last_gap(g, middle) >= FINISHED
                foreign += [(k, planted) for k in g[len(c) - CUT:] if np.abs(new - k).min() > SAME]
                planted += 1
                out[way, kind, who] += [1, steady(true), silent, counts, counts and steady(g), counts and len(g) >= 6 and np.abs(g[-6:] - true[-6:]).max() <= SAME]
    return r["id"], day, dict(out), [(int(k), n) for k, n in foreign], planted


def read_one(job):
    folder, r, nets = job
    s, middle, own, n, c = follow(folder, r, nets)
    gap = last_gap(c, middle)
    return dict(id=r["id"], day=reader.day(r), last_gap_in_paces=round(gap, 2), finished=int(gap >= FINISHED), steady=int(steady(c)))


def together(parts):
    """The turns of planting in one place, added up: the lines of rulers.csv and foreign.csv. most: how often the foreign sound is taken that is taken most often, whatever is planted."""
    tables, foreign, planted = defaultdict(lambda: np.zeros(6, int)), [], 0
    for place, day, out, sounds, n in parts:
        for k, v in out.items():
            tables[k] += v
        foreign += [(k, planted + i) for k, i in sounds]
        planted += n
    most = max((len({n for q, n in foreign if abs(q - k) <= SAME}) for k in {k for k, _ in foreign}), default=0)
    return [(place, day, *k, *map(int, v)) for k, v in tables.items()], (place, planted, most)


class Places:
    """The planted ends, for each place: its share read as steady from the calls and from the buzzes."""

    def __init__(self, tables=None, foreign=None):
        self.day, self.t = {}, {}
        for r in tables or [tuple(r.values()) for r in reader.rows(HERE / "rulers.csv")]:
            self.day[r[0]] = r[1]
            self.t[tuple(r[k] for k in (0, 2, 3, 4))] = [int(v) for v in r[5:]]
        self.who = {kind: sorted({i[3] for i in self.t if i[2] == kind}) for kind in KINDS}
        self.before = {r["id"] for r in reader.rows(HERE / "ends.csv") if r["read_before"] == "1"}
        self.foreign = {r[0]: (int(r[2]), int(r[1])) for r in foreign or [tuple(r.values()) for r in reader.rows(HERE / "foreign.csv")]}
        self.kept = {}

    def mean(self, place, kind, ways, above, below):
        """A share, with the dates of the calls or the whales counted equally, and the ways of planting too."""
        v = []
        for w in ways:
            q = [self.t[place, w, kind, k] for k in self.who[kind] if (place, w, kind, k) in self.t]
            v.append(np.mean([x[above] / x[below] for x in q if x[below]] or [np.nan]))
        return float(np.nanmean(v))

    def share(self, place, kind, ways=WAYS):
        """Share read as steady. Kept between 10 and 90%, so that no single end weighs more than 9 to 1."""
        k = place, kind, ways
        if k not in self.kept:
            self.kept[k] = float(np.clip(self.mean(place, kind, ways, 4, 3), .1, .9))
        return self.kept[k]

    def true(self, place):
        """Share of the planted ends that count whose last six clicks are read exactly as planted, for the worse of the two rulers."""
        q = {kind: np.sum([v for i, v in self.t.items() if i[0] == place and i[2] == kind], 0) for kind in KINDS}
        return min(v[5] / max(1, v[3]) for v in q.values())

    def apart(self, i):
        return 100 * (self.share(i, "calls") - self.share(i, "buzzes"))

    def passes(self, i):
        most, planted = self.foreign[i]
        return self.apart(i) >= APART and self.true(i) >= TRUE and most <= FOREIGN * planted

    def fresh(self):
        return sorted(i for i in self.day if i not in self.before and self.passes(i))

    def odds(self, yes, ways=WAYS):
        """yes: {place: steady or not}. How many times better the whole sheet fits if these whales end a buzz as in the tables than if they end it as a call."""
        out = 1.
        for i, y in yes.items():
            c, b = self.share(i, "calls", ways), self.share(i, "buzzes", ways)
            out *= b / c if y else (1 - b) / (1 - c)
        return out


def answer(odds, finished, by_eyes=None, judged=1.):
    """finished: share of the ends that are finished. by_eyes: the odds if the yes and no of the eyes are put in place of those of the program. judged: share of the finished ends for which the eyes can say yes or no."""
    if finished < ENOUGH or judged < ENOUGH:
        return "OPEN"
    if odds >= SURE and (by_eyes is None or by_eyes > 1):
        return "UNEVEN"
    if odds <= 1 / SURE and (by_eyes is None or by_eyes < 1):
        return "STEADY"
    return "OPEN"


def say(odds):
    return f"{odds:.1f} to 1 for the buzzes" if odds >= 1 else f"{1 / odds:.1f} to 1 for the calls"


def power(P, runs=20000):
    """Made-up score sheets, without the eyes. For each day one date of the calls or one Dominica whale is drawn, then for each end of that day one end planted there from that source; it may be unfinished, too.
    worse: a steady end is read as steady in this share of the cases only, in addition to the losses of the planted ends. right: every end is read without any error."""
    names, rng = P.fresh(), np.random.default_rng(3)
    old = {P.day[i] for i in P.before if i in P.day}
    new = [i for i in P.day if i not in P.before]
    print(f"{len(new)} never read places have all three signs, in {sum(P.apart(i) >= APART for i in new)} of them the rulers lie {APART} points apart or more")
    print(f"{len(names)} ends on {len({P.day[i] for i in names})} days count, {sum(P.day[i] in old for i in names)} of them on {len({P.day[i] for i in names} & old)} days with an end of the first test (*)\n")
    for i in names:
        print(f"| {i} | {P.day[i]}{' *' if P.day[i] in old else ''} | {P.share(i, 'calls'):.0%} | {P.share(i, 'buzzes'):.0%} | {P.true(i):.0%} |")
    print(f"in truth steady, counted in the same way: {np.mean([P.mean(i, 'calls', WAYS, 1, 0) for i in names]):.0%} of the calls, {np.mean([P.mean(i, 'buzzes', WAYS, 1, 0) for i in names]):.0%} of the buzzes")
    step = {i: (np.log(P.share(i, "buzzes") / P.share(i, "calls")), np.log((1 - P.share(i, "buzzes")) / (1 - P.share(i, "calls")))) for i in names}
    print("\n| In truth | Steady | Uneven | Open |")
    for text, calls, few, worse, right in (("all days like the calls", 1., 0, 1., 0), ("three quarters of the days like the calls", .75, 0, 1., 0), ("half and half", .5, 0, 1., 0), ("one quarter like the calls", .25, 0, 1., 0), ("all days like the Dominica buzzes", 0., 0, 1., 0),
                                           ("the same, but only three whales behind them", 0., 3, 1., 0), ("like the calls, one in five steady ends lost in addition", 1., 0, .8, 0), ("like the calls, every end read without error", 1., 0, 1., 1), ("like the Dominica buzzes, every end read without error", 0., 0, 1., 1)):
        words = []
        for _ in range(runs):
            pool, kind, who, odds, done = rng.choice(P.who["buzzes"], few) if few else P.who["buzzes"], {}, {}, 0., 0
            for i in names:
                d = P.day[i]
                if d not in kind:
                    kind[d] = "calls" if rng.random() < calls else "buzzes"
                    who[d] = rng.choice(pool if kind[d] == "buzzes" else P.who["calls"])
                way = WAYS[rng.integers(5)]
                x = P.t.get((i, way, kind[d], who[d]))
                while x is None or not x[3]:
                    x = P.t.get((i, way, kind[d], P.who[kind[d]][rng.integers(len(P.who[kind[d]]))]))
                if rng.random() < x[3] / x[2]:
                    done += 1
                    yes = rng.random() < (x[1] / x[0] if right else worse * x[4] / x[3])
                    odds += step[i][0] if yes else step[i][1]
            words.append(answer(np.exp(odds), done / len(names)))
        print(f"| {text} | " + " | ".join(f"{np.mean([w == k for w in words]):.0%}" for k in ("STEADY", "UNEVEN", "OPEN")) + " |", flush=True)


def report(P, out, title, seen=None):
    """seen: {place: steady or not} by the eyes, None where they cannot say."""
    yes = {r["id"]: r["steady"] for r in out if r["finished"]}
    if not yes:
        print(f"{title}: {len(out)} ends, none of them finished. {'ANSWER' if seen is not None else 'would read'}: OPEN")
        return
    odds, share = P.odds(yes), len(yes) / len(out)
    said = {i: seen[i] for i in yes if seen.get(i) is not None} if seen is not None else {}
    by_eyes, judged = (P.odds(said), len(said) / len(yes)) if seen is not None else (None, 1.)
    word = answer(odds, share, by_eyes, judged)
    print(f"{title}: {len(out)} ends on {len({r['day'] for r in out})} days, {len(yes)} finished, {sum(yes.values())} of these steady. Expected if they end like the calls {sum(P.share(i, 'calls') for i in yes):.1f}, like the Dominica buzzes {sum(P.share(i, 'buzzes') for i in yes):.1f}")
    print(f"   odds {say(odds)}; by the plantings with the own voice {say(P.odds(yes, OWN))}, with a changed voice {say(P.odds(yes, CHANGED))}" + (f"; with the yes and no of the eyes {say(by_eyes)}, who can judge {len(said)} ends and call {sum(said.values())} of them steady" if seen is not None else ""))
    turn = [i for i in yes if answer(P.odds(yes | {i: 1 - yes[i]}), share, by_eyes, judged) != word]
    print(f"   {'ANSWER' if seen is not None else 'would read'}: {word}. Single ends that would change it if they had been read the other way: {', '.join(turn) or 'none'}")


def days_equal(P, out, draws=10000):
    """The measure of the first plan: days count equally, and so do the dates of the calls and the whales. Intervals of 95%: days, dates and whales drawn with repeats, the same days for the real ends and the rulers."""
    rng, out = np.random.default_rng(5), [r for r in out if r["finished"]]
    days = sorted({r["day"] for r in out})
    mean = lambda f: np.array([np.nanmean([f(r) for r in out if r["day"] == d], 0) for d in days])
    pick = lambda n: rng.multinomial(n, np.ones(n) / n, draws) / n
    real, D = mean(lambda r: [r["steady"]])[:, 0], pick(len(days))
    print(f"   steady with days counted equally {real.mean():.0%} ({' to '.join(f'{v:.0%}' for v in np.quantile(D @ real, [.025, .975]))})")
    for text, ways in (("own voice", OWN), ("changed voice", CHANGED)):
        for kind in KINDS:
            def shares(r):
                q = [[P.t.get((r["id"], w, kind, k), [0] * 6) for w in ways] for k in P.who[kind]]
                return [np.mean([x[4] / x[3] for x in v if x[3]] or [np.nan]) for v in q]
            m = mean(shares)
            m = np.where(np.isnan(m), np.nanmean(m), m)
            less = np.quantile(D @ real - ((D @ m) * pick(m.shape[1])).sum(1), [.025, .975])
            print(f"   {kind} planted with {text} {m.mean():.0%}, real minus planted {100 * less[0]:+.0f} to {100 * less[1]:+.0f} points")


def write(name, out):
    with open(HERE / name, "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    what, N = sys.argv[1], net.Networks()
    if what == "rulers":
        import rulers
        series = both(sys.argv[2], sys.argv[3])
        good = {r["id"] for r in reader.rows(HERE / "ends.csv") if all(r[k] == "1" for k in SIGNS)}
        C, B = rulers.calls(sys.argv[4]), rulers.buzzes(sys.argv[5])
        with Pool(8) as p:
            V = [v for v in p.map(sing, [(f, r) for f, r, _ in series[:143:4]], chunksize=1) if v]
            jobs = {r["id"]: (f, r, N.of(reader.day(r)), C, B, V, N.heap) for f, r, _ in series if r["id"] in good}
            parts = {i: [x] for i, x in zip(jobs, p.map(plant_all, [(*j, 0) for j in jobs.values()], chunksize=1))}
            out = [together(x) for x in parts.values()]
            first = Places([x for y, _ in out for x in y], [z for _, z in out])
            again = [(i, turn) for i in jobs if first.apart(i) >= NEAR for turn in range(1, TURNS)]
            for (i, _), x in zip(again, p.map(plant_all, [(*jobs[i], turn) for i, turn in again], chunksize=1)):
                parts[i].append(x)
        out = [together(x) for x in parts.values()]
        for name, head, lines in (("rulers.csv", "id day way kind source planted truly_steady silent counted steady read_as_planted", [x for y, _ in out for x in y]), ("foreign.csv", "id planted most_often", [z for _, z in out])):
            with open(HERE / name, "w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(head.split())
                w.writerows(lines)
        print(f"{len(out)} places, {len(again) // (TURNS - 1)} of them planted {TURNS} times, {sum(z[1] for _, z in out)} planted ends")
    P = Places()
    if what in ("rulers", "power"):
        power(P)
    if what == "read":
        if sys.argv[5:] != ["public"]:
            sys.exit("This reads ends that nobody has read. Only after the plan and the labels of the eyes are public: add the word public at the end")
        names, jobs = P.fresh(), {r["id"]: (f, r, N.of(reader.day(r))) for f, r, _ in both(sys.argv[2], sys.argv[3])}
        seen = eyes.verdicts(sys.argv[4])
        assert set(names) <= set(seen), "the eyes have not seen all ends"
        with Pool(8) as p:
            out = p.map(read_one, [jobs[i] for i in names], chunksize=1)
        write("read.csv", [r | dict(steady_by_eyes={1: 1, 0: 0, None: ""}[seen[r["id"]]]) for r in out])
        report(P, out, "All ends", seen)
        old = {P.day[i] for i in P.before if i in P.day}
        print("\nReported only")
        report(P, [r for r in out if r["day"] not in old], "Ends on days without an end of the first test")
        report(P, [r for r in out if r["day"] in old], "Ends on days with one")
        report(P, [r for r in out if P.true(r["id"]) >= .5], "Places where at least half of the planted ends are read exactly as planted")
    if what == "again":
        with Pool(8) as p:
            out = p.map(read_one, [(sys.argv[2], r, N.of(reader.day(r))) for r in reader.rows(HERE.parent / "series.csv") if r["id"] in P.before and r["id"] in P.day], chunksize=1)
        write("again.csv", out)
        report(P, out, "The ends of the first test with all three signs, read again")
        days_equal(P, out)
        report(P, [r for r in out if P.passes(r["id"])], "Those of them in places that keep the three rules")
