"""The programs of the second round: they came to main after the first list and read an angle of S06 themselves. Reads the text of the repository and runs nothing.

  python3 later.py ALL.csv OUT.csv     from the top folder of a clean copy of main at b7f50416eb; ALL.csv is what choose.py writes there

Taken are the programs of ALL.csv that are neither in chosen.csv nor in commands.csv, have pitch, head, roll, Aw or Mw in quotes and name loadmat, whosmat, prh1, S06
or s06; and those that import or start one of these from the same folder. Left out is what names the repair: posture, put_right, tilt( or nose-axis.
"""
import csv
import re
import sys
from pathlib import Path

ANGLE, READS = re.compile(r"""["'](pitch|head|roll|Aw|Mw)["']"""), re.compile(r"loadmat|whosmat|prh1|S06|\bs06\b")
REPAIR = re.compile(r"posture|put_right|\btilt\(|nose-axis|nose_axis")
HERE = "experiments/posture-audit"


def gets(text, folder, names):
    """does a program import or start one of the names from its own folder?"""
    line = r"(?:from|import)\s+(?:experiments\.)?{0}\b|{0}\.py" if folder == "experiments" else r"\b(?:from|import)\b[^\n]*\b{0}\b|{0}\.py"
    return any(re.search(line.format(re.escape(n)), text) for n in names)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(print(__doc__))
    old = {r["program"] for n in ("chosen", "commands") for r in csv.DictReader(open(f"{HERE}/{n}.csv", newline=""))}
    rows = [r for r in csv.DictReader(open(sys.argv[1], newline="")) if r["program"] not in old]
    text = {f: Path(f).read_text(errors="replace") for f in {r["program"] for r in rows}}
    direct = {f for f, t in text.items() if ANGLE.search(t) and READS.search(t) and not REPAIR.search(t)}
    beside = {f for f, t in text.items() if f not in direct and not REPAIR.search(t)
              and gets(t, str(Path(f).parent), {Path(g).stem for g in direct if Path(g).parent == Path(f).parent})}
    with open(sys.argv[2], "w", newline="") as o:
        w = csv.writer(o, lineterminator="\n")
        w.writerow(["program", "how", "fields", "arguments"])
        for r in rows:
            f = r["program"]
            if f in direct or f in beside:
                w.writerow([f, "reads" if f in direct else "gets it", " ".join(sorted(set(ANGLE.findall(text[f])))), r["arguments"]])
    print(len(text), "programs came after the first list,", len(direct), "read an angle,", len(beside), "get one from the same folder")
