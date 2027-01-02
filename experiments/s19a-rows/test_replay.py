"""Checks on a small made-up repository that replay.py compares only what ends well on the published table, with the same
commands in the first list and in the one of January, and that a list by line names the same codas where rows have gone or are sorted
anew. Run from anywhere with Python 3.11 or later: python3 experiments/s19a-rows/test_replay.py"""
import csv
import hashlib
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
READ = "import sys\nrows=open(sys.argv[1]).read().split()\n"
STAR = "try:\n    assert False\nexcept AssertionError:\n    print('fine')\n    raise SystemExit\n"                # past its own check it goes on to the next line
AWAY, NOT = "does not run here, it ends with ", "not compared. "
PAST = NOT + "Without its checks it "
MAIN = "def main():\n    assert rows[-1] == '3'\n    print(rows)\nif __name__ == '__main__': "                       # its work starts in an exit at the end of an if
SLEEP, CHANCE = "__import__('time').sleep(99)", "print(__import__('random').random())\n"
TIME = "print('time =', __import__('random').random())\n"
ONCE = "from pathlib import Path\nmark=Path.home()/'NAME'\nif mark.exists(): sys.exit('a second time')\nmark.touch()\n"        # breaks off in a second run
BY_ITSELF = "  what changes between two runs on the published table is not compared"
# a program for each row of the list: what follows READ, the word for the two repaired tables in the list, what replay.py has to say
ROWS = {
    "same": ("print('a')", "same", "same"), "other": ("print(rows)", "other", "other"), "stops": ("print({'3': 3}[rows[-1]])", "stops", "stops"),
    "code": ("print('a')\nsys.exit(rows[-1] != '3')", "other", "other"),                                             # the same print, another exit code
    "killed": ("import os\nprint('a', flush=True)\nif rows[-1] != '3': os.kill(os.getpid(), 9)", "stops", "stops"),       # by a signal, without an error text
    "trace": ("raise ValueError('always')", "same", AWAY + "1 on the published table: ValueError: always"),
    "quiet": ("sys.exit('missing input')", "same", AWAY + "1 on the published table: missing input"),                # no error text of Python
    "silent": ("sys.exit(2)", "same", AWAY + "2 on the published table: no message"),
    "half": ("print('a')\nsys.exit('missing input')", "same", AWAY + "1 on the published table: missing input"),     # it prints something first
    "meant": ("print(rows)\nsys.exit(3)", "other", "other"),                                                         # its code stands in INTENDED
    "words": ("sys.exit(sys.argv[2:] != ['one tag'])", "same", "same  it gives no text, only its exit code and last words are compared"),      # an argument of two words
    "aloud": ("print(rows, file=sys.stderr)", "other", "other"),                                                     # its result is on the error stream only
    "stuck": (SLEEP, "slow", "does not run here, it is out of time on the published table: no message"),
    "late": ("if rows[-1] != '3': " + SLEEP, "slow", "slow"),
    "behind": ("print('a')", "slow", "slow  the earlier command {late} is out of time on this table: no message"),
    "timed": (CHANCE + "print('a')", "same", "same" + BY_ITSELF),                                                    # its first line is another in every run
    "luck": (CHANCE, "same", NOT + "On the published table no line is the same in two runs"),
    "held": ("print('a')\nprint('held' if rows[-1] == '3' else 'failed', 'after', __import__('random').random(), 's')", "other", "other"),      # a word beside a running time
    "once": (CHANCE + "print('a')\nif rows[-1] == '3':\n    " + ONCE.replace("NAME", "once").replace("\n", "\n    "), "same",
             NOT + "On the published table it ends with 1 in a second run: a second time"),
    "sheds": ("print('a')\n" + CHANCE + ONCE.replace("NAME", "sheds").replace("if mark.exists(): sys.exit('a second time')", "if not mark.exists(): print('built')") + "print('b')", "other",
              NOT + "On the published table two runs do not have as many lines"),                                            # the first run prints one more
    "worn": (ONCE.replace("NAME", "worn") + "print('a')", "other", NOT + "On the published table it ends with 1 in a second run: a second time"),      # so its table does not matter
    "torn": (ONCE.replace("NAME", "torn").replace("sys.exit('a second time')", "raise ValueError('again')") + "print('a')", "stops",
             NOT + "On the published table it ends with 1 in a second run: ValueError: again"),
    "keeps": ("", "same", NOT + "It opened no repaired file"),                                                       # these two have their text in OWN
    "hands": ("open(sys.argv[2], 'w').write(rows[0])", "", ""), "given": ("", "same", "same"),                       # the earlier one of the two reads the table
    "star": ("assert len(rows) == 3 and rows[-1] == '3'\nprint(rows)", "other*", "other*"),
    "clock": (CHANCE + "assert rows[-1] == '3'\nprint('a')", "same*", "same*" + BY_ITSELF),
    "gate": ("if len(rows) != 3: raise ValueError('lines')\nif rows[-1] != '3': sys.exit('another table ' + str(rows))\nprint('a')", "same*", "same*"),
    "main": (MAIN + "sys.exit(main())", "other*", "other*"), "raises": (MAIN + "raise SystemExit(main())", "other*", "other*"),
    "checks": ("assert rows[-1] == '3'", "same*", PAST + "gives no text"),                                           # it says all by ending with 0
    "lost": (STAR + "sys.exit('missing input')", "same*", PAST + "ends with 1 on the published table: missing input"),
    "print": (STAR + "print('a')", "same*", PAST + "gives another output on the published table"),                    # ends with 0 and prints something else there
    "file": ("made=open(sys.argv[2], 'w')\n" + STAR.replace("print('fine')", "print('fine', file=made)") + "print('a', file=made)", "same*",
             PAST + "gives another output on the published table"),                                                  # the same in a file, and it prints nothing
    # with its checks it prints little that is the same in every run, so that says little about what it prints without them: another text, one beside a line
    # that is the same, a number beside nothing that is, and the same text, where the second run with the checks breaks off
    "answer": (STAR.replace("print('fine')", TIME[:-1]) + "print('answer =', 7)", "same*", PAST + "gives another output on the published table"),
    "headed": ("print('a')\n" + STAR.replace("print('fine')", TIME[:-1]) + "print('answer =', 7)", "same*", PAST + "gives another output on the published table"),
    "sown": ("print('a')\n" + STAR.replace("print('fine')", CHANCE[:-1]) + "print(7)", "same*", "same*" + BY_ITSELF),       # a heading that stays, and a number in every run
    "seven": (STAR.replace("print('fine')", CHANCE[:-1]) + "print(7)", "same*", PAST + "gives another output on the published table, and with them no line is the same in two runs"),
    "twice": ("print('a')\n" + CHANCE + STAR.replace("print('fine')", ONCE.replace("NAME", "twice").replace("\n", "\n    ")), "same*",
              PAST + "gives another output on the published table, and with them it ends with 1 in a second run: a second time"),
    "first": ("open(sys.argv[2], 'w').write('half')\nsys.exit('missing input')", "", ""),                            # an earlier step that leaves half a file
    "after": ("print(open(sys.argv[2]).read())", "same", "does not run here, the earlier command {first} ends with 1 on the published table: missing input"),
    "gives": ("open(sys.argv[2], 'w').write('a')\nsys.exit('a wrong table' if rows[-1] != '3' else 0)", "", ""),      # an earlier step that fails on the repaired tables only
    "takes": ("print(open(sys.argv[2]).read())", "stops", "stops  the earlier command {gives} ends with 1 on this table: a wrong table"),      # and its file is the same
    "ends": ("print('a')\nsys.exit('a gate fails' if rows[-1] == '3' else '2 gates fail')", "other", "other"),       # its code stands in INTENDED
    "breaks": ("print('a')\nif rows[-1] != '3': raise ValueError('another table')\nsys.exit('a gate fails')", "stops", "stops"),      # the same code, in INTENDED
}
OWN = {"keeps": "import sys\nfrom pathlib import Path\nkept=Path.home()/'kept'\nif not kept.exists(): kept.write_text(open(sys.argv[1]).read())\nprint(kept.read_text())\n",
       "given": "import sys\nprint(open(sys.argv[2]).read())\n"}                                                        # the first reads the table once, in its first run
