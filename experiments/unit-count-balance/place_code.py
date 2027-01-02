"""Show that LocName of S28V splits Dominica calls by length, and score the frozen plan again with the long calls back.

python3 -I experiments/unit-count-balance/place_code.py /path/to/rsos211737_si_002.xlsx

Needs openpyxl 3.1.5. run.py stays as it was."""

from collections import Counter, defaultdict
from pathlib import Path
import runpy
import sys

from openpyxl import load_workbook

path = Path(sys.argv[1])
scorer = runpy.run_path(str(Path(__file__).with_name("run.py")), run_name="scorer")
published = scorer["analyze"](path)

workbook = load_workbook(path, read_only=True, data_only=True)
values = iter(workbook["FULL"].values)
header = next(values)
rows = [dict(zip(header, row)) for row in values]
workbook.close()

places = defaultdict(set)
for row in rows:
    places[row["REC"]].add(row["LocName"])
mixed = {rec for rec, names in places.items() if {"DOM", "CAR"} <= names}
inside = [row for row in rows if row["REC"] in mixed]

print("Calls by clicks and place code")
for name, chosen in ("all DOM", [r for r in rows if r["LocName"] == "DOM"]), ("all CAR", [r for r in rows if r["LocName"] == "CAR"]):
    count = Counter("3 to 9" if int(r["NumClicks"]) < 10 else "10 to 12" for r in chosen)
    print(f"  {name}: {count['3 to 9']} of 3 to 9 clicks, {count['10 to 12']} of 10 to 12")
print(f"  {len(mixed)} recordings have both codes, with {sum(r['LocName'] == 'CAR' for r in inside)} of the CAR calls")
years = Counter((int(r["Year"]), r["LocName"]) for r in rows if r["LocName"] in ("DOM", "CAR") and int(r["NumClicks"]) >= 10)
print("  calls of 10 to 12 clicks by year: " + ", ".join(f"{year} {name} {n}" for (year, name), n in sorted(years.items())))

load = scorer["analyze"].__globals__["load"]


def with_long_calls(source):
    visits, ambiguous, audit = load(source)
    for day, calls in visits.items():
        visits[day] = [("DOM" if place == "CAR" and rec in mixed else place, unit, rec, clicks) for place, unit, rec, clicks in calls]
    return visits, ambiguous, audit


scorer["analyze"].__globals__["load"] = with_long_calls
restored = scorer["analyze"](path)

for title, result in ("As published, place code DOM", published), ("With CAR calls of the same recordings", restored):
    score, units = result["balanced"], result["units"]
    nearest = [u for i, u in enumerate(units) if min(range(len(units)), key=lambda j: result["balanced_distances"][i][j]) == i]
    print(title)
    print(f"  calls on the ten dates: {sum(day[2] for days in result['panels'].values() for day in days)}")
    print(f"  distance {float(score['observed']):.6f}, mean of all pairings {float(score['mean']):.6f}, reduction {100 * float(score['reduction']):.2f}%")
    print(f"  as close or closer: {score['unrestricted_tail'][0]}/{score['unrestricted_tail'][1]}, same calendar gap {score['calendar_tail'][0]}/{score['calendar_tail'][1]}")
    row = [float(x) for x in result["balanced_distances"][units.index("V")]]
    print(f"  groups closest to themselves: {', '.join(nearest) or 'none'} (V to U {row[units.index('U')]:.6f}, V to V {row[units.index('V')]:.6f})")
    print(f"  the plan: {result['verdict']}")
