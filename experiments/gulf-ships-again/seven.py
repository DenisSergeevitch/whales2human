"""All seven places, whole encounters and days as units, and the times between 180 and 360 s. See plan-seven.md.

    python3 seven.py before     what can be known without a rate of a southern ship: strangers without a turn, made-up turns, number of ships
    python3 seven.py power      made-up ships: how often would the rule hold? Every day of a recorder is one pair, all its pairs are the same
    python3 seven.py score      the readings, once
    python3 seven.py look       no vote: likeness of the stretches, other choices of ships, single whales"""
import csv
import sys
from multiprocessing import Pool

import numpy as np

import between as W
import breaks as B
import new_ships as N
import recount as C

E = C.E
CUT, TIMES, ASKED, WRONG = 3.0, tuple(range(180, 390, 30)), tuple(range(210, 360, 30)), 3.0
MADE = None


class Seven:
    """new whales of all seven places and those heard before them, sorted by encounter"""

    def __init__(self):
        paths = E.INSIDE + E.SOUTH
        R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in paths])
        cases, lag = E.cases(R), W.lags_of_whales(paths)
        u = E.encounters(cases, R)
        order = np.argsort(u, kind="stable")
        cases, lag, u = [cases[i] for i in order], lag[order], np.unique(u[order], return_inverse=True)[1]
        most = max(len(c[3]) for c in cases)
        pad = lambda k, fill: np.array([[h[k] for h in c[3]] + [fill] * (most - len(c[3])) for c in cases], float)
        self.cos, self.rate, self.err = pad(0, 0.0), pad(1, 0.0), pad(2, 1.0)
        self.weight = np.array([len(c[3]) for c in cases]) ** -0.5
        self.new, self.u = np.array([c[2] for c in cases]), u
        self.rec = np.unique([f"{c[0]} {c[1]}" for c in cases], return_inverse=True)[1]
        self.first, self.size = np.searchsorted(u, np.arange(u.max() + 1)), np.bincount(u)
        site = np.array([cases[i][0] for i in self.first])
        self.gulf = np.array([c[0].startswith("aeon") for c in cases])
        self.others = [o if len(o) else np.delete(np.arange(len(site)), e) for e in range(len(site)) for o in [np.flatnonzero((site == site[e]) & (np.arange(len(site)) != e))]]
        near = np.clip(np.round(np.bincount(self.rec, lag) / np.bincount(self.rec) / 30) * 30, 180, 360).astype(int)
        self.lag, self.near = lag, near
        self.rec_gulf = np.bincount(self.rec, self.gulf) > 0

    def like(self, j, before, after, keep):
        z = lambda x, e: np.clip(x / e, -CUT, CUT)
        a = z(self.new[:, 0] + after / 60, self.new[:, 1])
        h = self.cos[j] * z(self.rate[j] + before[..., None] / 60, self.err[j])
        w = self.weight[j] * keep
        return (a * h.sum(-1) * w).sum(1) / (abs(a) * abs(h).sum(-1) * w).sum(1)

    def real(self, keep):
        n = len(self.u)
        return self.like(np.arange(n)[None], np.zeros((1, n)), np.zeros((1, n)), keep)[0]

    def strangers(self, n, rng):
        """each encounter gets the hunters of one other encounter, of the same place if there is one"""
        f = np.stack([o[rng.integers(len(o), size=n)] for o in self.others], 1)[:, self.u]
        return self.first[f] + (rng.random(f.shape) * self.size[f]).astype(int)

    def share(self, turns, n, rng, keep):
        """turns(rng, n): degrees a minute for hunters and new whale, (tries, recordings) each"""
        before, after = turns(rng, n)
        x = self.like(self.strangers(n, rng), before[:, self.rec], after[:, self.rec], keep)
        return (x >= self.real(keep)).mean(), x.mean()


def ships(every=False):
    """stretches at every half minute. gulf: those of plan.md, new and first. south: the recorders of #3294 and its rule for wrong sounds, or every recorder with ships"""
    south = sorted({r["recorder"] for r in csv.DictReader(open(N.HERE.parent / "recorder-turns" / "stretches.csv"))})
    if every:
        south = sorted(k for k, v in B.D.passages(N.GULF.parent).items() if len({p[0] for p in v}) >= 3)
    jobs = [(f, n) for f in ("ours", "all") for n in sorted(B.D.passages(N.GULF / f))] + [("south", n) for n in south]
    with Pool(4) as pool:
        got = dict(zip(jobs, pool.map(B.fitted, jobs, chunksize=1)))
    used = N.recordings(N.GULF / "all")
    gulf = [p for (f, _), P in got.items() if f != "south" for p in P if f == "all" or p[:2] not in used]
    far = [p for (f, _), P in got.items() if f == "south" for p in P]
    return B.cut(gulf, every=30), [r for r in B.cut(far, every=30) if abs(r["left_over"]) < WRONG]


