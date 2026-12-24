"""How late do we notice a dive start, how early a silence, and what does that leave of the test? Asked for in review, after the score.

    python3 late.py measure WORK events.csv onsets.csv     WORK holds NAME.pkl and NAME/clicks/ of scan.py, for example ble705
    python3 late.py score events.csv onsets.csv            events moved to the first or last click from the same direction
    python3 late.py plant events.csv onsets.csv            planted followers that are noticed as late as real whales are

measure goes back from a start, and on from an end, as long as clicks come from the same direction (5 degrees in azimuth, 6 in elevation) without a gap
over 12 s. The same is done for directions 40 degrees and more away, where no whale is tracked, to see what noise alone gives."""
import csv
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import starts

HOURS = 1.65                                                                # dive starts per hour of clicking, Watwood et al. 2006
AWAY = (40, 60, 90, 120, 150, 180, -150, -120, -90, -60, -40)


def table(path):
    return [{k: float(v) if k in ("t", "az", "depth", "range", "seconds", "late") else v for k, v in r.items()} for r in csv.DictReader(open(path))]


def tested(e):
    """the held-out part of the plan"""
    s = starts.stamp(e["file"])
    y, w, d = s.isocalendar()
    return e["station"] not in starts.DEVELOPMENT and (s.year > 2018 or s.year == 2018 and s.month > 10 or (w % 2 == 1 and d != 1))


def back(t, az, el, end, a, e):
    m = (abs(starts.turn(az - a)) < 5) & (abs(el - e) < 6) & (t < end - 0.05)
    first = end
    for u in t[m][::-1]:
        if first - u > 12:
            break
        first = u
    return end - first


def noticed(work, src):
    """starts noticed per hour of clicking in the held-out part, against 1.65 made"""
    import pickle

    hours, n = {}, {}
    for name in sorted({e["station"] for e in table(src)} - set(starts.DEVELOPMENT)):
        tr = pickle.load(open(Path(work) / f"{name.split('_')[0]}{name[-3:]}.pkl", "rb"))["files"]
        for f, (w, *_) in tr.items():
            if tested(dict(station=name, file=f)):
                hours[name[:3]] = hours.get(name[:3], 0) + sum(x["t"][-1] - x["t"][0] for x in w) / 3600
    for e in table(src):
        if e["kind"] == "start" and tested(e):
            n[e["station"][:3]] = n.get(e["station"][:3], 0) + 1
    for k, h in hours.items():
        print(f"{k}: {n.get(k, 0)} starts in {h:.0f} hours of clicking, {n.get(k, 0) / h:.2f} per hour, {n.get(k, 0) / h / HOURS:.0%} of {HOURS}")


def measure(work, src, out):
    import pickle

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
    import lander

    noticed(work, src)
    tracks, control = {}, dict(start=[], end=[])
    with open(out, "w") as f:
        f.write("station,file,kind,t,late\n")
        for e in table(src):
            name = e["station"].replace("_amar", "")
            if name not in tracks:
                short = e["station"].split("_")[0] + e["station"][-3:]
                tracks[name] = short, pickle.load(open(Path(work) / f"{short}.pkl", "rb"))
            short, tr = tracks[name]
            w = tr["files"][e["file"]][0]
            k, way = (0, 1) if e["kind"] == "start" else (-1, -1)
            x = next(q for q in w if abs(q["t"][k] - e["t"]) < 0.1 and abs(starts.turn(q["az"][k] - e["az"])) < 0.2)
            d = np.load(Path(work) / short / "clicks" / (re.sub(r"\.(flac|wav)$", "", e["file"]) + ".npz"))["d"]
            d, u = lander.directions(d, tr["cal"], 0.0)
            az, el = lander.azel(u, tr["cal"]["up"])
            part = slice(None, 15) if way > 0 else slice(-15, None)
            t, a0, e0 = d[:, 0].astype(float), np.median(x["raw_az"][part]), np.median(x["raw_el"][part])

            def go(a):                                                      # for an end the same with time reversed
                return back(way * t[::way], az[::way], el[::way], way * x["t"][k], a, e0)
            f.write(f"{e['station']},{e['file']},{e['kind']},{e['t']:.1f},{go(a0):.1f}\n")
            near = [q["raw_az"][(way * (e["t"] - q["t"]) < 130) & (way * (e["t"] - q["t"]) > -5)] for q in w]
            free = [a0 + o for o in AWAY if not any((abs(starts.turn(z - a0 - o)) < 12).any() for z in near)]
            if tested(e) and free:
                control[e["kind"]].append([np.mean([go(a) > c for a in free]) for c in (10, 30, 60, 100)])
    for k, c in control.items():
        print(f"empty directions, held-out {k}s: share with clicks beyond 10, 30, 60, 100 s", np.mean(c, 0).round(3))


