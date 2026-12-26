"""Made after the score. Does a crowd hide slow clicks in the sound, and would the test of audience-plan.md have missed an audience for that reason? See in-sound-plan.md.

    python3 in_sound.py waves WORK OUT      loudness of the real rows and wave forms of loud slow clicks, from the audio
    python3 in_sound.py run WORK OUT        rows added to the sound of every recording of the test and its controls, OUT/found.csv
    python3 in_sound.py score OUT           the rule of in-sound-plan.md. OUT may be `.`, where the published table lies

WORK holds one folder for each season (2022, 2023, 2024) with clicks/*.npz as made by `slow.py clicks` of ../slow-listeners."""
import csv
import gzip
import json
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import audience as A
from hours import HERE, slow

L = slow.lander
SEASONS = ("2022", "2023", "2024")
OWN, STEADY = 6, 0.12           # degrees of a caller; the published test takes every row, steady or not
KEEP, HIT = 0.045, 0.045        # s of sound on either side of the top of a click; s between an added click and the one found
EACH = 6                        # rows for each recording of a set
CAL = {s: {k: np.array(v) for k, v in c.items()} for s, c in json.loads((slow.HERE / "array.json").read_text()).items()}
address = lambda n: f"aeon/audio/{slow.FOLDER[n.split('.')[0]]}.1-2-3-4.16000/audio/{n}.{'wav' if n.startswith('AMAR511') else 'flac'}"
apart = lambda a, b: abs(slow.turn(a - b))
real_rows = lambda s: list(csv.DictReader(open(slow.HERE / f"{s}-bouts.csv")))


def table(d, cal):
    d, u = L.directions(d, cal, 11.8)
    return np.stack([d[:, 0].astype(float), L.azel(u, cal["up"])[0], d[:, 1], d[:, 9]], 1) if len(d) else np.zeros((0, 4))


def towards(az, el, cal):
    """Unit vector of a direction, the reverse of lander.azel"""
    up = cal["up"]
    a = np.cross(up, [1, 0, 0]) if abs(up[0]) < 0.9 else np.cross(up, [0, 1, 0])
    a = a / np.linalg.norm(a)
    b, az, el = np.cross(up, a), np.radians(az), np.radians(el)
    return np.cos(el) * (np.cos(az) * a + np.sin(az) * b) + np.sin(el) * up


