"""Usage: python3 -I experiments/aeon_coupling_score.py --gate NEVER.npz ... [--limit P] [--each CSV]
       python3 -I experiments/aeon_coupling_score.py --power PUSH.npz ... --files FILES.csv [--limit P] [--sets N] [--each CSV]
       python3 -I experiments/aeon_coupling_score.py --score REAL.npz PLANTED.npz ... [--limit P]
       python3 -I experiments/aeon_coupling_score.py --test

From the sums of aeon_coupling_lag.py to p. Implements aeon-coupling-plan.md. A data set is a list of files, or of two files laid
over each other. Its score is the sum over them at slide 0. A comparison set takes one of the 25 slides of every file at random.
"""

import argparse
import contextlib
import csv
import io
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np

LIMIT, CUTS = 0.05, (0.05, 0.04, 0.03, 0.02, 0.01)
DRAWS, FEW, SEED = 9999, 999, 20261224  # comparison sets for the score, and for each simulated data set
ABLE = ("push:0.3:3", "push:1:10")  # km from the recorder: where a push of 2.2 ms is seen in 0.80, also without any one encounter
JOIN = 2  # days that still join an encounter
SCORE, BEAT, INFO, MANY = range(4)


def encounters(names):
    """Number of the encounter of each date: dates up to JOIN days apart belong together."""
    days = [date.fromisoformat(n).toordinal() for n in names]
    order = np.argsort(days)
    out = np.empty(len(days), int)
    out[order] = np.cumsum(np.append(0, np.diff(np.array(days)[order]) > JOIN))
    return out


def judge(x, met, draws, rng):
    """x: files by slides, slide 0 the alignment in question; met: encounter of each. p, and p without each encounter."""
    some = np.abs(x).sum(1) > 0
    x, met = x[some], np.unique(met[some], return_inverse=True)[1]
    if not len(x):
        return 1.0, np.ones(1)
    base = np.zeros((met.max() + 1, draws))
    for e in range(len(base)):
        y = x[met == e]
        for i in range(0, len(y), 200):
            z = y[i : i + 200]
            base[e] += z[np.arange(len(z)), rng.integers(0, x.shape[1], (draws, len(z)))].sum(1)
    real = np.bincount(met, x[:, 0])
    p = lambda a, b: (1 + (b >= a - 1e-9).sum(-1)) / (1 + draws)  # noqa: E731
    if len(base) == 1:
        return float(p(real.sum(), base[0])), np.ones(1)
    return float(p(real.sum(), base.sum(0))), p((real.sum() - real)[:, None], base.sum(0) - base)


def share(ps, limit):
    a = np.array([p <= limit for p, _ in ps])
    b = np.array([p <= limit and left.max() <= limit for p, left in ps])
    return a.mean(), b.mean()


def table(ps):
    return "; ".join(f"{c:.2f}: {a:.3f} / {b:.3f}" for c in CUTS for a, b in [share(ps, c)])


def gate(paths, limit):
    """Share of never-met data sets with p <= limit. The interval redraws the dates of the files."""
    z = [np.load(p) for p in paths]
    rng = np.random.default_rng(SEED)
    met, side, day = z[0]["met"], z[0]["side"], np.unique(z[0]["date"], return_inverse=True)[1]
    worlds = {}
    for q in z:  # a file for each half, or one for both
        assert str(q["what"]) == "never"
        for v in np.unique(q["unit"][:, 0]):
            i = q["unit"][:, 0] == v
            worlds.setdefault(int(v), []).append((q["sums"][i, 0, 0], q["unit"][i, 1]))
    worlds = [tuple(np.concatenate(x) for x in zip(*w, strict=True)) for w in worlds.values()]
    seen, each = {str(s) for _, f in worlds for s in side[f]}, []
    for h in ("A", "B", "AB"):
        ps, sets, info = [], [], []
        for s, f in worlds:
            k = np.isin(side[f], list(h))
            if k.any():
                ps.append(judge(s[k][..., SCORE], met[f[k]], FEW, rng))
                sets.append((s[k][..., SCORE], day[f[k]]))
                info.append(s[k, 0].sum(0))
        if not set(h) <= seen:
            continue
        each += [(f"half {h}", "", p, left.max()) for p, left in ps]
        rate = []
        for _ in range(200):  # the same weights of dates in all sets
            w = np.bincount(rng.integers(0, day.max() + 1, day.max() + 1), minlength=day.max() + 1)
            hit = []
            for x, d in sets:
                y = np.repeat(x, w[d], 0)
                b = np.zeros(199)
                np.add.at(b, np.tile(np.arange(199), len(x)), (w[d][:, None] * x[np.arange(len(x))[:, None], rng.integers(0, 25, (len(x), 199))]).ravel())
                hit.append((1 + (b >= y[:, 0].sum() - 1e-9).sum()) / 200 <= limit)
            rate.append(np.mean(hit))
        lo, hi = np.quantile(rate, (0.025, 0.975))
        a = share(ps, limit)[0]
        info = np.mean(info, 0)
        print(f"half {h}: {len(ps)} sets, {info[MANY]:.0f} pair-minutes, information {info[INFO]:.1f}; p <= {limit}: {a:.3f} ({lo:.3f} to {hi:.3f}, dates redrawn; {np.sqrt(a * (1 - a) / len(ps)):.3f} from the number of sets)")
        print(f"  p up to each limit / also without any one encounter: {table(ps)}", flush=True)
    return each


