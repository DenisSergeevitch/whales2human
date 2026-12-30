#!/usr/bin/env python3
"""The recordings of the test: python3 choose_test.py T3412_SCREENS OUT       T3412_SCREENS: a text file with the names of all recordings that T-3412 had opened

whales: every recording of single_rhythm.csv with a whale's rhythm, but for those that T-3412 had opened or that lie within a day of one of our rehearsal at the same recorder.
quiet: 40 drawn by lot among the recordings of single_looked.csv without one click in the four pieces, from the same recorders, not within a day of a recording with clicks. There the tools should find next to nothing.
"""
import csv, datetime as dt, gzip, pathlib, random, re, sys

QUIET, DAY = 40, 86400


def when(f): m = re.search(r"_(\d{6})_(\d{6})", f.split("/")[-1]); return dt.datetime.strptime(m[1] + m[2], "%y%m%d%H%M%S").timestamp()
def rows(f): return list(csv.DictReader(open(f) if pathlib.Path(f).exists() else gzip.open(f + ".gz", "rt")))       # the two long tables are packed since the page was written (files over 1 MiB are not taken here)
def near(site, f, R): return any(s == site and abs(when(g) - when(f)) < DAY for s, g in R)


opened = set(pathlib.Path(sys.argv[1]).read_text().split()); A = {r["file"]: r for r in rows("single.csv")}; D = {r["deployment"]: r for r in rows("recorders.csv")}
known = [(r["deployment"].replace("_", "-"), r["file"]) for r in rows("rehearsal.csv")]; opened |= {r["file"] for r in rows("known.csv")} | {f for _, f in known}
W = [(r["site"], r["file"]) for r in rows("single_rhythm.csv") if r["kind"] == "whale"]; W = [r for r in W if r[1] not in opened and not near(*r, known)]
clicks = [(r["site"], r["file"]) for r in rows("single_looked.csv") if any(int(v) for v in r["clicks"].split())]; loud = {}
for s, f in clicks: loud.setdefault(s, []).append(when(f))
Q = sorted((r["site"], r["file"]) for r in rows("single_looked.csv") if r["site"] in {s for s, _ in W} and not any(int(v) for v in r["clicks"].split()) and r["file"] not in opened and not any(abs(when(r["file"]) - x) < DAY for x in loud.get(r["site"], ()))); Q = random.Random(20261229).sample(Q, QUIET)
with open(sys.argv[2], "w", newline="") as o:
    w = csv.writer(o, lineterminator="\n"); w.writerow(["place", "deployment", "kind", "file", "bytes", "md5"])
    for kind, R in (("whales", W), ("quiet", Q)): w.writerows([D[s.replace("-", "_")]["place"], s.replace("-", "_"), kind, f, A[f]["bytes"], A[f]["md5"]] for s, f in sorted(R))
