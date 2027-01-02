"""Recount the page of the echo toolbox from its tables. Standard library only.

    python3 -I experiments/echo-toolbox/check.py"""
import collections
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "check-calls.csv")))
old = {(r["collection"], r["file"], r["order_in_file"]) for r in rows if r["scored"]}
new = {(r["collection"], r["file"], r["order_in_file"]) for r in rows if r["word"] == "echo"}
print(f"check: {len(rows)} calls; scored rule {len(old)}, found again {len(old & new)}, new {len(new - old)}: {sorted(f for _, f, _ in new - old)}, lost {sorted(f for _, f, _ in old - new)}")
print("  words:", dict(collections.Counter(r["word"] for r in rows)))
gates = []
for r in csv.DictReader(open(HERE / "check-gates.csv")):
    n, low = int(r["controls"]), int(r["controls_p_below_01"])
    passed = n >= 50 and low / n <= .02
    gates.append(passed == (r["asked"] == "pass"))
    print(f"  control {r['collection']}: {low} of {n} moved looks under .01 ({low / n:.2%}, at most 2%): {'passed' if passed else 'failed'}, asked: {r['asked']}")
overlap = len(old & new) >= 17 and len(new - old) <= 2
print("  ", "PASSED" if overlap and len(gates) == 3 and all(gates) else "MISSED", "(asked: 17 of 19 or more, 2 new or fewer, both controls passed, the control of 2018 failed)")

if (HERE / "mark-collections.csv").exists():
    t = collections.Counter()
    chance = [0.0, 0.0]
    for r in csv.DictReader(open(HERE / "mark-collections.csv")):
        for k in ("calls", "python", "rust", "both"):
            t[k] += int(r[k])
        chance[0] += float(r["chance_python"])
        chance[1] += float(r["chance_rust"])
        if int(r["calls"]) >= 50:
            print(f"  {r['collection']}: {r['calls']} calls, marked {r['python']} and {r['rust']}, both {r['both']}")
    same = 1 - (t["python"] + t["rust"] - 2 * t["both"]) / t["calls"]
    found, right = t["both"] / t["python"], t["both"] / t["rust"]
    ok = same >= .98 and found >= .9 and right >= .9 and abs(t["rust"] / t["python"] - 1) <= .05 and abs(chance[1] / chance[0] - 1) <= .05
    print(f"mark: {t['calls']} calls; Python {t['python']}, Rust {t['rust']}, both {t['both']}; same answer {same:.2%}, found {found:.1%}, right {right:.1%}; expected from moved distances {chance[0]:.1f} and {chance[1]:.1f}: {'PASSED' if ok else 'MISSED'}")

ships = collections.defaultdict(list)
for r in csv.DictReader(open(HERE / "ship.csv")):
    if r["heard"] == "yes":
        ships[r["ship"]].append(r)
    else:
        ships[r["ship"]]
heard = [s for s, v in ships.items() if v]
good = [s for s in heard if all(int(v["error_map"]) <= 10 and int(v["error_map"]) < int(v["error_flat"]) and int(v["error_map"]) < int(v["error_constant"]) for v in ships[s])]
print(f"ship: {len(ships)} ships, heard {len(heard)}, passed {len(good)}: {'NO VERDICT' if len(heard) < 3 else 'PASSED' if len(good) >= 3 else 'NOT PASSED'} (3 heard and 3 passed asked)")
