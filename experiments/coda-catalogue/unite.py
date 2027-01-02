#!/usr/bin/env python3
"""python3 unite.py found codas.csv OUT.csv    the finder's calls and those of our two earlier lists together, each once: three or more clicks within 4 ms make two rows one call
   python3 unite.py paths                     looks in the four tables for one call heard over two paths (all its clicks but one, three at least, within 4 ms after one shift of under .6 s) and compares"""
import sys, csv, pathlib, collections
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; rows = lambda f: list(csv.DictReader(open(f)))
def times(start, gaps): return float(start) + np.r_[0, np.cumsum(gaps)]
def found(new, out):
    B = collections.defaultdict(list); O = []
    for q in rows(new): g = [float(x) / 1e3 for x in q["gaps_ms"].split()]; r = dict(recorder=q["deployment"], recording=q["recording"], T=times(q["start_s"], g), by="new finder"); O.append(r); B[q["deployment"], q["recording"]].append(r)
    for f in ("gulf-fast-start/calls.csv", "deep-callers/whole.csv"):
        for q in rows(HERE.parent / f):
            T = times(q["start"], [float(x) / 1e3 for x in q["gaps"].split()]); best, b = 0, None
            for r in B[q["deployment"], q["file"]]:
                if abs(r["T"][0] - T[0]) < 4 and (m := (np.abs(r["T"][:, None] - T[None]).min(0) < .004).sum()) > best: best, b = m, r
            if best >= 3: b["by"] = "both"
            else: O.append(dict(recorder=q["deployment"], recording=q["file"], T=T, by="earlier list"))
    with open(out, "w", newline="") as h: c = csv.writer(h, lineterminator="\n"); c.writerow(["recorder", "recording", "start_s", "gaps_ms", "found_by"]); c.writerows([r["recorder"], r["recording"], f"{r['T'][0]:.4f}", " ".join(f"{x * 1e3:.1f}" for x in np.diff(r["T"])), r["by"]] for r in O)
    print(len(O), "calls", dict(collections.Counter(r["by"] for r in O)))
def paths():
    B = collections.defaultdict(list); same = n = 0; W = ("clear", "likely", "doubtful")
    sys.path.insert(0, str(HERE)); from grade import grade
    for f in ("codas-gulf", "codas-pacific", "left-out-gulf", "left-out-pacific"):
        for q in rows(HERE / (f + ".csv")):
            q["first"] = grade(int(q["copy"]), int(q["goes_on"]), int(q["louder"]), q["found_by"])
            if q["first"] in W: q["T"] = times(q["start_s"], [float(q[f"ICI{i}"]) for i in range(1, int(q["nClicks"]))]); B[q["recorder"], q["recording"]].append(q)
    for L in B.values():
        keep = []
        for q in sorted(L, key=lambda q: (W.index(q["first"]), ("both", "new finder", "earlier list").index(q["found_by"]), -float(q["level_db"]))):
            T = q["T"]; two = False
            for S in keep:
                if S[0] > T[-1] + 1 or T[0] > S[-1] + 1: continue
                need = max(3, min(len(S), len(T)) - 1)
                if any(abs(d) < .6 and (np.abs(S[:, None] - T[None] - d).min(0) < .004).sum() >= need for d in (S[:, None] - T[None]).ravel()): two = True; break
            if not two: keep.append(T)
            n += 1; same += two == (q["grade"] == "second path")
    print(n, "calls asked, the same answer as in the tables for", same)
if __name__ == "__main__": paths() if sys.argv[1] == "paths" else found(sys.argv[2], sys.argv[3])
