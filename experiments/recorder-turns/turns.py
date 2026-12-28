"""Does a recorder on the sea floor turn, and could that alone make whales seem to share a course? Rules: plan.md

  python3 turns.py ships            what passing ships leave over at each recorder: ships.txt, stretches.csv
  python3 turns.py planted TIMES    turns put in on purpose at two recorders: how much of them is found again
  python3 turns.py whales TRIES     the turn needed for the published scores, and the score that the ships' drift gives

  --ships FOLDER    folder with ships-heard.csv.gz, ships-passed.csv.gz and recorders.csv of T-3158 (default ../whale-minutes)
  --whales FOLDER   folder with the tables far-*.csv.gz of T-1782 and T-1976 (default ../adeon)
"""
import argparse
import csv
import gzip
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
AGREE, HEARD, MISS = 0.65, 8, 15.0          # a direction counts above this agreement; directions a passage needs; degrees by which it may miss in the middle
WINDOW, STEP, FULL = 60.0, 30.0, 6          # seconds of a window, seconds from one to the next, directions it needs
LONG, LEAST = 180.0, 5                      # seconds of a stretch, windows it needs
WRONG, LATE, SOFT = 100.0, 15.0, 0.2        # m and s by which a ship may be misplaced; degrees a minute that this may change
SEASONS = (("far-first-test", "hat"), ("far-test", "hat"), ("far-development", "hat"), ("far-test", "vac"), ("far-development", "vac"))
SITES = {"hat": ("HAT2017-509", "HAT2018-381", "HAT2018-501", "HAT2019-378"), "vac": ("VAC2018-510", "VAC2019-510")}


def turn(a):
    return (np.asarray(a) + 180) % 360 - 180


def slope(t, y):
    """Least squares, degrees a minute."""
    t = (t - t.mean()) / 60
    return float(t @ y / (t @ t))


# ---- ships

def load(folder):
    """For each recorder its passages: seconds, heard bearings, the way of the ship."""
    recorders = {r["recorder"]: r for r in csv.DictReader(open(folder / "recorders.csv", newline=""))}
    heard, way, out = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in csv.DictReader(gzip.open(folder / "ships-heard.csv.gz", "rt")):
        heard[r["recorder"], r["recording"]].append([float(r[k]) for k in ("second", "x", "y", "up", "agree")])
    for r in csv.DictReader(gzip.open(folder / "ships-passed.csv.gz", "rt")):
        way[r["recorder"], r["recording"]].append([float(r[k]) for k in ("second", "east", "north", "ship", "length", "knots")])
    for (name, recording), h in sorted(heard.items()):
        h, w = np.array(sorted(h)), np.array(sorted(way[name, recording]))
        lean, toward = (np.radians(float(recorders[name][k] or 0)) for k in ("lean", "toward"))
        up = np.array([np.sin(lean) * np.cos(toward), np.sin(lean) * np.sin(toward), np.cos(lean)])
        x = np.array([1.0, 0, 0]) - up[0] * up
        x /= np.linalg.norm(x)
        h = h[(h[:, 4] > AGREE) & (h[:, 0] > w[0, 0]) & (h[:, 0] < w[-1, 0])]
        if len(h) >= HEARD:
            out[name].append(dict(recording=recording, t=h[:, 0], heard=np.degrees(np.arctan2(h[:, 1:4] @ np.cross(up, x), h[:, 1:4] @ x)), way=w[:, :3],
                                  ship=int(w[0, 3]), length=max(w[0, 4], 30.0), speed=max(np.median(w[:, 5]) * 0.5144, 2.0)))
    return {k: v for k, v in out.items() if recorders[k]["north"]}


def where(p, east, north, clock, behind):
    """Distance and true bearing of the ship's noise, which comes from `behind` metres after the antenna."""
    t = p["t"] - clock - behind / p["speed"]
    e, n = (np.interp(t, p["way"][:, 0], p["way"][:, k]) for k in (1, 2))
    return np.hypot(e - east, n - north), np.degrees(np.arctan2(e - east, n - north))


def fit(some):
    """One north, place and clock for the recorder, one length behind the antenna for each ship."""
    ships = sorted({p["ship"] for p in some})
    length = np.array([next(p["length"] for p in some if p["ship"] == s) for s in ships])

    def left(v):
        return [turn(p["heard"] - v[0] - where(p, v[1], v[2], v[3], v[4 + ships.index(p["ship"])])[1]) for p in some]

    def cost(v):
        return np.concatenate([r / 2 * np.sqrt(10 / len(r)) for r in left(v)] + [v[1:3] / 300, v[3:4] / 60, (v[4:] - 0.4 * length) / (0.35 * length)])

    raw = np.concatenate([turn(p["heard"] - where(p, 0, 0, 0, 0)[1]) for p in some])
    starts = sorted(range(-180, 180, 6), key=lambda g: -(abs(turn(raw - g)) < 15).sum())[:3]
    scale = np.r_[3, 100, 100, 10, np.full(len(ships), 50.0)]
    best = min((least_squares(cost, np.r_[g, 0, 0, 0, 0.4 * length], loss="soft_l1", x_scale=scale) for g in starts), key=lambda s: s.cost).x
    return best, ships, left(best)