def design(files, rng, pool, many, day):
    """For every held-out date as many ordered pairs of tracks as were counted there: a development date is drawn in proportion
    to its pairs, then files of it with replacement. Returns files and encounters."""
    with files.open(newline="") as f:
        held = [r for r in csv.DictReader(f) if r["split"] == "held" and r["species"] != "thin"]
    want = Counter()
    for r in held:
        d = r["path"].split(".")[-2]
        want[f"{d[:4]}-{d[4:6]}-{d[6:8]}"] += int(r["ordered_pairs"])
    names, sets = sorted(want), []
    met = dict(zip(names, encounters(names), strict=True))
    by = {d: pool[day[pool] == d] for d in np.unique(day[pool])}
    size = np.array([many[i].sum() for i in by.values()], float)
    pick, unit = [], []
    for n in names:
        i = by[list(by)[rng.choice(len(size), p=size / size.sum())]]
        i = i[many[i] > 0]
        got = np.cumsum(many[s := rng.choice(i, want[n])])
        k = int(np.searchsorted(got, want[n]))
        k += int(k == 0 or got[k] - want[n] <= want[n] - got[k - 1])  # the file that reaches the count stays if that is nearer
        pick += s[:k].tolist()
        unit += [met[n]] * k
        sets.append(k)
    return np.array(pick), np.array(unit)


def power(paths, files, limit, sets):
    each = []
    for path in paths:
        z = np.load(path)
        row, s = z["unit"][:, 1], z["sums"]  # files by worlds by sizes by slides by columns
        day = np.unique(z["date"], return_inverse=True)[1]
        at = np.full(len(day), -1)
        at[row] = np.arange(len(row))
        print(f"{path.stem}: {z['what']}, {s.shape[1]} layouts a file")
        for n, size in enumerate(z["sizes"]):
            rng, ps, info, big = np.random.default_rng(SEED), [], [], []
            for _ in range(sets):
                f, e = design(files, rng, row, z["many"], day)
                x = s[at[f], rng.integers(0, s.shape[1], len(f)), n]
                ps.append(judge(x[..., SCORE], e, FEW, rng))
                i = np.bincount(e, x[:, 0, INFO])
                info.append((x[:, 0, MANY].sum(), i.sum(), i.max() / i.sum(), i.sum() ** 2 / (i**2).sum()))
            each += [(path.stem, size, p, left.max()) for p, left in ps]
            i = np.mean(info, 0)
            print(f"  {size:.2f} ms: p <= {limit}: {share(ps, limit)[0]:.3f}, also without any one encounter {share(ps, limit)[1]:.3f}; {i[0]:.0f} pair-minutes, information {i[1]:.0f}, largest encounter {100 * i[2]:.0f}%, worth {i[3]:.1f} equal ones")
            print(f"    all limits: {table(ps)}", flush=True)
    return each


def keep(path, each):
    """p of every simulated data set, and the largest p without one encounter: what the shares are counted from."""
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("run", "size", "p", "largest_p_without_an_encounter"))
        w.writerows((run, size, f"{p:.3f}", f"{left:.3f}") for run, size, p, left in each)


def reading(p, left, limit):
    if p <= limit:
        return "found" if max(left) <= limit else "undetermined: one encounter carries it"
    return "not shown"


def against(p, smaller, where, limit):
    """Whether a miss speaks against a push of 2.2 ms from whales at these distances."""
    return p > limit and smaller <= 0.05 and where in ABLE


