#!/usr/bin/env python3
"""The counts of plan.md that have no vote. Works on the tables only, no sound.

    python3 side_turn.py FOLDER calls.csv [calls.csv ...] [OPENED]     FOLDER: known or new, with the tables of all calls. OPENED: a csv with the calls (column "call") whose sound was opened before for other questions
"""
import csv, pathlib, sys, time
from collections import Counter
import numpy as np
import turn as T
from score import heard, key, load

FULL = T.FROM, T.TO


def value(r, m, how=lambda P, n, k: T.net(P[k, 2])): P = r["pieces"]; k = (P[:, 0] > m + T.FROM) & (P[:, 0] <= m + T.TO); return how(P, r["lines"], k)
def utc(t): return time.strftime("%Y%m%d", time.gmtime(float(t)))       # the date of the call itself, not of the file it stands in: a file can run past midnight
def there(r, m): return m - 1140 >= -T.BEFORE and m + T.TO <= T.LONG - T.BEFORE and T.whole(r, m - 1140., m + T.TO)


def table(E, how=None, at=0., others=T.OTHERS):
    """As turn.table, for any way to count and any moment at(r) in place of the call"""
    o = {}
    for r in E:
        c = at(r) if callable(at) else at; v = (lambda m: value(r, m)) if how is None else (lambda m: value(r, m, how))
        if c is None or not there(r, c): continue
        M = [m for m in others if there(r, c + m)]
        if len(M) >= T.LEAST: o[r["encounter"]] = v(c), np.array([v(c + m) for m in M]), np.array(M)
    return o


def once(P, n, k):
    """Every line once: its middle way"""
    return T.net(np.array([np.median(P[k & (n == i), 2]) for i in np.unique(n[k])]))


def two_less(P, n, k):
    """Without the two lines that sink longest and what lies near the first of them"""
    for _ in range(2):
        s = {i: int(((n == i) & k & (P[:, 2] >= T.SLOPE - 1e-6)).sum()) for i in np.unique(n[k])}; b = max(s, key=lambda i: (s[i], -i), default=None)
        if b is None or not s[b]: break
        k = k & (n != b)
    return T.net(P[k, 2])


def pooled(A):
    """Every day once: the values of all encounters of a day, moment by moment"""
    D = {}
    for c, (v, o, m) in A.items(): D.setdefault(DAY[c], []).append((v, dict(zip(m, o))))
    out = {}
    for d, V in D.items(): M = sorted(set.intersection(*(set(q) for _, q in V))); out[d] = np.mean([v for v, _ in V]), np.array([np.mean([q[m] for _, q in V]) for m in M]), np.array(M)
    return {d: x for d, x in out.items() if len(x[1]) >= T.LEAST}


