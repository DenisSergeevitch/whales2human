#!/usr/bin/env python3
"""Counts on the page of T-2669, from choose.py's list, commands.csv and decisions.csv beside this file.

  python3 -I check.py             prints them
  python3 -I check.py --studies   and the studies with a heading of 106b or 114b, those that come much closer to a limit, and every
                                  deciding number that the mixed run puts on another side than the whole posture
  python3 -I check.py --later     the counts of second-round.md instead, from the four later-*.csv
"""
import collections, csv, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
if "--help" in sys.argv or "-h" in sys.argv: sys.exit(print(__doc__))
def later():
    P, C, D, S = (list(csv.DictReader(open(HERE / f"later-{n}.csv", newline=""))) for n in ("programs", "commands", "decisions", "sentences"))
    count = lambda rows, *keys: collections.Counter(tuple(r[k] for k in keys) for r in rows).most_common()
    print(len(P), "programs"); [print(f"  {n:4d}  {k[0]}") for k, n in count(P, "result")]
    print("not run, why"); [print(f"  {n:4d}  {k[0]}") for k, n in count([r for r in P if r["result"] == "not run"], "note")]
    spans = (("until #2647 was merged", "", "2026-12-24 20:35"), ("until the fault list came", "2026-12-24 20:35", "2026-12-26 18:57"), ("after that", "2026-12-26 18:57", "9"))
    print("written"); [print(f"  {name:26s}{sum(a <= r['written'] < b for r in P):4d}, another output {sum(a <= r['written'] < b and r['result'] == 'another output' for r in P):3d}") for name, a, b in spans]
    on = [c for c in C if c["matched"] != "its numbers are not on a page"]
    print(len(C), "commands,", len(on), "print numbers of a page with the angles as published")
    [print(f"  {n:4d}  records {a}, {b}: {c} output") for (a, b, c), n in count(C, "records", "posture", "output")]
    tests = {"at most": lambda x, y: x <= y, "at least": lambda x, y: x >= y, "more than": lambda x, y: x > y, "less than": lambda x, y: x < y}
    def met(d, x): words, limit = d["asks"].rsplit(" ", 1); return tests[words](float(x), float(limit))
    lim = [d for d in D if d["asks"]]; cross = [d for d in lim if met(d, d["published"]) != met(d, d["repaired"])]
    print(len(D), "deciding numbers on", len({d["page"] for d in D}), "pages,", len(lim), "with a limit;", len(cross), "on the other side of it with the posture put right:")
    [print(f"  {d['page'].split('/')[-1]}: {d['quantity']}, {d['asks']}: {d['published']} -> {d['repaired']}") for d in cross]
    print(len(S), "sentences and lines on", len({s["page"] for s in S}), "pages"); [print(f"  {n:4d}  {k[0]}") for k, n in count(S, "kind")]
if "--later" in sys.argv: sys.exit(later())
C = list(csv.DictReader(open(HERE / "commands.csv", newline=""))); D = list(csv.DictReader(open(HERE / "decisions.csv", newline="")))
LISTS, GROUPS = "12345678", ("12", "345", "678")
count = collections.Counter
print("list       programs with a command   commands")
for l in LISTS: print(f"  {l}        {len({c['program'] for c in C if c['list'] == l}):10d} {sum(c['list'] == l for c in C):18d}")
print(f"  together {len({c['program'] for c in C}):10d} {len(C):18d}")
NONE = {r["program"] for r in csv.DictReader(open(HERE / "chosen.csv", newline=""))} - {c["program"] for c in C}
print(f"  chosen too, but without a published command: {len(NONE)} programs")
ORDER = ["tested, another output", "tested, same output", "ran, its numbers are not on the page", "stops on its own check", "stops with an error", "input missing here", "reads no angle of the 14 tags", "random", "not run"]
def kind(c):
    s = c["status"]
    if c["tested"] == "yes": return ORDER[0] if s == "other output" else ORDER[1]
    if s in ("other output", "same output"): return ORDER[2]
    return {"stops on its own check": ORDER[3], "stops with an error": ORDER[4], "input missing": ORDER[5], "reads no angle": ORDER[6], "random": ORDER[7]}.get(s, ORDER[8])
