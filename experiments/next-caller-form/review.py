"""Checks A, B and C of "After the review" in plan.md.

  python3 -I review.py DATA            A, B and C on the real table, about a minute
  python3 -I review.py DATA TURNED     C against the 100 turned tables, 20 orders of the folds each, about 20 minutes"""
import csv, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.stats import t as student
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2] / "tools")]
import score as S

NAME = "timing without R"


def departures(rows):
    """Every feature less its mean over the codas of the same caller in the same recording. 0 where it cannot be formed."""
    X = S.table(rows, NAME)
    for i in S.own_parts(rows).values():
        seen = ~np.isnan(X[i])
        X[i] -= np.where(seen.any(0), np.where(seen, X[i], 0).sum(0) / np.maximum(seen.sum(0), 1), 0)
    return np.where(np.isnan(X), 0, X)


LINES = {"as published": lambda rows: S.table(rows, NAME), "departures": departures}


def one(rows, line, by="rec", order=None):
    y = np.array([r["whale"] != r["next"]["whale"] for r in rows], int)
    s, fold = S.forecast(LINES[line](rows), y, np.array([order[r[by]] if order else r[by] for r in rows]))
    return S.within_auc(rows, y, s), S.mean_auc(y, s, fold)


def refit(rows, line, by="rec"):
    """Range from 13 fits, each without one day."""
    full, days = one(rows, line, by)[0]["mean"], sorted({r["day"] for r in rows})
    drop = np.array([one([r for r in rows if r["day"] != d], line, by)[0]["mean"] for d in days])
    half = student.ppf(.975, len(days) - 1) * np.sqrt((len(days) - 1) / len(days) * ((drop - drop.mean()) ** 2).sum())
    return full - half, full + half, drop.min(), drop.max()


def real(data):
    every = [r for r in S.load(data) if r["next"]]
    same = lambda R: [r for r in R if r["bout"] == r["next"]["bout"]]
    for name, rows, by in (("all codas, as planned", every, "rec"), ("A. without borders", same(every), "rec"), ("strict", S.clean(every), "day"), ("A. strict, without borders", same(S.clean(every)), "day")):
        print(f"{name}: {len(rows)} codas, {len(S.own_parts(rows))} callers in a recording, another caller next in {np.mean([r['whale'] != r['next']['whale'] for r in rows]):.4f}")
        for line in LINES:
            r, a = one(rows, line, by); low, high, d0, d1 = refit(rows, line, by)
            print(f"  {line:12} AUC {a:.4f} · inside {r['mean']:.4f} · fixed scores {r['low']:.4f} to {r['high']:.4f} · B. new fits {low:.4f} to {high:.4f}, without one day {d0:.4f} to {d1:.4f}", flush=True)


def orders(old):
    names, rng = sorted({r["rec"] for r in old}), np.random.default_rng(20270102)          # the 20 orders of folds.py
    return [dict(zip(names, rng.permutation(len(names)))) for _ in range(20)]


def inside(a):
    data, path = a
    old = S.load(data); O = orders(old)
    if path:
        at = {S.key(q): float(q["TsTo"]) for q in csv.DictReader(open(path))}
        old = [dict(q, t=at[q["key"]]) for q in old]
    old.sort(key=lambda r: (r["rec"], r["t"], r["line"]))
    for p, q in zip(old, old[1:] + [None]): p["next"] = q if q and p["rec"] == q["rec"] else None
    rows, out = [r for r in old if r["next"]], []
    for o in O:
        r, a = one(rows, "departures", order=o); out.append([r["mean"], a, r["low"]])
    return np.array(out)


def turned(data, folder):
    tables = sorted(Path(folder).glob("turned*/sperm-whale-dialogues.csv"))
    with ProcessPoolExecutor(2) as pool:
        first, *rest = list(pool.map(inside, [(data, None)] + [(data, f) for f in tables]))
    a, moved = first[:, 0], np.array([m[:, 0] for m in rest])
    print(f"C. departures, 20 orders: inside {a.mean():.4f} ({a.min():.4f} to {a.max():.4f}) · range of rule 8 above .5 in {(first[:, 2] > .5).sum()} of 20")
    print(f"{len(moved)} turned tables: mean {moved.mean():.4f} · as much as the real one, order by order: {(moved >= a).sum(0).tolist()}")
    print(f"on the mean of the 20 orders: {(moved.mean(1) >= a.mean()).sum()} of {len(moved)}, highest {moved.mean(1).max():.4f}")


if __name__ == "__main__":
    real(sys.argv[1]) if len(sys.argv) < 3 else turned(*sys.argv[1:3])
