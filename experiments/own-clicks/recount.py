#!/usr/bin/env python3
"""A second count of all four rules from the tables. Written from the words of plan.md, in plain Python without any library.

    python3 recount.py calls.csv others.csv made-gulf.csv made-pacific.csv slow-gulf.csv slow-pacific.csv
"""
import csv, itertools, random, sys

DRAWS = 2000


def middle(v): s = sorted(v); return (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2


def numbers(text): return [float(x) for x in text.split()]


def rows(path):
    with open(path) as f: return list(csv.DictReader(f))


# W01. All times in ms
def opening(g):
    """Nine clicks; the first eight gaps 15 ms or more, the first two 230 ms at most. The middle of the first six, or of the six after the larger one of the first two if that is 100 ms or more, is 30 to 60 ms."""
    if len(g) < 8 or min(g[:8]) < 15 or max(g[0], g[1]) > 230: return None
    larger = 0 if g[0] >= g[1] else 1
    pace = middle(g[larger + 1:larger + 7]) if g[larger] >= 100 else middle(g[:6])
    return pace if 30 <= pace <= 60 else None


def wide(g):
    """number of gaps up to and with the first one of 100 ms or more, from the gap that ends at click nine on"""
    for i, x in enumerate(g):
        if i >= 7 and x >= 100: return i + 1


def word(g):
    if opening(g) is None: return "not eligible"
    k = wide(g)
    return "no forecast" if k is None else "right" if len(g) - k <= 2 else "wrong"


def filled(g):
    """Every hole filled with as many clicks as the pace asks for. A hole: a gap 1.6 times as wide or more as the pace before it and as the pace after it. Pace: the lower middle one of the four gaps on that side, of two at least."""
    g = list(g); lower = lambda v: sorted(v)[(len(v) - 1) // 2]; i = 0
    while i < len(g):
        before, after = g[max(0, i - 4):i], g[i + 1:i + 5]
        if len(before) > 1 and len(after) > 1 and g[i] >= 1.6 * max(lower(before), lower(after)):
            parts = max(2, round(2 * g[i] / (lower(before) + lower(after)))); g[i:i + 1] = [g[i] / parts] * parts; i = 0
        else: i += 1
    return g


def split(g, places):
    """the gaps with a click put in at every place (ms since the first click)"""
    t = [0.]
    for x in g: t.append(t[-1] + x)
    t = sorted(t + places); return [b - a for a, b in zip(t, t[1:])]


def judged(g, hidden=()):
    """one word if every way to read the call agrees, else open"""
    seen = set()
    for n in range(len(hidden[:3]) + 1):
        for some in itertools.combinations(hidden[:3], n): r = split(g, list(some)); seen |= {word(r), word(filled(r))}
    return seen.pop() if len(seen) == 1 else "open"


# counting
def beside(calls, longest=25):
    """For every forecast the share of up to three calls of the encounter that had not slowed at that click and end within two clicks. Calls: encounter, gaps. Returns encounter, right or not, share, forecast after a jump or not"""
    out = []
    for e, g in calls:
        k = wide(g)
        if k is None: continue
        time, near = sum(g[:k]), []
        for f, h in calls:
            if f != e or len(h) < k or len(h) + 1 > longest or any(x >= 100 for x in h[7:k]): continue
            late, pace = abs(sum(h[:k]) - time), abs(opening(h) - opening(g))
            if late <= 100 + 1e-6 and pace <= 10 + 1e-6: near.append((late + 4 * pace, len(h) - k <= 2))
        if near: near = sorted(near, key=lambda x: x[0])[:3]; out.append((e, len(g) - k <= 2, sum(x[1] for x in near) / len(near), jumps(g)))
    return out


def jumps(g): k = wide(g); return g[k - 1] >= 1.5 * middle(g[k - 5:k - 1])


def ends(v): v = sorted(x for x in v if x == x); return v[int(.025 * (len(v) - 1) + .5)], v[int(.975 * (len(v) - 1) + .5)]


def mean_limits(pairs, dice):
    """mean of the numbers, and its 95% limits when whole units are drawn again. Pairs: unit, number"""
    units = {}
    for u, x in pairs: units.setdefault(u, []).append(x)
    sums = [(sum(v), len(v)) for v in units.values()]; draw = []
    for _ in range(DRAWS): s = dice.choices(sums, k=len(sums)); draw.append(sum(a for a, _ in s) / sum(b for _, b in s))
    return sum(x for _, x in pairs) / len(pairs), draw


# misreading
def solve(M, y):
    """linear equations by elimination, None if they have no single answer"""
    n = len(y); A = [list(r) + [v] for r, v in zip(M, y)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i]))
        if abs(A[p][i]) < 1e-12: return None
        A[i], A[p] = A[p], A[i]
        for r in range(n):
            if r != i: q = A[r][i] / A[i][i]; A[r] = [a - q * b for a, b in zip(A[r], A[i])]
    return [A[i][n] / A[i][i] for i in range(n)]


