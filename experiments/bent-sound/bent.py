"""Does bent sound make hunting whales of one recording look equally deep? See plan.md.

    python3 bent.py table OUT.csv verticals.json NAME=TRACKS.pkl,CLICKS_DIR ...     one row for each whale: hunting depth, distance, bearing, and how much too high its echo comes in
    python3 bent.py water WHALES.csv [...]                                         the echo alone: is it off by the same in two whales of one recording? No depth is compared
    python3 bent.py planted WHALES.csv [...]                                       whales put into bent water by traced rays: does the score find the water, and only there?
    python3 bent.py score WHALES.csv [...]                                         the planned score, once

TRACKS.pkl holds the tracks before echo_check.py. verticals.json is that of ../lander-moved, for the lander that tilted."""
import csv
import json
import pickle
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "depth-elsewhere")]
import echo_check                                                                                # noqa: E402
import elsewhere                                                                                 # noqa: E402
import lander                                                                                    # noqa: E402
import rays                                                                                      # noqa: E402

STANDS = (("to 25 September 2019", "0", "20190925"), ("3 to 23 October 2019", "20190926", "20191027"), ("from 28 October 2019", "20191028", "20191104"), ("from 5 November 2019", "20191105", "9"))


def one(job):
    name, path, cal, water = job
    with np.load(path) as q:
        old, more = lander.whales(q["d"], cal, water)
    if not old:
        return []
    good = echo_check.one((name, path, cal, water, old))[1]
    place = {(float(a), float(b)): i for i, (a, b) in enumerate(zip(*lander.azel(more["direct"], cal["up"])))}
    out = []
    for w in good:                                      # whales that keep 15 echoes or more within 5 degrees
        z = elsewhere.hunting(w)
        if z is None:
            continue
        p = np.flatnonzero(w["paired"])
        i = np.array([place[float(a), float(b)] for a, b in zip(w["raw_az"][p], w["raw_el"][p])])
        off = echo_check.misfit(more["direct"][i], more["echo"][i], more["delay"][i], cal["up"], water)
        a = np.radians(w["az"][p])
        out.append((name, z, np.median(w["r"][p]), np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean())), np.median(off), len(p)))
    return out


def table(out, verticals, sources):
    ups = {k: np.array(v) for k, v in json.loads(Path(verticals).read_text()).items()}
    with open(out, "w", newline="") as f:
        o = csv.writer(f)
        o.writerow(["deployment", "file", "depth", "range", "bearing", "misfit", "echoes"])
        for s in sources:
            name, rest = s.split("=")
            tracks, clicks = rest.split(",")
            x, jobs = pickle.loads(Path(tracks).read_bytes()), []
            for k in sorted(x["files"]):
                stem = k.split("/")[-1].replace(".flac", "")
                when = re.search(r"\d{8}T\d{6}", k).group()
                up = ups[next(n for n, lo, hi in STANDS if lo <= when[:8] <= hi)] if name == "ble384" else x["cal"]["up"]
                if x["files"][k][0]:
                    jobs.append((when, Path(clicks) / f"{stem}.npz", dict(x["cal"], up=up), x["depth"]))
            with Pool(4) as pool:
                for got in pool.imap(one, jobs, chunksize=4):
                    for when, z, r, a, off, n in got:
                        o.writerow([name, when, f"{z:.0f}", f"{r:.0f}", f"{a:.1f}", f"{off:.2f}", n])


WATER = dict(ble=868.0, sav=790.0, wil=460.0)                                    # m, as in the tracks
BEND = np.arange(0, 3.01, 0.25)                                                 # 0: straight rays, 1: the sharp column of rays.py, as under the Gulf Stream
SMALL = 0.25
AWAY = np.arange(100.0, 6001.0, 100.0)                                          # m


def paths(water, columns="sharp"):
    """angle of the direct sound, angle of the echo and delay, for each bend, depth of the whale and distance"""
    rays.H, rays.Z = water, np.arange(0, water + 1, rays.CELL)
    z, v = rays.COLUMN[columns]
    deep, out = np.arange(100.0, water - 20, 40.0), []
    for b in BEND:
        speed = lander.C + b * (np.interp(rays.Z, z, v) - lander.C)
        for d in deep:
            x, t = rays.cross(speed, d, water)
            y, u = rays.cross(speed, 0, d)
            row = []
            for r, w in ((x, t), (x + 2 * y, t + 2 * u)):
                ok = np.isfinite(r)
                k = np.argsort(r[ok])
                row += [np.interp(AWAY, r[ok][k], rays.ANGLES[ok][k], right=np.nan), np.interp(AWAY, r[ok][k], w[ok][k], right=np.nan)]
            out.append((row[0], row[2], row[3] - row[1]))
    q = np.array(out).reshape(len(BEND), len(deep), 3, len(AWAY)).transpose(0, 1, 3, 2)
    return RegularGridInterpolator((BEND, deep, AWAY), q, bounds_error=False, fill_value=np.nan)


