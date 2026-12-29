"""Which programs count the 25 codas credited to the wearer of sw14_106a after its tag seems to have come off?

  python3 late_codas.py make INPUTS OUT              write OUT/whole, OUT/other and OUT/without
  python3 late_codas.py find OUT WORK [part] [min]   run published commands on whole, other and without
  python3 late_codas.py table WORK                   sort the runs into WORK/late-codas.csv, one row for each program

Start it in the root of a checkout. INPUTS holds the public files, in any folders, but each once and under its name in late-codas.sha256. `make`
finds the tables with the 25 codas by these names: dswp-2014-2016-retagged-maor-2025.csv (S19A, always needed), sperm-whale-dialogues.csv and
DominicaCodas.csv (S01), codamd.csv, codasp.csv and focal-coarticulation-metadata.csv (S58B). It names those that are missing and goes on
without them. All other files are linked unchanged. OUT must not hold an earlier result. `find` takes no more programs after [min] minutes,
60 if not given. Called again with the same WORK it goes on with those that are left.
In `other` the 25 rows belong to another whale (number 9, no name) and keep their place, since many programs name rows by number. In
`without` they are missing. A program that checks a SHA-256, SHA-1 or MD5 with hashlib gets that of the file in INPUTS.
One program alone: python3 experiments/off-whale-audit/cut.py run OUT/other PROGRAM ARGUMENTS

Commands, their inputs and the comparison are those of ../off-whale-audit/audit.py (#2403), which asked the same of the S06 records.
CAUTION: `find` runs programs of this repository by many authors. The macOS sandbox closes the network to them and lets them write only to a
folder that this run has made for each worker in WORK, and to /dev. It DOES NOT STOP THEM FROM READING: they can open every file that you can
open, except in the six folders of your home that audit.FENCE names (.ssh, .aws, .config, .claude, Library/Keychains, Documents). Keys and
private files elsewhere are not protected, the service of the keychain stays within reach (#4618), and what a program prints or writes can stay
in WORK. This guards against accidents and not against a program written to do harm. cut.py alone sets up no sandbox. So run only commands
that you trust, in an isolated environment, such as a virtual machine, that holds no credentials and no private files.
This needs macOS. Python 3.12, numpy, scipy, pandas, openpyxl, xlrd, matplotlib, scikit-learn. A program without its package ends in an error.
"""
import csv
import hashlib
import io
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "off-whale-audit"))
import audit  # noqa: E402

PLACES = "discoveries", "theories/current", "theories/failed", "none"
OFF, LIMIT = 30625, 20                                             # s: the tag came off (T-298), one command
READS = re.compile(r"17b37605|retag|S19A|dswp-2014|[\"']Focal[\"']|1856c8bf|sperm-whale-dialogues|dialogues\.csv")
LABEL = re.compile(r"\bFocal\b|\bWhale\b|focal")
ENDS = re.compile(r"30_?655|30_?625|306_?250|306_?550|30_?598|30_?595")          # it ends 106a itself
CHANGE = {"Focal": "0.0", "focal": "False", "Whale": "9", "whale": "", "IDN": "0", "Name": ""}
S19A, S01 = "S19A/dswp-2014-2016-retagged-maor-2025.csv", "S01/sperm-whale-dialogues.csv"
NAMES = {S19A: ("retag.csv", "retagged.csv", "S19A.csv", "s19a.csv", "roles.csv", "RETAG.csv", "R.csv", "codas.csv", "S19A/roles.csv", "retagged/codas.csv",
                "dswp-2014-2016-retagged-maor-2025.csv"),
         S01: ("S01.csv", "s01.csv", "dialogues.csv", "DIALOGUES.csv", "sperm-whale-dialogues.csv"), "S01/DominicaCodas.csv": ("DominicaCodas.csv",),
         "codamd.csv": ("S58B/codamd.csv",), "codasp.csv": ("S58B/codasp.csv",), "focal-coarticulation-metadata.csv": ()}


# ---- the three folders

def late(rows, head, numbers):
    """Places of the 25 codas: by time and label in S19A and S01, by coda number in the other tables"""
    at = {k: n for n, k in enumerate(head)}
    key = next((k for k in ("codaNUM2018", "codanum") if k in at), None)
    for n, r in enumerate(rows):
        if "TsTo" in at:
            own = r[at["Focal"]] in ("1", "1.0") if "Focal" in at else r[at["Whale"]] == "1"
            if r[at["Tag" if "Tag" in at else "REC"]].startswith("sw106a") and own and float(r[at["TsTo"]]) >= OFF:
                yield n
        elif r[at[key]].split(".")[0] in numbers:
            yield n


