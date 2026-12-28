"""The separate recounts of the three tests with listed types. Shares no code with rerun.py and joins the tables in another way.

Usage: python3 -I experiments/listed-types/rerun_check.py retag.csv PROGRAM_check.py sperm-whale-dialogues.csv
Names come from guy_coda_type. A call is found by its gaps rounded to 1 ms. A call not found keeps its old name."""
import csv
import hashlib
import io
import pathlib
import sys

SHAS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
table, name, talk = sys.argv[1:4]
for path, sha in zip((table, talk), SHAS):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != sha:
        sys.exit("unexpected input file")
names = {}
for row in csv.DictReader(io.StringIO(pathlib.Path(table).read_text(encoding="utf-8-sig"))):
    n = int(float(row["nClicks"]))
    if n >= 3:
        names.setdefault(tuple(round(float(row[f"ICI{i}"] or 0) * 1000) for i in range(1, min(n, 29))), row["guy_coda_type"])
hits = [0, 0]


def listed(g, old):
    got = names.get(tuple(round(x * 1000) for x in g[:28]))
    hits[got is None] += 1
    return got or old


path = pathlib.Path(__file__).parents[1] / name
text = path.read_text(encoding="utf-8")
for before, after in (('    c = {"ep": r["REC"]', '    form = _listed(g, form)\n    c = {"ep": r["REC"]'), ('    c = (r["REC"], r["Whale"]', '    form = _listed(g, form)\n    c = (r["REC"], r["Whale"]'), ('    calls.append({"rec": line["REC"]', '    kind = _listed(g, kind)\n    calls.append({"rec": line["REC"]')):
    if text.count(before) == 1:
        text = text.replace(before, after)
        break
else:
    sys.exit("not one of the three check programs")
sys.argv = [str(path), talk]
exec(compile(text, str(path), "exec"), {"__name__": "__main__", "__file__": str(path), "_listed": listed})
print("found in the table", hits[0], "not found", hits[1])