def seen(path, water, bend, depth, away, low=0.0, high=0.0):
    """where our straight rays put a whale, and how much too high its echo comes in. low, high: errors of the two angles, degrees"""
    q = path(np.column_stack([bend, depth, away]))
    a, b = q[:, 0] + low, q[:, 1] + high
    r, d = lander.locate(a, q[:, 2], water)
    r, d = np.where(np.isfinite(a), (r, d), np.nan)                              # no direct path
    return r, d, b - np.degrees(np.arctan2(water + d, r))


class Bent(elsewhere.Whales):
    def __init__(self, rows, paths):
        super().__init__([r[:5] for r in rows])
        self.m, self.paths = np.array([r[5] for r in rows], float), paths
        self.zz, self.mm, self.f, self.h = np.zeros((4, len(self.m)))
        for s in dict.fromkeys(self.station):
            k = self.station == s
            a = np.radians(self.a[k])
            A = np.column_stack([*[(self.dep[k] == q) * 1.0 for q in dict.fromkeys(self.dep[k])], self.r[k] / 1e3, (self.r[k] / 1e3) ** 2, np.cos(a), np.sin(a)])
            clean = lambda v: v - A @ np.linalg.lstsq(A, v, rcond=None)[0]                       # noqa: B023, E731
            z = clean(self.z[k])
            # what one unit of bend does to a whale here, by the rays
            deep, away, n = np.clip(self.z[k], 101, WATER[s] - 61), np.clip(self.r[k], 101, 3999), k.sum()
            _, d0, m0 = seen(paths[s], WATER[s], np.zeros(n), deep, away)
            _, d1, m1 = seen(paths[s], WATER[s], np.full(n, SMALL), deep, away)              # a small bend: with a strong one the direct sound of far whales is lost
            h = np.nan_to_num(m1 - m0) / SMALL
            usual = (self.m[k] @ h) / (h @ h)                                                    # the usual bend of the site moves the echo of a deep whale more. Taken off first
            self.zz[k], self.mm[k] = z / z.std(), clean(self.m[k] - usual * h)
            self.f[k], self.h[k] = np.nan_to_num(d1 - d0) / SMALL / z.std(), h

    def sums(self, keep=None, flat=False):
        """what every day adds. flat: water moves every whale alike, near or far"""
        i, j, w = self.i, self.j, self.w
        if keep is not None:
            g = keep[i] & keep[j]
            i, j, w = i[g], j[g], w[g]
        z, m, f, h = self.zz, self.mm, self.f, self.h
        if flat:
            f, h = np.full_like(f, f.mean()), np.full_like(h, h.mean())
        parts = [w * z[i] * z[j], w * (z[i] ** 2 + z[j] ** 2) / 2, w * h[i] * h[j] * m[i] * m[j], w * (h[i] * h[j]) ** 2,
                 w * (f[i] * h[j] * z[i] * m[j] + f[j] * h[i] * z[j] * m[i]), w * ((f[i] * h[j]) ** 2 + (f[j] * h[i]) ** 2), w * f[i] * f[j]]
        _, k = np.unique(self.day[i], return_inverse=True)
        return np.array([np.bincount(k, p) for p in parts]).T, len(i)


def rest(s):
    """likeness of the depths, less the water as the depths show it, less the water as the rays foretell it, and the spread of the bend"""
    zz, vv, hm, hh, fz, fh, ff = np.moveaxis(s, -1, 0)
    V = np.maximum(hm / hh, 1e-9)
    K = fz / fh
    return np.array([zz / vv, (zz - ff * K ** 2 / V) / vv, (zz - ff * V) / vv, np.sqrt(V), K / V])


def judge(W, keep=None, flat=False, reps=4000, seed=0):
    s, n = W.sums(keep, flat)
    mid = rest(s.sum(0))
    q = np.random.default_rng(seed).integers(len(s), size=(reps, len(s)))
    lo, hi = np.percentile(rest(s[q].sum(1)), [2.5, 97.5], axis=1)
    least = min(mid[1:3])
    word = "THE WATER CAN DO IT" if min(lo[1:3]) <= 0 else "HOLDS" if least >= mid[0] / 2 else "WEAKENED"
    return mid, lo, hi, word, n, len(s)


def load(p):
    return [(r["deployment"], r["file"], float(r["depth"]), float(r["range"]), float(r["bearing"]), float(r["misfit"])) for r in csv.DictReader(open(p))]