def true_numbers(T, seen):
    """The numbers, none below zero, which sent through the table T (rows: as read, columns: in truth) come nearest to what was read, by least squares. All sets of columns are tried."""
    n = len(T[0]); best = None
    for m in range(n + 1):
        for some in itertools.combinations(range(n), m):
            x = [0.] * n
            if some:
                s = solve([[sum(r[a] * r[b] for r in T) for b in some] for a in some], [sum(r[a] * y for r, y in zip(T, seen)) for a in some])
                if s is None or min(s) < 0: continue
                for a, v in zip(some, s): x[a] = v
            miss = sum((sum(a * b for a, b in zip(r, x)) - y) ** 2 for r, y in zip(T, seen))
            if best is None or miss < best[0] - 1e-9: best = miss, x
    return best[1]


def put_right(real, made, states, tell, dice, draws=DRAWS):
    """real: encounter, state as read. made: number, true state, state as read or None. tell: what is asked of the true numbers"""
    def table(M):
        T, n = [[0.] * states for _ in range(states)], [0] * states
        for many, true, seen in M:
            n[true] += many
            if seen is not None: T[seen][true] += many
        return [[x / max(1, k) for x, k in zip(r, n)] for r in T]
    E, D = {}, {}
    for e, s in real: E.setdefault(e, [0] * states)[s] += 1
    for number, true, seen in made: D.setdefault(number, []).append((1, true, seen))
    E, D = list(E.values()), list(D.values()); total = lambda V: [sum(v) for v in zip(*V)]; o = []
    for _ in range(draws): o.append(tell(true_numbers(table([m for d in dice.choices(D, k=len(D)) for m in d]), total(dice.choices(E, k=len(E))))))
    return tell(true_numbers(table([m for d in D for m in d]), total(E))), o


def share(a, b): return a / (a + b) if a + b > 0 else float("nan")


