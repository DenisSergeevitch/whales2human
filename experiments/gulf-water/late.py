"""How fast are the whales that are near a recorder inside the Gulf? Range from sounds that come late and from higher up. See plan-near.md

    python3 late.py WORK [WORK ...]                 WORK/far.pkl and WORK/clicks of ../aeon, one folder for each recorder
    python3 late.py --as-scored WORK [WORK ...]     the first score, with the frames as far.py had fitted them

Two straight paths lead to the same whale, one directly, one by the surface: r = c * delay / (1 / cos(high) - 1 / cos(low)). This needs neither the depth
of the whale nor that of the sea, and it holds for echoes that have been at the floor as well."""
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
sys.path.insert(0, str(HERE.parent / "aeon"))
import far as F                                                                       # noqa: E402
import lander                                                                         # noqa: E402
from carry import rate                                                                # noqa: E402

C = 1482.0                                                     # m/s, middle of the year in the model of the Gulf
LAG, HIGHER, TOP, LOW = (0.012, 0.40), 6.0, 60.0, 8.0          # delay, s; higher than the first sound, highest, first sound at most so high, degrees
QUIET, SAME, CLOSE, ALIKE, WITHIN = 0.20, 0.002, 5.0, 2, 20.0  # a click begins after so much quiet, s; an echo comes back ALIKE times with the same delay and height within so many seconds
UP, BUILT, HOLD, BENT = 0.50, 0.49, 0.02, 0.30                 # arms of the frame, m; how firmly the level ones are held near it; a fitted frame that differs by more is bent
LEAST, SHARE, SPREAD = 10, 0.05, 0.7                           # sounds of a whale, share of its clicks, middle half of the logarithm of its ranges
ELSEWHERE, FAST = 0.46, 0.80                                   # speed across the line of sight, m/s: half of @lemonleks's 368 whales are slower; the plan calls this fast


def frame(arms):
    """what lander.fit_array should find for three arms at right angles that meet at the third hydrophone"""
    at = np.zeros((4, 3))
    at[[0, 1, 3], [0, 1, 2]] = arms
    return np.linalg.inv(lander.PINV @ np.array([at[j] - at[i] for i, j in lander.PAIRS]) * lander.C / C)


def loud(path):
    with np.load(path) as z:
        d = z["d"]
    d = d[(d[:, 6] < 0.2) & (d[:, 7] > 0.65) & (d[:, 1] > 18) & (d[:, 8] < 4.2)]
    return d[:200, 2:5].astype(float) if len(d) >= 15 else np.zeros((0, 3))


def as_built(x):
    """the upright arm as it was built, the two level ones by the loud clicks, the vertical by the plane of far whales"""
    a = (x @ frame([BUILT] * 3).T) ** 2
    b, a, w = 1 - a[:, 0] * (BUILT / UP) ** 2, a[:, 1:], np.ones(len(a))
    for _ in range(50):
        q = np.linalg.solve((w[:, None] * a).T @ a / len(a) + np.eye(2) * HOLD ** 2, (w[:, None] * a).T @ b / len(a) + HOLD ** 2)
        w = 1 / (1 + ((a @ q - b) / 0.06) ** 2)
    arms = np.r_[UP, BUILT / np.sqrt(q)]
    u = x @ frame(arms).T
    n = np.linalg.norm(u, axis=1)
    good = abs(n - 1) < 0.08
    u, w = u[good] / n[good, None], np.ones(good.sum())
    for _ in range(60):
        up = np.linalg.eigh((u * w[:, None]).T @ u)[1][:, 0]
        w = 1 / (1 + ((u @ up) / 0.06) ** 2)
    return dict(T=frame(arms), up=up), arms, good.mean()


def track(a):
    path, cal = a
    with np.load(path) as z:
        d, sec = z["d"], len(z["noise"])
    return path.stem, F.tracks(d, cal, max(sec, 300)) if 60 <= len(d) <= 40000 else []


def sounds(d, cal, w, sign):
    d, u = lander.directions(d, cal, 11.8)
    t = d[:, 0].astype(float)
    az, el = lander.azel(u, cal["up"])
    el = sign * el
    side = abs(F.turn(az - np.interp(t, w[:, 0], w[:, 1]))) * np.cos(np.radians(el))
    m = np.flatnonzero((side < F.HALF + 1) & (t >= w[0, 0] - 30) & (t <= w[-1, 0] + 30))
    t, el, out = t[m], el[m], []
    if len(t) < 2:
        return np.zeros((0, 4)), len(t)
    first = np.flatnonzero(np.r_[True, np.diff(t) > QUIET])
    for a, b in zip(first, np.r_[first[1:], len(t)]):
        j = np.arange(a + 1, b)
        j = j[(t[j] - t[a] > LAG[0]) & (t[j] - t[a] < LAG[1]) & (el[j] - el[a] > HIGHER) & (el[j] > HIGHER) & (el[j] < TOP) & (abs(el[a]) < LOW)]
        out += [(t[a], t[i] - t[a], el[a], el[i]) for i in j]
    return np.array(out).reshape(-1, 4), len(first)


