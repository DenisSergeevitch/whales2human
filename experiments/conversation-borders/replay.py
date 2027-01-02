"""Runs commands of ../s19a-rows/commands.csv and of commands-late.csv on the published tables and on copies in which a recording ends with the conversation. Prints the lines that differ.

  python3 experiments/conversation-borders/replay.py ORIGINALS WORK 1836                     one command, on the copy that we read
  python3 experiments/conversation-borders/replay.py ORIGINALS WORK experiments/masked.py    all commands of a program, also of a folder:
  python3 experiments/conversation-borders/replay.py ORIGINALS WORK experiments/delay-order/__main__.py
  python3 experiments/conversation-borders/replay.py ORIGINALS WORK --lot 40 --seed 1        40 commands by lot: do they still do what commands.csv says?

ORIGINALS and WORK are the same as for ../s19a-rows/replay.py, which finds the inputs by SHA-256 and makes the two copies of the repository.
WORK is a new folder outside the checkout, takes about 2 GB, is kept and can be used again, by that program too.
Options: --tables apart,split   --most 20 (lines to print for each table)   --limit 60 (seconds for each run, or five times what the run took us if that is more)
         --free (leave out the programs' own checks on every table: a check that knows the published counts stops a program on a control copy too)

The copies come from make.py:
  apart     both changes: each conversation is a recording of its own, and on sw061b each other whale of each conversation has a number of its own
  split     the recordings only, numbers the numbers only: read in place of apart for a program that picks whales by number
  names     the control for such programs, title the control for programs that know a recording by its name
  y01 y02 … apart with the borders at other codas, z01 z02 … split with the borders at other codas. The digits are the seed
  c or m in front, as in capart: the same on the table that mend.py --clicks or mend.py writes. clicks and both are these tables without any new border
  -s01 behind, as in apart-s01: the conversations have names in the form of all other recordings (make.py --s01-names), for a program that looks for
            sw061b00 by its name or cuts a name at its underscore
The words: other = another output. stops = it ends with another exit code, with an error of Python or in words of its own. slow = out of time.
same = none of these. What differs between two runs on the published tables as well, such as a running time, does not count.
A program that its own checks stop on a copy runs without them on both tables, as commands.csv says. It is compared only if it gives the published
output without them too, in print and in files.
Commands run one after another through tools/rerun.py, with its fence on macOS. Python 3.11 or later with the packages of tools/rerun.md."""
import argparse, collections, csv, functools, importlib.util, random, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copy(work, table):
    """The folder of one copy, made if it is not there."""
    m = re.fullmatch(r"([cm]?)(?:(apart|split|numbers|names|title)|([yz])(\d\d))(-s01)?", table)
    if not m:
        sys.exit(f"no such table: {table}")
    first, what, letter, seed, named = m.groups()
    to = work / "borders" / table
    if not (to / "dialogues.csv").exists():
        s19a = work / {"": "names/S19A.csv", "c": "fix/clicks/S19A.csv", "m": "fix/both/S19A.csv"}[first]
        what = {"apart": "both", "split": "recordings", "y": "both", "z": "recordings"}.get(what or letter, what)
        s01 = next(p for p in sorted((work / "names").rglob("*.csv")) if digest(p) == replay.tables()["S01's dialogues"])
        subprocess.run([sys.executable, "-I", "-B", str(HERE / "make.py"), str(s19a), str(s01), str(to), what, *(["--elsewhere", str(int(seed))] if seed else []), *(["--s01-names"] if named else [])],
                       check=True, stdout=subprocess.DEVNULL)
    return to