def main(calls, others, *made):
    dice, out, C, O = random.Random(26), {}, rows(calls), {(o["file"], o["start"]): o for o in rows(others)}; M = [r for f in made for r in rows(f)]; odd = []
    for r in C:
        r["g"], r["h"] = numbers(r["gaps_ms"]), numbers(O[r["file"], r["start"]]["second_gaps_ms"]); w = judged(r["g"], [float(x.split(":")[1]) for x in r["hidden"].split()]), judged(r["h"])
        if w != (r["place"], r["second"]): odd.append((r["file"], r["start"], w, r["place"], r["second"]))
        r["words"] = w
    print(f"{len(C)} calls. The words of W01 are other ones than in the table in {len(odd)}", *odd[:10], sep="\n   " if odd else "")
    loud = lambda r: r["found"] == "1" and float(r["level"]) >= 22; words = "right", "wrong", "no forecast"
    for sea in ("gulf", "pacific"):
        Q = [r for r in C if r["sea"] == sea]; first = [r for r in M if r["sea"] == sea and r["slow"] == "0"] if M and "slow" in M[0] else [r for f in made if "slow" not in f for r in rows(f) if r["sea"] == sea]
        for i, name in enumerate(("place", "second")):
            g = lambda r: r["h"] if i else r["g"]; c = [r["words"][i] for r in Q]; print(f"\n{sea}, {'the second reader' if i else 'the caller clicks'}: " + ", ".join(f"{w} {c.count(w)}" for w in (*words, "open", "not eligible")))
            T = beside([(r["encounter"], g(r)) for r in Q if opening(g(r))]); lot = beside([("", numbers(r["second_gaps_ms" if i else "gaps_ms"])) for r in first if r["order"] == "lot" and loud(r) and opening(numbers(r["second_gaps_ms" if i else "gaps_ms"]))])
            if len({t[0] for t in T}) > 1:
                m, a = mean_limits([(t[0], t[1] - t[2]) for t in T], dice); n, b = mean_limits([(k, t[1] - t[2]) for k, t in enumerate(lot)], dice)
                print(f"   rule 1: right {sum(t[1] for t in T)} of {len(T)}, expected {sum(t[2] for t in T):.1f}, more by {m:+.3f} ({ends(a)[0]:+.3f} to {ends(a)[1]:+.3f}); made-up calls drawn by lot {n:+.3f}; higher by {m - n:+.3f} ({ends([x - y for x, y in zip(a, b)])[0]:+.3f} to {ends([x - y for x, y in zip(a, b)])[1]:+.3f})")
            else: print("   rule 1: too few to compare")
            real = [(r["encounter"], words.index(r["words"][i])) for r in Q if r["words"][i] in words]; N = [(r["number"], words.index(r["truth"]), words.index(r[name]) if loud(r) and r[name] in words else None) for r in first if r["order"] != "lot" and r["truth"] in words]
            p, o = put_right(real, N, 3, lambda x: share(x[0], x[1]), dice); print(f"   rule 2: right {share(c.count('right'), c.count('wrong')):.3f} as read, {p:.3f} put right ({ends(o)[0]:.3f} to {ends(o)[1]:.3f})")
    L = [r for f in made if "slow" not in f for r in rows(f) if loud(r)]; m, a = mean_limits([((r["sea"], r["number"]), 100. * ((r["place_end"] == "right") - (r["voice_end"] == "right"))) for r in L], dice)
    print(f"\nrule 3: {len(L)} made-up calls, last click found in {100 * sum(r['place_end'] == 'right' for r in L) / len(L):.1f} of 100 with the ground's word, in {100 * sum(r['voice_end'] == 'right' for r in L) / len(L):.1f} by the voice alone, more by {m:+.1f} ({ends(a)[0]:+.1f} to {ends(a)[1]:+.1f})")
    state = lambda w, g: 4 if w == "no forecast" else None if w not in words else 2 * (not jumps(g)) + (w == "wrong")
    for i, name in enumerate(("place", "second")):
        real = [((r["sea"], r["encounter"]), state(r["words"][i], r["h"] if i else r["g"])) for r in C]; real = [x for x in real if x[1] is not None]; n = [sum(s == k for _, s in real) for k in range(5)]
        N = [((r["sea"], r["number"]), state(r["truth"], numbers(r["gaps_true_ms"])), state(r[name], numbers(r["second_gaps_ms" if i else "gaps_ms"])) if loud(r) else None) for r in M if r["order"] != "lot" and r["truth"] in words]
        E = {}; [E.setdefault(e, [0] * 5).__setitem__(s, E.setdefault(e, [0] * 5)[s] + 1) for e, s in real]; E = list(E.values()); d = lambda x: share(x[0], x[1]) - share(x[2], x[3]); o = [d([sum(v) for v in zip(*dice.choices(E, k=len(E)))]) for _ in range(DRAWS)]
        p, q = put_right(real, [(k[0] + k[1], a, b) for k, a, b in N], 5, d, dice, 400); print(f"rule 4, {'the second reader' if i else 'the caller clicks'}: after a jump {n[0]} of {n[0] + n[1]}, without one {n[2]} of {n[2] + n[3]}, difference {d(n):+.3f} ({ends(o)[0]:+.3f} to {ends(o)[1]:+.3f}), put right {p:+.3f} ({ends(q)[0]:+.3f} to {ends(q)[1]:+.3f})")


if __name__ == "__main__": main(*sys.argv[1:])
