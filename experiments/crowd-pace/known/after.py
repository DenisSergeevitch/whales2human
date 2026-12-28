"""After the score of part 1: the slope that the method makes alone, for all tracks and for whales with nobody else at the same time, and a second way to the numbers of score.py.

    python3 after.py coast.csv.gz gulf.csv.gz"""
import csv
import gzip
import sys
import warnings
from collections import defaultdict

import numpy as np


def slope(rows, reps=1000):
    """percent for each doubling, by least squares with one constant for each recorder, days drawn. Shares no code with score.py"""
    u = sorted({r[0] for r in rows})
    X = np.array([[np.log2(1 + r[2])] + [float(r[0] == v) for v in u] for r in rows])
    y = np.array([r[3] for r in rows])
    days = defaultdict(list)
    for i, r in enumerate(rows):
        days[r[0], r[1]].append(i)
    D = [(X[i].T @ X[i], X[i].T @ y[i]) for i in days.values()]
    A, B = np.array([d[0] for d in D]), np.array([d[1] for d in D])
    solve = lambda w: 100 * (np.exp(np.linalg.pinv(np.tensordot(w, A, 1)) @ (w @ B))[0] - 1)
    rng = np.random.default_rng(1)
    b = [solve(rng.multinomial(len(D), np.ones(len(D)) / len(D)).astype(float)) for _ in range(reps)]
    return f"{solve(np.ones(len(D))):+.2f}% ({np.percentile(b, 2.5):+.1f} to {np.percentile(b, 97.5):+.1f}), {len(rows)} on {len(D)} days"


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    day = {(r["recorder"], r["recording"]): r["day"] for r in csv.DictReader(gzip.open("../atlantic.csv.gz", "rt"))}
    for name, path in (("Off Virginia to Florida", sys.argv[1]), ("Gulf of Mexico, new hours", sys.argv[2])):
        R = list(csv.DictReader(gzip.open(path, "rt")))
        coast = "recorder" in R[0]
        where = lambda r: (r["recorder"], day[r["recorder"], r["recording"]]) if coast else (r["site"], r["day"])
        print(name)
        for place in ("anywhere", "beside", "on top"):
            P = [r for r in R if r["place"] == place and r["heard"]]
            ok = lambda r: r["even"] == "1" and r["unevenness"] and float(r["unevenness"]) < 0.10
            y = lambda r: np.log(float(r["heard"]))
            print(f"   {place:9s} only even tracks, second way {slope([(*where(r), int(r['others_even']), y(r)) for r in P if ok(r)])}")
            print(f"             all tracks                   {slope([(*where(r), int(r['others']), y(r)) for r in P])}")
            print(f"             planted interval of those heard {slope([(*where(r), int(r['others_even']), np.log(float(r['planted']))) for r in P if ok(r)])}")
            if not coast:
                print(f"             nobody else at the same time {slope([(*where(r), int(r['others_even']), y(r)) for r in P if ok(r) and r['at_once'] == '0'])}")