TWICE = ("on the third list", "in a chain", "as another command")
ran = [c for c in C if c["status"] not in TWICE]
best = {}
for c in ran: best[c["program"]] = min(best.get(c["program"], 99), ORDER.index(kind(c)))
k = count(map(kind, ran)); p = count(best.values()); G = [count(kind(c) for c in ran if c["list"] in g) for g in GROUPS]
print("\nresult                                    lists 1-2  lists 3-5  lists 6-8   commands   programs")
for i, o in enumerate(ORDER): print(f"  {o:38s}" + "".join(f"{g[o]:11d}" for g in G) + f"{k[o]:11d} {p[i]:10d}")
print(f"  {'together':38s}" + "".join(f"{sum(g.values()):11d}" for g in G) + f"{len(ran):11d} {len(best):10d}")
print("  listed twice:", ", ".join(f"{sum(c['status'] == s for c in C)} {t}" for s, t in zip(TWICE, ("on the third list too", "as a step of another command", "in another spelling"))))
T = [c for c in C if c["tested"] == "yes"]
print(f"\ntested with the whole posture: {sum(c['posture'].startswith('whole posture') for c in T)} of {len(T)} commands")
M1, M5 = (sorted(float(c[x]) for c in T if c["status"] == "other output" and c[x]) for x in ("moved_1pct", "moved_5pct"))
middle = lambda v: (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2
print(f"printed numbers that move, middle one of {len(M1)} commands: {middle(M1):.0%} by more than 1%, {middle(M5):.0%} by more than 5%")
print("run again with the corrected 133b:", sum(bool(c["again"]) for c in C))
pages = {c["page"] for c in C if c["page"]}; tp = {c["page"] for c in T if c["page"]}; old = sorted({c["page"] for c in T if c["old_heading"] and c["page"]})
print(f"pages: {len(pages)}, with a tested command {len(tp)}, of these with the uncorrected heading of 106b or 114b {len(old)}")
def f(x):
    try: return float(x)
    except (ValueError, TypeError): return None
L = [(d, f(d["room_published"]), f(d["room_repaired"])) for d in D]
lim = [x for x in L if x[1] is not None and x[2] is not None]
met = lambda d, room: room > 0 if d["asks"].startswith("more than") else room >= 0
first = lambda d: "1" in d["lists"] or "2" in d["lists"]
ch = [d for d in D if d["change"].startswith("verdict")]
print(f"\ndeciding numbers: {len(D)} of {len({d['study'] for d in D})} studies, {len(lim)} with a limit; from lists 1-2 {sum(map(first, D))} of {len({d['study'] for d in D if first(d)})}, from the later lists alone {sum(not first(d) for d in D)}")
print("on the other side of the limit:", ", ".join(dict.fromkeys(d["study"] for d, a, b in lim if met(d, a) != met(d, b))))
print("verdict changes:", ", ".join(dict.fromkeys(d["study"] for d in ch)), "| from the later lists alone:", ", ".join(dict.fromkeys(d["study"] for d in ch if not first(d))) or "none")
mixed = [(d, a, b, f(d["room_mixed"])) for d, a, b in lim if f(d["room_mixed"]) is not None]
split = [x for x in mixed if met(x[0], x[2]) != met(x[0], x[3])]
print(f"mixed run: {len(mixed)} numbers with a limit, {len(split)} on another side than with the whole posture; studies that would end differently there, not in the whole run:", ", ".join(dict.fromkeys(d["study"] for d in D if d["mixed_verdict"])))
if "--studies" in sys.argv:
    print("\nheading of 106b or 114b:"); print("  " + "\n  ".join(old))
    print("\nroom to the limit less than half of what it was, same side:")
    for d, a, b in lim:
        if met(d, a) == met(d, b) and abs(b) < abs(a) / 2: print(f"  {d['study']}: {d['quantity']}, {d['asks']}, {d['published']} -> {d['repaired']}")
    print("\nmixed run on another side: published | mixed | whole posture")
    for d, a, b, m in split: print(f"  {d['study']}: {d['quantity']}, {d['asks']}, {d['published']} | {d['mixed']} | {d['repaired']} {'-> ' + d['mixed_verdict'] if d['mixed_verdict'] else ''}")
