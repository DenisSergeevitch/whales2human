"""Counted after the reading, so none of it has a say in the answer of the plan. Rules and names as in ends.py.

python3 after.py CLALL CALLS BUZZES SW17_196A > after.txt     (half a minute; writes dots.csv for the picture, too)"""
import csv
import sys
from functools import cache as once
from pathlib import Path

import numpy as np

import ends as E

E.factor = once(E.factor)                                            # it depends on the number of whales alone
table, folder, buzzes, azores = sys.argv[1:5]
names = {k: sea for sea, days in E.NEW.items() for k in days}
cache = list(E.lists(table))
E.lists = lambda _: iter(cache)
full, _ = E.gather(table, True)
new, _ = E.voters({k: full[k] for k in names})
norway, _ = E.voters({k: v for k, v in full.items() if k in E.READ})
dominica, _ = E.voters(E.dominica(buzzes))
one = E.finished([(g, E.pace(g)) for _, t in E.load("buzzes", "ending-without-listener", "buzzes.py").azores(Path(azores)) for g in [np.diff(t)] if E.pace(g) <= E.PACE])
talk, _ = E.calls(folder)
C, H = [E.whale(v) for v in talk.values()], {k: E.whale(v) for k, v in new.items()}


def number(x, form="{:.0f}"):
    return "{} ({} to {})".format(*(form.format(100 * v) for v in x))


def answer(name, calls, whales):
    a, out, where, d, t = E.judge(calls, whales)
    print(f"   {name:46s} {E.words(a, out)} | second question {where} | calls less buzzes {number(d['steady, one mistake forgiven in the buzzes'], '{:+.0f}')} | long gaps {number(t['long gaps'], '{:.1f}')}, split gaps {number(t['split gaps'], '{:.1f}')}")


print("1. One whale left out each time")
for k in H:
    answer("without " + k, C, [r for q, r in H.items() if q != k])

for part in E.ONE:                                                   # two tags on one whale, one after the other
    E.lists = lambda _, part=part: iter([q for q in cache if q[0] == part])
    v = E.gather(table, True)[0][E.ONE[part]]
    print(f"   {part} by itself: {len(E.finished(v))} finished ends in {len(v)} buzzes")
E.lists = lambda _: iter(cache)

print("\n2. The same click twice: marks less than 3 ms after the one before, inside the buzzes of the 13 whales")
for tag, t, z in cache:
    if E.ONE.get(tag, tag) not in new:
        continue
    g = np.diff(t)
    cut = np.flatnonzero(g >= E.SPLIT)
    n = [int((g[a:b] < .003).sum()) for a, b in zip(np.r_[0, cut[:-1] + 1], cut) if b - a + 1 >= E.BUZZ and g[b] >= E.SILENCE and E.pace(g[a:b]) <= E.PACE and np.nanmedian(z[a:b + 1]) >= E.DEEP]
    if sum(n):
        print(f"   {tag}: {sum(n)} in {sum(x > 0 for x in n)} of {len(n)} buzzes, middle one {1000 * np.median(g[g < .003]):.1f} ms after")


def first(t, limit):
    """Which marks stay if one that follows the last staying mark within the limit is taken out."""
    keep = np.ones(len(t), bool)
    for i in np.flatnonzero(np.diff(t) < limit) + 1:
        last = i - 1
        while not keep[last]:
            last -= 1
        keep[i] = t[i] - t[last] >= limit
    return keep


twice = {k: [g for g in v if g.min() < .003] for k, v in talk.items()}
print(f"   long calls: {sum((g < .003).sum() for v in twice.values() for g in v)} in {sum(map(len, twice.values()))} of {sum(map(len, talk.values()))} calls, of {' and '.join(' '.join(k) for k, v in twice.items() if v)}")
for limit in (.002, .003, .005, .008):
    kept = [(tag, t[keep], z[keep]) for tag, t, z in cache if E.ONE.get(tag, tag) in names for keep in [first(t, limit)]]
    E.lists = lambda _, kept=kept: iter(kept)
    again, _ = E.voters({k: v for k, v in E.gather(table, True)[0].items()})
    answer(f"without second marks up to {1000 * limit:.0f} ms, {len(again)} whales", C, [E.whale(v) for v in again.values()])
    if limit == .003:
        pairs = {k: [(g, np.diff(t[first(t, limit)])) for g in v for t in [np.r_[0, np.cumsum(g)]]] for k, v in talk.items()}
        clean = {k: [h for _, h in v if len(h) + 1 >= E.CALL and h[-1] >= E.LONG * E.pace(h)] for k, v in pairs.items()}
        gone = [k for k, v in clean.items() if len(v) < E.THREE]
        clean = [E.whale(v) for v in clean.values() if len(v) >= E.THREE]
        answer("   the calls cleaned in the same way", clean, [E.whale(v) for v in again.values()])
        print(f"      calls that turn steady or uneven by this: {sum(E.up(g).all() != E.up(h).all() for v in pairs.values() for g, h in v)}. Dates that lose their vote: {', '.join(' '.join(k) for k in gone)}. Steady calls in %, then: {number(E.span(np.array(clean), E.STEADY))} on {len(clean)} dates")
