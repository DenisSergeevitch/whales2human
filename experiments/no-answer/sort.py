"""Tell from the runs of again.py which commands say yes too often when the partner's calls are moved.

  python3 -I experiments/no-answer/sort.py prints WORK LAID IDS.txt              after the stage `plain`: the commands that print a p or a range and open one of the two tables
  python3 -I experiments/no-answer/sort.py read WORK VALUES.csv                  every p and every range of a difference, on each table. Prints counts only
  python3 -I experiments/no-answer/sort.py screen VALUES.csv FLAGGED.txt YES.txt  the commands to run on fresh tables: flagged by the first eight, or with a published yes
  python3 -I experiments/no-answer/sort.py decide VALUES.csv DECIDED.csv         each value that depends, with its counts on the first and on the fresh tables. Also prints the commands for `all`
  python3 -I experiments/no-answer/sort.py sample VALUES.csv SAMPLE.txt          60 commands that were not flagged: those whose program and arguments have the smallest SHA-256
  python3 -I experiments/no-answer/sort.py states WORK VALUES.csv IDS.txt        what became of the commands of IDS.txt on the moved tables. Prints counts only

A p says yes at .05 or less, a range of a difference if it lies on one side of zero. A value depends on who answered whom if its line, or the one
above or below it, is another one on at least two of the first tables, while a second run on the published tables prints them again. For a
program that prints something else each time, a number of the line has to move by more than three times what it moves by itself.
Its line has to stand on three quarters of the tables that were asked for. A table on which the command stops counts as asked for.
A value moves if a number in its own line is another one on at least two of the first tables. The others are set aside (read.py).
"""
import csv
import gzip
import hashlib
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
LEAST = {20: (15, 5), 10: (8, 4)}                                  # fresh tables asked for: so many have to print the line, so many yeses are too many
HEAD = "id program arguments page file words which place kind line depends moves published again tables asked".split()
OWN = "id file which place line moves published".split()           # what decide writes of a value itself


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


def moves(plain, again, others):
    """Is a number in the line of the value itself another one on two tables or more? `depends` also goes by the lines around it."""
    a = numbers(plain[2])
    if again is None or numbers(again[2]) == a:
        return sum(numbers(x[2]) != a for x in others) >= 2
    return depends(plain, again, others)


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
        twin = {t: values.twins(often, got[t][1]) for t in tables}
        first = [t for t in d["passes"] if t in FIRST["family"] + FIRST["turned"]]            # all that were asked for, also where the command stopped
        asked = json.dumps({world: sum(t in d["passes"] for t in names) for world, names in FRESH.items()})
        sums.append((s["id"], dict(ran=1, tables=bool(tables), stops=len(d["passes"]) > 1 and not tables and not any(p[k]["code"] == "spared" for p in d["passes"].values()), value=bool(found), bare=d.get("bare", False))))
        for key in sorted(found, key=str) if tables else ():
            name = {t: twin[t].get(key[:2], key[:2]) for t in tables}
            use = {t: got[t][0][(*n, *key[2:])] for t, n in name.items() if (*n, *key[2:]) in got[t][0] and got[t][1][n] == often[key[:2]]}
            kind, value, line, near, _ = found[key]
            if kind == "range" and not any(v[4] or v[1][0] < 0 for v in (found[key], *use.values())):
                continue                                           # never below zero and never with a sign: no difference
            whole = sum(t in use for t in first) >= .75 * len(first)
            more = got.get("again", ({},))[0].get(key)
            dep, own = ("", "") if not whole else (int(f(found[key], more, [use[t] for t in first if t in use])) for f in (depends, moves))
            out.append([s["id"], s["program"], r["args"], d["page"], key[0], str(key[1])[:200], key[2], key[3], kind, line, dep, own, json.dumps(value),
                        json.dumps(more[1]) if more else "", json.dumps({t: v[1] for t, v in use.items()}), asked])
    return out, sums


def prints(work, laid, out):
    """The commands that end well on the published tables and print a p or a range, if they or an earlier command of their block open one of the two tables."""
    names, seen, ids = {str(f.relative_to(Path(laid, "family01"))) for f in Path(laid, "family01").rglob("*") if f.is_file()}, set(), set()
    for path in sorted(Path(work, "runs").glob("*.gz")):
        d, opened = json.load(gzip.open(path, "rt")), False
        for s, r in zip(d["steps"], d["passes"]["plain"]):
            opened |= bool(names & set(r["opened"]))
            if s["id"] is None or r["code"] != 0 or s["id"] in seen:
                continue
            seen.add(s["id"])
            if opened and values.of({"": r["out"], **r["files"]})[0]:
                ids.add(s["id"])
    Path(out).write_text("".join(f"{k}\n" for k in sorted(ids)))
    print(len(seen), "commands end well on the published tables.", len(ids), "of them print a p or a range and stand in a block that opens one of the two tables")


