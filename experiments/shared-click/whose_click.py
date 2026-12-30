"""One click or two? And whose? What the table itself says about its shared marks. python3 whose_click.py S19A.csv, in the root of a checkout

1. Distances between the marks of two whales whose codas overlap. If clicks that come too close together get one mark, near marks must be missing.
   The rate at 40 to 80 ms tells how many we would expect.
2. A second tag. Where another tag logged both codas (tools/coda-pairs.csv), does it list one click for each of them at the place of the mark?
   The clicks that no other whale shares give the shift of each coda between the two tags. A click of one whale should move with its coda.
   These are the codas that two tags logged, no random sample. After two checks by a reviewer. His 49 marks are 46 here: we count a mark once
   that both tags share although a coda has another number of clicks there (two), and one that a gap of 0 lists twice.
3. How many clicks the codas have. One click listed twice gives one of two codas a click too many.
4. Pulse interval. The mark has one published interval, the same in both rows. We compare it with the middle interval of the other clicks of each
   coda, if both codas have two or more and the two middles differ by .20 ms or more. "Like" means within .10 ms, the limits of T-2524.
"""
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import coda_pairs  # noqa: E402
import shared_clicks as sc  # noqa: E402

head, rows, _ = sc.read(Path(sys.argv[1]).read_bytes())
at = {k: n for n, k in enumerate(head)}
time = [sc.marks(head, r) for r in rows]
found, pairs = sc.shared(head, rows)

print("1. Distances between marks of two whales whose codas overlap")
d = [abs(x - y) * 1e3 for m, n in pairs for x in time[m] for y in time[n]]
between = lambda a, b: sum(a <= x < b for x in d)
rate = between(40, 80) / 40
print(f"up to 0.1 ms: {between(0, .1001)}, from there to 1 ms: {between(.1001, 1)}, 0.1 to 20 ms: {between(.1001, 20)}, expected {19.9 * rate:.0f} "
      f"at the rate of 40 to 80 ms, {rate:.1f} per ms")
print("by 2 ms from 0:", *(between(k, k + 2) for k in range(0, 20, 2)), f"expected {2 * rate:.0f} each")

print(f"missing from 1 to 8 ms: {7 * rate - between(1, 8):.0f}, from 0.1 to 20 ms: {19.9 * rate - between(.1001, 20):.0f}")

print("2. The same two codas on a second tag")
twin, middle, taken = coda_pairs.other("S19A"), statistics.median, defaultdict(set)
for m, j, n, k, _ in found:
    taken[m].add(j)
    taken[n].add(k)


def free(r):
    return [t for i, t in enumerate(time[r]) if i not in taken[r]]


def moved(m, x):
    """[(clicks that fit, s)]: how much later coda m may lie on the other tag, as its row x. Only the clicks that no other whale shares count, and a
    shift must put two or more of them within 1.5 ms of a click there. With equal numbers of clicks it is the middle of their shifts"""
    if len(time[m]) == len(time[x]):
        same = [u - t for i, (t, u) in enumerate(zip(time[m], time[x])) if i not in taken[m] | taken[x]]
        return [(len(same), middle(same))] if same else []
    near = [[d for d in (min((u - t - s for u in time[x]), key=abs) for t in free(m)) if abs(d) < .0015] + [s] for s in (u - t for t in free(m) for u in time[x])]
    return [(len(d) - 1, d[-1] + middle(d[:-1])) for d in near if len(d) > 2]


groups, seen = defaultdict(list), set()
for m, j, n, k, _ in found:
    for x in twin.get(m + 2, []):
        for y in twin.get(n + 2, []):
            a, b = x - 2, y - 2
            if rows[a][at["Tag"]] != rows[b][at["Tag"]]:
                continue
            both = [(p + q, s, t) for p, s in moved(m, a) for q, t in moved(n, b) if abs(s - t) < .01]        # the tags shift both codas alike
            if not both:
                groups["cannot tell"].append((m + 2, n + 2))
                continue
            _, s, t = max(both)
            same = len(time[a]) == len(time[m]) and len(time[b]) == len(time[n])
            u, v = (time[a][j], time[b][k]) if same else (min(time[r], key=lambda x: abs(x - time[q][i] - z)) for r, q, i, z in ((a, m, j, s), (b, n, k, t)))
            off = [(u - time[m][j] - s) * 1e3, (v - time[n][k] - t) * 1e3]         # how far the mark moves against the rest of each coda
            key = frozenset(((m, round(time[m][j], 3)), (n, round(time[n][k], 3)), (a, round(u, 3)), (b, round(v, 3))))    # one mark, seen from both tags or listed with a gap of 0
            if key in seen:
                continue
            seen.add(key)
            kind = ("one coda has no click there" if max(map(abs, off)) > 30 else "one mark there too" if abs(u - v) < .001 else
                    "a click of each coda there" + ("" if same else ", another number of clicks"))
            groups[kind].append((abs(u - v) * 1e3, *off, abs(t - s) * 1e3, f"lines {m + 2} and {n + 2}, clicks {j + 1} and {k + 1}, there lines {x} and {y}"))
