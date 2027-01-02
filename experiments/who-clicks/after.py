"""after.py TABLE.csv: counted after the score, most of it asked for by two agents who went over the result. It has no vote. Uses the tables and rules of score.py"""
import contextlib
import csv
import gzip
import io
from pathlib import Path

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import parts
    import score as q
R, v, clear, far, again = q.R, q.v, q.clear, parts.far, parts.again
OWN = dict(A=("A1", "A2", "A3"), B=("B1", "B2", "B3"))
at = lambda i: round(float(R["time"][i]))
site = lambda i: str(R["site"][i])
say = lambda x: f"{np.sum(x):.0f} of {len(x)} ({np.mean(x):.0%})"
right = lambda rows: say([r[3] for r in rows])
clicks = {}
for s in "AB":
    for r in csv.DictReader(gzip.open(Path(__file__).with_name(f"decisive-{s}.csv.gz"), "rt")):
        clicks.setdefault((int(r["time"]), s, float(r["way"])), {})[r["hydrophone"]] = np.array(r["clicks"].split(), float)
of = lambda i: clicks[at(i), site(i), float(R["way"][i])]

print("WHAT STANDS BEHIND THE CASES")
asked = 2 * sum(clear[s][i] and clear[s][j] and q.turn(i, j) >= 3 and q.gap(R["voice" + s][i], R["voice" + s][j]) >= q.DIFFER for s, t, i, j in q.two)
print(f"  question 1: {len(far)} cases are {len({(r[0], r[5]) for r in far})} readings at a far place of {len({r[0] for r in far})} whales in a minute; {asked} could have been asked, {len(far) / asked:.0%} of them could be read")
print(f"  question 2: {len(again)} cases are {len({r[2] for r in again})} later trains")
for name, rows in (("1", far), ("2", again)):
    n, ok = q.NIGHT[[r[0] for r in rows]], np.array([r[3] for r in rows])
    top = sorted(set(n), key=lambda x: -np.sum(n == x))
    print(f"  question {name}: the three fullest nights ({', '.join(map(q.day, top[:3]))}) hold {np.isin(n, top[:3]).mean():.0%} of the cases, right without them {say(ok[~np.isin(n, top[:3])])}, "
          f"without 06 Dec {say(ok[[q.day(x) != '06 Dec' for x in n]])}, each night once {np.mean([ok[n == x].mean() for x in top]):.0%}")

print("ONE MALE WHOSE DIRECTION MOVES? Then the clicks of the two trains would not overlap in time")


def between(i, j):
    """The smaller number of clicks that either train has between the first and the last of the other, at the hydrophone of the group where it is largest"""
    x, y = of(i), of(j)
    return max(min(np.sum((p > min(q)) & (p < max(q))) for p, q in ((x[h], y[h]), (y[h], x[h]))) for h in OWN[site(i)] if h in x and h in y)


for name, rows in (("1", far), ("2", again)):
    n, ok, wide = np.array([between(*r[:2]) for r in rows]), np.array([r[3] for r in rows]), np.array([q.turn(*r[:2]) for r in rows])
    print(f"  question {name}: a click or more of each between the other's in {np.sum(n >= 1)} of {len(n)}; five or more in {np.sum(n >= 5)}, right {say(ok[n >= 5])}; "
          f"males 20 degrees or more apart, too far for a slip of one pulse between two hydrophones: right {say(ok[wide >= 20])}")

print("NAMED AMONG ALL WHALES THAT CAN BE READ IN THAT MINUTE, however close their voices")
one, two = [], []
for (s, t), k in q.heard.items():
    for i in k:
        rest = [j for j in k if clear[s][i] and clear[s][j] and q.turn(i, j) >= 3]
        near = [j for j in k if j != i and clear[s][i] and clear[s][j]]
        one += [(len(rest) + 1, *(q.gap(R["voice" + f][i], R["voice" + s][i]) < min(q.gap(R["voice" + f][i], R["voice" + s][j]) for j in x) for x in (rest, near)), len(near) > len(rest))
                for f in ("C", "AB".replace(s, "")) if rest and clear[f][i]]
    k = [i for i in k if clear[""][i]]
    for m in (m for late in (60, 120, 180) for m in q.heard.get((s, t + late), []) if clear[""][m]):
        him = [i for i in k if q.turn(m, i) <= 2]
        rest = [j for j in k if len(him) == 1 and q.turn(m, j) >= 3 and q.turn(him[0], j) >= 5]
        two += [(len(rest) + 1, *(q.gap(v[m], v[him[0]]) < min(q.gap(v[m], v[j]) for j in x) for x in (rest, [j for j in k if j != him[0]])), len(k) > len(rest) + 1)] if rest else []
for name, x in (("1", np.array(one)), ("2", np.array(two))):
    print(f"  question {name}: {say(x[:, 1])}; two whales {say(x[x[:, 0] == 2, 1])}, three {say(x[x[:, 0] == 3, 1])}, four or more {say(x[x[:, 0] >= 4, 1])}; "
          f"with the whales too near to him in direction to be told apart by it, which {np.sum(x[:, 3])} of these have: {say(x[:, 2])}")

