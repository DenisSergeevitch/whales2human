"""How many runs of dates with whales in company does the course test of ../adeon/far.py need? From the pairs of our earlier seasons, before any sound of the box arrays.

    python3 runs_needed.py            # runs-needed.txt, a minute

A run: dates in a row with pairs at one recorder. n runs are drawn from one earlier group with replacement and scored as in far.py. Four ways to judge the score, see passed().
Wrongly: judged after the drifts of the whales were turned round or not at random, so that they share nothing. A whale keeps its turn through its recordings."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

A = Path(__file__).resolve().parents[1] / "adeon"
sys.path.insert(0, str(A))
import far  # noqa: E402

GROUPS = {}
for season in ("far-first-test", "far-test", "far-development"):
    files = far.read(str(A / f"{season}.csv.gz"))[0]
    for (rec, day), whales in files.items():
        GROUPS.setdefault(day[:3], {})[(season + " " + rec, season + " " + rec.split(".")[0] + " " + day)] = whales   # keeps recorders apart
rng = np.random.default_rng(1)


def chains(files, hours=2.0, degrees=30.0):
    """The same whale is heard in recording after recording. One name for whales of one recorder up to `hours` and `degrees` apart, nearest first, one to one."""
    name, open_ = {}, {}
    for (rec, day), whales in sorted(files.items(), key=lambda f: f[0][0]):
        stamp = rec.split(".")[1]
        t = dt.datetime.strptime(stamp[:15], "%Y%m%dT%H%M%S").timestamp() / 3600
        old = [c for c in open_.get(rec.split(".")[0], []) if t - c[0] <= hours]
        here = [float(w[:, 1].mean()) for w in whales]
        used, free = set(), set(range(len(here)))
        for d, i, k in sorted((abs(float(far.turn(x - c[1]))), i, k) for i, x in enumerate(here) for k, c in enumerate(old)):
            if d <= degrees and i in free and k not in used:
                name[rec, i] = old[k][2]
                free.discard(i), used.add(k)
        for i in free:
            name[rec, i] = (rec, i)
        open_[rec.split(".")[0]] = [c for k, c in enumerate(old) if k not in used] + [(t, x, name[rec, i]) for i, x in enumerate(here)]
    return name


def pairs(files, linked=True):
    """per run of dates: [cos z z of each pair, number of the first whale, of the second]"""
    out, name = {}, chains(files) if linked else {}
    for (rec, day), whales in files.items():
        for i in range(len(whales)):
            for j in range(i):
                _, x = far.pairs({(rec, day): [whales[i], whales[j]]})
                for c, a, b, *_ in x:
                    out.setdefault((day[:-8], dt.date(int(day[-8:-4]), int(day[-4:-2]), int(day[-2:])).toordinal()), []).append((c * a * b, name.get((rec, i), (rec, i)), name.get((rec, j), (rec, j))))
    group, last = [], None
    for k in sorted(out):
        if last is None or k[0] != last[0] or k[1] > last[1] + 1:
            group.append([])
        group[-1] += out[k]
        last = k
    done = []
    for g in group:
        who = {w: n for n, w in enumerate(sorted({w for p in g for w in p[1:]}))}
        done.append((np.array([p[0] for p in g]), np.array([who[p[1]] for p in g]), np.array([who[p[2]] for p in g]), len(who)))
    return done


def turned(g, n):
    """n sums of a run with the drift of every whale turned round or not at random"""
    y, a, b, w = g
    s = rng.choice([-1.0, 1.0], (n, w))
    return (s[:, a] * s[:, b]) @ y


def passed(R, single, n, shared, tries=1000, reps=1000):
    """How often is each way of judging passed: whales turned as the same whale through all its recordings, whales turned recording by recording,
    whole runs turned, and the lower end of the interval from drawing runs again above 0. Without anything shared, linked whales are turned first."""
    pool, loose = [turned(g, 4000) for g in R], [turned(g, 4000) for g in single]
    real, size = np.array([g[0].sum() for g in R]), np.array([abs(g[0]).sum() for g in R])
    ok = np.zeros(4)
    for _ in range(tries):
        k = rng.integers(len(R), size=n)
        x = real[k] if shared else np.array([pool[i][rng.integers(4000)] for i in k])
        for way, p in enumerate((pool, loose)):
            ok[way] += (sum(p[i][rng.integers(4000, size=reps)] for i in k) >= x.sum()).mean() < 0.025
        ok[2] += (rng.choice([-1.0, 1.0], (reps, n)) @ x >= x.sum() - 1e-9).mean() < 0.025
        b = rng.integers(n, size=(reps, n))
        ok[3] += np.percentile(x[b].sum(1) / np.maximum(size[k][b].sum(1), 1e-9), 2.5) > 0
    return ok / tries


if __name__ == "__main__":
    print("found in / wrongly: whales turned with their recordings linked, recording by recording, whole runs turned, interval from drawing runs again")
    for name, sites in (("Cape Hatteras", ["hat"]), ("Virginia canyons", ["vac"]), ("all shallow landers", list(GROUPS))):
        files = {k: v for s in sites for k, v in GROUPS[s].items()}
        R, single = pairs(files), pairs(files, False)
        print(f"{name}: {len(R)} runs of dates, {sum(len(g[0]) for g in R)} pairs of {sum(g[3] for g in R)} whales, {sum(g[3] for g in single)} if every recording has new ones, "
              f"score {sum(g[0].sum() for g in R) / sum(abs(g[0]).sum() for g in R):+.2f}")
        for n in (5, 8, 12, 16, 20, 30, 45):
            a, b = passed(R, single, n, True), passed(R, single, n, False)
            print(f"   {n:2d} runs: " + "   ".join(f"{x:.0%} / {y:.1%}" for x, y in zip(a, b)), flush=True)
