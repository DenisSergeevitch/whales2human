"""Does the counting alone make whales of one recording click alike? See plan.md.   python3 likeness.py"""
import csv
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "lost-slow-coast")]
import numpy as np  # noqa: E402

import sea as S  # noqa: E402
import pace  # noqa: E402

SETS = "development", "test-ble", "test-other", "test-third"
PUBLISHED = 0.49, 0.24, 0.63, 0.59
LOWER = {"test-other": 0.13, "test-third": 0.25}
LOSS, SEEDS = 3.0, 4
KINDS = "plain", "uneven loss", "with a common pace, no vote"


def places():
    """recording -> the set it belongs to and its station-day"""
    out = {}
    for t in SETS:
        for r in csv.DictReader(open(S.ADEON / f"pace-{t}.csv")):
            out[r["recording"]] = t, r["station_day"]
    return out


def scores(whales, where, reps=0):
    """the published score of each set"""
    by = defaultdict(list)
    for w in whales:
        if w["file"]["name"] in where:
            by[where[w["file"]["name"]][0]].append(w)
    out = []
    for t in SETS:
        V = by[t]
        d = dict(recording=np.array([w["file"]["name"] for w in V]), station_day=np.array([where[w["file"]["name"]][1] for w in V]),
                 pace=np.exp([w["y"] for w in V]), bearing=np.array([w["bearing"] for w in V]),
                 start=np.array([w["a"] for w in V]), end=np.array([w["b"] for w in V]))
        d["season"] = np.array([a.split(".")[0] + b[:3] for a, b in zip(d["recording"], d["station_day"])])
        p = pace.pairs(d)
        z = pace.centred(d, p)
        out.append(pace.score_of(d["station_day"][p[:, 0]], z[p[:, 0]], z[p[:, 1]], reps or 1)[0])
    return out


def one(a):
    kind, o, seed, sign = a
    F, W = S.real()
    o = dict(o, sign=sign, shared=0.5 if kind == 2 else 0.0, slower=0.0, fade=6.0)
    if kind == 1:
        by = defaultdict(list)
        for w in W:
            by[w["file"]["unit"]].append(w["y"])
        low = {u: np.quantile(v, 0.05) for u, v in by.items()}
        stay = lambda w: min(1.0, np.exp(-LOSS * (w["y"] - low[w["file"]["unit"]])))
        o["extra"] = (1 + o["extra"]) / (1 - 0.5 * (1 - np.mean([stay(w) for w in W]))) - 1
    V = S.sea((seed, o))[1]
    if kind == 1:
        rng = np.random.default_rng([11, seed])
        lossy = dict(zip((f["name"] for f in F), rng.random(len(F)) < 0.5))
        V = [w for w, r in zip(V, rng.random(len(V))) if not lossy[w["file"]["name"]] or r < stay(w)]
    return scores(V, places())


def main():
    where = places()
    real = scores(S.real()[1], where)
    ok = all(abs(a - b) <= 0.01 for a, b in zip(real, PUBLISHED))
    print("real whales:", " ".join(f"{t} {v:+.2f}" for t, v in zip(SETS, real)), "- the check", "passes" if ok else "FAILS")
    if not ok:
        return
    R = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(S.HERE / "fit.csv"))]
    V = [{k: r[k] for k in ("lost", "stray", "blur", "near", "rough", "extra")} for r in R if r["distance"] <= 0.10]
    J = [(k, o, n, g) for k in range(len(KINDS)) for o in V for n in range(SEEDS) for g in (1, -1)]
    with Pool(S.JOBS) as P:
        A = np.array(P.map(one, J, chunksize=1)).reshape(len(KINDS), len(V), SEEDS * 2, len(SETS))
    mean = A.mean(2)
    top = mean + 1.96 * A.std(2, ddof=1) / np.sqrt(SEEDS * 2)
    for k, name in enumerate(KINDS):
        print(f"\n{name}")
        for i, o in enumerate(V):
            print(f"   {' '.join(f'{x} {y:g}' for x, y in o.items())}: " + " ".join(f"{t} {mean[k, i, j]:+.3f} (up to {top[k, i, j]:+.3f})" for j, t in enumerate(SETS)))
        for j, t in enumerate(SETS):
            print(f"   {t}: {mean[k, :, j].min():+.3f} to {mean[k, :, j].max():+.3f}, highest upper end {top[k, :, j].max():+.3f}")
    stands = True
    for t, low in LOWER.items():
        j = SETS.index(t)
        m, u = mean[:2, :, j], top[:2, :, j]
        explains = (m >= PUBLISHED[j] / 2).sum() > m.size / 2
        stands &= bool((u < low).all())
        print(f"{t}: published {PUBLISHED[j]:+.2f}, lower end {low}; upper end below it in {(u < low).sum()} of {u.size} seas{'; COUNTING CAN EXPLAIN IT' if explains else ''}")
    print("->", "STANDS" if stands else "not all below: see each test")


if __name__ == "__main__":
    main()
