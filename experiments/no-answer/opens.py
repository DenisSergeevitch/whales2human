"""Which files do the judged commands open besides the two tables? Among them can be lists that were once made from the published table.

  python3 -I experiments/no-answer/opens.py WORK INPUTS DECIDED.csv OPENS.csv [--jobs 3] [--only 0032,1054]

Each command of DECIDED.csv (see sort.py) runs once more on the published tables, as in again.py. OPENS.csv gets a row for each file that one
of them opens: a file of this repository, or one of INPUTS. Programs and pages are left out. The last column was filled by hand, for the lists
of single calls. It is taken over from the OPENS.csv that is there already:

  by row       the list was made from the published table and is joined to it by the number of the row. A moved table is sorted anew, so its
               rows get the marks of other calls
  by number    joined by a number that each call keeps in the moved tables. For the day of a call see tools/no_answer.py
  old times    joined by such a number, but the list holds the published times and these are used too
  apart        calls that are not joined to the two tables
  written      an output of the command itself, or of an earlier command of its block

Start it in the root of a checkout, after again.py, on macOS only, like again.py.
"""
import csv
import gzip
import importlib.util
import json
import os
import queue
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("again", HERE.parent / "again.py")
again = importlib.util.module_from_spec(spec)
spec.loader.exec_module(again)
rerun = again.rerun


def run(work, inputs, decided, out, jobs, only):
    judged = {int(r["id"]) for r in csv.DictReader(open(decided, newline="", encoding="utf-8"))}
    every, _ = again.blocks()
    rerun.os = again.Quick()
    place, _ = rerun.trees(inputs, {}, work)
    names = {}
    for f in sorted(place["plain"].rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(place["plain"])))
    names.pop("may", None)
    todo, blocks, done, on, seen = queue.Queue(), [], work / "opens", threading.local(), set()
    done.mkdir(exist_ok=True)
    for f in sorted((work / "runs").glob("*.gz")):
        old, n = json.load(gzip.open(f, "rt")), f.stem
        ids = {s["id"] for s, r in zip(old["steps"], old["passes"]["plain"]) if s["id"] in judged and r["code"] == 0} - seen
        seen |= ids                                                # a command that stands in two blocks runs in the first
        if ids and (not only or n in only):
            if (old["page"], old["line"]) != every[int(n)][:2]:
                sys.exit("WORK holds runs of another revision")
            blocks.append(n)
            if not (done / f"{n}.json").exists():                  # a stopped run goes on where it was
                todo.put((n, every[int(n)][2], old["passes"]["plain"], old.get("bare", False), ids))
    print(len(blocks), "blocks,", todo.qsize(), "to run", flush=True)

    def step(s, name, home, *a):
        r, printed = once(s, name, home, *a)
        if s["id"] in on.ids:
            base = f"{(home / 'repo').resolve()}/"
            mine = sorted({x[len(base):] for x in (home / "log").read_text(errors="replace").splitlines() if x.startswith(base)})
            on.found[s["id"]] = r["code"], [x for x in mine if not x.endswith((".py", ".pyc", ".md")) and ".git/" not in x], r["opened"]
        return r, printed

    once, rerun.once = rerun.once, step

    def worker(i):
        home = work / f"opens{i}"
        if not (home / "repo").exists():
            home.mkdir()
            again.subprocess.run(["cp", "-Rc", str(work / "repo"), str(home / "repo")], check=True)      # a clone takes no space on macOS
        (home / "home").mkdir(exist_ok=True)
        while True:
            try:
                n, steps, plain, bare, ids = todo.get_nowait()
            except queue.Empty:
                return
            passes, on.found, on.ids = {}, {}, ids
            order = again.taken(steps)
            keep = again.needed(order, plain, ids)
            again.Bare.on.now, again.Spare.on.passes = bare, passes
            again.Spare.on.steps = {id(s): plain[k] for k, s in enumerate(order) if k not in keep}
            rerun.run_block(home, work, names, steps, {}, 300, passes)
            (done / f"{n}.json").write_text(json.dumps(on.found))
            print(n, {k: (code, len(mine), len(theirs)) for k, (code, mine, theirs) in on.found.items()}, flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(jobs)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    files, count, bad = {}, set(), set()
    for n in blocks:
        for k, (code, mine, theirs) in json.loads((done / f"{n}.json").read_text()).items():
            (bad if code else count).add(int(k))
            for where, names_ in (("repository", mine), ("input", {Path(x).name for x in theirs})):
                for x in names_:
                    files.setdefault((where, x), set()).add(int(k))
    old = {(r["where"], r["file"]): r["joined"] for r in csv.DictReader(open(out, newline="", encoding="utf-8"))} if out.exists() else {}
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["where", "file", "commands", "ids", "joined"])
        for (where, x), ids in sorted(files.items()):
            w.writerow([where, x, len(ids), " ".join(map(str, sorted(ids))) if len(ids) <= 50 else "", old.get((where, x), "")])
    print(len(count), "commands ended as before,", len(bad), "did not.", len(files), "files")


def main():
    words = sys.argv[1:]
    if words[:1] == ["--child"]:
        if os.environ.pop("NO_ASSERTS", ""):
            again.drop_asserts()
        sys.exit(again.names_again.child())
    jobs, only = 3, ()
    while len(words) > 2 and words[-2] in ("--jobs", "--only"):
        *words, name, value = words
        jobs, only = (int(value), only) if name == "--jobs" else (jobs, value.split(","))
    if words == ["--help"]:
        print(__doc__)
    elif len(words) == 4:
        rerun.HERE, rerun.subprocess.Popen = HERE, again.Bare
        again.names_again.WORK = str(Path(words[0]).resolve()) + "/"
        threading.Thread(target=again.names_again.guard, kwargs=dict(limit=900), daemon=True).start()
        run(*(Path(w).resolve() for w in words), jobs, only)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
