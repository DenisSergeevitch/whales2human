"""Run the published commands that read a Mediterranean coda table again, on tables without the codas that stand twice.

  python3 -I experiments/mediterranean-repeats/again.py list                               the commands
  python3 -I experiments/mediterranean-repeats/again.py tables INPUTS FIX                  write the changed tables, one folder for each kind
  python3 -I experiments/mediterranean-repeats/again.py run WORK INPUTS NAME=FOLDER ...    run the commands, with the options of tools/rerun.py
          --programs FILE    only the programs in FILE, one in a line          --bare    without assert statements (python -O)
  python3 -I experiments/mediterranean-repeats/again.py collect OUT.csv WORK ...           one row for each command, from one or more runs

Start it in the root of a checkout. tools/rerun.py (T-2643) runs and compares, and the file of experiments/one-day-two-names (T-2793) reads
from the pages what to fill in for a variable. New here: which commands to run, and which copies each of them gets.
"""
import csv
import hashlib
import importlib.util
import json
import os
import re
import sys
import threading
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(HERE.parent)]
import rerun  # noqa: E402

spec = importlib.util.spec_from_file_location("names_again", ROOT / "experiments/one-day-two-names/again.py")
names_again = importlib.util.module_from_spec(spec)
spec.loader.exec_module(names_again)

HASHES = ("67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71", "6e8ddf2e64ec3082e7075de11d49690a6c6d62af62cdb3d1e6dac6ecd94437b7",
          "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4")
TABLE = r"67148f6eed|6e8ddf2e64|MedSperm|S782M|S28M|hvj6k|vausj|IDcallR|IDcall_|IDCALL|SpermWhaleCodas"          # names of the three editions in a program
GIVEN = TABLE + r"|\bmed\.csv|MED\b|mediterranean"                                                            # and in the words handed to it
MED, PACIFIC, MAY = "$D/med.csv", "$D/pacific_coda_data.csv", "$D/S04"
OWN = {"experiments/file_split": {"F": MED}, "experiments/type_flags": {"F": MED}, "experiments/typeexpiry_med": {"F": PACIFIC},
       "experiments/skew_sign": {"M": MED, "P": PACIFIC}, "experiments/coda_1433": {"PAC": PACIFIC}, "experiments/click_rounding": {"G": "$D/S03.csv", "M": MED, "MAY": MAY},
       "experiments/w01_count": {"S782M": MED, "S28V": names_again.BOOK}, "experiments/hellenic_substitute": {"CSV": MED},
       "experiments/cross-ocean-gap-elasticity": {"OUT/t2631.json": "/tmp/t2631.json"}, "experiments/fourth-return/": {"mktemp": "$D/fourth-return"},
       "experiments/recheck-disjoint-coda-tilt": {"D/S01.csv": "$D/S01/sperm-whale-dialogues.csv"}, "experiments/two-forms-apart/pieces": {"l": "0.15"}}
PLACES = {"experiments/interior-break-balance/": [PACIFIC, MED], "experiments/local-file-span/": [MED]}         # their pages say "<Mediterranean CSV>"
picked, first_blocks, first_run = rerun.chosen, names_again.filled, rerun.run_block
OTHERS = "nothing", "sure", "first", "sham1", "sham2", "sham3"
FEW = None                                                         # programs named with --programs


def text(program):
    return (ROOT / program).read_text(errors="replace")


def chosen(reads, only):
    programs, found, alone = picked(TABLE, only)
    own = {f for f in found if re.search(TABLE, text(f)) and "one-day-two-names" not in f and "mediterranean-repeats" not in f}
    return programs, found, sorted(own & set(alone))