def by_day(rows):
    """pairs for each time, with the recorder and day of each"""
    at = {(r["recorder"], r["recording"], r["ship"], r["from_s"]): r["left_over"] for r in rows if r["by_wrong_place"] < 0.2}
    out = {}
    for g in TIMES:
        two = [(f"{k[0]} {k[1][:8]}", v, at[(*k[:3], k[3] + g)]) for k, v in at.items() if (*k[:3], k[3] + g) in at]
        out[g] = np.array([p[0] for p in two]), np.array([p[1:] for p in two]).reshape(-1, 2)
    return out


def again(P, rng):
    """whole days of a recorder drawn with repeats, the same days for all times"""
    days = np.unique(np.concatenate([d for d, _ in P.values()]))
    n = dict(zip(days, np.bincount(rng.integers(len(days), size=len(days)), minlength=len(days))))
    return {g: (np.repeat(d, [n[x] for x in d]), np.repeat(V, [n[x] for x in d], 0)) for g, (d, V) in P.items()}


def turning(S, gulf, south, time=None):
    """each recording gets two stretches of one ship of its own region, as far apart as its hunters and its new whale, or all of them time s apart"""
    near = S.near if time is None else np.full(len(S.near), time)

    def turns(rng, n):
        out = np.zeros((2, n, len(near)))
        for P, here in ((gulf, S.rec_gulf), (south, ~S.rec_gulf)):
            for g in np.unique(near[here]):
                k = np.flatnonzero(here & (near == g))
                V = P[g][1]
                out[:, :, k] = np.moveaxis(V[rng.integers(len(V), size=(n, len(k)))], -1, 0)
        return out
    return turns


def made(S, sd, rho):
    def turns(rng, n):
        a, b = rng.normal(size=(2, n, len(S.near)))
        return sd * a, sd * (rho * a + np.sqrt(1 - rho * rho) * b)
    return turns


def groups(S):
    return ("all 154 whales", np.ones(len(S.u))), ("Gulf of Maine, 83", S.gulf * 1.0), ("south of it, 71", ~S.gulf * 1.0)


def rule(S, gulf, south, keep, rng, tries=20000, draws=400, few=1000):
    """for each whale's own time and for each time of the rule: share, mean likeness of strangers, 95% of the draws of days"""
    out = {}
    for time in (None, *TIMES):
        a, m = S.share(turning(S, gulf, south, time), tries, rng, keep)
        x = [S.share(turning(S, again(gulf, rng), again(south, rng), time), few, rng, keep)[0] for _ in range(draws)]
        out[time] = a, m, np.percentile(x, 95)
    return out


def verdict(out):
    asked = [out[None], *(out[g] for g in ASKED)]
    if out[None][0] >= 0.05:
        return "A TURN STAYS POSSIBLE"
    return "A TURN ALONE DOES NOT MAKE IT" if all(a < 0.05 and d < 0.10 for a, _, d in asked) else "OPEN"


def alike(p, rng):
    """likeness of the two stretches, with the days drawn again"""
    days, k = np.unique(p[0], return_inverse=True)
    a, b, c = (np.bincount(k, x) for x in (p[1][:, 0] * p[1][:, 1], p[1][:, 0] ** 2, p[1][:, 1] ** 2))
    j = rng.integers(len(days), size=(4000, len(days)))
    lo, hi = np.percentile(a[j].sum(1) / np.sqrt(b[j].sum(1) * c[j].sum(1)), [2.5, 97.5])
    return f"{a.sum() / np.sqrt(b.sum() * c.sum()):+.2f} ({lo:+.2f} to {hi:+.2f})"


def line(name, S, P, keep, rng):
    out = rule(S, *P, keep, rng, 20000, 100)
    print(f"    {name:34s} " + ", ".join(f"{'own time' if g is None else f'{g} s'} {out[g][0]:.1%} ({out[g][2]:.1%})" for g in (None, *TIMES)), flush=True)


def look(S, P):
    rng = np.random.default_rng(90)
    for name, p in zip(("Gulf", "south"), P):
        print(f"ships, {name}, likeness of two stretches: " + ", ".join(f"{g} s {alike(v, rng)}" for g, v in p.items()))
    near = by_day([r for r in ROWS[1] if r["recorder"][:3] in ("VAC", "HAT", "JAX", "CHB")])
    wide = by_day(ships(True)[1])
    single = Seven()
    single.strangers = lambda n, rng: np.stack([o[rng.integers(len(o), size=n)] for o in ONE], 1)
    ONE = [np.flatnonzero(np.isin(S.u, S.others[e])) for e in S.u]
    print("share of strangers as high as the whales, in brackets 95% of the draws of days")
    for name, keep in groups(S)[:2]:
        print(f"  {name}")
        line("as planned", S, P, keep, rng)
        line("single whales swapped", single, P, keep, rng)
        if keep.all():
            line("southern ships of the four places", S, (P[0], near), keep, rng)
            line("every southern recorder with ships", S, (P[0], wide), keep, rng)


