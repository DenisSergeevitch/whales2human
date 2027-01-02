"""Which assert statements of the published programs fail on the moved tables, and what do they ask for?

  python3 -I experiments/no-answer/asserts.py run WORK INPUTS LAID ASSERTS.csv [--jobs 3] [--only 0032,1054]
  python3 -I experiments/no-answer/asserts.py tables INPUTS LAID
  python3 -I experiments/no-answer/asserts.py stopped WORK DECIDED.csv ASSERTS.csv STOPPED.csv

Some programs stop at a changed table, because an assert statement compares it with the published one. again.py runs these blocks without
their assert statements. That also drops the ones that ask whether an input has the right form.

`run` takes the same blocks from WORK (see again.py) once more, on the published tables and on one table of each world. Every condition of
every assert statement is then worked out and written down, and the program goes on. ASSERTS.csv gets a row for each condition. Its last
column was filled by hand, for the conditions that do not hold on a moved table, here or in STOPPED.csv. It is taken over from the
ASSERTS.csv that is there already:

  result     compares with a published number, or with an output that was stored with the program
  input      asks something of the table, or that the table agrees with a second list
  program    the program's own arithmetic, that two programs agree, or a case that the published table does not hold

`tables` looks at the form of all moved tables itself, beside the published ones in INPUTS.
`stopped` reads WORK/runs-with-asserts. There lie the runs of fifteen blocks on twenty fresh tables of each world from before a slip was
repaired, when their assert statements still counted. STOPPED.csv says at which condition each command stopped, and on how many tables.

`run` starts in the root of a checkout, after again.py, on macOS only, like again.py. The other two need nothing but Python.
"""
import csv
import gzip
import importlib.util
import json
import os
import queue
import re
import sys
import threading
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("again", HERE.parent / "again.py")
again = importlib.util.module_from_spec(spec)
spec.loader.exec_module(again)
rerun, WORLDS = again.rerun, ("turned09", "family09", "all01")


def note_asserts(to):
    """Work out each condition of an assert statement and write it down, where Python would stop if it fails."""
    import ast
    import builtins
    real, here, seen, file = builtins.compile, os.path.realpath(os.getcwd()) + os.sep, set(), os.open(to, os.O_WRONLY | os.O_APPEND | os.O_CREAT)

    def noted(name, line, part, text, condition):
        try:
            says = "holds" if condition() else "fails"
        except Exception as e:
            says = f"error {type(e).__name__}"
        if (name, line, part, says) not in seen:
            seen.add((name, line, part, says))
            os.write(file, (json.dumps([name, line, part, text, says]) + "\n").encode())

    class Note(ast.NodeTransformer):
        def __init__(self, name):
            self.name = name

        def visit_Assert(self, node):
            both = isinstance(node.test, ast.BoolOp) and isinstance(node.test.op, ast.And)
            none = ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[])
            return [ast.fix_missing_locations(ast.copy_location(ast.Expr(ast.Call(ast.Name("__noted__", ast.Load()), [
                *(ast.Constant(x) for x in (self.name, node.lineno, k, ast.unparse(p)[:400])), ast.Lambda(none, p)], [])), node))
                for k, p in enumerate(node.test.values if both else [node.test])]

    def with_notes(source, filename, mode, flags=0, dont_inherit=False, optimize=-1, **k):
        name = os.path.realpath(os.fsdecode(filename)) if isinstance(filename, (str, bytes, os.PathLike)) else ""
        if mode == "exec" and not flags and name.endswith(".py") and name.startswith(here) and not isinstance(source, ast.AST):
            source = Note(name[len(here):]).visit(real(source, filename, mode, ast.PyCF_ONLY_AST, dont_inherit))
        return real(source, filename, mode, flags, dont_inherit, optimize, **k)

    builtins.__noted__, builtins.compile = noted, with_notes


