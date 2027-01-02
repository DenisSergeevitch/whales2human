"""POST HOC, 2026-12-26, after an independent review. Nothing here is a gate; the verdict
stays with score.py. Uses the frozen links, delays and place classes of score.py unchanged,
its floating-point comparisons included (recount_posthoc.py reads the limits exactly).
Usage: python3 -I posthoc.py S19A.csv > posthoc.txt

A  who called last before each scored case, over all links and not only readable ones
B  the same over every link
C  label-free check of the place classes: two codas that overlap in time have two callers
D  place classes against the S19A wearer labels, by date
E  the two limits named in the plan and left out of sensitivity.py (1/4 and 3/10 ms)
F  how far the clock median moves inside a comparison
G  the chance figure and the delay spread quoted on the page
Added after a second review on the same day:
H  the stages from readable targets to scored cases
I  part D's label pairs over the three dates, and the labels behind part B
"""
import sys
from collections import Counter
from pathlib import Path
from statistics import median, stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

SAME, OTHER = 0.5, 1.5  # R1 limits, ms
rows = score.load(sys.argv[1])
pairs = score.build(rows, 0.15)
cases = score.cases(pairs, SAME, OTHER, 30, 60)
days = sorted(pairs, key=lambda d: d.split("-")[::-1])


def lab(e):
    a, b = e["fa"] in ("1", "1.0"), e["fb"] in ("1", "1.0")
    return {(1, 0): "A", (0, 1): "B", (1, 1): "both", (0, 0): "none"}[(a, b)]


def cls(e, c):
    d = abs(e["delta"] - c["delta"])
    return "same" if d <= SAME else "other" if d >= OTHER else "between"


def last_classed(recs, c):
    prev = [e for e in recs if 0 < c["t"] - e["t"] <= 60 and cls(e, c) != "between"]
    return prev[-1] if prev else None


def ends(e):
    """Start and end of the coda on each tag's own clock."""
    a, b = rows[e["key"][0]], rows[e["key"][1]]
    return (a["t"], a["t"] + a["dur"]), (b["t"], b["t"] + b["dur"])


def marks(r):
    t = [r["t"]]
    for g in r["ici"]:
        t.append(t[-1] + g)
    return t


print("A. Last linked call of either place class within 60 s before each scored case")
print("   labels: S19A wearer label of target / own-place call / other-place call / last call")
print("   gap: end of the last call to start of the target on tag A, s; spacing of the last call on A and B, ms")
flip = []
for r in cases:
    c, recs = r["c"], pairs[r["date"]][3]
    e = last_classed(recs, c)
    k = cls(e, c)
    a, b = rows[e["key"][0]], rows[e["key"][1]]
    if k == "other":
        flip.append(r)
    note = "" if e["p"] is not None else " unreadable"
    print(f"   {r['date']} t={c['t']:.2f} {lab(c)}/{lab(r['own'])}/{lab(r['oth'])}/{lab(e)}"
          f" last={k} start -{c['t'] - e['t']:.2f} gap {c['t'] - ends(e)[0][1]:+.2f}"
          f" spacing {a['ipi']:.2f} {b['ipi']:.2f}{note} | spacing right {int(r['sp'])}, last readable caller right {int(r['r1'])}")
n = len(cases)
print(f"   other place called last: {sum(not r['r1'] for r in cases)} of {n} by readable calls, {len(flip)} of {n} by all linked calls")
imm = 0
for r in flip:
    prev = [e for e in pairs[r["date"]][3] if e["t"] < r["c"]["t"]][-1]
    imm += prev is last_classed(pairs[r["date"]][3], r["c"])
print(f"   in those {len(flip)}: the call is also the linked coda directly before the target in {imm} and ends before it in"
      f" {sum(ends(last_classed(pairs[r['date']][3], r['c']))[0][1] < r['c']['t'] for r in flip)}")
print(f"   in those {len(flip)}: spacing right {sum(r['sp'] for r in flip)}, last readable caller scored right {sum(r['r1'] for r in flip)},"
      f" on {len({r['date'] for r in flip})} date, {sum(1 for g in score.groups(cases) if any(cases[i] in flip for i in g))} connected group")
clear = [r for r in cases if abs(r["oth"]["delta"] - r["c"]["delta"]) > 2 + 6 * (r["c"]["t"] - r["oth"]["t"])]
late = [abs(last_classed(pairs[r["date"]][3], r["c"])["delta"] - r["c"]["delta"])
        > 2 + 6 * (r["c"]["t"] - last_classed(pairs[r["date"]][3], r["c"])["t"]) for r in flip]
print(f"   delay difference beyond the motion allowance of #81 (2 ms + 6 ms per s): other-place call {len(clear)} of {n},"
      f" the {len(flip)} last calls {sum(late)} of {len(flip)}")
w = [r for r in cases if not r["sp"]]
print(f"   spacing wrong in {len(w)}; own-place call carries the opposite single wearer label in"
      f" {sum({lab(r['c']), lab(r['own'])} == {'A', 'B'} for r in w)} of them")
