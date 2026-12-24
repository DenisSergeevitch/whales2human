"""Does the replacement range on wearer joining catch a planted truth 95% of the time?

Implements experiments/wearer-join-coverage-plan.md. Needs Python 3.11+ and numpy.

    python3 -s -E experiments/wearer_join_coverage.py "$D" [--studies 1000] [--procs 12]

Builds the silences and the model with wearer_join_interval.py, which checks the input files.
"""
import argparse
import importlib.util
import math
from collections import Counter
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "wji", Path(__file__).resolve().parent / "wearer_join_interval.py")
wji = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(wji)
np = wji.np

SEED, TAU = 1688, 0.3
WORLDS = {"alike": (0, 0), "dates": (TAU, 0), "wearers": (0, TAU),
          "both": (TAU / math.sqrt(2), TAU / math.sqrt(2))}
UNNAMED = "9999"


def connected(dates, whales):
    """Label starts by the group that a chain of shared dates or wearers links together."""
    root = {}

    def find(x):
        while root.setdefault(x, x) != x:
            x = root[x]
        return x
    for d, w in zip(dates, whales):
        root[find("d" + d)] = find("w" + w)
    return [find("d" + d) for d in dates]


class Groups:
    """Several ways to group the starts, and one refit without every group of each, all at once."""

    def __init__(self, M, ways):
        self.M, self.ways, self.cols, member = M, {}, 0, []
        for name, labels in ways.items():
            names = sorted(set(labels))
            self.ways[name] = slice(self.cols, self.cols + len(names))
            self.cols += len(names)
            member.append(np.array([[x == g for g in names] for x in labels], float))
        self.member = np.hstack(member)                # starts by groups
        self.gone = self.member[M.ev].astype(bool)     # rows by groups

    def errors(self, got, beta):
        """Jackknife error of the cue for every way to group. got: covariates of the starts."""
        M = self.M
        cov = M.parts(beta)[2]
        inv = np.linalg.inv(cov.sum(0) - np.einsum("sk,sij->kij", self.member, cov)
                            + wji.LAM * np.eye(M.p))
        want = got.sum(0)[:, None] - got.T @ self.member
        B = np.repeat(beta[:, None], self.cols, 1)
        for _ in range(200):
            w = np.exp(M.X @ B + M.logm[:, None])
            w /= np.add.reduceat(w, M.start)[M.ev]
            w[self.gone] = 0
            step = np.einsum("kij,jk->ik", inv, want - M.X.T @ w - wji.LAM * B)
            B += step
            if np.abs(step).max() < 1e-6:
                return {name: wji.jack_se(B[0, s]) for name, s in self.ways.items()}
        raise RuntimeError("no convergence")

    def size(self, name):
        return self.ways[name].stop - self.ways[name].start


def profile(M, sums, beta, se):
    """Ends of the likelihood profile of the cue, by secant steps on the root of the drop."""
    top, ends = M.loglik(beta, sums), []
    for sign in (-1, 1):
        a, fa, c = beta[0], -math.sqrt(wji.CHI), beta[0] + sign * wji.Z * se
        for _ in range(20):
            fit = M.fit(sums, beta=beta, fixed=c)
            fc = math.sqrt(max(top - M.loglik(fit, sums), 0)) - math.sqrt(wji.CHI)
            a, fa, c = c, fc, c - fc * (c - a) / (fc - fa)
            if abs(c - a) < 1e-5:
                break
        ends.append(c)
    return ends


def ranges(M, G, got):
    """Every range of the plan for one set of starts: estimate, wearer error, {name: (low, high)}."""
    sums = M.by_group(got)
    beta = M.fit(sums, beta=_S.get("beta"))
    b, e = beta[0], G.errors(got, beta)
    model, sandwich = M.errors(sums, beta)
    t = {name: _S["t"][G.size(name) - 1] for name in G.ways}
    half = {"published": wji.Z * e["date"], "date, t": t["date"] * e["date"],
            "wearer, t": t["wearer"] * e["wearer"], "connected, t": t["connected"] * e["connected"]}
    big = max(e["date"], e["wearer"]) ** 2
    two = max(e["date"] ** 2 + e["wearer"] ** 2 - e["tag"] ** 2, big)
    half["two-way, t"] = t["date"] * math.sqrt(two)
    out = {k: (b - h, b + h) for k, h in half.items()}
    four = [out["date, t"], out["wearer, t"], (b - t["date"] * sandwich, b + t["date"] * sandwich)]
    wide = max(four, key=lambda r: r[1] - r[0])
    # The profile is within a few percent of the model range, so skip it when it cannot be widest.
    if wide[1] - wide[0] < 1.2 * 2 * wji.Z * model:
        wide = max((wide, profile(M, sums, beta, model)), key=lambda r: r[1] - r[0])
    out["widest of four"] = tuple(wide)
    return b, e["wearer"], out


_S = {}


