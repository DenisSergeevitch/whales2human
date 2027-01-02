"""Recount the page from its two tables. Standard library only: python3 -I experiments/echo-clicks/check.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "bahamas.csv")))
nums = lambda text: [int(x) for x in text.split()]
print("Bahamas groups of four peaks:", len(rows))
for name in ("flagged", "moved_30", "moved_45", "moved_m30", "moved_m45"):
    kinds = [r[f"origin_{n}"] for r in rows for n in nums(r[name])]
    e, d = kinds.count("echo"), kinds.count("direct")
    print(f"{name}: {len(kinds)} clicks, {e} echoes, {d} direct, {kinds.count('unknown')} unknown; right among known {e / (e + d):.0%}")
near = [(r[f"origin_{n}"], n in nums(r["flagged"])) for r in rows for n in nums(r["candidate_clicks"])]
echo = [hit for kind, hit in near if kind == "echo"]
print(f"echoes among known without the check: {len(echo) / sum(k != 'unknown' for k, _ in near):.0%}; true echoes found: {sum(echo)} of {len(echo)}")
total = [0, 0, 0.0]
for r in sorted(csv.DictReader(open(HERE / "collections.csv")), key=lambda r: float(r["by_chance"]) - float(r["flagged"])):
    n, k, c = int(r["calls"]), int(r["flagged"]), float(r["by_chance"])
    total = [total[0] + n, total[1] + k, total[2] + c]
    if n >= 50:
        print(f"{r['collection']}: {n} calls, {k} flagged, {c:.0f} by chance")
print(f"all: {total[0]} calls, {total[1]} flagged, {total[2]:.0f} by chance")
