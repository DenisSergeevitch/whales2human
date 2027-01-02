#!/usr/bin/env python3
"""Can another whale's clicks fill a real pause of a listener, so that aside.py takes a silence for a step aside? No vote. The rules are in plan.md, "Silent, or gone to the side".
aside.py plants a silence by taking every click of the listener's track away. If the tables gave a neighbour's clicks to that track, these go too. Here they stay:
only the clicks within 3 degrees of the listener go, and every other click of its track counts as a neighbour's. Moved moments only.

  neighbour.py FOLDER       FOLDER is that of answer.py fetch. Needs numpy and scipy. Half a minute with six processes, --jobs 2 for fewer
"""
import copy, importlib.util, multiprocessing, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("aside", HERE / "aside.py")
S = importlib.util.module_from_spec(spec)
sys.modules["aside"] = S
spec.loader.exec_module(S)
A, PLANTS = S.A, ("all clicks of the track go, as in aside.py", "only those within 3 degrees go")


def plant(job):
    """At each move the listeners, those that seem silent in each way as it is and with either silence planted, and how many have clicks of their track farther than 3 degrees off"""
    r, moves, seed = job
    out, far, (t, v, l) = np.zeros((S.SOME, 1 + len(PLANTS), len(S.WAYS), 2)), 0, r.clicks
    for n, move in enumerate(moves[:S.SOME]):
        rng = np.random.default_rng((seed, n))
        for i, a, g, m, *_ in r.look(move):
            z = a + r.long[i]
            on = a + min(A.LATE * np.exp(A.SPREAD * rng.normal()), A.LAST)
            off = on + np.exp(rng.uniform(np.log(4), np.log(30)))
            rng.uniform(*S.TURN), rng.choice([-1, 1])                                       # the same draws as in aside.py, so the same silences
            chosen, near = rng.random() < S.SHARE, v @ g > A.COS3
            known, its = r.whale[(t >= a - A.BEFORE) & (t < a) & near & (r.whale >= 0)], near.copy()
            if len(known):
                its |= r.whale == np.bincount(known).argmax()
            far += (its & ~near & (t >= a) & (t <= z + A.AFTER + A.LONG)).any()
            for k, way in enumerate(S.WAYS):
                out[n, :, k, 0] += 1
                out[n, 0, k, 1] += S.silence(r, way, r.clicks, g, m, a, z) > 0
                for p, go in enumerate((its, near), 1):
                    lost = chosen & go & (t >= on) & (t <= off)
                    quiet = copy.copy(r)
                    quiet.whale = r.whale[~lost]
                    out[n, p, k, 1] += S.silence(quiet, way, (t[~lost], v[~lost], l[~lost]), g, m, a, z) > 0
    return out, far


def main():
    words = sys.argv[1:]
    jobs = int(words.pop(words.index("--jobs") + 1)) if "--jobs" in words[:-1] else A.JOBS
    words = [w for w in words if w != "--jobs"]
    if len(words) != 1 or words[0].startswith("-"):
        return print(__doc__)
    data = S.load(pathlib.Path(words[0]))
    for r in data:
        r.sealed = True
    moves = A.draw(data, True)
    with multiprocessing.Pool(jobs) as pool:
        got, far = (sum(x) for x in zip(*pool.map(plant, [(r, m[1:], k) for k, (r, m) in enumerate(zip(data, moves))], chunksize=1)))
    n = got[:, 0, 0, 0]
    print(f"{n.sum():.0f} listeners at {S.SOME} moves of each recording. {far / n.sum():.1%} have clicks of their own track farther than 3 degrees off after the coda\n")
    x = got[..., 1] / n[:, None, None] - got[:, 0, :, 1].sum(0) / n.sum()
    for p, words in enumerate(PLANTS, 1):
        up = [f"{100 * (got[:, p, k, 1] - got[:, 0, k, 1]).sum() / n.sum():+.2f}" for k in range(len(S.WAYS))]
        read = [dict(zip(S.WAYS, y)) for y in x[:, p] if y[0] >= 2.5 * x[:, 0, 0].std()]
        both = [[S.stays(y, way) for way in S.KEEPS] for y in read]
        print(f"{S.SHARE:.0%} of the listeners fall silent, {words}\n  points more: {up[0]} within 3 degrees, {up[1]} with the track, {up[2]} within 10 degrees")
        print(f"  a change is seen at {len(read)} of {S.SOME} moves. It stays in both ways at {sum(map(all, both))}, with the track only at {both.count([True, False])}, within 10 degrees only at {both.count([False, True])}, in neither at {both.count([False, False])}")


if __name__ == "__main__":
    main()