def digest(path):
    with open(path, "rb") as f:
        return replay.hashlib.file_digest(f, "sha256").hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("originals", type=Path); p.add_argument("work", type=Path); p.add_argument("wanted", nargs="*")
    p.add_argument("--tables"); p.add_argument("--lot", type=int); p.add_argument("--seed", type=int, default=1)
    p.add_argument("--most", type=int, default=20); p.add_argument("--limit", type=int, default=60); p.add_argument("--free", action="store_true")
    a = p.parse_args()
    tool, work = replay.load(HERE.parents[1] / "tools/rerun.py"), a.work.resolve()
    commands = {c["id"]: c for c in replay.rows("commands.csv")}
    with open(HERE / "commands.csv", encoding="utf-8", newline="") as f:
        said = {c["id"]: c for c in csv.DictReader(f)}
    ran = [i for i in said if said[i]["read"]]
    with open(HERE / "commands-late.csv", encoding="utf-8", newline="") as f:   # the programs that the first lists had missed. They have no number
        late = {f"late {n}": c | dict(id=f"late {n}", needs="", reads="", seconds="60", prints_to="") for n, c in enumerate(csv.DictReader(f), 1) if c["read"]}
    commands.update(late)
    said.update(late)
    todo = random.Random(a.seed).sample(ran, a.lot) if a.lot else [i for i in said if i in a.wanted or said[i]["program"] in a.wanted]
    if not todo:
        sys.exit("no such command in commands.csv or commands-late.csv")
    originals = a.originals.resolve()
    replay.os.chdir(HERE.parents[1])                            # there the tool asks git which folders of the reader it has to close
    repaired = replay.prepare(tool, originals, work)
    named = {i: a.tables.split(",") if a.tables else [said[i]["read"] or "apart"] for i in todo}
    new = {t for v in named.values() for t in v if t not in ("clicks", "both", "exact", "without", "linked")}
    repaired |= tool.trees(work / "names", {t: copy(work, t) for t in sorted(new)}, work)[1]
    count, idle = collections.Counter(), 0
    for i in todo:
        c, past = commands[i], a.free or said[i]["without its own checks"] == "yes"

        @functools.cache
        def published(past, second=False):                       # the run on the published tables, and a second one if something differs
            return replay.run(tool, work, commands, c, "plain", a.limit, past)
        print(f"\n{i}  {c['program']} {c['arguments']}" + ("  (without its own checks)" if past else ""), flush=True)
        why, plain, remark = replay.broken(tool, published(False), c), published(past), ""
        if past and not why:                                     # what it gives on a copy can then come from the missing checks
            why = replay.broken(tool, plain, c)
            if not why:
                word, remark = replay.compared(tool, c, published(False), plain, lambda: published(False, True))
                why = "" if word == "same" else "without its checks it gives another output there" + f", and with them {remark}" * bool(remark)
            why = why or "without its checks it gives no text" * (not tool.gave(plain))
        if why:                                                  # most often an input is missing. Two runs that fail alike are not "same"
            idle += 1
            print(f"  not compared, {why}", flush=True)
            continue
        for t in named[i]:
            b = replay.run(tool, work, commands, c, t, a.limit, past)
            (got, open_), listed = replay.result(tool, plain, b, c, lambda: published(past, True), repaired[t]), said[i]["there"] if t == said[i]["read"] else ""
            if got == "other" and b["code"] != plain["code"]:
                got = "stops"
            count["right" if got == listed else "wrong" if got else "none"] += bool(listed)
            why = replay.broken(tool, b, c, "on this copy") if b["id"] != c["id"] else tool.last(b) if b["code"] and not a.lot else (open_ or remark) * (got == "same")
            print(f"  {t}: {got or f'not compared. {open_}'}" + f", the list says {listed}" * bool(got and listed and got != listed) + f"  {why}" * bool(why), flush=True)
            if not a.lot:
                x, y = tool.lines(plain["out"]), tool.lines(b["out"])
                differ = [(q, r) for q, r in zip(x, y) if q != r] if len(x) == len(y) else [(l, "") for l in tool.difflib.unified_diff(x, y, n=0, lineterm="")][2:]
                word = lambda l: [w.lower() for w in tool.WORD.findall(l)]
                differ.sort(key=lambda d: word(d[0]) == word(d[1]))      # lines with another word of verdict come first
                for q, r in differ[:a.most]:
                    print("    " + q, *(["    " + r] if r else []), sep="\n")
                if len(differ) > a.most:
                    print(f"    … {len(differ) - a.most} more")
    if a.lot:
        print(f"\n{len(todo)} commands: {count['right']} results as in commands.csv, {count['wrong']} not, {count['none'] + idle} without a run to compare with")


replay = load("replay", HERE.parent / "s19a-rows/replay.py")
if __name__ == "__main__":
    main()
