"""Which values also rest on calls that were not moved? A yes of such a value can come from a real answer in the other table.

  python3 -I experiments/no-answer/apart.py WORK INPUTS DECIDED.csv OPENS.csv APART.csv [--jobs 3]

no_answer.py moves the calls of S19A and S01. Some commands also read calls of other recordings: S04, S05, S62R, S02, S03 and S782M, marked
`apart` in OPENS.csv (see opens.py). Each command of DECIDED.csv that opens one of them runs once more on the published S19A and S01, with
half of the calls taken out of the others: every second sheet is a copy of the sheet before it, and a table in one file loses every second row.
APART.csv gets a row for each value of DECIDED.csv that is another one then, or whose line is gone. The last column was filled by hand, for the commands
that read.csv holds:

  yes    the value is worked out from these calls too, or from them alone
  no     it changes for another reason, such as chance numbers that are drawn in another order

read.py sets aside each value with a `yes`. The click lists of S429C are not calls and stay as they are.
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
sys.path.insert(0, str(HERE.parent))
import sort  # noqa: E402
import values  # noqa: E402

rerun = again.rerun


def halve(inputs, lists, out):
    """Writes the changed tables under every name that INPUTS has for them."""
    sheets, tables = {}, []
    for f in sorted(p for p in inputs.rglob("*") if p.name in lists and p.is_file()):
        (sheets.setdefault(f.name, []) if f.suffix == ".xls" else tables).append(f)
    names = sorted(sheets)
    for k, name in enumerate(names):
        for f in sheets[name]:
            to = out / f.relative_to(inputs)
            to.parent.mkdir(parents=True, exist_ok=True)
            # 512 zeros behind a copy: no reader sees them, and its checksum is not that of the sheet before it, by which rerun.py knows the files
            to.write_bytes(sheets[names[k - k % 2]][0].read_bytes() + bytes(512 * (k % 2)))
    for f in tables:
        to = out / f.relative_to(inputs)
        to.parent.mkdir(parents=True, exist_ok=True)
        lines = f.read_bytes().splitlines(keepends=True)
        to.write_bytes(lines[0] + b"".join(lines[1::2]))
    print(len(names), "sheets and", len(tables), "tables in one file", flush=True)


def run(work, inputs, decided, opens, out, jobs):
    rows = {}
    for r in csv.DictReader(open(decided, newline="", encoding="utf-8")):
        rows.setdefault(int(r["id"]), []).append(r)
    lists, todo_ids = set(), set()
    for r in csv.DictReader(open(opens, newline="", encoding="utf-8")):
        if r["joined"] == "apart" and r["file"].endswith((".xls", ".csv")):
            if not r["ids"]:
                sys.exit(f"{r['file']}: OPENS.csv does not name the commands")
            lists.add(r["file"])
            todo_ids |= {int(k) for k in r["ids"].split()}
    halved, done = work / "halved", work / "apart"
    if not halved.exists():
        halve(inputs, lists, halved)
    every, _ = again.blocks()
    rerun.os = again.Quick()
    place, changed = rerun.trees(inputs, {"halved": halved}, work)
    names = {}
    for f in sorted(place["plain"].rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(place["plain"])))
    names.pop("may", None)
    todo, blocks, seen = queue.Queue(), [], set()
    done.mkdir(exist_ok=True)
    for f in sorted((work / "runs").glob("*.gz")):
        old, n = json.load(gzip.open(f, "rt")), f.stem
        ids = {s["id"] for s, r in zip(old["steps"], old["passes"]["plain"]) if s["id"] in rows and r["code"] == 0} - seen
        seen |= ids
        if ids & todo_ids:
            if (old["page"], old["line"]) != every[int(n)][:2]:
                sys.exit("WORK holds runs of another revision")
            blocks.append(n)
            if not (done / f"{n}.gz").exists():
                todo.put((n, every[int(n)][2], old["passes"]["plain"], ids & todo_ids))
    print(len(todo_ids), "commands in", len(blocks), "blocks,", todo.qsize(), "to run", flush=True)

    def worker(i):
        home = work / f"apart{i}"
        if not (home / "repo").exists():
            home.mkdir()
            again.subprocess.run(["cp", "-Rc", str(work / "repo"), str(home / "repo")], check=True)      # a clone takes no space on macOS
        (home / "home").mkdir(exist_ok=True)
        while True:
            try:
                n, steps, plain, ids = todo.get_nowait()
            except queue.Empty:
                return
            order, passes = again.taken(steps), {"plain": plain, "again": plain}
            keep = again.needed(order, plain, ids)
            again.Bare.on.now, again.Spare.on.passes = True, passes  # counts of the published tables do not hold here
            again.Spare.on.steps = {id(s): plain[k] for k, s in enumerate(order) if k not in keep}
            rerun.run_block(home, work, names, steps, {"halved": changed["halved"]}, 300, passes)
            found = {s["id"]: [plain[k], passes["halved"][k]] for k, s in enumerate(order) if s["id"] in ids}
            with gzip.open(done / f"{n}.gz", "wt") as f:
                json.dump(found, f)
            print(n, {k: b["code"] for k, (a, b) in found.items()}, flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(jobs)]
    [t.start() for t in threads]
    [t.join() for t in threads]

    old = {(r["id"], r["file"], r["which"], r["place"], r["line"]): r["rests"] for r in csv.DictReader(open(out, newline="", encoding="utf-8"))} if out.exists() else {}
    count, stopped = {"same": 0, "another": 0, "gone": 0}, []
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "file", "which", "place", "line", "published", "halved", "rests"])
        for n in blocks:
            for k, (a, b) in json.load(gzip.open(done / f"{n}.gz", "rt")).items():
                if b["code"] != 0:
                    stopped.append(k)
                (found, often), (new, mine) = (values.of({"": r["out"], **r["files"]}) for r in (a, b))
                twin, place_of = values.twins(often, mine), {}
                for key, v in found.items():
                    place_of[key[0], str(key[2]), key[3], " ".join(v[2].split())] = key
                for r in rows[int(k)]:
                    key = place_of[r["file"], r["which"], r["place"], r["line"]]
                    name = twin.get(key[:2], key[:2])
                    other = new.get((*name, *key[2:])) if mine.get(name) == often[key[:2]] else None
                    same = other is not None and sort.numbers(other[2]) == sort.numbers(found[key][2])
                    count["same" if same else "another" if other else "gone"] += 1
                    if not same:
                        mark = r["id"], r["file"], r["which"], r["place"], r["line"]
                        w.writerow([*mark, json.dumps(found[key][1]), json.dumps(other[1]) if other else "", old.get(mark, "")])
    print(count, "values. Commands that stop:", *stopped or ["none"])


def main():
    words = sys.argv[1:]
    if words[:1] == ["--child"]:
        if os.environ.pop("NO_ASSERTS", ""):
            again.drop_asserts()
        sys.exit(again.names_again.child())
    jobs = 3
    if len(words) > 2 and words[-2] == "--jobs":
        *words, _, jobs = words
    if words == ["--help"]:
        print(__doc__)
    elif len(words) == 5:
        rerun.HERE, rerun.subprocess.Popen = HERE, again.Bare
        again.names_again.WORK = str(Path(words[0]).resolve()) + "/"
        threading.Thread(target=again.names_again.guard, kwargs=dict(limit=900), daemon=True).start()
        run(*(Path(w).resolve() for w in words), int(jobs))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
