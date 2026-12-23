"""Does one whale's dive start, or its silence at depth, set off another whale's? One seafloor recorder, whales told apart by position.

    python3 starts.py TRACKS.pkl [...] [--odd-weeks] [--csv events.csv]     from tracks made by scan.py
    python3 starts.py --replay events.csv [--part test|development|all]     the same scores from the published table"""
import argparse
import csv
import datetime as dt
import pickle
import re
from multiprocessing import Pool

import numpy as np

NEAR = 120.0       # seconds
APART = 8.0        # degrees between two whales, closer ones can be one whale tracked twice
SEEN = 0.5         # share of dive starts we notice: 0.95 per hour of clicking at BLE, a whale makes about 1.65
KINDS = ("start", "end")
DEVELOPMENT = ("ble_amar384", "sav_amar509", "wil_amar504")


def turn(a):
    return (a + 180) % 360 - 180


def stamp(name):
    return dt.datetime.strptime(re.search(r"\d{8}T\d{6}", name)[0], "%Y%m%dT%H%M%S")


def louder(noise, before, after):
    """Noise of the minute that should be silent minus the noise while the whale is heard, dB."""
    q = noise[max(0, before[0]):max(0, before[1])]
    p = noise[max(0, after[0]):after[1]]
    q, p = q[np.isfinite(q)], p[np.isfinite(p)]
    return np.percentile(q, 90) - np.median(p) if len(q) > 15 and len(p) > 15 else np.inf


def alone(w, i, a, b, az):
    """Nobody else clicks from this direction between a and b."""
    return not any(j != i and ((y["t"] > a) & (y["t"] < b) & (np.abs(turn(y["az"] - az)) < APART)).any() for j, y in enumerate(w))


def events(tracks):
    """Starts: first click at least 25 s into the file, less than 200 m deep, sinking faster than 0.5 m/s.
    Ends: last click deeper than 150 m, then 100 s without a click. The noise must not explain the silence."""
    for name, (w, _, noise) in tracks["files"].items():
        noise = np.asarray(noise, float)
        T = len(noise)
        for i, x in enumerate(w):
            t, dep, az = x["t"], x["dep"], x["az"]
            if len(t) < 40 or t[-1] - t[0] < 40:
                continue
            base = dict(station=tracks["station"].split("/")[-1].split(".")[0].replace("adeon_", ""), file=name, seconds=T)
            m = t < t[0] + 60
            if t[0] >= 25 and m.sum() >= 15:
                v, d0 = np.polyfit(t[m] - t[0], dep[m], 1)
                a = int(t[0])
                if (-20 < d0 < 200 and v > 0.5 and alone(w, i, t[0] - 60, t[0] - 1, az[0])
                        and louder(noise, (a - 60, a), (a, a + 60)) <= 2):
                    yield dict(base, kind="start", t=t[0], az=az[0], depth=d0, range=np.median(x["r"][m]))
            m = t > t[-1] - 60
            if t[-1] < T - 105 and m.sum() >= 15:
                a, d0 = int(t[-1]), np.median(dep[m])
                if (d0 > 150 and np.median(x["r"][m]) < 4000 and np.median(x["snr"][m]) > 14
                        and alone(w, i, t[-1] + 1, T, az[-1]) and louder(noise, (a + 1, a + 61), (a - 60, a)) <= 2):
                    yield dict(base, kind="end", t=t[-1], az=az[-1], depth=d0, range=np.median(x["r"][m]))


def pairs(ev, first, second):
    """Index pairs in one file, another whale. For equal kinds each pair counts once, else the lag is signed."""
    by = {}
    for k, e in enumerate(ev):
        by.setdefault((e["station"], e["file"]), []).append(k)
    out = []
    for v in by.values():
        for a in v:
            for b in v:
                if ev[a]["kind"] == first and ev[b]["kind"] == second and a != b and (first != second or a < b):
                    if abs(turn(ev[a]["az"] - ev[b]["az"])) >= APART:
                        out.append((a, b))
    return np.array(out, int).reshape(-1, 2)


def redraw(ev, rng, n):
    """Times of the same kind of event from other files of equal length at the same recorder. (n, events)"""
    pool = {}
    for k, e in enumerate(ev):
        pool.setdefault((e["station"], e["kind"], round(e["seconds"], -2)), []).append(e["t"])
    out = np.empty((n, len(ev)))
    for k, e in enumerate(ev):
        out[:, k] = rng.choice(pool[e["station"], e["kind"], round(e["seconds"], -2)], n)
    return out


def near(t, p, signed):
    lag = t[..., p[:, 1]] - t[..., p[:, 0]]
    return (lag > 0) & (lag < NEAR) if signed else np.abs(lag) < NEAR


