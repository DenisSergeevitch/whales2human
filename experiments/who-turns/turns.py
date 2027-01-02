#!/usr/bin/env python3
"""After a call, who goes down: the caller, or a whale whose tag recorded it? The counts of plan.md.

    python3 turns.py states   S19A.csv S06         where the tagged whales are at the call, and what whales do from such moments without one
    python3 turns.py known    S19A.csv S06         a test: nothing after a moment has a say in what the program says of it
    python3 turns.py rehearse S19A.csv S06 [N]     the test on N sets of stand-ins for the calls: false alarms and power
    python3 turns.py try      S19A.csv S06         what "score" prints, for stand-ins
    python3 turns.py score    S19A.csv S06         the counts of the real calls; writes sums.csv beside this program
    python3 turns.py again    sums.csv [days.csv]  both answers once more, from that table alone; with the days.csv of T-4430 also the days of both seas together

S06: the folder with the prh files. Needs numpy and scipy, and tools/s06.py and tools/coda-pairs.csv of this repository.
Only "score" looks at what a whale does after a real call.
"""
import collections, csv, pathlib, re, sys
if "--help" in sys.argv or len(sys.argv) < 3: raise SystemExit(__doc__)
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / "tools"))
import s06

TOP, DEEP, STEP = 22.5, 200., 13.5          # m: the surface; a deep dive; what a minute must sink or rise to count
QUIET, FROM, TO = 1800, 360, 1080           # s: silence before a call; the 12 minutes that are counted
OLD, FAR, LEAVE = 1200, 3240, (360, 720)    # s: an old rest; moments of the same tag are at least so far from the call; leaving the surface
CUT = {"sw14_106a": 30625, "sw15_078c": 16346}      # s: the tag has come off; the clock skips
START, REST, UNDER, RISING, SINKING, LEVEL = range(6); NAMES = "before its first deep dive|at the surface|under water, not yet deep|coming up from the deep|going down, deep|level, deep".split("|")
NEAR = {REST: 60, UNDER: 300, RISING: 600, SINKING: 600, LEVEL: 600}      # s: alike moments differ in age by so much at most
DRAWS, SEED, LEVEL_P = 100000, 4386, .025


class Record:
    """One tag, second by second. What the whale is doing at a second comes from the seconds before it."""

    def __init__(self, tag, file, codas):
        m = s06.loadmat(file, variable_names=["p", "fs"], repair=("faults", "end")); fs = float(m["fs"].ravel()[0]); p = m["p"].ravel().astype(float)
        self.follow(tag, p[np.round(np.arange(int((len(p) - 1) / fs)) * fs).astype(int)][:CUT.get(tag, 10 ** 9)], codas)

    def follow(self, tag, p, codas):
        self.tag, self.day, self.p, n = tag, tag[:8], p, len(p)
        self.codas = sorted(c for c in codas if c[1] < n); self.state, self.age, self.cycle = np.zeros(n, int), np.full(n, np.nan), np.full(n, -1); self.gone = []
        came, top, deep, c = None, 0, False, -1
        for t in range(n):
            if p[t] <= TOP:
                if deep: came, deep, c = t, False, c + 1        # it has come up from a deep dive: a new cycle
                top = t
            elif p[t] >= DEEP and not deep: deep = True; self.gone.append(top)
            if deep: d = p[t] - p[max(t - 60, 0)]; self.state[t], self.age[t] = RISING if d <= -STEP else SINKING if d >= STEP else LEVEL, t - top
            elif came is not None: self.state[t], self.age[t] = REST if p[t] <= TOP else UNDER, t - came
            self.cycle[t] = c
        self.gone = np.array(self.gone); self.n = max(n - TO, 0); d = p[60:] - p[:-60]; self.way = (d >= STEP).astype(int) - (d <= -STEP).astype(int)
        self.nets = sum(self.way[k:k + self.n] for k in range(FROM, TO, 60)) / 12 if self.n else np.zeros(0)
        last = np.zeros(n)
        for a, z, *_ in self.codas: last[int(np.ceil(z)):] = np.maximum(last[int(np.ceil(z)):], z)
        self.since = np.arange(n) - last; self.parts = [np.flatnonzero(self.cycle[:self.n] == k) for k in range(-1, c + 1)]

    def net(self, t, start=FROM, end=TO): return self.way[t + start:t + end:60].mean()
    def leaves(self, t): return float(((self.gone > t + LEAVE[0]) & (self.gone <= t + LEAVE[1])).any())


