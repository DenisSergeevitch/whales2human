#!/usr/bin/env python3
"""The same count by a second program, written from the text of plan.md. It shares no code with pace.py and starts from the clicks that pace.py keeps.

    python3 second.py FOLDER          the listeners of every call against listeners.csv, and the count at the places without a call
    python3 second.py FOLDER score    also the calls themselves, against rows.csv (only after pace.py score)

FOLDER as for pace.py. Needs numpy.
"""
import collections, csv, math, multiprocessing, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def lines(path):
    with open(path, newline="", encoding="utf-8-sig") as f: return list(csv.DictReader(f))


def call_clicks():
    """Times of the clicks of all calls that are known, by recorder and file."""
    out = collections.defaultdict(list); seen = set()
    for name in "whole", "calls":
        for r in lines(HERE.parent / "gulf-mended/gulf-fast-start" / f"{name}.csv"):
            key = r["deployment"], r["file"], round(float(r["start"]), 4)
            if key in seen: continue
            seen.add(key); now = float(r["start"]); out[key[:2]].append(now)
            for gap in r["gaps"].split(): now += float(gap) / 1000; out[key[:2]].append(now)
    return out


def other_pulses(shape):
    """Rule 3: up to two more pulses of a click, 55% of its height or more, 30 samples or more from the first and from each other."""
    h = np.abs(shape.astype(float)); far = np.abs(np.arange(len(h)) - 48) >= 30; far[:10] = False; far[400:] = False; out = []
    for _ in range(2):
        if not far.any(): break
        k = int(np.argmax(np.where(far, h, -1)))
        if h[k] < .55 * 127: break
        out.append(k - 48); far &= np.abs(np.arange(len(h)) - k) >= 30
    return out


def cosine(A, B, d):
    """Likeness of the clicks A and B, row by row, with B shifted by d samples."""
    a, b = max(10, 10 - d), min(400, 400 - d); x, y = A[:, a:b], B[:, a + d:b + d]; return (x * y).sum(1) / np.sqrt((x * x).sum(1) * (y * y).sum(1) + 1e-9)


def likeness(W, I, J):
    A, B = W[I], W[J]; best = np.max([cosine(A, B, d) for d in range(-6, 7)], axis=0); P = [other_pulses(w) for w in W]
    for q in np.flatnonzero(best < .72):
        for centre in P[J[q]] + [-x for x in P[I[q]]]:
            for d in range(centre - 3, centre + 4):
                v = cosine(A[q:q + 1], B[q:q + 1], d)[0]
                if v > best[q] + .08: best[q] = v
    return best


def best_row(n, I, J, step, gain, start=None, last=None):
    """The chain of steps with the highest worth: gains of its steps less 200 x (change of ln step) squared. A chain begins anywhere, or at click `start` after the step `last`."""
    into, out = [[] for _ in range(n)], [[] for _ in range(n)]
    for z in range(len(I)): into[J[z]].append(z); out[I[z]].append(z)
    worth, before = np.full(len(I), -np.inf), np.full(len(I), -1); log = np.log(step)
    for c in range(n):
        if not out[c]: continue
        z = np.array(out[c]); top, who = (np.zeros(len(z)) if start is None else -200 * (log[z] - math.log(last)) ** 2 if c == start else np.full(len(z), -np.inf)), np.full(len(z), -1)
        if into[c]:
            r = np.array(into[c]); m = worth[r][:, None] - 200 * (log[z][None] - log[r][:, None]) ** 2; k = m.argmax(0); v = m[k, np.arange(len(z))]; better = v > top; top, who = np.where(better, v, top), np.where(better, r[k], who)
        worth[z] = gain[z] + top; before[z] = who
    x = int(np.argmax(worth)); total, clicks, steps = worth[x], [J[x]], []
    while x >= 0: clicks.append(I[x]); steps.append(step[x]); x = before[x]
    return total, clicks[::-1], np.array(steps[::-1])


