"""Recomputes the numbers of theories/failed/dive-call-search.md from the tables here. python3 -I check.py  (needs nothing but Python)"""
import csv, random, pathlib
H = pathlib.Path(__file__).resolve().parent
rows = lambda n: list(csv.DictReader(open(H / n)))
print("sea, similarity .55 or more: moments won by a diving call v its decoy")
S = rows("sea.csv"); print(" ", len({r["place"] for r in S}), "places,", sum(int(r["recordings"]) for r in S if r["similarity_from"] == "0.55"), "recordings,", round(sum(float(r["hours"]) for r in S if r["similarity_from"] == "0.55")), "hours")
for r in S:
    if r["similarity_from"] == "0.55" and float(r["hours"]) >= 2: print(f"  {r['place']:13s}{float(r['hours']):7.1f} h  {r['diving_call_wins']:>5s} v {r['decoy_wins']}")
random.seed(0); T = rows("days.csv")
for p in ("gulf", "dolphins"):
    d = [(int(r["diving_call_wins"]), int(r["decoy_wins"])) for r in T if r["place"] == p]; b = []
    for _ in range(2000): q = random.choices(d, k=len(d)); b.append(sum(x for x, _ in q) / max(1, sum(y for _, y in q)))
    b.sort(); print(f"  ratio {p}: {sum(x for x, _ in d) / sum(y for _, y in d):.2f}, days redrawn {b[50]:.2f} to {b[1949]:.2f} ({len(d)} days or files with a match)")
F = rows("final.csv"); n = lambda k, R=F: sum(int(r[k]) for r in R)
print(f"last test: {n('marked')} marked quick fives, {len(F)} recordings; print {n('print_found')}, rhythm search {n('rhythm_search_found')}, both {n('both_found')}"); b = []
for _ in range(3000): q = random.choices(F, k=len(F)); b.append((n("print_found", q) - n("rhythm_search_found", q)) / n("marked", q))
b.sort(); print(f"  print less rhythm search {(n('print_found') - n('rhythm_search_found')) / n('marked'):+.2f}, recordings redrawn {b[75]:+.2f} to {b[2924]:+.2f}")
r = rows("settings.csv")[0]; print("best setting on the first half:", r)
