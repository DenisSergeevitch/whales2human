#!/usr/bin/env python3
"""How much of the further calling is left after a slow end? 1: as much as after an end at full pace. 0: nothing, the slow end is a full stop every time.

    python3 score.py ROWS.csv PAIRS.csv [LAID.csv]        ROWS.csv and PAIRS.csv come from near.py, LAID.csv from laid.py

**Rows whose end is sure.** Left out are rows with another row that begins less than .6 s before or after their end, and rows after whose end the second reader of T-3250 hears three clicks or more. They may not have ended.
**Own rows.** Every row near a row counts by how much its voice is like the voice of that row: 0 if it is as alike as other whales are (the low mark), 1 if it is as alike as the row is to itself.
**Every row is its own yardstick.** The own rows in the 10 s after it stand against the own rows in the 10 s before it. How loud it is, how clear its voice is and how much its whale was calling at the time weighs on both alike.
**What is left** = (after / before for slow ends) / (after / before for ends at full pace). Each of the four is a mean over the encounters, and an encounter has the same weight in all four. The 95% range comes from drawing whole encounters by lot,
and its arms are made longer for few or uneven encounters by the rule of T-2716 (../day-intervals/cover.py).
**Two low marks.** One from rows of a stretch that are minutes apart, one from rows that sound at the same time. The answer has to be the same with both.
**A longer breath.** If fewer own rows come within 10 s, but not fewer from 10 to 20 s after the row, the whale may only wait longer. The checks are printed first. If one fails, no answer is worked out."""
import collections, csv, functools, pathlib, sys
import numpy as np

sys.path.append(str(pathlib.Path(__file__).resolve().parent.parent / "day-intervals")); import cover
NEAR, LATE = 10., 20.                                                # s: how far we look before and after the row; until when we look a second time after it
HALF, DRAWS, MORE = .5, 10000, 3                                     # the line; draws; clicks of the second reader after which an end is not sure
SAME, STEADY, ABOVE, PAIRS, WORTH = 95., .5, .3, 100, 5.             # what the checks ask for: % of the rows as in the table; likeness of the two halves of a row; that likeness less each low mark; pairs for each low mark; equal encounters


def load(path):
    """the rows of near.py that came out as in the table, and the words of all of them"""
    o, T = [], collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(path)):
        T[r["sea"]][r["table"]] += 1
        if r["table"] != "same": continue
        near = {k: np.array([[float(x) for x in q.split(":")] for q in r[k].split(";") if q]).reshape(-1, 3) for k in ("before", "after")}
        o.append(dict(r, clicks=int(r["clicks"]), level=float(r["level"]), clear=float(r["clear"]), room=float(r["room"]), back=float(r["room_before"]), ended=r["soon"] == "0" and int(r["goes_on"]) < MORE, place=(r["sea"], r["deployment"], r["encounter"]), **near))
    return o, T


def marks(path, sea):
    """likeness of two rows minutes apart and of two halves of one row, in parts of what each voice has with itself; and how many pairs"""
    G = collections.defaultdict(list); [G[r["what"]].append([float(r[k]) for k in ("alike", "clear_1", "clear_2")]) for r in csv.DictReader(open(path)) if r["sea"] == sea]; f = lambda v: np.array(v)[:, 0].sum() / np.sqrt(np.array(v)[:, 1] * np.array(v)[:, 2]).sum(); return {k: (f(v), len(v)) for k, v in G.items()}


def own(r, side, low, first=0., last=NEAR):
    """the likeness of the rows on that side of the row, first to last s away from it, above what other whales would have"""
    q = r[side]; q = q[(q[:, 0] >= first) & (q[:, 0] <= last)]; return float((q[:, 1] - low * np.sqrt(r["clear"] * q[:, 2])).sum())


def many(r, side): return float((r[side][:, 0] <= NEAR).sum())


@functools.lru_cache(None)
def longer(W): return float(cover.factor(np.array(W)))


