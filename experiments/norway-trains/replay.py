"""Runs published commands that read the Norwegian train table S299R on the published table and on the copies of copies.py, and prints the lines that differ.

  python3 experiments/norway-trains/replay.py ORIGINALS WORK experiments/tempo_return.py   all commands of a program that stand on a page
  python3 experiments/norway-trains/replay.py ORIGINALS WORK --row 7                       the words or numbers behind row 7 of changes.csv: on the published
                                                                                           table, on its copies and on the 20 controls of each
  python3 experiments/norway-trains/replay.py ORIGINALS WORK --lot 30 --seed 1             30 commands by lot: do they still do what commands.csv says?

ORIGINALS holds the published input files under any names. They are found by SHA-256 and get the names that the commands use. Only S299R has to be there.
The others that it knows are two files of S429C, one each of S148M, S101B and S160W, the dialogues of S01, and what experiments/acoustic-compass/inputs19.csv
lists: S19A, 19 movement files of S06 and two lists that stand in this repository. A command whose file is missing does not run here.
WORK is a new folder outside the checkout, takes about 4 GB for two copies of the repository and its history, is kept and can be used again.
Options: --copies whales,gone     the copies to run, all six if not given
         --controls 20            and as many control copies of each, with as many rows by lot
         --apart                  the controls of trains, gone and all draw only trains that the authors count (copies.py --apart)
         --pick REGEX             print what the groups of the pattern find in the output that ends with code 0, for each table; the controls sorted
         --show REGEX             print the lines of every table that match, and not those that differ
         --most 20 (lines to print for each table)   --limit 120 (seconds for each run)   --write FILE (the results in the form of commands.csv)

The words: same. other = another output. stops = it ends with another exit code, with an error of Python or in words of its own.
reads none of it = no file that it opens is another one on that copy. does not run here = it does not end with 0 on the published table, most often
because an input is missing. What differs between two runs on the published table as well, such as a running time, does not count.
Where commands.csv says so, a command runs without the program's own checks on both tables: they stop it on a copy because a count is not the
published one. That counts only if it gives its published output without them too.
File names that a page leaves to its reader, such as PATH_TO_SUPPLEMENT_CSV or ../Supplement_data.csv, are filled in (FILL).
Commands run one after another through tools/rerun.py, with its fence on macOS. Elsewhere use a container: nothing keeps a program from your files there.
Python 3.11 or later with the packages of tools/rerun.md."""
import argparse, collections, csv, hashlib, importlib.util, json, os, random, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve()
TOP = HERE.parents[2]
SOURCES = {  # SHA-256 of an input: the names that the commands give it
    "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d":      # S299R
        "Supplement_data.csv s299r_supplement.csv S299R/Supplement_data.csv S299R/s299r_supplement.csv s299r/s299r_supplement.csv trains.csv trains INPUT.csv masking.csv positions.csv search.csv r.csv",
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb": "Manuscript_mtab_etab.Rd S148M/Manuscript_mtab_etab.Rd m.Rd minutes",                       # S148M
    "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5": "S101B.zip S101B/Data_Sheet_1.ZIP sheet.zip sheets.zip b.zip buzz.zip feed.zip",             # S101B
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8": "Supplementary_data.Rdata S160W/Supplementary_data.Rdata",                                  # S160W
    "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2": "clall.txt S429C/clall.txt",                                                                 # S429C
    "4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6": "S429C/ListOfTagsUsed.txt",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2": "dialogues.csv",                                                                            # S01
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": "retag.csv"}                                                                                # S19A
MORE = TOP / "experiments/acoustic-compass/inputs19.csv"           # file names and SHA-256 of what these programs read besides S299R: S19A, S06 and two lists
FILL = [(r"(?:\.\./)(?:private/)?(Supplement_data\.csv|sheet\.zip|search\.csv|Manuscript_mtab_etab\.Rd)", r"$D/\1"),
        (r"\$d/(.+)", r"$D/\1"),
        (r"PATH_TO_SUPPLEMENT(?:_DATA)?_CSV|\$\{?(?:CSV|TRAINS?|S299R|TABLE)\}?", "$D/Supplement_data.csv"),
        # written by one command of a page and read by the next: into the folder of outputs
        (r"(?:/private/|\.\./)?((?:t\d{4}|cases|results|primary|recount|score)\.json|depth236\.txt)", r"/tmp/\1"), (r"BEFORE\.csv", "/tmp/BEFORE.csv")]
EARLIER = {"experiments/recheck-ping-restart-risk/check.py": ("experiments/recheck-ping-restart-risk/score.py", ["$D/Supplement_data.csv"], "/tmp/score.json")}     # its page gives it in another block


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def filled(a):
    return next((m.expand(to) for form, to in FILL if (m := re.fullmatch(form, a))), a)


def alike(log, hashes, program, *arguments):
    """In the process of a program: what the runner does there, and the same for a program of this repository that it starts itself."""
    start = subprocess.Popen.__init__

    def init(self, args, *a, **k):
        at = next((i for i, x in enumerate(args) if str(x).endswith(".py")), 0) if isinstance(args, (list, tuple)) and args[0] == sys.executable else 0
        start(self, [*args[:at], str(HERE), "--child", log, hashes, *args[at:]] if at else args, *a, **k)
    subprocess.Popen.__init__ = init
    load("rerun", Path.cwd() / "tools/rerun.py").child(log, hashes, str(program), *map(str, arguments))


def prepare(R, originals, work):
    """The inputs under their names, and two copies of the repository. Returns the path of the published table."""
    if not (work / "made-by-replay").exists():
        if work.exists() and any(work.iterdir()):
            sys.exit("WORK is not empty and was not made by this program. Take a new folder.")
        sources, found = dict(SOURCES), {}
        with open(MORE, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                sources[r["sha256"]] = f"{sources.get(r['sha256'], '')} {r['filename']}"
        for f in sorted(p for p in originals.rglob("*") if p.is_file()):
            with open(f, "rb") as b:
                found.setdefault(hashlib.file_digest(b, "sha256").hexdigest(), f.resolve())
        for sha, names in sources.items():
            for to in (work / "names" / name for name in names.split() if sha in found):
                to.parent.mkdir(parents=True, exist_ok=True)
                to.exists() or to.symlink_to(found[sha])           # on a Mac two names can differ in the case of a letter only
        if not (work / "names/Supplement_data.csv").exists():
            sys.exit("ORIGINALS lacks Supplement_data.csv of S299R")
        for to in (work / "repo", work / "w/repo"):
            to.mkdir(parents=True)
            with subprocess.Popen(["git", "archive", "HEAD"], cwd=TOP, stdout=subprocess.PIPE) as head:
                subprocess.run(["tar", "-x", "-C", str(to)], stdin=head.stdout, check=True)
            if head.returncode:
                sys.exit("git archive failed")
            R.history(to, work, TOP)
        (work / "w/home").mkdir()
        (work / "made-by-replay").write_text("\n".join(s for s in sources if s not in found))
        print(f"{sum(s in found for s in sources)} of {len(sources)} inputs found", flush=True)
    return (work / "names/Supplement_data.csv").resolve()


def made(C, published, work, names):
    """{table: its folder} for copies such as gone and controls such as gone_07, or gone_07a with --apart."""
    place, read = {}, None
    for name in names:
        kind, _, seed = name.partition("_")
        to = place[name] = work / "copies" / (seed or "read") / kind
        if not (to / "Supplement_data.csv").exists():
            read = read or C.table(published)
            head, rows, at = read
            to.mkdir(parents=True, exist_ok=True)
            (to / "part").write_bytes(C.copy(head, rows, at, C.chosen(rows, at, int(seed.rstrip("a")) if seed else None, seed.endswith("a")), kind))
            (to / "part").rename(to / "Supplement_data.csv")
    return place


def listed(name):
    with open(HERE.with_name(name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("originals", type=Path); p.add_argument("work", type=Path); p.add_argument("program", nargs="*")
    p.add_argument("--row", type=int); p.add_argument("--lot", type=int); p.add_argument("--seed", type=int, default=1); p.add_argument("--all", action="store_true")
    p.add_argument("--copies"); p.add_argument("--controls", type=int, default=0); p.add_argument("--apart", action="store_true"); p.add_argument("--show"); p.add_argument("--pick"); p.add_argument("--write", type=Path)
    p.add_argument("--most", type=int, default=20); p.add_argument("--limit", type=int, default=120)
    a = p.parse_args()
    R, C, work = load("rerun", TOP / "tools/rerun.py"), load("copies", HERE.with_name("copies.py")), a.work.resolve()
    originals, out = a.originals.resolve(), a.write and a.write.resolve()
    os.chdir(TOP)                                                  # there the tool asks git which folders of the reader it has to close
    commands, kinds = listed("commands.csv"), a.copies.split(",") if a.copies else list(C.KINDS)
    if a.row:
        row = listed("changes.csv")[a.row - 1]
        a.program, a.pick, a.controls = [row["program"]], a.pick or row["pick"], a.controls or 20
        kinds = a.copies.split(",") if a.copies else row["copies"].split()
    todo = commands if a.all else random.Random(a.seed).sample(commands, a.lot) if a.lot else [c for c in commands if c["program"] in a.program]
    if a.row and row["arguments"]:
        todo = [c for c in todo if c["arguments"] == row["arguments"]]
    if not todo:
        sys.exit("no such command in commands.csv")
    published = prepare(R, originals, work)
    tables = kinds + [f"{k}_{n:02d}{'a' * a.apart}" for k in kinds if k in (("trains", "gone", "all") if a.apart else set(C.KINDS) - {"single"}) for n in range(1, a.controls + 1)]
    place, changed = R.trees(work / "names", made(C, published, work, tables), work)
    changed.pop("plain")
    names = {}
    for f in sorted(place["plain"].rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(place["plain"])))
    own, every, once = R.put, R.tracked, R.once
    R.put = lambda given, *rest: own([filled(x) for x in given], *rest)
    pages = sorted({c["page"] for c in todo})
    R.tracked = lambda kind: pages if kind == "*.md" else every(kind)
    known, wanted = ({(c["program"], c["arguments"]): c for c in x} for x in (commands, todo))
    count, got, seen = collections.Counter(), [], set()

    def show(name, r):
        for l in [l for t in R.texts(r).values() for l in t.splitlines() if re.search(a.show, l)][:a.most]:
            print(f"    {name:10} {l.strip()[:300]}", flush=True)

    def picked(r):
        out, texts = {}, ("" if r["code"] else r["out"], "" if r["code"] else "\n".join(R.texts(r).values()))
        for n, m in enumerate(re.finditer(a.pick, texts[0] if re.search(a.pick, texts[0], re.M) else texts[1], re.M), 1):
            place = " ".join(g for i, g in enumerate(m.groups(), 1) if g and i not in m.re.groupindex.values())
            for k, v in m.groupdict().items():
                out[f"{n}. {place} {k}"] = v
            if not m.groupdict():
                return {"found": place}
        return out

    def compare(values):
        """One paragraph for everything that --pick found on the published table: there, on each copy, and on its controls."""
        brief = lambda v: f"{float(v):.5g}" if re.fullmatch(r"[-+]?\d*\.\d+(?:e[-+]?\d+)?", v) else v
        for what in values["published"]:
            print(f"    {what}: published {brief(values['published'][what])}", flush=True)
            for kind in [t for t in tables if "_" not in t]:
                by_lot = [brief(values[t].get(what, "none")) for t in tables if t.startswith(kind + "_")]
                number = [v for v in by_lot if re.fullmatch(r"[-+\d.e]+", v)]
                found = ", ".join(f"{v} {n}" for v, n in collections.Counter(by_lot).most_common()) if len(number) < len(by_lot) else " ".join(sorted(by_lot, key=float))
                signed = f" (above 0 in {sum(float(v) > 0 for v in number)})" if number and any("." in v for v in number) else ""
                print(f"      {kind} {brief(values[kind].get(what, 'none'))}" + f"; {len(by_lot)} controls{' apart' * a.apart}: {found}{signed}" * bool(by_lot), flush=True)
    for page, line, steps in R.blocks({c["program"] for c in todo}, set(every("*.py")))[0]:
        more = [s for s in steps if s["id"] is not None and s["program"] in EARLIER]
        if more and not any(s["program"] == EARLIER[more[0]["program"]][0] for s in steps):
            program, given, to = EARLIER[more[0]["program"]]
            steps = [dict(program=program, given=given, stdin=None, stdout=to, id=None), *steps]
        todo_here = R.needed(steps)
        for s in steps:                                            # the runner looks for the files of one command in the next by their names
            s["given"] = [filled(x) for x in s["given"]]
            s["stdout"] = s["stdout"] and filled(s["stdout"])

        loose = {}                                                 # program: the copies on which it runs without its own checks
        for c in commands:
            if c["page"] == page and c["without its own checks"]:
                loose.setdefault(c["program"], set()).update(c["without its own checks"].split())
        of = lambda s, t: t.split("_")[0] in loose.get(s["program"], ())
        asked = [s for s in todo_here if s["id"] is not None]

        def ran(free, which):
            def step(s, *rest):                                    # both end in the runner's own child()
                R.HERE = HERE.parents[1] / "s19a-rows/replay.py" if free and s["program"] in loose else HERE
                return once(s, *rest)
            R.once = step
            return dict(R.run_block(work / "w", work, names, steps, {k: changed[k] for k in which}, a.limit, {}), done=list(which))
        runs = [(free, ran(free, which)) for free in (False, True) if (which := [t for t in tables if any(of(s, t) == free for s in asked)]) or not free]
        for k, s in enumerate(runs[0][1]["steps"]):
            first = runs[0][1]["passes"]["plain"][k]
            key = s["program"], first["args"].strip()
            if s["id"] is None or key in seen or (a.lot or a.row) and key not in wanted:
                continue
            seen.add(key)
            c, found, values = known.get(key, {}), {}, {"published": picked(first) if a.pick else {}}
            print(f"\n{page}:{line}  {key[0]} {key[1]}", flush=True)
            if a.show:
                show("published", first)
            for t in tables:
                free = of(s, t)
                block = dict(runs)[free]
                plain = block["passes"]["plain"][k]
                why = R.last(plain) or "no message" if plain["code"] else ""
                if free and not why and (plain["code"] != first["code"] or R.moved(first, plain, runs[0][1]["passes"].get("again", [first] * (k + 1))[k])):
                    why = "without its own checks it gives another output on the published table"
                quick = "_" in t and (a.pick or a.show)          # to compare every line of a control can take a minute, and only its numbers are asked for
                word, note = ("does not run here", why) if why else ("", "") if quick else R.verdict(block, k, t, set(changed[t]))
                word = found[t] = {"differs": "other", "not read": "reads none of it", "error": "does not run here"}.get(word, word)
                b = block["passes"].get(t, block["passes"]["plain"])[k]
                if "_" not in t:
                    expect = c.get(t, "")
                    count["as listed" if word == expect else "not as listed" if c else "new"] += 1
                    print(f"  {t}: {word}" + f", the list says {expect}" * (bool(c) and word != expect) + "  (without its own checks)" * free + f"  {note}" * (bool(note) and word not in ("same", "other")), flush=True)
                if a.pick:
                    values[t] = picked(b)
                elif a.show:
                    show(t, b)
                elif word == "other" and not a.lot and not a.all:
                    lines = R.difference(plain, b)[0]
                    print("\n".join("    " + l[:200] for l in lines[:a.most]) + f"\n    … {len(lines) - a.most} more" * (len(lines) > a.most), flush=True)
            if values["published"]:
                compare(values)
            got.append(dict(page=page, line=line, program=key[0], arguments=key[1], **{k: found.get(k, "") for k in C.KINDS}))
    print(f"\n{len(got)} commands, {count['as listed']} results as commands.csv says, {count['not as listed']} not" + f", {count['new']} of commands that are not listed" * bool(count["new"]))
    if missing := [" ".join(k) for k in wanted if k not in {(g["program"], g["arguments"]) for g in got}]:
        print(f"{len(missing)} listed commands did not run:", *missing[:40], sep="\n  ")
    if out:
        with open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, got[0], lineterminator="\n")
            w.writeheader()
            w.writerows(got)


if __name__ == "__main__":
    alike(*sys.argv[2:]) if sys.argv[1:2] == ["--child"] else main()
