"""After the scores, no vote. Proposed by @sergey-nechaev on #3667, who does the same for T-3294 in #3680. This program is our own.

Made-up seasons in which whales share nothing but a turn of the recorder. How often does the test deny that turn, that is, find a share below 5%? It should be 5%.
Each new whale gets the hunters of one other encounter, and each recording one turn. The test is then told the size of the turn, as ours is told that of the ships.
Sizes: as fast as ships leave over and half as fast, where the whales' own part is made smaller as in twice.py, and 1 degree a minute on top of all that was heard,
because in the Gulf that much does not fit into it.

    python3 made_up.py"""
import copy
from multiprocessing import Pool

import numpy as np

import how_much as H
import seven as V
import twice as O

SIZES = ("as fast as ships leave over", "half as fast", "1 degree a minute")
WORLDS, TRIES = {"rms": 2000, "seen": 600}, 1000


def scaled(s, ships, to):
    """pairs of stretches made as large as to degrees a minute, root mean square at the times of the recordings"""
    out = []
    for P, here in zip(ships, (s.gulf, ~s.gulf)):
        size = np.mean([(P[g][1] ** 2).mean() for g in s.near[s.rec[here]]]) ** 0.5
        out.append({g: (d, v * to / size) for g, (d, v) in P.items()})
    return out


def world(s, ships, fits, rng):
    s.shrink(ships, s.near, 1.0 if fits else 0.0)
    j = s.strangers(1, rng)[0]
    before, after = (x[0][s.rec] / 60 for x in V.turning(s, *ships)(rng, 1))
    w = copy.copy(s)
    w.cos, w.err, w.weight, w.there = s.cos[j], s.err[j], s.weight[j], s.there[j]
    new = s.new.copy()
    new[:, 0] += after
    w.whole = new, np.where(w.there, s.rate[j] + before[:, None], 0.0)
    return w


def job(what):
    way, size, seed = what
    s, ships = {"rms": RMS, "seen": SEEN}[way], SHIPS[size]
    rng = np.random.default_rng([31, SIZES.index(size), seed])
    w = world(s, ships, size != SIZES[2], rng)
    return [O.share(w, ships, None, 1.0, TRIES, rng, keep, once)[0] for _, keep in V.groups(s)[:2] for once in (False, True)]


def ready(*x):
    global RMS, SEEN, SHIPS
    RMS, SEEN, SHIPS = x


if __name__ == "__main__":
    p = [V.by_day(rows) for rows in V.ships()]
    rms, seen = O.Once(), H.Seen()
    ships = {SIZES[0]: p, SIZES[1]: [{g: (d, v / 2) for g, (d, v) in P.items()} for P in p], SIZES[2]: scaled(rms, p, 1.0)}
    asked = [(way, size, k) for way in WORLDS for size in SIZES for k in range(WORLDS[way])]
    with Pool(4, ready, (rms, seen, ships)) as pool:
        got = dict(zip(asked, pool.map(job, asked, chunksize=20)))
    for way, text in (("rms", "own part made smaller by root mean square, as in twice.py"), ("seen", "in the units of the likeness, as in how_much.py")):
        print(f"{text}. {WORLDS[way]} made-up seasons for each size")
        for size in SIZES:
            x = np.array([got[way, size, k] for k in range(WORLDS[way])])
            for i, (name, keep) in enumerate(V.groups(rms)[:2]):
                old, new = x[:, 2 * i], x[:, 2 * i + 1]
                line = f"    turn {size}, {name}: denied with the turn counted twice in {(old < 0.05).mean():.1%}, counted once in {(new < 0.05).mean():.1%}"
                if size != SIZES[2]:
                    ours = O.share({"rms": rms, "seen": seen}[way], ships[size], None, 1.0, 20000, np.random.default_rng(32), keep)[0]
                    line += f". The real whales have {ours:.1%} counted once, as low in {(new <= ours).mean():.1%} of the seasons"
                print(line, flush=True)