E.lists = lambda _: iter(cache)

print("\n3. Ends without any trace: none of the 2nd to 5th last gaps is 1.8 times its neighbours or longer, and no pair is split. Made-up lists: whales as steady as the calls, in the shape of buzzes")
rng = np.random.default_rng(1)
even = E.dressed(list(norway.values()) + list(dominica.values()), talk, rng)


def spoil(g, late=0, ms=0, lost=0, row=False, extra=0):
    """Mistakes in the last twelve clicks: a share marked some ms late, a share lost (alone or in a row), an extra click in a share of the gaps."""
    t = np.r_[0, np.cumsum(g)]
    last, keep = np.arange(len(t) - 12, len(t)), np.ones(len(t), bool)
    t[last] += ms / 1000 * (rng.random(12) < late)
    if row:
        deaf = rng.random() < lost
        for i in last:
            keep[i] = not deaf
            deaf = rng.random() >= .4 if deaf else rng.random() < lost * .4 / (1 - lost)
    else:
        keep[last] = rng.random(12) >= lost
    more = [t[i - 1] + rng.uniform(.25, .75) * (t[i] - t[i - 1]) for i in last if rng.random() < extra]
    return np.diff(np.sort(np.r_[t[keep], more]))


def made(**mistakes):
    out = []
    for v in even:
        q, v = [], [g[-40:] for g in v]
        while len(q) < 150:
            g = spoil(v[rng.integers(len(v))], **mistakes)
            if len(g) >= 9 and g[-1] >= E.LONG * E.pace(g) and g.max() < E.SPLIT and g.min() > 0:
                q.append(g)
        out.append(q)
    return out


print(f"   {'':64s} all ends: steady, forgiven | long, split gaps, deep steps, deeper than 24 ms | without any trace: share, steady, one mistake forgiven")
for name, groups in (("the 13 new whales", new.values()), ("long calls", talk.values()), ("made up, no mistakes", even),
                     ("   13% lost, two or three in a row", made(lost=.13, row=True)), ("   the same, and an extra click in every fiftieth gap", made(lost=.13, row=True, extra=.02)),
                     ("   30% lost, two or three in a row", made(lost=.3, row=True)), ("   an extra click in every fourth gap", made(extra=.25)), ("   both at once", made(lost=.3, row=True, extra=.25)), ("   one in five lost", made(lost=.2)),
                     ("   30% marked 8 ms late", made(late=.3, ms=8)), ("   30% marked 8 ms late and one in twenty lost", made(late=.3, ms=8, lost=.05)), ("   40% marked 8 ms late and one in ten lost", made(late=.4, ms=8, lost=.1)),
                     ("   30% marked 12 ms late", made(late=.3, ms=12)), ("   40% marked 12 ms late and one in twenty lost", made(late=.4, ms=12, lost=.05))):
    rows = []
    for v in groups:
        m = np.array([E.mark(g) for g in v])
        pure = ~(m[:, 5:9] > 0).any(1)
        rows.append(np.r_[m[:, [0, 1, 7, 8, 9]].mean(0), pure.mean(), m[pure, 0].mean(), m[pure, 1].mean(), np.mean([np.diff(g[-5:]).min() < -.024 for g in v])])
    print(f"   {name:64s} " + "{0:.0f}% {1:.0f}% | {2:.1f}% {3:.1f}% {4:.0f}% {8:.0f}% | {5:.0f}% {6:.0f}% {7:.0f}%".format(*(100 * np.mean(rows, 0))) + (" (range {:.0f} to {:.0f}; deeper than 24 ms {:.0f} to {:.0f})".format(*(100 * v for i in (7, 8) for v in E.span(np.array(rows), lambda z: z[..., i])[1:])) if name[:3] == "the" else ""))

print("\n   The middles of the buzzes, their second third: clicks out of 1,000 that lie 3 to 16 ms off their place, where the two gaps around them add up to two usual ones (to 10%)")


