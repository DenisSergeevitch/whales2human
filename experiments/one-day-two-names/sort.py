"""Sort the commands that again.py has run into classes, by the outputs on the five copies of the table.

  python3 -I experiments/one-day-two-names/sort.py WORK[,WORK2 ...] OUT.csv [PROGRAMS.csv]     one row for each command, one for each program
  ... --drawn WORK4                                                           adds the 60 programs drawn as a check, marked "drawn"
  python3 -I experiments/one-day-two-names/sort.py WORK --show PART [COPY]    the lines that differ on a copy (`one`), dates in one spelling

not tested   ended in an error or too slow on the published table (the note says why)
no table     opened neither table
same         prints the same when each day has one name
label only   only the spelling of a date or the order of lines moved: the same once dates are written in one way and lines are sorted
two names    a number moves, also with the other name for the whole day (`other`), and not when the two names change places (`swap`)
spelling     a number moves, and it moves under `swap` too: the order or the text of the names matters, for example to a seeded random draw or
             to a program that drops names it cannot read. It may count a day twice as well: `swap` shows the size of the silly part. Read by hand
other        a number moves under `one` alone. Read by hand
not started  a listed program with a command that no run has started (see fewer() in again.py). Not tested
stops        runs on the published table and stops on both corrected ones. If it cannot read the spelling of `one` only, `other` decides
"""
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path[:0] = [str(Path("tools").resolve()), str(Path(__file__).resolve().parent)]
import again  # noqa: E402
import rerun  # noqa: E402

MONTH = {"מרץ": "03", "מאי": "05", "\\u05de\\u05e8\\u05e5": "03", "\\u05de\\u05d0\\u05d9": "05"}
MAIN = "f5762c9fa"                                                     # the study is about the programs of this revision
COPIES = ("one", "other", "swap", "slash", "split", "nothing")
SIGN = r"dswp|retag|roles|codas\.csv|[Ss]19[Aa]\.csv"                   # names of S19A in the folder of inputs


def plain_dates(run):
    """The lines of an output, sorted, with every date in numbers."""
    found = []
    for name, text in sorted(rerun.texts(run).items()):
        for word, n in MONTH.items():
            text = text.replace(word, n)
        text = re.sub(r"\b(\d\d)/(\d\d)/(20\d\d)\b", r"\1-\2-\3", text)
        text = re.sub(r"\d+\.\d+ ?s(?=\))", "s", text)             # how long a step took
        found += [f"[{name}] " + re.sub(r"\s+", " ", re.sub(r"-{3,}", "---", x)).strip() for x in rerun.lines(text)]
    return sorted(found)


def moves(work, row, name):
    """'no', 'label', 'number', 'stops' or 'slow' for one command on one copy."""
    passes = json.loads((work / "runs" / row["file"]).read_text())["passes"]
    if name not in passes:                                         # see fewer() in again.py
        return ""
    if any(x[row["step"]]["code"] == -9 for x in passes.values()):  # our guard ended it for its memory, now here and now there
        return "slow"
    if row["result"] in ("same", "not read"):
        return "no"
    if row["result"] == "stops":
        return "stops"
    if row["result"] != "differs":
        return "slow"
    a, b = (plain_dates(passes[n][row["step"]]) for n in ("plain", name))
    return "label" if a == b else "number"


def classes(work):
    have = json.loads((work / "changed.json").read_text())
    tables = {n: {(r["program"], r["arguments"]): r for r in rerun.results(work, n)} for n in COPIES if n in have}
    for key, r in sorted(tables["one"].items()):
        out = dict(program=key[0], arguments=key[1], page=r["page"], note=r["note"], tables=" ".join(t for t, sign in (("S19A", SIGN), ("S01", "DominicaCodas")) if re.search(sign, r["opened"])))
        if r["result"] in ("error", "too slow", "not known"):
            yield out | {"class": "not tested", "note": f'{r["result"]}: {r["note"]}'}
            continue
        if r["result"] == "not read":
            yield out | {"class": "no table"}
            continue
        m = {n: moves(work, t[key], n) for n, t in tables.items() if key in t}
        if "slow" in m.values():
            yield out | {"class": "not tested", "note": "too much memory or time"}
            continue
        m["read"] = "other" if m["one"] == "stops" and m["other"] in ("no", "label", "number") else "one"      # the copy that decides
        kind = {"no": "same", "label": "label only", "stops": "stops"}.get(m[m["read"]])
        if not kind:
            kind = "spelling" if m["swap"] not in ("", "no", "label") else "two names" if m["other"] not in ("", "no", "label") else "other"
        yield out | m | {"class": kind}


def why(note):
    """The reason why a command could not be tested, in one of a few words."""
    for word, sign in (("too slow or too much memory", r"^too slow|too much memory"), ("a Python package", r"ModuleNotFound"),
                       ("sound that we do not hold", r"(?i)\.(wav|flac|mp3|aif)|/S07|audio|sndfile"), ("a folder in place of a file", r"IsADirectory"),
                       ("another file that we do not hold", r"No such file|[Mm]issing|MISSING|not permitted")):
        if re.search(sign, note):
            return word
    return "another error"


def on_main():
    """The files of MAIN, or all tracked ones in the made-up repository of test.py."""
    r = subprocess.run(["git", "ls-tree", "-r", "--name-only", MAIN], capture_output=True, text=True)
    return set(r.stdout.splitlines() if r.returncode == 0 else rerun.tracked("*"))


