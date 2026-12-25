#!/usr/bin/env python3
"""Asked after the counts of plan.md, without a vote: is the judge right, what if more than two whales are there, and what do the wrong answers have in common?

    python3 after.py near.csv every-case.csv clock-every-case.csv way.csv wrong.csv > after.txt

1. THE SHIP MOVES, so the direction of one place moves, too. The call of the "other whale" may lie where the caller itself was heard from some minutes ago. And the "own" earlier call may come from a place where the caller was not yet.
   How fast the direction moves is read as in T-2686 (experiments/who-clicks/codas_after.py): the middle slope between any two calls that begin 5 s or more apart, among the calls from 90 s before to 90 s after the new one and within 1.5 ms of it, three at least, the other whale's call not among them. A call lies on the way of the caller if it is within .75 ms of it.
2. MORE WHALES. The new call is held against its own earlier call and against the last call from every other direction of the last 300 s. Directions 1 ms or more apart are two.
3. EVERY WRONG ANSWER gets the first reason of a list that fits it. The same list is laid over the right ones, because a reason that fits them as often explains nothing.
"""
import csv, itertools, sys, warnings
import numpy as np
import clock, whose as W

NEAR_S, NEAR_MS, WAY = 90., 1.5, .75
LIST = [("nearly even", "the score is within .5 of 0"), ("judge in doubt", "the other call lies on the caller's way, or the own one off it"), ("old", "the own call is more than 60 s old"), ("beside", "the own call came from .15 to .3 ms beside, so it may be a neighbour's"), ("few clicks", "the new call has fewer than 5 clicks"), ("faint", "the faintest of the three calls is among the lowest third of all cases"), ("alike", "the two earlier calls are among the third that sound most alike"), ("nothing found", "none of these")]
warnings.filterwarnings("ignore"); num = lambda r, k: float(r[k]); at = lambda r: (r["encounter"], r["start"])


def speed(v, new, other):
    """ms a second, nan if it cannot be told"""
    t, d = num(new, "start"), num(new, "delay_ms"); near = sorted((num(r, "start"), num(r, "delay_ms")) for r in v if r is not other and abs(num(r, "start") - t) <= NEAR_S and abs(num(r, "delay_ms") - d) <= NEAR_MS); s = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in itertools.combinations(near, 2) if b[0] - a[0] >= 5]
    return np.median(s) if len(near) >= 3 and s else np.nan


def doubts(K, by):
    """For every case: the speed, the other call on the caller's way?, the own call off it?, and both once more with the movement turned round, which shows what chance gives."""
    o = []
    for e, new, own, other, *_ in K: v = speed(by[e], new, other); off = lambda r, w: abs(num(r, "delay_ms") - num(new, "delay_ms") - w * v * (num(r, "start") - num(new, "start"))); o.append([v, off(other, 1) <= WAY, off(own, 1) > WAY, off(other, -1) <= WAY, off(own, -1) > WAY])
    return np.array(o, float)


def way(sets, V, out):
    print("1. THE SHIP MOVES\n"); lines, doubt = [], {}
    for name, short, B, K, z in sets:
        D = doubts(K, B); met, lost, met2, lost2 = (D[:, i] == 1 for i in range(1, 5)); none = np.isnan(D[:, 0]); print(f"{name}: {len(K)} cases. The direction moves by {np.nanmedian(np.abs(D[:, 0])) * 60:.1f} ms a minute in the middle, in 95 of 100 cases by less than {np.nanpercentile(np.abs(D[:, 0]), 95) * 60:.1f}. It cannot be told in {none.sum()}\n   the other whale's call lies on the way of the caller in {met.sum()}, with the movement turned round in {met2.sum()}. The own call lies off it in {lost.sum()}, turned round in {lost2.sum()}")
        for words, q in (("the other whale's call on the way of the caller", met), ("the own call off it", lost), ("the movement cannot be told", none), ("NO DOUBT of these kinds", ~(met | lost | none)), ("no doubt, or it cannot be told", ~(met | lost))):
            if q.sum() < 2: print(f"   {words}: {q.sum()} cases"); continue
            k = [a for a, b in zip(K, q) if b]; print("   ", end=""); clock.say(words, k, z[q]) if "ule 4" in name else W.Count(k, z[q]).say(words, check=True)
        print()
        if short: lines += [[short, k[0], k[1]["start"], k[2]["start"], k[3]["start"], "" if np.isnan(d[0]) else round(60 * d[0], 2), int(d[1]), int(d[2]), round(s, 3)] for k, d, s in zip(K, D, z)]; doubt.update({(short, *at(k[1])): m or l for k, m, l in zip(K, met, lost)})
    write(out, "count encounter call own_call other_call ms_a_minute other_on_the_way own_off_it score", lines); return doubt


