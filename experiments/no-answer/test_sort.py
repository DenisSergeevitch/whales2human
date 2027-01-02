"""Do the limits of sort.py go by the tables that were asked for, does it know a line again when a time, a multiple or the verdict in it changes,
and does it tell a line that stays from one that moves? Nine made-up commands with a known answer. No whale data.

  python3 -I experiments/no-answer/test_sort.py
"""
import csv
import gzip
import json
import subprocess
import sys
import tempfile
from pathlib import Path

SORT = Path(__file__).resolve().parent / "sort.py"
# fresh tables asked for in each world, on how many the line stands, on how many of these it says yes, on how many of the first 16 the command ends well
CASES = {1: (20, 10, 4, 16, "too few"), 2: (20, 11, 4, 16, "too few"), 3: (20, 15, 5, 16, "too often"), 4: (10, 8, 4, 16, "too often"),
         5: (10, 7, 4, 16, "too few"), 6: (20, 20, 4, 16, "no"), 7: (20, 20, 9, 6, "not judged by the first eight")}
# a p that never changes, in a line that does not either while the one above it does, and in a line with another number that changes
STAYS = {8: ("{0} pairs\nother recordings p = 0.012\n", "0"), 9: ("6 of 6 dates up, {0} pairs, p = 0.031\n", "1")}


def says(p):
    """A line with all that makes it another one: a multiple, the running time, the blank that numpy puts before a bracket, and the verdict."""
    return (f"answers x{1 + p:.2f} [{p:.2f} {'0.57' if p < .05 else '0.5 '}] against chance (1000 draws, {3 + p:.2f}s) p = {p}: "
            f"{'PASS' if p < .05 else 'FAIL, nothing is shown'}\n")


def run(p, code=0, line=True):
    return [dict(code=code, out=says(p) if line else "nothing\n", err="", files={}, args="", sec=1)]


def write(work, k, passes):
    with gzip.open(work / "runs" / f"{k:04d}.gz", "wt") as f:
        json.dump(dict(page="made-up.md", line=1, steps=[dict(id=k, program=f"made-up-{k}.py")], passes=passes), f)


def made(asked, stands, yes, well):
    passes = {"plain": run(.02), "again": run(.02)}
    for i, t in enumerate(f"{world}{n:02d}" for n in range(1, 9) for world in ("family", "turned")):
        passes[t] = run((.01 if t < "family04" else .3) + i / 1000, 0 if i < well else 1)
    for i in range(asked):
        passes[f"family{i + 9:02d}"] = run(.03 + i / 10000 if i < yes else .4 + i / 1000, line=i < stands)
        passes[f"turned{i + 9:02d}"] = run(.5 + i / 1000)
    return passes


def main():
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "runs").mkdir()
        for k, (*case, _) in CASES.items():
            write(work, k, made(*case))
        for k, (text, _) in STAYS.items():
            tables = ["plain", "again"] + [f"{world}{n:02d}" for world in ("family", "turned") for n in range(1, 9)]
            write(work, k, {t: [dict(run(.5)[0], out=text.format(40 + max(0, i - 1)))] for i, t in enumerate(tables)})
        for step in (["read", work, work / "values.csv"], ["decide", work / "values.csv", work / "decided.csv"]):
            subprocess.run([sys.executable, "-I", str(SORT), *map(str, step)], check=True, capture_output=True)
        with open(work / "decided.csv", newline="") as f:
            rows = {int(r["id"]): r for r in csv.DictReader(f)}
    got = {k: "too often" if r["too_often_in"] else "too few" if r["too_few_tables_in"] else "no" for k, r in rows.items()}
    wrong = 0
    for k, (text, right) in STAYS.items():
        found = rows[k]["moves"]
        wrong += found != right
        print(f"{text.format('N')!r}: {'its line moves' if found == '1' else 'set aside'}" + ("" if found == right else ", should be the other"))
    for k, (asked, stands, yes, well, right) in CASES.items():
        found = got.get(k, "not judged by the first eight")
        wrong += found != right
        print(f"{asked} tables asked for, the line on {stands}, yes on {yes}, {well} of the first 16 end well: {found}" + ("" if found == right else f", should be {right}"))
    sys.exit(f"{wrong} wrong" if wrong else 0)


if __name__ == "__main__":
    if sys.argv[1:] == ["--help"]:
        print(__doc__)
    elif sys.argv[1:]:
        sys.exit(__doc__)
    else:
        main()
