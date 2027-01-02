"""Do the planned results of our recorder studies away from Blake Escarpment stay clear of 0 when few days carry the weight?

The rule is that of #2716 by @cheack, written anew. A made-up world keeps the real days and their weights and gives every day a value with truth 0.
Six kinds of worlds: heavy days as wild as light ones, half as in between, or more exact, each with a bell or a skewed shape. The arms of the drawn
interval are multiplied by the smallest number that holds the truth in 95% of the worst kind. The number depends on the weights only. It is the middle
one of nine sets of worlds. AT THE EDGE: some of the nine leave 0 out and some do not.

    python3 width.py            every planned score, its days, what they are worth, and the widened interval (needs numpy, five minutes)
    python3 width.py --fresh    how often both intervals hold the truth in worlds that did not set the number
    python3 width.py --flip     no interval at all: the sum of every day gets a random sign. How often is the score as far from 0?"""
import contextlib
import importlib.util
import io
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
WORLDS, DRAWS, SEEDS = 4000, 2000, 9


def module(path):
    path = HERE / path
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location(path.stem + "_" + path.parent.name.replace("-", "_"), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.path.pop(0)
    return m


def worlds(w, rng):
    """values of the days around a truth of 0, one row per world"""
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


def factor(w, seed=5):
    return max(np.quantile(reach(v, w), .95) for v in worlds(w, np.random.default_rng(seed)))


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a)


def flip(n, reps=400000):
    """two-sided p if every day is as likely to lie as far on the other side of 0, however unlike the days are"""
    g, s, c = np.random.default_rng(0), abs(n.sum()), 0
    for _ in range(reps // 20000):
        c += (abs(g.choice([-1., 1.], (20000, len(n))) @ n) >= s - 1e-12).sum()
    return c / reps


def results():
    """name, score, drawn interval, weight of each day, sum of each day. Score: all sums over all weights"""
    far = module("adeon/far_first.py")
    F, A = far.far, HERE / "adeon"
    spent = {r["station_day"] for r in far.csv.DictReader(open(A / "far-spent.csv"))}
    first = far.until(F.read(A / "far-first-test.csv.gz")[0], far.LAST_FIRST)
    second = far.until(F.read(A / "far-test.csv.gz")[0], far.LAST_TEST)
    unread = {k: v for k, v in second.items() if k[1] not in spent}
    for name, files in (("#1976 course, 2017-2018, the planned score", first), ("#1782 course, 2018-2019, the planned score", unread), ("both, every unread day", first | unread)):
        day, x = F.pairs(files)
        s, q, n, w = F.agree(day, *x[:, :3].T)
        yield name, s, *q, w, n
        if files is first:
            d, r = far.by_recording(files)
            s, q, each = far.equal_days(d, r, np.random.default_rng(0))
            yield "   every day alike, a planned variation", s, *q, np.ones(len(each)), np.array(list(each.values()) if isinstance(each, dict) else each, float)
    P = module("adeon/pace.py")
    for name, path in (("#1978 pace, Blake Escarpment", "ble"), ("#1978 pace, other sites", "other"), ("#1978 pace, third set", "third")):
        d = P.read([A / f"pace-test-{path}.csv"])
        p = P.pairs(d)
        z = P.centred(d, p)
        s, q, n, w = P.score_of(d["station_day"][p[:, 0]], z[p[:, 0]], z[p[:, 1]])
        yield name, s, *q, w, n
    E = module("depth-elsewhere/elsewhere.py")
    W = E.load(HERE / "depth-elsewhere/elsewhere.csv")
    d = W.plain()
    for name, v in (("#2559 depth, Savannah Deep and Wilmington", d), ("#2559 less strangers at the same place", W.strangers(d))):
        m = np.isfinite(v[W.i]) & np.isfinite(v[W.j])
        k = np.unique(W.day[W.i][m], return_inverse=True)[1]
        w = np.bincount(k, W.w[m] * (v[W.i][m] ** 2 + v[W.j][m] ** 2) / 2)
        yield name, *W.alike(v)[:3], w, np.bincount(k, W.w[m] * v[W.i][m] * v[W.j][m])
    sys.modules.pop("pace", None)                                               # two of the programs are called so
    G = module("gulf-pace/more.py")
    for name, g in (("#2560 pace, Gulf of Mexico, new hours", G.Gulf(str(HERE / "gulf-pace"), G.SITES)), ("#2560 pace, Gulf of Mexico, new days", G.new_days(str(HERE / "gulf-pace")))):
        c = np.bincount(np.r_[g.I, g.J], minlength=len(g.t))
        w = np.bincount(g.day[g.I], (g.z[g.I] ** 2 + g.z[g.J] ** 2) / 2 / np.sqrt(c[g.I] * c[g.J]))
        n = np.bincount(g.day[g.I], g.z[g.I] * g.z[g.J] / np.sqrt(c[g.I] * c[g.J]))
        yield name, *g.at_once()[:3], w[w > 0], n[w > 0]
    V, seen = module("moves-together/moves.py"), []
    rows = [{k: v if k in ("recording", "station_day") else float(v or "nan") for k, v in r.items()} for r in far.csv.DictReader(open(HERE / "moves-together/test-pairs.csv"))]
    V.boot, drawn = (lambda day, num, den: seen.append([np.bincount(np.unique(day, return_inverse=True)[1], q) for q in (den, num)]) or drawn(day, num, den)), V.boot
    yield "#2097 down or up together, Blake Escarpment", *V.score(rows, "vertical", "near")[:3], *seen[0]
    r = [r for r in far.csv.DictReader(open(A / "formation-days.csv")) if float(r["weight"]) > 0]
    w, v = (np.array([float(q[k] or 0) for q in r]) for k in ("weight", "score"))
    k = np.random.default_rng(0).integers(len(w), size=(10000, len(w)))
    yield "side by side, to compare with #2716", v @ w / w.sum(), *np.percentile((v * w)[k].sum(1) / w[k].sum(1), [2.5, 97.5]), w, v * w


def main():
    for name, s, lo, hi, w, n in results():
        w, n = np.asarray(w, float), np.asarray(n, float)
        w, n = w[w > 0], n[w > 0]
        if "--flip" in sys.argv:
            print(f"{name:44s} {s:+.2f}, again from the days {n.sum() / w.sum():+.2f}, {(n > 0).sum()} of {len(n)} days above 0, p {flip(n):.4f}", flush=True)
            continue
        F = [factor(w, seed) for seed in range(5, 5 + SEEDS)]
        f = np.median(F)
        ends = lambda f: (s - f * (s - lo), s + f * (hi - s))
        a, b = ends(f)
        if "--fresh" in sys.argv:
            r = [reach(v, w) for v in worlds(w, np.random.default_rng(77))]
            print(f"{name:44s} drawn {min((x <= 1).mean() for x in r):.1%} to {max((x <= 1).mean() for x in r):.1%}, widened {min((x <= f).mean() for x in r):.1%} to {max((x <= f).mean() for x in r):.1%}", flush=True)
            continue
        clear = [np.prod(ends(x)) > 0 for x in F]
        end = "" if lo * hi <= 0 else "stays clear of 0" if all(clear) else "AT THE EDGE" if any(clear) else "REACHES 0"
        print(f"{name:44s} {s:+.2f} ({lo:+.2f} to {hi:+.2f}), {len(w)} days worth {w.sum() ** 2 / (w ** 2).sum():.1f}, arms x{f:.2f} ({min(F):.2f} to {max(F):.2f}): {a:+.2f} to {b:+.2f}  {end}", flush=True)


if __name__ == "__main__":
    main()
