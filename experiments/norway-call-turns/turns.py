#!/usr/bin/env python3
"""After its own first call, does a tagged male off Norway go down more than the moment foretells? The counts of plan.md.

    python3 turns.py blind    RDATA       the calls that count and what whales do from such moments without one
    python3 turns.py future   RDATA       a test: nothing after a moment has a say in what the program says of it
    python3 turns.py rehearse RDATA [N]   the test on N sets of stand-ins for the calls: false alarms and power
    python3 turns.py score    RDATA       the counts of the real calls; writes days.csv beside this program

RDATA: Pipeline/experiment_clean.RData of S2648R. Needs numpy. Only "score" looks at what a whale does after a real call.
The rules are those of T-4413 (@sergey-nechaev), written anew for a table with one row a minute."""
import collections, csv, gzip, hashlib, pathlib, sys
if "--help" in sys.argv or len(sys.argv) < 3: raise SystemExit(__doc__)
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tagged-course" / "norway"))
import table as R_FILE                                                  # reads R's binary format; by @codeproger

MARKS = 527381899                                                       # byte at which the table of marked sounds begins
TOP, DEEP, STEP = 22.5, 200., 13.5                                      # m: the surface; a deep dive; what a minute must sink or rise to count
QUIET, FROM, TO, OLD, FAR, HOUR = 30, 6, 18, 20, 54, 60                 # minutes
BEFORE, REST, UNDER, RISING, SINKING, LEVEL = range(6)
NAMES = "before its first deep dive|at the surface|under water, not yet deep|coming up from the deep|going down, deep|level, deep".split("|")
NEAR = {REST: 1, UNDER: 5, RISING: 10, SINKING: 10, LEVEL: 10}          # minutes: alike moments differ in age by so much at most
NO_DEPTH, NO_CODA = "sw19_255d", ("clang", "trumpet")
DRAWS, SEED, P = 100000, 4386, .025


class Tag:
    """One tag, minute by minute. What the whale is doing at a full minute comes from the time before it."""

    def __init__(self, name, start, first, low, high, codas, sound, whale):
        self.name, self.day, self.whale, self.start = name, name[:8], whale, start
        self.follow(first, low, high, codas, sound)

    def follow(self, p, low, high, codas, sound):
        n = len(p); self.p, self.low, self.high, self.codas, self.sound = p, low, high, codas, sound
        self.state, self.age, self.cycle, self.gone = np.zeros(n, int), np.full(n, np.nan), np.full(n, -1), []
        came, top, deep, c = None, 0, False, 0
        for t in range(n):
            if np.isnan(p[t]): came, deep, top, c = None, False, t, c + 1; self.cycle[t] = c; continue      # a hole: we no longer know where it is
            if t and high[t - 1] >= DEEP and not deep and p[t] > TOP: deep = True; self.gone.append(top)
            if p[t] <= TOP or (t and low[t - 1] <= TOP):
                if deep: came, deep, c = t, False, c + 1                # it has come up from a deep dive: a new cycle
                top = t
            elif p[t] >= DEEP and not deep: deep = True; self.gone.append(top)
            if deep: d = p[t] - p[max(t - 1, 0)]; self.state[t], self.age[t] = RISING if d <= -STEP else SINKING if d >= STEP else LEVEL, t - top
            elif came is not None: self.state[t], self.age[t] = REST if p[t] <= TOP else UNDER, t - came
            self.cycle[t] = c
        self.gone = np.array(self.gone); d = np.diff(p); self.way = np.where(np.isfinite(d), (d >= STEP) * 1. - (d <= -STEP) * 1., np.nan)
        last = np.zeros(n)
        for t in np.flatnonzero(np.isnan(p)): last[t:] = t + 1
        for a, z in codas: k = int(np.ceil(z)); last[k:] = np.maximum(last[k:], z)
        self.since = np.arange(n) - last
        self.loud = np.array([sound[max(t - HOUR, 0):t].any() for t in range(n)])       # a ship's test in the hour before

    def net(self, t, start=FROM, end=TO): w = self.way[t + start:t + end] if t + start >= 0 else []; return float(np.mean(w)) if len(w) == end - start else np.nan
    def leaves(self, t): return float(((self.gone > t + 6) & (self.gone <= t + 12)).any())
    def whole(self, t): return np.isfinite(self.net(t, 0, TO))


