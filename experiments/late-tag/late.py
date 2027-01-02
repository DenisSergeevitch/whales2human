"""Which published programs set the codas of sw16_133a beside the wrong two hours of its movement, and what do they print with the clock right?

  python3 experiments/late-tag/late.py copies D COPIES          write the changed copies of the coda table of S01
  python3 experiments/late-tag/late.py pick                     count and name the programs that are looked at. Nothing is run
  python3 experiments/late-tag/late.py run WORK D COPIES [nothing | all] [SECONDS] [PART]
                                                                run their published commands on the published table and on the copies, for at
                                                                most SECONDS each (90), and only programs whose path holds PART
  python3 experiments/late-tag/late.py sort WORK [OUT.csv]      the class of every command
  python3 experiments/late-tag/late.py show WORK COPY PART      the lines that differ, for programs whose path holds PART

Start it in the root of a checkout, with the inputs of experiments/inputs.sha256 in D. The commands are those of the pages, read and compared by
tools/rerun.py (@Danikanik and @sergey-nechaev). Here it only gets another choice of programs, links in place of copies of the inputs, and a rule
that spares a second run to programs that never open the table and a record of that day. This runs programs of many authors: use a container
without network and without credentials. The plan is beside this file."""
import csv
import json
import os
import queue
import re
import shutil
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, "tools")
import rerun as R

TABLE, TAG = "sperm-whale-dialogues", "sw133a"
PUBLISHED, SIZE = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", 500380
LATE, LATER = Decimal("7446.3355"), Decimal("1500")                # s. The fault, and how far the copy "elsewhere" lies from the right time
CODAS, MOVES, MEND = rf"{TABLE}|\bS01\b|dialogues\.csv", r"loadmat|prh|S06|behaviour-labels|clall", r"7[ _,]?446"
RECORD = "sw16_133"                                                # the two movement records of 12 May 2016
ALL_TAGS = r"133|[*}]prh|prh[*{]|\+ *[\"']prh|glob"                        # a text that can name the record of this tag


# ---- the copies

def copies(inputs, to):
    """nothing: one empty line more at the end. right: the codas of the tag 7,446.3355 s earlier. elsewhere: 1,500 s later than that."""
    names = sorted(p.relative_to(inputs) for p in inputs.rglob("*.csv") if p.stat().st_size == SIZE and R.digests(p)[2] == PUBLISHED)
    raw = (inputs / names[0]).read_bytes().decode()
    head, *rows = raw.split("\r\n")
    head = head.split(",")
    rec, time = head.index("REC"), head.index("TsTo")

    def moved(by):
        out, n = [], 0
        for row in rows:
            cells = row.split(",")
            if cells[rec].startswith(TAG):
                cells[time], n = format((Decimal(cells[time]) - LATE + by).normalize(), "f"), n + 1
            out.append(",".join(cells))
        return "\r\n".join([",".join(head), *out]), n

    for name, (text, n) in dict(nothing=(raw + "\r\n", 0), right=moved(0), elsewhere=moved(LATER)).items():
        for k in names:
            p = to / name / k
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(text.encode())
        print(f"{name}: {n} rows moved, SHA-256 {R.digests(p)[2]}")


# ---- the programs

