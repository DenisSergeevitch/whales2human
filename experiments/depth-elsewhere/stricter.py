"""Does the shared depth rest on whales that a stricter finder does not follow? Asked by @GusevV1987 in #2967, after every score.

    python3 stricter.py

stricter.csv: the recordings of elsewhere.csv in which the table of #2986 by @lemonleks (whales/*.csv.gz at 7fe4e334f7c) has a row."""
import csv
from pathlib import Path

import numpy as np

import elsewhere as E

HERE = Path(__file__).resolve().parent
has = {r["deployment"] + r["file"] for r in csv.DictReader(open(HERE / "stricter.csv"))}
W = E.load(HERE / "elsewhere.csv")
d = W.plain()
s = W.strangers(d)
row = np.array([f in has for f in W.file])
print(f"{row.sum()} of {len(row)} whales in recordings with a row")
for name, k in (("a row in #2986", row), ("no row", ~row), ("all", row | True)):
    print(f"{name:15s} plain {E.text(W.alike(d, k))} | less strangers {E.text(W.alike(s, k))}")
for site in ("sav", "wil"):
    m = W.station == site
    print(f"{site}: a row {E.text(W.alike(d, row & m))} | no row {E.text(W.alike(d, ~row & m))}")