def listen(t, s, W, first, last):
    """Rules 4 to 6: pace of each listener before the call and its change after it (None if it is lost)."""
    keep = (t >= first - 15) & (t <= last + 16); t, s, W = t[keep], s[keep], W[keep].astype(float); n = len(t); a, b = np.triu_indices(n, 1); gap = t[b] - t[a]; q = (gap >= .3) & (gap <= 4) & (np.abs(s[a] - s[b]) <= 9); a, b, gap = a[q], b[q], gap[q]
    if not len(a): return []
    like = likeness(W, a, b); I, J, step, gain = (np.concatenate(x) for x in zip(*[(a, b, gap / k, 10 * (like - .45) - 3 * (k - 1)) for k in (1, 2)])); q = (step >= .3) & (step <= 2); I, J, step, gain = I[q], J[q], step[q], gain[q]
    used, found = np.zeros(n, bool), []
    while True:
        q = np.flatnonzero(~used[I] & ~used[J] & (t[J] < first - .02))
        if not len(q): break
        total, clicks, steps = best_row(n, I[q], J[q], step[q], gain[q])
        if total <= 3: break
        used[clicks] = True
        if total >= 20 and len(steps) >= 6 and np.std(np.diff(np.log(steps))) <= .1 and first - t[clicks[-1]] <= 2: found.append((clicks, steps))
    out = []
    for clicks, steps in found:
        end = clicks[-1]; q = np.flatnonzero((~used[I] | (I == end)) & ~used[J] & (I >= end)); pace, change = float(np.median(np.log(steps))), None
        if len(q):
            total, on, more = best_row(n, I[q], J[q], step[q], gain[q], end, steps[-1])
            if total >= 20:
                used[on] = True; u = t[on]; k = (u[:-1] >= last + 1) & (u[1:] <= last + 16)
                if k.sum() >= 6: change = float(np.median(np.log(more[k]))) - pace
        out.append((len(steps), pace, change))
    return out


def sound(folder, r, what):
    """Clicks around a call or around its place without one, less those of known calls; and the first and last click of the call, or the same moments there."""
    name = f"{r['deployment']}_{r['call']}"; parts = [np.load(pathlib.Path(folder) / f"{name}.{p}.npz") for p in (["cut", "after"] if what == "call" else ["cut"])]; t, s, W = (np.concatenate([p[k] for p in parts]) for k in "tsw"); first, last = float(r["first"]), float(r["last"]); back = 0. if what != "none" else last - first + 16
    if what == "who": k = t < first - .02; t, s, W = t[k], s[k], W[k]
    known = np.array(CALLS[r["deployment"], r["call"].split("@")[0]]) - back; k = np.array([np.min(np.abs(known - x)) > .004 for x in t], bool) if len(t) else np.zeros(0, bool); return t[k], s[k].astype(float), W[k], first - back, last - back


def place(a):
    """a: folder, call, where, and by how many dB all clicks behind it are taken to be fainter (rule 8a)."""
    folder, r, what, less = a; t, s, W, first, last = sound(folder, r, what); s = s - less * (t > last); k = (s >= 18) | (t <= last); return listen(t[k], s[k], W[k], first, last)


def left(a):
    """Rule 8a: ln of the clicks behind over those before, one added to each, with 0, .5, 1 ... 12 dB less."""
    t, s, _, first, last = sound(*a); n = ((t >= first - 15) & (t < first - .02)).sum(); u = s[(t >= last + 1) & (t <= last + 16)]; return [math.log(((u >= 18 + x / 2).sum() + 1) / (n + 1)) for x in range(25)]


CALLS = call_clicks()


def of_call(x): v = [min(.06, max(-.06, c)) for _, _, c in x if c is not None]; return sum(v) / len(v) if v else None


