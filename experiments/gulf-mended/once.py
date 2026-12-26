#!/usr/bin/env python3
"""The listeners of after-a-call counted once more, each whale once.

    python3 once.py listeners.csv once.csv

A whale can give two lines, its echo and a copy of that echo off the ground, up to 13.3 ms later (#2959). So of every two lines of one moment that lie 14 ms apart or less the clearer one stays, at calls and at quiet moments alike. Pairs that pairs.csv shows to be one whale by its clicks lose the fainter line too, however far apart they lie. Then the count of listeners.py.
"""
import csv, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; OLD = HERE.parent / "after-a-call"; sys.path[:0] = [str(OLD), str(HERE.parent / "gulf-fast-start")]
COPY, SURE = 14., 2.                              # ms, the copy off the ground; standard errors from which two lines follow the same clicks


def main(source, target):
    import listeners as L
    R = list(csv.DictReader(open(source))); same = {}; D = {}
    for r in csv.DictReader(open(HERE / "pairs.csv")):
        if np.arctanh(float(r["likeness"])) * np.sqrt(float(r["clicks"]) - 3) >= SURE: same.setdefault(r["call"], []).append((float(r["low"]), float(r["high"])))
    for i, r in enumerate(R):
        if r["delay"]: D.setdefault((r["encounter"], r["what"], r["moment"]), []).append(i)
    gone = set()
    for (e, what, moment), Q in D.items():
        pairs = same.get(R[Q[0]]["call"], []) if what == "bout" else []; stay = []
        for i in sorted(Q, key=lambda i: -float(R[i]["strength"])):
            d = float(R[i]["delay"]); twin = any(abs(d - x) <= COPY or any(abs(min(d, x) - a) < .01 and abs(max(d, x) - b) < .01 for a, b in pairs) for x in stay)
            gone.add(i) if twin else stay.append(d)
    out = {r["call"] for r in csv.DictReader(open(OLD / "looks.csv")) if r["eye"] == "not"}; used = lambda i, what: R[i]["training"] == "0" and R[i]["what"] == what and R[i]["call"] not in out and not R[i]["own_ms"]
    print("Lines left out because they are a second line of one whale: " + ", ".join(f"{sum(used(i, w) for i in gone)} of {sum(used(i, w) and bool(R[i]['delay']) for i in range(len(R)))} {words}" for w, words in (("bout", "at calls"), ("quiet", "at quiet moments"))) + "\n")
    with open(target, "w", newline="") as f: o = csv.DictWriter(f, R[0], lineterminator="\n"); o.writeheader(); o.writerows(r for i, r in enumerate(R) if i not in gone)
    L.count(str(pathlib.Path(target).resolve()))


if __name__ == "__main__": main(*sys.argv[1:3])
