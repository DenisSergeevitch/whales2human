#!/usr/bin/env python3
"""Looks taken after the score of silent.py. They have no vote.

  after.py FOLDER     FOLDER is the one that silent.py fetch has filled for all 32 recorders

1. The same score with the moment moved from 3 minutes before the silence to 3 minutes after it.
2. How much every listener would have to bend its course towards the silent whale to reach the upper end of the interval.
3. How far apart the listener and the silent whale are, where the table gives both places.
4. From the silences to the listeners: how many pairs each rule leaves.
5. How often a whale falls silent at each place.
6. Blake Escarpment, all four recorders, the one on which the rules were chosen included.
"""
import argparse, csv, pathlib
import numpy as np
import silent as S

MOVES, LAGS = 400, range(-180, 181, 30)


def angles(r, x):
    """Angle between the course after and the way to the silent whale, for every listener that can be told (degrees)."""
    s, G = int(S.SPAN / S.STEP), len(r.grid); i = np.round(x / S.STEP).astype(int); told = np.isfinite(r.courses(x[None])[0][0]); out = []
    for j, k in zip(*np.nonzero(told)):
        p, z, d = r.place[k, i[j]], r.place[k, i[j] + s], r.d[j]; z, d = z - (z @ p) * p, d - (d @ p) * p; out.append(np.degrees(np.arccos(np.clip(z @ d / np.linalg.norm(z) / np.linalg.norm(d), -1, 1))))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("folder", type=pathlib.Path); a = p.parse_args()
    names = sorted(r["file"][:-8] for r in csv.DictReader(open(S.HERE / "inputs.csv")) if r["file"].endswith(".parquet")); tested = [n for n in names if n != S.DEVELOPMENT]
    sets = {"tested recorders": S.load(a.folder, tested)}; sets["tested, Blake Escarpment"] = [r for r in sets["tested recorders"] if r.recorder[:3] == "BLE"]
    sets["tested, other places"] = [r for r in sets["tested recorders"] if r.recorder[:3] != "BLE"]; sets["development recorder"] = S.load(a.folder, [S.DEVELOPMENT])
    print("1. Score less chance, with the moment moved by so many seconds from 8 s after the last click\n" + " " * 44 + "SD " + "".join(f"{lag:+7d}" for lag in LAGS))
    for title, data in sets.items():
        rng = np.random.default_rng(2986); moved = [(r.x[None] + (rng.uniform(30, r.end - 30, MOVES) if r.end > 60 else np.zeros(MOVES))[:, None]) % r.end for r in data]; scores = [r.courses(x)[0] for r, x in zip(data, moved)]
        for q in (0, 1):
            base = np.nanmean(np.hstack([S.votes(s, S.pick(r, q)) for r, s in zip(data, scores)]), 1)
            true = [np.nanmean(np.concatenate([S.votes(r.courses((r.x + lag)[None])[0], S.pick(r, q))[0] for r in data])) - base.mean() for lag in LAGS]
            print(f"{title:24s} {S.QUESTIONS[q]:17s} {base.std():.3f} " + "".join(f"{v:+7.3f}" for v in true), flush=True)
    data = sets["tested recorders"]; rng = np.random.default_rng(5); t = np.radians(np.concatenate([angles(r, (r.x + rng.uniform(30, r.end - 30)) % r.end) for r in data if r.end > 60 and len(r.x)]))
    print(f"\n2. {len(t)} listeners, one for each silence, at one moved moment. If each bends its course towards the silent whale by an angle (no further than straight to it), the mean score grows by")
    print("   " + "  ".join(f"{x} degrees: {np.mean(np.cos(np.maximum(t - np.radians(x), 0)) - np.cos(t)):+.3f}" for x in (1, 2, 3, 4, 5, 6, 8, 10)))
    far = []
    for r in data:
        z = dict(np.load(a.folder / f"{r.recorder}.npz")) if r.recorder != getattr(main, "at", None) else main.z
        if r.recorder != getattr(main, "at", None): main.at, main.z, main.row = r.recorder, z, {str(n): i for i, n in enumerate(z["names"])}
        i = main.row[r.name]; known = {(int(w), int(m)): (d, h) for w, m, d, h in main.z[f"p{i}"]}; w = main.z[f"w{i}"]; numbers = [n for n in range(w.max() + 1) if (w == n).sum() >= S.ALL]
        told = np.isfinite(r.courses(r.x[None])[0][0])
        latest = lambda k, x: next((known[numbers[k], m] for m in range(int(x // 60), int(x // 60) - S.BACK - 1, -1) if (numbers[k], m) in known), None)
        for j, k in zip(*np.nonzero(told)):
            one, two = latest(r.own[j], r.x[j] - S.QUIET), latest(k, r.x[j]); q = r.place[k, int(round(r.x[j] / S.STEP))]
            if one and two: turn = np.arctan2(q[1], q[0]) - np.arctan2(r.d[j][1], r.d[j][0]); far.append((r.recorder[:3] == "BLE", np.sqrt(one[0] ** 2 + two[0] ** 2 - 2 * one[0] * two[0] * np.cos(turn) + (one[1] - two[1]) ** 2)))
            else: far.append((r.recorder[:3] == "BLE", np.nan))
    far = np.array(far); ok = np.isfinite(far[:, 1])
    print(f"\n3. {len(far)} pairs of a silence and a listener at the true moments, the distance is known for {ok.sum()}: quartiles " + ", ".join(f"{v / 1000:.1f}" for v in np.percentile(far[ok, 1], (25, 50, 75))) + f" km; {np.mean(far[ok, 1] <= 1000):.0%} within 1 km")

    left = np.zeros(6, int)
    for r in data:
        s, G = int(S.SPAN / S.STEP), len(r.grid); i = np.round(r.x / S.STEP).astype(int)
        for j in range(len(r.x)):
            for k in range(len(r.clicks)):
                if k == r.own[j]: continue
                left[0] += 1
                if i[j] - s < 0 or i[j] + s >= G or np.isnan(r.place[k, i[j]][0]) or np.isnan(r.place[k, i[j] - s][0]): continue
                left[1] += 1; q, d = r.place[k, i[j]], r.d[j]; turn = np.degrees(np.arctan2(q[1], q[0]) - np.arctan2(d[1], d[0]))
                if abs((turn + 180) % 360 - 180) < S.APART or q[2] > np.sin(np.radians(S.HIGH)): continue
                left[2] += 1; go = lambda v: np.linalg.norm(v - (v @ q) * q) >= np.sin(np.radians(S.MOVED))
                if not go(r.place[k, i[j] - s]): continue
                left[3] += 1
                if np.isnan(r.place[k, i[j] + s][0]): continue
                left[4] += 1; left[5] += go(r.place[k, i[j] + s])
    print("\n4. Pairs of a silence and another whale: {}. Heard at the moment and 60 s before, with 60 s of recording to come: {}. 15 degrees apart and at most 60 high: {}. Moved half a degree before: {}. Heard 60 s later: {}. Moved half a degree after: {}".format(*left))
    print("\n5. Place, recordings with two whales or more, hours of steady clicking, silences, an hour, listeners")
    places = {}
    for name in names:
        z = np.load(a.folder / f"{name}.npz"); row = places.setdefault((name == S.DEVELOPMENT, name[:3]), [0, 0.0, 0, 0]); row[0] += len(z["names"])
        for i in range(len(z["names"])):
            t, w = z[f"t{i}"], z[f"w{i}"]
            for n in range(w.max() + 1):
                c = t[w == n]
                if len(c) >= S.ALL: row[1] += np.minimum(np.diff(np.r_[c, np.inf]), S.QUIET)[np.arange(len(c)) + 1 - np.searchsorted(c, c - 60) >= S.BUSY].sum() / 3600
    for r in sets["tested recorders"] + sets["development recorder"]:
        row = places[r.recorder == S.DEVELOPMENT, r.recorder[:3]]; row[2] += len(r.x); row[3] += int(np.isfinite(S.votes(r.courses(r.x[None])[0], S.pick(r, 0))).sum())
    for (development, place), (n, h, s, v) in sorted(places.items()): print(f"   {'BLE2018-384' if development else place:12s} {n:5d} {h:7.1f} {s:6d} {s / h:5.0f} {v:5d}")
    blake = sets["tested, Blake Escarpment"] + sets["development recorder"]; week = np.concatenate([np.full(len(r.clicks), g) for r, g in zip(blake, S.weeks(blake))]); rng = np.random.default_rng(2986)
    moved = [(r.x[None] + (rng.uniform(30, r.end - 30, 999) if r.end > 60 else np.zeros(999))[:, None]) % r.end for r in blake]; scores = [r.courses(x)[0] for r, x in zip(blake, moved)]
    print("\n6. Blake Escarpment, four recorders")
    for q, title in ((0, "any silence"), (1, "after a speed-up"), (3, "without a speed-up")):
        base = np.nanmean(np.hstack([S.votes(s, S.pick(r, q)) for r, s in zip(blake, scores)]), 1); j = S.judge(np.concatenate([S.votes(r.courses(r.x[None])[0], S.pick(r, q))[0] for r in blake]), week, base)
        print(f"   {title:18s} {j['n']} listeners, {j['weeks']} weeks: {j['effect']:+.4f} (95% {j['low']:+.4f} to {j['high']:+.4f}), p {j['p']:.3f}")


if __name__ == "__main__": main()
