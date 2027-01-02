#!/usr/bin/env python3
"""Which stretches of four minutes of the Gulf does the count need? Those with a row that ends slowly or about which W01 says nothing, and the ones before and after where such a row lies near the border.

    python3 wanted.py CALLS.csv > stretches.csv

CALLS.csv is the table of T-3250. Only the file, the start and the word of W01 are read from it."""
import csv, sys

STEP, BEFORE, AFTER = 240., 24., 36.                                 # s: a stretch; so near its beginning or its end a row also needs the stretch before or after

if __name__ == "__main__":
    S = set()
    for r in csv.DictReader(open(sys.argv[1])):
        if r["sea"] == "gulf" and r["place"] in ("right", "no forecast"):
            s = float(r["start"]); k = int(s // STEP); S.add((r["deployment"], r["file"], k))
            if s % STEP < BEFORE and k: S.add((r["deployment"], r["file"], k - 1))
            if s % STEP > STEP - AFTER: S.add((r["deployment"], r["file"], k + 1))
    w = csv.writer(sys.stdout, lineterminator="\n"); w.writerow(["deployment", "file", "stretch"]); w.writerows(sorted(S))