def edit(raw, numbers, drop):
    lines = raw.decode("utf-8", "surrogateescape").splitlines(keepends=True)
    head, *rows = csv.reader([x.lstrip("\ufeff") for x in lines])
    hit = set(late(rows, head, numbers))
    out = [lines[0]]
    for n, (line, r) in enumerate(zip(lines[1:], rows)):
        if n in hit and drop:
            continue
        if n in hit:
            b = io.StringIO()
            csv.writer(b, lineterminator="\r\n" if line.endswith("\r\n") else "\n").writerow([CHANGE.get(k, x) for k, x in zip(head, r)])
            line = b.getvalue()
        out.append(line)
    return "".join(out).encode("utf-8", "surrogateescape"), len(hit)


def make(inputs, out):
    inputs, out, sums = Path(inputs).resolve(), Path(out).resolve(), {}
    files = [f for f in sorted(inputs.rglob("*")) if f.is_file()]
    found, number = {f.name: f for f in files}, Counter(f.name for f in files)
    if twice := [n for n in (Path(x.split()[1]).name for x in open(HERE / "late-codas.sha256")) if number[n] > 1]:
        sys.exit(f"INPUTS holds more than one {', '.join(twice)}")
    if "sums.json" in map(str.lower, found):
        sys.exit("INPUTS holds a sums.json, a name that this program needs in OUT")
    if Path(S19A).name not in found:
        sys.exit(f"INPUTS needs {Path(S19A).name}, see late-codas.sha256 for all names")
    if old := [k for k in ("whole", "other", "without") if (out / k).exists()]:
        sys.exit(f"{out} already holds {', '.join(old)}: name a new folder")
    for name in NAMES:
        if Path(name).name not in found:
            print("missing", Path(name).name, "- no fair comparison for programs that read it")
    rows = csv.DictReader(io.StringIO(found[Path(S19A).name].read_text(encoding="utf-8")))
    numbers = {r["codaNUM2018"] for r in rows if r["Tag"] == "sw106a" and r["Focal"] == "1.0" and float(r["TsTo"]) >= OFF}
    for kind in ("whole", "other", "without"):
        (out / kind).mkdir(parents=True)
        for name, more in NAMES.items():
            if Path(name).name not in found:
                continue
            raw = found[Path(name).name].read_bytes()
            new, n = (raw, 0) if kind == "whole" else edit(raw, numbers, kind == "without")
            print(kind, name, n, "codas changed")
            for to in (name, *more):
                (out / kind / to).parent.mkdir(parents=True, exist_ok=True)
                (out / kind / to).write_bytes(new)
            for h in ("sha256", "sha1", "md5"):
                sums[hashlib.new(h, new).hexdigest()] = hashlib.new(h, raw).hexdigest()
        taken = {Path(x).name for name, more in NAMES.items() for x in (name, *more)}
        for f in found.values():
            if f.name not in taken:
                for to in (out / kind / f.relative_to(inputs), out / kind / f.name, *([out / kind / "S06" / f.name] if "prh" in f.name else [])):
                    to.parent.mkdir(parents=True, exist_ok=True)
                    if not to.exists():
                        to.symlink_to(f)
    for kind in ("other", "without"):
        with open(out / kind / "sums.json", "x") as f:
            f.write(json.dumps(sums))


# ---- which programs

def programs():
    """{program: "ends 106a itself", "no label" or "to run"} for all that read a coda table or import one that does"""
    text = {f: Path(f).read_text(errors="replace") for f in audit.tracked("*.py") if not f.startswith("experiments/tag-off/")}
    named, uses = defaultdict(list), defaultdict(set)
    for f in text:
        named[Path(f).stem].append(f)
    for f, s in text.items():
        for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", s, re.M):
            for n in re.split(r"[, ]+", m[1] or m[2]):
                same = named.get(n.split(".")[-1], [])
                uses[f].update(g for g in same if len(same) == 1 or Path(g).parent == Path(f).parent)
    has = {f: [bool(x.search(s)) for x in (READS, LABEL, ENDS)] for f, s in text.items()}
    out = {}
    for f in text:
        whole, new = {f}, {f}
        while new := {g for x in new for g in uses[x]} - whole:
            whole |= new
        reads, label, ends = (any(has[x][k] for x in whole) for k in range(3))
        if reads:
            out[f] = "no label" if not label else "ends 106a itself" if ends else "to run"
    return out