def load(src, onsets):
    late = {(r["station"], r["file"], r["kind"], r["t"]): r["late"] for r in csv.DictReader(open(onsets))}
    ev = [e for e in table(src) if tested(e)]
    for e in ev:
        e["late"] = float(late[e["station"], e["file"], e["kind"], f"{e['t']:.1f}"])
    return ev


def true(e):
    return e["t"] + (e["late"] if e["kind"] == "end" else -e["late"])


def inside(e, t):
    """the edges of the plan: a start needs 25 s before it, an end 105 s after it"""
    return t >= 25 if e["kind"] == "start" else t < e["seconds"] - 105


def moved(ev):
    return [dict(e, t=true(e), late=0.0) for e in ev if inside(e, true(e))]


def plant(ev, first, second, share, seen, rng):
    """as starts.plant, but the follower reacts to the true event of A and is noticed as late, or as early, as a real whale there"""
    late = {}
    for e in ev:
        if e["kind"] == second:
            late.setdefault(e["station"], []).append(e["late"])
    new = list(ev)
    for e in ev:
        if e["kind"] == first and e["station"] in late and rng.random() < share * seen:
            t = true(e) + rng.uniform(10, 100) + rng.choice(late[e["station"]]) * (1 if second == "start" else -1)
            if 25 <= t < e["seconds"] - (65 if second == "start" else 105):
                new.append(dict(e, kind=second, t=t, az=e["az"] + 180, late=0.0))
    return new


def one(a):
    ev, p, q, share, seen, seed = a
    r = starts.score(plant(ev, p, q, share, seen, np.random.default_rng(seed)), p, q, n=1000, seed=seed)
    return r["p_up"] < 0.0167


def main():
    if sys.argv[1] == "measure":
        return measure(*sys.argv[2:])
    ev = load(*sys.argv[2:4])
    if sys.argv[1] == "score":
        for kind in starts.KINDS:
            s = [e for e in ev if e["kind"] == kind]
            for name, r in [("all", s)] + [(k, [e for e in s if e["station"][:3] == k]) for k in ("ble", "wil", "sav", "chb")]:
                print(f"{name}: {len(r)} held-out {kind}s, clicks beyond by over 10, 30, 60, 100 s:",
                      ", ".join(f"{np.mean([e['late'] > k for e in r]):.0%}" for k in (10, 30, 60, 100)))
        for label, x in (("as planned", ev), ("moved", moved(ev))):
            print(label, {k: sum(e["kind"] == k for e in x) for k in starts.KINDS})
            for name, p, q in starts.TESTS:
                starts.show(name, starts.score(x, p, q))
        return
    runs, habits = int(sys.argv[4]) if len(sys.argv) > 4 else 1000, (0.2, 0.25, 0.3, 0.4, 0.5, 0.6)
    with Pool() as pool:
        for label, x in (("events as planned, noticed late", ev), ("events moved", moved(ev))):
            print(label, flush=True)
            for i, (name, p, q) in enumerate(starts.TESTS):
                for seen in (0.5, 1 / 3, 0.25):
                    row = [np.mean(pool.map(one, [(x, p, q, h, seen, (i, round(100 * h), round(100 * seen), k)) for k in range(runs)], 10)) for h in habits]
                    print(f"  {name}, {seen:.0%} of followers noticed: habit of", ", ".join(f"{h:.0%}: {v:.1%}" for h, v in zip(habits, row)), flush=True)


if __name__ == "__main__":
    main()
