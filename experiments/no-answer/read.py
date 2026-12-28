"""Check what was read by hand on the pages, and count the answer from it.

  python3 -I experiments/no-answer/read.py check DECIDED.csv    each line of read.csv against the values, each sentence against its page. Prints how many commands are about what
  python3 -I experiments/no-answer/read.py answer DECIDED.csv   how many commands about two whales say yes too often in each world, and which published yes rest on that.
                                                                Then the same by the earlier rules, which set nothing aside and count any flagged value of the command

DECIDED.csv comes from `sort.py decide`. read.csv has a row for each command that the first tables flag (set `flagged`), for each of the 60 others that were drawn
(`drawn`), and for each other command with a published yes that depends on who answered whom (`yes`, only for claims.py). Four more commands stopped on every table of
other exchanges until a moved call got the day of its new place. They came after the draw and are not flagged, so all four are read (`new`). yes.csv names the values
that the first lines of the pages quote for a yes about two whales. Three of its rows turned out to be about one whale (read.csv) and count for nothing. The columns
of read.csv:

  about      what its values are about
  but        patterns for the lines that are about something else, `pattern => class`. A pattern is looked for in "NUMBER PLACE | LINE".
             NUMBER tells equal lines apart, PLACE says whether it is a p or a range and where it stands in the line
  aside      why the moved tables cannot judge this command
  unfit      the worlds whose tables fail a check that the program makes of its own input (asserts.csv). There it counts as a command that stops
  page       two whales: the page that explains the program. Else the page on which the command stands
  concludes  yes, no or open: what this page says to the question of the line
  also       for a yes: does another comparison on the page, one that is not flagged, carry it too?
  line       the line that decides: of the class by which the command goes, the one that says yes on most of the first sixteen tables, a flagged one if there is any.
             In the set `yes` the first published yes
  verdict    the sentence with the conclusion
  cause      a sentence which says that something both whales share could make such a value without an answer. Empty if there is none

A value is set aside if its own line does not move with the tables, if it also rests on calls of other lists that no table moves (apart.csv, `yes`), or if its
command or its line is named as one that the tables cannot judge.
A command goes by the first of the classes below that one of its other values has.
"""
import csv
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
AT = "bd0fae90772fff66ca955740cedc45b7b5ca9f1c"                      # the pages as they stood when the commands were taken from them
CLASSES = ["two whales", "the exchange", "one whale", "on purpose", "no test"]
ASIDE = "set aside"
TWO = CLASSES[0]
KEY = ("id", "file", "which", "place", "line")                         # what tells the values of DECIDED.csv apart


def load(path, aside=True):
    read = {}
    for row in csv.DictReader(open(HERE / "read.csv", newline="", encoding="utf-8")):
        row["but"] = [tuple(x.split(" => ")) for x in row["but"].split(" ; ") if x]
        read[row["id"]] = row
    found, apart = {}, {tuple(r[c] for c in KEY): r["rests"] for r in csv.DictReader(open(HERE / "apart.csv", newline="", encoding="utf-8"))}
    for v in csv.DictReader(open(path, newline="", encoding="utf-8")):
        v["apart"] = apart.get(tuple(v[c] for c in KEY)) == "yes"
        v["first"] = int(v["first_family"]), int(v["first_turned"])
        v["flagged"], v["moves"], v["often"], v["few"] = max(v["first"]) >= 3, v["moves"] == "1", v["too_often_in"].split(), v["too_few_tables_in"].split()
        v["about"] = about(read[v["id"]], v, aside) if v["id"] in read else None
        for w in read[v["id"]]["unfit"].split() if aside and v["id"] in read else ():
            if int(v[f"{w}_asked"]):
                v["often"], v["few"], v[f"{w}_tables"] = [x for x in v["often"] if x != w], sorted({*v["few"], w}), "0"
        found.setdefault(v["id"], []).append(v)
    return read, found


def quoted(found):
    """The rows of yes.csv, each with its value"""
    rows = list(csv.DictReader(open(HERE / "yes.csv", newline="", encoding="utf-8")))
    return [(row, next((v for v in found[row["id"]] if all(v[c] == row[c] for c in ("which", "place", "line"))), None)) for row in rows]


