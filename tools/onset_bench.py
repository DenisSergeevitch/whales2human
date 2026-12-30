"""How often does an onset comparison of hunting records say "found" when nothing is there?

    python3 -I tools/onset_bench.py                 the table, 2,000 studies a world (about four minutes on eight cores)
    python3 -I tools/onset_bench.py --quick         a tenth of the studies
    python3 -I tools/onset_bench.py --published     only the counts of the pages on the tables as they are
    python3 -I tools/onset_bench.py --jobs 4        processes to use (default: all cores)

Standard library only, Python 3.9 or later. Reads the tables of T-2038 in experiments/slow-listeners, unchanged,
and stops on any other file. The rules are in experiments/onset-bench/plan.md. Nothing is written but the output.

Your own comparison:

    import sys; sys.path.insert(0, "tools")
    from onset_bench import false_alarm, beginnings

    def my_test(study, rng):            # study.units: recordings with .week, .seconds, .listeners, .bouts
        ...
        return p                        # one number

    print(false_alarm(my_test, records="test", world="redrawn", studies=200))

A world where the caller shares a state with the listeners and nobody responds (T-4582, experiments/onset-shared-state):

    false_alarm(my_test, state="day")               bouts moved between recordings of one day; also "noise", "company", "hour"
    false_alarm(my_test, state=("minute", 1.0))     onsets put after a busy minute of the listeners; also "quarter", "around"

A response put into such a world (T-5027, experiments/onset-planted-state):

    false_alarm(my_test, state=("minute", 0.511), how="silence", share=0.05)
"""
import argparse
import bisect
import csv
import hashlib
import math
import operator
import os
import random
import re
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

TABLES = Path(__file__).resolve().parent.parent / "experiments" / "slow-listeners"
SHA = {
    "2022-bouts.csv": "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
    "2022-listeners.csv": "01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4",
    "2022-recordings.csv": "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    "2023-bouts.csv": "173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b",
    "2023-listeners.csv": "43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919",
    "2023-recordings.csv": "fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d",
    "2024-bouts.csv": "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
    "2024-listeners.csv": "9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40",
    "2024-recordings.csv": "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
}
RECORDS = {"test": ("2022", "2024"), "development": ("2023",)}
WORLDS = ("fixed", "redrawn")
BIN = 5            # s in a step
EDGE = 60          # s from both ends of the recording, T-2038
QUIET = 90         # s between the beginnings of two bouts that count apart, T-2038
MINUTE = 12        # steps
LAG = 2.7          # s after the second slow click, T-3274
SEEN = -0.094      # "a drop is seen" of T-3274: at or below this, and the range below 0
FIRST = 37         # the earliest onset step of T-2748, and the steps before it without another bout
ENOUGH = 30        # clicks before the onset step, line G of T-2748
APART = 30         # degrees between two listeners that exchange roles
REPS = 1000        # draws of whole weeks
SETS = 200         # sets of other moments
PLANT = {"silence": 0.10, "exchange": 0.30}
SPAN = 13          # steps of a planted response, from the step of the first slow click
KEYS = ("A", "B", "C", "D", "E", "E2", "FA", "FE")
PARTS = ("noise", "company", "hour", "day")            # states of the whole recording, T-4582
WINDOWS = {"minute": (MINUTE, 0), "quarter": (3, 0), "around": (MINUTE, MINUTE)}     # steps before the onset step, steps from it on
LATER = ("B+", "D+", "FA+", "FE+", "FE2", "FE2+")      # added after the first run, see tools/onset-bench.md


# ------------------------------------------------------------------ the tables
class Recording:
    """One recording with a bout: its listeners and its own bouts"""

    def __init__(self, name, season, seconds, noise=None):
        self.name, self.season, self.seconds, self.noise = name, season, seconds, noise
        self.week = week(name)
        self.bouts, self.bearings, self.steps = [], [], []
        self.table = None

    @property
    def listeners(self):
        return list(zip(self.bearings, self.steps))