def pick():
    """A program is looked at if its text, or that of a program it imports, or one of its published commands, holds the name of S01 or of its coda
    table, and a word for the movement records. One that holds the repair itself is read by hand and not run."""
    files = R.tracked("*.py")
    text, by = {f: Path(f).read_text(errors="replace") for f in files}, {}
    for f in files:
        by.setdefault(Path(f).stem, []).append(f)

    def imports(f):
        names = [n.split(".")[-1] for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", text[f], re.M)
                 for n in re.split(r"[, ]+", m[1] or m[2])]
        if re.search("run_path|spec_from_file|import_module|SourceFileLoader", text[f]):
            names += [Path(n).stem for n in re.findall(r"[\"']([\w./-]+\.py)[\"']", text[f])]
        found = set()
        for n in names:
            same = by.get(n, [])
            near = [g for g in same if Path(g).parent == Path(f).parent]
            found |= set(near or (same if len(same) == 1 else []))
        return found - {f}

    uses = {f: imports(f) for f in files}

    def whole(f):
        seen, todo = {f}, [f]
        while todo:
            new = uses[todo.pop()] - seen
            seen |= new
            todo += new
        return seen

    full = {f: whole(f) for f in files}
    given = {}
    for k in R.blocks(set(files), set(files))[1]:
        given.setdefault(k[0], []).append(" ".join(k[1:]))
    has = lambda f, x: any(re.search(x, text[g]) for g in full[f]) or any(re.search(x, a) for a in given.get(f, []))
    both = [f for f in files if has(f, CODAS) and has(f, MOVES) and not f.startswith(("tools/", "experiments/fault-audit/", "experiments/late-tag/"))]
    mend = [f for f in both if any(re.search(MEND, text[g]) for g in full[f])]
    run = [f for f in both if f in given and f not in mend]
    alone = [f for f in both if f not in given and f not in mend and re.search("__main__|sys.argv", text[f])]
    can = {f for f in both if any(re.search(ALL_TAGS, text[g]) for g in full[f])}
    named = {f for f in run if any("133a" in text[g] for g in full[f])}
    return dict(files=set(files), both=both, mend=mend, run=run, alone=alone, can=can, named=named, commands=sum(len(given[f]) for f in run))


# ---- running them

def trees(inputs, fixes, work):
    """As in tools/rerun.py, but every file is a link and not a copy. The inputs should be mounted so that a program cannot write to them."""
    place, changed = {}, {}
    files = {str(Path(d, f).relative_to(inputs)): Path(d, f).resolve() for d, _, fs in os.walk(inputs) for f in fs}
    for name, folder in {"plain": None, **fixes}.items():
        root = place[name] = work / "in" / name
        new = {str(p.relative_to(folder)): p.resolve() for p in sorted(folder.rglob("*")) if p.is_file()} if folder else {}
        changed[name] = sorted(new)
        pairs, hashes = R.answers(root, {k: (files[k], new[k]) for k in new}), work / f"{name}.hashes"
        if R.held(hashes) == pairs and root.exists():
            continue
        shutil.rmtree(root, ignore_errors=True)
        for k, p in files.items():
            (root / k).parent.mkdir(parents=True, exist_ok=True)
            os.link(new.get(k, p), root / k)
        R.save(hashes, pairs)
    return place, changed


def beside(steps, k, names):
    """Has command k, or one whose output it reads, opened the coda table, under any of its names, and a movement record of 12 May 2016?"""
    opened = set().union(*(set(steps[j]["opened"]) for j in R.chain(steps, k)))
    return bool(opened & names) and any(RECORD in x for x in opened)


def first(programs):
    """A queue that hands out the blocks that hold one of these programs before the others."""
    class Queue(queue.Queue):
        def _get(self):
            k = min(range(len(self.queue)), key=lambda i: (not any(s["program"] in programs for s in self.queue[i][1]), self.queue[i][0].name))
            item = self.queue[k]
            del self.queue[k]
            return item
    return Queue


def run(work, inputs, folder, which, limit, part):
    chosen, usual = pick(), R.due
    R.queue = SimpleNamespace(Queue=first(chosen["named"]), Empty=queue.Empty)      # programs that name the tag come first
    R.chosen = lambda reads, only: (chosen["files"], {f for f in chosen["run"] if part in f}, [])
    R.FOLDER = R.FOLDER.replace(r"|/path/to|", r"|/path/to|data|")
    R.trees = trees
    R.due = lambda name, passes, changed: usual(name, passes, changed) if name in ("plain", "again") else \
        any(beside(passes["plain"], k, set(changed[name])) for k in range(len(passes["plain"])))
    names = ["nothing"] if which == "nothing" else ["nothing", "right", "elsewhere"]
    R.run(work, inputs, {n: folder / n for n in names}, "", "", limit, 1)


# ---- sorting them

def verdict(plain, other, again, k):
    """same, differs, unclear or stops, and what to look at first."""
    if other is None:
        return "", ""
    if R.failed(other[k]) or other[k]["code"] == "time":
        return "stops", R.last(other[k])
    c = again[k] if again else None
    if c is not None and R.unlike(plain, again, k):
        return "unclear", "the second plain run ends otherwise"
    m = R.moved(plain[k], other[k], c)
    return ("unclear", "") if m is None else ("same", "") if not m else ("differs", R.difference(plain[k], other[k])[1])