def world(job):
    """days as many as the real ones, with rates of #3294 tied by a normal copula, the same pair for the whole day"""
    rho, seed, counts, rates = job
    rng, P = np.random.default_rng(seed), []
    for c in counts:
        days = sorted({d for ds in c.values() for d in ds})
        x = rng.normal(size=(len(days), 2))
        x[:, 1] = rho * x[:, 0] + np.sqrt(1 - rho ** 2) * x[:, 1]
        V = np.quantile(rates[rng.integers(len(rates), size=len(rates))], x.argsort(0).argsort(0) / (len(days) - 1))
        at = dict(zip(days, V))
        P.append({g: (np.array(ds), np.array([at[d] for d in ds])) for g, ds in c.items()})
    return [verdict(rule(MADE, *P, keep, rng, 1500, 40, 300)) for _, keep in groups(MADE)[:2]]


def ready(S):
    global MADE
    MADE = S


def power(S, P):
    rates = np.array([float(r["left_over"]) for r in csv.DictReader(open(N.HERE.parent / "recorder-turns" / "stretches.csv")) if float(r["by_wrong_place"]) < 0.2 and abs(float(r["left_over"])) < WRONG])
    counts = [{g: list(d) for g, (d, _) in p.items()} for p in P]
    print(f"rates of {len(rates)} published stretches of #3294, root mean square {np.sqrt((rates ** 2).mean()):.2f}. 60 made-up sets for each line")
    with Pool(4, ready, (S,)) as pool:
        for rho in (0, 0.25, 0.5, 0.75):
            x = np.array(pool.map(world, [(rho, s, counts, rates) for s in range(60)], chunksize=5))
            print(f"alike by {rho:.2f}: " + "; ".join(f"{name}: " + ", ".join(f"{v} {(x[:, i] == v).mean():.0%}" for v in ("A TURN ALONE DOES NOT MAKE IT", "OPEN", "A TURN STAYS POSSIBLE")) for i, (name, _) in enumerate(groups(S)[:2])), flush=True)


def scored(job):
    i, P = job
    name, keep = groups(MADE)[i]
    out = rule(MADE, *P, keep, np.random.default_rng(50 + i))
    lines = [f"{name}: likeness {MADE.real(keep):+.3f}"]
    for time, (a, m, d) in out.items():
        lines.append(f"    {'own time' if time is None else f'{time} s':9s} strangers {m:+.2f}, as high as the whales in {a:.1%}, days drawn again 95% below {d:.1%}")
    lines.append("    BY THE RULE: " + (verdict(out) if i < 2 else "NO VERDICT, too few whales: without any turn already above the limit"))
    return "\n".join(lines)


def before(S):
    print(f"{len(S.u)} new whales in {len(S.size)} encounters. From their hunters to them {np.median(S.lag):.0f} s in the middle, 95% from {np.percentile(S.lag, 2.5):.0f} to {np.percentile(S.lag, 97.5):.0f}, south alone {np.median(S.lag[~S.gulf]):.0f}")
    print("times taken for the recordings:", dict(zip(*map(np.ndarray.tolist, np.unique(S.near, return_counts=True)))))
    for name, keep in groups(S):
        print(f"{name}: likeness {S.real(keep):+.3f}. As high as the whales in, whole encounters swapped:")
        rng = np.random.default_rng(1)
        print(f"    no turn {S.share(made(S, 0, 0), 20000, rng, keep)[0]:.1%}")
        for sd in (0.55, 0.7):
            print(f"    turns of {sd} degrees a minute, alike by " + ", ".join(f"{rho}: {S.share(made(S, sd, rho), 20000, rng, keep)[0]:.1%}" for rho in (0, 0.25, 0.5, 0.75, 1)))


if __name__ == "__main__":
    S = Seven()
    ROWS = ships()
    P = [by_day(rows) for rows in ROWS]
    if sys.argv[1] == "before":
        before(S)
        for name, p in zip(("Gulf", "south"), P):
            print(f"ships, {name}: " + ", ".join(f"{g} s {len(V)} pairs on {len(np.unique(d))} days" for g, (d, V) in p.items()))
    elif sys.argv[1] == "power":
        power(S, P)
    elif sys.argv[1] == "look":
        look(S, P)
    elif sys.argv[1] == "score":
        with Pool(3, ready, (S,)) as pool:
            for text in pool.imap(scored, [(i, P) for i in range(3)]):
                print(text, flush=True)
