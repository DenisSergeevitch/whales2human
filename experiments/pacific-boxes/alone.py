"""Does the water carry each whale at Clayoquot Slope? Then its drift past the recorder follows the current of its hour, whether it has company or not. After the score, no vote.

    python3 alone.py TABLE.csv.gz CURRENT HEADING

For every track: drift by its error, cut at 3 (z), and the current across the line of sight in the same hour (s). Score sum(z s) / sum|z s|, +1 if every whale goes the way of the water.
Chance: every whale's drift turned round or not at random, one turn for a whale through its recordings. Beside it made-up whales that swim at a chosen speed, each its own way, with the water added,
at the distance at which they drift as fast as the real ones (carried.py). A wrong compass of the frame would hide water that carries. So at the end the frame is turned to where the score is highest, for real and made-up whales alike, and other layers of water are tried. The current is that of 700 to 1,100 m, 3.7 km away. 'slowly': the mean of the 25 hours around, 'tide': the rest."""
import sys

import numpy as np

import runs_needed as R
import together as T
import water

far = T.far


def table(files, now, heading):
    """per track of six windows or more: bearing, error, drift, currents (hour; mean of 25 hours), number of the whale, in a pair or not, date"""
    name, who, out = R.chains(files), {}, []
    for (rec, day), whales in sorted(files.items(), key=lambda f: f[0][0]):
        h = int(water.begin(rec) // 3600)
        cur, day25 = now.get(h), [now[k] for k in range(h - 12, h + 13) if k in now]
        if cur is None or len(day25) < 20:
            continue
        paired = {i for i in range(len(whales)) for j in range(len(whales)) if i != j and len(far.pairs({(rec, day): [whales[i], whales[j]]})[0])}
        for i, w in enumerate(whales):
            if len(w) < 6:
                continue
            t = (w[:, 0] - w[:, 0].mean()) / 60
            k = (t @ w[:, 1]) / (t @ t)
            e = w[:, 1] - w[:, 1].mean() - k * t
            err = np.sqrt(2 * max((e @ e) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t))
            out.append((w[:, 1].mean() + heading, err, k, *cur, *np.mean(day25, 0), who.setdefault(name.get((rec, i), (rec, i)), len(who)), i in paired, h // 24))
    return np.array(out, float)


def score(z, s):
    y = z * s
    return y.sum(-1) / abs(y).sum(-1)


def main(path, folder, heading):
    files = {k: v for k, v in T.read(path).items() if k[1].startswith("CQSH")}
    r = table(files, water.current(folder), float(heading))
    for name, keep in (("all whales", r[:, 0] > -1e9), ("whales in no pair of the score", r[:, 8] == 0), ("whales in a pair of the score", r[:, 8] == 1)):
        b, err, k, u, v, um, vm, who, _, day = r[keep].T
        who = np.unique(who, return_inverse=True)[1]
        rng, a, z = np.random.default_rng(1), np.radians(b), np.clip(k / err, -far.CUT, far.CUT)
        hour, slow = u * np.cos(a) - v * np.sin(a), um * np.cos(a) - vm * np.sin(a)
        print(f"{name}: {len(b)} tracks of {who.max() + 1} whales on {len(set(day))} dates, drift in the middle {np.median(abs(k)):.3f} degrees a minute")
        turn = rng.choice([-1, 1], (10000, who.max() + 1))[:, who]
        u_, i_ = np.unique(day, return_inverse=True)
        for lab, s in (("current of the hour", hour), ("  slowly", slow), ("  tide", hour - slow)):
            real = score(z, s)
            N, M = np.bincount(i_, z * s), np.bincount(i_, abs(z * s))
            d = rng.integers(len(u_), size=(10000, len(u_)))
            lo, hi = np.percentile(N[d].sum(1) / M[d].sum(1), [2.5, 97.5])
            print(f"  {lab:20s} {real:+.2f} ({lo:+.2f} to {hi:+.2f}), turned whales reach it in {(score(turn * z, s) >= real - 1e-9).mean():.1%}")
        real = score(z, hour)
        for speed in (0, 0.1, 0.15, 0.2, 0.3, 0.5, 1.0):
            way = rng.uniform(0, 2 * np.pi, (4000, who.max() + 1))[:, who]
            over = hour + speed * np.sin(way - a)
            km = np.degrees(np.median(abs(over))) * 60 / np.median(abs(k)) / 1e3
            L = score(np.clip(np.degrees(over) * 60 / (km * 1e3) / err + rng.normal(0, 1, over.shape), -far.CUT, far.CUT), hour)
            print(f"  carried, own speed {speed:4.2f} m/s, {km:4.1f} km away: {np.median(L):+.2f} ({np.percentile(L, 2.5):+.2f} to {np.percentile(L, 97.5):+.2f}), as low as heard in {(L <= real).mean():.1%}")
    print("the frame turned to where the score is highest, all whales")
    turns, best = np.radians(np.arange(0, 360, 10)), {}
    b, err, k, u, v, um, vm, who, _, day = r.T
    who, a, z = np.unique(who, return_inverse=True)[1], np.radians(b), np.clip(k / err, -far.CUT, far.CUT)
    side = np.array([u * np.cos(a + t) - v * np.sin(a + t) for t in turns])
    s = np.array([score(z, x) for x in side])
    print(f"  heard: {s.max():+.2f} with {np.degrees(turns[s.argmax()]):.0f} degrees more, {s[0]:+.2f} as written")
    for speed in (0.1, 0.15, 0.2, 0.3, 0.5, 1.0):
        way = rng.uniform(0, 2 * np.pi, (2000, who.max() + 1))[:, who]
        over = side[0] + speed * np.sin(way - a)
        km = np.degrees(np.median(abs(over))) * 60 / np.median(abs(k)) / 1e3
        y = np.clip(np.degrees(over) * 60 / (km * 1e3) / err + rng.normal(0, 1, over.shape), -far.CUT, far.CUT)
        L = np.max([score(y, x) for x in side], 0)
        print(f"  carried, own speed {speed:4.2f} m/s: {np.median(L):+.2f} ({np.percentile(L, 2.5):+.2f} to {np.percentile(L, 97.5):+.2f}), as low as heard in {(L <= s.max()).mean():.1%}")
    print("other layers, all whales, frame as written")
    for top, bottom in ((620, 800), (800, 1000), (1000, 1200)):
        water.TOP, water.BOTTOM = top, bottom
        q = table(files, water.current(folder), float(heading))
        a = np.radians(q[:, 0])
        print(f"  {top} to {bottom} m: {score(np.clip(q[:, 2] / q[:, 1], -far.CUT, far.CUT), q[:, 3] * np.cos(a) - q[:, 4] * np.sin(a)):+.2f}, {len(q)} tracks, middle speed {np.median(np.hypot(q[:, 3], q[:, 4])):.2f} m/s")


if __name__ == "__main__":
    main(*sys.argv[1:4])