def left(A, B, after, before, rng, draws=DRAWS):
    """what is left for rows A (slow ends) against rows B (ends at full pace): value, range, rows A and B in encounters that hold both, these encounters, how many equal ones they are worth, by how much the arms were made longer"""
    P = collections.defaultdict(lambda: np.zeros(6))
    for j, R in ((0, A), (3, B)):
        for r in R: P[r["place"]][j:j + 3] += after(r), before(r), 1
    P = np.array([p for p in P.values() if p[2] and p[5]])
    if not len(P): return None
    n, m = P[:, 2], P[:, 5]; w = n * m / (n + m); D = np.c_[P[:, 0] / n, P[:, 1] / n, P[:, 3] / m, P[:, 4] / m] * w[:, None]; W = np.sort(w)[::-1]; worth = W.sum() ** 2 / (W ** 2).sum()

    def f(S): a, b, c, d = S.T; good = (b > 0) & (c > 0) & (d > 0); return np.where(good, a * d / np.where(good, b * c, 1), np.nan)
    x = float(f(D.sum(0)[None])[0])
    if draws < 2 or len(P) < 3: return x, np.nan, np.nan, int(n.sum()), int(m.sum()), len(P), worth, 1.
    lo, hi = np.nanpercentile(f(rng.multinomial(len(P), np.ones(len(P)) / len(P), draws) @ D), [2.5, 97.5]); c = longer(tuple(np.round(W / W[0], 3))); return x, x + c * (lo - x), x + c * (hi - x), int(n.sum()), int(m.sum()), len(P), worth, c


def word(main, late):
    """the answer from two ranges (low end, high end): own rows .6 to 10 s after the row, and 10 to 20 s after it"""
    if not np.isfinite([*main, *late]).all() or main[0] <= HALF <= main[1]: return "OPEN"
    if main[1] >= 1: return "NO SIGN OF A FULL STOP"
    if late[1] >= 1: return "FEWER ROWS AT FIRST: finished, or only a longer pause"
    return "A FULL STOP, at least half of the time" if main[1] < HALF else "SOMETIMES A FULL STOP"


def two(slow, pace, low, rng, draws=DRAWS):
    """the two counts that make the answer, with one low mark"""
    far = lambda V: [r for r in V if r["room"] >= LATE]; before = lambda r: own(r, "before", low); return left(slow, pace, lambda r: own(r, "after", low), before, rng, draws), left(far(slow), far(pace), lambda r: own(r, "after", low, NEAR, LATE), before, rng, draws)


def tell(name, v):
    if v is None: return print(f"  {name:62s} nothing to compare")
    print(f"  {name:62s} left {v[0]:.2f}" + (f" ({v[1]:.2f} to {v[2]:.2f})" if v[6] >= WORTH else ", too few encounters for a range") + f" | {v[3]} and {v[4]} rows, {v[5]} encounters worth {v[6]:.1f}" + (f", arms x{v[7]:.2f}" if v[6] >= WORTH else ""))