two, one = groups["a click of each coda there"], groups["one mark there too"]
print("marks whose two codas a second tag logged:", sum(map(len, groups.values())), {k: len(v) for k, v in groups.items()})
print(f"   a click of each coda there: {min(two)[0]:.1f} to {max(two)[0]:.1f} ms apart, middle {middle([x[0] for x in two]):.1f}, over 8 ms {sum(x[0] > 8 for x in two)}")
near, far = [min(map(abs, x[1:3])) for x in two], [max(map(abs, x[1:3])) for x in two]
print(f"   our single mark is then off the click of one whale by {middle(near):.1f} ms, at most {max(near):.1f}, and off that of the other by "
      f"{min(far):.1f} to {max(far):.1f}, middle {middle(far):.1f}")
for name, x in (("a click of each coda there", two), ("one mark there too", one)):
    z = [y[3] for y in x]
    print(f"   {name}: the two codas shift against each other by {middle(z):.1f} ms, over 2 ms {sum(y > 2 for y in z)}, at most {max(z):.1f}")
print(f"   one mark there too: {len(one)} marks, seen from both tags {2 * len(one)} rows")
alone = [x for x in one if min(map(abs, x[1:3])) > 1]
print(f"   ... and it moves by more than 1 ms against both codas in {len(alone)} of {len(one)}")
for x in alone:
    print(f"      by {x[1]:+.1f} and {x[2]:+.1f} ms, {x[4]}")
moves, long = [], {n for p in pairs for n in p}
for m in long:                                                     # the same for clicks that no other whale shares, in codas that overlap
    for a in (x - 2 for x in twin.get(m + 2, [])):
        shifts = {i: u - t for i, (t, u) in enumerate(zip(time[m], time[a])) if i not in taken[m] | taken[a]} if len(time[m]) == len(time[a]) else {}
        moves += [abs(d - middle([e for h, e in shifts.items() if h != i])) * 1e3 for i, d in shifts.items() if len(shifts) > 2]
print(f"   other clicks of overlapping codas move by more than 1 ms against their coda in {100 * sum(x > 1 for x in moves) / len(moves):.0f}% ({len(moves)}), middle {middle(moves):.2f} ms")

print("3. How many clicks do the codas have?")
times = Counter(x for m, n in {(f[0], f[2]) for f in found} for x in (m, n))
marks = Counter((f[0], f[2]) for f in found)
single = [p for p, c in marks.items() if c == 1 and times[p[0]] == times[p[1]] == 1]
size, others = [len(t) for t in time], defaultdict(list)           # the codas of the same tag that overlap and share no mark
for n in {n for p in pairs for n in p} - set(times):
    others[rows[n][at["Tag"]]].append(size[n])


def share(codas):
    """({clicks: part of the other codas}, the part of the marks that are a click too many in one of the two codas, by likelihood)"""
    g = Counter()
    for n in codas:
        for c in others[rows[n][at["Tag"]]]:
            g[min(c, 12)] += 1 / len(others[rows[n][at["Tag"]]])
    total, seen = sum(g.values()), Counter(min(size[n], 12) for n in codas)
    p = {c: (g[c] + .3) / (total + 3.3) for c in range(2, 13)}     # .3: no number of clicks is impossible
    fits = lambda f: sum(v * math.log((1 - f / 2) * p.get(c, 1e-4) + f / 2 * p.get(c - 1, 1e-4)) for c, v in seen.items())
    return {c: v / total for c, v in g.items()}, max((x / 50 for x in range(51)), key=fits)


codas = [n for p in single for n in p]
usual, best = share(codas)
rng = random.Random(2524)
again = sorted(share([n for p in rng.choices(single, k=len(single)) for n in p])[1] for _ in range(400))
print(f"pairs that share one mark, in no other pair: {len(single)}. " + ", ".join(f"{c} clicks {100 * sum(size[n] == c for n in codas) / len(codas):.1f}% "
      f"(others on the same tags {100 * usual.get(c, 0):.1f}%)" for c in (4, 5, 6)))
print(f"marks that are a click too many in one coda: {100 * best:.0f}%, 95% range {100 * again[9]:.0f} to {100 * again[-10]:.0f}%")

print("4. Which coda does the mark sound like?")
taken, wearer = sc.clicks("S19A"), lambda n: rows[n][at["Focal"]] == "1.0"
pulses = lambda n: [float(rows[n][at[f"IPI{k}"]] or 0) for k in range(1, 41)]
voice, owner = Counter(), Counter()
for m, j, n, k, _ in found:
    a, b = ([x for i, x in enumerate(pulses(r), 1) if x and i not in taken[r + 2]] for r in (m, n))
    if len(a) < 2 or len(b) < 2:
        voice["too few clicks to tell"] += 1
        continue
    a, b, x = middle(a), middle(b), pulses(m)[j]
    if abs(a - b) < .2:
        voice["the two voices are alike"] += 1
        continue
    like = [abs(x - a) <= .1, abs(x - b) <= .1]
    voice["like neither" if like[0] == like[1] else "like the coda that starts first" if like[0] else "like the coda that starts second"] += 1
    if like[0] != like[1] and wearer(m) != wearer(n):
        owner["the wearer" if wearer(m if like[0] else n) else "the other whale"] += 1
print("shared marks", len(found), dict(voice))
print("where one of the two is the wearer, it sounds like", dict(owner))