def about(row, v, aside=True):
    if aside and (row["aside"] or not v["moves"] or v["apart"]):
        return ASIDE
    text = f"{v['which']} {v['place']} | {v['line']}"
    return next((name for pattern, name in row["but"] if re.search(pattern, text) and (aside or name != ASIDE)), row["about"])


def goes_by(vs):
    return next((name for name in CLASSES if any(v["about"] == name for v in vs)), ASIDE)


def decides(vs, kind="flagged"):
    """The line by which a command goes. Ties go to the first in DECIDED.csv."""
    name = goes_by(vs)
    own = [v for v in vs if v["about"] == name]
    if kind == "yes":
        return next(v for v in own if v["published_yes"] == "1")
    return max([v for v in own if v["flagged"]] or own, key=lambda v: sum(v["first"]))


def page(path):
    got = subprocess.run(["git", "-C", str(HERE), "show", f"{AT}:{path}"], capture_output=True, text=True, encoding="utf-8")
    if got.returncode:
        sys.exit(f"{path} at {AT[:10]} is not in this checkout. Fetch the history first")
    return " ".join(got.stdout.split())


def check(path):
    read, found = load(path)
    wrong = []
    flagged = {k for k, vs in found.items() if any(v["flagged"] for v in vs)}
    kept = {kind: {k for k, row in read.items() if row["set"] == kind} for kind in ("flagged", "drawn", "new", "yes")}
    if kept["flagged"] != flagged or len(kept["drawn"]) != 60 or len(kept["new"]) != 4:
        wrong.append("read.csv does not hold each flagged command, 60 others and the four that came later")
    if kept["yes"] != {k for k, vs in found.items() if any(v["published_yes"] == "1" and v["moves"] for v in vs)} - flagged - kept["drawn"] - kept["new"]:
        wrong.append("read.csv does not hold each other command with a published yes")
    text = {row["page"]: page(row["page"]) for row in read.values()}
    for k, row in read.items():
        vs = found[k]
        name = goes_by(vs)
        two = name == TWO
        if name != ASIDE and decides(vs, row["set"])["line"] != row["line"]:
            wrong.append(f"{k}: another line decides: {decides(vs, row['set'])['line']}")
        if name == ASIDE and row["line"] not in [v["line"] for v in vs]:
            wrong.append(f"{k}: the line is not in its output")
        for pattern, other in row["but"]:
            if other not in [*CLASSES, ASIDE] or not any(re.search(pattern, f"{v['which']} {v['place']} | {v['line']}") for v in vs):
                wrong.append(f"{k}: no line for {pattern} => {other}")
        if row["about"] not in CLASSES or two != (row["concludes"] in ("yes", "no", "open")) or two != bool(row["verdict"]) or (row["concludes"] == "yes") != (row["also"] in ("yes", "no")):
            wrong.append(f"{k}: a field is missing or too many")
        wrong += [f"{k}: not on {row['page']}: {row[f]}" for f in ("verdict", "cause") if row[f] not in text[row["page"]]]
    for kind, words in (("flagged", "commands that the first tables flag"), ("drawn", "commands drawn from the rest"),
                        ("new", "commands that came after the draw"), ("yes", "other commands with a published yes")):
        ids = [k for k, row in read.items() if row["set"] == kind]
        by = Counter(goes_by(found[k]) for k in ids)
        vs = [v for k in ids for v in found[k] if v["flagged"] or kind != "flagged"]
        print(f"{len(ids)} {words}:", ", ".join(f"{by[name]} {name}" for name in [*CLASSES, ASIDE] if by[name]))
        print(f"  {len(vs)} of their values" + (" are flagged" if kind == "flagged" else " depend") + f", {sum(v['about'] == ASIDE for v in vs)} of them set aside:"
              f" {sum(not v['moves'] for v in vs)} because their line stays the same, {sum(v['moves'] and v['apart'] for v in vs)} because calls are in it that no table moves, the others by name")
        said = Counter(read[k]["concludes"] for k in ids if read[k]["concludes"])
        print("  the pages of the commands about two whales say", ", ".join(f"{n} {name}" for name, n in said.most_common()) + ".",
              sum(bool(read[k]["cause"]) for k in ids if read[k]["concludes"]), "of these name something shared")
    wrong += [f"yes.csv, {row['id']}: no such published yes, or not on {row['page']}: {row['claim']}" for row, v in quoted(found)
              if not v or v["published_yes"] != "1" or not v["moves"] or row["claim"] not in page(row["page"])]
    if {row["page"] for row, _ in quoted(found)} != {row["page"] for row in read.values() if row["concludes"] == "yes"}:
        wrong.append("yes.csv does not hold each page that concludes yes")
    values = {tuple(v[c] for c in KEY) for vs in found.values() for v in vs}
    wrong += [f"apart.csv, {r['id']}: not filled in, or no such value: {r['line']}" for r in csv.DictReader(open(HERE / "apart.csv", newline="", encoding="utf-8"))
              if (r["id"] in read) != (r["rests"] in ("yes", "no")) or tuple(r[c] for c in KEY) not in values]
    print(*wrong, sep="\n") if wrong else print("Each line stands in the output of its command and each sentence on its page")
    return len(wrong)


