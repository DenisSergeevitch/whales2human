"""Run every published command that can read a date in S19A again, on copies of the table with the dates written in other ways.

  python3 -I experiments/one-day-two-names/again.py list                                the commands
  python3 -I experiments/one-day-two-names/again.py run WORK INPUTS NAME=FOLDER ...     run them (tools/rerun.py does the work)

Start it in the root of a checkout. The only thing added to tools/rerun.py (T-2643) is the rule that picks the programs:
a program is picked if it, or a program that it imports, names or is given, holds BOTH a name of the table (NAMES) and the word Date.
A program outside this list can touch the field only without naming it. sample() draws some of those as a check.
"""
import hashlib
import random
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import rerun  # noqa: E402

NAMES, DATE = r"S19A|s19a|[Rr]etag|RETAG|dswp-2014|DominicaCodas", r"\bDate\b"
# A program may fall into the trap if it, or a program that it follows, reads the field and shows no sign of bringing the two ways together.
QUOTED = r"""["']Date["']"""
FIELD = rf"(?:{QUOTED}|\.Date\b)"                                  # `.Date` was missing until the review by @DenisSergeevitch
HEBREW = r"מרץ|מאי|u05de|x9e|05DE|[Hh]ebrew|HEBREW|normali[sz]e_s19a"
SLASH = r"""replace\(\s*["']/["']|\[/-\]|\[-/\]|split\(["']/|%d/%m|translate|\[\^|\\D|findall|\(\\d"""
picked = rerun.chosen
HERE = "one-day-two-names/"
ALL = "--all" in sys.argv                                          # every copy on every command


def chosen(reads, only):
    """The programs to run. `reads` is 'dates' (the list), 'sample' (60 programs that name the table but never the field), 'unnamed'
    (programs that read a field "Date" and name neither table: the page may hand them one), or a file with one program a line."""
    programs, table, a = picked(NAMES, only)
    if reads == "unnamed":
        _, field, c = picked(QUOTED, only)                      # the .Date of such programs was read, not run
        return programs, field - table, sorted(set(c) - set(a))
    if Path(reads).is_file():
        return programs, set(Path(reads).read_text().split()), []
    _, date, b = picked(DATE, only)
    if reads == "sample":
        rest = sorted({k[0] for k in rerun.blocks(table - date, programs)[1]})
        return programs, set(random.Random(8).sample(rest, 60)), []
    return programs, {f for f in table & date if HERE not in f}, sorted(set(a) & set(b))


FOLDERS = ((r"S62R", "S62R"), (r"S04", "S04"), (r"S06", "S06"))
TABLES = ((r"DominicaCodas", "DominicaCodas.csv"), (r"S19A|[Rr]etag", "retag.csv"), (r"dialogue", "S01/sperm-whale-dialogues.csv"), (r"Haifa|S05", "Haifa_annotations.csv"),
          (r"S02|[Pp]acific", "pacific_coda_data.csv"), (r"S03|codasp\.gal|Gal[áa]pagos", "S03.csv"), (r"S782M|hvj6k|Mediterranean", "med.csv"), (r"S28V", "rsos211737_si_002.xlsx"))
NAME = r"`?\$?[A-Z]\w*`?"
SET = re.compile(rf"(?:\b(?:[Ss]et|and)|,)\s+({NAME}(?:(?:\s*,\s+and\s+|\s*,\s*|\s+and\s+){NAME})*)\s+to\s+(.{{0,320}}?)(?=\.\s|\.?$|,?\s+and\s+{NAME}\s+to\b|,\s+{NAME}\s+to\b)", re.S)