def run(work, inputs, laid, out, jobs, only):
    every, _ = again.blocks()
    rerun.os = again.Quick()
    place, changed = rerun.trees(inputs, {t: laid / t for t in WORLDS}, work)
    names = {}
    for f in sorted(place["plain"].rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(place["plain"])))
    names.pop("may", None)
    todo, names_of, done, on = queue.Queue(), [], work / "asserts", threading.local()
    done.mkdir(exist_ok=True)
    for f in sorted((work / "runs").glob("*.gz")):
        n = f.stem
        old = json.load(gzip.open(f, "rt"))
        if old.get("bare") and (not only or n in only):
            if (old["page"], old["line"]) != every[int(n)][:2]:
                sys.exit("WORK holds runs of another revision")
            names_of.append(n)
            if not (done / f"{n}.json").exists():                  # a stopped run goes on where it was
                todo.put((n, every[int(n)][2]))
    print(len(names_of), "blocks,", todo.qsize(), "to run", flush=True)

    def step(s, name, home, *a):
        (home / "asserts").write_text("")
        r = once(s, name, home, *a)
        on.found += [[s["id"], "plain" if name == "again" else name, *json.loads(x)] for x in (home / "asserts").read_text().splitlines()]
        return r

    once, rerun.once = rerun.once, step

    def worker(i):
        home = work / f"asserts{i}"
        if not (home / "repo").exists():
            home.mkdir()
            again.subprocess.run(["cp", "-Rc", str(work / "repo"), str(home / "repo")], check=True)      # a clone takes no space on macOS
        (home / "home").mkdir(exist_ok=True)
        while True:
            try:
                n, steps = todo.get_nowait()
            except queue.Empty:
                return
            passes, on.found = {}, []
            again.Bare.on.now, again.Spare.on.steps, again.Spare.on.passes = True, {}, passes
            now = rerun.run_block(home, work, names, steps, {t: changed[t] for t in WORLDS}, 300, passes)
            (done / f"{n}.json").write_text(json.dumps(on.found))
            for k, s in enumerate(now["steps"]):
                print(n, s["id"], s["program"], {t: p[k]["code"] for t, p in passes.items()}, flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(jobs)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    rows = {}
    for n in names_of:
        for id, name, program, line, part, text, says in json.loads((done / f"{n}.json").read_text()):
            x = rows.setdefault((program, line, part, text), {})
            x.setdefault(name, set()).add(says)
            x.setdefault("commands", set()).add(id)
    old = {(r["program"], r["line"], r["part"], r["condition"]): r["asks"] for r in csv.DictReader(open(out, newline=""))} if out.exists() else {}
    fails = Counter()
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["program", "line", "part", "condition", "commands", "published", *WORLDS, "asks"])
        for (program, line, part, text), x in sorted(rows.items()):
            says = [" and ".join(sorted(x.get(t, ()))) for t in ("plain", *WORLDS)]
            asks = old.get((program, str(line), str(part + 1), text)) or ("?" if any(s not in ("", "holds") for s in says) else "")
            fails[asks] += 1
            w.writerow([program, line, part + 1, text, " ".join(str(c) for c in sorted(c for c in x["commands"] if c is not None)), *says, asks])
    print(f"{len(rows)} conditions. {fails.pop('')} hold on every table. Of the others, by what they ask:", dict(fails))


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        head, *rows = csv.reader(f)
    return {name: k for k, name in enumerate(head)}, rows


def tables(inputs, laid):
    places = sorted(p for p in laid.iterdir() if p.is_dir())
    for name, tag in (("retag.csv", "Tag"), ("sperm-whale-dialogues.csv", "REC")):
        col, old = read(inputs / name)
        clicks = [col[c] for c in ("nClicks", "Duration", *(f"ICI{k}" for k in range(1, 29)))]
        first, last = {}, {}
        for r in old:
            first.setdefault(r[col[tag]], float(r[col["TsTo"]]))
            last[r[col[tag]]] = float(r[col["TsTo"]])

        def empty(rows):
            return {c for c, k in col.items() if any(not r[k] for r in rows)}

        def side(rows, *which):
            return [(r[col[tag]], r[col["TsTo"]]) for r in rows if r[col["Focal"]] in which]

        def same(new):
            yield "as many rows", len(new) == len(old)
            yield "every time is a number, and times go up within a recording", all(p[col[tag]] != q[col[tag]] or float(p[col["TsTo"]]) <= float(q[col["TsTo"]]) for p, q in zip(new, new[1:]))
            yield "the same columns have gaps", empty(new) == empty(old)
            if "Focal" in col:
                yield "the side is known for as many calls outside sw133b", len([x for x in side(new, "") if x[0] != "sw133b"]) == len([x for x in side(old, "") if x[0] != "sw133b"]) == 0
                yield "the wearer's calls stand at the same times", side(new, "1.0") == side(old, "1.0")
                number = {r[col["codaNUM2018"]]: [r[k] for k in clicks] for r in old}
                yield "each call keeps its number and its clicks", len({r[col["codaNUM2018"]] for r in new}) == len(old) and all(number[r[col["codaNUM2018"]]] == [r[k] for k in clicks] for r in new)

        def counts(new):
            yield "rows that hold the call of the same row of the published table", sum([p[k] for k in clicks] == [q[k] for k in clicks] for p, q in zip(new, old))
            yield "rows in recordings that the published table does not have", sum(r[col[tag]] not in first for r in new)
            yield "seconds before the first or after the last published call of the recording, at most", round(max(max(first[r[col[tag]]] - float(r[col["TsTo"]]), float(r[col["TsTo"]]) - last[r[col[tag]]]) for r in new if r[col[tag]] in first))
            yield "times of a row that go back behind the row before it, of the same tag", sum(p[col[tag]][:6] == q[col[tag]][:6] and float(q[col["TsTo"]]) < float(p[col["TsTo"]]) for p, q in zip(new, new[1:]))
            if "Focal" in col:
                yield "calls of which the side is known", len(side(new, "0.0", "1.0"))
                yield "calls with the number 1 of the wearer, but of another whale by the column Focal", sum(r[col["Whale"]] == "1" and r[col["Focal"]] == "0.0" for r in new)

        holds, much, n = Counter(), {}, 0
        for p in places:
            if (p / name).exists():
                now, new = read(p / name)
                n += now == col
                holds.update(k for k, yes in same(new) if yes)
                for k, v in counts(new):
                    much.setdefault(k, {}).setdefault(p.name.rstrip("0123456789"), []).append(v)
        print(f"{name}, {len(old)} rows, {n} moved tables with the same columns")
        for k, v in holds.items():
            print(f"  {v:3} of {n}  {k}")
        for (k, v), (_, plain) in zip(much.items(), counts(old)):
            print(f"  {k}: published {plain}")
            for w in ("turned", "family", "all"):
                print(f"    {w:7} {min(v[w])} to {max(v[w])}, as published in {v[w].count(plain)} of {len(v[w])}")