def usual(work, season):
    """Middle noise of the recordings of each day, dB"""
    q = defaultdict(list)
    for r in A.read(season):
        q[r[1] // 1440].append(np.median(np.load(Path(work) / season / "clicks" / f"{r[0]}.npz")["noise"]))
    return {k: float(np.median(v)) for k, v in q.items()}


def wave(a):
    """The loudest click of a real row on hydrophone 1 without the sea below 1 kHz, its elevation, and the loudness of the row above the usual noise"""
    path, cal, r, noise, wanted = a
    z = np.load(path)
    d, u = L.directions(z["d"], cal, 11.8)
    az, el = L.azel(u, cal["up"])
    k = np.flatnonzero((apart(az, float(r["bearing"])) < OWN) & (d[:, 0] >= float(r["begin"]) - 0.01) & (d[:, 0] <= float(r["end"]) + 0.6) & (d[:, 9] > 0.55))
    above = float(r["snr"]) + float(np.median(z["noise"][int(float(r["begin"])):int(float(r["end"])) + 1])) - noise
    row = [r["clicks"], r["gap"], r["scatter"], f"{above:.1f}", f"{np.median(el[k]) if len(k) else 0:.0f}"]
    if not wanted or not len(k):
        return row, None
    k = k[d[k, 1].argmax()]
    x, p, h = L.load(address(path.stem))[0], int(round(float(d[k, 0]) * L.FS)), int(KEEP * L.FS)
    if d[k, 1] < 24 or p < 2 * h or p > len(x) - 2 * h:
        return row, None
    y = np.fft.rfft(x[p - 2 * h:p + 2 * h].astype(float))
    y[np.fft.rfftfreq(4 * h, 1 / L.FS) < 1000] = 0
    y = np.fft.irfft(y, 4 * h)[h:3 * h] * np.minimum(1, 5 * np.hanning(2 * h))
    e, f = np.abs(np.fft.rfft(y * np.hanning(2 * h))) ** 2, np.fft.rfftfreq(2 * h, 1 / L.FS)
    if e[(f >= 2000) & (f < 4000)].sum() < 0.6 * e[(f >= 2000) & (f <= 7600)].sum():
        return row, None
    return row, y / np.sqrt((y ** 2).max())


def waves(work, out):
    jobs = []
    for s in SEASONS:
        noise, minute = usual(work, s), {r[0]: r[1] for r in A.read(s)}
        jobs += [(Path(work) / s / "clicks" / f"{r['recording']}.npz", CAL[s], r, noise[minute[r["recording"]] // 1440], float(r["snr"]) > 24) for r in real_rows(s) if r["recording"] in minute]
    with Pool(4) as p:
        q = p.map(wave, jobs, chunksize=1)
    with open(Path(out) / "rows.csv", "w") as f:
        f.write("clicks,gap,scatter,above,elevation\n" + "".join(",".join(r) + "\n" for r, _ in q))
    w = [y for _, y in q if y is not None]
    np.save(Path(out) / "waves.npy", np.array(w, "f4"))
    print(len(q), "rows,", len(w), "wave forms")


def add(x, t, level, u, cal, w):
    """One click from the direction u, at the middle of the array at t s. Its top is `level` dB in the energy that the detector takes over the four hydrophones"""
    s = np.linalg.solve(cal["T"], u) / L.C
    f = np.fft.rfftfreq(2 * len(w), 1 / L.FS)
    W = np.fft.rfft(np.r_[np.zeros(32), w, np.zeros(len(w) - 32)])
    at = t * L.FS - len(w) / 2 - 32
    k = int(np.floor(at))
    y = np.stack([np.fft.irfft(W * np.exp(-2j * np.pi * f * (at - k - s @ L.VERT[c] * L.FS) / L.FS), 2 * len(w)) for c in range(4)]).astype("f4")
    y *= 10 ** (level / 20) / np.sqrt(L._energy(np.stack([L._band(v, L.SOS) for v in y]), 8).max())
    a, b = max(k, 0), min(k + y.shape[1], x.shape[1])
    x[:, a:b] += y[:, a - k:b - k]


def one(a):
    """Rows from the directions of the callers of all sets that hold this recording, one row at a time from each.
    The recordings of one day get the same rows for the same caller, so that the recordings of a set differ in the sea only"""
    name, cal, noise, callers, own, rows, W, day = a
    x = L.load(address(name))
    seconds, out = x.shape[1] / L.FS, []
    for go in range(EACH):
        left = list(enumerate(callers))
        while left:                                                             # callers less than 15 degrees apart take turns
            now, later = [], []
            for i, c in left:
                (now if all(apart(c, q) >= 15 for _, q in now) else later).append((i, c))
            left, y, put = later, x.copy(), []
            for i, c in now:
                rng = np.random.default_rng([day, int(10 * c) + 1800, go])
                while True:
                    r = rows[rng.integers(len(rows))]
                    n = int(r["clicks"])
                    t = np.r_[0, np.cumsum(float(r["gap"]) * np.exp(rng.normal(0, float(r["scatter"]) / 1.4, n - 1)))]
                    if t[-1] < seconds - 6:
                        break
                t += rng.uniform(2, seconds - t[-1] - 3)
                w, v = W[rng.integers(len(W))], towards(c, float(r["elevation"]), cal)
                for q in t:
                    add(y, q, noise + float(r["above"]) + rng.normal(0, 1), v, cal, w)
                put.append((i, c, t, float(r["above"])))
            d, _ = L.detect(y)
            Z = table(L.usable(d), cal)
            mine = [np.array([(abs(Z[:, 0] - q) < HIT) & (apart(Z[:, 1], c) < OWN) for q in t]) for _, c, t, _ in put]
            added = np.any([m.any(0) for m in mine], 0)
            for b, e, c in own:                                                 # the real slow clicks of this recording are left out
                Z[~added & (apart(Z[:, 1], c) < OWN) & (Z[:, 3] > 0.55) & (Z[:, 0] > b - 1) & (Z[:, 0] < e + 1), 0] = -1
            for j, (i, c, t, above) in enumerate(put):
                z = Z[(Z[:, 0] >= 0) & (~added | mine[j].any(0)) & (apart(Z[:, 1], c) < 40)]
                hit = mine[j].any(1).sum()
                ok = hit >= 5 and any(v[0] < t[-1] and v[1] > t[0] and apart(v[5], c) < OWN for v in (slow.bouts(*z.T) if len(z) else []))
                out.append((go, f"{c:.1f}", len(t), hit, int(ok), above))
    return name, out


def test_sets(season):
    """Sets as in audience.sets, with the names of the recordings and the directions of the callers"""
    R = A.read(season)
    t, out = np.array([r[1] for r in R]), []
    for r in R:
        if r[3]:
            g = abs(t - r[1])
            k = [j for j in np.flatnonzero((g >= A.GAP[0]) & (g <= A.GAP[1]) & (g % 60 == 0)) if not R[j][3]]
            if k:
                out.append((r[0].split(".")[0] + str(r[1] // 10080), r[3], [(r[0], A.outside(r[2], r[3], A.FAR), len(r[2]))] + [(R[j][0], A.outside(R[j][2], r[3], A.FAR), len(R[j][2])) for j in k]))
    return out


def run(work, out):
    rows, W, jobs = list(csv.DictReader(open(Path(out) / "rows.csv"))), np.load(Path(out) / "waves.npy"), []
    for s in SEASONS:
        noise, minute, want, own = usual(work, s), {r[0]: r[1] for r in A.read(s)}, defaultdict(set), defaultdict(list)
        for r in real_rows(s):
            own[r["recording"]].append((float(r["begin"]), float(r["end"]), float(r["bearing"])))
        for _, callers, members in test_sets(s):
            for n, _, _ in members:
                want[n].add(round(callers[0], 1))
        jobs += [(n, CAL[s], noise[minute[n] // 1440], sorted(c), own[n], rows, W, minute[n] // 1440) for n, c in sorted(want.items())]
    with open(Path(out) / "found.csv", "w") as f, Pool(4) as p:
        f.write("recording,go,caller,clicks,heard,found,above\n")
        for q, (n, v) in enumerate(p.imap_unordered(one, jobs, chunksize=1)):
            f.write("".join(f"{n}," + ",".join(map(str, r)) + "\n" for r in v))
            f.flush()
            if q % 100 == 0:
                print(q, "of", len(jobs), flush=True)


def curve(level, found, at):
    """Share found among rows within 2 dB, at least 50 of them"""
    k = np.argsort(level)
    level, found, out = level[k], found[k], np.zeros(len(at))
    for i, x in enumerate(at):
        a, b = np.searchsorted(level, [x - 2, x + 2])
        if b - a < 50:
            a = int(np.clip(np.searchsorted(level, x) - 25, 0, max(len(level) - 50, 0)))
            b = a + 50
        out[i] = found[a:b].mean()
    return out


def poisson(S, weight):
    """log change for each other whale of the added rows found: rate of the set x f ** others"""
    b = 0.0
    for _ in range(50):
        u = v = 0.0
        for k, (x, y) in zip(weight, S):
            if k and y.sum():
                e = np.exp(b * x)
                m = e @ x / e.sum()
                u += k * (y @ x - y.sum() * m)
                v += k * y.sum() * (e @ x ** 2 / e.sum() - m * m)
        b += np.clip(u / max(v, 1e-9), -.5, .5)
        if abs(u / max(v, 1e-9)) < 1e-6:
            break
    return b


def score(out, draws=2000):
    V, size = defaultdict(list), {}
    packed = Path(out) / "in-sound.csv.gz"
    for r in csv.DictReader(gzip.open(packed, "rt") if packed.exists() else open(Path(out) / "found.csv")):
        V[r["recording"], r["caller"]].append((float(r["above"]), int(r["found"]), int(r["heard"]) / int(r["clicks"])))
    for s in SEASONS:
        size.update({r[0]: len(r[2]) for r in A.read(s)})
    flat = np.array([(size[n], *v) for (n, _), q in V.items() for v in q])
    print(f"{len(flat)} rows added to {len({n for n, _ in V})} recordings. By the number of whales that hunt in the recording:")
    for k in range(7):
        g = np.minimum(flat[:, 0], 6) == k
        print(f"   {k}{' or more' if k == 6 else ''}: {g.sum()} rows, {flat[g, 3].mean():.0%} of the clicks heard, {flat[g, 2].mean():.1%} found")
    few = flat[:, 0] <= 1
    share = lambda q: np.mean([f / max(c, .1) for (_, f, _), c in zip(q, curve(flat[few, 1], flat[few, 2], [v[0] for v in q]))])
    share = {k: share(q) for k, q in V.items()}                                 # rows count by 1 / (share found with one whale or none, at this loudness): real rows are those that were found
    for name, seasons in (("2023 and 2024 to 2025, the test", SEASONS[1:]), ("2022", SEASONS[:1]), ("2023", SEASONS[1:2]), ("2024 to 2025", SEASONS[2:]), ("all three", SEASONS)):
        T = [t for s in seasons for t in test_sets(s)]
        M = [(w, m[0][1], [q[1] for q in m[1:]]) for w, _, m in T]
        S = [(np.array([q[1] for q in m], float), np.array([share[q[0], f"{round(c[0], 1):.1f}"] for q in m])) for _, c, m in T]
        week = np.unique([m[0] for m in M], return_inverse=True)[1]
        n, r = week.max() + 1, np.random.default_rng(0)
        G = np.array([np.bincount(r.integers(n, size=n), minlength=n)[week] for _ in range(draws)], float)
        seen, lost = np.concatenate([A.odds(M, g) for g in np.split(G, draws // 100)]), np.array([poisson(S, g) for g in G])
        b, f = A.odds(M)[0], poisson(S, np.ones(len(S)))
        show = lambda c, d: f"x{np.exp(c):.2f} ({np.exp(np.percentile(d, 2.5)):.2f} to {np.exp(np.percentile(d, 97.5)):.2f})"
        lo, hi = np.exp(np.percentile(seen - lost, [2.5, 97.5]))
        verdict = "" if "test" not in name else "\n   -> " + ("NO AUDIENCE EFFECT, AS PUBLISHED" if hi < A.LIMIT and lo <= 1 else "THE CROWD HID AN AUDIENCE EFFECT" if lo > 1 else "UNDECIDED, THE PUBLISHED VERDICT FALLS")
        print(f"{name}, {len(M)} sets, for each other whale: published {show(b, seen)}, added rows found {show(f, lost)}, corrected for it {show(b - f, seen - lost)}{verdict}", flush=True)


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what != "score":
        Path(a[1]).mkdir(parents=True, exist_ok=True)
    {"waves": waves, "run": run, "score": score}[what](*a)
