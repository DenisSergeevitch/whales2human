"""Added after the review: which types of call the quick starts near the surface are. Rows and rules of tags.py.
Usage: by_type.py S19A.csv dialogues.csv DEPTH_DIR [MORE_DEPTH_DIRS]"""
import collections
import contextlib
import io
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tags
from common import quick_opening

with contextlib.redirect_stdout(io.StringIO()):
    R = tags.every_depth()
for r in R:
    r["quick"], r["down"] = quick_opening(r["gaps"]), r["way"] == "down"
count = lambda v: ", ".join(f"{k} {n}" for k, n in collections.Counter(v).most_common())
top = [r for r in R if not r["down"] and r["depth"] <= 10]
fast = [r for r in top if r["quick"]]
print(f"not going down, 10 m or shallower: {len(fast)} quick starts of {len(top)} calls")
print("  by type:", count(r["kind"] for r in fast))
print("  by whale:", count(r["who"] for r in fast))
print("  a stay of 20 min below 10 m began within 5 min after", sum(r["soon"] for r in fast), "of them, by type:", count(r["kind"] for r in fast if r["soon"]))
rest = [r for r in top if r["kind"] != "10i"]
print(f"  without 10i: {sum(r['quick'] for r in rest)} of {len(rest)} ({sum(r['quick'] for r in rest) / len(rest):.1%})")
ten = [r for r in R if r["kind"] == "10i"]
print(f"all 10i: {len(ten)}, quick start {sum(r['quick'] for r in ten)}, going down {sum(r['down'] for r in ten)}, 10 m or shallower and not going down {sum(r in top for r in ten)}")
for name, v in (("all calls", R), ("a quick start", [r for r in R if r["quick"]]), ("a quick start other than 10i", [r for r in R if r["quick"] and r["kind"] != "10i"]), ("a slower start", [r for r in R if not r["quick"]])):
    print(f"going down, {name}: {sum(r['down'] for r in v)} of {len(v)} ({sum(r['down'] for r in v) / len(v):.0%})")
