"""Second program for experiments/wearer-join-interval-plan.md.

Imports neither wearer_join.py nor wearer_join_interval.py. Python 3.11+ and numpy.

    python3 -s -E experiments/wearer_join_interval_check.py "$D" --ranges
    python3 -s -E experiments/wearer_join_interval_check.py "$D" --coverage [--studies 480] [--procs 6]
    python3 -s -E experiments/wearer_join_interval_check.py "$D" --wearers [--studies 480] [--procs 6]
    python3 -s -E experiments/wearer_join_interval_check.py "$D" --selftest

Every run first compares the SHA-256 of both input files with wearer-join.sha256 and stops on a mismatch.

Differences from the first program: its own parser and silences, one row per silence at
risk with no merging, curvature from differences of the gradient, a full refit for every
date left out, draws by cumulative probability and another seed.
"""
import argparse
import csv
import hashlib
import io
import math
import multiprocessing as mp
import os
import tempfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

SEC = 10 ** 12                     # integer picoseconds
T13, T14 = 2.160369, 2.144787      # Student t, 97.5%, from tables


CODAS, TAGS = "S01/DominicaCodas.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"
LIST = Path(__file__).resolve().parent / "wearer-join.sha256"


def checked(root, name, listing=LIST):
    """The text of one input file, from the same bytes whose SHA-256 was compared with the list."""
    want = [w[0] for w in map(str.split, listing.read_text(encoding="utf-8").splitlines())
            if len(w) == 2 and w[1] == name]
    if len(want) != 1:
        raise SystemExit(f"INPUT CHECK FAILED: {name} has {len(want)} entries in {listing.name}")
    raw = (root / name).read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != want[0]:
        raise SystemExit(f"INPUT CHECK FAILED: {name} is {got}, expected {want[0]}")
    print(f"input {got}  {name}", flush=True)
    return io.StringIO(raw.decode("utf-8-sig"), newline="")