for name, sel in (("same single label", lambda x, y: x == y and x in "AB"),
                  ("opposite single labels", lambda x, y: {x, y} == {"A", "B"}),
                  ("no single label on one or both", lambda x, y: not (x in "AB" and y in "AB"))):
    s = [r for r in cases if sel(lab(r["c"]), lab(r["own"]))]
    print(f"   target and own-place call, {name}: {len(s)} cases, spacing right {sum(r['sp'] for r in s)}")

print("B. Last classed call within 60 s before a link: from the other place / with any such call")
for name, need in (("all links", False), ("links with a readable spacing", True)):
    out, tot = [], [0, 0]
    for d in days:
        recs = pairs[d][3]
        k = [cls(last_classed(recs, c), c) for c in recs if last_classed(recs, c) and (c["p"] is not None or not need)]
        out.append(f"{d} {k.count('other')}/{len(k)}")
        tot = [tot[0] + k.count("other"), tot[1] + len(k)]
    print(f"   {name}: {tot[0]} of {tot[1]} ({'; '.join(out)})")

print("C. Pairs of links whose codas overlap in time (two callers): place class under R1")
tot, dp, shared = Counter(), [], []
for d in days:
    recs, k = pairs[d][3], Counter()
    for i, e in enumerate(recs):
        for c in recs[i + 1:]:
            ov = [x[0] < y[1] and y[0] < x[1] for x, y in zip(ends(e), ends(c))]
            if not any(ov):
                continue
            k[cls(e, c)] += 1
            k["both tags"] += all(ov)
            ra, rc = rows[e["key"][0]], rows[c["key"][0]]
            if ra["n"] == rc["n"] and all(abs(x - y) <= 0.002 for x, y in zip(ra["ici"], rc["ici"])):
                k["equal gaps"] += 1
            shared.append(max(sum(any(abs(x - y) <= 0.002 for y in marks(v)) for x in marks(u))
                              for u, v in zip((rows[i] for i in e["key"]), (rows[i] for i in c["key"]))))
            if cls(e, c) == "same" and e["p"] and c["p"]:
                dp.append(abs(e["p"] - c["p"]))
    tot += k
    print(f"   {d}: pairs {k['same'] + k['between'] + k['other']}, same {k['same']}, between {k['between']}, other {k['other']}")
print(f"   all: pairs {tot['same'] + tot['between'] + tot['other']}, same {tot['same']}, between {tot['between']}, other {tot['other']};"
      f" overlap on both tags {tot['both tags']}; equal click gaps within 2 ms (echo-like) {tot['equal gaps']};"
      f" clicks shared within 2 ms at most {max(shared)}")
print(f"   'same' pairs with both spacings readable: {len(dp)}, of these {sum(x >= 0.10 for x in dp)} differ by 0.10 ms or more")

print("D. Place against S19A wearer labels, by date")
print("   delay sign, |delay| > 0.5 ms: A-only first at A / at B; B-only first at B / at A")
for d in days:
    k = Counter((lab(x), "A" if x["delta"] < -0.5 else "B" if x["delta"] > 0.5 else "mid") for x in pairs[d][3])
    ok, al = k[("A", "A")] + k[("B", "B")], k[("A", "A")] + k[("A", "B")] + k[("B", "B")] + k[("B", "A")]
    print(f"   {d}: {k[('A', 'A')]}/{k[('A', 'B')]}; {k[('B', 'B')]}/{k[('B', 'A')]}; agree {ok} of {al}")
print("   pairs of singly labelled links at most 60 s apart: R1 class by equal / opposite labels")
for d in days:
    recs, k = pairs[d][3], Counter()
    for i, e in enumerate(recs):
        for c in recs[i + 1:]:
            if c["t"] - e["t"] <= 60 and lab(e) in "AB" and lab(c) in "AB":
                k[("equal" if lab(e) == lab(c) else "opposite", cls(e, c))] += 1
    print(f"   {d}: " + "; ".join(f"{q} labels same {k[(q, 'same')]} between {k[(q, 'between')]} other {k[(q, 'other')]}"
                                  for q in ("equal", "opposite")))
for d in days:
    s = [x for x in pairs[d][3] if lab(x) in "AB"]
    p = [(x, y) for x, y in zip(s, s[1:]) if y["t"] - x["t"] <= 60]
    print(f"   {d}: consecutive singly labelled links at most 60 s apart {len(p)}, label switches {sum(lab(x) != lab(y) for x, y in p)}")

