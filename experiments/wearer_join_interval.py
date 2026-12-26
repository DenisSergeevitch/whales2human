"""Is the 95% range on T-737's wearer-joining result too narrow?

Implements experiments/wearer-join-interval-plan.md. Needs Python 3.11+ and numpy.

    python3 -s -E experiments/wearer_join_interval.py "$D" [--studies 2000] [--procs 8]

D holds S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv, as for
wearer_join.py, whose own code builds the silences, risk sets and covariates here.
"""
import argparse
import csv
import importlib.util
import math
import multiprocessing as mp
import os
from collections import Counter
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")         # one thread per process, before numpy loads

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SEED = 20261222
LAM = 1.0
Z = 1.96
CHI = 1.92                         # half of the 95% point of chi-square, 1 df


def t737():
    spec = importlib.util.spec_from_file_location("wearer_join", HERE / "wearer_join.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# ---------------------------------------------------------------- Student t

def t_cdf(x, df, n=4000):
    """Simpson's rule on the density from 0 to |x|."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    h = abs(x) / n
    f = [(1 + (i * h) ** 2 / df) ** (-(df + 1) / 2) for i in range(n + 1)]
    area = c * h / 3 * (f[0] + f[-1] + 4 * sum(f[1:-1:2]) + 2 * sum(f[2:-1:2]))
    return 0.5 + math.copysign(area, x)


def t_975(df):
    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_cdf(mid, df) < 0.975 else (lo, mid)
    return (lo + hi) / 2


# ---------------------------------------------------------------- the model

class Cox:
    """Starts as rows of merged covariates: X (rows), logm, event index of each row."""

    def __init__(self, D, groups):
        self.names = sorted(set(groups))
        self.G = len(self.names)
        self.g = np.array([self.names.index(x) for x in groups])
        X, m, ev, obs = [], [], [], []
        for e, (_, c, x) in enumerate(D):
            for k, mu in c.items():
                X.append(k)
                m.append(mu)
                ev.append(e)
            obs.append(x)
        self.X = np.array(X, float)
        self.logm = np.log(np.array(m, float))
        self.ev = np.array(ev)
        self.obs = np.array(obs, float)
        self.n = len(D)
        self.p = self.X.shape[1]
        self.start = np.flatnonzero(np.r_[True, self.ev[1:] != self.ev[:-1]])
        self.outer = (self.X[:, :, None] * self.X[:, None, :]).reshape(len(X), -1)
        self.rowg = self.g[self.ev]

    def parts(self, beta):
        """Per start: log normaliser, mean and covariance of the covariates at risk."""
        eta = self.X @ beta + self.logm
        top = np.maximum.reduceat(eta, self.start)
        w = np.exp(eta - top[self.ev])
        S = np.add.reduceat(w, self.start)
        w /= S[self.ev]
        mean = np.add.reduceat(w[:, None] * self.X, self.start)
        sq = np.add.reduceat(w[:, None] * self.outer, self.start).reshape(-1, self.p, self.p)
        return top + np.log(S), mean, sq - mean[:, :, None] * mean[:, None, :], w

    def by_group(self, a):
        out = np.zeros((self.G,) + a.shape[1:])
        np.add.at(out, self.g, a)
        return out

    def loglik(self, beta, obs=None):
        obs = self.obs if obs is None else obs
        return float((obs @ beta).sum() - self.parts(beta)[0].sum() - LAM / 2 * beta @ beta)

    def fit(self, sums, keep=None, beta=None, fixed=None, lam=LAM):
        """Newton from beta. sums: per-group sum of the covariates of the starts.
        keep: weight of each group. fixed: hold the cue coefficient at this value."""
        keep = np.ones(self.G) if keep is None else keep
        beta = np.zeros(self.p) if beta is None else beta.copy()
        free = np.arange(self.p)
        if fixed is not None:
            beta[0] = fixed
            free = free[1:]
        for _ in range(100):
            _, mean, cov, _ = self.parts(beta)
            grad = keep @ (sums - self.by_group(mean)) - lam * beta
            H = np.tensordot(keep, self.by_group(cov), 1) + lam * np.eye(self.p)
            step = np.linalg.solve(H[np.ix_(free, free)], grad[free])
            beta[free] += step
            if np.abs(step).max() < 1e-5:      # the next step would be about its square
                break
        else:
            raise RuntimeError("no convergence")
        return beta

    def left_out(self, sums, beta):
        """Cue coefficient without each group, all refits at once. Newton steps with the
        curvature held at beta, so only the gradient is recomputed."""
        cov = self.by_group(self.parts(beta)[2])
        inv = np.linalg.inv(cov.sum(0) - cov + LAM * np.eye(self.p))
        want = (sums.sum(0) - sums).T
        B = np.repeat(beta[:, None], self.G, 1)
        own = self.rowg[:, None] == np.arange(self.G)
        for _ in range(200):
            w = np.exp(self.X @ B + self.logm[:, None])
            w /= np.add.reduceat(w, self.start)[self.ev]
            w[own] = 0
            step = np.einsum("kij,jk->ik", inv, want - self.X.T @ w - LAM * B)
            B += step
            if np.abs(step).max() < 1e-7:
                return B[0]
        raise RuntimeError("no convergence")

    def left_out_plain(self, sums, beta):
        """The same with one full Newton fit per group, to check left_out."""
        return np.array([self.fit(sums, (np.arange(self.G) != k).astype(float), beta)[0]
                         for k in range(self.G)])

    def errors(self, sums, beta):
        """Model and group-sandwich standard errors of the cue coefficient."""
        _, mean, cov, _ = self.parts(beta)
        A = np.linalg.inv(cov.sum(0) + LAM * np.eye(self.p))
        s = sums - self.by_group(mean)
        V = A @ (s.T @ s) @ A * self.G / (self.G - 1)
        return math.sqrt(A[0, 0]), math.sqrt(V[0, 0])


def jack_se(b):
    k = len(b)
    return math.sqrt((k - 1) / k * ((b - b.mean()) ** 2).sum())


# ---------------------------------------------------------------- simulation

_S = {}


def simulate(args):
    """Studies of one world. Returns rows (beta, jackknife se, model se, sandwich se)."""
    world, tau, first, count = args
    M, beta0 = _S["M"], _S["beta"]
    out = []
    for s in range(first, first + count):
        rng = np.random.default_rng([SEED, world, s])
        cue = beta0[0] + tau * rng.standard_normal(M.G)
        eta = M.X[:, 1:] @ beta0[1:] + M.X[:, 0] * cue[M.rowg] + M.logm
        # Gumbel maximum: one silence per start, probability proportional to exp(eta)
        z = eta - np.log(rng.exponential(size=len(eta)))
        top = np.maximum.reduceat(z, M.start)
        pick = np.flatnonzero(z == top[M.ev])
        sums = M.by_group(M.X[pick])
        b = M.fit(sums, beta=beta0)
        sm, ss = M.errors(sums, b)
        out.append((b[0], jack_se(M.left_out(sums, b)), sm, ss))
    return out


def wilson(k, n):
    p, z = k / n, Z
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half


def boot(args):
    first, count = args
    M, sums, beta = _S["M"], _S["sums"], _S["beta"]
    out = []
    for s in range(first, first + count):
        rng = np.random.default_rng([SEED, 99, s])
        keep = np.bincount(rng.integers(0, M.G, M.G), minlength=M.G).astype(float)
        out.append(M.fit(sums, keep, beta)[0])
    return out


def spread(fn, jobs, procs):
    if procs == 1:
        return [x for j in jobs for x in fn(j)]
    with mp.get_context("fork").Pool(procs) as pool:
        return [x for part in pool.map(fn, jobs, chunksize=1) for x in part]


# ---------------------------------------------------------------- main

def build(root):
    m = t737()
    rows = m.load(root, m.manifest())
    tdate = m.tag_dates(rows)
    flagged = m.flag_duplicates(rows, tdate)
    ivs, _, ctx, _ = m.build(rows, tdate, flagged)
    rs = m.risk_sets(ivs)
    D = m.design(ivs, rs, {t: m.tag_lists(c["group"], flagged) for t, c in ctx.items()})
    seen = {}
    with (root / m.S19A).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["Focal"].strip() == "1.0":
                seen.setdefault(r["Tag"], Counter())[r["IDN"].strip()] += 1
    wearer = {t: c.most_common(1)[0][0] for t, c in seen.items()}
    tags = [ivs[i]["tag"] for i, _, _ in rs]
    return m, D, tags, [wearer[t] for t in tags]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--studies", type=int, default=2000)
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--recheck", type=int, metavar="N",
                    help="post hoc: only world 0 for the published method, N studies, new seeds")
    a = ap.parse_args()
    m, D, tags, whales = build(a.root)
    dates = [d for d, _, _ in D]
    M = Cox(D, dates)
    sums = M.by_group(M.obs)
    beta = M.fit(sums)
    left = M.left_out(sums, beta)
    if np.abs(left - M.left_out_plain(sums, beta)).max() > 1e-6:
        raise SystemExit("the two ways to leave out a date disagree")
    se = jack_se(left)
    lo, hi = math.exp(beta[0] - Z * se), math.exp(beta[0] + Z * se)
    print(f"gate: starts {M.n}, cue {beta[0]:.6f}, jackknife SE {se:.6f}, "
          f"range {lo:.4f} to {hi:.4f}")
    if (M.n, f"{beta[0]:.6f}", f"{se:.6f}", f"{lo:.4f}", f"{hi:.4f}") != (
            959, "0.931412", "0.062694", "2.2446", "2.8699"):
        raise SystemExit("GATE FAILED")
    print("gate PASS")
    if a.recheck:
        _S.update(M=M, beta=beta)
        r = np.array(spread(simulate, [(10, 0.0, k, min(50, a.recheck - k))
                                       for k in range(0, a.recheck, 50)], a.procs))
        k = int((np.abs(r[:, 0] - beta[0]) <= Z * r[:, 1]).sum())
        x, y = wilson(k, len(r))
        print(f"recheck of world 0, {len(r)} new studies: published method covers "
              f"{100 * k / len(r):.2f}% ({100 * x:.2f} to {100 * y:.2f})")
        return
    print("\nPart A")

    b = beta[0]
    sm, ss = M.errors(sums, beta)
    tq = t_975(M.G - 1)
    W = Cox(D, whales)
    leftw = W.left_out(W.by_group(W.obs), beta)
    sw, tw = jack_se(leftw), t_975(W.G - 1)
    top = M.loglik(beta)

    def drop(c):
        return top - M.loglik(M.fit(sums, beta=beta, fixed=c)) - CHI

    ends = []
    for sign in (-1, 1):
        x, y = b, b + sign * 1.0
        for _ in range(40):
            mid = (x + y) / 2
            x, y = (mid, y) if drop(mid) < 0 else (x, mid)
        ends.append((x + y) / 2)
    _S.update(M=M, beta=beta, sums=sums)
    step = 100
    bs = np.sort(spread(boot, [(k, step) for k in range(0, 2000, step)], a.procs))
    ranges = {
        "published (date jackknife, 1.96)": (b - Z * se, b + Z * se, se),
        "model": (b - Z * sm, b + Z * sm, sm),
        "profile": (ends[0], ends[1], (ends[1] - ends[0]) / (2 * Z)),
        "date sandwich, t": (b - tq * ss, b + tq * ss, ss),
        "date jackknife, t": (b - tq * se, b + tq * se, se),
        "wearer jackknife, t": (b - tw * sw, b + tw * sw, sw),
        "date bootstrap": (np.percentile(bs, 2.5), np.percentile(bs, 97.5), bs.std(ddof=1)),
    }
    print(f"dates {M.G} (t {tq:.4f}), wearers {W.G} (t {tw:.4f})")
    for k, (x, y, s) in ranges.items():
        print(f"  {k:34s} SE {s:.4f}  HR {math.exp(x):.4f} to {math.exp(y):.4f}")
    print("  starts per date:", ", ".join(f"{d} {n}" for d, n in sorted(Counter(dates).items())))
    print("  starts per wearer:", ", ".join(f"{d} {n}" for d, n in
                                            Counter(whales).most_common()))
    print("  cue without each date:", ", ".join(f"{d} {x:.4f}" for d, x in zip(M.names, left)))
    print("  cue without each wearer:", ", ".join(f"{d} {x:.4f}"
                                                 for d, x in zip(W.names, leftw)))
    narrow = se < sm
    print(f"published SE / model SE = {se / sm:.4f}: "
          + ("TOO NARROW HERE" if narrow else "NOT NARROWER, suspicion wrong"))
    pool = ("profile", "date sandwich, t", "date jackknife, t", "wearer jackknife, t")
    wide = max(pool, key=lambda k: ranges[k][1] - ranges[k][0])
    print(f"replacement range: {wide}, {math.exp(ranges[wide][0]):.4f} to "
          f"{math.exp(ranges[wide][1]):.4f}")
    low = min(v[0] for k, v in ranges.items() if not k.startswith("published"))
    print(f"lowest lower end {math.exp(low):.4f}: direction "
          + ("STANDS" if low > 0 else "DOES NOT STAND"))

    print(f"\nPart B, {a.studies} studies per world")
    verdicts = []
    for world, tau in enumerate((0.0, 0.3)):
        n = 50
        r = np.array(spread(simulate, [(world, tau, k, min(n, a.studies - k))
                                       for k in range(0, a.studies, n)], a.procs))
        est, sj, smod, ssand = r.T
        print(f"world {world}, tau {tau}: mean {est.mean():.4f}, true spread "
              f"{est.std(ddof=1):.4f}, mean SE jackknife {sj.mean():.4f}, model "
              f"{smod.mean():.4f}, sandwich {ssand.mean():.4f}")
        for name, half in (("published method", Z * sj), ("date jackknife, t", tq * sj),
                           ("model", Z * smod), ("date sandwich, t", tq * ssand)):
            k = int((np.abs(est - b) <= half).sum())
            x, y = wilson(k, len(est))
            print(f"  {name:20s} covers {100 * k / len(est):.2f}% ({100 * x:.2f} to {100 * y:.2f})")
            if name == "published method":
                v = "fails" if y < .93 else "adequate" if x > .93 else "unresolved"
                verdicts.append(v)
        q = float((sj / smod <= se / sm).mean())
        print(f"  method {verdicts[-1].upper()}; a ratio of jackknife to model SE of "
              f"{se / sm:.4f} or lower: {100 * q:.2f}% of studies")
    print("\nVERDICT: " + ("too narrow here" if narrow else "not too narrow")
          + "; method in world 0 " + verdicts[0] + ", world 1 " + verdicts[1]
          + ("; an unlucky draw" if narrow and verdicts[0] == "adequate" else ""))


if __name__ == "__main__":
    main()