def load(path):
    raw = open(path, "rb").read(); assert hashlib.sha256(raw).hexdigest() == R_FILE.HASH, "another version of the file"
    d = gzip.decompress(raw); T = {}
    m = R_FILE.frame(d, R_FILE.AT, ("Deploy", "ind", "sfromtot", "datetime", "depth_first", "depth_min", "depth_max", "Session", "UPAS", "SON"))
    s = R_FILE.frame(d, MARKS, ("ind", "sfromtot", "duration", "label", "label_orig"))
    for name in sorted(set(map(str, m["Deploy"])) - {NO_DEPTH}):
        i = np.flatnonzero(m["Deploy"] == name); t0 = m["sfromtot"][i[0]]; k = np.round((m["sfromtot"][i] - t0) / 60).astype(int)
        def grid(x): v = np.full(k[-1] + 1, np.nan); v[k] = x; return v
        source = np.array([not (str(a) == "Baseline" or str(a).startswith("Post")) or str(u) not in ("", "None") or b > 0 for a, u, b in zip(m["Session"][i], m["UPAS"][i], m["SON"][i])])
        j = np.flatnonzero((s["ind"] == name) & (s["label"] == "CODA") & ~np.isin(s["label_orig"], NO_CODA)); j = j[np.argsort(s["sfromtot"][j])]
        codas = [((s["sfromtot"][q] - t0) / 60, (s["sfromtot"][q] + np.nan_to_num(s["duration"][q]) - t0) / 60) for q in j]
        T[name] = Tag(name, m["datetime"][i[0]], *(grid(m[c][i]) for c in ("depth_first", "depth_min", "depth_max")), [c for c in codas if c[1] < k[-1]], grid(source * 1.) > 0, str(m["ind"][i[0]]))
        T[name].doubt = {round((s["sfromtot"][q] - t0) / 60, 3) for q in j if s["label_orig"][q] == "coda?"}
    return T


def calls(T, quiet=QUIET):
    """Every coda with no other in the half hour before it: tag, first full minute after its last click, start."""
    out = []
    for r in T.values():
        last = 0.
        for a, z in r.codas:
            t = int(np.ceil(z)); hole = np.flatnonzero(np.isnan(r.p[:t])); last = max(last, hole[-1] + 1. if len(hole) else 0.)
            if a - last >= quiet and r.whole(t): out.append((r.name, t, a))
            last = max(last, z)
    return out


def alike(T, name, t, quiet=QUIET, exposure=True, own=False, tight=False):
    """Moments of other cycles that were as this one is, by what was known then: one moment for every cycle, in an old rest all."""
    me = T[name]; k, age, d, out = me.state[t], me.age[t], me.p[t], []
    if k == BEFORE: return out
    old = k in (REST, UNDER) and age >= OLD
    for r in T.values():
        if r.name != name and (r.day == me.day or own): continue        # another tag of the same day may show the same event
        ok = (r.state == k) & (r.since >= quiet) & r.fine
        if exposure: ok &= r.loud == me.loud[t]
        if r.name == name: ok &= (np.abs(np.arange(len(ok)) - t) >= FAR) & (r.cycle != me.cycle[t])
        if k != REST: ok &= np.abs(r.p - d) <= max(25., .15 * d)
        if old: ok &= r.age >= OLD
        else: ok &= np.abs(r.age - age) <= NEAR[k]
        if not old and k in (REST, UNDER): ok &= r.age < OLD
        if old and tight: ok &= (r.age >= age / 1.5) & (r.age <= age * 1.5)
        j = np.flatnonzero(ok)
        for c in np.unique(r.cycle[j]):
            q = j[r.cycle[j] == c]; out.append((r.name, q if old else q[[np.argmin(np.abs(r.age[q] - age))]]))
    return out