def windows(t, y):
    """Medians over a minute, every half minute, as the bearings of the whales are."""
    out = []
    for a in np.arange(np.floor(t[0] / STEP) * STEP, t[-1], STEP):
        k = (t >= a) & (t < a + WINDOW)
        if k.sum() >= FULL:
            out.append((a + WINDOW / 2, np.median(y[k])))
    return np.array(out).reshape(-1, 2)


def stretches(name, passes):
    """Rows: recorder, recording, ship, start, drift left over, change by a wrong place or clock, drift of the ship itself, distance."""
    v, ships, left = fit(passes)
    good = [p for p, r in zip(passes, left) if np.median(abs(r)) < MISS]
    if 0 < len(good) < len(passes):
        v, ships, left = fit(good)
    out = []
    for p, r in zip(good, left):
        behind = v[4 + ships.index(p["ship"])]
        away, true = where(p, *v[1:4], behind)
        smooth = [windows(p["t"], np.degrees(np.unwrap(np.radians(y)))) for y in
                  [r, true] + [turn(where(p, v[1] + e, v[2] + n, v[3] + c, behind)[1] - true) for e, n, c in ((WRONG, 0, 0), (0, WRONG, 0), (0, 0, LATE))]]
        w = smooth[0]
        if len(w) < LEAST:
            continue
        start = w[0, 0]
        while start < w[-1, 0]:
            k = (w[:, 0] >= start) & (w[:, 0] < start + LONG)
            if k.sum() >= LEAST:
                b, own, *moved = (slope(q[k, 0], q[k, 1]) for q in smooth)
                near = np.median(away[(p["t"] >= w[k, 0][0] - WINDOW / 2) & (p["t"] < w[k, 0][-1] + WINDOW / 2)])
                out.append((name, p["recording"], p["ship"], start, b, float(np.hypot.reduce(moved)), own, float(near)))
            start += LONG
    return v, len(good), len(passes) - len(good), out


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def ships(args):
    rows, lines = [], ["recorder      north   passages  left out | usable stretches, passages, ships, days | left over, degrees a minute: root mean square, 68% within, largest"]
    for name, passes in load(args.ships).items():
        v, good, bad, out = stretches(name, passes)
        rows += out
        use = [r for r in out if r[5] < SOFT]
        b = np.array([r[4] for r in use])
        text = f"{name:12s} {turn(v[0]):6.1f} {good:9d} {bad:9d}  | {len(use):6d} {len({r[1] for r in use}):9d} {len({r[2] for r in use}):6d} {len({r[1][:8] for r in use}):5d}          | "
        lines.append(text + (f"{rms(b):.2f}  {np.percentile(abs(b), 68):.2f}  {abs(b).max():.2f}" if len(use) >= 8 and len({r[1] for r in use}) >= 5 else "too few"))
    lines += ["", "all stretches, by how much a ship misplaced by 100 m and 15 s would change the drift"]
    size, b = (np.array([r[k] for r in rows]) for k in (5, 4))
    for who in ("all recorders", "HAT2018-381"):
        mine = np.array([who == "all recorders" or r[0] == who for r in rows])
        for lo, hi in ((0, .1), (.1, .2), (.2, .5), (.5, 1), (1, 2), (2, np.inf)):
            k = mine & (size >= lo) & (size < hi)
            if k.sum() >= 5:
                lines.append(f"  {who:14s} {lo:>3} to {hi:<4} {k.sum():4d} stretches: 68% within {np.percentile(abs(b[k]), 68):.2f}, root mean square {rms(b[k]):.2f}, largest {abs(b[k]).max():.2f}")
    with open(HERE / "stretches.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["recorder", "recording", "ship", "from_s", "left_over", "by_wrong_place", "ship_drifts", "away_m"])
        out.writerows([a, r, s, f"{t:.0f}", f"{x:.3f}", f"{c:.3f}", f"{o:.2f}", f"{d:.0f}"] for a, r, s, t, x, c, o, d in rows)
    print("\n".join(lines))


def planted(args):
    """One turn for each recording is added to the heard bearings before anything is fitted."""
    data, rng = load(args.ships), np.random.default_rng(1976)
    for name in ("HAT2018-381", "BLE2019-705"):
        for sd in (0.0, 0.5, 1.4):
            found = []
            for _ in range(args.times if sd else 1):
                passes = [dict(p, heard=p["heard"] + rng.normal(0, sd) * (p["t"] - p["t"].mean()) / 60) for p in data[name]]
                found.append(rms([r[4] for r in stretches(name, passes)[3] if r[5] < SOFT]))
            print(f"{name}: turns of {sd:.1f} degrees a minute (standard deviation, {len(found)} times): left over {np.median(found):.2f} in the middle, 95% {np.percentile(found, 2.5):.2f} to {np.percentile(found, 97.5):.2f}", flush=True)


# ---- whales, with the rules of far.py

def read(path):
    out = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(gzip.open(path, "rt")):
        if r["tilt"] == "0":
            out[r["recording"], r["station_day"]][int(r["whale"])].append((float(r["second"]), float(r["bearing"])))
    return {k: [np.array(w) for w in v.values()] for k, v in out.items()}


def z(w):
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = t @ w[:, 1] / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return np.clip(b / np.sqrt(2 * max(r @ r / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t)), -3, 3)


def pairs(recordings):
    """Two whales at least 12 degrees apart, together for at least two minutes: recording, day, cosine, and both over the time they share."""
    out = []
    for (recording, day), whales in recordings.items():
        for i, a in enumerate(whales):
            for b in whales[:i]:
                lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                if hi - lo < 120:
                    continue
                p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (a, b))
                gap = turn(p[:, 1].mean() - q[:, 1].mean())
                if len(p) >= 4 and len(q) >= 4 and abs(gap) >= 12:
                    out.append((recording, day, np.cos(np.radians(gap)), p, q))
    return out