def say(q):
    mid, lo, hi, word, n, days = q
    t = [f"{a:+.2f} ({b:+.2f} to {c:+.2f})" for a, b, c in zip(mid, lo, hi)]
    return f"plain {t[0]} | less the water seen in the depths {t[1]} | less the water by the rays {t[2]} | bend {t[3]}, its trace in the depths {t[4]}, 1 by the rays | {n} pairs on {days} days -> {word}"


def water(rows, name):
    """the echo alone"""
    W = elsewhere.Whales([(*r[:2], r[5], *r[3:5]) for r in rows])
    d = W.plain()
    print(f"{name}: how much too high the echo comes in, two whales of one recording: {elsewhere.text(W.alike(d))}")
    for s in dict.fromkeys(W.dep):
        if (W.dep[W.i] == s).sum() > 15:
            print(f"    {s}: {elsewhere.text(W.alike(d, W.dep == s))}")


def planted_rows(W, P, real, times, n, rng):
    """bends drawn anew for each day and recording, as strong as the echoes say. Depths of whales of other days (nothing shared), or each whale's own"""
    spread = rest(W.sums()[0].sum(0))[3]
    for _ in range(n):
        depth = W.z.copy()
        if not real:
            for q in dict.fromkeys(W.dep):
                k = np.flatnonzero(W.dep == q)
                depth[k] = rng.permutation(depth[k])
        bend = np.zeros(len(depth))
        for key, share in ((W.day, 0.45), (W.file, 0.55)):                      # the echoes: 0.45 of what whales of one recording share they share with the rest of the day
            u, k = np.unique(key, return_inverse=True)
            bend += rng.normal(0, times * spread * share ** 0.5, len(u))[k]
        bend = np.clip(0.75 + bend, 0, 3)
        low, high = rng.normal(0, 0.7, (2, len(depth)))                         # degrees, so that the misfits spread as they do
        r, d, m = (np.zeros(len(depth)) for _ in range(3))
        for s in dict.fromkeys(W.station):
            k = W.station == s
            r[k], d[k], m[k] = seen(P[s], WATER[s], bend[k], np.clip(depth[k], 101, WATER[s] - 61), np.clip(W.r[k], 101, 5000), low[k], high[k])
        ok = np.isfinite(d) & np.isfinite(m) & (abs(m) < 5) & (r < 4000) & (d > 150)
        yield [(W.dep[q], W.file[q][len(W.dep[q]):], d[q], r[q], W.a[q], m[q]) for q in np.flatnonzero(ok)]


def planted(rows, name, n=60):
    P = {s: paths(WATER[s]) for s in dict.fromkeys(r[0][:3] for r in rows)}
    W = Bent(rows, P)
    spread = rest(W.sums()[0].sum(0))[3]
    print(f"{name}: spread of the bend between recordings {spread:.2f}, 1 is the sharp column")
    rng = np.random.default_rng(1)
    for real, times in ((False, 1), (False, 4), (True, 1)):
        got = []
        for new in planted_rows(W, P, real, times, n, rng):
            V = Bent(new, P)
            q = judge(V, reps=400)
            got.append((q[0], q[3], V.m.std()))
        mid, words = np.median([g[0] for g in got], 0), [g[1] for g in got]
        print(f"  {'each whale at its own depth' if real else 'depths of whales of other days'}, bends spread {times * spread:.2f}: plain {mid[0]:+.2f}, less the water {mid[1]:+.2f} and {mid[2]:+.2f}, bend {mid[3]:.2f}, trace {mid[4]:+.2f}, spread of the misfit {np.median([g[2] for g in got]):.2f} degrees. "
              + ", ".join(f"{w} {words.count(w) / n:.0%}" for w in ("HOLDS", "WEAKENED", "THE WATER CAN DO IT")), flush=True)


def score(rows, name):
    P = {s: paths(WATER[s]) for s in dict.fromkeys(r[0][:3] for r in rows)}
    W = Bent(rows, P)
    print(f"{name}, planned\n  {say(judge(W))}")
    print(f"  not planned, water moves every whale alike\n  {say(judge(W, flat=True))}")
    print(f"  not planned, nearer than 2 km\n  {say(judge(W, W.r < 2000))}")
    for s in dict.fromkeys(W.dep):
        if len(set(W.day[W.i][W.dep[W.i] == s])) > 7:
            print(f"  not planned, {s}\n  {say(judge(W, W.dep == s))}")


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        for path in sys.argv[2:]:
            dict(water=water, planted=planted, score=score)[sys.argv[1]](load(path), Path(path).stem)
