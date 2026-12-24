"""Where do the rebuilt W02 excursions differ from the published 45?

Usage: python3 -I experiments/from-words/trace.py DIALOGUES.csv   (from the repository root)
Rows of the rebuilt first calls are listed below as the rebuild printed them.
"""
import csv
import sys

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")))
published = {int(r["dialogue_row"]): r for r in csv.DictReader(open("experiments/dive-events.csv", encoding="utf-8", newline=""))}
other_first = {1306: 1309, 1550: 1553, 2259: 2266, 2392: 2398, 2547: 2552}
extra = [2378, 3401, 3434, 3479, 3496, 3573]


def gaps(r):
    return [float(r[f"ICI{k}"] or 0) for k in range(1, 29)]


def copies(n):
    """Wearer rows on another tag of the date with the same clicks within 2 ms."""
    a = rows[n - 2]
    return [m + 2 for m, b in enumerate(rows) if b["REC"][:5] == a["REC"][:5] and b["REC"][:6] != a["REC"][:6]
            and b["nClicks"] == a["nClicks"] and max(abs(x - y) for x, y in zip(gaps(a), gaps(b))) < .002]


for name, group in (("same excursion, another first call", other_first), ("excursions not in the published 45", extra)):
    print(name)
    for n in group:
        c = copies(n)
        span = sum(gaps(rows[n - 2])[:4])
        print(f"  row {n} {rows[n - 2]['REC'][:6]} opening {1000 * span:.0f} ms, copies on another tag {[(m, 'wearer' if rows[m - 2]['Whale'] == '1' else 'role ' + rows[m - 2]['Whale']) for m in c]}"
              + (f", published row {group[n]} fast {published[group[n]]['fast']} away {published[group[n]]['away']}" if isinstance(group, dict) else ""))
