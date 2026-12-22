"""The rank score of formation.py with a course the scored pair had no part in.

    python3 others.py tracks.pkl [tracks.pkl ...] [--table recordings.csv]

formation.py takes the course from all whales of a recording, the pair included. Here it comes from the other whales of the recording, or
from other recordings of the site up to 1.5 h away. The null keeps every position and gives each station-day a random course."""
import argparse

import numpy as np

from formation import DEPTH, course, place
from heading import axis, boot, evidence, read

NEAR = 1.5  # h


def pairs(files):
    """recording, both whales, direction of the line between them, for each minute"""
    out = []
    for n, f in enumerate(files):
        for a, b in np.argwhere(np.triu(f["apart"])):
            for k in range(0, len(f["v"][0]), 2):
                p, q = (place(f["whales"][z], k, DEPTH[f["station"]]) for z in (a, b))
                if p and q and max(p[3], q[3]) <= 2500:
                    out.append((n, a, b, np.arctan2(p[1] - q[1], p[0] - q[0])))
    return out


def fields(files, speeds, keys, how):
    """Course per recording and pair, or None when fewer than the least number of whales show one."""
    seen = [[v for v in vs if evidence(v)[2] >= 2] for vs in speeds]
    out = {}
    for n, a, b in keys:
        f = files[n]
        use = [v for m, g in enumerate(files) if m != n and g["station"] == f["station"] and abs(g["hour"] - f["hour"]) <= NEAR for v in seen[m]]
        own = [v for z, v in enumerate(speeds[n]) if z not in (a, b) and evidence(v)[2] >= 2]
        use, least = {"everyone in the recording": (speeds[n], 1), "others in the recording": (own, 1), "other recordings only": (use, 2)}[how]
        out[n, a, b] = course(use) if len(use) >= least else None
    return out


def score(rows, u):
    g = [u[r[:3]] is not None for r in rows]
    c = np.array([u[r[:3]] for r, q in zip(rows, g) if q])
    w = (c ** 2).sum(1)
    return np.array(g), w * np.cos(2 * (np.array([r[3] for r, q in zip(rows, g) if q]) - np.arctan2(c[:, 1], c[:, 0]))), w


def random_days(files, rng, group=0.6, own=0.6, jitter=0.4):
    """Sideways speeds as measured, for groups that keep one random course per station-day"""
    way, out = {}, []
    for f in files:
        th, fake = way.setdefault(f["day"], rng.uniform(0, 2 * np.pi)), []
        for v in f["v"]:
            v, vel = v.copy(), group * np.array([np.cos(th), np.sin(th)]) + rng.normal(0, own, 2)
            g = np.isfinite(v[:, 0])
            v[g, 0] = axis(v[g, 2]) @ vel + rng.normal(0, jitter, g.sum())
            fake.append(v)
        out.append(fake)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--table")
    a = p.parse_args()
    files = [f for path in a.tracks for f in read(path)]
    rows = pairs(files)
    keys, day = sorted({r[:3] for r in rows}), np.array([files[r[0]]["day"] for r in rows])
    real, sums = [f["v"] for f in files], {}
    draws = [random_days(files, np.random.default_rng(s)) for s in range(500)]
    for how in ("everyone in the recording", "others in the recording", "other recordings only"):
        g, s, w = score(rows, fields(files, real, keys, how))
        v, ci, n, each, share, name = boot(day[g], s, w)
        null = []
        for fake in draws:
            _, x, y = score(rows, fields(files, fake, keys, how))
            null.append(x.sum() / y.sum())
        print(f"{how:26s} {v:+.3f}  95% [{ci[0]:+.3f}, {ci[1]:+.3f}]  {g.sum()} pair-minutes, {len({r[0] for r, q in zip(rows, g) if q})} recordings, "
              f"{n} station-days, {(each < 0).sum()} below 0, largest {share.max():.0%}\n{'':26s} random days {np.mean(null):+.3f} sd {np.std(null):.3f}, "
              f"one-sided p {(1 + (np.array(null) <= v).sum()) / 501:.4f}", flush=True)
        top = name[share.argmax()]
        v, ci, *_ = boot(day[g][day[g] != top], s[day[g] != top], w[day[g] != top])
        print(f"{'':26s} without {top} {v:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]")
        sums[how] = np.zeros(len(rows)), np.zeros(len(rows))
        sums[how][0][g], sums[how][1][g] = s, w
    if a.table:
        rec = np.array([r[0] for r in rows])
        with open(a.table, "w") as f:
            f.write("recording,station_day,pair_minutes,weight,score_sum,weight_other_whales,score_sum_other_whales,"
                    "weight_other_recordings,score_sum_other_recordings\n")
            for n in sorted(set(rec)):
                m = rec == n
                f.write(f"{files[n]['name'].split('/')[-1]},{files[n]['day']},{m.sum()}," + ",".join(f"{w[m].sum():.4f},{s[m].sum():.4f}" for s, w in sums.values()) + "\n")


if __name__ == "__main__":
    main()
