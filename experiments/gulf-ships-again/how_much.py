"""After the scores, no vote. How much does the correction of twice.py hang on the size of the turn, on the way the whales' own part is made smaller, and on the units?

    python3 how_much.py"""
import sys
from multiprocessing import Pool

import numpy as np

import seven as V
import twice as O

sys.path.insert(0, str(V.N.HERE.parent / "newcomer-course"))
import turns_on as T                                     # noqa: E402

ASKED, GRID = (None, *V.ASKED), np.linspace(0, 1, 41)


class Seen(O.Once):
    """own part and turn together are as large as what was heard in the units of the likeness: drift over error, cut at 3"""

    def shrink(self, ships, near, part):
        self.new, self.rate = (x.copy() for x in self.whole)
        rng, out = np.random.default_rng(5), []
        for P, here in zip(ships, (self.gulf, ~self.gulf)):
            turn = np.stack([part * P[g][1][rng.integers(len(P[g][1]), size=60)] / 60 for g in near[self.rec[here]]])
            there = self.there[here]
            old = self.whole[1][here][there], self.err[here][there], turn[np.nonzero(there)[0], :, 0]
            new = self.whole[0][here, 0], self.whole[0][here, 1], turn[:, :, 1]
            c = []
            for x, e, r in (old, new):
                size = np.array([np.minimum(abs(k * x[:, None] + r) / e[:, None], V.CUT).mean() for k in GRID])
                fits = np.flatnonzero(size <= np.minimum(abs(x) / e, V.CUT).mean())
                c.append(GRID[fits[-1]] if len(fits) else 0.0)
            self.rate[here] *= c[0]
            self.new[here, 0] *= c[1]
            out.append(c)
        return out


class Single(O.Once):
    """single whales swapped, as in turns_on.py"""

    def strangers(self, n, rng):
        return np.stack([o[rng.integers(len(o), size=n)] for o in self.ones], 1)


def draws(s, ships, time, part, rng, keep, once=True, n=400, few=1000):
    a = O.share(s, ships, time, part, 20000, rng, keep, once)[0]
    d = []
    for _ in range(n):
        x = V.again(ships[0], rng)
        d.append(O.share(s, (x, x if ships[0] is ships[1] else V.again(ships[1], rng)), time, part, few, rng, keep, once)[0])
    return a, np.percentile(d, 95)


def job(what):
    kind, i, part, time = what
    rng = np.random.default_rng([11, i, int(part * 4), 0 if time is None else time])
    keep = V.groups(RMS)[i][1]
    if kind == "own units":
        S = {time: T.neighbours(V.N.HERE.parent / "recorder-turns" / "stretches.csv", time)}
        return [draws(ONE, (S, S), time, p, rng, keep, o, 1000) for o, p in ((False, 1.0), (True, 1.0), (True, 0.5))]
    return draws({"rms": RMS, "seen": SEEN}[kind], P, time, part, rng, keep)


def fits(s, p, rng, n=2000):
    """the fastest turn that leaves room for nothing but errors of measuring, as a part of what ships leave over. Encounters and days of ships drawn again"""
    ships, near = p[0], s.near[s.rec[s.gulf]]
    u = np.unique(s.u[s.gulf], return_inverse=True)[1]
    there, k = s.there[s.gulf], []
    old = [np.bincount(u, (x[s.gulf] ** 2 * there).sum(1)) for x in (s.whole[1], s.err)] + [np.bincount(u, there.sum(1))]
    new = [np.bincount(u, s.whole[0][s.gulf, j] ** 2) for j in (0, 1)] + [np.bincount(u)]
    for role, (h, e, m) in enumerate((old, new)):
        size = lambda j, V_: (np.clip(h[j].sum(-1) - e[j].sum(-1), 0, None) / m[j].sum(-1) * 3600 / np.mean([(V_[g][1][:, role] ** 2).mean() for g in near])) ** 0.5
        got = [size(rng.integers(len(m), size=len(m)), V.again(ships, rng)) for _ in range(n)]
        k.append((60 * (h.sum() / m.sum()) ** 0.5, 60 * (e.sum() / m.sum()) ** 0.5, np.mean([(ships[g][1][:, role] ** 2).mean() for g in near]) ** 0.5, size(np.arange(len(m)), ships), *np.percentile(got, [2.5, 97.5])))
    return k


def ready(*x):
    global RMS, SEEN, ONE, P
    RMS, SEEN, ONE, P = x


if __name__ == "__main__":
    p = [V.by_day(rows) for rows in V.ships()]
    rms, seen, one = O.Once(), Seen(), Single()
    one.ones = [np.flatnonzero(np.isin(one.u, one.others[e])) for e in one.u]
    for who, (h, e, r, k, lo, hi) in zip(("hunters", "new whales"), fits(rms, p, np.random.default_rng(3))):
        print(f"Gulf, {who}: heard {h:.2f} degrees a minute, error of measuring {e:.2f}, ships leave over {r:.2f}. A turn fits up to {k:.2f} times that ({lo:.2f} to {hi:.2f})")
    asked = [("own units", 0, 1.0, t) for t in T.LAGS] + [(kind, i, part, t) for kind in ("rms", "seen") for part in (0.5, 1.0) if (kind, part) != ("rms", 1.0) for i in (0, 1) for t in ASKED]
    with Pool(4, ready, (rms, seen, one, p)) as pool:
        got = dict(zip(asked, pool.map(job, asked, chunksize=1)))
    print("plan-turns-on.md with its own ships, single whales swapped and passages drawn again. Its limits: 2.5% (5%)")
    for t in T.LAGS:
        print(f"    {t} s: " + ", ".join(f"{n} {a:.1%} ({d:.1%})" for n, (a, d) in zip(("counted twice", "once", "once and half as fast"), got["own units", 0, 1.0, t])))
    for kind, text in (("rms", "own part and turn as large as heard, root mean square"), ("seen", "the same in the units of the likeness")):
        for part in (0.5, 1.0):
            for i, (name, _) in enumerate(V.groups(rms)[:2]):
                if (kind, i, part, None) in got:
                    print(f"{text}, turns {'as fast as ships leave over' if part == 1 else 'half as fast'}, {name}: " + ", ".join(f"{'own time' if t is None else f'{t} s'} {a:.1%} ({d:.1%})" for t in ASKED for a, d in (got[kind, i, part, t],)))