def ready(T):
    for r in T.values(): r.fine = np.array([r.whole(t) for t in range(len(r.p))])
    return T


def cases(T, C, what=Tag.net, least=10, real=True, keep=lambda r, t, a: True, **rule):
    out = []
    for name, t, a in C:
        if T[name].state[t] == BEFORE or not keep(T[name], t, a): continue
        A = alike(T, name, t, **rule)
        if len(A) >= least:
            after = [[what(T[g], int(q)) for q in j] for g, j in A]; after = [[v for v in x if np.isfinite(v)] for x in after]; after = [x for x in after if x]
            got = what(T[name], t) if real else np.nan
            if len(after) >= least and (np.isfinite(got) or not real): out.append((T[name].day, got, after))
    return out


def lot(x, rng, draws=DRAWS):
    """Every day counts the same. Foretold: the mean over the cycles. By lot: one alike moment for every call."""
    days = sorted({c[0] for c in x}); seen, told, D = np.zeros(len(days)), np.zeros(len(days)), np.zeros((len(days), draws))
    for d, got, after in x:
        k = days.index(d); w = 1 / len(days) / sum(c[0] == d for c in x); n = np.array([len(v) for v in after]); at = np.r_[0, np.cumsum(n)[:-1]]; flat = np.concatenate(after)
        q = rng.integers(0, len(n), draws); D[k] += w * flat[at[q] + (rng.random(draws) * n[q]).astype(int)]; seen[k] += w * got; told[k] += w * np.mean([np.mean(v) for v in after])
    return days, seen, told, D


def answer(seen, told, D, rng, draws=10000):
    s, d, e = seen.sum(), D.sum(0), (seen - told) * len(seen); lo, hi = np.percentile(e[rng.integers(0, len(e), (draws, len(e)))].mean(1), [2.5, 97.5])
    return s - told.sum(), (1 + (d >= s - 1e-9).sum()) / (1 + len(d)), (1 + (d <= s + 1e-9).sum()) / (1 + len(d)), lo, hi


def blind(T):
    C = calls(T); print(f"{len(T)} tags on {len({r.day for r in T.values()})} days, {sum(len(r.codas) for r in T.values())} codas on {sum(bool(r.codas) for r in T.values())} tags, {sum(r.fine.sum() for r in T.values()) / 60:.0f} h in which 18 minutes follow; {len(C)} first calls after half an hour without one")
    every = np.concatenate([[r.net(t) for t in np.flatnonzero(r.fine)] for r in T.values()]); print(f"net way of a tagged whale 6 to 18 min after any full minute: {every.mean():+.3f}, sd {every.std():.2f}")
    for name, t, a in C: A = alike(T, name, t); r = T[name]; print(f"  {name} minute {t:4d}  {NAMES[r.state[t]]:26s} age {r.age[t]:3.0f} min, depth {abs(r.p[t]):3.0f} m, ship's test in the hour before: {'yes' if r.loud[t] else 'no '}  alike cycles {len(A):3d} on {len({g for g, _ in A}):2d} tags")
    x = cases(T, C, real=False); y = cases(T, C, Tag.leaves, real=False); f = lambda x: lot(x, np.random.default_rng(1), 10)[2].sum()
    print(f"{len(x)} calls on {len({c[0] for c in x})} days count. From such moments without a call the net way is {f(x):+.3f}, and {f(y):.0%} leave the surface 6 to 12 min later")
    listeners = [(n, r.name) for n, t, _ in C for r in T.values() if r.day == T[n].day and r.whale != T[n].whale for u in [int(np.ceil((T[n].start + 60 * t - r.start) / 60))] if 0 <= u < len(r.p) and r.fine[u] and r.state[u] != BEFORE]
    print(f"cases in which a second tagged whale of the day could be asked: {len(listeners)}")