def load(table, folder):
    """All tags of S19A with their depth. Focal 1: the wearer's own coda, 0 or empty: of another whale."""
    codas, whale = collections.defaultdict(list), {}
    for line, r in enumerate(csv.DictReader(open(table, encoding="utf-8-sig", newline="")), 2): whale[r["Tag"].strip()] = r["Name"].strip(); codas[r["Tag"].strip()].append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), "own" if r["Focal"].strip() in ("1", "1.0") else "other", line, r["Focal"].strip() != ""))
    T = {}
    for tag, rows in codas.items():
        f = [f for f in pathlib.Path(folder).glob("sw*prh*.mat") if re.fullmatch(rf"sw\d\d_{tag[2:]}prh.*\.mat", f.name)]; assert len(f) == 1, (tag, f); name = f[0].name.split("prh")[0]; T[name] = Record(name, f[0], rows); T[name].whale = whale[tag]
    return dict(sorted(T.items()))


def calls(T, quiet=QUIET):
    """Every coda with no other coda on the tag's list in the half hour before it: tag, first full second after its last click, whose, line."""
    out = []
    for r in T.values():
        last = 0.
        for a, z, who, line, _ in r.codas:
            m = int(np.ceil(z))
            if a - last >= quiet and m < r.n: out.append((r.tag, m, who, line))
            last = max(last, z)
    return out


def alike(T, tag, m, quiet=QUIET, own_cycle=False, whole=False, minutes=False):
    """Moments of other cycles that were as this one is, by what was known then: one moment for every cycle, or in an old rest all full minutes.
    own_cycle: the rule before it was changed, with the call's own cycle. whole: only cycles between two deep dives, without the first and the last of a record.
    minutes: every full minute that qualifies, so that a cycle which stays long at this point counts more, as it would for a call at any second."""
    me = T[tag]; k, age, d, out = me.state[m], me.age[m], me.p[m], []
    if k == START: return out
    for r in T.values():
        if r.day == me.day and r.tag != tag: continue           # another tag of the same day may show the same event
        for j in r.parts[1:-1] if whole else r.parts:
            if not own_cycle and r.tag == tag and len(j) and r.cycle[j[0]] == me.cycle[m]: continue       # a later moment of the same rest is there only if the whale stayed after the call
            j = j[(r.state[j] == k) & (r.since[j] >= quiet)]
            if r.tag == tag: j = j[np.abs(j - m) >= FAR]
            if k != REST: j = j[np.abs(r.p[j] - d) <= max(25., .15 * d)]
            if k in (REST, UNDER) and age >= OLD: j = j[r.age[j] >= OLD][::60]
            else:
                j = j[np.abs(r.age[j] - age) <= NEAR[k]]
                if k in (REST, UNDER): j = j[r.age[j] < OLD]
                j = j[::60] if minutes else j[[np.argmin(np.abs(r.age[j] - age))]] if len(j) else j
            if len(j): out.append((r.tag, j))
    return out


def one_by_one(A): return [(g, j[k:k + 1]) for g, j in A for k in range(len(j))]


def names(T, A):
    """Tag, cycle and, if a cycle stands there minute by minute, a running number."""
    n = collections.Counter(); return [(*x, n.update([x]) or n[x]) for x in ((g, int(T[g].cycle[j[0]])) for g, j in A)]


def linked(T, C):
    """Calls that are one coda on two tags of a day."""
    twin = {}
    for r in csv.DictReader(open(ROOT / "tools/coda-pairs.csv", encoding="utf-8-sig", newline="")):
        if r["table"] == "S19A": twin[int(r["line"])] = int(r["other_line"])
    at = {line: i for i, (*_, line) in enumerate(C)}; return {at[b]: at[a] for a, b in twin.items() if a in at and b in at}


