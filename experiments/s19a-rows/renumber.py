"""renumber.py: a list that names rows of S19A by their line, with the lines of another table that was made from S19A.

  python3 -I renumber.py S19A.csv NEW.csv tools/coda-pairs.csv OUT.csv

Leave a row out of S19A, or sort the rows anew, and the rows behind it stand on other lines. A list by line then names other codas, and a program
that reads it leaves out the wrong ones without a word. This finds every row again by codaNUM2018, a number that no two rows of S19A share, and
writes the list with the lines of NEW.csv. An entry that names a row which NEW.csv does not have goes. So a coda that two tags heard still
counts once if one of its two rows has gone.

These columns hold lines, the header is line 1:
  tools/coda-pairs.csv                                                line, other_line, click_twice (where table is S19A)
  tools/shared-clicks.csv                                             line, other_line (where table is S19A)
  experiments/galapagos-ocean/extensions/dominica/retag_context.csv   row
  experiments/s19a-rows/rows.csv                                      line

It does not help a program that has line numbers in its own text."""
import csv, io, sys
from pathlib import Path

LISTS = ("tools/coda-pairs.csv", "tools/shared-clicks.csv", "experiments/galapagos-ocean/extensions/dominica/retag_context.csv", "experiments/s19a-rows/rows.csv")
COLUMNS = ("line", "other_line", "click_twice", "row")


def numbers(table):
    """{line: codaNUM2018} of a version of S19A"""
    with open(table, encoding="utf-8-sig", newline="") as f:
        found = {line: r["codaNUM2018"] for line, r in enumerate(csv.DictReader(f), 2)}
    if len(set(found.values())) != len(found): sys.exit(f"{table}: two rows share one codaNUM2018")
    return found


def renumber(text, old, new):
    """(the text of the list for the new table, entries with another line, entries that go). old and new come from numbers()"""
    header, *entries = csv.reader(io.StringIO(text, newline="")); out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(header)
    place = {n: str(line) for line, n in new.items()}; columns = [header.index(c) for c in COLUMNS if c in header]; moved = gone = 0
    if not columns: sys.exit("no column of this list holds lines")
    for e in entries:
        if "table" in header and e[header.index("table")] != "S19A": w.writerow(e); continue
        lines = {i: place.get(old[int(e[i])]) for i in columns if e[i]}; gone += None in lines.values()
        if None in lines.values(): continue
        moved += any(e[i] != line for i, line in lines.items()); w.writerow([lines.get(i, x) for i, x in enumerate(e)])
    return out.getvalue(), moved, gone


if __name__ == "__main__":
    if len(sys.argv) != 5: sys.exit(print(__doc__))
    table, other, source, target = sys.argv[1:]
    text, moved, gone = renumber(Path(source).read_bytes().decode("utf-8"), numbers(table), numbers(other))
    Path(target).write_bytes(text.encode("utf-8")); print(f"{moved} entries with another line, {gone} gone. Written: {target}")