def blocks(wanted, programs):
    """The blocks with their variables filled in. Only commands whose program names a table, or that are handed one, keep a number."""
    out, _ = first_blocks(wanted, programs)
    out = [(page, line, [s for s in steps if not (s["given"] and s["given"][0].endswith(".py"))]) for page, line, steps in out]        # "for p in a.py b.py; do" is no command
    given = {}
    for page, line, steps in out:
        for s in steps:
            own = next((v for start, v in OWN.items() if s["program"].startswith(start)), {})
            if (s["stdin"] or "").endswith(">"):
                s["given"], s["stdin"] = list(next((v for start, v in PLACES.items() if s["program"].startswith(start)), s["given"])), None
            for k, a in enumerate(s["given"]):
                bare = a.removeprefix("$").removeprefix("(").strip("{}")
                name = re.sub(r"^/tmp/(\w)\.tsv$", r"\1", bare)
                if name in own:
                    s["given"][k] = own[name]
                elif a in ("$DATA", "INPUTS") or a.startswith("/path/to"):
                    s["given"][k] = "$D"
            s["given"] = [re.sub(r"^\$HOME/whales2human-inputs", "$D", a).rstrip("`.") if a.endswith("`.") else re.sub(r"^\$HOME/whales2human-inputs", "$D", a) for a in s["given"]]
            s["given"] = [f"/tmp/{a}" if re.fullmatch(r"[\w-]+\.json", a) else a for a in s["given"]]      # written by one program, read by the next
            s["given"] = [w for a in s["given"] for w in (a.split() if re.fullmatch(r"(\S+\.(csv|xlsx)\s*){2,}", a) else [a])]            # three tables in one variable
            s["given"] = [f"$D/{a}" if re.fullmatch(r"S0\w+\.(csv|xlsx)", a) else a for a in s["given"]]                                    # rerun.py leaves these names as they are
            s["given"] = ["$D/IPI_dataset.xlsx" if a.endswith("/IPI_dataset.xlsx") else a for a in s["given"]]                             # a source of remote_endings.py, no output
            direct = re.search(TABLE, text(s["program"])) or any(re.search(GIVEN, a) for a in s["given"])
            s["id"] = 0 if s["id"] is not None and direct and not re.search("one-day-two-names|mediterranean-repeats", s["program"]) and (FEW is None or s["program"] in FEW) else None
            if s["id"] == 0:
                given[(s["program"], *s["given"])] = 0
    number = {k: n for n, k in enumerate(sorted(given))}
    out = [b for b in out if any(s["id"] == 0 for s in b[2])]
    for _, _, steps in out:
        for s in steps:
            s["id"] = number[(s["program"], *s["given"])] if s["id"] == 0 else None
    return out, number


def fewer(home, work, names, steps, changed, limit, passes):
    """`once` for every block, `nothing` for a fifth, drawn by the names of the programs. All other copies only where `once` moves a word
    like "fails", a p across a limit or a sign."""
    fifth = int(hashlib.sha256(" ".join(s["program"] for s in steps).encode()).hexdigest(), 16) % 5 == 0
    now = first_run(home, work, names, steps, {k: v for k, v in changed.items() if k == "once" or k == "nothing" and fifth}, limit, passes)
    if any(rerun.difference(a, b)[1] for a, b in zip(passes["plain"], passes.get("once", passes["plain"]))):
        now = first_run(home, work, names, steps, {k: v for k, v in changed.items() if k not in passes}, limit, passes)
    return now


class Bare(names_again.OneCore):
    """The same program without its assert statements: some check the number of rows and would only stop."""
    def __init__(self, command, **k):
        at = next((n for n, a in enumerate(command) if a == "-P"), None)
        super().__init__(command[:at] + ["-O"] + command[at:] if at else command, **k)


def tables(inputs, fix):
    import repeats
    kinds = dict(once="second", nothing=None, sure="sure", first="first", sham1="sham1", sham2="sham2", sham3="sham3")
    for d, _, files in os.walk(inputs, followlinks=True):
        for f in files:
            path = Path(d, f)
            if hashlib.sha256(path.read_bytes()).hexdigest() in HASHES if path.suffix in (".csv", "") and path.stat().st_size < 2e7 else False:
                for kind, drop in kinds.items():
                    to = Path(fix, kind, path.relative_to(inputs))
                    to.parent.mkdir(parents=True, exist_ok=True)
                    if drop:
                        repeats.write(path, to, drop, quiet=True)
                    else:
                        to.write_bytes(path.read_bytes())
                print(path.relative_to(inputs))


