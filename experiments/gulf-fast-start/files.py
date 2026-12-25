#!/usr/bin/env python3
"""Pins the recordings without copying them: for every deployment one SHA-256 over the lines "path bytes MD5" of its files, as NOAA's bucket lists them, in order of time.

    python3 files.py > files.csv
"""
import csv, hashlib, pathlib, sys
import whale as w

W = csv.writer(sys.stdout, lineterminator="\n"); W.writerow(["deployment", "files", "bytes", "first", "last", "sha256_of_the_list"])
for d in ["dep01_s6"] + [r["deployment"] for r in csv.DictReader(open(pathlib.Path(__file__).with_name("deployments.csv")))]:
    F = w.recordings(d); W.writerow([d, len(F), sum(n for _, n, _ in F), w.stamp(F[0][0]), w.stamp(F[-1][0]), hashlib.sha256("".join(f"{a} {n} {m}\n" for a, n, m in F).encode()).hexdigest()])
