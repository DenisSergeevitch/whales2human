#!/usr/bin/env python3
"""python3 count.py     every number of the page that comes from the tables of this folder"""
import csv, collections, pathlib
HERE = pathlib.Path(__file__).resolve().parent; rows = lambda f: list(csv.DictReader(open(HERE / f))); C = collections.Counter
T = {n: rows(n + ".csv") for n in ("codas", "unsure", "left-out", "also-in-the-project")}; R = rows("recordings.csv")
for p in sorted({r["place"] for r in R}):
    X = [r for r in R if r["place"] == p]; k = {n: [q for q in L if q["place"] == p] for n, L in T.items()}; b = C(q["recording"] for q in k["codas"]).most_common(1)
    print(f"{p}: {len(X)} recordings on {len({r['date'] for r in X})} dates, {min(r['date'] for r in X)} to {max(r['date'] for r in X)}, {sum(int(r['seconds_read']) for r in X) / 3600:.1f} hours; codas {len(k['codas'])} in {len({q['recording'] for q in k['codas']})} recordings on {len({q['date'] for q in k['codas']})} dates, most in one {b[0][1] if b else 0}; unsure {len(k['unsure'])}; also in the project {len(k['also-in-the-project'])}; left out {len(k['left-out'])}")
print("all:", len(R), "recordings,", f"{sum(int(r['seconds_read']) for r in R) / 3600:.0f} hours,", {n: len(L) for n, L in T.items()}, "rows", sum(map(len, T.values())))
print("codas by clicks", dict(sorted(C(int(q["nClicks"]) for q in T["codas"]).items())), "dates", len({q["date"] for q in T["codas"]}), "recordings", len({q["recording"] for q in T["codas"]}))
print("unsure, why", dict(C(q["why"] for q in T["unsure"]))); print("left out, why", dict(C(q["why"] for q in T["left-out"])))
print("also in the project", dict(C(q["project_list"] for q in T["also-in-the-project"])))
G = rows("surer-gulf.csv"); S = {q["coda"] for q in G}; print("surer Gulf codas", len(G), dict(C(q["grade_before"] for q in G)), "recordings", len({(q["recorder"], q["recording"]) for q in G}), "recorders", len({q["recorder"] for q in G}))
L = rows("looks.csv"); print("\nlooks without knowing the source")
for k, what in (("1", "nine places"), ("2", "Blake Escarpment")):
    for made in (0, 1): c = C(q["word"] for q in L if q["look"] == k and (q["coda"] == "made-up") == bool(made)); print(f"{what}, {'made-up' if made else 'found'}: {sum(c.values())}, call {c['call']}, undecided {c['undecided']}, not a call {c['not a call']}")
for s in (1, 0): c = C(q["word"] for q in L if q["look"] == "3" and (q["coda"] in S) == bool(s)); print(f"unsure Gulf codas {'with' if s else 'without'} a known rhythm: {sum(c.values())}, call {c['call']}, undecided {c['undecided']}, not a call {c['not a call']}")