def main(folder, tables, opened):
    global DAY
    E = T.read(folder); C = {}
    for f in tables: C.update({key(r): r for r in load(f)})
    S = {}
    for r in C.values(): S.setdefault(r["deployment"], []).append(r["clock"])
    S = {d: np.sort(np.array(v)) for d, v in S.items()}; DAY = {r["encounter"]: r["deployment"] + utc(r["clock"]) for r in E}; near = {r["encounter"]: np.array([t - float(r["clock"]) for t in S[r["deployment"]] if abs(t - float(r["clock"])) < 7200]) for r in E}; A = table(E); sub = lambda k: {c: v for c, v in A.items() if k(c)}; by = {r["encounter"]: r for r in E}
    print(f"{folder}: {len(E)} encounters, {len(A)} count\n"); T.tell("the count of the plan", A); T.tell("every line once", table(E, once)); T.tell("without the two longest sinking lines", table(E, two_less)); T.tell("every day once", pooled(A))
    heavy = sorted(A, key=lambda c: -(A[c][0] - A[c][1].mean()))[:5]; T.tell("without the five encounters that weigh most", sub(lambda c: c not in heavy))
    if opened: O = {r["call"] for r in csv.DictReader(open(opened))}; T.tell("without sound opened before for other questions", sub(lambda c: by[c]["call"] not in O))
    dist = lambda c, m: np.abs(near[c] - m).min() if len(near[c]) else 9e9
    T.tell("against moments with no call within 15 minutes", {c: (v, o[k], m[k]) for c, (v, o, m) in A.items() for k in [np.array([dist(c, x) > 900 for x in m])] if k.sum()})
    quiet = {}
    for c, (v, o, m) in A.items():
        n = lambda x: by[c]["clicks"][int((x + T.BEFORE - 120) // 30):int((x + T.BEFORE + 60) // 30)].sum(); a = n(0); k = np.array([a / 1.25 - 20 <= n(x) <= 1.25 * a + 20 for x in m])
        if k.any(): quiet[c] = v, o[k], m[k]
    T.tell("against moments with as many clicks in the three minutes around", quiet)
    def bout(c):
        t = np.sort(near[c]); i = int(np.abs(t).argmin()); a = b = i
        while a and t[a] - t[a - 1] <= 600: a -= 1
        while b + 1 < len(t) and t[b + 1] - t[b] <= 600: b += 1
        return t[b] - t[a]
    T.tell("after short exchanges of calls, up to 5 minutes", sub(lambda c: bout(c) <= 300)); T.tell("after longer ones", sub(lambda c: bout(c) > 300)); T.tell("callers whose own echo is heard, so deep themselves", sub(lambda c: heard(C[by[c]["call"]]))); T.tell("callers without an echo of their own", sub(lambda c: not heard(C[by[c]["call"]])))
    alike = {}
    for r in E:
        c = r["encounter"]; q = [t for t in near[c] if abs(t) <= 1200] or [0.]; f = lambda m: [value(r, t + m) for t in q if there(r, t + m)]; v = f(0); M = [m for m in T.OTHERS if f(m)]
        if v and len(M) >= T.LEAST: alike[c] = np.mean(v), np.array([np.mean(f(m)) for m in M]), np.array(M)
    T.tell("all calls within 20 minutes alike, moved together", alike)
    def after_gap(r):
        """The marks of the table (seconds from the call) with half an hour before them without a mark. A mark is a group of clicks that the program took for a call. The table does not say that nobody called in that half hour."""
        n = np.sort(near[r["encounter"]]); return [t for t in n if there(r, t) and not ((n < t - 1e-3) & (n >= t - 1800)).any()]
    eye = {r["call"]: r["eye"] for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent / "looks.csv"))}; name = {(r["deployment"], round(r["clock"], 1)): c for c, r in C.items()}; G = {r["encounter"]: after_gap(r) for r in E}
    said = lambda r, t: eye.get(name[r["deployment"], round(float(r["clock"]) + t, 1)], "not looked at"); one = Counter(said(r, G[r["encounter"]][0]) for r in E if G[r["encounter"]]); al = Counter(said(r, t) for r in E for t in G[r["encounter"]])
    print(f"marks after half an hour or more without a mark, chosen afterwards from the table inside the encounters that count: {sum(al.values())}, by the eye {dict(al)}; the first of each encounter: {sum(one.values())}, {dict(one)}")
    T.tell("the first such mark of each encounter", table(E, at=lambda r: next(iter(G[r["encounter"]]), None))); T.tell("the same without those that the eye struck out", table([r for r in E if G[r["encounter"]] and said(r, G[r["encounter"]][0]) != "not"], at=lambda r: G[r["encounter"]][0]))
    every = {}
    for r in E:
        t_ = G[r["encounter"]]; f = lambda m: [value(r, t + m) for t in t_ if there(r, t + m)]; M = [m for m in T.OTHERS if t_ and f(m)]
        if len(M) >= T.LEAST: every[r["encounter"]] = np.mean(f(0)), np.array([np.mean(f(m)) for m in M]), np.array(M)
    T.tell(f"all {sum(al.values())} such marks, as the plan said, the mean of each encounter", every); M = np.arange(-2880, 3241, 180)
    print("\nnet way in steps of 3 minutes, minutes from the call (hundredths)"); step = lambda r, m: T.net(r["pieces"][(r["pieces"][:, 0] > m) & (r["pieces"][:, 0] <= m + 180), 2]); print("  " + " ".join(f"{m // 60}:{100 * np.mean([step(r, m) for r in E if r['encounter'] in A]):+.0f}" for m in M)); print("lines in steps of 3 minutes\n  " + " ".join(f"{m // 60}:{np.mean([((r['pieces'][:, 0] > m) & (r['pieces'][:, 0] <= m + 180)).sum() for r in E if r['encounter'] in A]):.1f}" for m in M))
    print("whales that leave the surface in steps of 3 minutes\n  " + " ".join(f"{m // 60}:{sum(int(((r['leave'] > m) & (r['leave'] <= m + 180)).sum()) for r in E if r['encounter'] in A)}" for m in M))


if __name__ == "__main__":
    a = sys.argv[2:]; o = [f for f in a if "opened" in pathlib.Path(f).name]; main(sys.argv[1], [f for f in a if f not in o], o[0] if o else None)