def together(first, a, b, rng):
    """What the second tag of a pair draws from its list b, if the first one drew `first` from its list a: the same cycle as often as both can keep an even chance over their own lists (rule 7)."""
    m, n, pos = len(a), len(b), {name: q for q, name in enumerate(b)}; same = np.array([pos.get(name, -1) for name in a]); left = np.full(n, 1 / n); left[same[same >= 0]] -= min(1 / m, 1 / n); left = np.maximum(left, 0) + 1e-15
    own = rng.choice(n, len(first), p=left / left.sum()); return np.where((same[first] >= 0) & (rng.random(len(first)) < m / n), same[first], own)


def lot(cases, rng, draws):
    """cases: (day, what was seen, [what followed each alike moment: a list for each cycle], (tag, second) of each cycle, place of the twin or None).
    Every day counts the same. Expected: the mean over the cycles. By lot: one alike moment for every call; twins draw the same cycle as often as they can."""
    days = sorted({c[0] for c in cases}); share = {d: 1 / len(days) / sum(c[0] == d for c in cases) for d in days}; seen = np.zeros(len(days)); foretold = np.zeros(len(days)); D = np.zeros((len(days), draws)); drawn = {}
    for i, (d, got, after, names, twin) in enumerate(cases):
        w, k = share[d], days.index(d); n = np.array([len(v) for v in after]); start = np.r_[0, np.cumsum(n)[:-1]]; flat = np.concatenate([np.asarray(v, float) for v in after]); seen[k] += w * got; foretold[k] += w * (np.add.reduceat(flat, start) / n).mean()
        drawn[i] = pick = together(drawn[twin], cases[twin][3], names, rng) if twin in drawn else rng.integers(0, len(after), draws); D[k] += w * flat[start[pick] + (rng.random(draws) * n[pick]).astype(int)]
    return days, seen, foretold, D


def around(r, t):
    """T-4386 compares with the moments 15 to 54 minutes away, whatever the whale did then: every 3 minutes from 48 to 15 before and from 15 to 54 after."""
    return [r.net(t + 60 * k) for k in (*range(-48, -14, 3), *range(15, 55, 3)) if 0 <= t + 60 * k < r.n]


def answer(seen, foretold, D):
    more = seen.sum() - foretold.sum(); return more, (1 + (D.sum(0) >= seen.sum() - 1e-9).sum()) / (1 + D.shape[1]), (1 + (D.sum(0) <= seen.sum() + 1e-9).sum()) / (1 + D.shape[1])


def limits(seen, foretold, rng, draws=10000):
    e = (seen - foretold) * len(seen); return np.percentile(e[rng.integers(0, len(e), (draws, len(e)))].mean(1), [2.5, 97.5])


def cases(T, C, who, what=Record.net, quiet=QUIET, keep=lambda T, tag, m: True, real=True, unit=lambda r: r.day, **rule):
    """The calls of one question with their alike moments. real=False: what followed the real call is left out (nan). unit: what has the same weight, by rule 6 the day."""
    twin, out, place = linked(T, C), [], {}
    for i, (tag, m, w, _) in enumerate(C):
        if w not in who or T[tag].state[m] == START or not keep(T, tag, m): continue
        A = alike(T, tag, m, quiet, **rule)
        if len(A) < 10: continue
        if rule.get("minutes"): A = one_by_one(A)
        place[i] = len(out); out.append((unit(T[tag]), what(T[tag], m) if real else np.nan, [T[g].nets[j] if what is Record.net else [what(T[g], int(t)) for t in j] for g, j in A], names(T, A), place.get(twin.get(i))))
    return out


