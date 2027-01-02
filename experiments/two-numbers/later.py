#!/usr/bin/env python3
"""Asked after the count, so nothing here has a vote (notes of 27 December in plan.md): python3 later.py > later.txt

It reads whales.csv, courses.csv, minutes.csv, beside.csv, earlier.csv, earlier_courses.csv, hours.csv, box_whales.csv and box_beside.csv in this folder. It takes about half a minute.

 1. The whale's own second pulse: how often does it stand in the window, and do the rules hold without it?
 2. The places, with only those whales whose first return comes 6.5 ms after the click or later
 3. On how many places does it hang?
 4. The box: which box stood where, and what did it give?
 5. The course of the echo: does it go with the place or with the box?
 6. Box RH405 at a third place, from hours read after the count. Are these whales at all, or ships?
 7. New and earlier recordings together, unit recorder
 8. Distance and depth of the whale   9. Just before the ground can answer   10. The angle taken out in other ways   11. A very simple second measure
12. Every recording far from the middle of its place   13. Tracks that could be one animal twice
14. The cut at 22 degrees: the delay that is followed, and the first return (asked in the review of T-3821)
"""
import csv, itertools, re, sys
from collections import Counter, defaultdict
import numpy as np
import course, gulf, region, rules
from rules import chance, column, enough, middles, rest

HERE = gulf.HERE; MAIN = ("all_db", "what comes back"), ("stretch", "the stretch"); MORE = MAIN + (("late_db", "late energy"), ("first_db", "first return alone")); LATE, DB, PART, STILL = 6.5, 5.5, .33, .03          # ms; far from the middle of its place: dB, share; a line that moves less keeps time like a machine
recordings = lambda S: len({r["recording"] for r in S}); level = lambda S, k: rest(S, column(S, k)) + np.median(column(S, k))


def count(S, k, y=None, tries=20000): p, _, v = middles(S, rest(S, column(S, k)) if y is None else y); return chance(*enough(p, v), tries)
def line(S, names=MORE, tries=20000): return ", ".join(f"{name} {count(S, k, tries=tries):.5f}" for k, name in names)


def table(S, unit="recording"):
    z = {k: middles(S, level(S, k), unit) for k, _ in MAIN}; p = np.array(z["all_db"][0]); rng = np.random.default_rng(5); out = {}
    for q in sorted(set(p)): out[q] = [(np.median(v := z[k][2][p == q]), *np.quantile(np.median(v[rng.integers(0, len(v), (5000, len(v)))], 1), [.025, .975])) for k, _ in MAIN] + [(p == q).sum(), sum(r["place"] == q for r in S)]
    return out


def show(S):
    for q, (a, b, n, w) in table(S).items(): print(f"   {q:9s} {n:3d} recordings {w:3d} whales   {a[0]:6.1f} dB ({a[1]:.1f} to {a[2]:.1f})   {b[0]:.2f} ({b[1]:.2f} to {b[2]:.2f})")