def future(T):
    """Exchange everything after a moment, depth and codas, and ask once more what the whale is doing."""
    rng = np.random.default_rng(SEED); names = list(T); other = 0
    for _ in range(300):
        r = T[names[rng.integers(len(names))]]; s = T[names[rng.integers(len(names))]]; n = len(r.p); t = int(rng.integers(61, n - 1)); mix = lambda a, b, k: np.r_[a[:k], np.resize(b[::-1], n - k)]
        q = object.__new__(Tag); q.follow(mix(r.p, s.p, t + 1), mix(r.low, s.low, t), mix(r.high, s.high, t), [c for c in r.codas if c[1] <= t] + [(t + .5, t + .6)], mix(r.sound, ~s.sound, t))
        other += not (r.state[t] == q.state[t] and np.array_equal(r.age[t:t + 1], q.age[t:t + 1], equal_nan=True) and r.since[t] == q.since[t] and r.loud[t] == q.loud[t])
    print(f"300 moments, everything after them exchanged: the answer changes at {other}")


def rehearse(T, tries):
    """Stand-ins: for every real call a moment of another day that was as the call's. All stand-ins of a day come from one day where possible."""
    memo = {}
    def near(*c):
        if c not in memo: memo[c] = alike(T, *c)
        return memo[c]
    by = collections.defaultdict(list); [by[T[n].day].append((n, t)) for n, t, _ in calls(T) if T[n].state[t] != BEFORE and len(near(n, t)) >= 10]
    print(f"{sum(map(len, by.values()))} calls on {len(by)} days {dict(sorted((d, len(v)) for d, v in by.items()))}")
    for push in (0., .25, .5, 1.):
        rng = np.random.default_rng([SEED, int(100 * push)]); R, Q = [], []
        for _ in range(tries):
            x, y = [], []
            for d, v in by.items():
                pool = [near(*c) for c in v]; days = sorted({T[g].day for A in pool for g, _ in A} - {d}); full = [z for z in days if all(any(T[g].day == z for g, _ in A) for A in pool)] or days; z = full[rng.integers(len(full))]
                for A in pool:
                    some = [a for a in A if T[a[0]].day == z] or A; g, j = some[rng.integers(len(some))]; t = int(j[rng.integers(len(j))]); got = T[g].net(t)
                    if rng.random() < push:                             # what followed another alike moment, one at which the whale left 6 to 12 min later
                        go = [T[a].net(int(b)) for a, q in A for b in q[:1] if T[a].leaves(int(b))]; got = max(got, go[rng.integers(len(go))] if go else 8 / 12)
                    B = near(g, t)
                    if len(B) >= 10: x.append((d, got, [[T[a].net(int(b)) for b in q] for a, q in B]))
                    o = around(T[g], t)
                    if not push and len(o) >= 5: y.append((d, got, [[u] for u in o]))
            _, s, f, D = lot(x, rng, 1000); R.append(answer(s, f, D, rng, 1000))
            if y: _, s, f, D = lot(y, rng, 1000); Q.append(answer(s, f, D, rng, 1000)[:2])
        R = np.array(R); print(f"  the call makes the caller leave in {push:4.0%} of the cases: more by {R[:, 0].mean():+.3f} (spread {R[:, 0].std():.3f}) | \"more\" in {np.mean(R[:, 1] <= P):4.0%}, \"less\" in {np.mean(R[:, 2] <= P):4.0%} | the limits hold the mean in {np.mean((R[:, 3] <= R[:, 0].mean()) & (R[:, 4] >= R[:, 0].mean())):4.0%}", flush=True)
        if Q: Q = np.array(Q); print(f"       the same stand-ins, no call among them, against the moments 15 to 54 min away: more by {Q[:, 0].mean():+.3f}, \"more\" in {np.mean(Q[:, 1] <= P):4.0%}", flush=True)