def states(T):
    """What was known before the score: nothing here follows a real call."""
    C = calls(T); print(f"{len(T)} tags on {len({r.day for r in T.values()})} days, {sum(len(r.parts) - 1 for r in T.values())} cycles, {sum(r.n for r in T.values()) / 3600:.0f} h in which 18 minutes follow; {len(C)} first calls after half an hour without one")
    every = np.concatenate([r.way[:0] if not r.n else np.array([r.net(t) for t in range(0, r.n, 60)]) for r in T.values()]); print(f"net way of a tagged whale 6 to 18 min after any full minute: {every.mean():+.3f}, sd {every.std():.2f}")
    print(f"\n{'':32s}{'own calls':>28s}{'calls of others':>28s}")
    for k, name in enumerate(NAMES):
        row = []
        for who in ("own", "other"):
            some = [(tag, m) for tag, m, w, _ in C if w == who and T[tag].state[m] == k]; e = [np.mean([np.mean([T[g].net(int(t)) for t in j]) for g, j in A]) for A in (alike(T, *x) for x in some) if A]; row.append(f"{len(some):3d}" + (f", foretold {np.mean(e):+.2f}" if e else ""))
        print(f"{name:32s}{row[0]:>28s}{row[1]:>28s}")
    for who in ("own", "other"):
        x = cases(T, C, (who,), real=False); _, _, f, _ = lot(x, np.random.default_rng(SEED), 10); x1 = cases(T, C, (who,), Record.leaves, real=False); _, _, f1, _ = lot(x1, np.random.default_rng(SEED), 10)
        print(f"{who}: {len(x)} calls on {len(f)} days with at least {min(len(c[2]) for c in x)} alike moments. From such moments without a call the net way is {f.sum():+.3f}, and {f1.sum():.0%} leave the surface 6 to 12 min later")
        for name, rule in (*OTHER_READINGS, WAYS[1][1:]): y = cases(T, C, (who,), real=False, **rule); print(f"    {name}: {len(y)} calls, {lot(y, np.random.default_rng(SEED), 10)[2].sum():+.3f}")
    print(f"any full minute: {np.mean(np.concatenate([[r.leaves(t) for t in range(0, r.n, 60)] for r in T.values()])):.0%} leave the surface 6 to 12 min later")
    print("\nquiet seconds taken by the clock, every 97th, as if each were a call: what followed, less what is foretold")
    for name, minutes in (("one moment from every cycle", False), ("every minute alike", True)):
        off = collections.defaultdict(list)
        for r in T.values():
            for m in range(48, r.n, 97):
                if r.state[m] != START and r.since[m] >= QUIET and len(A := alike(T, r.tag, m, minutes=minutes)) >= 10: v = [T[g].nets[j] for g, j in A]; off[r.day].append(r.nets[m] - (np.concatenate(v).mean() if minutes else np.mean([x.mean() for x in v])))
        s, n = np.array([sum(v) for v in off.values()]), np.array([len(v) for v in off.values()]); k = np.random.default_rng(SEED).integers(0, len(n), (10000, len(n))); lo, hi = np.percentile(s[k].sum(1) / n[k].sum(1), [2.5, 97.5])
        print(f"  {name:38s} {s.sum() / n.sum():+.3f} ({lo:+.3f} to {hi:+.3f}) at {n.sum()} moments, {len(n)} days drawn anew")


