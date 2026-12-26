"""Tell from the runs of again.py which commands say yes too often where no whale can have answered another.

  python3 -I experiments/no-answer/sort.py read WORK VALUES.csv                  every p and every range of a difference, on each table. Prints counts only
  python3 -I experiments/no-answer/sort.py screen VALUES.csv FLAGGED.txt YES.txt  the commands to run on fresh tables: flagged by the first eight, or with a published yes
  python3 -I experiments/no-answer/sort.py decide VALUES.csv DECIDED.csv         each p and range with its count on the fresh tables. Also prints the commands for `all`

A p says yes at .05 or less, a range of a difference if it lies on one side of zero. A value depends on who answered whom if its line, or the one
above or below it, is another one on at least two of the first tables, while a second run on the published tables prints them again. For a
program that prints something else each time, a number of the line has to move by more than three times what it moves by itself.
"""
import csv
import gzip
import json
import os
import re
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import values  # noqa: E402

csv.field_size_limit(10 ** 9)
FIRST = {world: [f"{world}{n:02d}" for n in range(1, 9)] for world in ("family", "turned")}
FRESH = {"family": [f"family{n:02d}" for n in range(9, 29)], "turned": [f"turned{n:02d}" for n in range(9, 29)], "all": [f"all{n:02d}" for n in range(1, 21)]}
HEAD = "id program arguments page file words which place kind line depends published again tables".split()


def numbers(line):
    return [values.number(m[0]) for m in values.NUMBER.finditer(line)]


def depends(plain, again, others):
    """Is this value, seen with the lines around it, another one on two tables or more? Each is (kind, value, line, near, sign)."""
    if again is None or again[3] == plain[3]:
        return sum(x[3] != plain[3] for x in others) >= 2
    a, b, count = numbers(plain[2]), numbers(again[2]), 0
    for x in others:
        c = numbers(x[2])
        count += len(c) == len(a) == len(b) and any(None not in (u, v, w) and abs(w - u) > 3 * abs(v - u) + 1e-9 for u, v, w in zip(a, b, c))
    return count >= 2


def block(path):
    """The rows of one block, and what was counted on the way."""
    out, sums, d = [], [], json.load(gzip.open(path, "rt"))
    for k, (s, r) in enumerate(zip(d["steps"], d["passes"]["plain"])):
        if s["id"] is None or r["code"] != 0:
            continue
        passes = {name: p[k] for name, p in d["passes"].items() if p[k]["code"] == 0}
        tables = sorted(set(passes) - {"plain", "again"})
        got = {name: values.of({"": p["out"], **p["files"]}) for name, p in passes.items() if name in ("plain", "again") or tables}
        found, often = got["plain"]
        sums.append((s["id"], dict(ran=1, tables=bool(tables), stops=len(d["passes"]) > 1 and not tables, value=bool(found), bare=d.get("bare", False))))
        for key in sorted(found, key=str) if tables else ():
            use = {t: got[t][0][key] for t in tables if key in got[t][0] and got[t][1][key[:2]] == often[key[:2]]}
            kind, value, line, near, _ = found[key]
            if kind == "range" and not any(v[4] or v[1][0] < 0 for v in (found[key], *use.values())):
                continue                                           # never below zero and never with a sign: no difference
            first = [t for t in tables if t in FIRST["family"] + FIRST["turned"]]
            whole = sum(t in use for t in first) >= .75 * len(first)
            more = got.get("again", ({},))[0].get(key)
            dep = "" if not whole else int(depends(found[key], more, [use[t] for t in first if t in use]))
            out.append([s["id"], s["program"], r["args"], d["page"], key[0], str(key[1])[:200], key[2], key[3], kind, line, dep, json.dumps(value),
                        json.dumps(more[1]) if more else "", json.dumps({t: v[1] for t, v in use.items()})])
    return out, sums


