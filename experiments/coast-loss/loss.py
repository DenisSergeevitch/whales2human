"""How many whales do the coastal programs lose on real clicks when the clicking is slower? See plan.md.

    python3 loss.py clicks WORK    read the sampled recordings and keep their click tables in WORK (not in the checkout)
    python3 loss.py real WORK      whales at unchanged, 1.1 and 1.2 times the click times -> counts.csv
    python3 loss.py made           the same for the made-up whales of the 40 voting seas of lost-slow-coast -> made.csv
    python3 loss.py score          the loss rates, then each sea again with its missing loss added"""
import csv
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

HERE = Path(__file__).resolve().parent
ADEON, COAST = HERE.parent / "adeon", HERE.parent / "lost-slow-coast"
sys.path[:0] = [str(ADEON), str(COAST)]
import far  # noqa: E402
import lander  # noqa: E402
import pace  # noqa: E402
import scan  # noqa: E402

TABLES = "development", "test-ble", "test-other", "test-third", "late"
FACTORS = 1.0, 1.1, 1.2
REPS = 4000


def published():
    R = defaultdict(list)
    for t in TABLES:
        for r in csv.DictReader(open(ADEON / f"pace-{t}.csv")):
            R[r["recording"]].append(r)
    return R


def sample():
    """[(recorder, recording)], a recorder being its site and name"""
    by = defaultdict(list)
    for name, rows in published().items():
        by[rows[0]["station_day"][:3], name.split(".")[0]].append(name)
    rng, out = np.random.default_rng(0), []
    for unit in sorted(by):
        v = sorted(by[unit])
        n = max(min(len(v), 40), round(len(v) / 4))
        out += [(unit, v[i]) for i in sorted(rng.choice(len(v), n, replace=False))]
    return out