def rehearse(T, tries):
    """Stand-ins: for every real call a moment of another day that was as the call's. All stand-ins of a day come from one day, so what its whales share stays in."""
    C = [c for c in calls(T) if T[c[0]].state[c[1]] != START]; memo = {}
    def near(tag, m, minutes=False):
        if (tag, m, minutes) not in memo: memo[tag, m, minutes] = one_by_one(alike(T, tag, m, minutes=True)) if minutes else alike(T, tag, m)
        return memo[tag, m, minutes]
    for who in ("own", "other"):
        by = collections.defaultdict(list); [by[T[tag].day].append((tag, m)) for tag, m, w, _ in C if w == who and len(near(tag, m)) >= 10]; print(f"{who}: {sum(map(len, by.values()))} calls on {len(by)} days {dict(sorted((d, len(v)) for d, v in by.items()))}")
        for push in (0., .25, .5, 1., None) if by else ():       # None: no effect, and the stand-ins are picked by the minute, not by the cycle
            minutes, push = push is None, push or 0.; rng = np.random.default_rng([SEED, 1 if minutes else int(100 * push), who == "own"]); R, Q, W = [], [], []
            for _ in range(tries):
                x, y, u = [], [], []
                for d, v in by.items():
                    pool = [near(*c, minutes) for c in v]; days = sorted({T[g].day for A in pool for g, _ in A}); full = [z for z in days if all(any(T[g].day == z for g, _ in A) for A in pool)] or days; z = full[rng.integers(len(full))]
                    for A in pool:
                        some = [a for a in A if T[a[0]].day == z] or A; g, j = some[rng.integers(len(some))]; m = int(j[rng.integers(len(j))]); got = T[g].net(m)
                        if rng.random() < push:         # what followed another alike moment, one at which the whale left 6 to 12 min later
                            go = [T[a].net(int(b)) for a, q in A for b in q[:1] if T[a].leaves(int(b))]; got = max(got, go[rng.integers(len(go))] if go else 8 / 12)
                        B = near(g, m)
                        if push == 0 and not minutes and len(o := around(T[g], m)) >= 5: y.append((d, got, [[v] for v in o], [(g, -k) for k in range(len(o))], None))
                        if len(B) >= 10: x.append((d, got, [T[a].nets[q] for a, q in B], None, None)); u.append((d, got, [T[a].nets[q] for a, q in near(g, m, True)], None, None))
                if y: _, s, f, D = lot(y, rng, 1000); Q.append(answer(s, f, D)[:2])
                _, s, f, D = lot(x, rng, 1000); R.append((*answer(s, f, D), D.sum(0).std(), *limits(s, f, rng, 1000)))
                _, s, f, D = lot(u, np.random.default_rng([SEED, 1 if minutes else int(100 * push), who == "own", len(R)]), 1000); W.append(answer(s, f, D))
            R = np.array(R); print(f"  {'the same without any effect, the stand-ins picked by the minute' if minutes else f'the call makes a whale leave in {push:4.0%} of the cases'}: more by {R[:, 0].mean():+.3f} (spread {R[:, 0].std():.3f}, by lot {R[:, 3].mean():.3f}) | \"more\" in {np.mean(R[:, 1] <= LEVEL_P):4.0%}, \"less\" in {np.mean(R[:, 2] <= LEVEL_P):4.0%} | the limits hold the truth in {np.mean((R[:, 4] <= R[:, 0].mean()) & (R[:, 5] >= R[:, 0].mean())):4.0%}", flush=True)
            W = np.array(W); print(f"       with every minute alike: more by {W[:, 0].mean():+.3f}, \"more\" in {np.mean(W[:, 1] <= LEVEL_P):4.0%}, \"less\" in {np.mean(W[:, 2] <= LEVEL_P):4.0%} | both ways, as rule 8 asks: \"more\" in {np.mean((W[:, 1] <= LEVEL_P) & (R[:, 1] <= LEVEL_P)):4.0%}, \"less\" in {np.mean((W[:, 2] <= LEVEL_P) & (R[:, 2] <= LEVEL_P)):4.0%}", flush=True)
            if Q: Q = np.array(Q); print(f"       the same stand-ins, no call among them, against the moments 15 to 54 min away: more by {Q[:, 0].mean():+.3f}, \"more\" in {np.mean(Q[:, 1] <= LEVEL_P):4.0%}", flush=True)


QUESTIONS = (("1. the caller", "own"), ("2. a whale whose tag recorded the call", "other"))
OTHER_READINGS = (("with the call's own cycle, as the rule was before 28 December", {"own_cycle": True}), ("only cycles between two deep dives", {"whole": True}))
WAYS = (("cycle", "one moment from every cycle", {}), ("minute", "every minute alike", {"minutes": True}))
HALF = {"own": .18, "other": .24}                       # what a call gives that sends every second whale down (rehearse.txt)


def word(chances):
    """Rule 8: a word needs both ways of counting. For each of them the chance of as much and the chance of as little."""
    more, less = (max(c[k] for c in chances) <= LEVEL_P for k in (0, 1)); return "more than the moment foretells" if more else "less than the moment foretells" if less else "no difference shown"