def score(some):
    n = np.array([c * z(p) * z(q) for _, _, c, p, q in some])
    return float(n.sum() / abs(n).sum())


def strangers(real, whales):
    """For both whales of each pair the whales of other days at this place and season that were heard within 20 degrees of it."""
    return [[[w for d, m, w in whales if d != day and abs(turn(m - other[:, 1].mean())) < 20 and len(w) >= 4] for other in (q, p)] for _, day, _, p, q in real]


def tries(real, near, rate, times, rng):
    """Scores when one whale of each pair is replaced by a stranger and the recorder turns by one rate in each recording.
    WRONG for the question: what was heard has a turn in it already, and here comes another. once.py counts it once."""
    out = []
    for _ in range(times):
        turns, new = {}, []
        for (recording, day, c, p, q), n in zip(real, near):
            side = int(rng.random() < 0.5)
            keep, pool = ((p, q)[side], n[side])
            if not pool:
                continue
            w = pool[rng.integers(len(pool))]
            m = min(len(w), len(p), len(q))
            a = rng.integers(len(w) - m + 1)
            r = turns.setdefault(recording, rate(rng)) * np.arange(m) * STEP / 60
            new.append((recording, day, c, *(np.c_[x[:, 0], x[:, 1] + r] for x in (keep[:m], w[a:a + m]))))
        out.append(score(new))
    return np.array(out)


def whales(args):
    rng, drift = np.random.default_rng(3158), defaultdict(list)
    for name, passes in load(args.ships).items():
        if any(name in v for v in SITES.values()):
            drift[name[:3].lower()] += [r[4] for r in stretches(name, passes)[3] if r[5] < SOFT]
    print({k: f"{len(v)} usable stretches, root mean square {rms(v):.2f}" for k, v in drift.items()})
    for table, site in SEASONS:
        recordings = {k: v for k, v in read(args.whales / f"{table}.csv.gz").items() if k[1].startswith(site)}
        real = pairs(recordings)
        near = strangers(real, [(d, w[:, 1].mean(), w) for (_, d), v in recordings.items() for w in v])
        seen, pool = score(real), np.array(drift[site])
        print(f"\n{table} {site}: {len(real)} pairs in {len({r[0] for r in real})} recordings on {len({r[1] for r in real})} days, score {seen:+.2f}")
        for what, rate, times in [("no turn", lambda r: 0.0, args.tries), ("turns drawn from the ships' drift", lambda r: r.choice(pool), args.tries)] + \
                                 [(f"turns of {s} degrees a minute", lambda r, s=s: r.normal(0, s), max(args.tries // 10, 20)) for s in (0.5, 1.0, 1.4, 2.0)]:
            v = tries(real, near, rate, times, rng)
            print(f"  {what:36s} {v.mean():+.2f} (95% {np.percentile(v, 2.5):+.2f} to {np.percentile(v, 97.5):+.2f}), as high as the whales in {(v >= seen).sum()} of {times}", flush=True)


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("what", choices=("ships", "planted", "whales"))
    ask.add_argument("times", nargs="?", type=int, default=0)
    ask.add_argument("--ships", type=Path, default=HERE.parent / "whale-minutes")
    ask.add_argument("--whales", type=Path, default=HERE.parent / "adeon")
    args = ask.parse_args()
    args.times = args.times or {"planted": 100, "whales": 2000}.get(args.what, 0)
    args.tries = args.times
    {"ships": ships, "planted": planted, "whales": whales}[args.what](args)
    sys.exit(0)