def week(name):
    d, t = re.search(r"(\d{8})T(\d{6})", name).groups()
    m = datetime(int(d[:4]), int(d[4:6]), int(d[6:]), int(t[:2]), int(t[2:4]), tzinfo=timezone.utc).timestamp() // 60
    return int(m // 10080)


def rows(name, folder=TABLES):
    data = (Path(folder) / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[name]:
        sys.exit(f"{name} is not the file of the plan. Nothing was run.")
    return csv.DictReader(data.decode().splitlines())


def read(records="test", folder=TABLES):
    """The recordings with a bout of one set of records, by name"""
    out = {}
    for season in RECORDS[records]:
        seconds, noise = {}, {}
        for r in rows(f"{season}-recordings.csv", folder):
            seconds[r["recording"]], noise[r["recording"]] = int(r["seconds"]), float(r["noise"])
        for r in rows(f"{season}-bouts.csv", folder):
            rec = out.setdefault(r["recording"], Recording(r["recording"], season, seconds[r["recording"]], noise[r["recording"]]))
            rec.bouts.append((float(r["begin"]), float(r["end"]), float(r["gap"])))
        for r in rows(f"{season}-listeners.csv", folder):
            if r["who"] == "listener":
                out[r["recording"]].bearings.append(float(r["bearing"]))
                out[r["recording"]].steps.append([int(c, 36) for c in r["clicks_in_5s"]])
    return out


# ------------------------------------------------------------------ beginnings
def beginnings(bouts, seconds):
    """The bouts that count as a beginning in T-2038, as (begin, end, gap), in the order of begin"""
    out, last = [], None
    for b in sorted(bouts):
        if (last is None or b[0] - last > QUIET) and EDGE <= b[0] <= seconds - EDGE:
            out.append(b)
        last = b[0]
    return out


def late_beginnings(bouts, seconds):
    """The onset steps of the beginnings that T-2748 scores: three whole minutes before, one after, no other bout in the three"""
    out, last, ordered = [], None, sorted(bouts)
    for at, b in enumerate(ordered):
        h = int(round(b[0] * 100))
        if (last is None or h - last > QUIET * 100) and EDGE * 100 <= h <= seconds * 100 - EDGE * 100:
            i = h // (BIN * 100)
            others = {k for j, o in enumerate(ordered) if j != at
                      for k in range(int(round(o[0] * 100)) // (BIN * 100), int(round(o[1] * 100)) // (BIN * 100) + 1)}
            if i >= FIRST and (i + MINUTE + 1) * BIN <= seconds and not any(k in others for k in range(i - FIRST, i)):
                out.append(i)
        last = h
    return out


class Marks:
    """What the bouts of one recording mean in a recording of a given length: computed once, looked up when they are moved"""

    def __init__(self, bouts, seconds):
        b = beginnings(bouts, seconds)
        self.begin = [x[0] for x in b]
        self.at = [round(x[0] / BIN) for x in b]                              # step of A, B and D: Python rounds halves to even
        self.floor = [math.floor(x[0] / BIN) for x in b]                      # step of C and of the plants
        self.after = [math.ceil((x[0] + x[2] + LAG) / BIN) for x in b]        # first step of the after window of C
        self.gap = [x[2] for x in b]
        self.late = late_beginnings(bouts, seconds)                           # steps of E


# ------------------------------------------------------------------ one recording, every step at once
class Table:
    """Sums over the listeners of a recording for an onset at every step, so that a moved bout only has to look up"""

    def __init__(self, steps, seconds):
        n = len(steps[0]) if steps else 0
        self.cases = len(steps)
        self.change = [0] * (n + 1)      # A: active steps after minus before, summed over listeners
        self.gated = [0] * (n + 1)       # D: listeners active in two of the three steps before
        self.go_on = [0] * (n + 1)       # D: of those, active in one of the next three
        self.ways = [0] * (n + 1)        # E: |a - b| - |b - e|
        self.ways2 = [0] * (n + 1)       # E2: the same for listeners with enough clicks before
        self.enough = [0] * (n + 1)      # E2: their number
        self.four = [0] * max(n - 3, 0)  # C: clicks in steps k to k + 3, summed over listeners
        self.seconds = seconds
        self.pool = [0] * (n + 1)        # T-4582: active steps before step k, summed over listeners
        self.tilts, self.alike = {}, None
        for s in steps:
            on, clicks = [0], [0]
            for c in s:
                on.append(on[-1] + (c >= 2))
                clicks.append(clicks[-1] + c)
            for k in range(n + 1):
                self.pool[k] += on[k]
            for i in range(MINUTE, n - MINUTE + 1):
                self.change[i] += on[i + MINUTE] - 2 * on[i] + on[i - MINUTE]
            for i in range(3, n - 2):
                if on[i] - on[i - 3] >= 2:
                    self.gated[i] += 1
                    self.go_on[i] += on[i + 3] > on[i]
            for i in range(2 * MINUTE + 1, n - MINUTE):
                e, b, a = on[i - MINUTE - 1] - on[i - 2 * MINUTE - 1], on[i] - on[i - MINUTE], on[i + MINUTE + 1] - on[i + 1]
                v = abs(a - b) - abs(b - e)
                self.ways[i] += v
                if clicks[i] >= ENOUGH:
                    self.ways2[i] += v
                    self.enough[i] += 1
            for k in range(n - 3):
                self.four[k] += clicks[k + 4] - clicks[k]
        self.before = self.mean_before(seconds) if steps else 0.0
        self.memo = {}

    def onsets(self):
        """The onset step of every whole second from EDGE to seconds - EDGE, as A, B and D take it"""
        return [round(u / BIN) for u in range(EDGE, self.seconds - EDGE + 1)]

    def busy(self, i, before=MINUTE, after=0):
        """Active steps among steps i - before to i + after - 1, summed over listeners"""
        return self.pool[i + after] - self.pool[i - before]

    def state(self, window, i):
        """T-4582: the share of active steps in a window at step i, over all listeners"""
        before, after = WINDOWS[window]
        return self.busy(i, before, after) / ((before + after) * self.cases)

    def tilt(self, window, beta):
        """T-4582: running sums of exp(beta x state) over the whole seconds from EDGE on"""
        if (window, beta) not in self.tilts:
            total, out = 0.0, []
            for i in self.onsets():
                total += math.exp(beta * self.state(window, i))
                out.append(total)
            self.tilts[window, beta] = out
        return self.tilts[window, beta]

    def equally_busy(self):
        """T-4582, G: for every sum of active steps in the minute before, the onset steps of the seconds that have it"""
        if self.alike is None:
            self.alike = {}
            for i in self.onsets():
                self.alike.setdefault(self.busy(i), []).append(i)
        return self.alike

    def mean_before(self, seconds):
        """C: the clicks of the four steps before, averaged over every start time from EDGE to seconds - EDGE"""
        total = 0.0
        for j in range(EDGE // BIN, (seconds - EDGE) // BIN + 1):
            part = min(BIN * j + BIN, seconds - EDGE) - max(BIN * j, EDGE)
            if part > 0:
                total += part * self.four[j - 4]
        return total / (seconds - 2 * EDGE)

    def mean_after(self, seconds, gap):
        """C: the clicks of the four steps after, averaged the same way. Start times in (5k - 5 - c, 5k - c] lead to step k."""
        if gap not in self.memo:
            c, total = gap + LAG, 0.0
            for k in range(math.ceil((EDGE + c) / BIN), math.ceil((seconds - EDGE + c) / BIN) + 1):
                part = min(BIN * k - c, seconds - EDGE) - max(BIN * k - BIN - c, EDGE)
                if part > 0:
                    total += part * self.four[k]
            self.memo[gap] = total / (seconds - 2 * EDGE)
        return self.memo[gap]


# ------------------------------------------------------------------ records where nothing is there
class Unit:
    """One recording of a study: its week in the study, its listeners and the bouts it was given"""

    def __init__(self, rec, week_id, source, turn=1):
        self.rec, self.week, self.source, self.turn = rec, week_id, source, turn
        self.seconds, self.bearings, self.steps = rec.seconds, rec.bearings, rec.steps
        self.table = rec.table
        self.bouts = source.bouts if source is not None else []
        self.marks = marks(source, rec.seconds)

    @property
    def listeners(self):
        return list(zip(self.bearings, self.steps))


class Study:
    def __init__(self, records, units, weeks):
        self.records, self.units, self.weeks = records, units, weeks


MARKS, NONE = {}, Marks([], 0)


def marks(source, seconds):
    if source is None:
        return NONE
    key = (source.name, seconds)
    if key not in MARKS:
        MARKS[key] = Marks(source.bouts, seconds)
    return MARKS[key]


def groups(recs, part=None):
    """Recordings with a bout by table and length, short before long, each sorted by name.
    part (T-4582): every group is split again by a state of the whole recording, and a ring is made inside each part."""
    out = {}
    for name in sorted(recs):
        out.setdefault((recs[name].season, recs[name].seconds >= 400), []).append(name)
    if part is None:
        return [out[k] for k in sorted(out)]
    if part not in PARTS:
        raise ValueError(part)
    split = {}
    for key, names in out.items():
        by_noise = {name: 3 * k // len(names) for k, name in enumerate(sorted(names, key=lambda x: (recs[x].noise, x)))}
        for name in names:
            stamp = re.search(r"(\d{8})T(\d{2})", name)
            which = {"noise": by_noise[name], "company": min(len(recs[name].steps), 3),
                     "hour": int(stamp.group(2)) // 6, "day": stamp.group(1)}[part]
            split.setdefault(key + (which,), []).append(name)
    return [split[k] for k in sorted(split)]


class Rings:
    """Every group of recordings in a shuffled ring. A recording gets the bouts of the next one, so nobody keeps its own.
    In a week drawn for the m-th time it gets those of the recording m places on, so no two copies of a week carry the same bouts
    while m is below the size of the ring. The rings of a part (T-4582) can be that small: there the same bouts come back after a
    full turn, and a recording gets none when m is a multiple of the size."""

    def __init__(self, recs, rng, part=None):
        self.recs, self.place = recs, {}
        for names in groups(recs, part):
            ring = names[:]
            rng.shuffle(ring)
            for j, name in enumerate(ring):
                self.place[name] = (ring, j)

    def get(self, name, turn=1):
        ring, j = self.place[name]
        return self.recs[ring[(j + turn) % len(ring)]] if turn % len(ring) else None


def move(recs, rng):
    return Rings(recs, rng)


def prepared(recs):
    for r in recs.values():
        if r.table is None and r.steps:
            r.table = Table(r.steps, r.seconds)
    return recs


def make_study(recs, rng, world="redrawn", own=False, state=None):
    """One study without an effect. own: every recording keeps its bouts, the tables as they are.
    state (T-4582): one of PARTS, or (window, strength) with a window of WINDOWS."""
    if state is not None and not (state in PARTS or (len(state) == 2 and state[0] in WINDOWS)):
        raise ValueError(state)
    rings = None if own else Rings(recs, rng, state if state in PARTS else None)
    heard = sorted(n for n in recs if recs[n].steps)
    weeks = sorted({recs[n].week for n in heard})
    if world == "redrawn":
        pick = [weeks[rng.randrange(len(weeks))] for _ in weeks]
    elif world == "fixed":
        pick = weeks
    else:
        raise ValueError(world)
    by_week = {}
    for n in heard:
        by_week.setdefault(recs[n].week, []).append(n)
    units, drawn = [], {}
    for k, w in enumerate(pick):
        drawn[w] = drawn.get(w, 0) + 1
        units += [Unit(recs[n], k, recs[n] if own else rings.get(n, drawn[w]), drawn[w]) for n in by_week[w]]
    study = Study(recs, units, len(pick))
    return study if state is None or state in PARTS else put(study, rng, *state)


def put(study, rng, window, strength):
    """T-4582: every beginning gets a new time in its recording, with a chance proportional to exp(strength x state).
    The other bouts of the recording are left out. No click is changed."""
    for u in study.units:
        sums, new = u.table.tilt(window, strength), []
        for begin, end, gap in beginnings(u.bouts, u.seconds):
            at = EDGE + min(bisect.bisect_right(sums, rng.random() * sums[-1]), len(sums) - 1)
            new.append((float(at), at + end - begin, gap))
        u.bouts, u.marks = new, Marks(new, u.seconds)
    return study


def away(a, b):
    return abs((a - b + 180) % 360 - 180)


def plant(study, how, rng, share=None, start="floor"):
    """Put a response into the listeners' records, in the order of the units, their beginnings and their listeners.
    start: "floor" is the step that holds the first slow click, as the plan says; "rounded" is the step that A, B and D
    read as the onset. Added after a review on 28 December 2026 and used only by experiments/onset-bench/extra.py."""
    share = PLANT[how] if share is None else share
    if start not in ("floor", "rounded"):
        raise ValueError(start)
    for u in study.units:
        steps, n = None, len(u.steps[0])
        pairs = [(a, b) for a in range(len(u.bearings)) for b in range(a + 1, len(u.bearings))
                 if away(u.bearings[a], u.bearings[b]) >= APART]
        for f in (u.marks.floor if start == "floor" else u.marks.at):
            span = range(f, min(f + SPAN, n))
            if how == "silence":
                for k in range(len(u.steps)):
                    if rng.random() < share:
                        steps = steps or [s[:] for s in u.steps]
                        for j in span:
                            steps[k][j] = 0
            elif how == "exchange":
                if pairs:
                    r, (a, b) = rng.random(), pairs[rng.randrange(len(pairs))]
                    if r < share:
                        steps = steps or [s[:] for s in u.steps]
                        for j in span:
                            steps[a][j], steps[b][j] = steps[b][j], steps[a][j]
            else:
                raise ValueError(how)
        if steps is not None:
            u.steps, u.table = steps, Table(steps, u.seconds)
    return study


# ------------------------------------------------------------------ two ways to p
DRAWS = {}


def draws(n):
    """For n weeks: REPS draws of n weeks with replacement, each as the number of times every week was drawn"""
    if n not in DRAWS:
        rng, out = random.Random(0), []
        for _ in range(REPS):
            count = [0] * n
            for _ in range(n):
                count[rng.randrange(n)] += 1
            out.append(count)
        DRAWS[n] = out
    return DRAWS[n]


def dot(count, values):
    return sum(map(operator.mul, count, values))


def by_weeks(study, rows):
    """rows: (week, sums...). The sums of every week that has a row, as one list for each sum"""
    tot = {}
    for w, *v in rows:
        t = tot.setdefault(w, [0] * len(v))
        for k, x in enumerate(v):
            t[k] += x
    return [list(col) for col in zip(*(tot[w] for w in sorted(tot)))]


def sided(below, above, n):
    return min(1.0, 2 * min(below, above) / n)


def range_p(num):
    """Range of weeks for a ratio of sums with a positive lower part: p, and the draws at or above 0"""
    below = above = 0
    for count in draws(len(num)):
        s = dot(count, num)
        below += s <= 0
        above += s >= 0
    return sided(below, above, REPS), above


def band(score, sets):
    """score and sets are (upper, lower) pairs of whole numbers. The sets at or below the score and those at or above it;
    a set without cases counts on both sides."""
    a, b = score
    below = sum(1 for c, d in sets if d == 0 or c * b <= a * d)
    above = sum(1 for c, d in sets if d == 0 or c * b >= a * d)
    return below, above


def band_p(score, sets):
    """Band of sets, as the plan counts: p = 2 x the sets on the nearer side / the sets. A fair comparison with 200 sets
    then gives p <= .05 in 12 of 201 studies, 6.0%, because the score itself is one more place."""
    return sided(*band(score, sets), len(sets))


def band_one(score, sets):
    """The same with the score counted as one more set: 10 of 201 studies, 5.0%. Added after the first run."""
    return min(1.0, 2 * (min(band(score, sets)) + 1) / (len(sets) + 1))


# ------------------------------------------------------------------ the comparisons
def scores(study):
    """The sums of every comparison at the beginnings of the study, by week"""
    change, ratio, gate, ways, ways2 = [], [], [], [], []
    for u in study.units:
        t, m = u.table, u.marks
        for i, f, a, gap in zip(m.at, m.floor, m.after, m.gap):
            change.append((u.week, t.change[i], t.cases))
            ratio.append((u.week, t.four[a], t.four[f - 4], t.mean_after(u.seconds, gap), t.before))
            gate.append((u.week, t.go_on[i], t.gated[i]))
        for i in m.late:
            ways.append((u.week, t.ways[i], t.cases))
            ways2.append((u.week, t.ways2[i], t.enough[i]))
    return change, ratio, gate, ways, ways2


def moments(study, rng):
    """One set of random moments: A's sum and D's two sums, with every beginning at a time drawn evenly"""
    change = go_on = gated = 0
    for u in study.units:
        t = u.table
        for _ in u.marks.at:
            i = round(rng.uniform(EDGE, u.seconds - EDGE) / BIN)
            change += t.change[i]
            go_on += t.go_on[i]
            gated += t.gated[i]
    return change, go_on, gated


def moved_again(study, rng):
    """One set with the bouts of all records moved anew and the weeks of the study kept: sums and cases of A and of E"""
    rings = move(study.records, rng)
    a = an = e = en = e2 = e2n = 0
    for u in study.units:
        t, m = u.table, marks(rings.get(u.rec.name, u.turn), u.seconds)
        for i in m.at:
            a += t.change[i]
            an += t.cases
        for i in m.late:
            e += t.ways[i]
            en += t.cases
            e2 += t.ways2[i]
            e2n += t.enough[i]
    return a, an, e, en, e2, e2n


def equally_busy(study, rng):
    """T-4582, G: one set with every beginning at a moment that the listeners of its recording left equally busy: A's sum"""
    change = 0
    for u in study.units:
        t, alike = u.table, u.table.equally_busy()
        for i in u.marks.at:
            steps = alike[t.busy(i)]
            change += t.change[steps[rng.randrange(len(steps))]]
    return change


def compare(study, rng, fair=True, matched=False):
    """Every comparison of the plan on one study: p values, scores, the two rules of the pages, and counts.
    matched (T-4582): G as well, drawn after everything else, so that no other number changes."""
    change, ratio, gate, ways, ways2 = scores(study)
    out = {}
    # A: after minus before against zero
    num, den = by_weeks(study, change)
    out["A"], _ = range_p(num)
    out["score A"] = sum(num) / sum(den) / MINUTE
    out["cases A"], out["weeks A"], out["beginnings A"] = sum(den), len(num), len(change)
    # C: clicks after over before, against every other start time
    a, b, ca, cb = by_weeks(study, ratio)
    below = above = 0
    for count in draws(len(a)):
        left, right = dot(count, a) * dot(count, cb), dot(count, b) * dot(count, ca)
        below += left <= right
        above += left >= right
    out["C"] = sided(below, above, REPS)
    out["score C"] = sum(a) / sum(b) / (sum(ca) / sum(cb)) - 1
    out["rule C"] = above <= REPS // 40 and out["score C"] <= SEEN
    # E and E2: the same listener a minute earlier
    for key, rows_ in (("E", ways), ("E2", ways2)):
        num, den = by_weeks(study, [r for r in rows_ if r[2]])
        out[key], _ = range_p(num)
        out["score " + key] = sum(num) / sum(den) / MINUTE
        out["cases " + key], out["weeks " + key], out["beginnings " + key] = sum(den), len(num), sum(1 for r in rows_ if r[2])
    # B and D: random moments of the same recordings
    sets = [moments(study, rng) for _ in range(SETS)]
    seen, cases = sum(r[1] for r in change), sum(r[2] for r in change)
    out["B"] = band_p((seen, cases), [(s[0], cases) for s in sets])
    out["B+"] = band_one((seen, cases), [(s[0], cases) for s in sets])
    out["rule B"] = out["A"] <= 0.05 and out["B"] <= 0.05
    go_on, gated = sum(r[1] for r in gate), sum(r[2] for r in gate)
    out["D"] = band_p((go_on, gated), [(s[1], s[2]) for s in sets])
    out["D+"] = band_one((go_on, gated), [(s[1], s[2]) for s in sets])
    out["score D"], out["cases D"] = go_on / gated if gated else float("nan"), gated
    # F: the scores of A and E against bouts moved anew
    if fair:
        sets = [moved_again(study, rng) for _ in range(SETS)]
        e, e2 = (sum(r[1] for r in ways), sum(r[2] for r in ways)), (sum(r[1] for r in ways2), sum(r[2] for r in ways2))
        out["FA"] = band_p((seen, cases), [(s[0], s[1]) for s in sets])
        out["FE"] = band_p(e, [(s[2], s[3]) for s in sets])
        out["FA+"] = band_one((seen, cases), [(s[0], s[1]) for s in sets])
        out["FE+"] = band_one(e, [(s[2], s[3]) for s in sets])
        out["FE2"] = band_p(e2, [(s[4], s[5]) for s in sets])
        out["FE2+"] = band_one(e2, [(s[4], s[5]) for s in sets])
    if matched:
        sets = [(equally_busy(study, rng), cases) for _ in range(SETS)]
        out["G"], out["G+"] = band_p((seen, cases), sets), band_one((seen, cases), sets)
    return out


# ------------------------------------------------------------------ the bench
def limits(k, n):
    """Wilson 95% limits of a share"""
    p, z = k / n, 1.96
    mid, half = p + z * z / 2 / n, z * math.sqrt(p * (1 - p) / n + (z / 2 / n) ** 2)
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def honest(none, planted):
    """Share of planted studies found at the cut-off that gives at most 5% of the studies without an effect; None if no cut-off does"""
    cuts = [c for c in sorted(set(none)) if sum(p <= c + 1e-12 for p in none) / len(none) <= 0.05]
    return sum(p <= cuts[-1] + 1e-12 for p in planted) / len(planted) if cuts else None


CACHE = {}


def records_of(records):
    if records not in CACHE:
        CACHE[records] = prepared(read(records))
    return CACHE[records]


def one(job):
    records, world, how, seed = job
    rng = random.Random(seed)
    study = make_study(records_of(records), rng, world)
    if how:
        plant(study, how, rng)
    return compare(study, rng)


def run(records, world, how, seeds, pool=None):
    jobs = [(records, world, how, s) for s in seeds]
    return pool.map(one, jobs, chunksize=10) if pool else list(map(one, jobs))


def false_alarm(test, records="test", world="redrawn", studies=200, seed=0, how=None, state=None, share=None):
    """{level: (share of studies found, low, high)} for your own test(study, rng) -> p. how: "silence" or "exchange" plants a response.
    state: a world where caller and listeners share a state, see make_study. With both, the onsets get their place from the
    records as they were and the response is put in afterwards (T-5027). share: another chance of a response than PLANT has,
    refused without how, because nothing would be planted and the rate of false alarms would come back as a sight."""
    if share is not None and not how:
        raise ValueError("share needs how: without a response there is nothing to plant")
    recs, p = records_of(records), []
    for s in range(seed, seed + studies):
        rng = random.Random(s)
        study = make_study(recs, rng, world, state=state)
        if how:
            plant(study, how, rng, share)
        p.append(test(study, rng))
    return {a: (sum(x <= a + 1e-12 for x in p) / len(p), *limits(sum(x <= a + 1e-12 for x in p), len(p))) for a in (0.05, 0.10)}


def published():
    """Whether the cases and scores of the pages come out on the tables as they are, for both sets, and the lines to print.
    The 2023 line prints its published counts only if they do not come out. D is not compared there: no page prints it for 2023 alone."""
    ok, lines = True, []
    for records in RECORDS:
        recs = records_of(records)
        study = make_study(recs, random.Random(0), "fixed", own=True)
        r = compare(study, random.Random(0), fair=False)
        all_beginnings = sum(len(marks(x, x.seconds).at) for x in recs.values())
        lines.append(f"  {records}: A {r['cases A']} cases at {all_beginnings} beginnings in {r['weeks A']} weeks, score {r['score A']:+.4f}. "
                     f"C E {r['score C']:+.4f}. D {r['cases D']} listeners, {r['score D']:.4f}. "
                     f"E {r['cases E']} cases at {r['beginnings E']} beginnings in {r['weeks E']} weeks, score {r['score E']:+.4f}. "
                     f"E2 {r['cases E2']} cases, {r['score E2']:+.4f}")
        if records == "test":
            got = (r["cases A"], all_beginnings, r["weeks A"], round(r["score A"], 3), round(r["score C"], 3),
                   r["cases D"], round(r["score D"], 3), r["cases E"], r["beginnings E"], r["weeks E"], round(r["score E"], 4), r["cases E2"], round(r["score E2"], 4))
            want = (1047, 512, 54, -0.010, -0.103, 275, 0.713, 611, 246, 47, -0.0124, 514, -0.0292)
            same = got == want
            lines.append(f"  published for the test set: {want}\n  here:                       {got}  {'the same' if same else 'NOT THE SAME'}")
        else:                       # A: slow-listeners/development.txt and power.txt. C: T-3274, -0.2%. E and E2: slow-two-ways/development.txt
            got = (r["cases A"], all_beginnings, r["weeks A"], round(r["score A"], 4), round(r["score C"], 3), r["cases E"], r["beginnings E"],
                   r["weeks E"], round(r["score E"], 4), r["cases E2"], r["beginnings E2"], r["weeks E2"], round(r["score E2"], 4))
            want = (559, 229, 25, -0.0113, -0.002, 311, 117, 21, 0.0038, 257, 113, 21, -0.0058)
            same = got == want
            if not same:
                lines.append(f"  published for the development set: {want}\n  here:                              {got}  NOT THE SAME")
        ok = ok and same
    return ok, lines


NAMES = {
    "A": "A  after minus before, against zero",
    "B": "B  against random moments",
    "C": "C  clicks after over before, other start times",
    "D": "D  gate on the steps before, random moments",
    "E": "E  the same listener a minute earlier",
    "E2": "E2 the same, 30 clicks before the onset",
    "FA": "F  score of A against moved bouts",
    "FE": "F  score of E against moved bouts",
    "rule B": "   rule of T-2038, 'a reaction' (A and B)",
    "rule C": "   rule of T-3274, 'a drop is seen'",
    "B+": "B  with the score as one more set",
    "D+": "D  with the score as one more set",
    "FA+": "F  score of A, the score as one more set",
    "FE+": "F  score of E, the score as one more set",
    "FE2": "F  score of E2 against moved bouts",
    "FE2+": "F  score of E2, the score as one more set",
}


def cell(k, n):
    low, high = limits(k, n)
    return f"{100 * k / n:5.1f} ({100 * low:4.1f}-{100 * high:4.1f})"


def table(res, title):
    n = len(res)
    print(f"\n{title}, {n} studies\n{'per cent (95% limits)':49s}|{'p <= .05':>18s} |{'p <= .10':>18s} | mean score")
    for key in KEYS:
        p = [r[key] for r in res]
        mean = sum(r["score " + key] for r in res) / n if "score " + key in res[0] else None
        print(f"{NAMES[key]:49s}|{cell(sum(x <= 0.05 for x in p), n):>18s} |{cell(sum(x <= 0.10 for x in p), n):>18s} |"
              + (f" {mean:+.4f}" if mean is not None else ""), flush=True)
        if "rule " + key in res[0]:
            print(f"{NAMES['rule ' + key]:49s}|{cell(sum(r['rule ' + key] for r in res), n):>18s} |{'':>18s} |")
    print("Added after the first run. Studies at p <= .05: " + ", ".join(f"{k} {sum(r[k] <= 0.05 for r in res)}" for k in KEYS)
          + f", rule of T-2038 {sum(r['rule B'] for r in res)}, rule of T-3274 {sum(r['rule C'] for r in res)}")
    for key in LATER:
        p = [r[key] for r in res]
        print(f"{NAMES[key]:49s}|{cell(sum(x <= 0.05 for x in p), n):>18s} |{cell(sum(x <= 0.10 for x in p), n):>18s} |", flush=True)


def options(argv):
    a = argparse.ArgumentParser(description="How often an onset comparison says 'found' when nothing is there.", allow_abbrev=False)
    a.add_argument("--quick", action="store_true", help="a tenth of the studies")
    a.add_argument("--published", action="store_true", help="only the counts of the pages on the tables as they are")
    a.add_argument("--jobs", type=int, default=os.cpu_count(), help="processes to use (default: all cores)")
    got = a.parse_args(argv)
    if got.jobs < 1:
        a.error("--jobs must be 1 or more")
    return got


def main(argv):
    asked = options(argv)
    ok, lines = published()
    print("The tables as they are\n" + "\n".join(lines))
    if not ok:
        sys.exit("The counts of the pages do not come out. No table.")
    print("Added after the first run. Weeks with a listener, which are redrawn: "
          + ", ".join(f"{r} set {len({x.week for x in records_of(r).values() if x.steps})}" for r in RECORDS))
    if asked.published:
        return
    studies = 200 if asked.quick else 2000
    with Pool(asked.jobs) as pool:
        none = {}
        for records in RECORDS:
            for world in WORLDS:
                none[records, world] = run(records, world, None, range(studies), pool)
                table(none[records, world], f"Nothing there: {records} set, {'weeks redrawn' if world == 'redrawn' else 'fixed records'}")
        base = none["test", "redrawn"]
        for how in PLANT:
            res = run("test", "redrawn", how, range(10000, 10000 + studies // 4), pool)
            print(f"\nPlanted, {how} at {PLANT[how]:.0%}: test set, weeks redrawn, {len(res)} studies\n"
                  f"{'per cent':49s}| found at p <= .05 | found at a true 5%")
            for key in KEYS:
                h = honest([r[key] for r in base], [r[key] for r in res])
                print(f"{NAMES[key]:49s}|{100 * sum(r[key] <= 0.05 for r in res) / len(res):18.1f} |" + ("    -" if h is None else f"{100 * h:18.1f}"), flush=True)
                if "rule " + key in res[0]:
                    print(f"{NAMES['rule ' + key]:49s}|{100 * sum(r['rule ' + key] for r in res) / len(res):18.1f} |")
            print("Added after the first run")
            for key in LATER:
                h = honest([r[key] for r in base], [r[key] for r in res])
                print(f"{NAMES[key]:49s}|{100 * sum(r[key] <= 0.05 for r in res) / len(res):18.1f} |" + ("    -" if h is None else f"{100 * h:18.1f}"), flush=True)
        # Added after the first run: ten times as many planted studies, the first tenth being those above
        for how in PLANT:
            res = run("test", "redrawn", how, range(10000, 10000 + 10 * (studies // 4)), pool)
            n = len(res)
            print(f"\nAdded after the first run. Planted, {how} at {PLANT[how]:.0%}: test set, weeks redrawn, {n} studies\n"
                  f"{'per cent (95% limits)':49s}| found at p <= .05 | found at a true 5% | mean score")
            for key in KEYS + LATER:
                h = honest([r[key] for r in base], [r[key] for r in res])
                mean = f" {sum(r['score ' + key] for r in res) / n:+.4f}" if "score " + key in res[0] else ""
                print(f"{NAMES[key]:49s}|{cell(sum(r[key] <= 0.05 for r in res), n):>18s} |" + ("    -              " if h is None else f"{100 * h:18.1f} ") + "|" + mean, flush=True)
                if "rule " + key in res[0]:
                    print(f"{NAMES['rule ' + key]:49s}|{cell(sum(r['rule ' + key] for r in res), n):>18s} |")


if __name__ == "__main__":
    main(sys.argv[1:])