def read(work, out):
    seen, count = {}, Counter()
    with open(out, "w", newline="") as f, Pool(int(os.environ.get("JOBS", 3))) as pool:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(HEAD)
        for lines, sums in pool.imap(block, sorted(Path(work, "runs").glob("*.gz"))):
            new = {k for k, _ in sums} - set(seen)                 # the first block in which a command ends well
            w.writerows(x for x in lines if x[0] in new)
            seen.update((k, v) for k, v in sums if k in new)
            for x in lines:
                if x[0] in new:
                    count[{1: "values that depend", 0: "values that do not", "": "values whose line does not stand in most tables"}[x[10]]] += 1
    for name, key in (("commands that ran on the published tables", "ran"), ("ran on tables without answers", "tables"), ("stopped on each of them", "stops"),
                      ("ran without their assert statements", "bare"), ("print a p or a range", "value")):
        print(sum(v[key] for v in seen.values()), name)
    print(sum(v["value"] and v["tables"] for v in seen.values()), "print one and ran on tables without answers")
    for name, n in count.items():
        print(n, name)


def rows(path):
    for r in csv.DictReader(open(path, newline="")):
        r["tables"], r["published"], r["depends"] = json.loads(r["tables"]), json.loads(r["published"]), r["depends"] == "1"
        yield r


def count(r, names):
    """On how many of these tables does it say yes, and how many print the line?"""
    got = [values.yes(r["kind"], r["tables"][t]) for t in names if t in r["tables"]]
    return sum(got), len(got)


def flagged(r):
    return [world for world, names in FIRST.items() if count(r, names)[0] >= 3]


def screen(path, out, claims):
    held, some, yes = set(), {}, set()
    for r in rows(path):
        if r["depends"]:
            held.add(r["id"])
            for world in flagged(r):
                some.setdefault(world, set()).add(r["id"])
            if values.yes(r["kind"], r["published"]):
                yes.add(r["id"])
    either = set().union(*some.values())
    for f, ids in ((out, either), (claims, yes)):
        Path(f).write_text("".join(f"{k}\n" for k in sorted(ids, key=int)))
    print(len(held), "commands with a value that depends on who answered whom.", ", ".join(f"{len(v)} flagged in {k}" for k, v in sorted(some.items())), f"({len(either)} in one or both).",
          len(yes), "with a published yes,", len(yes & either), "of them flagged")


def decide(path, out):
    often, more = {w: set() for w in FRESH}, set()
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("id program arguments page kind line published published_yes".split() + [f"{world}_{x}" for world in FRESH for x in ("yes", "tables", "as_strong")] + ["too_often_in"])
        for r in rows(path):
            if not r["depends"] or not any(t in r["tables"] for names in FRESH.values() for t in names):
                continue
            line, where = [], []
            for world, names in FRESH.items():
                yes, n = count(r, names)
                v = [r["tables"][t] for t in names if t in r["tables"]]
                strong = sum(x <= r["published"] if r["kind"] == "p" else values.yes("range", x) and (x[0] > 0) == (sum(r["published"]) > 0) for x in v)
                line += [yes, n, strong]
                if n >= 15 and yes >= 5 or 8 <= n <= 10 and yes >= 4:
                    if world == "all" or world in flagged(r):      # the first eight and the fresh ones both
                        where.append(world)
                        often[world].add(r["id"])
            w.writerow([r[k] for k in ("id", "program", "arguments", "page", "kind", "line")] + [json.dumps(r["published"]), int(values.yes(r["kind"], r["published"])), *line, " ".join(where)])
    for world, ids in often.items():
        print(len(ids), "commands say yes too often in", world)
    print("to run in all:", " ".join(sorted(often["family"], key=int)))


if __name__ == "__main__":
    if sys.argv[1:] == ["--help"]:
        print(__doc__)
    elif len(sys.argv) in (4, 5) and sys.argv[1] in ("read", "screen", "decide") and len(sys.argv) == 4 + (sys.argv[1] == "screen"):
        dict(read=read, screen=screen, decide=decide)[sys.argv[1]](*sys.argv[2:])
    else:
        sys.exit(__doc__)