def answer(path):
    share(path, True)
    print("\nBY THE RULES OF 27 DECEMBER, 05:06 UTC: nothing is set aside, and any flagged value of a command counts")
    share(path, False)


def share(path, now):
    read, found = load(path, now)
    if not any(int(v["family_asked"]) + int(v["turned_asked"]) for vs in found.values() for v in vs):
        sys.exit("DECIDED.csv holds no fresh table")
    flagged = [k for k, row in read.items() if row["set"] == "flagged"]
    drawn, new = ([k for k, row in read.items() if row["set"] == kind] for kind in ("drawn", "new"))
    if not now:
        found |= {k: [v for v in found[k] if v["flagged"]] for k in flagged}
    two = [k for k in flagged if goes_by(found[k]) == TWO]
    n, m, rest = sum(goes_by(found[k]) == TWO for k in drawn), sum(goes_by(found[k]) == TWO for k in new), len(found) - len(flagged) - len(new)
    low, high = wilson(n, len(drawn))
    whole, least, most = (len(two) + m + rest * x for x in (n / len(drawn), low, high))
    print(f"About two whales: {len(two)} of the {len(flagged)} flagged commands, {m} of the {len(new)} that came later and {n} of the {len(drawn)} drawn from the other {rest}."
          f" So {whole:.0f} of {len(found)} ({least:.0f} to {most:.0f})")
    pages = {read[k]["page"] for k in two}
    for world in ("family", "turned", "all"):
        often, few = ([k for k in two if any(world in v[column] for v in found[k] if v["about"] == TWO or not now)] for column in ("often", "few"))
        few = [k for k in few if k not in often]
        print(f"{world}: {len(often)} say yes too often, {len(often) / whole:.0%} ({len(often) / most:.0%} to {len(often) / least:.0%}), on {len({read[k]['page'] for k in often})} of {len(pages)} pages."
              f" {len(few)} more are not judged there")
        if now and often:
            print("  their pages say", ", ".join(f"{m} {name}" for name, m in Counter(read[k]["concludes"] for k in often).most_common()))
            print(*(f"  yes: {k} {read[k]['program']} on {read[k]['page']}, carried by another comparison too: {read[k]['also']}" for k in often if read[k]["concludes"] == "yes"), sep="\n")


def wilson(k, n, z=1.96):
    mid, half = (k / n + z * z / 2 / n) / (1 + z * z / n), z * ((k / n * (1 - k / n) + z * z / 4 / n) / n) ** .5 / (1 + z * z / n)
    return mid - half, mid + half


if __name__ == "__main__":
    if sys.argv[1:] == ["--help"]:
        print(__doc__)
    elif len(sys.argv) == 3 and sys.argv[1] in ("check", "answer"):
        sys.exit(dict(check=check, answer=answer)[sys.argv[1]](sys.argv[2]))
    else:
        sys.exit(__doc__)
