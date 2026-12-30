"""The check by place and year once more, for every pair of gaps, with ranks from SciPy. python3 places.py FOLDER_OF_TABLES cells.csv     (some minutes, NumPy and SciPy)
Takes only the rows from tables.py. Each place of a date is ranked by itself, 6 codas or more, then averaged over its dates of one year. p: all changes of sign, up to 22 blocks.
Ends with an error if a number of blocks differs, or p by more than a tenth"""
import collections, csv, sys
import numpy as np
from scipy.stats import spearmanr
import tables as T


def signflip(v):
    v = np.array(v); s = np.zeros(1)
    for x in v: s = np.concatenate([s + x, s - x])
    return float((np.abs(s) >= abs(v.sum()) - 1e-12).mean())


def blocks(codas, table, i, j):
    """Mean rank correlation of gaps i and j for each place and year"""
    by = collections.defaultdict(list); out = collections.defaultdict(list)
    for c in codas: by[c.date, c.more["loc"] if table == "S02" else c.place if table == "S782M" else ""].append(c.gaps)
    for (date, place), g in by.items():
        if len(g) < 6: continue
        g = np.round(np.array(g), 12); r = spearmanr(g[:, i], g[:, j])[0]                          # rounded: no rounding dust in equal gaps
        if not np.isnan(r): out[place, date[:4]].append(r)
    return [np.mean(v) for v in out.values()]


if __name__ == "__main__":
    rows = {}; gap = lambda x: x.startswith("gap ") and "/" not in x; n = same = 0; worst = 1.0
    for r in csv.DictReader(open(sys.argv[2])):
        if r["family"] == "no" or r["codas"] == "4+ clicks" or not (gap(r["measure_a"]) and gap(r["measure_b"])): continue
        t = r["table"]
        if t not in rows: q = T.load(t, sys.argv[1]); late = {c.date for c in q if c.more.get("coarse")}; rows[t] = [c for c in q if c.date not in late]
        one = r["codas"] if r["codas"] in ("1+1+3", "5R1") else ""; clicks = 5 if one else int(r["codas"].split()[0]); i, j = (int(r[k].split()[1]) - 1 for k in ("measure_a", "measure_b"))
        e = blocks([c for c in rows[t] if len(c.gaps) == clicks - 1 and (not one or c.type == one)], t, i, j); n += 1; same += len(e) == int(r["blocks"])
        if len(e) != int(r["blocks"]): print("other number of blocks:", t, r["codas"], r["measure_a"], r["measure_b"], r["blocks"], len(e))
        if 1 < len(e) <= 22: p = signflip(e); worst = max(worst, p / float(r["blocks_p"]), float(r["blocks_p"]) / p)
        if (t, clicks, i, j) == ("S782M", 4, 0, 1): print(f"S782M, 4 clicks, gap 1 with gap 2: {len(e)} blocks, p = {signflip(e):.3g}, in the table {r['blocks']} and {r['blocks_p']}")
    print(f"{n} pairs of gaps, the same number of blocks in {same}. Up to 22 blocks, where p is exact, the two p differ by a factor of {worst:.2f} at most")
    if same < n or worst > 1.1: sys.exit(1)