FIVE = {"D": "$D/DominicaCodas.csv", "P": "$D/pacific_coda_data.csv", "M": "$D/med.csv", "G": "$D/S03.csv"}
BOOK = "$D/rsos211737_si_002.xlsx"
TAGS = {"A": "$D/retag.csv", "R": "$D/retag.csv", "T": "$D/retag.csv"}
OWN = {**{f"experiments/{x}": TAGS for x in ("online_pace", "gap_domains", "pulse_range", "fourth_cross", "fourth_library", "fourth_tail")},
       "experiments/quietjoin_order": TAGS | {"C": "$D/DominicaCodas.csv"}, "experiments/pulse_trim": TAGS | {"X": "$D/IPI_dataset.xlsx"},
       "experiments/coda_1440": {"DIALOG": "$D/S01/sperm-whale-dialogues.csv", "MAY": "$D/S04", "BIRTH": "$D/Haifa_annotations.csv"},
       "experiments/coda_1251": {"CODAS": "$D/DominicaCodas.csv"}, "experiments/second-voice/": {"T": "$D/retag.csv"}, "experiments/unanswered": {"R": "$D/retag.csv"},                           # read by hand
       "experiments/held_marks": FIVE | {"C": "$D/rsos211737_si_002.xlsx", "R": "$D/retag.csv"}, "experiments/wait-count/": {"S01.csv": "$D/S01/sperm-whale-dialogues.csv"},
       "experiments/hidden_dates": FIVE | {"A": "$D/S04", "R": "$D/S62R", "X": "$D/S62R", "I": "$D/IPI_dataset.xlsx", "B": "$D/Haifa_annotations.csv"},
       "experiments/id_fourjoin_check": {"D": "$D"},
       # added after the review: these had been handed the folder of inputs in place of a file
       **{f"experiments/{x}": FIVE | {"C": BOOK, "V": BOOK} for x in ("crossings", "escape_window", "foreign_endings", "hidden_beats", "round_order", "hidden-second/", "order_cost", "repeat_grid")},
       "experiments/scale_overlap": FIVE | {"m": "full"}, "experiments/remote_endings": FIVE | {"V": BOOK, "A": "$D/S04", "R": "$D/S62R", "I": "$D/IPI_dataset.xlsx"},
       "experiments/birth_endings": FIVE | {"H": "$D/Haifa_annotations.csv", "R": "$D/S62R"},
       "experiments/bout_opening_repeat": {"R": "$D/retag.csv", "H": "$D/DominicaCodas.csv", "D": "$D/S01/sperm-whale-dialogues.csv"},
       "experiments/dialogue_": {"$(mktemp/s01.csv": "$D/S01/sperm-whale-dialogues.csv", "$(mktemp/s19.csv": "$D/retag.csv"},
       "experiments/unit-split-annotations/": {"S01": "$D/DominicaCodas.csv", "S28V": BOOK}}


def meant(text):
    folder = re.search(r"director|folder|scratch|writable|output", text)
    return next((f"$D/{name}" for sign, name in (FOLDERS if folder else TABLES) if re.search(sign, text)), None)


def variables(page, line):
    """What the text above a block of commands puts into its variables: {"D": "$D/DominicaCodas.csv"} for "Set D to the original
    DominicaCodas CSV". Several names and as many links go together in their order."""
    rows = Path(page).read_text(errors="replace").splitlines()
    a = line - 1
    while a > 0 and not re.match(r"#{1,4} ", rows[a - 1]):
        a -= 1
    text, found = re.sub(r"\]\([^)]*\)", "]", " ".join(rows[a:line - 1])), {}
    for m in re.finditer(r"\[([^\]]*)\](?:(?!\[|\. ).){0,60}? as `?\$([A-Z]\w*)`?", text):          # "[S19A] as `$T`"
        if meant(m[1]) and m[2] not in rerun.ALIAS:
            found[m[2]] = meant(m[1])
    for m in SET.finditer(text):
        names, links = re.findall(r"[A-Z]\w*", m[1]), re.findall(r"\[[^\]]*\][^\[]*", m[2])
        for name, what in zip(names, links if len(links) == len(names) > 1 else [m[2]] if len(names) == 1 else []):
            to = meant(what)
            if to and (name == "D" and Path(to).suffix or name not in rerun.ALIAS):
                found[name] = to
    return found


PLAIN = {"S01.csv", "S02.csv", "S03.csv", "S19A.csv", "S782M.csv", "Results.xlsx", "sperm-whale-dialogues.csv", "DominicaCodas.csv", "pacific_coda_data.csv", "retag.csv",
         "roles.csv", "rsos211737_si_002.xlsx", "S28V.xlsx", "pinned-s19a.csv"}
WORDS = {"TABLE": "$D/retag.csv", "PATH_TO_DominicaCodas.csv": "$D/DominicaCodas.csv", "PATH_TO_pacific_coda_data.csv": "$D/pacific_coda_data.csv",
         "WORKBOOK.xlsx": "$D/independentset/photo.xlsx", "DATA_DIR": "$D", "PATH_TO_DOMINICA_CODAS": "$D/DominicaCodas.csv", "S19A_CSV": "$D/retag.csv", "RETAG_CSV": "$D/retag.csv", "RETAG.csv": "$D/retag.csv", "S06_FOLDER": "$D/S06",
         "S120.csv": "$D/S120.csv",
         "$DOMINICA": "$D/DominicaCodas.csv", "$DOM": "$D/DominicaCodas.csv", "$PACIFIC": "$D/pacific_coda_data.csv", "$MED": "$D/med.csv", "$GALAPAGOS": "$D/S03.csv", "$BOOK": "$D/Results.xlsx",
         "$S19A_CSV": "$D/retag.csv", "$IDCALL": "$D/IDcallR_SpermWhaleCodas.csv", "$SURVEY": BOOK, "$REMOTE": "$D/S62R"}