print("QUESTION 2 READ FROM FEWER HYDROPHONES, the trains and directions as before")
asked = [(site(i), i, j, m) for s, t, i, j in q.two if q.turn(i, j) >= 5 for late in (60, 120, 180) for m in q.heard.get((s, t + late), []) if q.turn(m, i) <= 2 and q.turn(m, j) >= 3]
found = {}
for name, end in (("all", None), ("the three of the group", ""), ("the first of the group", "1")):
    way = lambda s: "" if end is None else s + end
    found[name] = {(i, j, m): q.gap(R["voice" + way(s)][m], R["voice" + way(s)][i]) < q.gap(R["voice" + way(s)][m], R["voice" + way(s)][j])
                   for s, i, j, m in asked if all(clear[way(s)][k] for k in (i, j, m)) and q.gap(R["voice" + way(s)][i], R["voice" + way(s)][j]) >= q.DIFFER}
    print(f"  {name}: right {say(list(found[name].values()))}, read in {len(found[name]) / len(asked):.1%} of {len(asked)}, {len({q.NIGHT[k[0]] for k in found[name]})} nights")
same = found["all"].keys() & found["the first of the group"].keys()
print(f"  in the {len(same)} cases that both all and the first can read: {sum(found['all'][k] for k in same)} and {sum(found['the first of the group'][k] for k in same)}")

print("ONE EASY MALE? Without every pair that has a voice of 6.35 to 6.7 ms")
print("  question 1:", right([r for r in far if not any(6.35 < x < 6.7 for x in r[6:])]), "| question 2:", right([r for r in again if not any(6.35 < x < 6.7 for x in r[6:])]))

print("RULES WITHOUT THE VOICE")
more = np.array([np.sign(R["clicks"][r[0]] - R["clicks"][r[1]]) for r in far])
pace = []
for i, j, _, _, _, f, _, _ in far:
    c = of(i).get("C" if f == "C" else f + "1", [])
    if len(c) >= 5:
        pace.append(np.subtract(*(abs(np.log(np.median(np.diff(np.sort(c))) / 1000 / R["gap"][k])) for k in (i, j))) < 0)
print(f"  question 1: the whale with more clicks at the near group {np.sum(more > 0)}, equal {np.sum(more == 0)}, of {len(more)}; the pace of the same clicks at the far place {say(pace)}")
i, j, m = np.array([r[:3] for r in again]).T
off = [[abs(np.log(R["gap"][m] / R["gap"][k])), abs(R["level"][m] - R["level"][k])] for k in (i, j)]
both = [sum(x / np.median(y) for x, y in zip(o, off[0])) for o in off]
print("  question 2: pace and loudness added, each over its middle difference for the right whale:", say(both[0] < both[1]))

print("WHALES THAT CROSS. Question 2 where every minute from the first to the last has one whale at most within 10 degrees of his first direction")
for late in (60, 120, 180):
    x = [r for r in again if at(r[2]) - at(r[0]) == late]
    alone = [r for r in x if all(sum(q.turn(k, r[0]) <= 10 for k in q.heard.get((R["site"][r[0]], t), [])) <= 1 for t in range(at(r[0]), at(r[2]) + 1, 60))]
    print(f"  {late // 60} minutes later: {right(alone)}, all {right(x)}")

print("TIME BETWEEN THE CLICKS. The minutes are counted from middle to middle, so the next one can follow at once. At the first hydrophone of the group")
click = lambda i: at(i) + of(i)[OWN[site(i)][0]] / 1000
wait = np.array([[click(m).min() - click(k).max() for k in (i, j)] for i, j, m, *_ in again])
next_, full = np.array([at(m) - at(i) == 60 for i, _, m, *_ in again]), wait.min(1) >= 60
print(f"  one minute later: his first click comes less than 5 s after the last one of the minute before in {np.sum(wait[next_, 0] < 5)} of {next_.sum()}")
print("  60 s or more after the last click of both males:", ", ".join(f"{name} {say([q.gap(R[f][m], R[f][i]) < q.gap(R[f][m], R[f][j]) for (i, j, m, *_), k in zip(again, full) if k])}" for name, f in (("voice", "voice"), ("pace", "gap"), ("loudness", "level"))))

d = np.concatenate([q.gap(R["voice" + s], R["voice" + f])[(R["site"] == s) & q.own & clear[s] & clear[f]] for s in "AB" for f in ("C", "AB".replace(s, ""))])
print(f"ONE WHALE READ NEAR AND FAR: {len(d)} times, within .05 ms in {np.mean(d <= .05):.0%}, within .1 in {np.mean(d <= .1):.0%}, more than .2 in {np.mean(d > .2):.0%}")


gone = [x for x in q.A if x[3] < 240 - q.GAP]
last = [(x[1] + 1) * 86400 + 60 * x[3] for x in gone]
print("FELL SILENT, OR MOVED? A like voice is read twice or more at the other group in the 45 minutes after the end of",
      say([np.sum(clear[""] & q.own & (R["site"] != x[0]) & (R["time"] > t) & (R["time"] <= t + 60 * q.GAP) & (q.gap(v, x[4]) <= q.SAME)) >= 2 for x, t in zip(gone, last)]), "visits")