def in_a_row(T):
    """Days in a row get the name of the first of them, as the same whales may have stayed."""
    o = {}
    for d in sorted({r.day for r in T.values()}): o[d] = o.get(f"{d[:5]}{int(d[5:]) - 1:03d}", d)
    return o


def line(name, x, rng, out=None, key=None, each="days"):
    if len({c[0] for c in x}) < 3: print(f"  {name:62s} too few"); return
    days, s, f, D = lot(x, rng, DRAWS); more, a, b = answer(s, f, D); lo, hi = limits(s, f, rng); print(f"  {name:62s} {len(x):3d} calls, {len(days):2d} {each} | seen {s.sum():+.3f}, foretold {f.sum():+.3f}, more by {more:+.3f} ({lo:+.3f} to {hi:+.3f}) | chance of as much {a:.4f}, of as little {b:.4f}")
    if out is not None:
        for k, d in enumerate(days): out.append([*key, d, sum(c[0] == d for c in x), len(days), f"{s[k]:.6f}", f"{f[k]:.6f}"] + [f"{v:.4f}" for v in D[k, :999]])
    return days, s, f, D, a, b, hi


def both(T, C, who, q, out=None):
    """Rules 6 to 8: the count in both ways and the word. Returns the first way."""
    got = [line(f"net way 6 to 18 min after it, {name}", cases(T, C, (who,), **rule), np.random.default_rng([SEED, q] + [1] * k), out, (who, way)) for k, (way, name, rule) in enumerate(WAYS)]
    print(f"  VERDICT: {word([g[4:6] for g in got])}"); return got[0], max(g[6] for g in got)


def score(T, C, ten, write):
    """C: the calls after half an hour without one, ten: those after ten minutes. For "try" both are stand-ins."""
    out = []; window = lambda a, z: lambda r, t: r.net(t, a, z)
    for q, (name, who) in enumerate(QUESTIONS):
        x = cases(T, C, (who,)); print(f"\n{name}"); (days, s, f, *_), top = both(T, C, who, q, out)
        print(f"  a call that sends every second whale down, {HALF[who]:+.2f}, is {'unlikely' if top < HALF[who] else 'not excluded'}: the higher of the two upper limits is {top:+.3f}"); print("  day by day (calls, seen, foretold, both as means of the day):"); n = len(days)
        for k, d in enumerate(days): print(f"    {d}  {sum(c[0] == d for c in x):2d}  {n * s[k]:+.2f}  {n * f[k]:+.2f}")
        print("  Without a vote"); go = lambda name, *args, **more: line(name, cases(T, C, *args, **more), np.random.default_rng([SEED, q, 1]))
        go("leaves the surface 6 to 12 min after the call", (who,), Record.leaves)
        for lo, hi in ((0, 6), (6, 12), (12, 18)): go(f"net way from {lo} to {hi} min", (who,), window(60 * lo, 60 * hi))
        go("only calls while the whale comes up or is at the surface", (who,), keep=lambda T, tag, m: T[tag].state[m] in (REST, RISING))
        go("only calls while the tag is 2 m deep or more", (who,), keep=lambda T, tag, m: T[tag].p[m] >= 2)
        for d in days: line(f"without {d}", [c[:4] + (None,) for c in x if c[0] != d], np.random.default_rng([SEED, q, 1]))
        line("every whale that wore a tag the same weight, not every day", cases(T, C, (who,), unit=lambda r: r.whale), np.random.default_rng([SEED, q, 1]), each="whales"); first = in_a_row(T); go("days in a row taken as one", (who,), unit=lambda r: first[r.day])
        for name, rule in OTHER_READINGS: go(name, (who,), **rule)
        if who == "other": go("without 133b, whose list does not say which calls are its own", (who,), keep=lambda T, tag, m: tag != "sw16_133b")
        line("first calls after 10 min without one", cases(T, ten, (who,), quiet=600), np.random.default_rng([SEED, q, 1]))
        own = [(T[tag].day, T[tag].net(m), [[v] for v in around(T[tag], m)], [(tag, -k) for k in range(len(around(T[tag], m)))], None) for tag, m, w, _ in C if w == who and len(around(T[tag], m)) >= 5]; line("as T-4386: against moments 15 to 54 min away, whatever they were", own, np.random.default_rng([SEED, q, 1]))
    print("\nboth together, without a vote"); line("net way from 6 to 18 min after the call", cases(T, C, ("own", "other")), np.random.default_rng([SEED, 9]))
    if write:
        with open(HERE / "sums.csv", "w", newline="") as h: w = csv.writer(h, lineterminator="\n"); w.writerow(["whose_call", "way", "day", "calls", "days", "seen", "foretold", *[f"lot_{k}" for k in range(1, 1000)]]); w.writerows(out)