def score(ev, first, second, n=4000, seed=1):
    rng = np.random.default_rng(seed)
    p = pairs(ev, first, second)
    if len(p) < 5:
        return dict(pairs=len(p))
    signed = first != second
    t = np.array([e["t"] for e in ev])
    hit = near(t, p, signed)
    null = near(redraw(ev, rng, n), p, signed)
    day = np.array([ev[a]["station"] + ev[a]["file"].split(".")[1][:8] for a, _ in p])
    u, d = np.unique(day, return_inverse=True)
    o, e = np.bincount(d, hit), np.bincount(d, null.mean(0))
    b = rng.integers(0, len(u), (n, len(u)))
    ratio = o[b].sum(1) / e[b].sum(1)
    s = null.sum(1)
    return dict(pairs=len(p), days=len(u), near=int(hit.sum()), expected=s.mean(), ratio=hit.sum() / s.mean(),
                low=np.percentile(ratio, 2.5), high=np.percentile(ratio, 97.5), p_up=(1 + (s >= hit.sum()).sum()) / (n + 1),
                p_down=(1 + (s <= hit.sum()).sum()) / (n + 1))


def show(name, r):
    if "near" not in r:
        print(f"  {name:14s} {r['pairs']} pairs, too few")
    else:
        print(f"  {name:14s} {r['pairs']:4d} pairs on {r['days']:3d} station-days, {r['near']:3d} within 2 min, {r['expected']:6.1f} by chance, "
              f"ratio {r['ratio']:.2f} ({r['low']:.2f} to {r['high']:.2f}), p up {r['p_up']:.3f}, down {r['p_down']:.3f}")


TESTS = (("start then start", "start", "start"), ("end then end", "end", "end"), ("end then start", "end", "start"))


def plant(ev, first, second, share, seen, rng):
    """Another whale follows a share of the events within 10 to 100 s. We notice a follower with probability `seen`."""
    new = list(ev)
    for e in ev:
        if e["kind"] == first and rng.random() < share * seen:
            t = e["t"] + rng.uniform(10, 100)
            if t < e["seconds"] - (65 if second == "start" else 105):
                new.append(dict(e, kind=second, t=t, az=e["az"] + 180))
    return new


def planted(ev, first, second, share, seed):
    return score(plant(ev, first, second, share, SEEN, np.random.default_rng(seed)), first, second, n=1000, seed=seed)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("tracks", nargs="*")
    a.add_argument("--replay")
    a.add_argument("--csv")
    a.add_argument("--odd-weeks", action="store_true", help="odd ISO weeks without their Mondays, for the season of 2017-2018")
    a.add_argument("--plant", action="store_true")
    a.add_argument("--runs", type=int, default=1000, help="planted runs per share. The plan had 40, too few to tell 87% from 92%")
    a.add_argument("--part", default="all", choices=("all", "test", "development"))    # added after scoring, the rules above are unchanged
    a = a.parse_args()
    if a.replay:
        ev = [{k: float(v) if k in ("t", "az", "depth", "range", "seconds") else v for k, v in r.items()} for r in csv.DictReader(open(a.replay))]
    else:
        ev = []
        for f in a.tracks:
            tr = pickle.load(open(f, "rb"))
            new = list(events(tr))
            hours = sum((x["t"][-1] - x["t"][0]) for v in tr["files"].values() for x in v[0]) / 3600
            print(f"{f.split('/')[-1]}: {len(tr['files'])} files, {hours:.0f} whale-hours of clicking, "
                  + ", ".join(f"{sum(e['kind'] == k for e in new)} {k}s" for k in KINDS))
            ev += new
    if a.part != "all":
        ev = [e for e in ev if (e["station"] in DEVELOPMENT) == (a.part == "development")]
    if a.odd_weeks:
        def keep(e):
            y, w, d = stamp(e["file"]).isocalendar()
            return stamp(e["file"]) > dt.datetime(2018, 11, 1) or (w % 2 == 1 and d != 1)
        ev = [e for e in ev if keep(e)]
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["station", "file", "seconds", "kind", "t", "az", "depth", "range"])
            for e in ev:
                w.writerow([e["station"], e["file"], e["seconds"], e["kind"], f"{e['t']:.1f}", f"{e['az']:.1f}", f"{e['depth']:.0f}", f"{e['range']:.0f}"])
    print("events", {k: sum(e["kind"] == k for e in ev) for k in KINDS})
    for name, p, q in TESTS:
        show(name, score(ev, p, q))
    if a.plant:
        with Pool() as pool:
            for i, (name, p, q) in enumerate(TESTS):
                for share in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4):
                    r = pool.starmap(planted, [(ev, p, q, share, (i, round(100 * share), k)) for k in range(a.runs)], chunksize=10)
                    found = np.mean([x["p_up"] < .0167 for x in r])
                    print(f"  planted {name}, {share:.0%} followed, {SEEN:.0%} of followers noticed: median ratio {np.median([x['ratio'] for x in r]):.2f}, "
                          f"p up < .0167 in {found:.1%} of {a.runs} (standard error {np.sqrt(found * (1 - found) / a.runs):.1%})", flush=True)


if __name__ == "__main__":
    main()
