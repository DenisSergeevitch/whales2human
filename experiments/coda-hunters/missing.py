#!/usr/bin/env python3
"""How many clicks of the codas that T-1524 found in the sound are in the click table of #2986?

  missing.py RECORDER=FILE.parquet ... --list CSV [CSV ...]

RECORDER is the name in the lists of T-1524 (AMAR384), FILE the click table of the same deployment. A click is there if the
table has one within 4 ms, after the best common shift of the coda by up to 40 ms. The same is counted 7.3 s later as chance.
"""
import argparse, csv
import numpy as np


def share(t, moments):
    """Best number of clicks of the coda found in the table, over common shifts of -40 to 40 ms."""
    best = 0
    for shift in np.arange(-0.040, 0.0405, 0.001):
        j = np.clip(np.searchsorted(t, moments + shift), 1, len(t) - 1)
        best = max(best, int((np.minimum(np.abs(t[j] - moments - shift), np.abs(t[j - 1] - moments - shift)) <= 0.004).sum()))
    return best


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("table", nargs="+"); p.add_argument("--list", nargs="+", required=True); a = p.parse_args()
    import duckdb
    rows = [r for f in a.list for r in csv.DictReader(open(f))]
    for item in a.table:
        name, file = item.split("="); mine = [r for r in rows if r["file"].startswith(name + ".")]; found = []; chance = []; n = []
        for r in mine:
            t = duckdb.sql(f"select second::double s from '{file}' where recording = '{r['file'].split('.')[1]}' order by s").fetchnumpy()["s"]
            if len(t) < 2: continue
            x = float(r["start_s"]) + np.r_[0, np.cumsum([float(g) / 1000 for g in r["gaps_ms"].split()])]
            n.append(len(x)); found.append(share(t, x)); chance.append(share(t, x + 7.3))
        n, found, chance = map(np.array, (n, found, chance))
        print(f"{name}: {len(mine)} codas of T-1524, {len(n)} in recordings of the table; all clicks there in {(found == n).sum()}, by chance {(chance == n).sum()}; "
              f"at least four of five in {(found >= 0.8 * n).sum()}, by chance {(chance >= 0.8 * n).sum()}; clicks found {found.sum()} of {n.sum()}, by chance {chance.sum()}")


if __name__ == "__main__": main()