def around(r, t):
    """T-4386 compares with the moments 15 to 54 minutes away, whatever the whale did then."""
    v = [r.net(t + k) for k in (*range(-48, -14, 3), *range(15, 55, 3)) if 0 <= t + k < len(r.p)]; return [x for x in v if np.isfinite(x)]


def line(name, x, seed=1):
    if len({c[0] for c in x}) < 3: return print(f"  {name:70s} {len(x):3d} calls: too few days")
    rng = np.random.default_rng([SEED, seed]); days, s, f, D = lot(x, rng); more, a, b, lo, hi = answer(s, f, D, rng)
    print(f"  {name:70s} {len(x):3d} calls, {len(days):2d} days | seen {s.sum():+.3f}, foretold {f.sum():+.3f}, more by {more:+.3f} ({lo:+.3f} to {hi:+.3f}) | chance of as much {a:.4f}, of as little {b:.4f}", flush=True)
    return days, s, f, a, b, hi


def score(T):
    C = calls(T); x = cases(T, C); print("AS PLANNED"); days, s, f, a, b, hi = line("net way of the caller, 6 to 18 min after its call", x, 0); n = len(days)
    drop = {d: line(f"without {d}", [c for c in x if c[0] != d]) for d in days}; worst = max(v[3] for v in drop.values())
    print("VERDICT:", "more than the moment foretells" if a <= P and worst <= .05 else "more, but it hangs on one day" if a <= P else "less than the moment foretells" if b <= P else "no difference shown", f"| largest chance without a day {worst:.4f} | upper limit {hi:+.3f}")
    print("Day by day: calls, seen, foretold")
    with open(HERE / "days.csv", "w", newline="") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow(["day", "calls", "seen", "foretold"])
        for k, d in enumerate(days): row = [d, sum(c[0] == d for c in x), f"{n * s[k]:+.3f}", f"{n * f[k]:+.3f}"]; w.writerow(row); print("  ", *row)
    print("WITHOUT A VOTE"); go = lambda name, *args, **more: line(name, cases(T, C, *args, **more))
    line("as T-4386: against the moments 15 to 54 min away", [(T[n].day, T[n].net(t), [[v] for v in around(T[n], t)]) for n, t, _ in C if T[n].state[t] != BEFORE and len(around(T[n], t)) >= 5])
    go("the same 12 minutes BEFORE the call (18 to 6 min before)", lambda r, t: r.net(t, -18, -6))
    go("leaves the surface 6 to 12 min after the call", Tag.leaves)
    for lo, hi in ((0, 6), (6, 12), (12, 18)): go(f"net way from {lo} to {hi} min", lambda r, t: r.net(t, lo, hi))
    go("only calls at the surface or coming up", keep=lambda r, t, a: r.state[t] in (REST, RISING))
    go("no ship's test from an hour before to 18 min after", keep=lambda r, t, a: not r.sound[max(t - HOUR, 0):t + TO].any())
    go("with a ship's test in the hour before", keep=lambda r, t, a: r.loud[t])
    go("exposure left out of the match (T-4413 as it stands)", exposure=False)
    go("alike moments of the same tag only, three or more", least=3, own=True)
    go("in a long rest only moments of like age (within x1.5)", tight=True)
    go("without the marks 'coda?'", keep=lambda r, t, a: round(a, 3) not in r.doubt)
    line("first calls after 10 min without one", cases(T, calls(T, 10), quiet=10))
    line("every call the same weight, not every day", [(str(i), *c[1:]) for i, c in enumerate(x)])


if __name__ == "__main__":
    T = ready(load(sys.argv[2])); job = sys.argv[1]
    if job == "rehearse": rehearse(T, int(sys.argv[3]) if len(sys.argv) > 3 else 400)
    else: {"blind": blind, "future": future, "score": score}[job](T)