silent = [np.sum(np.diff(sorted(x[5])) > q.CLOSE) for x in q.A]
print(f"STOPPED, OR ONLY SILENT? In {len(q.A)} visits a male was silent for more than {q.CLOSE} minutes and then read again {sum(silent)} times, in {np.count_nonzero(silent)} of the visits")


def delays(i):
    """Arrival at the second and third hydrophone after the first, ms, in the middle of the minute"""
    a, *others = (of(i)[h] for h in OWN[site(i)])
    t = (a - 30000) / 1000
    return np.array([np.polyval(np.polyfit(t, b - a, 2 if np.ptp(t) > 30 and len(t) > 12 else 1), np.clip(0, t.min(), t.max())) for b in others])


off = np.array([[np.linalg.norm(delays(m) - delays(k)) for k in (i, j)] for i, j, m, *_ in again])
print("RAW ARRIVAL TIMES, no direction worked out. Question 2: the later clicks are nearer to the right whale's in", say(off[:, 0] < off[:, 1]))
print("  voice, where they lie within 15 ms of his:", right([r for r, x in zip(again, off) if x[0] <= 15]), "| farther off:", right([r for r, x in zip(again, off) if x[0] > 15]))

print("WHERE THE WORDS OF THE PLAN LEAVE A CHOICE, the other way")


def once(rows, nearest=False, part=lambda r: True):
    """Mean over pairs of males of the share right in this part of the rows, the pairs formed from all of these rows"""
    pairs, by = [], {}
    for r in rows:
        i, _, _, ok, _, _, a, b = r
        here, a, b = (q.NIGHT[i], site(i)), min(a, b), max(a, b)
        fit = [(max(q.gap(x, a), q.gap(y, b)), k) for k, (z, x, y) in enumerate(pairs) if z == here and max(q.gap(x, a), q.gap(y, b)) <= .12]
        k = (min(fit) if nearest else fit[0])[1] if fit else len(pairs)
        if not fit:
            pairs.append((here, a, b))
        if part(r):
            by.setdefault(k, []).append(ok)
    return f"{np.mean([np.mean(x) for x in by.values()]):.1%} of {len(by)}"


alone = lambda r: not any(q.turn(k, r[0]) <= 2 for x in (r[0], r[2]) for k in q.heard[R["site"][x], at(x)] if k not in (r[0], r[2]))
print("  rule 17, a case that fits several pairs of males joins the nearest, in brackets the first:", " | ".join(f"question {n} {once(rows, True)} ({once(rows)})" for n, rows in ((1, far), (2, again))))
print("  rule 17, pairs of males formed anew in each part, in brackets those of the whole question:", " | ".join(f"{name} {once([r for r in rows if part(r)])} ({once(rows, part=part)})" for name, rows, part in (
    ("both readable at the far place", far, lambda r: clear[r[5]][r[1]]), ("deep hydrophone", far, lambda r: r[5] == "C"), ("other group", far, lambda r: r[5] != "C"), ("question 2, nobody else within 2 degrees", again, alone))))
print("  rule 15, chance from trains that are clear at their own group too:", parts.luck(far, lambda i: (q.NIGHT != q.NIGHT[i]) & clear[site(i)]))
both = [q.gap(R["voice" + f][i], v[i]) < q.gap(R["voice" + f][i], v[j]) for s, _, i, j in q.two if q.turn(i, j) >= 3 and q.gap(v[i], v[j]) >= q.DIFFER and all(clear[x][k] for x in ("", s) for k in (i, j))
        for f in ("C", "AB".replace(s, "")) if clear[f][i]]
print("  rule 15, the voices of the two males read from all hydrophones that heard them, the far place included:", say(both))
tie = lambda f: sum(q.gap(R[f][m], R[f][i]) == q.gap(R[f][m], R[f][j]) for i, j, m, *_ in again)
print(f"  rule 16, equally near to both whales counts as wrong: {tie('voice')} cases for the voice, {tie('gap')} for the pace")
same = []
for a, b in (("A1", "A2"), ("A3", "A2"), ("A1", "C"), ("A3", "C"), ("A2", "C"), ("B2", "C"), ("B1", "C"), ("B3", "C")):
    k = clear[a] & clear[b] & q.own & (R["site"] == a[0])
    x, y = R["voice" + a][k], R["voice" + b][k]
    same.append(f"{a}, {b} {np.median(y / x):.4f}, {np.mean(q.gap(x, y) <= .15):.0%} of {k.sum()}")
print("  rule 18, only trains of the hydrophones' own group, ratio and share within .15 ms:", "; ".join(same))
even = lambda rows: [r for r in rows if abs(R["level"][r[0]] - R["level"][r[1]]) <= 3 and abs(R["gap"][r[0]] / R["gap"][r[1]] - 1) <= .1]
print("  equally loud and equally fast, 10% of the other whale's pace and not of the smaller:", right(even(far)), "|", right(even(again)))