print("E. Limits named in the plan and not run before the review, agreement 0.15 / 0.10 / 0.25 ms")
print("   same other ownwin otherwin agree | cases dates | spacing, last readable caller | other place last: spacing")
for agree in (0.15, 0.10, 0.25):
    pp = score.build(rows, agree)
    for same, other in ((1.0, 4.0), (3.0, 10.0)):
        for ow, xw in ((30, 60), (15, 30), (60, 120)):
            s = score.cases(pp, same, other, ow, xw)
            q = [r for r in s if not r["r1"]]
            print(f"   {same} {other} {ow} {xw} {agree} | {len(s)} {len({r['date'] for r in s})} |"
                  f" {sum(r['sp'] for r in s)} {sum(r['r1'] for r in s)} | {sum(r['sp'] for r in q)}/{len(q)}")

print("F. Largest change of the clock median between links at most 60 s apart, ms")
for d in days:
    recs = pairs[d][3]
    m = [(rows[x["key"][0]]["t"] - rows[x["key"][1]]["t"]) * 1000 - x["delta"] for x in recs]
    print(f"   {d}: {max(abs(m[i] - m[j]) for i in range(len(m)) for j in range(i) if recs[i]['t'] - recs[j]['t'] <= 60):.2f}")

print("G. Spacing of another link in place of the target's, and the delay spread")
pool = {d: [x["p"] for x in pairs[d][3] if x["p"] is not None] for d in days}
for d in days:
    print(f"   {d}: readable spacing median {median(pool[d]):.2f} ms, SD {stdev(pool[d]):.3f} ms")


def expected(which):
    v = []
    for r in cases:
        ps = [p for d in days if (d == r["date"]) == (which == "same") for p in pool[d]]
        v.append(sum(abs(p - r["own"]["p"]) < abs(p - r["oth"]["p"]) for p in ps) / len(ps))
    return sum(v) / len(v)


print(f"   expected share right with a spacing from the other dates {expected('other'):.3f}, from the same date {expected('same'):.3f}")
dl = sorted(x["delta"] for d in days for x in pairs[d][3])
print(f"   delays: {sum(abs(x) <= 1 for x in dl)} of {len(dl)} within 1 ms; extremes {dl[0]:+.1f} and {dl[-1]:+.1f} ms;"
      f" 31st smallest and 31st largest of {len(dl)} (about the 10th and 90th percentile) {dl[30]:+.2f} and {dl[-31]:+.2f} ms")

print("H. From readable targets to scored cases (rules 5, 8 and 9, R1 limits)")
STAGES = ("no readable other-place call within 60 s", "no readable own-place call within 30 s", "neither",
          "both, spacings less than 0.10 ms apart (rule 9)", "scored")
flow, alike, ids = {d: Counter() for d in days}, Counter(), set()
for d in days:
    recs = pairs[d][3]
    for c in recs:
        if c["p"] is None:
            continue
        prev = [e for e in recs if 0 < c["t"] - e["t"] <= 60 and e["p"] is not None]
        own = [e for e in prev if cls(e, c) == "same" and c["t"] - e["t"] <= 30]
        oth = [e for e in prev if cls(e, c) == "other"]
        if not own or not oth:
            flow[d][STAGES[2 if not own and not oth else 0 if own else 1]] += 1
        elif abs(own[-1]["p"] - oth[-1]["p"]) < 0.10:
            flow[d][STAGES[3]] += 1
            a, b = lab(own[-1]), lab(oth[-1])
            alike["equal" if a == b and a in "AB" else "opposite" if {a, b} == {"A", "B"} else "unclear"] += 1
        else:
            flow[d][STAGES[4]] += 1
            ids.add((d, c["key"]))
assert ids == {(r["date"], r["c"]["key"]) for r in cases}
print("   " + " / ".join(days) + " / all")
for name in STAGES:
    v = [flow[d][name] for d in days]
    print(f"   {name}: {' / '.join(map(str, v))} / {sum(v)}")
v = [sum(flow[d].values()) for d in days]
print(f"   readable targets: {' / '.join(map(str, v))} / {sum(v)}")
print(f"   rule 9 cases, single wearer labels of the two earlier calls: equal {alike['equal']}, opposite {alike['opposite']},"
      f" not both singly labelled {alike['unclear']}")

print("I. Labels against place classes, all dates")
k, w = Counter(), Counter()
for d in days:
    recs = pairs[d][3]
    for i, c in enumerate(recs):
        for e in recs[:i]:
            if c["t"] - e["t"] <= 60 and lab(e) in "AB" and lab(c) in "AB":
                k[(lab(e) == lab(c), cls(e, c))] += 1
        e = last_classed(recs, c)
        if e and cls(e, c) == "other":
            a, b = lab(e), lab(c)
            w["equal" if a == b and a in "AB" else "opposite" if {a, b} == {"A", "B"} else "unclear"] += 1
for same, name in ((True, "equal single labels"), (False, "opposite single labels")):
    v = [k[(same, x)] for x in ("same", "between", "other")]
    print(f"   {name}, links at most 60 s apart: same {v[0]}, between {v[1]}, other {v[2]} of {sum(v)}")
print(f"   the {sum(w.values())} last classed calls from the other place (part B, all links): opposite labels {w['opposite']},"
      f" equal labels {w['equal']}, not both singly labelled {w['unclear']}")