def again(table, norway=None):
    R = list(csv.DictReader(open(table, newline="")))
    for name, who in QUESTIONS:
        print(name); chances = []
        for way, long, _ in WAYS:
            r = [x for x in R if x["whose_call"] == who and x["way"] == way]; s, f = (np.array([float(x[k]) for x in r]) for k in ("seen", "foretold")); D = np.array([[float(x[f"lot_{k}"]) for k in range(1, 1000)] for x in r]); more, a, b = answer(s, f, D); chances.append((a, b)); lo, hi = limits(s, f, np.random.default_rng(1)); print(f"   {long}: {sum(int(x['calls']) for x in r)} calls on {len(r)} days, seen {s.sum():+.3f}, foretold {f.sum():+.3f}, more by {more:+.3f} ({lo:+.3f} to {hi:+.3f}), chance of as much {a:.3f}, of as little {b:.3f} by the 999 draws in the table")
            if norway and (who, way) == ("own", "cycle"): e = np.r_[(s - f) * len(s), [float(x["seen"]) - float(x["foretold"]) for x in csv.DictReader(open(norway, newline=""))]]; lo, hi = limits(e / len(e), 0 * e, np.random.default_rng(1)); north = f"   with the {len(e) - len(s)} days of T-4430, one moment from every cycle, every day the same weight, without a vote: more by {e.mean():+.3f} ({lo:+.3f} to {hi:+.3f}) on {len(e)} days"
        print(f"   {word(chances)}")
        if norway and who == "own": print(north)


def stand_ins(T, quiet):
    """The whole output for moments that are no calls: other days, alike states. To see that the program runs, not what whales do after calls."""
    rng = np.random.default_rng(1); out = []
    for tag, m, w, _ in calls(T, quiet):
        A = alike(T, tag, m, quiet)
        if A: g, j = A[rng.integers(len(A))]; out.append((g, int(j[0]), w, -len(out)))
    return out


def known(T):
    """Exchange everything after a moment, depth and codas, and ask once more what the whale is doing and how long the tag has been silent."""
    rng = np.random.default_rng(SEED); n = other = 0; names = list(T)
    for _ in range(300):
        r = T[names[rng.integers(len(names))]]; m = int(rng.integers(120, len(r.p) - 1)); q = object.__new__(Record); tail = T[names[rng.integers(len(names))]].p[::-1]; p = np.r_[r.p[:m + 1], np.resize(tail, len(r.p) - m - 1)]
        q.follow(r.tag, p, [c for c in r.codas if c[1] <= m] + [(m + 5. + 40 * k, m + 6. + 40 * k, "own", 0, True) for k in range(5) if m + 6 + 40 * k < len(p)]); n += 1; same = lambda a, b: a == b or (np.isnan(a) and np.isnan(b))
        other += not (r.state[m] == q.state[m] and same(r.age[m], q.age[m]) and r.since[m] == q.since[m])
    print(f"{n} moments, everything after them exchanged: the answer changes at {other}")


def main():
    job = sys.argv[1]
    if job == "again": return again(*sys.argv[2:])
    T = load(sys.argv[2], sys.argv[3])
    if job == "states": states(T)
    elif job == "known": known(T)
    elif job == "rehearse": rehearse(T, int(sys.argv[4]) if len(sys.argv) > 4 else 400)
    elif job == "score": score(T, calls(T), calls(T, 600), True)
    elif job == "try": score(T, stand_ins(T, QUIET), stand_ins(T, 600), False)
    else: raise SystemExit(__doc__)


if __name__ == "__main__": main()
