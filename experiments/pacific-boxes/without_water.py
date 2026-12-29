"""Is the likeness at Clayoquot Slope left when the water is taken out of every drift? After the score, no vote.

    python3 without_water.py TABLE.csv.gz CURRENT HEADING

The whales in pairs do go with the water of their hour (alone.py). From the drift of each whale we take what the measured current would give it at one distance, the same for all, and score the rest.
Every distance from 1.5 km up is tried and the lowest likeness counts, so the water gets its best chance. Made-up whales that only the water carries, beside a slow way of their own, at distances that
differ from whale to whale, are treated the same way. Then the current of the hour is swapped for that of another moment of the year, one shift for all pairs, to see how much is taken out by any current."""
import sys

import numpy as np

import carried
import runs_needed as R                                                      # noqa: F401
import together as T
import water

far = T.far
KM = np.r_[np.geomspace(1.5, 60, 40), 1e6]


def side(u, v, bearing):
    return u * np.cos(np.radians(bearing)) - v * np.sin(np.radians(bearing))


def least(c, da, db, ea, eb, sa, sb):
    """lowest likeness over all distances, and the distance"""
    L = np.array([carried.likeness(c, (da - np.degrees(sa) * 0.06 / km) / ea, (db - np.degrees(sb) * 0.06 / km) / eb) for km in KM])
    return L.min(0), KM[L.argmin(0)]


def main(table, folder, heading):
    files, now, rng = {k: v for k, v in T.read(table).items() if k[1].startswith("CQSH")}, water.current(folder), np.random.default_rng(1)
    r = carried.rows(files, now, float(heading))
    c, ba, ea, da, bb, eb, db, u, v, na, nb, ta, tb = r.T
    na, nb, ta, tb = (x.astype(int) for x in (na, nb, ta, tb))
    sa, sb = side(u, v, ba), side(u, v, bb)
    y, km = least(c, da, db, ea, eb, sa, sb)
    whole = carried.likeness(c, da / ea, db / eb)
    print(f"{len(r)} pairs, likeness {whole:+.2f}. Water taken out as for whales at {km:.1f} km: {y:+.2f}, the lowest of all distances")
    for d in (2, 3, 5, 10, 20):
        print(f"  at {d:2d} km {carried.likeness(c, (da - np.degrees(sa) * 0.06 / d) / ea, (db - np.degrees(sb) * 0.06 / d) / eb):+.2f}")
    heard = np.median(abs(np.r_[da, db]))
    print("made-up whales: own speed, likeness, what is left after the water is taken out (95%), as much left as in the real ones, and that among those as alike as the real ones")
    for speed in (0.05, 0.1, 0.15, 0.2, 0.3, 0.5):
        reps = 3000
        way, off, noise = rng.uniform(0, 2 * np.pi, (reps, na.max() + nb.max() + 2)), np.exp(rng.normal(0, 0.5, (reps, na.max() + nb.max() + 2))), rng.normal(0, 1, (reps, max(ta.max(), tb.max()) + 1))
        over = [s + speed * np.sin(way[:, k] - np.radians(b)) for s, k, b in ((sa, na, ba), (sb, nb, bb))]
        far_ = [o / off[:, k] for o, k in zip(over, (na, nb))]
        scale = np.median(abs(np.concatenate(far_, 1))) / heard
        p, q = (o / scale + noise[:, k] * e for o, k, e in zip(far_, (ta, tb), (ea, eb)))
        L, left = carried.likeness(c, p / ea, q / eb), least(c, p, q, ea, eb, sa, sb)[0]
        k = L >= whole
        print(f"  {speed:.2f} m/s  {np.median(L):+.2f}  {np.median(left):+.2f} ({np.percentile(left, 2.5):+.2f} to {np.percentile(left, 97.5):+.2f})  {(left >= y).mean():.1%}  {(left[k] >= y).mean():.1%} of {k.sum()}")
    hours = np.array(sorted(now))
    U, V = (np.array([now[h][i] for h in hours]) for i in (0, 1))
    begin = np.array([int(water.begin(rec) // 3600) for rec in names(files, now)])
    out = []
    for _ in range(2000):
        k = np.searchsorted(hours, hours[0] + (begin - hours[0] + rng.integers(24 * 7, len(hours) - 24 * 7)) % (hours[-1] - hours[0]))
        k = np.minimum(k, len(hours) - 1)
        out.append(least(c, da, db, ea, eb, side(U[k], V[k], ba), side(U[k], V[k], bb))[0])
    print(f"the current of another moment leaves {np.median(out):+.2f} ({np.percentile(out, 2.5):+.2f} to {np.percentile(out, 97.5):+.2f}), as little as the real one in {(np.array(out) <= y).mean():.1%}")


def names(files, now):
    """the recording of each row of carried.rows"""
    out = []
    for (rec, day), w in sorted(files.items(), key=lambda f: f[0][0]):
        if int(water.begin(rec) // 3600) in now:
            out += [rec for i in range(len(w)) for j in range(i) if len(far.pairs({(rec, day): [w[i], w[j]]})[1])]
    return out


if __name__ == "__main__":
    main(*sys.argv[1:4])
