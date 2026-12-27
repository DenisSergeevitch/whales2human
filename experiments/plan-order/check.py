#!/usr/bin/env python3
"""Second look at rows.csv with git's own ancestry test. Shares no code with order.py.

python3 -I experiments/plan-order/check.py
"""
import csv, pathlib, subprocess

HERE = pathlib.Path(__file__).resolve().parent
BASE = "d829e5e8f"


def run(*a):
    return subprocess.run(["git", "-C", str(HERE), *a], capture_output=True, text=True, errors="replace")


touched, now = {}, None        # path -> oldest commit that names it, renames not followed
for line in run("log", "--topo-order", "--no-renames", "--name-only", "--format=@%H", BASE).stdout.splitlines():
    if line.startswith("@") and len(line) == 41:
        now = line[1:]
    elif line:
        touched[line] = now     # newest first, so the last one kept is the oldest


def oldest(path):
    """A page is also looked for in the other theories folder."""
    names = [path] + [path.replace(a, b) for a, b in (("/failed/", "/current/"), ("/current/", "/failed/")) if a in path]
    found = [touched[n] for n in names if n in touched]
    if not found:               # added inside a merge commit
        found = run("log", "--full-history", "--topo-order", "--format=%H", BASE, "--", ":/" + path).stdout.split()[-1:]
    if len(found) == 2 and run("merge-base", "--is-ancestor", found[1], found[0]).returncode == 0:
        return found[1]
    return found[0]


strict = total = differ = 0
for r in csv.DictReader(open(HERE / "rows.csv", encoding="utf-8")):
    if not r["plan"]:
        continue
    total += 1
    plan, page = oldest(r["plan"]), oldest(r["page"])
    older = plan != page and run("merge-base", "--is-ancestor", plan, page).returncode == 0
    strict += older
    if plan[:12] != r["plan_commit"]:
        differ += 1
        print("other birth of the plan:", r["page"], plan[:9], "instead of", r["plan_commit"][:9])
    if older != (r["order"] == "plan first"):
        print(("plan before page: " if older else "plan not before page: ") + r["page"], "| listed as", r["order"])
print(f"{total} pages with a plan file; plan is a strict ancestor of the page itself on {strict}; "
      f"{differ} plans with another birth")
