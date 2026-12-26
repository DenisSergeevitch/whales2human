"""POST HOC, written 26 December 2026 after the result and an independent review. Nothing here has a vote.

Usage: python3 -I experiments/arrive-leave/posthoc.py RETAG_CSV S06_DIR

The plan, score.py, windows.py and check.py stay as they were; this program imports score.py and windows.py
and answers what the review asked:
 1 where every own coda of the table went, stage by stage
 2 own coda types by unit, tag and third (which types do units share?)
 3 whether the gate could have been passed at all by a type of 15 codas made only while quiet
 4 bouts, and whether one bout holds both states
 5 what rule 12 does when a tie is perfect
 6 how deep the "long stays" go, and which dives a record end cut off
 7 the gate when only eligible seconds are shifted
 8 the all-callers run when one copy of a coda heard by two tags is kept
 9 how often a sign rule on 8 tags is met by chance
10 how many quiet-only codas the gate would have needed, with the null computed anew (added after a second review)
"""
import collections
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score as sc  # noqa: E402
import windows as wd  # noqa: E402

RETAG, FOLDER = sys.argv[1], sys.argv[2]
NAMES = {-1.0: "quiet", 0.0: "middle", 1.0: "active"}


def arrays(codas):
    return (np.array([c["type"] for c in codas]), np.array([c["unit"] for c in codas]), np.array([c["tag"] for c in codas]))


def gate(stays, codas, seed=0):
    """Rule 11 as in score.py: T*, log OR and p from 2,000 draws."""
    types, unit, _ = arrays(codas)
    dev = unit == wd.DEV_UNIT
    T, v, av = sc.pick(sc.states_for(stays, codas), types, dev)
    ids = {c["stay"] for c in codas if c["unit"] == wd.DEV_UNIT}
    rng = np.random.default_rng(seed)
    n = 0
    for _ in range(sc.DRAWS):
        sh = {s["id"]: 0 for s in stays}
        sh.update(sc.draw_shifts([s for s in stays if s["id"] in ids], rng))
        n += sc.pick(sc.states_for(stays, codas, sh), types, dev)[2] >= av - 1e-12
    return T, v, (1 + n) / (sc.DRAWS + 1)


stays, codas, _ = sc.build(RETAG, FOLDER)
types, unit, tag = arrays(codas)
st = sc.states_for(stays, codas)
scored = np.abs(st) == 1
dev = unit == wd.DEV_UNIT

# ---------------------------------------------------------------- 1
print("1. WHERE THE OWN CODAS WENT")
calls = wd.read_codas(RETAG)
dup = wd.doubles(calls)
records = {t: sc.tag_record(FOLDER, t) for t in sorted(calls)}
why = collections.defaultdict(collections.Counter)
for t in calls:
    if records[t] is None:
        why[t]["no S06 record"] += len(calls[t])
        continue
    fs, zs, _ = records[t]
    dives = wd.cycle(fs, zs)
    S = wd.stays(fs, zs, dives)
    for i, x in enumerate(calls[t]):
        if (t, i) in dup:
            k = "credited to two wearers"
        elif x[0] * fs >= len(zs):
            k = "after the repaired end of the record"
        elif any(a / fs <= x[0] < b / fs for a, b in dives):
            k = "inside a foraging dive"
        else:
            a, b = [(a, b) for a, b, _, _ in S if a <= x[0] < b][0]
            k = ("in a stay shorter than 30 min" if b - a < sc.LONG else "in a long stay" if any(y["tag"] == t for y in stays)
                 else f"in a long stay without one eligible second ({t})")
        why[t][k] += 1
total = collections.Counter()
for t in why:
    total.update(why[t])
print(f"own codas in the table: {sum(total.values())} on {len(why)} tags")
for k, n in total.most_common():
    print(f"  {k}: {n}")
since = np.array([c["since"] for c in codas])
ne = np.isnan(st)
print(f"of the {len(codas)} in long stays:")
for lab, m in (("Unit A", dev), ("test units", ~dev), ("all", dev | ~dev)):
    print(f"  {lab}: {m.sum()} = {np.sum(m & scored)} scored (active {np.sum(m & (st == 1))}, quiet {np.sum(m & (st == -1))}) + {np.sum(m & (st == 0))} middle third"
          f" + {np.sum(m & ne)} not eligible ({np.sum(m & ne & (since < 61))} in the first minute of the stay, {np.sum(m & ne & (since >= 61))} deeper than 20 m); scored share {np.sum(m & scored) / m.sum():.0%}")