def lists():
    """{program: "first" or "added"} for all listed programs with a command that were on main at MAIN: those that name a table and the date, and those whose page hands them one."""
    old, out = on_main(), {}
    for name, reads in (("first", "dates"), ("added", "unnamed")):
        programs, wanted, _ = again.chosen(reads, "")
        out |= {k[0]: name for k in rerun.blocks(wanted, programs)[1] if k[0] in old}
    return out


def coverage(rows):
    """The rule of the plan: of the programs with a command that name "Date" in quotes in their own text, those tested, without those that open no table."""
    own = [r for r in rows if r["reads the date"] == "quoted" and r["list"] != "extra"]
    for label, some in (("first list only", [r for r in own if r["list"] == "first"]), ("all listed programs, the rule of the plan", own)):
        some = [r for r in some if r["class"] != "no table"]
        tested = [r for r in some if r["class"] not in ("not tested", "not started")]
        print(f"coverage, {label}: {len(tested)} of {len(some)} = {len(tested) / max(1, len(some)):.1%}")
    print("listed programs that no run has started:", sum(r["class"] == "not started" for r in rows))


ORDER = ("two names", "spelling", "other", "stops", "label only", "same", "not tested", "no table")      # the strongest of its commands stands for a program


def main():
    if sys.argv[2] == "--show":
        work = Path(sys.argv[1]).resolve()
        copy = (sys.argv[4:] or ["one"])[0]
        for r in rerun.results(work, copy):
            if sys.argv[3] in r["program"] and r["result"] in ("differs", "stops"):
                passes = json.loads((work / "runs" / r["file"]).read_text())["passes"]
                a, b = (Counter(plain_dates(passes[n][r["step"]])) for n in ("plain", copy))
                print("##", r["program"], r["arguments"], "|", r["page"], "|", r["result"], r["note"])
                print("\n".join(sorted([f"- {x}" for x in (a - b).elements()] + [f"+ {x}" for x in (b - a).elements()], key=lambda x: x[2:])))
        return
    drawn = []
    if "--drawn" in sys.argv:
        k = sys.argv.index("--drawn")
        drawn = [r | {"list": "drawn"} for r in classes(Path(sys.argv[k + 1]).resolve())]
        del sys.argv[k:k + 2]
    rows, seen = [], set()
    for w in sys.argv[1].split(","):                               # a later folder adds commands and copies, and replaces those not tested before
        new = list(classes(Path(w).resolve()))
        count = Counter((r["program"], r["page"]) for r in new)
        for key, n in count.items():                               # the same commands of a page with other inputs in place of its variables
            old = [r for r in rows if (r["program"], r["page"]) == key and r["class"] == "not tested"]
            if len(old) <= n:
                rows = [r for r in rows if r not in old]
                seen -= {(r["program"], r["arguments"]) for r in old}
        for r in new:
            key = r["program"], r["arguments"]
            old = next((x for x in rows if (x["program"], x["arguments"]) == key), None) if key in seen else None
            if old and old["class"] == "not tested" and r["class"] != "not tested":
                rows.remove(old)
            elif old:                                              # a copy that had not run on this command
                old |= {n: r[n] for n in COPIES if r.get(n) and not old.get(n)}
                continue
            seen.add(key)
            rows.append(r)
    listed, old = lists(), on_main()
    rows = [r | {"list": listed.get(r["program"], "extra")} for r in rows if r["program"] in old]       # extra: chosen by hand
    for r in rows + drawn:
        r["note"] = re.sub(r"'~[^']*python'", "'python'", r["note"])
    rows.sort(key=lambda r: (r["program"], r["arguments"]))
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.DictWriter(f, ("program", "list", "arguments", "class", *COPIES, "read", "tables", "note", "page"), lineterminator="\n", restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows + drawn)
    out = []
    for p in sorted({r["program"] for r in rows + drawn} | set(listed)):
        mine = [r for r in rows + drawn if r["program"] == p]
        best = min(mine, key=lambda r: ORDER.index(r["class"])) if mine else {"class": "not started", "list": listed[p], "note": "", "page": ""}
        text = Path(p).read_text(errors="replace")
        own = "quoted" if re.search(again.QUOTED, text) else "dotted" if re.search(again.FIELD, text) else "no"
        out.append({"program": p, "list": best["list"], "commands": len(mine), "class": best["class"], "reads the date": own,
                    "why not": why(best["note"]) if best["class"] == "not tested" else "", "page": best["page"]})
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", newline="") as f:
            w = csv.DictWriter(f, list(out[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(out)
    coverage([r for r in out if r["list"] != "drawn"])
    print("why not tested, programs:", dict(Counter(r["why not"] for r in out if r["why not"] and r["list"] != "drawn").most_common()))
    print("drawn as a check:", dict(Counter(r["class"] for r in out if r["list"] == "drawn").most_common()))
    print(len(rows), "commands,", len({r["program"] for r in rows}), "programs")
    for k, n in Counter(r["class"] for r in rows).most_common():
        print(f"{n:6} {k:12} {len({r['program'] for r in rows if r['class'] == k})} programs")
    tested = [r for r in rows if "one" in r]
    print("commands that move a number under `split` (they group by the text of the date):", sum(r.get("split") in ("number", "stops") for r in tested))
    twice = [r["nothing"] for r in tested if r.get("nothing")]
    print("commands that move on the same bytes:", sum(x != "no" for x in twice), "of", len(twice))


if __name__ == "__main__":
    main()