def score(real, planted, limit):
    z, rng = np.load(real), np.random.default_rng(SEED)
    assert str(z["what"]) == "real"
    x, met = z["sums"][:, 0, 0], z["met"][z["unit"][:, 1]]
    p, left = judge(x[..., SCORE], met, DRAWS, rng)
    some = np.unique(met[np.abs(x[..., SCORE]).sum(1) > 0])
    print(f"{x[:, 0, MANY].sum():.0f} pair-minutes, information {x[:, 0, INFO].sum():.1f}, {len(some)} encounters")
    print(f"SCORE {x[:, 0, SCORE].sum():+.3f}; slides {x[:, 1:, SCORE].sum(0).mean():+.3f}; p {p:.4f}")
    print(f"beat at lag 0 {x[:, 0, BEAT].sum() / x[:, 0, INFO].sum():+.3f} ms2, slides {x[:, 1:, BEAT].sum() / x[:, 1:, INFO].sum():+.3f}")
    for e, q in zip(some, left, strict=True):
        days = sorted(z["date"][z["met"] == e].tolist())
        print(f"  without {days[0]} to {days[-1]}: p {q:.4f}")
    for path in planted:
        y = np.load(path)
        assert (z["date"] == y["date"]).all()
        s = y["sums"][:, :, -1, 0, SCORE]
        smaller = float((s[np.arange(len(s))[:, None], rng.integers(0, s.shape[1], (len(s), FEW))].sum(0) <= x[:, 0, SCORE].sum()).mean())
        print(f"{y['what']} km, {y['sizes'][-1]} ms: {100 * smaller:.1f}% of planted sets score no more; evidence against such a push: {'yes' if against(p, smaller, str(y['what']), limit) else 'no'}")
    print(f"READING: {reading(p, left, limit)}")


def self_test():
    rng = np.random.default_rng(0)
    x, met = rng.normal(size=(60, 25)), np.repeat(np.arange(6), 10)
    ps = [judge(rng.normal(size=(60, 25)), met, 199, rng)[0] for _ in range(400)]
    assert 0.02 < np.mean(np.array(ps) <= 0.05) < 0.09
    x[:, 0] += 1
    p, left = judge(x, met, 999, rng)
    assert p <= 0.01 and len(left) == 6 and left.max() <= 0.02
    x[10:, 0] -= 1
    x[:10, 0] += 4
    p, left = judge(x, met, 999, rng)
    assert p <= 0.01 and left[0] > 0.05 and reading(p, left, 0.05).endswith("carries it")
    assert reading(0.04, [0.05], 0.05) == "found" and reading(0.2, [1], 0.05) == "not shown"
    assert against(0.2, 0.04, ABLE[0], 0.05) and not against(0.2, 0.06, ABLE[0], 0.05) and not against(0.2, 0, "push:10:20", 0.05)
    assert encounters(["2022-01-05", "2022-01-01", "2022-01-03", "2022-01-09"]).tolist() == [0, 0, 0, 1]
    with tempfile.TemporaryDirectory() as folder:  # the whole way of the one score, on made-up sums
        a, b, met = Path(folder) / "real.npz", Path(folder) / "planted.npz", np.repeat(np.arange(4), 5)
        some = {"unit": np.column_stack([met * 0, np.arange(20), np.arange(20)]), "met": met, "date": np.array([f"2022-01-{1 + 5 * m:02d}" for m in met])}
        for up, out in ((0, "not shown"), (3, "found")):
            sums = rng.normal(size=(20, 1, 1, 25, 6))
            sums[:, :, :, 0, SCORE] += up
            np.savez(a, sums=sums, what="real", sizes=[0], **some)
            np.savez(b, sums=np.full((20, 3, 1, 25, 6), 2.0), what=ABLE[0], sizes=[2.1], **some)
            with contextlib.redirect_stdout(io.StringIO()) as f:
                score(a, [b], LIMIT)
            assert f"READING: {out}\n" in f.getvalue() and ("such a push: yes" in f.getvalue()) == (up == 0)
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gate", type=Path, nargs="+", metavar="NEVER.npz")
    ap.add_argument("--power", type=Path, nargs="+", metavar="PUSH.npz")
    ap.add_argument("--score", type=Path, nargs="+", metavar="NPZ")
    ap.add_argument("--files", type=Path)
    ap.add_argument("--limit", type=float, default=LIMIT)
    ap.add_argument("--sets", type=int, default=600)
    ap.add_argument("--each", type=Path, metavar="CSV", help="with --gate or --power: p of every data set")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.gate or a.power:
        each = gate(a.gate, a.limit) if a.gate else power(a.power, a.files, a.limit, a.sets)
        return keep(a.each, each) if a.each else None
    score(a.score[0], a.score[1:], a.limit)


if __name__ == "__main__":
    main()