def place(d, cal, w, sign):
    """range in m, or nan"""
    x, n = sounds(d, cal, w, sign)
    if len(x) < LEAST:
        return np.nan
    again = (abs(x[:, 0][:, None] - x[:, 0]) < WITHIN) & (abs(x[:, 1][:, None] - x[:, 1]) < SAME) & (abs(x[:, 3][:, None] - x[:, 3]) < CLOSE)
    x = x[again.sum(1) > ALIKE]
    if len(x) < max(LEAST, SHARE * n):
        return np.nan
    r = C * x[:, 1] / (1 / np.cos(np.radians(x[:, 3])) - 1 / np.cos(np.radians(x[:, 2].clip(0))))
    q = np.percentile(np.log(r), [25, 50, 75])
    return float(np.exp(q[1])) if q[2] - q[0] < SPREAD else np.nan


def job(a):
    work, key, cal, whales = a
    with np.load(f"{work}/clicks/{key[0]}.npz") as z:
        d = z["d"]
    return [(key[0], *rate(w), place(d, cal, w, 1), place(d, cal, w, -1)) for w in whales if len(w) >= 4]


def runs(days):
    """number of the run of dates a day belongs to"""
    u = np.unique(days)
    return np.searchsorted(u[np.r_[True, np.diff(u) > 1]], days, side="right") - 1


def say(name, rows, rng):
    r, v = rows[:, 2], np.radians(rows[:, 1]) / 60 * rows[:, 2]
    unit = np.unique(rows[:, 0], return_inverse=True)[1]
    line = f"{name}: {len(rows)} whales in {unit.max() + 1 if len(rows) else 0} runs of dates"
    if len(rows) < 5:
        return print(line)
    n, draw = unit.max() + 1, []
    parts = [v[unit == k] for k in range(n)]
    for _ in range(4000):
        draw.append(np.median(np.concatenate([parts[k] for k in rng.integers(n, size=n)])))
    lo, hi = np.percentile(draw, [2.5, 97.5])
    print(f"{line}, range {np.median(r):.0f} m (middle half {np.percentile(r, 25):.0f} to {np.percentile(r, 75):.0f}), speed across the line of sight, middle {np.median(v):.2f} m/s ({lo:.2f} to {hi:.2f}), quarters {np.percentile(v, 25):.2f} and {np.percentile(v, 75):.2f}")
    return lo, hi


if __name__ == "__main__":
    rng, kept, total, first = np.random.default_rng(0), {}, 0, "--as-scored" in sys.argv
    for w in [a for a in sys.argv[1:] if not a.startswith("--")]:
        P = pickle.load(open(f"{w}/far.pkl", "rb"))
        cal, found = P["cal"], P["found"][0]
        paths, m, known = sorted(Path(w, "clicks").glob("*.npz")), cal["T"].T @ cal["T"], frame([UP, BUILT, BUILT])
        with Pool(4) as p:
            if not first and not np.abs(m - known.T @ known).max() < BENT:
                cal, arms, good = as_built(np.concatenate(p.map(loud, paths, chunksize=32)))
                found = {(k,): v for k, v in p.imap(track, [(q, cal) for q in paths], chunksize=8) if v}
                print(f"{Path(w).name}: fitted frame bent. As built: arms {', '.join(f'{100 * x:.1f}' for x in arms)} cm, {good:.0%} of loud clicks fit it")
            rows = [x for y in p.imap_unordered(job, [(w, k, cal, v) for k, v in found.items()], chunksize=8) for x in y]
        up, down = (np.isfinite([x[k] for x in rows]).sum() for k in (3, 4))
        k = 3 if up >= down else 4                               # far.py does not know which side is up
        use = 3 * min(up, down) <= max(up, down) and max(up, down) > 0
        total += len(rows)
        print(f"{Path(w).name}: {len(rows)} whales, with a range {max(up, down)}, upside down {min(up, down)}{'' if use else ', not used'}", flush=True)
        if use:
            day = np.array([np.datetime64(f"{x[0].split('.')[1][:4]}-{x[0].split('.')[1][4:6]}-{x[0].split('.')[1][6:8]}").astype(int) for x in rows])
            kept[Path(w).name] = np.array([(1e6 * len(kept) + d, abs(x[1]), x[k]) for d, x in zip(day, rows) if np.isfinite(x[k])])
    if kept:
        A = np.concatenate(list(kept.values()))
        A[:, 0] = runs(A[:, 0])
        for name, x in kept.items():
            if len(x) >= 5:
                y = x.copy()
                y[:, 0] = runs(y[:, 0])
                say("  " + name, y, rng)
        ends = say(f"ALL, {total} whales heard", A, rng)
        if len(A) < 10:
            print("BY THE RULE: CANNOT SAY, fewer than ten whales")
        else:
            print("BY THE RULE:", "AS SLOW AS ELSEWHERE" if ends[0] <= ELSEWHERE and ends[1] < FAST else "FASTER THAN ELSEWHERE" if ends[0] > ELSEWHERE else "CANNOT SAY")
