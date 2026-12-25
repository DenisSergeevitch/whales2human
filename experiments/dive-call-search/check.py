"""Recomputes the numbers of theories/failed/dive-call-search.md from the tables here. python3 -I check.py  (needs nothing but Python)"""
import csv, random, pathlib
H = pathlib.Path(__file__).resolve().parent
rows = lambda n: list(csv.DictReader(open(H / n)))
print("sea, similarity .55 or more: moments won by a diving call v its decoy")
S = rows("sea.csv"); print(" ", len({r["place"] for r in S}), "places,", sum(int(r["recordings"]) for r in S if r["similarity_from"] == "0.55"), "recordings,", round(sum(float(r["hours"]) for r in S if r["similarity_from"] == "0.55")), "hours")
for r in S:
    if r["similarity_from"] == "0.55" and (float(r["hours"]) >= 2 or "dominica" in r["place"]): print(f"  {r['place']:44s}{float(r['hours']):7.1f} h  {r['diving_call_wins']:>5s} v {r['decoy_wins']}")
print("Dominica by source, six random draws of decoys: wins, decoy wins, 1 - decoy/wins; then the same wins that start at a marked call")
G = {}
for r in rows("dominica.csv"): G.setdefault((r["similarity_from"], r["source"]), []).append([int(r[k]) for k in ("diving_call_wins", "decoy_wins", "wins_at_marked_call", "decoy_at_marked_call")])
for (f, k), v in G.items():
    if f in ("0.55", "0.65"):
        span = lambda i: f"{min(x[i] for x in v)} to {max(x[i] for x in v)}"
        c = [1 - x[1] / x[0] for x in v if x[0]]
        print(f"  {f} {k:34s} {span(0)} v {span(1)}, " + (f"{min(c):.2f} to {max(c):.2f}" if c else "no wins") + f"; at marked calls {span(2)} v {span(3)}")
random.seed(0)
def ratio(name, days):
    b = []
    for _ in range(2000): q = random.choices(days, k=len(days)); b.append(sum(x for x, _ in q) / max(1, sum(y for _, y in q)))
    b.sort(); print(f"  {name}: {sum(x for x, _ in days)} v {sum(y for _, y in days)}, ratio {sum(x for x, _ in days) / sum(y for _, y in days):.2f}, days redrawn {b[50]:.2f} to {b[1949]:.2f} ({len(days)} days with a match)")
ratio("Gulf", [(int(r["diving_call_wins"]), int(r["decoy_wins"])) for r in rows("days.csv")])
P = rows("dolphins.csv")
for name, k in (("Palmyra 2006", lambda c: c == "palmyra102006"), ("Palmyra 2007", lambda c: c == "palmyra092007FS192"), ("other dolphins", lambda c: "palmyra" not in c)):
    d = {}
    for r in P:
        if k(r["campaign"]): v = d.setdefault(r["date"], [0, 0]); v[0] += int(r["diving_call_wins"]); v[1] += int(r["decoy_wins"])
    print(f"  {name}: {sum(float(r['hours']) for r in P if k(r['campaign'])):.1f} h, {len(d)} days, {sum(v[0] for v in d.values())} v {sum(v[1] for v in d.values())}")
    if name == "Palmyra 2006": ratio(name, [v for v in d.values() if sum(v)]); print("    days on which diving calls won more often:", sum(x > y for x, y in d.values()))
print("marked calls found, without calls that the patterns came from")
h = {}
for r in rows("halves.csv"):
    for s in ("all", "short clips" if r["source"] == "short clips" else "everything else"):
        v = h.setdefault((r["half"].split()[0], r["setting"].split(":")[0], int(r["false_per_100h"]), s), [0, 0]); v[0] += int(r["found"]); v[1] += int(r["marked"])
for (a, s, f, w), (x, n) in h.items():
    if w == "all" or s == "chosen": print(f"  {a:6s} half, {s:11s} at {f:2d} false per 100 h, {w}: {x} of {n}")
F = rows("final.csv"); n = lambda k, R=F: sum(int(r[k]) for r in R)
print(f"last test: {n('marked')} marked quick fives, {len(F)} recordings; print {n('print_found')}, rhythm search {n('rhythm_search_found')}, both {n('both_found')}"); b = []
for _ in range(3000): q = random.choices(F, k=len(F)); b.append((n("print_found", q) - n("rhythm_search_found", q)) / n("marked", q))
b.sort(); print(f"  print less rhythm search {(n('print_found') - n('rhythm_search_found')) / n('marked'):+.2f}, recordings redrawn {b[75]:+.2f} to {b[2924]:+.2f}")
r = rows("settings.csv")[0]; print("best setting on the first half:", r)