ID = {name: str(i) for i, name in enumerate(ROWS, 1)}
# a table of six codas, line 2 to 7, a list that names two pairs of them by line, and tables where codas 12 and 14 have gone or where all stand the other way round
CODAS = {"names": "11 12 13 14 15 16", "fix/without": "11 13 15 16", "fix/linked": "16 15 14 13 12 11"}
PAIRS = "table,line,other_line,click_twice\nS19A,4,6,\nS19A,5,7,\ndialogues,4,6,\n"
LISTED = """import csv, hashlib, sys
from pathlib import Path
pairs = Path(__file__).parents[1] / 'tools/coda-pairs.csv'
if hashlib.sha256(pairs.read_bytes()).hexdigest() != '{}': sys.exit('another list')
rows = list(csv.DictReader(open(sys.argv[1], newline='')))
for p in csv.DictReader(open(pairs, newline='')):
    if p['table'] == 'S19A': print(*(rows[int(p[c]) - 2]['codaNUM2018'] for c in ('line', 'other_line')))
"""
PINNED = "import csv, sys\nprint(list(csv.DictReader(open(sys.argv[1], newline='')))[6 - 2]['codaNUM2018'])\n"
PARTLY = "import csv, sys\nrows = list(csv.DictReader(open(sys.argv[1], newline='')))\nprint(len(rows))\nprint(rows[5 - 2]['codaNUM2018'])\n"
STARTS = "import runpy, sys\nsys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name='__main__')\n"
GOES = "program,where,part\nexperiments/pinned.py,experiments/pinned.py:2,\nexperiments/partly.py,experiments/partly.py:4,the coda that it prints\n"
NEEDS, INTENDED = {"after": ID["first"], "takes": ID["gives"], "behind": ID["late"], "given": ID["hands"]}, {ID["meant"]: 3, ID["ends"]: 1, ID["breaks"]: 1}
ARGUMENTS = {"words": " 'one tag'"} | dict.fromkeys(("first", "after", "gives", "takes", "file", "hands", "given"), " $O/made.txt")