def studies(job):
    world, first, count = job
    M, G, beta = _S["M"], _S["G"], _S["beta"]
    by_date, by_wearer = WORLDS[world]
    out = []
    for s in range(first, first + count):
        rng = np.random.default_rng([SEED, list(WORLDS).index(world), s])
        shift = (G.member[:, G.ways["date"]] @ (by_date * rng.standard_normal(G.size("date")))
                 + G.member[:, G.ways["wearer"]] @ (by_wearer * rng.standard_normal(G.size("wearer"))))
        z = M.X @ beta + M.X[:, 0] * shift[M.ev] + M.logm - np.log(rng.exponential(size=len(M.X)))
        pick = np.flatnonzero(z == np.maximum.reduceat(z, M.start)[M.ev])
        b, se, r = ranges(M, G, M.X[pick])
        out.append([world, abs(b - beta[0]) / se] + [lo <= beta[0] <= hi for lo, hi in r.values()])
    return out


def hr(r):
    return f"{math.exp(r[0]):.4f} to {math.exp(r[1]):.4f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--studies", type=int, default=1000)
    ap.add_argument("--procs", type=int, default=12)
    a = ap.parse_args()
    _, D, tags, whales = wji.build(a.root)
    dates = [d for d, _, _ in D]
    _S["t"] = {df: wji.t_975(df) for df in range(1, 20)}

    def setup(keep, names):
        k = [i for i, x in enumerate(keep) if x]
        d, w, g = [dates[i] for i in k], [names[i] for i in k], [tags[i] for i in k]
        M = wji.Cox([D[i] for i in k], d)
        return M, Groups(M, {"date": d, "wearer": w, "tag": g, "connected": connected(d, w)})

    everyone = [True] * len(D)
    M, G = setup(everyone, whales)
    b, se, real = ranges(M, G, M.obs)
    if (M.n, f"{b:.6f}", hr(real["published"]), hr(real["widest of four"])) != (
            959, "0.931412", "2.2446 to 2.8699", "2.0560 to 3.1332"):
        raise SystemExit(f"GATE FAILED: {M.n} {b:.6f} {real}")
    print("gate PASS: 959 starts, published and replacement range as recorded")

    print("\nReal data")
    print("  groups: " + ", ".join(f"{k} {G.size(k)}" for k in G.ways))
    for k, r in real.items():
        print(f"  {k:15s} {hr(r)}")
    big = Counter(dates).most_common(1)[0][0]
    M1, G1 = setup([d != big for d in dates], whales)
    c, _, r1 = ranges(M1, G1, M1.obs)
    print(f"  without {big}: {M1.n} starts, HR {math.exp(c):.4f}, connected groups {G1.size('connected')}, "
          f"largest {int(G1.member[:, G1.ways['connected']].sum(0).max())} starts")
    for k in ("wearer, t", "connected, t", "two-way, t"):
        print(f"    {k:15s} {hr(r1[k])}")

    print("\nWho is who")
    many = {t: n for t, n in Counter(t for t, _ in set(zip(tags, whales))).items() if n > 1}
    print(f"  tags with more than one wearer in the starts: {many or 'none'}")
    rows = []
    for other in sorted(set(whales) - {UNNAMED}):
        Mx, Gx = setup(everyone, [other if w == UNNAMED else w for w in whales])
        rows.append((ranges(Mx, Gx, Mx.obs)[2], other))
    for k in ("wearer, t", "connected, t"):
        r, other = max(((r[k], o) for r, o in rows), key=lambda x: x[0][1] - x[0][0])
        print(f"  unnamed wearer merged with each of {len(rows)} others, widest {k}: {hr(r)} (with {other})")

    _S.update(M=M, G=G, beta=M.fit(M.by_group(M.obs)))
    step = 20
    jobs = [(w, k, min(step, a.studies - k)) for k in range(0, a.studies, step) for w in WORLDS]
    got = wji.spread(studies, jobs, a.procs)
    names, worst, fine = list(real), 0.0, True
    print(f"\nCoverage of 0.931412, {a.studies} studies per world")
    for w in WORLDS:
        r = [x for x in got if x[0] == w]
        miss = np.sort([x[1] for x in r])
        need = float(np.percentile(miss, 95))
        worst = max(worst, need)
        print(f"  {w}: 95% of studies miss by at most {need:.3f} wearer errors, all by at most {miss[-1]:.2f}")
        for i, k in enumerate(names):
            hit = sum(x[2 + i] for x in r)
            lo, hi = wji.wilson(hit, len(r))
            print(f"    {k:15s} {100 * hit / len(r):.1f}% ({100 * lo:.1f} to {100 * hi:.1f})")
            if k == "widest of four":
                fine &= lo > .93
    safe = (b - worst * se, b + worst * se)
    print(f"\nLABEL of the replacement range: {'95% range' if fine else 'SENSITIVITY RANGE, NOT CALIBRATED'}")
    print(f"range that catches the truth in 95% of the worst world: {hr(safe)} ({worst:.3f} wearer errors)")
    low = min(safe[0], real["connected, t"][0], real["two-way, t"][0])
    print(f"lowest lower end {math.exp(low):.4f}: direction {'STANDS' if low > 0 else 'DOES NOT STAND'}; "
          f"no effect lies {b / se:.1f} wearer errors away")


if __name__ == "__main__":
    main()
