#!/usr/bin/env python3
"""How long each recording is, from its head in the public bucket. A call at the very end of a recording could look finished only because the sound stops.

    python3 lengths.py recordings.csv lengths.csv
"""
import csv, sys
import listen

with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow("deployment file seconds".split())
    for r in csv.DictReader(open(sys.argv[1])): w.writerow([r["deployment"], r["start"], f"{listen.sea(r['deployment']).length(r['file']):.2f}"])