# ---------------------------------------------------------------- 2
print("\n2. OWN CODA TYPES IN LONG STAYS, eligible seconds (20 m or shallower): active / middle / quiet")
elig = ~ne
for t in sorted(set(tag), key=lambda t: (unit[tag == t][0], t)):
    m = (tag == t) & elig
    name = codas[int(np.flatnonzero(tag == t)[0])]["name"]
    cells = [f"{T} {np.sum(m & (types == T) & (st == 1))}/{np.sum(m & (types == T) & (st == 0))}/{np.sum(m & (types == T) & (st == -1))}"
             for T, _ in collections.Counter(types[m]).most_common()]
    print(f"  {unit[tag == t][0]:2} {t:5} {name:8} {m.sum():4} codas, {len(cells)} types: " + (", ".join(cells) or "-"))
print("own codas in long stays at seconds that are not eligible, by tag:")
for t in sorted(set(tag[ne]), key=lambda t: (unit[tag == t][0], t)):
    print(f"  {unit[tag == t][0]:2} {t:5} " + ", ".join(f"{T} {n}" for T, n in collections.Counter(types[(tag == t) & ne]).most_common()))
print("types on eligible seconds in more than one unit (codas per unit):")
for T in sorted(set(types[elig]), key=lambda T: -np.sum(elig & (types == T))):
    u = collections.Counter(unit[elig & (types == T)])
    if len(u) > 1:
        a = {k: int(np.sum(scored & (types == T) & (unit == k))) for k in sorted(u)}
        print(f"  {T:6} " + ", ".join(f"{k} {u[k]} ({a[k]} scored)" for k in sorted(u)))
sc.HALVES = True
hs, hc, _ = sc.build(RETAG, FOLDER)
sc.HALVES = False
hst = sc.states_for(hs, hc)
ht, hu, htag = arrays(hc)
print("`10i` when activity is cut in halves, active / quiet: " + ", ".join(
    f"{t} {np.sum((htag == t) & (ht == '10i') & (hst == 1))}/{np.sum((htag == t) & (ht == '10i') & (hst == -1))}" for t in sorted(set(htag[ht == "10i"]))))
m = (tag == "061b") & (types == "10i")
print(f"ATWOOD's own `10i` in the long stay: {m.sum()} = active {np.sum(m & (st == 1))}, middle {np.sum(m & (st == 0))}, quiet {np.sum(m & (st == -1))}, not eligible {np.sum(m & ne)}")
wd.ANY = True
anycalls = wd.read_codas(RETAG)
wd.ANY = False
own4 = collections.Counter(x[3] for t in calls for x in calls[t] if x[1] == "4R2" and x[0] * records[t][0] < len(records[t][1]))
print(f"`4R2` on sw061b: {sum(x[1] == '4R2' for x in anycalls['061b'])} of all callers, {sum(x[1] == '4R2' for x in calls['061b'])} of them the wearer's own;"
      f" own `4R2` in the table by wearer, up to the repaired end of each record: " + ", ".join(f"{k} {n}" for k, n in own4.most_common()))

# ---------------------------------------------------------------- 3
print("\n3. COULD THE GATE BE PASSED BY A QUIET-ONLY TYPE OF 15 CODAS?")
sid = {c["stay"] for c in codas if c["tag"] == "061b"}
assert len(sid) == 1
sid = sid.pop()
L = stays[sid]["L"]
sub = [c for c in codas if c["stay"] == sid]
stypes = np.array([c["type"] for c in sub])
alltrue = np.ones(len(sub), bool)
T, v, av = sc.pick(sc.states_for(stays, sub), stypes, alltrue)
null = np.array([sc.pick(sc.states_for(stays, sub, {sid: s}), stypes, alltrue)[2] for s in range(sc.SHIFT_EDGE, L - sc.SHIFT_EDGE + 1)])
q95 = np.quantile(null, .95)
nA, nQ = int(np.sum(dev & (st == 1))), int(np.sum(dev & (st == -1)))
print(f"all {len(null)} allowed shifts of ATWOOD's stay (L = {L} s): observed |log OR| {av:.3f} ({T}), share at or above it {np.mean(null >= av - 1e-12):.3f}, 95th percentile {q95:.3f}")
print(f"with {nA} active and {nQ} quiet codas, a type with 0 active and 15 quiet codas reaches |log OR| {abs(sc.logor(0, 15, nA, nQ - 15)):.3f} and no more: "
      "0 of 15 is already complete separation in that direction. For how many codas would do, see 10.")

