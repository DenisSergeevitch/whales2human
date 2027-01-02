#!/usr/bin/env python3
"""python3 count.py     every number of the page that comes from the tables"""
import csv, collections, pathlib
HERE = pathlib.Path(__file__).resolve().parent; rows = lambda f: list(csv.DictReader(open(HERE / f))); C = collections.Counter
K = rows("codas-gulf.csv") + rows("codas-pacific.csv"); X = rows("left-out-gulf.csv") + rows("left-out-pacific.csv"); A = {q["coda"]: q for q in K + X}; sea = lambda q: "Gulf" if q["place"][0] == "G" else "Pacific"; R = rows("recordings.csv")
print("recordings read", len(R), "hours %.0f" % (sum(float(r["seconds"]) for r in R) / 3600), dict(C("Gulf" if r["deployment"][:3] == "dep" else "Pacific" for r in R))); print("rows", len(A), "in the catalogue", len(K), dict(C(q["grade"] for q in K)), "left out", dict(C(q["grade"] for q in X)))
date = lambda q: q["utc"][:10].replace("-", "") or q["recording"][:8]
for g in ("clear", "likely"):
    for s in ("Gulf", "Pacific", "both seas"):
        L = [q for q in K if q["grade"] == g and s in (sea(q), "both seas")]; b = C(q["recording"] for q in L).most_common(1)[0]
        print(f"{g}, {s}: {len(L)}, of them on our earlier lists {sum(q['found_by'] != 'new finder' for q in L)}, recordings {len({(q['recorder'], q['recording']) for q in L})}, recorders {len({q['recorder'] for q in L})}, dates {len({date(q) for q in L})}, most in one recording {b[1]} ({b[0]}), with 3, 4 or 10 clicks {sum(q['nClicks'] in ('3', '4', '10') for q in L)}, clicks {dict(sorted(C(int(q['nClicks']) for q in L).items()))}")
for p in sorted({q["place"] for q in K}): print(p, dict(C(q["grade"] for q in K if q["place"] == p)), "dates", len({date(q) for q in K if q["place"] == p}), min(date(q) for q in K if q["place"] == p), "to", max(date(q) for q in K if q["place"] == p))
E = [q for q in A.values() if q["found_by"] != "new finder"]; print("what the grades say of the earlier lists:", len(E), dict(C(q["grade"] for q in E)))
L = rows("looks.csv"); print("\nlooks without knowing the source")
for k in "123":
    for n in ("made-up", "clear", "likely", "doubtful", "echo copy", "second path", "piece of a row"):
        c = C(q["word"] for q in L if q["look"] == k and (q["coda"] if q["coda"] == "made-up" else A[q["coda"]]["grade"]) == n)
        if c: print(f"look {k}, {n}: {sum(c.values())}, call {c['call']}, undecided {c['undecided']}, not a call {c['not a call']}")
print("cards", dict(C(q["look"] for q in L)), "made-up taken for a call", sum(q["coda"] == "made-up" and q["word"] == "call" for q in L), "of", sum(q["coda"] == "made-up" for q in L))