if __name__ == "__main__":
    R, Q = rules.load(HERE / "whales.csv"), rules.load(HERE / "earlier.csv"); B = {(r["recording"], int(r["whale"])): r for r in csv.DictReader(open(HERE / "beside.csv"))}
    for r in R: r.update({k: float(v) if v else np.nan for k, v in B[r["recording"], int(r["whale"])].items() if k not in ("recording", "whale")})
    box = {r["deployment"]: re.search(r"_(RH\d+)_", r["file"]).group(1) for r in csv.DictReader(open(HERE / "hours.csv"))}; own = [r for r in R if r["in_window"] >= 1 / 3]; S = [r for r in R if r["delay_ms"] >= LATE]
    print(f"1. THE WHALE'S OWN SECOND PULSE stands {np.quantile(column(R, 'pulse_ms'), .1):.1f} to {np.quantile(column(R, 'pulse_ms'), .9):.1f} ms after the click in 80 of 100 whales, {np.median(column(R, 'pulse_ms')):.1f} ms in the middle. In {len(own)} of {len(R)} whales it is in the window in a third of the minutes or more\nchance that the places differ, 20,000 lots, so .00005 is none of them")
    print(f"   all {len(R)} whales, {recordings(R)} recordings: {line(R)}"); T = [r for r in R if r["in_window"] < 1 / 3]; print(f"   without those {len(own)}: {len(T)} whales, {recordings(T)} recordings: {line(T)}")
    for x in (5.5, 6., 6.5, 7., 7.5): T = [r for r in R if r["delay_ms"] >= x]; print(f"   first return at {x} ms or later: {len(T)} whales, {recordings(T)} recordings: {line(T)}")
    print(f"\n2. THE PLACES with a first return at {LATE} ms or later, whales heard at {np.degrees(np.arcsin(LATE / (2e3 * 10 / 1500))):.0f} degrees or steeper, {np.median(column(S, 'angle')):.0f} in the middle. Angle taken out, in brackets the range of the middle if the recordings are drawn again"); show(S); print("   and with all whales of the count, " + f"{np.median(column(R, 'angle')):.0f} degrees in the middle:"); show(R)
    print("\n3. ON HOW MANY PLACES does it hang? Without")
    for name, A in (("all whales", R), (f"first return at {LATE} ms or later", S)):
        for away in (("S3 moved",), ("S9",), ("S3 moved", "S9")): T = [r for r in A if r["place"] not in away]; print(f"   {name}, without {' and '.join(away)}: {len(T)} whales, {recordings(T)} recordings: {line(T)}")
    pairs = sorted(set(r["place"] for r in R)); c = {q: [count([r for r in R if r["place"] not in q], k) for k, _ in MAIN] for q in itertools.combinations(pairs, 2)}
    for i, (_, name) in enumerate(MAIN): print(f"   any two places left out, {name}, the worst four: " + "; ".join(f"{' and '.join(q)} {c[q][i]:.4f}" for q in sorted(c, key=lambda q: -c[q][i])[:4]))
    print("\n4. THE BOX. Middle of the recordings of every recorder, angle taken out"); z = {k: middles(R, level(R, k)) for k, _ in MORE}; D = {r["recording"]: r["deployment"] for r in R}; d = np.array([D[u] for u in z["all_db"][1]]); P = np.array(z["all_db"][0])
    for q in sorted(set(d), key=lambda q: (box[q], q)): k = d == q; t = sorted(u.split("_")[-2] for u, j in zip(z["all_db"][1], k) if j); print(f"   box {box[q]}  {P[k][0]:9s} {k.sum():3d} recordings, {t[0]} to {t[-1]}   {np.median(z['all_db'][2][k]):6.1f} dB   {np.median(z['stretch'][2][k]):.2f}")
    print("\n5. THE COURSE OF THE ECHO, .35 to 2.5 m under the sea floor and .3 to 2.2 ms after the first return: mean likeness of two recordings (1 the same, 0 nothing in common)")
    for scale in ("metres", "time"):
        p, u, C = course.recordings(HERE / "whales.csv", HERE / "courses.csv", scale); e = np.array([D[x] for x in u]); b = np.array([box[x] for x in e]); i, j = np.triu_indices(len(p), 1); s = (C @ C.T)[i, j]; same = lambda a: a[i] == a[j]; print(f"   {scale:6s}: " + "; ".join(f"{name} {s[k].mean():+.3f} ({k.sum()} pairs)" for name, k in (("one recorder", same(e)), ("one place, two boxes", same(p) & ~same(b)), ("one box, two places", same(b) & ~same(p)), ("place and box differ", ~same(p) & ~same(b)))))
        for name, least in (("every recorder", 1), ("recorders with three recordings or more", 3)):
            E = [x for x in sorted(set(e)) if (e == x).sum() >= least]; M = np.array([course.norm(C[e == x].mean(0)) for x in E]); g = np.array([p[e == x][0] for x in E]); h = np.array([box[x] for x in E]); a, f = np.triu_indices(len(E), 1); v = (M @ M.T)[a, f]; rng = np.random.default_rng(1)
            for what, lab in (("place", g), ("box", h)):
                k = lab[a] == lab[f]; m = v[k].mean() - v[~k].mean(); lots = np.mean([(lambda o: v[lab[o][a] == lab[o][f]].mean() - v[lab[o][a] != lab[o][f]].mean())(rng.permutation(len(E))) >= m - 1e-12 for _ in range(8000)]); print(f"           {name}: mean courses of {k.sum()} pairs of recorders with one {what} are {v[k].mean():+.2f} alike, of the other {(~k).sum()} pairs {v[~k].mean():+.2f}, chance {lots:.4f}")
    ship = lambda r: r["line_moves"] < STILL or r["multiples"] > 0; A = rules.load(HERE / "box_whales.csv"); V = {(r["recording"], int(r["whale"])): r for r in csv.DictReader(open(HERE / "box_beside.csv"))}
    for r in A: r.update({k: float(v) if v else np.nan for k, v in V[r["recording"], int(r["whale"])].items() if k not in ("recording", "whale")})
    print(f"\n6. BOX RH405 AT A THIRD PLACE, from hours read after the count\n   WHALES OR SHIPS? A propeller keeps its beat: the delay of the line moves by less than {STILL:.0%} of itself, or other lines stand at whole multiples of it"); wild = [r for r in R if not ship(r)]
    for name, F in (("the test", R), ("the further hours", A)): print(f"   {name}: {len(F)} lines, delay of the middle one moves by {np.median(column(F, 'line_moves')):.0%}. Like a ship: {sum(map(ship, F))} ({sum(r['line_moves'] < STILL for r in F)} by a steady delay, {sum(r['multiples'] > 0 for r in F)} by multiples)")
    print(f"   the rules without the {len(R) - len(wild)} lines of the test that are like a ship: {len(wild)} whales, {recordings(wild)} recordings: {line(wild)}\n   every line of the further hours: " + "; ".join(f"{u.split('_', 3)[3]}: " + ", ".join(f"{r['surface_ms']:.0f} ms moves {r['line_moves']:.3f} {'like a ship' if ship(r) else 'not like one'} {r['all_db']:.0f}/{r['stretch']:.2f}{', own second pulse in the window' if r['in_window'] >= 1 / 3 and not ship(r) else ''}" for r in A if r["recording"] == u) for u in sorted({r["recording"] for r in A})))
    print(f"   THE BOX: recordings of RH405 dealt out by lot between S3 moved and S7, angle taken out by the curve of the test, {len(A)} lines in {recordings(A)} further hours, most of them ships")
    for name, late in (("all", 0.), (f"first return at {LATE} ms or later", LATE)):
        F = [r for r in R if r["delay_ms"] >= late]; W = F + [r for r in A if r["delay_ms"] >= late]; s = lambda V: np.sin(np.radians(column(V, "angle")))
        for k, title in MORE:
            X = lambda V: np.stack([np.ones(len(V)), s(V), s(V) ** 2], 1); fit = np.linalg.lstsq(X(F), column(F, k), rcond=None)[0]; p, u, v = middles(W, column(W, k) - X(W) @ fit + np.median(column(F, k))); dd = {r["recording"]: r["deployment"] for r in W}; q = np.array([dd[x] for x in u]); a, b = v[q == "dep03_s3"], v[q == "dep01_s7"]
            rng = np.random.default_rng(1); y = np.argsort(np.argsort(np.r_[a, b])); m = y[len(a):].mean(); lots = np.mean([rng.permutation(y)[len(a):].mean() <= m + 1e-12 for _ in range(20000)]); print(f"   {name}, {title}: at S3 moved {np.median(a):.2f} ({len(a)} recordings), at S7 {np.median(b):.2f} ({len(b)}: {' '.join(f'{x:.2f}' for x in sorted(b))}), chance that S7 is so low {lots:.4f}; box RH410 at S7 {np.median(v[(np.array(p) == 'S7') & (q != 'dep01_s7')]):.2f}")
    print("\n7. NEW AND EARLIER RECORDINGS TOGETHER, unit the recorder, middle of three recordings or more"); T = R + [dict(r, recording="earlier " + r["recording"]) for r in Q]
    for k, name in MORE: p, _, v = middles(T, level(T, k), "recorder"); p = np.array(p); print(f"   {name}: {len(v)} recorders at {len(set(p))} places, chance {chance(p, v):.4f}: " + ", ".join(f"{q} {' and '.join(f'{x:.2f}' if k == 'stretch' else f'{x:.1f}' for x in v[p == q])}" for q in sorted(set(p))))
    print("\n8. DISTANCE AND DEPTH OF THE WHALE from both echoes")
    for r in R: u = region.depth(r["recording"] + ".npz") - 10; a = np.sin(np.radians(r["angle"])); t = 1.5 * r["surface_ms"]; r["far"] = (4 * u * u - t * t) / (2 * t + 4 * u * a); r["deep"] = u - r["far"] * a; r["log_far"] = np.log10(max(r["far"], 50))
    print("   middle distance and depth: " + ", ".join(f"{q} {np.median([r['far'] for r in R if r['place'] == q]):.0f} and {np.median([r['deep'] for r in R if r['place'] == q]):.0f} m" for q in pairs))
    for out in (("angle", "log_far"), ("angle", "deep"), ("angle", "log_far", "deep", "noise_db", "loud", "copy_stretch", "nowhere_db")): print(f"   taken out: {', '.join(out)}: " + ", ".join(f"{name} {count(R, k, rest(R, column(R, k), out)):.5f}" for k, name in MAIN))
    print("\n9. JUST BEFORE THE GROUND CAN ANSWER")
    for k, x in (("before_30_db", 3.), ("before_36_db", 3.6)): T = [r for r in R if np.isfinite(r[k])]; print(f"   {x} ms earlier, {len(T)} whales: {np.median(column(T, k)):.1f} dB in the middle, where the ground gives {np.median(column(T, 'all_db')):.1f}; chance that the places differ {count(T, k):.4f}")
    print("\n10. THE ANGLE taken out in other ways")
    s = np.sin(np.radians(column(R, "angle"))); s = (s - s.mean()) / s.std(); a = column(R, "angle"); u = np.array([r["recording"] for r in R])
    for g in (1, 2, 3, 4, 5, 6): X = np.stack([s ** i for i in range(g + 1)], 1); print(f"   curve of degree {g}: " + ", ".join(f"{name} {count(R, k, (y := column(R, k)) - X @ np.linalg.lstsq(X, y, rcond=None)[0]):.5f}" for k, name in MORE))
    near = [(np.abs(a - x) <= 3) & (u != w) for x, w in zip(a, u)]; k5 = [i for i, m in enumerate(near) if m.sum() >= 5]; T = [R[i] for i in k5]; print(f"   each whale against the middle of all whales of other recordings within 3 degrees ({len(T)} whales): " + ", ".join(f"{name} {count(T, k, np.array([column(R, k)[i] - np.median(column(R, k)[near[i]]) for i in k5])):.5f}" for k, name in MORE))
    print("\n11. A VERY SIMPLE SECOND MEASURE"); [print(f"   {name}: chance {count(R, k):.5f}, with a first return at {LATE} ms or later {count(S, k):.5f}") for k, name in (("simple_db", "energy around the way"), ("simple_top", "share in the best .35 ms"))]
    print(f"\n12. EVERY RECORDING FAR FROM THE MIDDLE of its place, more than {DB} dB or {PART} (angle taken out). First return, delay of the own second pulse, share of minutes in the window, what comes back / stretch, minutes, score of every whale"); L = {k: level(R, k) for k, _ in MAIN}; G = defaultdict(list); [G[r["place"], r["recording"]].append(i) for i, r in enumerate(R)]; mid = {q: [np.median([np.median(L[k][i]) for (p, _), i in G.items() if p == q]) for k, _ in MAIN] for q in pairs}; why = Counter()
    for (q, u), i in sorted(G.items()):
        x = [np.median(L[k][i]) - m for (k, _), m in zip(MAIN, mid[q])]
        if abs(x[0]) <= DB and abs(x[1]) <= PART: continue
        A = [R[j] for j in i]; word = "own second pulse in the window" if np.mean([r["in_window"] >= 1 / 3 for r in A]) >= .5 else "nothing found on the way, below -35 dB" if np.median([r["all_db"] for r in A]) < -35 else "one whale only" if len(A) == 1 else "no reason seen"; why[word] += 1
        print(f"   {q:9s} {u[2:]:27s} {x[0]:+6.1f} dB {x[1]:+.2f}  {word:40s} " + "  ".join(f"[{r['delay_ms']:.1f} ms, pulse {r['pulse_ms']:.1f}, {r['in_window']:.1f}, {r['all_db']:.0f}/{r['stretch']:.2f}, {r['minutes']:.0f} min, {r['score']:.0f}]" for r in A))
    print(f"   {sum(why.values())} of {len(G)} recordings: " + ", ".join(f"{b} {a}" for a, b in why.most_common()))
    print("\n13. TRACKS THAT COULD BE ONE ANIMAL TWICE: one recording, minutes that touch, first returns within 8 of 100 of each other"); near = lambda a, b: a["recording"] == b["recording"] and abs(a["minute"] - b["minute"]) < (a["minutes"] + b["minutes"]) / 4 + 1 and abs(a["delay_ms"] / b["delay_ms"] - 1) < .08; B = []
    for r in sorted(R, key=lambda r: (r["recording"], r["minute"])):
        g = next((g for g in B if any(near(r, q) for q in g)), None); B.append([r]) if g is None else g.append(r)
    T = [g[0] | {k: float(np.mean([r[k] for r in g])) for k in ("angle", "all_db", "stretch", "late_db", "first_db")} for g in B]; print(f"   {len(R)} tracks, {len(T)} if these are one animal each. Each counted once: {line(T)}")
    print("\n14. THE CUT AT 22 DEGREES. It asks the delay that is followed, that of the strongest return (followed_ms). The numbers and the angle that is taken out begin at the first return (delay_ms), which can come earlier"); low = [r for r in R if r["angle"] < 22]; part = [1 - r["delay_ms"] / r["followed_ms"] for r in low]
    print(f"   followed delay: {min(r['followed_ms'] for r in R):.2f} ms or later in every whale. First return: {len(low)} of {len(R)} whales come below 22 degrees, {min(r['angle'] for r in low):.1f} to {max(r['angle'] for r in low):.1f}, that is {min(r['delay_ms'] for r in low):.2f} to {max(r['delay_ms'] for r in low):.2f} ms. It lies {np.quantile(part, .25):.0%} to {np.quantile(part, .75):.0%} before the followed delay in the middle half of them. In {sum(r['in_window'] >= 1 / 3 for r in low)} of the {len(low)} the own second pulse stands in the window, in {sum(r['in_window'] >= 1 / 3 for r in R) - sum(r['in_window'] >= 1 / 3 for r in low)} of the others\n   of these {len(low)}: " + ", ".join(f"{q} {n} of {sum(r['place'] == q for r in R)}" for q, n in sorted(Counter(r["place"] for r in low).items())))
    T = [r for r in R if r["angle"] >= 22]; print(f"   first return at 22 degrees or steeper: {len(T)} whales, {recordings(T)} recordings: {line(T)}"); show(T)
    for away in (("S3 moved",), ("S9",), ("S3 moved", "S9")): V = [r for r in T if r["place"] not in away]; print(f"      without {' and '.join(away)}: {len(V)} whales, {recordings(V)} recordings: {line(V, MAIN)}")
    M = defaultdict(list); [M[r["recording"], int(r["whale"])].append([float(r[k]) for k in ("first_ms", "energy", "late", "noise", "used")]) for r in csv.DictReader(open(HERE / "minutes.csv"))]; V = []
    for r in R:
        m = np.array(M[r["recording"], int(r["whale"])]); reach = 2e3 * region.mic(r["place"]) / 1500; m = m[(m[:, 0] >= reach * np.sin(np.radians(22))) & (m[:, 4] > 0)]
        if len(m) >= 3: q = m[:, 3] ** -2; a, b = (q @ m[:, 1:3]) / q.sum(); V.append(r | dict(angle=float(np.degrees(np.arcsin(min(1, np.median(m[:, 0]) / reach)))), all_db=10 * np.log10(max(a, 1.6e-4)), stretch=float(np.clip(b / max(a, 3.2e-4), 0, 1))))
    print(f"   the cut made with the first return in every single minute, three minutes or more left: {len(V)} whales, {recordings(V)} recordings: {line(V, MAIN)}"); T = [r | dict(angle=r["followed_angle"]) for r in R]; print(f"   all {len(R)} whales, but the angle of the followed delay taken out: {line(T, MAIN)}")