# ---------------------------------------------------------------- 4
print("\n4. BOUTS of active or quiet own codas (a new bout after a gap of more than 300 s)")
bouts = []
for i in sorted(np.flatnonzero(scored), key=lambda i: (codas[i]["stay"], codas[i]["t"])):
    c = codas[i]
    if bouts and bouts[-1][-1]["stay"] == c["stay"] and c["idx"] - bouts[-1][-1]["idx"] <= 300:
        bouts[-1].append(dict(c, s=st[i]))
    else:
        bouts.append([dict(c, s=st[i])])
for lab, f in (("Unit A", lambda u: u == wd.DEV_UNIT), ("test units", lambda u: u != wd.DEV_UNIT)):
    B = [b for b in bouts if f(b[0]["unit"])]
    print(f"  {lab}: {len(B)} bouts, {sum(len({c['s'] for c in b}) == 2 for b in B)} with both active and quiet codas; "
          + "; ".join(f"{b[0]['tag']} {sum(c['s'] == 1 for c in b)}/{sum(c['s'] == -1 for c in b)}" for b in B) + " (active/quiet)")
print("  quiet `10i` codas per Unit A bout: " + ", ".join(str(sum(c["type"] == "10i" for c in b)) for b in bouts if b[0]["unit"] == wd.DEV_UNIT))

# ---------------------------------------------------------------- 5
print("\n5. RULE 12 WHEN THE TIE IS PERFECT (made-up codas on four tags, no whale data)")


def made_up(moved):
    s, ty, tg = [], [], []
    for k in range(4):
        s += [-1.0] * 10 + [1.0] * 10 + [-1.0] * 10
        ty += ["T"] * 10 + ["other"] * 20
        tg += [f"tag{k}"] * 30
    if moved:
        s[0] = 1.0
    return np.array(s), np.array(ty), np.array(tg)


for moved, lab in ((False, "T 0 active / 10 quiet on each tag"), (True, "the same with one T coda moved to active")):
    s, ty, tg = made_up(moved)
    x = -sc.mh(s, ty, tg, np.ones(len(s), bool), "T")
    print(f"  {lab}: MH log OR in the quiet direction {x:+.3f}; `obs > 0` is {bool(x > 0)}")
print("  so score.py would have printed FAILED for a perfect tie, and it drops the most extreme null draws as undefined. No effect here: the gate failed first.")

# ---------------------------------------------------------------- 6
print("\n6. HOW DEEP THE LONG STAYS WITH OWN CODAS GO")
for s in stays:
    here = [i for i, c in enumerate(codas) if c["stay"] == s["id"]]
    if not here:
        continue
    fs, zs, _ = records[s["tag"]]
    a, b = int(round(s["a"] * fs)), int(round(s["b"] * fs))
    z = zs[a:b]
    cut = [zs[p:q].max() for p, q in zip(*[np.flatnonzero(np.diff(np.r_[0, (zs > wd.SURF).astype(int), 0]) == k) for k in (1, -1)])
           if (p == 0 or q == len(zs)) and zs[p:q].max() >= wd.FORAGE and p >= a and q <= b]
    print(f"  {s['tag']:5} {(s['b'] - s['a']) / 60:4.0f} min, deepest {z.max():4.0f} m, {np.sum(z > 20) / fs:5.0f} s below 20 m, {np.sum(z > 100) / fs:5.0f} s below 100 m, "
          f"{len(here)} own codas, {np.sum(scored[here])} scored" + (f"; dive cut off by the record end, {max(cut):.0f} m seen" if cut else ""))

# ---------------------------------------------------------------- 7
print("\n7. GATE WHEN ONLY THE ELIGIBLE SECONDS ARE SHIFTED (the same codas in every shift)")
state = stays[sid]["state"]
es = np.flatnonzero(~np.isnan(state))
pos = {int(k): j for j, k in enumerate(es)}
keep = [c for c in sub if c["idx"] in pos]
ktypes = np.array([c["type"] for c in keep])
kpos = np.array([pos[c["idx"]] for c in keep])
E = len(es)
ones = np.ones(len(keep), bool)
kn = np.array([sc.pick(state[es][(kpos + s) % E], ktypes, ones)[2] for s in range(sc.SHIFT_EDGE, E - sc.SHIFT_EDGE + 1)])
print(f"  {len(keep)} codas, {E} eligible seconds, {len(kn)} shifts: share at or above {av:.3f} = {np.mean(kn >= av - 1e-12):.3f}")