def selftest(root):
    """One changed byte, a missing entry and a missing list must each stop the run."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name in (CODAS, TAGS):
            checked(root, name)
            raw = bytearray((root / name).read_bytes())
            raw[len(raw) // 2] ^= 1
            (tmp / name).parent.mkdir()
            (tmp / name).write_bytes(raw)
        short = tmp / "short.sha256"
        short.write_text("\n".join(x for x in LIST.read_text(encoding="utf-8").splitlines() if TAGS not in x),
                         encoding="utf-8")
        for what, args in (("one byte changed in S01", (tmp, CODAS)), ("one byte changed in S19A", (tmp, TAGS)),
                           ("entry missing from the list", (root, TAGS, short))):
            try:
                checked(*args)
            except SystemExit as stop:
                print(f"stopped as it should, {what}: {str(stop)[:60]}...")
            else:
                raise SystemExit(f"SELFTEST FAILED: accepted with {what}")
    print("selftest PASS")


def ps(x):
    return int((Decimal(x) * SEC).to_integral_value())


def day(s):
    d, m, y = s.replace("/", "-").split("-")
    return f"{y}-{int(m):02d}-{int(d):02d}"


def read(root):
    with checked(root, CODAS) as f:
        when = {r["codaNUM2018"]: day(r["Date"].strip()) for r in csv.DictReader(f)}
    tags = defaultdict(list)
    with checked(root, TAGS) as f:
        for i, r in enumerate(csv.DictReader(f)):
            n = int(r["nClicks"])
            gaps = [ps(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
            good = next((k for k, g in enumerate(gaps) if g <= 0), len(gaps))
            t0 = ps(r["TsTo"])
            tags[r["Tag"]].append(dict(
                i=i, n=n, gaps=gaps, t0=t0, t1=t0 + sum(gaps[:good]),
                whole=n <= 40 and good == n - 1, own=r["Focal"].strip(),
                idn=r["IDN"].strip(), day=when.get(r["codaNUM2018"])))
    return tags


def twins(tags, date):
    """Wearer codas that also stand on another tag of the day, and their copies."""
    byn = defaultdict(list)
    for t, rows in tags.items():
        for r in rows:
            byn[date[t], r["n"]].append((t, r))
    bad = set()
    for group in byn.values():
        for t, a in group:
            if a["own"] == "1.0":
                for u, b in group:
                    if u != t and all(abs(x - y) <= SEC // 500
                                      for x, y in zip(a["gaps"], b["gaps"])):
                        bad |= {a["i"], b["i"]}
    return bad


def silences(rows, bad):
    """(origin, length, ended by an own start) for one tag."""
    rows = sorted(rows, key=lambda r: (r["t0"], r["i"]))
    spell, edge, k, far = {}, {}, -1, None
    for r in rows:
        if far is None or r["t0"] > far + 30 * SEC:
            k, far = k + 1, r["t1"]
        far = max(far, r["t1"])
        spell[r["i"]], edge[k] = k, far
    own = [r for r in rows if r["own"] == "1.0"]
    fog = [(r["t1"], r["t1"] + 7 * SEC) for r in rows if r["own"] == "0.0" and not r["whole"]]
    dup = [(r["t0"], r["t1"]) for r in rows if r["i"] in bad]
    out = []
    for a, b in zip(own, own[1:] + [None]):
        z = a["t1"]
        if not a["whole"] or a["i"] in bad or (b and b["t0"] <= z):
            continue
        if any(s <= z and e >= z - 60 * SEC for s, e in dup) or any(s <= z < e for s, e in fog):
            continue
        stop = min(z + 60 * SEC, edge[spell[a["i"]]])
        hit = bool(b) and spell[b["i"]] == spell[a["i"]] and b["t0"] <= stop
        if hit:
            stop = b["t0"]
        cut = [s for s, _ in fog if z < s < stop]
        if cut:
            stop, hit = min(cut), False
        cut = [s for s, _ in dup if z < s <= stop]
        if cut:
            stop, hit = min(cut), False
        if stop > z:
            out.append((z, stop - z, hit))
    return out


def between(v, lo, hi):
    return np.searchsorted(v, hi, "right") - np.searchsorted(v, lo, "right")


def table(root):
    tags = read(root)
    date = {t: Counter(r["day"] for r in rs if r["day"]).most_common(1)[0][0]
            for t, rs in tags.items()}
    bad = twins(tags, date)
    X, size, seen, days, who, nsil = [], [], [], [], [], 0
    for t, rows in tags.items():
        sil = silences(rows, bad) if any(r["own"] == "1.0" for r in rows) else []
        nsil += len(sil)
        if not sil:
            continue
        z, length, hit = (np.array(c) for c in zip(*sil))
        ons = np.sort([r["t0"] for r in rows if r["own"] == "0.0"]).astype(np.int64)
        ends = np.sort([r["t1"] for r in rows if r["own"] == "0.0" and r["whole"]]).astype(np.int64)
        mine = np.sort([r["t1"] for r in rows if r["own"] == "1.0" and r["whole"]
                        and r["i"] not in bad]).astype(np.int64)
        name = Counter(r["idn"] for r in rows if r["own"] == "1.0").most_common(1)[0][0]
        for i in np.flatnonzero(hit):
            risk = np.flatnonzero(length >= length[i])
            now = z[risk] + length[i]
            X.append(np.column_stack([
                between(ons, now - SEC, now) > 0, between(ends, now - 2 * SEC, now) > 0,
                np.log1p(between(ends, now - 60 * SEC, now - 2 * SEC)),
                np.log1p(between(ons, now - 60 * SEC, now - SEC)),
                np.log1p(between(mine, now - 60 * SEC, now))]).astype(float))
            seen.append(int(np.flatnonzero(risk == i)[0]))
            size.append(len(risk))
            days.append(date[t])
            who.append(name)
    return nsil, X, np.array(size), np.array(seen), np.array(days), np.array(who)


class Fit:
    def __init__(self, X, size, pick, lam=1.0):
        self.X, self.size, self.lam = np.vstack(X), size, lam
        self.at = np.r_[0, np.cumsum(size)[:-1]]
        self.got = self.X[self.at + pick]

    def pull(self, b):
        """Observed minus expected covariates of every start."""
        w = np.exp(self.X @ b)
        w /= np.repeat(np.add.reduceat(w, self.at), self.size)
        return self.got - np.add.reduceat(w[:, None] * self.X, self.at)

    def grad(self, b):
        return self.pull(b).sum(0) - self.lam * b

    def curve(self, b, h=1e-4):
        C = np.array([(self.grad(b - h * e) - self.grad(b + h * e)) / (2 * h) for e in np.eye(5)])
        return (C + C.T) / 2

    def value(self, b):
        s = np.add.reduceat(np.exp(self.X @ b), self.at)
        return (self.got @ b).sum() - np.log(s).sum() - self.lam / 2 * b @ b

    def solve(self, b=None, hold=None):
        b = np.zeros(5) if b is None else b.copy()
        use = np.arange(5)
        if hold is not None:
            b[0], use = hold, use[1:]
        C = self.curve(b)[np.ix_(use, use)]
        for k in range(300):
            step = np.linalg.solve(C, self.grad(b)[use])
            b[use] += step
            if abs(step).max() < 1e-8:
                return b
            if k % 6 == 5:
                C = self.curve(b)[np.ix_(use, use)]
        raise RuntimeError("no convergence")


def without(X, size, pick, keep, lam=1.0, b=None):
    k = np.flatnonzero(keep)
    return Fit([X[i] for i in k], size[k], pick[k], lam).solve(b)[0]


def jack(X, size, pick, label, lam=1.0, b=None):
    v = np.array([without(X, size, pick, label != g, lam, b) for g in sorted(set(label))])
    n = len(v)
    return math.sqrt((n - 1) / n * ((v - v.mean()) ** 2).sum()), n


def ranges(root):
    nsil, X, size, pick, days, who = table(root)
    F = Fit(X, size, pick)
    b = F.solve()
    print(f"silences {nsil}, starts {len(size)}, with cue {int(F.got[:, 0].sum())}, "
          f"cue {b[0]:.6f}")
    A = np.linalg.inv(F.curve(b))
    sm = math.sqrt(A[0, 0])
    u = F.pull(b)
    s = np.array([u[days == d].sum(0) for d in sorted(set(days))])
    n = len(s)
    ss = math.sqrt((A @ (s.T @ s) @ A)[0, 0] * n / (n - 1))
    sj, _ = jack(X, size, pick, days, b=b)
    sw, nw = jack(X, size, pick, who, b=b)
    top = F.value(b)
    grid = []
    for sign in (-1, 1):               # secant steps on the square root of the drop
        c0, f0, c1 = b[0], 0.0, b[0] + sign * 1.96 * sm
        for _ in range(20):
            f1 = math.sqrt(max(top - F.value(F.solve(b, c1)), 0)) - math.sqrt(1.92)
            g0 = f0 if f0 else -math.sqrt(1.92)
            c0, f0, c1 = c1, f1, c1 - f1 * (c1 - c0) / (f1 - g0)
            if abs(c1 - c0) < 1e-7:
                break
        grid.append(c1)
    for name, se, q in (("published", sj, 1.96), ("model", sm, 1.96), ("date sandwich, t", ss, T13),
                        ("date jackknife, t", sj, T13), ("wearer jackknife, t", sw, T14)):
        print(f"  {name:20s} SE {se:.4f}  HR {math.exp(b[0] - q * se):.4f} to "
              f"{math.exp(b[0] + q * se):.4f}")
    print(f"  {'profile':20s}            HR {math.exp(grid[0]):.4f} to {math.exp(grid[1]):.4f}")
    print(f"dates {n}, wearers {nw}, published/model {sj / sm:.4f}")
    print("stress: starts, cue HR, date jackknife SE, model SE, ratio, wearer jackknife SE")
    big = Counter(days).most_common(1)[0][0]
    for name, keep, lam in (("no penalty", days != "", 0.0),
                            ("without 2014-04-29", days != "2014-04-29", 1.0),
                            (f"without {big}", days != big, 1.0)):
        k = np.flatnonzero(keep)
        Xk, sk, pk = [X[i] for i in k], size[k], pick[k]
        G = Fit(Xk, sk, pk, lam)
        c = G.solve(b)
        m = math.sqrt(np.linalg.inv(G.curve(c))[0, 0])
        j, w = jack(Xk, sk, pk, days[k], lam, c)[0], jack(Xk, sk, pk, who[k], lam, c)[0]
        print(f"  {name:20s} {len(k)}, {math.exp(c[0]):.4f}, {j:.4f}, {m:.4f}, {j / m:.4f}, {w:.4f}")


_C = {}


def study(job):
    world, tau, seed = job
    X, size, days, b = _C["X"], _C["size"], _C["days"], _C["b"]
    rng = np.random.default_rng([737, world, seed])
    shift = {d: rng.normal(0, tau) if tau else 0.0 for d in sorted(set(days))}
    pick = np.empty(len(size), int)
    for i, x in enumerate(X):
        p = np.cumsum(np.exp(x @ b + shift[days[i]] * x[:, 0]))
        pick[i] = min(np.searchsorted(p, rng.random() * p[-1], "right"), len(p) - 1)
    c = Fit(X, size, pick).solve(b)
    return c[0], jack(X, size, pick, days, b=c)[0]


def coverage(root, studies, procs):
    _, X, size, pick, days, _ = table(root)
    b = Fit(X, size, pick).solve()
    _C.update(X=X, size=size, days=days, b=b)
    for world, tau in ((0, 0.0), (1, 0.3)):
        with mp.get_context("fork").Pool(procs) as pool:
            r = np.array(pool.map(study, [(world, tau, s) for s in range(studies)], chunksize=5))
        hit = abs(r[:, 0] - b[0]) <= 1.96 * r[:, 1]
        se = math.sqrt(hit.mean() * (1 - hit.mean()) / studies)
        print(f"world {world}, tau {tau}, {studies} studies: published method covers "
              f"{100 * hit.mean():.1f}% (+/- {196 * se:.1f})", flush=True)


def wearer_study(job):
    """Added after review: the effect differs by wearer or not, and the ranges are the replacement's."""
    tau, seed = job
    X, size, days, who, b = (_C[k] for k in ("X", "size", "days", "who", "b"))
    rng = np.random.default_rng([7370, int(10 * tau), seed])
    shift = {w: rng.normal(0, tau) if tau else 0.0 for w in sorted(set(who))}
    pick = np.empty(len(size), int)
    for i, x in enumerate(X):
        p = np.cumsum(np.exp(x @ b + shift[who[i]] * x[:, 0]))
        pick[i] = min(np.searchsorted(p, rng.random() * p[-1], "right"), len(p) - 1)
    c = Fit(X, size, pick).solve(b)
    by_date, by_wearer = (jack(X, size, pick, g, b=c)[0] for g in (days, who))
    return abs(c[0] - b[0]), T14 * by_wearer, max(T13 * by_date, T14 * by_wearer)


def wearers(root, studies, procs):
    _, X, size, pick, days, who = table(root)
    b = Fit(X, size, pick).solve()
    _C.update(X=X, size=size, days=days, who=who, b=b)
    for tau in (0.0, 0.3):
        with mp.get_context("fork").Pool(procs) as pool:
            miss, one, wide = np.array(pool.map(wearer_study, [(tau, s) for s in range(studies)], chunksize=5)).T
        for name, half in (("wearer jackknife, t", one), ("wider of date and wearer, t", wide)):
            hit = (miss <= half).mean()
            print(f"wearers differ by {tau}, {studies} studies: {name} covers {100 * hit:.1f}% "
                  f"(+/- {196 * math.sqrt(hit * (1 - hit) / studies):.1f})", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--ranges", action="store_true")
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--wearers", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--studies", type=int, default=480)
    ap.add_argument("--procs", type=int, default=6)
    a = ap.parse_args()
    if a.ranges:
        ranges(a.root)
    if a.coverage:
        coverage(a.root, a.studies, a.procs)
    if a.wearers:
        wearers(a.root, a.studies, a.procs)
    if a.selftest:
        selftest(a.root)