def row(name):
    word = ROWS[name][1]
    return {"id": ID[name], "program": f"experiments/{name}.py", "arguments": "$D/S19A.csv" + ARGUMENTS.get(name, ""), "seconds": 0 if name in ("stuck", "late", "behind") else 9, "clicks": word, "both": word, "needs": NEEDS.get(name, "")}


with tempfile.TemporaryDirectory() as t:
    repo, work, originals = (Path(t).resolve() / n for n in ("repo", "work", "originals"))
    for p in (repo / "tools", repo / "experiments/s19a-rows", *(work / n for n in ("names", "fix/clicks", "fix/both", "fix/without", "fix/linked", "w/home")), originals):
        p.mkdir(parents=True)
    (repo / "tools/rerun.py").write_bytes((ROOT / "tools/rerun.py").read_bytes())
    text = (ROOT / "experiments/s19a-rows/replay.py").read_text()
    assert text.count("\nINTENDED = {}") == 1
    (repo / "experiments/s19a-rows/replay.py").write_text(text.replace("\nINTENDED = {}", f"\nINTENDED = {INTENDED}"))
    for name, (body, *_) in ROWS.items():
        (repo / f"experiments/{name}.py").write_text(OWN.get(name, READ + body + "\n"))
    for name, its in (("renumber.py", (ROOT / "experiments/s19a-rows/renumber.py").read_text()), ("own-lines.csv", GOES), ("../partly.py", PARTLY), ("../unseen.py", PARTLY),
                      ("../listed.py", LISTED.format(hashlib.sha256(PAIRS.encode()).hexdigest())), ("../pinned.py", PINNED), ("../starts.py", STARTS), ("../../tools/coda-pairs.csv", PAIRS)):
        (repo / "experiments/s19a-rows" / name).write_text(its)
    for name, more, names in (("commands.csv", ("without",), ROWS), ("commands-late.csv", ("linked", "page", "note"), ())):
        with open(repo / "experiments/s19a-rows" / name, "w", newline="") as f:
            w = csv.DictWriter(f, ("id", "program", "arguments", "how", "seconds", "clicks", "both", "exact", "needs", "prints_to", "reads", *more), restval="")
            w.writeheader()
            w.writerows(map(row, names))
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    for c in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "x"]):
        subprocess.run(git + c, cwd=repo, check=True)

    # a WORK as prepare() leaves it, without the real tables
    spec = importlib.util.spec_from_file_location("rerun", ROOT / "tools/rerun.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    for folder, table in (("names", "1\n2\n3\n"), ("fix/clicks", "1\n2\n4\n"), ("fix/both", "1\n2\n4\n")):
        (work / folder / "S19A.csv").write_text(table)
    spec = importlib.util.spec_from_file_location("renumber", ROOT / "experiments/s19a-rows/renumber.py")
    renumber = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renumber)
    for folder, codas in CODAS.items():
        (work / folder / "codas.csv").write_text("\n".join(["codaNUM2018", *codas.split()]) + "\n")
        made = renumber.renumber(PAIRS, *(renumber.numbers(work / f / "codas.csv") for f in ("names", folder)))
        assert made == {"names": (PAIRS, 0, 0), "fix/without": ("table,line,other_line,click_twice\nS19A,3,4,\ndialogues,4,6,\n", 1, 1),
                        "fix/linked": ("table,line,other_line,click_twice\nS19A,5,3,\nS19A,4,2,\ndialogues,4,6,\n", 2, 0)}[folder], made
        if folder != "names":
            (work / "lists" / folder[4:] / "tools").mkdir(parents=True)
            (work / "lists" / folder[4:] / "tools/coda-pairs.csv").write_text(made[0])
    tool.trees(work / "names", {n: work / "fix" / n for n in ("clicks", "both")}, work)                                # replay.py makes the other two, with their lists
    for copy in (work / "repo", work / "w/repo"):
        subprocess.run(["git", "clone", "-q", repo, copy], check=True)
    (work / "made-by-replay").write_text("")

    listed = sum(bool(word) for _, word, _ in ROWS.values())
    def check(listname, *options):
        shutil.rmtree(work / "w/home", ignore_errors=True)              # what the programs left behind in the pass before
        (work / "w/home").mkdir()
        r = subprocess.run([sys.executable, repo / "experiments/s19a-rows/replay.py", originals, work, "--lot", str(listed), "--limit", "3", *options], cwd=t, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        said = {m[1]: "\n".join(l.strip() for l in m[2].splitlines()) for m in re.finditer(r"(?m)^\d+  experiments/(\w+)\.py .*\n((?:  .*\n)+)", r.stdout)}
        for name, (_, word, expected) in ROWS.items():
            expected = expected.format(**ID)
            assert not word or said[name] == (expected if expected.startswith("does not") else f"clicks: {expected}\nboth: {expected}"), (name, said.get(name))
        away = sum(x[2].startswith("does not run here") for x in ROWS.values())
        none = 2 * sum(x[2].startswith(("does not", NOT)) for x in ROWS.values())       # each of the two tables
        assert r.stdout.endswith(f"\n{listed} commands, {2 * listed} results in {listname}: {2 * listed - none} given again, 0 not, {none} without a run to compare with. "
                                 f"{away} commands do not run here\n"), r.stdout[-300:]
    check("commands.csv")
    first, second = (repo / "experiments/s19a-rows" / n for n in ("commands.csv", "commands-late.csv"))
    with open(first, newline="") as f:
        listed_rows = list(csv.DictReader(f))
    for path, keep, more in ((first, (), ("without",)), (second, listed_rows, ("linked", "page", "note"))):          # the same commands in the other list
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, ("id", "program", "arguments", "how", "seconds", "clicks", "both", "exact", "needs", "prints_to", "reads", *more), restval="", extrasaction="ignore")
            w.writeheader()
            w.writerows(keep)
    check("commands-late.csv", "--late")
    with open(first, "w", newline="") as f:
        w = csv.DictWriter(f, ("id", "program", "arguments", "how", "seconds", "clicks", "both", "exact", "needs", "prints_to", "reads", "without"), restval="")
        w.writeheader()
        w.writerows({"id": i, "program": f"experiments/{name}.py", "arguments": f"{given}$D/codas.csv", "seconds": 9, "without": "other" if name == "listed" else ""}
                    for i, (name, given) in enumerate((("listed", ""), ("pinned", ""), ("partly", ""), ("starts", "experiments/pinned.py "), ("unseen", "")), 1))
    away, part = "not compared. experiments/pinned.py goes by line (experiments/pinned.py:2), and here other rows stand there", \
                 "other  Goes by line and names other rows here: the coda that it prints (experiments/partly.py:4)"
    unseen = "other  We have not looked whether it goes by line"                       # no word for these two tables in the lists, and not in own-lines.csv
    for name, given, expected in (("listed", "", "  without: other\n    @@ -2 +1,0 @@\n    -14 16\n  linked: same\n"), ("pinned", "", f"  without: {away}\n  linked: {away}\n"),
                                  ("starts", "experiments/pinned.py ", f"  without: {away}\n  linked: {away}\n"),
                                  *((name, "", f"  without: {said}\n    6\n    4\n    14\n    16\n  linked: {said}\n    14\n    13\n") for name, said in (("partly", part), ("unseen", unseen)))):
        r = subprocess.run([sys.executable, repo / "experiments/s19a-rows/replay.py", originals, work, f"experiments/{name}.py", "--tables", "without,linked"], cwd=t, capture_output=True, text=True)
        assert r.returncode == 0 and r.stdout.endswith(f"experiments/{name}.py {given}$D/codas.csv\n" + expected), r.stdout + r.stderr
print("ok")