# ---------------------------------------------------------------- 8
print("\n8. ALL CALLERS, WHEN ONE COPY OF A CODA HEARD BY TWO TAGS IS KEPT")
wd.ANY = True
both = wd.doubles(anycalls)
print(f"  score.py --any drops both copies: {len(both)} rows, {sum(t == '061b' for t, _ in both)} of them on 061b; left on 119a in its long stay: ", end="")
real = wd.doubles
s0, c0, _ = sc.build(RETAG, FOLDER)
print(f"{sum(c['tag'] == '119a' for c in c0)} codas of all callers, against {np.sum(tag == '119a')} of the wearer alone")


def one_copy(first):
    """Drop only the copy on the tag that comes later in the order `first`."""
    def f(calls_):
        d = real(calls_)
        days = collections.defaultdict(set)
        for t, _ in d:
            days[t[:-1]].add(t)
        return {(t, i) for t, i in d if t != sorted(days[t[:-1]], reverse=not first)[0]}
    return f


for lab, f in (("both copies dropped, as run", real), ("copy on the first tag of the day kept", one_copy(True)), ("copy on the last tag of the day kept", one_copy(False)),
               ("nothing dropped", lambda c: set())):
    wd.doubles = f
    s1, c1, n1 = sc.build(RETAG, FOLDER)
    T1, v1, p1 = gate(s1, c1)
    print(f"  {lab}: {n1} rows dropped, {len(c1)} codas in long stays, T* {T1}, log OR {v1:+.3f}, gate p {p1:.4f}")
wd.doubles, wd.ANY = real, False

# ---------------------------------------------------------------- 9
print("\n9. SIGN RULE ON 8 TAGS, chance of at least k of 8 with a fair coin")
print("  " + ", ".join(f"k={k} {sum(math.comb(8, j) for j in range(k, 9)) / 256:.3f}" for k in (6, 7, 8)))

# --------------------------------------------------------------- 10
print("\n10. HOW MANY QUIET-ONLY `10i` WOULD HAVE PASSED THE GATE? (made-up labels on ATWOOD's own codas)")
print("  Quiet `1+1+3` codas are renamed `10i` until n quiet codas carry the name; times and activity stay. The null over all allowed shifts is computed anew each time,")
print("  because it takes the largest value over types and widens when `10i` has more codas. Renamed codas: one run in time, at every possible place, or drawn at random (20 draws).")
idx = np.array([c["idx"] for c in sub])
shifts = np.arange(sc.SHIFT_EDGE, L - sc.SHIFT_EDGE + 1)
M = state[(idx[None, :] + shifts[:, None]) % L]
now = state[idx]


def top(S, ty):
    """Rule 10 for many draws at once: largest |log OR| over types with >= 10 codas in active + quiet, per row of S."""
    A, Q = (S == 1).astype(float), (S == -1).astype(float)
    a, q = A.sum(1), Q.sum(1)
    best = np.zeros(len(S))
    for T in sorted(set(ty)):
        aT, qT = A[:, ty == T].sum(1), Q[:, ty == T].sum(1)
        best = np.maximum(best, np.where(aT + qT >= sc.MIN_DEV, np.abs(sc.logor(aT, qT, a - aT, q - qT)), 0))
    return best


assert np.allclose(top(M, stypes), null)
order = np.argsort([c["t"] for c in sub])
free = np.array([i for i in order if now[i] == -1 and stypes[i] == "1+1+3"])


def planted_p(rows):
    ty = stypes.copy()
    ty[rows] = "10i"
    assert np.sum((ty == "10i") & (now == 1)) == 0
    return np.mean(top(M, ty) >= top(now[None, :], ty)[0] - 1e-12)


rng = np.random.default_rng(0)
for n in (15, 20, 25, 32, 35, 40, 45, 50, 55, 60):
    k = n - 15
    runs = np.array([planted_p(free[i:i + k]) for i in range(len(free) - k + 1)]) if k else np.array([planted_p(free[:0])])
    rand = np.array([planted_p(rng.choice(free, k, replace=False)) for _ in range(20)]) if k else runs
    print(f"  n={n}: in one run, p {runs.min():.3f} / {np.median(runs):.3f} / {runs.max():.3f} (smallest / median / largest), below .05 at {np.sum(runs < .05)} of {len(runs)} places;"
          f" at random, p {rand.min():.3f} / {np.median(rand):.3f} / {rand.max():.3f}, below .05 in {np.sum(rand < .05)} of {len(rand)}")