def fetch_one(a):
    target, name, low = a
    if target.exists():
        return ""
    try:
        how = lander.LOW_KHZ if low else dict(sos=lander.SOS)
        x = lander.load_low(low) if low else lander.load(name)
        silent, nf = lander.quiet(x, how["sos"])
        d = np.zeros((0, 10))
        if not silent:
            d, nf = lander.detect(x, **how)
            d = lander.usable(d)
        tmp = target.with_suffix(".tmp.npz")
        np.savez(tmp, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"))
        tmp.rename(target)
        return ""
    except Exception as e:                                                   # counted, never skipped silently
        return f"{target.stem} {e!r}"


def clicks(work):
    S, files, todo = sample(), {}, []
    for site, rec in sorted({u for u, _ in S}):
        base = f"{site}/adeon_{site}_{rec.lower()}"
        wide = scan.index(base + ".1-2-3-4.16")
        print("listed", base, flush=True)
        files[site, rec] = ({n.split("/")[-1][:-5]: (n, None) for n, _ in wide},
                            {f[0][:-5]: (f[0], f[2]) for f in scan.index_low(base)})
    for (site, rec), name in S:
        wide, low = files[site, rec]
        stem = name.split(".")[1]
        hit = [v for d in (wide, low) for k, v in d.items() if k.split(".")[0] == rec and k.split(".")[1] == stem]
        if not hit:
            print("no file for", site, name)
            continue
        (work / f"{site}-{rec}").mkdir(parents=True, exist_ok=True)
        todo.append((work / f"{site}-{rec}" / f"{name}.npz", *hit[0]))
    with Pool(12) as P:
        bad = []
        for k, e in enumerate(P.imap_unordered(fetch_one, todo, chunksize=2)):
            bad += [e] if e else []
            if k % 100 == 0:
                print(k, "read", flush=True)
    print(len(todo), "recordings,", len(bad), "errors", bad[:5])


def whales(a):
    """far.one and pace.one on the click table with its times multiplied"""
    path, cal, day, factor, tmp = a
    with np.load(path) as z:
        d, noise = z["d"], z["noise"]
    if not 60 <= len(d) <= 40000:
        return []
    if factor != 1:
        d = d.copy()
        d[:, 0] *= factor
        d = d[d[:, 0] < len(noise)]
    q = tmp / f"{factor}" / path.name
    q.parent.mkdir(parents=True, exist_ok=True)
    np.savez(q, d=d, noise=noise)
    w = far.tracks(d, cal, max(len(noise), 300))
    return [float(r[7]) for r in pace.one((q, cal, day, w))] if w else []


def real(work):
    pub, S = published(), sample()
    units = defaultdict(list)
    for (site, rec), name in S:
        if (work / f"{site}-{rec}" / f"{name}.npz").exists():
            units[site, rec].append(name)
    out = []
    with Pool(16) as P:
        for (site, rec), names in sorted(units.items()):
            paths = [work / f"{site}-{rec}" / f"{n}.npz" for n in names]
            tables = []
            for q in paths:
                with np.load(q) as z:
                    d = z["d"]
                if len(d) <= 40000 and (d[:, 8] < 4.2).sum() >= 30:
                    tables.append(d[d[:, 8] < 4.2])
            cal = far.calibrate(tables)
            print(site, rec, len(names), "recordings,", f"{cal['on_ellipsoid']:.0%} on the ellipsoid", flush=True)
            found = [P.map(whales, [(q, cal, pub[n][0]["station_day"], f, work / "stretched") for q, n in zip(paths, names)], chunksize=2) for f in FACTORS]
            for k, name in enumerate(names):
                left, matched = [float(r["pace"]) for r in pub[name]], 0
                for p in found[0][k]:
                    near = [x for x in left if abs(x / p - 1) <= 0.01]
                    if near:
                        left.remove(min(near, key=lambda x: abs(x - p)))
                        matched += 1
                out.append((f"{site}-{rec}", pub[name][0]["station_day"], name, len(pub[name]), matched, *(len(found[i][k]) for i in range(len(FACTORS)))))
    with open(HERE / "counts.csv", "w") as f:
        f.write("recorder,station_day,recording,published,matched,whales,slower10,slower20\n")
        f.writelines(",".join(map(str, r)) + "\n" for r in out)
    n = np.array([r[3:] for r in out]).sum(0)
    print(f"published {n[0]}, matched {n[1]} ({n[1] / n[0]:.1%}), found {n[2]} ({n[2] / n[0] - 1:+.1%}), slower by 10% {n[3]}, by 20% {n[4]}")


def rate(n0, n, factor):
    return -np.log(n / n0) / np.log(factor)


def made_one(a):
    import sea
    k, o = a
    names, count = {n for _, n in sample()}, np.zeros(len(FACTORS), int)
    inner = sea.made_found if hasattr(sea, "made_found") else sea.found
    sea.made_found = inner

    def count_all(t, az, f):
        if f["name"] in names:
            for i, s in enumerate(FACTORS):
                m = t * s < f["seconds"]
                count[i] += len(inner(t[m] * s, az[m], f))
        return []

    sea.found = count_all
    sea.sea((900 + k, dict(o, sign=1)))
    return count


def made():
    import sea
    V = sea.voters()
    with Pool(sea.JOBS) as P:
        C = np.array(P.map(made_one, [(k, o) for o in V for k in range(2)], chunksize=1)).reshape(len(V), 2, len(FACTORS)).sum(1)
    with open(HERE / "made.csv", "w") as f:
        f.write("sea,whales,slower10,slower20\n")
        f.writelines(f"{i},{a},{b},{c}\n" for i, (a, b, c) in enumerate(C))
    L = rate(C[:, 0], C[:, 1], 1.1)
    print(f"made-up: loss {np.median(L):.2f} ({L.min():.2f} to {L.max():.2f}) over {len(V)} seas")


def forced_one(a):
    import sea
    i, o, X, n, g = a
    F, W = sea.real()
    by = defaultdict(list)
    for w in W:
        by[w["file"]["unit"]].append(w["y"])
    edge = {u: np.quantile(v, 0.05 if X > 0 else 0.95) for u, v in by.items()}
    stay = lambda w: min(1.0, np.exp(-X * (w["y"] - edge[w["file"]["unit"]])))
    o = dict(o, sign=g, extra=(1 + o["extra"]) / np.mean([stay(w) for w in W]) - 1)
    V = sea.sea((n, o))[1]
    V = [w for w, r in zip(V, np.random.default_rng([10, n]).random(len(V))) if r < stay(w)]
    return sea.slope(V), len(V)


def verdict_runs(P, sea, V, X):
    """sea.score with every sea's own loss added"""
    W = sea.real()[1]
    v, D = sea.slope(W, reps=sea.REPS)
    t = [50 - sea.LEVEL / 2, 50 + sea.LEVEL / 2]
    J = [(i, o, X[i], n, g) for i, o in enumerate(V) for n in range(sea.PAIRS) for g in (1, -1)]
    A = np.array(P.map(forced_one, J, chunksize=1)).reshape(len(V), sea.PAIRS, 2, 2)
    q = A[..., 0].mean(2)
    e = np.sqrt(q.var(1, ddof=1).mean() / sea.PAIRS)
    top = []
    for k, o in enumerate(V):
        a, b = np.percentile(D - np.random.default_rng(1).normal(q[k].mean(), e, sea.REPS), t)
        top.append(b)
        print(f"   {' '.join(f'{x} {y:g}' for x, y in o.items())}: loss added {X[k]:+.2f}, {A[k, ..., 1].mean():.0f} whales, without a link {q[k].mean():+.2f}%; left {v - q[k].mean():+.1f}% ({a:+.1f} to {b:+.1f})")
    top = np.array(top)
    print(f"   real slope {v:+.2f}%, standard error of a sea {e:.2f}; below 0 in {(top < 0).sum()} of {len(top)} seas", flush=True)
    return top


def score():
    import sea
    R = list(csv.DictReader(open(HERE / "counts.csv")))
    C = np.array([[int(r[k]) for k in ("published", "matched", "whales", "slower10", "slower20")] for r in R])
    n = C.sum(0)
    ok = n[1] >= 0.9 * n[0] and abs(n[2] / n[0] - 1) <= 0.10
    print(f"{len(R)} recordings. Published {n[0]} whales, matched {n[1]} ({n[1] / n[0]:.1%}), found {n[2]} ({n[2] / n[0] - 1:+.1%}): the check {'passes' if ok else 'FAILS'}")
    if not ok:
        return
    day = np.unique([r["station_day"] for r in R], return_inverse=True)[1]
    S = np.array([np.bincount(day, C[:, j]) for j in (2, 3, 4)])
    draws = S @ np.random.default_rng(0).multinomial(S.shape[1], np.ones(S.shape[1]) / S.shape[1], size=REPS).T
    for i, f in ((1, 1.1), (2, 1.2)):
        lo, hi = np.percentile(rate(draws[0], draws[i], f), [2.5, 97.5])
        print(f"real clicks, {f} times slower: {n[2]} -> {n[2 + i]} whales, loss {rate(n[2], n[2 + i], f):.2f} ({lo:.2f} to {hi:.2f})")
    for u in sorted({r["recorder"] for r in R}):
        m = np.array([r["recorder"] == u for r in R])
        c = C[m].sum(0)
        print(f"   {u}: {c[2]} whales, loss {rate(c[2], c[3], 1.1):.2f}")
    M = np.array([[int(r[k]) for k in ("whales", "slower10", "slower20")] for r in csv.DictReader(open(HERE / "made.csv"))])
    for i, f in ((1, 1.1), (2, 1.2)):
        L = rate(M[:, 0], M[:, i], f)
        print(f"made-up whales, {f} times slower: loss {np.median(L):.2f} ({L.min():.2f} to {L.max():.2f}) over the seas")
    L = rate(M[:, 0], M[:, 1], 1.1)
    point, upper = rate(n[2], n[3], 1.1), np.percentile(rate(draws[0], draws[1], 1.1), 97.5)
    V = sea.voters()
    tops = []
    with Pool(sea.JOBS) as P:
        for name, value in (("point", point), ("upper end", upper)):
            X = value - L
            print(f"\nX at its {name}: median {np.median(X):+.2f} ({X.min():+.2f} to {X.max():+.2f})")
            tops.append(verdict_runs(P, sea, V, X))
    at_point, at_upper = tops
    print("\n->", "STANDS" if (at_upper < 0).all() else "NOT SHOWN ANY MORE" if (at_point >= 0).mean() > 0.5 else "UNDECIDED")


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage in ("clicks", "real"):
        {"clicks": clicks, "real": real}[stage](Path(sys.argv[2]))
    else:
        {"made": made, "score": score}[stage]()