def middle(v, late=0, ms=0, lost=0):
    off = []
    for g, _ in v:
        g = g[len(g) // 3:2 * len(g) // 3]
        if late:
            t = np.r_[0, np.cumsum(g)]
            t = np.sort(t + ms / 1000 * (rng.random(len(t)) < late))
            g = np.diff(t[rng.random(len(t)) >= lost])
        off.append((np.abs(np.diff(g)) / 2)[np.abs((g[:-1] + g[1:]) / (2 * np.median(g)) - 1) < .1])
    off = np.concatenate(off)
    return 1000 * np.mean((off >= .003) & (off <= E.PULSE))


for name, mistakes in (("the 13 lists as they are", {}), ("with 40% marked 8 ms late and one in ten lost", dict(late=.4, ms=8, lost=.1)), ("with 40% marked 12 ms late and one in twenty lost", dict(late=.4, ms=12, lost=.05))):
    m = [middle(full[k], **mistakes) for k in new]
    print(f"   {name:64s} {min(m):.0f} to {max(m):.0f}")

print("\n4. Speed, and which calls")


def versus(name, calls, whales):
    c, h = np.array([E.whale(v) for v in calls]), np.array([E.whale(v) for v in whales])
    print(f"   {name:58s} {sum(map(len, calls))} calls on {len(c)} dates {100 * c.mean(0)[0]:.0f}% steady, {sum(map(len, whales))} buzzes of {len(h)} whales {100 * h.mean(0)[1]:.0f}% with one mistake forgiven, difference {number(E.less(E.span(c, E.STEADY), E.span(h, E.MENDED)), '{:+.0f}')}")


def those(by, test, least):
    return [q for q in ([g for g in v if test(E.pace(g))] for v in by.values()) if len(q) >= least]


quick = lambda p: p < .030
print(f"   usual gap under 30 ms: {sum(quick(E.pace(g)) for v in new.values() for g in v)} of {sum(map(len, new.values()))} buzzes and {sum(quick(E.pace(g)) for v in talk.values() for g in v)} of {sum(map(len, talk.values()))} calls, {sum(quick(E.pace(g)) for g in talk['S05', '2023-07-08'])} of these from one day")
versus("usual gap under 30 ms", those(talk, quick, 3), those(new, quick, 5))
versus("usual gap of 30 ms or more", those(talk, lambda p: p >= .030, 3), those(new, lambda p: p >= .030, 5))
print(f"      of these buzzes {sum(len(q) for k, v in new.items() if k.startswith('sw19') for q in [[g for g in v if E.pace(g) >= .030]] if len(q) >= 5)} are from whales off Norway")
halves = np.array([[np.mean([E.up(g).all() for g in v if (E.pace(g) >= np.median([E.pace(x) for x in v])) == slow]) for slow in (True, False)] for v in new.values()]).mean(0)
print(f"   inside the whales: slower half of the buzzes {100 * halves[0]:.0f}% steady, faster half {100 * halves[1]:.0f}%")
versus("only the Pacific calls", [v for (t, _), v in talk.items() if t == "S02"], list(new.values()))
versus("only the calls off Dominica", [v for (t, _), v in talk.items() if t != "S02"], list(new.values()))
for E.THREE in (1, 2):
    versus(f"dates with {E.THREE} finished call{'s' * (E.THREE > 1)} or more", list(E.calls(folder)[0].values()), list(new.values()))
E.THREE, E.CALL = 3, 9
short = {k: q for k, q in ((k, [g for g in v if len(g) + 1 < 16]) for k, v in E.calls(folder)[0].items()) if len(q) >= 3}
print(f"   shorter calls, 9 to 15 clicks: {sum(map(len, short.values()))} finished on {len(short)} dates with three or more, {100 * np.mean([E.up(g).all() for v in short.values() for g in v]):.0f}% steady, {sum(len(v) for (t, _), v in short.items() if t == 'S02')} of them from the Pacific")

print("\n5. How often each step goes up, fourth last to last | how far a gap near the end usually lies from its neighbours | the last gap against the fifth last")


def off(g):
    x = np.log(g[-6:])
    return np.median(np.abs(x[1:-1] - (x[:-2] + x[2:]) / 2))


for name, v in (("long calls", talk), ("the 13 new whales", new), ("old whales off Norway", norway), ("old whales off Dominica", dominica)):
    print(f"   {name:26s}", " ".join(f"{100 * z:3.0f}%" for z in np.mean([np.mean([E.up(g) for g in q], 0) for q in v.values()], 0)),
          f"| {100 * np.mean([np.median([off(g) for g in q]) for q in v.values()]):.0f}% | {np.mean([np.median([g[-1] / g[-5] for g in q]) for q in v.values()]):.1f} times")

every = [r[0] for r in H.values()] + [E.whale(v)[0] for v in (*norway.values(), *dominica.values(), one)]
print(f"\n6. Of all {len(every)} whales read so far, those with a vote and the one of S744A, {sum(z >= np.mean(C, 0)[0] for z in every)} ends its buzzes at least as steadily as the calls ({100 * np.mean(C, 0)[0]:.0f}%). Middle whale: {100 * np.median(every):.0f}%")

with open(E.HERE / "dots.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("group finished steady forgiven".split())
    for name, by in (("calls", talk), ("Norway 2005 to 2017", norway), ("Dominica", dominica), ("Azores 2017", {"": one})):
        for v in sorted(by.values(), key=lambda v: E.whale(v)[0]):
            w.writerow([name, len(v), sum(bool(E.up(g).all()) for g in v), sum(map(E.forgiven, v))])