def stopped(work, decided, asserts, out):
    ids = {r["id"] for r in csv.DictReader(open(decided, newline="", encoding="utf-8"))}
    asked = {}
    for r in csv.DictReader(open(asserts, newline="", encoding="utf-8")):
        if r["asks"]:
            asked.setdefault((r["program"], r["line"]), []).append(r)
    rows = []
    for f in sorted((work / "runs-with-asserts").glob("*.gz")):
        d = json.load(gzip.open(f, "rt"))
        for k, s in enumerate(d["steps"]):
            if str(s["id"]) in ids:
                for world in ("turned", "family"):
                    now = [p[k] for t, p in d["passes"].items() if t[:-2] == world and int(t[-2:]) > 8]
                    at = Counter(re.findall(r'File "(?:[^"]*/repo/)?(experiments/[^"]+)", line (\d+)', p["err"])[-1] for p in now if p["code"] == 1 and "AssertionError" in p["err"])
                    if not at:
                        rows.append([s["id"], s["program"], world, len(now), 0, "", "", "", ""])
                    for (program, line), n in at.most_common():
                        a = asked[program, line]
                        rows.append([s["id"], s["program"], world, len(now), n, program, line, " and ".join(x["condition"] for x in a), " ".join(sorted({x["asks"] for x in a}))])
    kept = {r[0] for r in rows if r[4]}
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "program", "world", "tables", "stopped", "at", "line", "conditions", "asks"])
        w.writerows(sorted(r for r in rows if r[0] in kept))
    print(len(kept), "commands stopped,", len({r[0] for r in rows if r[4] and "input" in r[8]}), "of them at a condition on the input")


def main():
    if sys.argv[1:2] == ["--child"]:
        if os.environ.pop("NO_ASSERTS", ""):
            note_asserts(Path(sys.argv[2]).with_name("asserts"))
        return again.names_again.child()
    words, option = sys.argv[1:], {"--jobs": "3", "--only": ""}
    for k in option:
        if k in words[:-1]:
            i = words.index(k)
            option[k], words = words[i + 1], words[:i] + words[i + 2:]
    if words == ["--help"]:
        print(__doc__)
    elif words[:1] == ["tables"] and len(words) == 3:
        tables(*map(Path, words[1:]))
    elif words[:1] == ["stopped"] and len(words) == 5:
        stopped(*map(Path, words[1:]))
    elif words[:1] == ["run"] and len(words) == 5:
        rerun.HERE, rerun.subprocess.Popen = HERE, again.Bare
        again.names_again.WORK = str(Path(words[1]).resolve()) + "/"
        threading.Thread(target=again.names_again.guard, kwargs=dict(limit=900), daemon=True).start()
        run(*(Path(w).resolve() for w in words[1:]), int(option["--jobs"]), set(option["--only"].split(",")) - {""})
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