def read(work, out):
    seen, count, stands = {}, Counter(), {}
    with open(out, "w", newline="") as f, Pool(int(os.environ.get("JOBS", 3))) as pool:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(HEAD)
        for lines, sums in pool.imap(block, sorted(Path(work, "runs").glob("*.gz"))):
            new = {k for k, _ in sums} - set(seen)                 # the first block in which a command ends well
            w.writerows(x for x in lines if x[0] in new)
            seen.update((k, v) for k, v in sums if k in new)
            for x in lines:
                if x[0] in new:
                    stands[x[0]] = stands.get(x[0], False) or x[10] != ""
                    count[{1: "values that depend", 0: "values that do not", "": "values whose line does not stand in most tables"}[x[10]]] += 1
    for name, key in (("commands that ran on the published tables", "ran"), ("ran on moved tables", "tables"), ("stopped on each of them", "stops"),
                      ("ran without their assert statements", "bare"), ("print a p or a range", "value")):
        print(sum(v[key] for v in seen.values()), name)
    print(sum(v["value"] and v["tables"] for v in seen.values()), "print one and ran on moved tables")
    print(sum(not v for v in stands.values()), "of them are not judged: none of their lines stands on three quarters of the tables asked for")
    for name, n in count.items():
        print(n, name)


def rows(path):
    for r in csv.DictReader(open(path, newline="")):
        r["tables"], r["published"], r["asked"] = (json.loads(r[k]) for k in ("tables", "published", "asked"))
        r["depends"], r["moves"] = r["depends"] == "1", r["moves"] == "1"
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


def sample(path, out):
    held, some = {}, set()
    for r in rows(path):
        if r["depends"]:
            held[r["id"]] = f"{r['program']} {r['arguments']}"
            if flagged(r):
                some.add(r["id"])
    rest = sorted(set(held) - some, key=lambda k: hashlib.sha256(held[k].encode()).hexdigest())
    Path(out).write_text("".join(f"{k}\n" for k in sorted(rest[:60], key=int)))
    print(len(rest), "commands with a value that depends, none of them flagged.", min(60, len(rest)), "drawn")


def states(work, path, ids):
    """Each command counts where it first ends well on the published tables."""
    ids, seen, count, lines = {int(x) for x in Path(ids).read_text().split()}, set(), Counter(), {}
    for r in csv.DictReader(open(path, newline="")):
        lines.setdefault(int(r["id"]), set()).add(r["depends"])
    for f in sorted(Path(work, "runs").glob("*.gz")):
        d = json.load(gzip.open(f, "rt"))
        for k, (s, r) in enumerate(zip(d["steps"], d["passes"]["plain"])):
            if s["id"] not in ids - seen or r["code"] != 0:
                continue
            seen.add(s["id"])
            have = lines.get(s["id"])
            if not any(p[k]["code"] == 0 for name, p in d["passes"].items() if name not in ("plain", "again")):
                count["stop on every table"] += 1
            elif not have:
                count["print only ranges that never go below zero"] += 1
            else:
                count["have a value that depends" if "1" in have else "have none that depends" if "0" in have else "are not judged: no line stands on three quarters of the tables"] += 1
    print(len(seen), "commands:", *(f"\n  {n} {name}" for name, n in count.most_common()))


def decide(path, out):
    often, few = {w: set() for w in FRESH}, {w: set() for w in FRESH}
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(OWN + ["published_yes"] + [f"first_{world}" for world in FIRST] + [f"{world}_{x}" for world in FRESH for x in ("yes", "tables", "asked", "as_strong")] + ["too_often_in", "too_few_tables_in"])
        for r in rows(path):
            if not r["depends"]:
                continue
            line, where, lack = [], [], []
            for world, names in FRESH.items():
                yes, n = count(r, names)
                v = [r["tables"][t] for t in names if t in r["tables"]]
                strong = sum(x <= r["published"] if r["kind"] == "p" else values.yes("range", x) and (x[0] > 0) == (sum(r["published"]) > 0) for x in v)
                asked = r["asked"][world]
                line += [yes, n, asked, strong]
                if asked and (world == "all" or world in flagged(r)):              # flagged by the first eight. Only then does the count decide
                    least, many = LEAST[asked]
                    if n < least:
                        lack.append(world)
                        few[world].add(r["id"])
                    elif yes >= many:
                        where.append(world)
                        often[world].add(r["id"])
            own = [r["id"], r["file"], r["which"], r["place"], " ".join(r["line"].split()), int(r["moves"]), json.dumps(r["published"])]
            w.writerow([*own, int(values.yes(r["kind"], r["published"])), *(count(r, names)[0] for names in FIRST.values()), *line, " ".join(where), " ".join(lack)])
    for world, ids in often.items():
        print(len(ids), "commands say yes too often in", world)
        print(" ", len(few[world] - ids), "more are not judged there: a flagged value stands on too few of the tables asked for")
    print("to run in all:", " ".join(sorted(often["family"], key=int)))


if __name__ == "__main__":
    if sys.argv[1:] == ["--help"]:
        print(__doc__)
    elif len(sys.argv) in (4, 5) and sys.argv[1] in ("prints", "read", "screen", "decide", "sample", "states") and len(sys.argv) == 4 + (sys.argv[1] in ("prints", "screen", "states")):
        dict(prints=prints, read=read, screen=screen, decide=decide, sample=sample, states=states)[sys.argv[1]](*sys.argv[2:])
    else:
        sys.exit(__doc__)
