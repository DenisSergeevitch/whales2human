#!/usr/bin/env python3
"""A list of looks in which the eye strikes nothing out, for the count under the other reading of rule 1 (after the count, no vote).

    python3 no_look.py calls.csv OUT.csv        OUT.csv then stands in place of looks.csv in around.py
"""
import csv, sys

import sea
from score import key, load

with open(sys.argv[2], "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["call", "eye", "echo"]); W.writerows([key(r), "call", "not looked at"] for r in load(sys.argv[1]))
