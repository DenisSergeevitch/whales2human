"""After the score, no vote. If a recorder turns, the heard drift of a whale has that turn in it already, and seven.py puts another one on top.
Here the whales' own part is made smaller until own part and turn together are as large (root mean square) as what was heard. See the outcome of plan-seven.md.

    python3 twice.py"""
from multiprocessing import Pool

import numpy as np

import seven as V

E, TIMES, PARTS = V.E, V.TIMES, (0.25, 0.5, 0.75, 1.0)


class Once(V.Seven):
    """as Seven, with the turn counted once. part: how fast recorders turn, against what ships leave over"""

    def __init__(self):
        super().__init__()
        self.whole = self.new.copy(), self.rate.copy()
        self.there = self.err != 1.0
        paths = E.INSIDE + E.SOUTH
        R = E.load([E.HERE.parent / f"{x}.csv.gz" for x in paths])
        cases = E.cases(R)
        self.site = np.array([cases[i][0] for i in np.argsort(E.encounters(cases, R), kind="stable")])

    def real(self, keep):
        now = self.new, self.rate
        self.new, self.rate = self.whole
        x = super().real(keep)
        self.new, self.rate = now
        return x

    def shrink(self, ships, near, part):
        """own part of new whales and hunters, for each region"""
        self.new, self.rate = (x.copy() for x in self.whole)
        out = []
        for P, here in zip(ships, (self.gulf, ~self.gulf)):
            turn = part ** 2 * np.mean([(P[g][1] ** 2).mean(0) for g in near[self.rec[here]]], 0) / 3600
            new, old = (self.whole[0][here, 0] ** 2).mean(), (self.whole[1][here][self.there[here]] ** 2).mean()
            c = np.sqrt(np.clip(1 - turn / [old, new], 0, None))
            self.rate[here] *= c[0]
            self.new[here, 0] *= c[1]
            out.append(c)
        return out


def share(S, ships, time, part, n, rng, keep, once=True, together=False):
    near = S.near if time is None else np.full(len(S.near), time)
    c = S.shrink(ships, near, part if once else 0)
    pairs = V.turning(S, *ships, time)

    def turns(rng, n):
        x = part * pairs(rng, n)
        if together:
            first = np.unique(S.u[np.argsort(S.rec, kind="stable")][np.searchsorted(np.sort(S.rec), np.arange(len(S.near)))], return_index=True, return_inverse=True)
            x = x[:, :, first[1][first[2]]]
        return x
    return *S.share(turns, n, rng, keep), c


def job(what):
    kind, i, arg = what
    name, keep = V.groups(S)[i]
    rng = np.random.default_rng([7, i, TIMES.index(arg) + 1 if arg in TIMES else 0])
    if kind == "rule":
        a, m, c = share(S, P, arg, 1.0, 20000, rng, keep)
        d = [share(S, (V.again(P[0], rng), V.again(P[1], rng)), arg, 1.0, 1000, rng, keep)[0] for _ in range(300)]
        return f"    {'own time' if arg is None else f'{arg} s':9s} strangers {m:+.2f}, as high as the whales in {a:.1%}, days drawn again 95% below {np.percentile(d, 95):.1%}" + (f". Own part of hunters and new whales, Gulf {c[0][0]:.2f} {c[0][1]:.2f}, south {c[1][0]:.2f} {c[1][1]:.2f}" if arg is None else "")
    if kind == "part":
        out = []
        for g in (None, 240, 330):
            d = [share(S, (V.again(P[0], rng), V.again(P[1], rng)), g, arg, 1000, rng, keep)[0] for _ in range(150)]
            out.append(f"{'own time' if g is None else f'{g} s'} {share(S, P, g, arg, 20000, rng, keep)[0]:.1%} ({np.percentile(d, 95):.1%})")
        return f"    turns {arg:.0%} as fast as ships leave over, in brackets 95% of the draws of days: " + ", ".join(out)
    if kind == "ships":
        ships, times = {"southern ships for all whales, as the second plan of the page": ((P[1], P[1]), (180, 360)), "new ships of the Gulf only, as the first plan here": ((NEW, P[1]), (180, 360, None))}[arg]
        out = []
        for g in times:
            for once, part in ((False, 1.0), (True, 1.0), (True, 0.5)):
                a = share(S, ships, g, part, 20000, rng, keep, once)[0]
                d = [share(S, (x, x if ships[0] is ships[1] else P[1]), g, part, 1000, rng, keep, once)[0] for x in (V.again(ships[0], rng) for _ in range(150))]
                out.append(f"{'own time' if g is None else f'{g} s'} counted {'once' if once else 'twice'}{'' if part == 1 else ', half as fast,'} {a:.1%} ({np.percentile(d, 95):.1%})")
        return f"    {arg}, in brackets 95% of the draws of days: " + ", ".join(out)
    if kind == "together":
        return "    one turn for a whole encounter, own time: " + ", ".join(f"{t} {share(S, P, None, 1.0, 20000, rng, keep, o, True)[0]:.1%}" for t, o in (("counted twice", False), ("once", True)))
    if kind == "seeds":
        x = [np.percentile([share(S, (V.again(P[0], r), V.again(P[1], r)), 330, 1.0, 1000, r, keep, False)[0] for _ in range(400)], 95) for r in [np.random.default_rng([8, arg, i])]]
        return f"    counted twice, 330 s, other seed {arg}: days drawn again 95% below {x[0]:.1%}"
    left = keep * (S.site != arg)
    none = {g: (d, v * 0) for g, (d, v) in P[0].items()}, {g: (d, v * 0) for g, (d, v) in P[1].items()}
    return f"    without {arg}, {int((left > 0).sum())} whales: likeness {S.real(left):+.2f}, own time counted twice {share(S, P, None, 1.0, 20000, rng, left, False)[0]:.1%}, once {share(S, P, None, 1.0, 20000, rng, left)[0]:.1%}, no turn {share(S, none, None, 1.0, 20000, rng, left)[0]:.1%}"


def ready(s, p, new):
    global S, P, NEW
    S, P, NEW = s, p, new


if __name__ == "__main__":
    s, rows = Once(), V.ships()
    p, used = [V.by_day(x) for x in rows], V.N.recordings(V.N.GULF / "all")
    new = V.by_day([x for x in rows[0] if (x["recorder"], x["recording"]) not in used])
    asked = []
    for i in (0, 1):
        asked += [("name", i, None)] + [("rule", i, g) for g in (None, *TIMES)] + [("part", i, f) for f in PARTS] + [("together", i, None)]
        asked += [("without", i, x) for x in (("aeon4-job", "vac") if i == 0 else ("aeon4-job",))]
    asked += [("ships", 0, "southern ships for all whales, as the second plan of the page"), ("ships", 1, "new ships of the Gulf only, as the first plan here")]
    asked += [("seeds", 1, k) for k in range(4)]
    with Pool(4, ready, (s, p, new)) as pool:
        got = [None if a[0] == "name" else pool.apply_async(job, (a,)) for a in asked]
        print("new ships of the Gulf: " + ", ".join(f"{g} s {len(v)} pairs" for g, (d, v) in new.items()))
        for a, g in zip(asked, got):
            print(V.groups(s)[a[1]][0] + ", the turn counted once" if g is None else g.get(), flush=True)