def more(sets, V):
    print("2. MORE WHALES THAN TWO\n"); like = lambda x, y: W.rows(V[x][0], V[y][0]) / W.SCALE[0] + V[x][1] @ V[y][1] / W.SCALE[1]
    for name, short, B, K, z in sets:
        if "ule 4" in name: continue
        got = {}
        for e, new, own, *_ in K:
            t, d, last = num(new, "start"), num(new, "delay_ms"), []
            for r in sorted((r for r in B[e] if 0 < t - num(r, "end") <= W.OTHER_S and abs(num(r, "delay_ms") - d) >= W.OTHER and at(r) in V), key=lambda r: -num(r, "end")):
                if all(abs(num(r, "delay_ms") - num(q, "delay_ms")) >= W.OTHER for q in last): last.append(r)
            got.setdefault(min(len(last), 4), []).append(like(at(new), at(own)) > max(like(at(new), at(r)) for r in last))
        print(name); [print(f"   {n if n < 4 else '4 or more'} other direction{'s' * (n > 1)} to choose from: right in {sum(g)} of {len(g)} = {100 * np.mean(g):.0f} of 100, by chance {100 / (n + 1):.0f}{' or less' if n == 4 else ''}") for n, g in sorted(got.items())]; g = [x for n in got if n > 1 for x in got[n]]; print(f"   2 or more: right in {sum(g)} of {len(g)} = {100 * np.mean(g):.0f} of 100\n")


def wrong(sets, V, doubt, files, out):
    print("3. EVERY WRONG ANSWER\n"); lines = []
    for (name, short, B, K, z), path in zip(sets, files):
        A = np.array([W.rows(V[at(i)][0], V[at(j)][0]) / W.SCALE[0] + V[at(i)][1] @ V[at(j)][1] / W.SCALE[1] for _, _, i, j, *_ in K]); F = np.array([min(num(r, "sharp_db") for r in k[1:4]) for k in K]); R = [r for r in csv.DictReader(open(path)) if r["score"]]; assert [(r["encounter"], r["call"], float(r["score"])) for r in R] == [(*at(k[1]), round(s, 3)) for k, s in zip(K, z)]
        T = np.array([(abs(s) < .5, doubt[short, *at(k[1])], k[5] > 60, abs(num(k[1], "delay_ms") - num(k[2], "delay_ms")) > .15, int(k[1]["clicks"]) < 5, f <= np.quantile(F, 1 / 3), a >= np.quantile(A, 2 / 3)) for k, s, f, a in zip(K, z, F, A)]); bad = z <= 0; label = np.array([np.flatnonzero(t)[0] if t.any() else len(LIST) - 1 for t in T]); s = np.abs(z)
        print(f"{name}: {len(K)} cases, {bad.sum()} wrong, {100 * bad.mean():.0f} of 100. How far from 0 in the middle: wrong {np.median(s[bad]):.2f}, right {np.median(s[~bad]):.2f}\n   {'the first reason that fits':<88}{'wrong':>7}{'right':>7}{'wrong of 100':>14}")
        for n, (word, words) in enumerate(LIST): q = label == n; print(f"   {word + ': ' + words:<88}{(q & bad).sum():>7}{(q & ~bad).sum():>7}" + (f"{100 * bad[q].mean():>14.0f}" if q.any() else ""))
        print(f"   {'each trait by itself':<74}{'cases':>7}{'wrong of 100':>14}{'without it':>12}"); [print(f"   {word:<74}{T[:, n].sum():>7}{100 * bad[T[:, n]].mean():>14.0f}{100 * bad[~T[:, n]].mean():>12.0f}") for n, (word, _) in enumerate(LIST[:-1])]; print()
        lines += [[short, k[0], *(r["start"] for r in k[1:4]), round(k[5], 2), round(k[6], 2), round(s, 3), LIST[l][0], "; ".join(LIST[n][0] for n in np.flatnonzero(t))] for k, s, l, t, b in zip(K, z, label, T, bad) if b]
    write(out, "count encounter call own_call other_call own_s other_s score first_reason all_that_fit", lines)


def write(path, head, lines):
    with open(path, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head.split()); w.writerows(lines)


def main(near, first, second, way_out, wrong_out):
    V = W.sounds(near); by, *_ = W.calls(); test, day = {e: v for e, v in by.items() if e != W.PRACTICE}, {W.PRACTICE: by[W.PRACTICE]}; sets = []
    for name, short, B, K in (("Rules 1 to 3", "rules1-3", test, W.cases(test)), ("Rule 4", "rule4", test, clock.against(test)), ("19 July 2017, first count", "", day, W.cases(day)), ("19 July 2017, rule 4", "", day, clock.against(day))): z = W.score(W.differences(K, V)); ok = np.isfinite(z); sets.append((name, short, B, [k for k, q in zip(K, ok) if q], z[ok]))
    doubt = way(sets, V, way_out); more(sets, V); wrong(sets[:2], V, doubt, (first, second), wrong_out)


if __name__ == "__main__": main(*sys.argv[1:])
