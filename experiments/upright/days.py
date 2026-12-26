"""The four planned scores day by day, and intervals widened for few days.

    python3 days.py table PLAIN CHECKED WORK OUT.csv     from the tracks; WORK holds whales.csv and elsewhere.csv of run.sh
    python3 days.py score days.csv                       score, drawn interval, and the interval widened by the rule of #2716 (numpy, three minutes)

A score is the sum of all sums over the sum of all weights. The widening follows ../interval-width/width.py of #2969: made-up worlds with the real days and weights and
truth 0, of six kinds. The arms are multiplied by the number that holds the truth in 95% of the worst kind, the middle one of nine sets of worlds."""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
WORLDS, DRAWS, SEEDS = 4000, 2000, 9


def sums(day, num, den):
    u, k = np.unique(day, return_inverse=True)
    return list(zip(u, np.bincount(k, den), np.bincount(k, num)))


def later(L, d, keep):
    """as Later.likeness of ../depth-ahead/ahead.py, every later whale of equal weight"""
    m = (np.ones(len(L.i), bool) if keep is None else keep) & np.isfinite(d[L.i]) & np.isfinite(d[L.j])
    i, j = L.i[m], L.j[m]
    w = 1 / np.bincount(j, minlength=len(d))[j]
    return sums(L.names[L.day[m]], w * d[i] * d[j], w * (d[i] ** 2 + d[j] ** 2) / 2)


def table(plain, checked, work, out):
    for d in ("adeon", "moves-together", "depth-elsewhere", "depth-ahead"):
        sys.path.insert(0, str(HERE.parent / d))
    import vertical

    P, rows = Path(plain), []
    path = lambda *n: [str(P / f"{q}.pkl") for q in n]
    files = vertical.load(path("ble705", "sav679", "wil532"))
    day, z = vertical.together(files, vertical.standard(files))
    rows += [("1", *r) for r in sums(np.array(day), z[:, 0], np.ones(len(z)))]
    import moves                                         # only now: it asks for 15 degrees between two whales, and sets that in heading.py for all

    seen, drawn = [], moves.boot
    moves.boot = lambda day, num, den: seen.append((np.array(day), num, den)) or drawn(day, num, den)
    moves.score(moves.pairs(moves.load(path("ble705", "sav679", "wil532", "ble501", "ble508", "sav505", "sav510", "wil379", "wil511"))), "vertical", "near")
    rows += [("2", *r) for r in sums(*seen[0])]
    import ahead
    import elsewhere

    ahead.HERE = Path(work)
    L = ahead.Later("test")
    d = L.W.plain()
    for name, v, keep in (("3a", d, None), ("3b", d, ~L.heavy), ("3c", L.less_the_usual(d), None)):
        rows += [(name, *r) for r in later(L, v, keep)]
    W = elsewhere.load(Path(work) / "elsewhere.csv")
    d = W.plain()
    for name, v in (("4a", d), ("4b", W.strangers(d))):
        m = np.isfinite(v[W.i]) & np.isfinite(v[W.j])
        i, j, w = W.i[m], W.j[m], W.w[m]
        rows += [(name, *r) for r in sums(W.day[i], w * v[i] * v[j], w * (v[i] ** 2 + v[j] ** 2) / 2)]
    with open(out, "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow(["test", "day", "weight", "sum"])
        o.writerows([a, b, f"{c:.6g}", f"{e:.6g}"] for a, b, c, e in rows)


def worlds(w, rng):
    """values of the days around a truth of 0, one row per world: heavy days as wild as light ones, half in between, or more exact, each bell-shaped or skewed"""
    light = np.minimum(w.mean() / w, 100)
    for skewed in (False, True):
        for own in (1, .5, 0):
            e = rng.normal(size=(WORLDS, len(w)))
            if skewed:
                e = (e * (.4 * e + np.sqrt(.84) * rng.normal(size=e.shape)) - .4) / np.sqrt(1.16)
            yield e * np.sqrt(own + (1 - own) * light / light.mean())


def reach(v, w):
    """1 if the truth lies at the end of the drawn interval, 2 if twice as far from the mean"""
    k = np.random.default_rng(6).multinomial(len(w), np.full(len(w), 1 / len(w)), size=DRAWS) * w
    m, (lo, hi) = v @ w / w.sum(), np.percentile(v @ (k / k.sum(1, keepdims=True)).T, [2.5, 97.5], axis=1)
    return np.where(m > 0, m / np.maximum(m - lo, 1e-12), m / np.minimum(m - hi, -1e-12))


def score(path):
    rows = list(csv.DictReader(open(path)))
    for t in dict.fromkeys(r["test"] for r in rows):
        w, n = np.array([(float(r["weight"]), float(r["sum"])) for r in rows if r["test"] == t]).T
        k = np.random.default_rng(0).integers(len(w), size=(10000, len(w)))
        s, (lo, hi) = n.sum() / w.sum(), np.percentile(n[k].sum(1) / w[k].sum(1), [2.5, 97.5])
        f = sorted(max(np.quantile(reach(v, w), .95) for v in worlds(w, np.random.default_rng(seed))) for seed in range(5, 5 + SEEDS))
        ends = [(s - x * (s - lo), s + x * (hi - s)) for x in f]
        a, b = ends[SEEDS // 2]
        clear = [e[0] > 0 for e in ends]
        print(f"{t:2s} {s:+.2f} ({lo:+.2f} to {hi:+.2f}), {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}, widened {a:+.2f} to {b:+.2f}: {'clear of 0' if all(clear) else 'AT THE EDGE' if any(clear) else 'REACHES 0'}", flush=True)


if __name__ == "__main__":
    {"table": table, "score": score}[sys.argv[1]](*sys.argv[2:])
