"""How alike would the current alone make whales that swim each its own way? For the pairs at Clayoquot Slope and the current measured 3.7 km away in the same hour. Written after the score, no vote.

    python3 carried.py TABLE.csv.gz CURRENT HEADING

water.py needed a distance of the whales, and 3 km was a guess. Here none is needed. A whale swims at a speed we choose, in a direction of its own, and the water of that hour is added.
The distance is then the one at which such whales drift past the recorder as fast as the real ones do. Each made-up whale keeps the bearing, the time and the error of the real one, and one direction of its own as long as it is the same whale (within two hours and 30 degrees, as in the score).
A track that is in several pairs has one error in all of them. The first version drew it anew for each pair, which Codex found (note C56)."""
import sys

import numpy as np

import runs_needed as R
import together as T
import water

far = T.far


def rows(files, now, heading):
    """per pair: cosine, both bearings (compass), errors and drifts in degrees a minute, current to the east and north, the numbers of both whales, and of both tracks"""
    out, name, who, track = [], R.chains(files), {}, {}
    for (rec, day), whales in sorted(files.items(), key=lambda f: f[0][0]):
        cur = now.get(int(water.begin(rec) // 3600))
        if cur is None:
            continue
        for i in range(len(whales)):
            for j in range(i):
                _, x = far.pairs({(rec, day): [whales[i], whales[j]]})
                if not len(x):
                    continue
                a, b = whales[i], whales[j]
                lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
                r = []
                for w in (a, b):
                    p = w[(w[:, 0] >= lo) & (w[:, 0] <= hi)]
                    t = (p[:, 0] - p[:, 0].mean()) / 60
                    k = (t @ p[:, 1]) / (t @ t)
                    e = p[:, 1] - p[:, 1].mean() - k * t
                    r += [p[:, 1].mean() + heading, np.sqrt(2 * max((e @ e) / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t)), k]
                out.append((x[0][0], *r, *cur, *(who.setdefault(name.get((rec, k), (rec, k)), len(who)) for k in (i, j)), *(track.setdefault((rec, k), len(track)) for k in (i, j))))
    return np.array(out)


def likeness(c, a, b):
    y = c * np.clip(a, -far.CUT, far.CUT) * np.clip(b, -far.CUT, far.CUT)
    return y.sum(-1) / abs(y).sum(-1)


def main(table, folder, heading):
    files = {k: v for k, v in T.read(table).items() if k[1].upper().startswith("CQSH") or "CQSH" in k[0].upper()}
    r, rng = rows(files, water.current(folder), float(heading)), np.random.default_rng(1)
    c, ba, ea, da, bb, eb, db, u, v, na, nb, ta, tb = r.T
    n, tracks = np.column_stack([na, nb]).astype(int).T, np.column_stack([ta, tb]).astype(int).T
    heard = np.median(abs(np.r_[da, db]))
    side = [u * np.cos(np.radians(x)) - v * np.sin(np.radians(x)) for x in (ba, bb)]
    real = likeness(c, da / ea, db / eb)

    def world(speed, times=1.0, reps=4000):
        """distance in km and the likeness of made-up whales, the current taken `times` as strong"""
        way = rng.uniform(0, 2 * np.pi, (reps, n.max() + 1))
        over = [times * s + speed * np.sin(way[:, k] - np.radians(b)) for s, k, b in zip(side, n, (ba, bb))]
        km = np.degrees(np.median(abs(np.concatenate(over, 1)))) * 60 / heard / 1e3
        noise = rng.normal(0, 1, (reps, tracks.max() + 1))
        return km, likeness(c, *(np.degrees(s) * 60 / (km * 1e3) / e + noise[:, k] for s, e, k in zip(over, (ea, eb), tracks)))

    print(f"{len(r)} pairs of {n.max() + 1} whales with a current of the same hour. Likeness heard {real:+.2f}. Drift in the middle {heard:.3f} degrees a minute, current across the line of sight {np.median(abs(np.r_[side[0], side[1]])):.3f} m/s in the middle")
    print("speed through the water, distance that goes with it, likeness by the current alone (95% of 4,000 tries), as high as heard in")
    for speed in (0, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5):
        km, L = world(speed)
        print(f"  {speed:4.2f} m/s  {km:5.1f} km   {np.median(L):+.2f} ({np.percentile(L, 2.5):+.2f} to {np.percentile(L, 97.5):+.2f})   {(L >= real).mean():.1%}")
    print("a stronger current and whales that swim 1 m/s")
    for times in (2, 3, 4, 5, 6, 8, 10):
        km, L = world(1.0, times)
        print(f"  {times:2d} times, {times * np.median(np.hypot(u, v)):.2f} m/s in the middle: {np.median(L):+.2f} ({np.percentile(L, 2.5):+.2f} to {np.percentile(L, 97.5):+.2f})   {(L >= real).mean():.1%}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