def main(rows, pairs, laid=None):
    R, T = load(rows); rng = np.random.default_rng(20261230)
    for sea in ("gulf", "pacific"):
        Q = [r for r in R if r["sea"] == sea]
        if not Q: continue
        t = T[sea]; n = sum(t.values()); M = marks(pairs, sea); K = {k: [r for r in Q if r["kind"] == k] for k in ("slow", "pace", "between", "went_on", "open")}; E = {k: [r for r in v if r["ended"]] for k, v in K.items()}; slow, pace = E["slow"], E["pace"]
        print(f"\n{sea.upper()}: {n} rows in the table of T-3250, " + ", ".join(f"{t[k]} {k}" for k in ("same", "differs", "missing", "edge", "unread"))); print("  kinds of end, in brackets those that are sure: " + ", ".join(f"{k} {len(K[k])} ({len(E[k])})" for k in K))
        share = 100 * t["same"] / (n - t["edge"] - t["unread"]); low, other = M["minutes"], M.get("together", (np.nan, 0)); high = M.get("halves", (np.nan, 0)); worth = left(slow, pace, lambda r: 1., lambda r: 1., rng, 1); worth = worth[6] if worth else 0.; C = []
        C.append(share >= SAME); print(f"  check 1: {share:.1f}% of the rows that we read and that do not lie at an edge came out the same ({SAME:.0f} asked for): {'holds' if C[-1] else 'FAILS'}")
        C.append(bool(high[0] >= STEADY and high[0] - max(low[0], other[0]) >= ABOVE and min(low[1], other[1]) >= PAIRS)); print(f"  check 2: likeness of the two halves of one row {high[0]:.2f} ({high[1]} pairs), of rows minutes apart {low[0]:.2f} ({low[1]}), of rows at the same time {other[0]:.2f} ({other[1]}); {STEADY} asked for, {ABOVE} more than the other two, and {PAIRS} pairs of these: {'holds' if C[-1] else 'FAILS'}")
        if laid: import laid as L; C.append(L.tell(laid, pairs, sea))
        C.append(worth >= WORTH); print(f"  check 4: the encounters with both kinds of end are worth {worth:.1f} equal ones ({WORTH:.0f} asked for): {'holds' if C[-1] else 'FAILS'}")
        words = []
        for name, mark in (("low mark from rows minutes apart", low[0]), ("low mark from rows at the same time", other[0])):
            if not all(C): break
            v, late = two(slow, pace, mark, rng); words.append(word(v[1:3], late[1:3])); print(f"  THE ANSWER, {name} ({mark:.2f}): {words[-1]}"); tell("  own rows, 10 s after against 10 s before", v); tell("  own rows, 10 to 20 s after against 10 s before", late)
        print("  -> " + ("NO ANSWER, a check fails" if not all(C) else words[0] if words[0] == words[1] else "OPEN, it hangs on the low mark")); low = low[0]; usual = np.sqrt(np.concatenate([r["after"][:, 2] for r in Q])).mean(); root = lambda r: np.sqrt(r["clear"])
        per = lambda V, side, a=0., b=NEAR: sum(own(r, side, low, a, b) for r in V) / max(1e-9, sum(map(root, V))) / usual / (1 - low); print("  beside it, with the first mark:")
        for k, name in (("slow", "slow ends"), ("pace", "ends at full pace"), ("between", "in between"), ("went_on", "went on after the wide gap")):
            if E[k]: print(f"  {name:27s} own rows in the 10 s before {per(E[k], 'before'):.2f}, in the 10 s after {per(E[k], 'after'):.2f} | rows of anybody before {np.mean([many(r, 'before') for r in E[k]]):.2f}, after {np.mean([many(r, 'after') for r in E[k]]):.2f}")
        after, before = (lambda r: own(r, "after", low)), (lambda r: own(r, "before", low)); show = lambda name, A, B, a=after, b=before: tell(name, left(A, B, a, b, rng)); show("own rows after the row, by themselves", slow, pace, b=root); show("own rows before the row, by themselves", slow, pace, before, root)
        for s in (3., 5., 20., 30.): show(f"{s:.0f} s after against 10 s before", [r for r in slow if r["room"] >= s], [r for r in pace if r["room"] >= s], lambda r: own(r, "after", low, 0, s))
        for s in (5., 20., 30.): show(f"10 s after against {s:.0f} s before", [r for r in slow if r["back"] >= s], [r for r in pace if r["back"] >= s], b=lambda r: own(r, "before", low, 0, s))
        show("rows whose end is not sure left in", K["slow"], K["pace"]); show("against rows that slowed less than W01 asks", slow, E["between"]); show("against all rows about which W01 says nothing", slow, pace + E["between"]); show("rows that went on after the wide gap, for slow ends", E["went_on"], pace)
        for name, f in (("rows of 9 to 15 clicks", lambda r: r["clicks"] < 16), ("rows of 16 clicks or more", lambda r: r["clicks"] >= 16), ("under 28 dB", lambda r: r["level"] < 28), ("28 dB or more", lambda r: r["level"] >= 28)): show(name, [r for r in slow if f(r)], [r for r in pace if f(r)])
        rest = lambda r, side: many(r, side) - own(r, side, low) / max(.2, root(r)) / usual / (1 - low); show("rows of anybody", slow, pace, lambda r: many(r, "after"), lambda r: many(r, "before")); show("rows of other voices", slow, pace, lambda r: rest(r, "after"), lambda r: rest(r, "before"))
        C = collections.Counter(r["place"] for r in slow); one = {}
        for e, _ in C.most_common(20):
            u = left([r for r in slow if r["place"] != e], [r for r in pace if r["place"] != e], after, before, rng, 1)
            if u: one[e] = u[0]
        if one: a, b = min(one, key=one.get), max(one, key=one.get); print(f"  without any one of the {len(one)} encounters with most slow ends: {one[a]:.2f} (without {a[1]} {a[2]}) to {one[b]:.2f} (without {b[1]} {b[2]})")


if __name__ == "__main__": main(*sys.argv[1:4])