def short(program, words):
    """A command without the folders, which are written in several ways"""
    return program, re.sub(r"\$[DO]/|/tmp/|W/", "", " ".join(words.split()))


def collect(out, works):
    """The best result over some runs for every command that `list` shows. A folder that ends in `bare` counts only where the published tables
    print the same there as in a run with the assert statements."""
    rank, best, usual = ("differs", "same", "stops", "too slow", "error", "not known", "not read"), {}, {}
    programs, wanted, _ = chosen("", "")
    listed = {short(program, " ".join(given)) for program, *given in blocks(wanted, programs)[1]}
    for work in map(Path, works):
        changed = {name: set(paths) for name, paths in json.loads((work / "changed.json").read_text()).items()}
        for r in rerun.results(work, "once"):
            block = json.loads((work / "runs" / r["file"]).read_text())
            plain = block["passes"]["plain"][r["step"]]
            once = block["passes"].get("once", block["passes"]["plain"])[r["step"]]
            if r["result"] == "differs" and plain["code"] == 0 != once["code"]:                    # it ends with a message of its own, such as "STOP: 5258 rows"
                r["result"], r["note"] = "stops", (once["err"].strip().splitlines() or [""])[-1][:110]
            if r["result"] in ("same", "differs") and not plain["out"] and not plain["files"]:     # it refuses the published table too, or does nothing
                r["result"], r["note"] = "error", (plain["err"].strip().splitlines() or ["prints nothing"])[-1][:110]
            for name in OTHERS:
                r[name] = " ".join(filter(None, rerun.verdict(block, r["step"], name, changed[name]))) if name in block["passes"] else ""
            key, said = short(r["program"], r["arguments"]), (plain["out"], plain["code"])
            if key not in listed:                                      # an earlier run had filled in its words in another way
                continue
            if work.name.endswith("bare"):
                if usual.get(key) != said:
                    continue
                r["note"] = "run without assert statements" + (f"; {r['note']}" if r["note"] else "")
            else:
                usual[key] = said
            handed = re.findall(r"\$D/\S+\.(?:csv|xlsx)", r["arguments"])
            if r["result"] not in ("same", "differs", "not read") and handed and not any(re.search(GIVEN, a) for a in handed):
                r["result"], r["note"] = "not read", "it is handed other tables only"
            if key not in best or rank.index(r["result"]) < rank.index(best[key]["result"]):
                best[key] = r
    print("not run:", *sorted(" ".join(k) for k in listed - set(best)), sep="\n  ")
    rows = [best[k] for k in sorted(best)]
    for r in rows:
        r["note"] = re.sub(r"^subprocess\.CalledProcessError.*", "it starts another program, and that one stops", r["note"])         # no local path in the table
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, ("program", "arguments", "result", "note", *OTHERS, "opened", "page"), extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "commands:", ", ".join(f"{n} {k}" for k, n in Counter(r["result"] for r in rows).most_common()))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        sys.exit(names_again.child())
    if sys.argv[1:2] == ["tables"] and len(sys.argv) == 4:
        sys.exit(tables(sys.argv[2], sys.argv[3]))
    rerun.chosen, rerun.blocks, rerun.run_block = chosen, blocks, fewer              # rerun.py looks for the commands with these too, so `collect` needs them as well
    if sys.argv[1:2] == ["collect"] and len(sys.argv) > 3:
        sys.exit(collect(sys.argv[2], sys.argv[3:]))
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "run", "table", "show"):
        sys.exit(__doc__ if sys.argv[1:] != ["--help"] else print(__doc__))
    rerun.HERE = HERE
    rerun.subprocess.Popen = Bare if "--bare" in sys.argv else names_again.OneCore
    sys.argv = [a for a in sys.argv if a != "--bare"]
    if "--programs" in sys.argv:
        k = sys.argv.index("--programs")
        FEW = set(Path(sys.argv[k + 1]).read_text().split())
        del sys.argv[k:k + 2]
    if sys.argv[1] == "run":
        names_again.WORK = str(Path(sys.argv[2]).resolve()) + "/"
        threading.Thread(target=names_again.guard, kwargs=dict(limit=900), daemon=True).start()
    rerun.main()