def pages_of(found):
    """{program: result pages that link it or its folder}, "none/" if there is none"""
    links = defaultdict(set)
    for page in (p for d in PLACES[:3] for p in audit.tracked(f"{d}/*.md")):
        if Path(page).name != "README.md" and not page.endswith("-summary.md"):
            for x in re.findall(r"experiments/[\w./-]*\w", Path(page).read_text(errors="replace")):
                links[x].add(page)
                links[str(Path(x).parent)].add(page)
    del links["experiments"]
    return {f: sorted(links.get(f, set()) | links.get(str(Path(f).parent), set())) or ["none/"] for f in found}


def audited():
    """Programs on S06 whose output #2403 saw move only when the calls after the off times went too"""
    rows = list(csv.DictReader(open(HERE.parent / "off-whale-audit/commands.csv")))
    return {r["program"] for r in rows if r["records"] == "same" != r["both"]}, {r["program"] for r in rows if r["both"] == "same"}


# ---- running them

WORD = re.compile(r"^(--[\w-]+=)?(RETAG|RETAG_CSV|CSV|S19A|S01|DATA|DIALOGUES|DIALOGUES_CSV|CLALL|INPUT|INPUTS|D)(?=/|$)")
BARE = re.compile(r"(?:/tmp/)?[\w.-]+\.(?:csv|tsv|json|txt|npz|png|jsonl)")
audit.ALIAS.update(dict.fromkeys(("S19A", "RETAG", "RETAG_CSV", "CSV", "R", "T", "S19"), S19A), CLALL="clall.txt", DOMINICA_CODAS_CSV="S01/DominicaCodas.csv",
                   **dict.fromkeys(("S01", "DIALOG", "DIALOGUES", "DIALOGUES_CSV"), S01),
                   **dict.fromkeys(("DATA", "DATA_DIR", "INPUTS_DIR", "INPUT_DIR", "IN", "INPUT", "INPUTS"), "."))


def once(s, root, names, out, w, printed):
    """One command. It can write to out.parent only, so its input and what it prints are kept in w, where it cannot leave a link for us to follow."""
    fence = ["/usr/bin/sandbox-exec", "-p", audit.FENCE % out.parent]
    given = [WORD.sub(lambda m: (m[1] or "") + "$" + m[2], a) for a in s["given"]]
    args = []
    for a in audit.place(given, root, out, names):
        option, a = (a.split("=", 1)[0] + "=", a.split("=", 1)[1]) if a.startswith("--") and "=" in a else ("", a)
        args.append(option + (str(out / Path(a).name) if BARE.fullmatch(a) and a not in names and not Path(a).exists() else a))
    stdin = subprocess.DEVNULL
    if s["stdin"]:
        if s["stdin"] != "|":
            read = subprocess.run([*fence, "/bin/cat", audit.place([s["stdin"]], root, out, names)[0]], stdin=subprocess.DEVNULL, capture_output=True)
            if read.returncode:
                raise OSError(read.stderr.decode(errors="replace"))
            printed = read.stdout.decode(errors="replace")
        (w / "in").write_text(printed)
        stdin = open(w / "in")
    mode = ["whole"] if root.name == "whole" else ["run", str(root)]
    command = [*fence, sys.executable, "-I", "-B", str(audit.HERE / "cut.py"), *mode, s["program"], *args]
    env = dict(PATH="/usr/bin:/bin", HOME=str(out.parent / "home"), TMPDIR=str(out), PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               VECLIB_MAXIMUM_THREADS="1", LANG="en_US.UTF-8", MPLBACKEND="Agg")
    start = time.time()
    with open(w / "o", "wb") as o, open(w / "e", "wb") as e:
        p = subprocess.Popen(command, env=env, stdin=stdin, stdout=o, stderr=e, start_new_session=True)
        try:
            code = p.wait(LIMIT)
        except subprocess.TimeoutExpired:
            code = "time"
        try:
            os.killpg(p.pid, 9)
        except (ProcessLookupError, PermissionError):
            pass
        p.wait()
    printed = (w / "o").read_text(errors="replace")
    if s["stdout"]:
        to = Path(audit.place([s["stdout"]], root, out, names)[0])
        if to.is_relative_to(out) and to.resolve().is_relative_to(out):
            to.write_text(printed)
    clean = lambda t: t.replace(str(out), "$O").replace(str(w), "W").replace(str(root), "$D").replace(str(Path.cwd()), "REPO")
    files = {str(f.relative_to(out)): clean(f.read_text(errors="replace")) for f in out.rglob("*")
             if not f.is_symlink() and f.is_file() and f.stat().st_size < 5e6 and f.stat().st_mtime >= start - .01}
    return dict(code=code, out=clean(printed), err=clean((w / "e").read_text(errors="replace"))[-1500:], files=files, args=clean(" ".join(args))), printed


