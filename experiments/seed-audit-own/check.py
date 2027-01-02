"""A second count, written from plan.md. It does not import run.py or tally.py.

  python3 check.py [WORK]      run in a checkout with its history; exits 1 on the first kind of mismatch it collects

Without WORK: the list of studies from git, the published numbers against the committed result files, every class in
studies.csv from values.csv, and whether stage 2 and stage 3 went to the entries that the plan names.
With WORK (the folder of run.py): also every number and word in values.csv against the raw output of its run.
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
bad = []


def same(what, a, b):
    if a != b:
        bad.append(f"{what}: {a!r} is not {b!r}")


def table(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


numbers, values = table(HERE / "numbers.csv"), table(HERE / "values.csv")
studies = {r["study"]: r for r in table(HERE / "studies.csv")}

# steps 1 to 4 of "Which studies"
added = git("log", "--author=Ilya Lebedev", "--diff-filter=A", "--name-only", "--format=", "--", "experiments/").split()
units = {}
for f in added:
    if f.endswith(".py") and not f.startswith("experiments/seed-audit-own/") and (ROOT / f).exists():
        units.setdefault(f.split("/")[1], []).append(f)
same("step 2, studies", len(units), len(studies))
same("step 2, names", sorted(units), sorted(studies))
draws = re.compile(r"\brandom\.|default_rng|np\.random|from random import")
own = {u for u, fs in units.items() if any(draws.search((ROOT / f).read_text(errors="replace")) for f in fs)}
loaders = {u for u in units if u not in own}  # these load other programs: the plan counts the draws of those
print("no random call in own files:", ", ".join(sorted(loaders)))
for u in loaders:
    same(f"{u} without own draws is left out", studies[u]["status"].startswith("left out"), True)
bad_results = {"too slow", "error", "input missing", "no seed set"}
covered = {r["program"].split("/")[1] for r in table(ROOT / "experiments/seed-audit/commands.csv") if r["result"] not in bad_results}
same("step 4", sorted(covered & set(units)), sorted(s for s, r in studies.items() if r["status"].startswith("left out, step 4")))

# values.csv by entry and seed set
runs = {}
for r in values:
    got = runs.setdefault(r["study"], {}).setdefault(r["seeds"], {"word": None, "values": {}, "sides": {}})
    if r["name"] == "word":
        got["word"] = r["value"]
    else:
        x, limit = float(r["value"]), float(r["limit"])
        met = {"<": x < limit, "<=": x <= limit, ">": x > limit, ">=": x >= limit}[r["op"]]
        same(f"{r['study']} {r['seeds']} {r['name']} rule", "met" if met else "not met", r["rule"])
        got["values"][r["name"]], got["sides"][r["name"]] = x, met

# the published run gives the published numbers: numbers.csv, and the committed result file where there is one
for r in numbers:
    entry, study = r["study"], r["study"].split(":")[0]
    if entry not in runs:
        continue
    if r["kind"] == "number":
        x = runs[entry]["0"]["values"][r["name"]]
        same(f"{entry} {r['name']} published", abs(x - float(r["published"])) <= 5.1e-4 * abs(x), True)
    committed = ROOT / "experiments" / study / ("repaired.json" if ":" in entry else "results.json")
    if committed.exists() and not r["where"].startswith("re:"):
        x = json.loads(committed.read_text())
        for key in r["where"].split("."):
            x = x[int(key)] if isinstance(x, list) else x[key]
        now = runs[entry]["0"]["values"][r["name"]] if r["kind"] == "number" else None
        if r["kind"] == "number":
            same(f"{entry} {r['name']} committed", f"{now:.6g}", f"{float(x):.6g}")
        else:
            same(f"{entry} word committed holds {x}", str(x) in runs[entry]["0"]["word"].split(" | "), True)


def window(r):
    L, B = float(r["limit"]), float(r["draws"])
    if r["type"] == "p":
        return 3 * (L * (1 - L) / B) ** .5
    if r["type"] == "ci":
        return 2 * float(r["width"]) / B ** .5
    if r["type"] == "count":
        return 3 * (B * (L / B) * (1 - L / B)) ** .5
    return 3 * abs(L) / (2 * B) ** .5


def differs(a, b):
    return a["word"] != b["word"], a["sides"] != b["sides"]


# stage 2, stage 3 and the classes
rank = {"holds": 0, "number on its limit": 1, "word hangs on the draw": 2, "word on the wrong side": 3}
classes = {}
for entry, sets in runs.items():
    if not any(r["study"] == entry and r["kind"] == "number" for r in numbers):
        same(f"{entry} has no draw in the rule", studies[entry]["status"], "no draw in the rule")
        continue
    base = sets["0"]
    first = [sets[k] for k in ("1", "2") if k in sets]
    near = any(r["turns"] == "yes" and abs(base["values"][r["name"]] - float(r["limit"])) <= window(r)
               for r in numbers if r["study"] == entry and r["kind"] == "number")
    wanted = near or any(any(differs(base, s)) for s in first)
    later = [k for k in sets if k.isdigit() and int(k) > 2]
    same(f"{entry} sent to stage 2", bool(later), wanted)
    others = [s for k, s in sets.items() if k.isdigit() and k != "0"]
    words = sum(differs(base, s)[0] for s in others)
    sides = sum(differs(base, s)[1] for s in others)
    same(f"{entry} stage 3 needed and reported", bool(words or sides), "more" in sets or "not run" in studies[entry.split(":")[0]]["more"])
    name = ("word on the wrong side" if 2 * words > len(others) else "word hangs on the draw") if words else "number on its limit" if sides else "holds"
    study = entry.split(":")[0]
    if study not in classes or rank[name] > rank[classes[study][0]]:
        classes[study] = (name, len(others) + 1, words, sides)
for study, got in classes.items():
    row = studies[study]
    same(f"{study} class", got, (row["result"], int(row["sets"]), int(row["words"]), int(row["sides"])))
same("studies judged", sorted(classes), sorted(s for s, r in studies.items() if r["status"] == "run"))

if sys.argv[1:]:
    work, seen = Path(sys.argv[1]), 0
    for entry, sets in runs.items():
        mine = [r for r in numbers if r["study"] == entry]
        for k, got in sets.items():
            folder = work / entry.replace(":", "-")
            words = []
            for r in mine:
                if r["where"].startswith("re:"):
                    x = re.search(r["where"][3:], (folder / f"{k}.txt").read_text())[1]
                else:
                    x = json.loads((folder / f"{k}.json").read_text())
                    for key in r["where"].split("."):
                        x = x[int(key)] if isinstance(x, list) else x[key]
                if r["kind"] == "word":
                    words.append(str(x))
                else:
                    same(f"{entry} {k} {r['name']} raw", abs(float(x) - got["values"][r["name"]]) <= 1e-8 * abs(float(x)), True)
                seen += 1
            same(f"{entry} {k} word raw", " | ".join(words), got["word"])
    print(seen, "raw values and words compared")

tally = {}
for r in studies.values():
    key = r["result"] or r["status"]
    tally[key] = tally.get(key, 0) + 1
print(len(studies), "studies:", ", ".join(f"{n} {k}" for k, n in sorted(tally.items())))
print("\n".join(bad) if bad else "check: all agree")
sys.exit(1 if bad else 0)