def total(v, e):
    """Mean over the calls, and the chance of one as high if the sum of every encounter kept or changed its sign by lot. Without a single number: none, and 1."""
    S = collections.defaultdict(float); n = sum(x is not None for x in v)
    if not n: return math.nan, 0, 1.
    for x, u in zip(v, e): S[u] += x or 0.
    S = np.array([x for x in S.values() if x]); lots = np.random.default_rng(1).integers(0, 2, (100_000, len(S))) * 2 - 1; return S.sum() / n, n, float((lots @ S >= S.sum() - 1e-12).mean())


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or "--help" in sys.argv or sys.argv[2:] not in ([], ["score"]): raise SystemExit(__doc__)
    R = lines(HERE / "calls.csv"); L = lines(HERE / "listeners.csv"); with_one = {(r["deployment"], r["call"]) for r in L}; e = [r["encounter"] for r in R]
    with multiprocessing.Pool(8) as pool:
        who = pool.map(place, [(sys.argv[1], r, "who", 0) for r in R], 4); mine = [(r["deployment"], r["call"], n, f"{math.exp(p):.4f}") for r, x in zip(R, who) for n, p, _ in x]; theirs = [(r["deployment"], r["call"], int(r["steps"]), r["pace_s"]) for r in L]; same = sum((collections.Counter(mine) & collections.Counter(theirs)).values()); print(f"listeners when the calls begin: {len(mine)} here, {len(theirs)} in listeners.csv, {same} the same")
        none = pool.map(place, [(sys.argv[1], r, "none", 0) for r in R], 4); b = [of_call(x) for x in none]; m, n, p = total(b, e); print(f"places without a call: {sum(map(len, none))} listeners; mean change {100 * m:+.3f} in 100 (ln) at {n} calls, chance {p:.4f}")
        if sys.argv[2:]:
            Q = [r for r in R if (r["deployment"], r["call"]) in with_one]; got = {(r["deployment"], r["call"]): x for r, x in zip(Q, pool.map(place, [(sys.argv[1], r, "call", 0) for r in Q], 4))}; a = [of_call(got.get((r["deployment"], r["call"]), [])) for r in R]; m2, n2, p2 = total(a, e); print(f"after the calls: {sum(map(len, got.values()))} listeners; mean change {100 * m2:+.3f} in 100 (ln) at {n2} calls, chance {p2:.4f}")
            d = [(x or 0.) / n2 - (y or 0.) / n for x, y in zip(a, b)]; m3, _, p3 = total(d, e); print(f"the first less the second: {100 * (m2 - m):+.3f}, chance {p3:.4f}")
            here, there = (np.mean(pool.map(left, [(sys.argv[1], r, w) for r in Q], 4), 0) for w in ("call", "none")); x = int(np.argmin(np.abs(there - here[0]))) / 2 if here[0] < there[0] else 0; print(f"clicks behind over before, mean ln: {here[0]:+.3f} at the calls, {there[0]:+.3f} without a call, {there[int(2 * x)]:+.3f} there with {x:g} dB less")
            fewer = pool.map(place, [(sys.argv[1], r, "none", x) for r in R], 4) if x else none; c = [of_call(y) for y in fewer]; m4, n4, p4 = total(c, e); d = [(y or 0.) / n2 - (z or 0.) / n4 for y, z in zip(a, c)]; print(f"places with as many clicks missing: mean change {100 * m4:+.3f} at {n4} calls, chance {p4:.4f}; the calls less these: {100 * (m2 - m4):+.3f}, chance {total(d, e)[2]:.4f}")
            one = {(r["deployment"], r["call"], w, i): (n, c) for r, w, x in [(r, "call", got.get((r["deployment"], r["call"]), [])) for r in R] + [(r, "none", x) for r, x in zip(R, none)] + [(r, "fewer", x) for r, x in zip(R, fewer)] for i, (n, _, c) in enumerate(x)}; two = {(r["deployment"], r["call"], r["place"], int(r["listener"])): (int(r["steps"]), float(r["change"]) if r["change"] else None) for r in lines(HERE / "rows.csv") if r["listener"] and r["place"] in ("call", "none", "fewer")}
            alike = lambda x, y: x[0] == y[0] and (x[1] is None) == (y[1] is None) and (x[1] is None or abs(x[1] - y[1]) < 1e-4); print(f"rows: {len(one)} here, {len(two)} in rows.csv, {sum(k in two and alike(v, two[k]) for k, v in one.items())} the same (steps, and the change to within .0001)")