def broken(r):
    return r["code"] in ("time", "stdin") or "Traceback" in r["err"] or r["code"] != 0 and not r["out"]


def find(out, work, part="", minutes="60"):
    out, work, end = Path(out).resolve(), Path(work).resolve(), time.time() + 60 * float(minutes)
    kinds, (old, still) = programs(), audited()
    wanted = {f for f, k in kinds.items() if part in f and (f in old or k == "to run" and f not in still)}
    names = {k: {} for k in ("whole", "other", "without")}
    for k, found in names.items():
        for f in sorted((out / k).rglob("*")):
            found.setdefault(f.name, f)
    (work / "runs").mkdir(parents=True, exist_ok=True)
    taken = {json.loads(f.read_text())["program"] for f in (work / "runs").glob("*.json")}
    jobs, lock, todo = queue.Queue(), threading.Lock(), []
    for page, line, steps in audit.blocks(set(kinds), set(audit.tracked("*.py")))[0]:
        for k, s in enumerate(steps):
            if s["program"] in wanted - taken and not {"--self-test", "--test", "--selftest"} & set(s["given"]):
                taken.add(s["program"])
                todo.append((page, line, steps, k))
    linked = pages_of({job[2][job[3]]["program"] for job in todo})
    for job in sorted(todo, key=lambda job: next(n for n, d in enumerate(PLACES) if linked[job[2][job[3]]["program"]][0].startswith(d))):
        jobs.put(job)                                              # discoveries first
    print(jobs.qsize(), "programs to run", flush=True)

    def chain(steps, k):
        """The step and those before it whose files it reads"""
        need = [k]
        for i in range(k - 1, -1, -1):
            made = [(audit.tail(steps[j]) - set(names["whole"])) & audit.tail(steps[i]) for j in need]
            if any(made) or steps[need[-1]]["stdin"] == "|" and i == need[-1] - 1:
                need.append(i)
        return [steps[i] for i in reversed(need)]

    def one(w, page, line, steps, k):
        runs, to = {}, w / "box/OUT"
        for name in ("whole", "other", "without", "again"):
            if name != "whole" and broken(runs["whole"]) or name == "again" and all(runs["whole"][x] == runs[k][x] for k in ("other", "without")
                                                                                    for x in ("out", "files", "code")):
                break
            if to.resolve() != to:
                raise RuntimeError(f"a program put a link in the place of {to}")
            shutil.rmtree(to, ignore_errors=True)                  # w is new, so this can only be the output of the version before
            to.mkdir()
            root, printed = out / ("whole" if name == "again" else name), ""
            for s in chain(steps, k):
                try:
                    runs[name], printed = once(s, root, names[root.name], to, w, printed)
                except (OSError, RuntimeError) as e:               # RuntimeError: a link that leads to itself
                    runs[name] = dict(code="stdin", out="", err=repr(e), files={}, args="")
        key = hashlib.sha1(steps[k]["program"].encode()).hexdigest()[:12]
        (work / "runs" / f"{key}.json").write_text(json.dumps(dict(program=steps[k]["program"], page=page, line=line, runs=runs)))

    def worker(i):
        w = Path(tempfile.mkdtemp(prefix=f"w{i}-", dir=work))      # never a folder that was there before
        (w / "box/home").mkdir(parents=True)
        while time.time() < end:
            try:
                with lock:
                    job = jobs.get_nowait()
            except queue.Empty:
                return
            one(w, *job)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(int(os.environ.get("AUDIT_WORKERS", max(1, (os.cpu_count() or 2) // 2))))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    left = {job[2][job[3]]["program"] for job in todo} - {json.loads(f.read_text())["program"] for f in (work / "runs").glob("*.json")}
    if left:
        sys.exit(f"{len(left)} of {len(todo)} programs were not run. The same command goes on with them")


# ---- sorting them

WORDS = re.compile(r"verdict|supported|inconclusive|\bpass|\bfail|refut|\bheld|\bholds|retire", re.I)


def verdict(runs):
    a = runs["whole"]
    if a["code"] == "time":
        return "too slow"
    if broken(a):
        return "input missing or error"
    if "again" not in runs:
        return "same both ways"
    for name in ("other", "without"):
        if runs[name]["code"] == "time":
            return "too slow"
        if runs[name]["code"] != a["code"]:
            return "stops: it checks its counts" if name == "other" else "stops only without the rows"
        if audit.moved(a, runs[name], runs["again"]):
            return "moves with the label" if name == "other" else "moves only without the rows"
    return "same both ways"


def words(runs):
    """Do lines with a word of verdict read the same, numbers aside? Empty if the output does not move or the program ends early."""
    answer = verdict(runs)
    name = "without" if answer.endswith("without the rows") else "other"
    if not answer.startswith("moves") or broken(runs[name]):
        return ""
    found = [Counter(audit.NUMBER.sub("#", x) for t in (r["out"], *r["files"].values()) for x in t.splitlines() if WORDS.search(x)) for r in (runs["whole"], runs[name])]
    return "same" if found[0] == found[1] else "differ"


def crossings(runs):
    """Numbers that change their sign, or cross .01, .025, .05 or .1 on a line that speaks of a p, in either version. Only lines that have the same
    words and stand equally often in both outputs are compared, so it is a hint where to look and no count of results."""
    if not verdict(runs).startswith("moves"):
        return ""
    value, shape, most = lambda x: float(x.replace("\u2212", "-")), lambda x: audit.NUMBER.sub("#", x), 0
    for name in ("other", "without"):
        n, pages = 0, [{"": r["out"], **r["files"]} for r in (runs["whole"], runs[name], runs["again"])]
        for f in set(pages[0]) & set(pages[1]):
            a, b, c = (defaultdict(list) for _ in pages)
            for page, found in zip(pages, (a, b, c)):
                for x in audit.lines(page.get(f, "")):
                    found[shape(x)].append(x)
            for w in a:
                if len(a[w]) == len(b[w]) == len(c[w]):
                    for x, y in ((x, y) for x, y, z in zip(a[w], b[w], c[w]) if x == z != y):
                        for i, j in zip(map(value, audit.NUMBER.findall(x)), map(value, audit.NUMBER.findall(y))):
                            crossed = any((i - t) * (j - t) < 0 for t in (.01, .025, .05, .1)) and 0 <= min(i, j) <= max(i, j) <= 1
                            n += i * j < 0 or crossed and bool(re.search(r"\bp\b|p=|p_|_p\b|sided|chance", x, re.I))
        most = max(most, n)
    return most


def table(work):
    kinds, done = programs(), {}
    for f in sorted((Path(work) / "runs").glob("*.json")):
        j = json.loads(f.read_text())
        done[j["program"]] = (verdict(j["runs"]), words(j["runs"]), crossings(j["runs"]), j["runs"]["whole"]["args"], f'{j["page"]}:{j["line"]}')
    linked = pages_of(done)
    with open(Path(work) / "late-codas.csv", "x", newline="") as f:    # never over a table that is there, least of all the published one
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["program", "answer", "verdict_words", "crossings", "arguments", "command_from", "result_pages"])
        for p, (answer, same, crossed, args, where) in sorted(done.items()):
            w.writerow([p, answer, same, crossed, args, where, " ".join(linked[p][:4])])
    print("programs that read a coda table:", len(kinds), dict(Counter(kinds.values())))
    print("tried:", len(done), dict(Counter(v[0] for v in done.values())))
    print("verdict words where the output moves:", dict(Counter(v[1] for v in done.values() if v[0].startswith("moves"))))
    print("with a crossing:", dict(Counter(v[0] for v in done.values() if v[2])))


if __name__ == "__main__":
    what, rest = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if what == "make" and len(rest) == 2:
        make(*rest)
    elif what == "find" and len(rest) in (2, 3, 4):
        find(*rest)
    elif what == "table" and len(rest) == 1:
        table(*rest)
    else:
        print(__doc__)