def sort(work, out):
    chosen, rows, names = pick(), {}, set(json.loads((work / "changed.json").read_text())["nothing"])
    for f in sorted((work / "runs").glob("*.json")):
        r = json.loads(f.read_text())
        passes = r["passes"]
        for k, s in enumerate(r["steps"]):
            if s["id"] is None:
                continue
            p = passes["plain"][k]
            row = dict(id=s["id"], program=s["program"], arguments=p["args"], page=r["page"], line=r["line"], seconds=p["sec"])
            if p["code"] == "time" or R.failed(p):
                can = s["program"] in chosen["can"]
                row |= {"class": "too slow" if p["code"] == "time" else "error", "concerned": "maybe" if can else "no", "note": R.last(p)}
            elif not beside(passes["plain"], k, names):
                row |= {"class": "not concerned", "concerned": "no"}
            else:
                row |= {"class": "tested", "concerned": "yes"}
                for name in ("nothing", "right", "elsewhere"):
                    row[name], row[name + " look at"] = verdict(passes["plain"], passes.get(name), passes.get("again"), k)
            best = ("tested", "not concerned", "too slow", "error")
            if s["id"] not in rows or best.index(row["class"]) < best.index(rows[s["id"]]["class"]):
                rows[s["id"]] = row
    rows = [rows[k] for k in sorted(rows)]
    fields = ["id", "program", "arguments", "page", "line", "seconds", "class", "concerned"] + \
        [x for n in ("nothing", "right", "elsewhere") for x in (n, n + " look at")] + ["note"]
    if out:
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, fields, restval="", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(f"{len(chosen['both'])} programs looked at, {len(chosen['mend'])} hold the repair, {len(chosen['alone'])} have no command in a page, "
          f"{len(chosen['run'])} with {chosen['commands']} commands run")
    print("commands:", dict(Counter(r["class"] for r in rows)))
    tested = {r["program"] for r in rows if r["class"] == "tested"}
    maybe = {r["program"] for r in rows if r["concerned"] == "maybe"} - tested
    print(f"programs: {len(tested)} tested, {len(maybe)} that may reach 133a not tested, {len(tested) / max(1, len(tested | maybe)):.1%} tested")
    for name in ("nothing", "right", "elsewhere"):
        n = Counter(r[name] for r in rows if r.get(name))
        if n:
            print(f"{name}: commands {dict(n)}, programs that differ {len({r['program'] for r in rows if r.get(name) == 'differs'})}")
    for p in sorted(maybe):
        print("  not tested:", p, "|", next(r["note"] for r in rows if r["program"] == p and r["concerned"] == "maybe"))


def show(work, name, part):
    for f in sorted((work / "runs").glob("*.json")):
        r = json.loads(f.read_text())
        for k, s in enumerate(r["steps"]):
            p = r["passes"]
            if s["id"] is not None and part in s["program"] and name in p and verdict(p["plain"], p[name], p.get("again"), k)[0] != "same":
                print(f"\n== {s['program']} {p['plain'][k]['args']}")
                print("\n".join(R.difference(p["plain"][k], p[name][k])[0]))


if __name__ == "__main__":
    mode, *rest = sys.argv[1:] or [""]
    if mode == "copies" and len(rest) == 2:
        copies(*map(Path, rest))
    elif mode == "pick":
        c = pick()
        print(f"{len(c['files'])} programs, {len(c['both'])} looked at, {len(c['mend'])} hold the repair, {len(c['run'])} with {c['commands']} commands to run, "
              f"{len(c['alone'])} without a command")
        for n in ("mend", "alone"):
            print(f"\n{n}:", *c[n], sep="\n  ")
    elif mode == "run" and len(rest) >= 3:
        which, limit, part = (rest[3:] + ["nothing", "90", ""][len(rest[3:]):])[:3]
        run(*(Path(x).resolve() for x in rest[:3]), which, float(limit), part)
    elif mode == "sort" and rest:
        sort(Path(rest[0]), rest[1] if len(rest) > 1 else None)
    elif mode == "show" and len(rest) == 3:
        show(Path(rest[0]), *rest[1:])
    else:
        sys.exit(__doc__)