def filled(wanted, programs, first=rerun.blocks):
    """rerun.blocks with the variables that the text of the page explains. A short name that it does not explain is taken as a new file."""
    out, number = first(wanted, programs)
    for page, line, all_steps in out:
        known = variables(page, line)
        for s in all_steps:
            for k, a in enumerate(s["given"]):
                own = next((v for start, v in OWN.items() if s["program"].startswith(start)), {})
                name = (re.findall(r"^\$\{?(\w+)\}?$", a) or [""])[0]
                new = name in ("O", "OUT") or len(name) == 1 and name != "D"
                s["given"][k] = (known | own).get(name, f"/tmp/{name}.tsv" if new else WORDS.get(a, a))
                if a in own:
                    s["given"][k] = own[a]
                elif a[:1] != "$" and Path(a).name in PLAIN:         # a bare name, or one beside the checkout
                    s["given"][k] = f"$D/{Path(a).name}"
                if a == "PATH":
                    s["given"][k] = {"--dominica": "$D/DominicaCodas.csv", "--idcall": "$D/IDcallR_SpermWhaleCodas.csv"}.get(s["given"][k - 1], a)
    return out, number


def guard(limit=1000):
    """End a program of ours that takes over `limit` MB: the computer is shared. Such a command counts as not tested."""
    while True:
        time.sleep(1)
        for line in subprocess.run(["ps", "-Ao", "pid=,rss=,command="], capture_output=True, text=True).stdout.splitlines():
            pid, size, command = line.split(None, 2)
            if "--child" in command and WORK in command and "sandbox-exec" not in command and int(size) > limit * 1024:
                print("over", limit, "MB:", command[-200:], flush=True)
                subprocess.run(["kill", "-9", pid])


def trap():
    """The programs of the list that may fall into it."""
    follow = lambda pattern: picked(pattern, "")[1]
    return follow(rf"(?s)\A(?!.*(?:{HEBREW})).*{FIELD}") & follow(r"S19A|s19a|[Rr]etag|RETAG|dswp-2014") \
        | follow(rf"(?s)\A(?!.*(?:{SLASH})).*{FIELD}") & follow("DominicaCodas")


class Later(Exception):
    """A block of programs that all show how they bring the two ways together, not in the sample of a sixth."""


def fewer(home, work, names, all_steps, changed, limit, passes, first=rerun.run_block):
    """The computer is shared. `nothing` and `split` run on a fifth of the blocks, drawn by the names of their programs. `other`, `swap`
    and `slash` run where `one` prints something else than the published table."""
    drawn = int(hashlib.sha256(" ".join(s["program"] for s in all_steps).encode()).hexdigest(), 16)
    fifth = drawn % 5 == 0 or ALL
    if not (ALL or passes or drawn % 6 == 0 or any(s["program"] in RISK for s in all_steps)):
        raise Later
    now = first(home, work, names, all_steps, {k: v for k, v in changed.items() if k not in ("other", "swap", "slash") and (k not in ("nothing", "split") or fifth)}, limit, passes)
    a, b = passes["plain"], passes.get("one", passes["plain"])
    if any((x["out"], x["files"], x["code"]) != (y["out"], y["files"], y["code"]) for x, y in zip(a, b)):
        now = first(home, work, names, all_steps, {k: v for k, v in changed.items() if k in ("other", "swap", "slash")}, limit, passes)
    return now


class OneCore(subprocess.Popen):
    """Programs that start one worker for each core get one here (Python 3.13 or later)."""
    def __init__(self, command, env=None, **k):
        super().__init__(command, env=env and {**env, "PYTHON_CPU_COUNT": "1"}, **k)


def child():
    """rerun.child on Python 3.14, where os.stat_result refuses a name that its first ten values already hold. rerun.py was tested on 3.12."""
    import os
    real, held = os.stat_result, ("st_mode", "st_ino", "st_dev", "st_nlink", "st_uid", "st_gid", "st_size")
    os.stat_result = lambda ten, names: real(ten, {k: v for k, v in names.items() if k not in held})
    import concurrent.futures
    import multiprocessing.pool
    for kind, name in ((multiprocessing.pool.Pool, "processes"), (concurrent.futures.ProcessPoolExecutor, "max_workers")):
        def one(self, *a, _first=kind.__init__, _name=name, **k):  # one worker, also where a program asks for eight
            k.pop(_name, None)
            _first(self, 1, *a[1:], **k)
        kind.__init__ = one
    sys.modules.pop("rerun")                                       # one study has a program of that name
    rerun.child(*sys.argv[2:])


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        sys.exit(child())
    rerun.HERE = Path(__file__).resolve()
    sys.argv = [a for a in sys.argv if a != "--all"]
    rerun.subprocess.Popen = OneCore
    if "run" in sys.argv:
        RISK = set() if ALL else trap()
        if "--reads" in sys.argv and "dates" not in sys.argv:      # any other list runs in full
            RISK = chosen(sys.argv[sys.argv.index("--reads") + 1], "")[1]
        WORK = str(Path(sys.argv[2]).resolve()) + "/"
        threading.Thread(target=guard, daemon=True).start()
    rerun.chosen, rerun.run_block, rerun.blocks = chosen, fewer, filled
    if "--reads" not in sys.argv:
        sys.argv += ["--reads", "dates"]
    rerun.main()
