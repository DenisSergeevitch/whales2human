"""Is every number of as_now.csv on its page, and does the column lower_error follow from the numbers? Run from the root of the repository."""
import csv
import re
from collections import Counter

rows = list(csv.DictReader(open("experiments/own-move-summary/as_now.csv")))
for x in rows:
    page = [float(n) for n in re.findall(r"(?<![\d.])(\d*\.\d+)", open(x["page"]).read())]
    pair = [[n for n in x[c].split(" / ")] for c in ("goes_on_as_now", "fitted_forecast")]
    for n in sum(pair, []):
        if not any(abs(p - float(n)) <= .5000001 * 10 ** -len(n.split(".")[1]) for p in page):
            print("not on the page:", x["page"], n)
    wins = {float(a) < float(b) for a, b in zip(*pair)}
    if x["lower_error"] not in ("no fair match", "mixed" if len(wins) > 1 else "as now" if True in wins else "fitted"):
        print("does not follow:", x["page"], x["lower_error"])
print(len(rows), "pages:", ", ".join(f"{k} {n}" for k, n in Counter(x["lower_error"] for x in rows).most_common()))
