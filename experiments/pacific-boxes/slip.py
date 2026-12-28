"""Could clocks that slip slowly against each other make whales on one side of the recorder drift alike? Asked on 28 December 2026 after the score, no vote. Written and published before it was run.

    python3 slip.py            # from gate/ and tracks-2024.csv.gz, no key, a few minutes

Why it has to be asked. A slip moves every measured direction by the same small vector v per minute. A whale at bearing t then drifts by v.(-sin t, cos t) as if it swam, and two whales drift
alike by the cosine of the angle between them, which is just what the score looks for. seams.py finds jumps where files end. Clocks that go on slipping over the end make none.
How it shows. The same slip changes the length of the measured direction, which has to be 1, by v.(cos t, sin t) per minute. No swimming whale does that. For slips that have no favourite
side, both numbers are equally large in the middle. So the trend of the misfit along a track gives the size of the false drift that is possible.

1. For every track of gate/ with four minutes or more: the trend of its misfit (middle of every half minute), its error, and what is left of the spread beyond the errors: q, per minute.
   Everything else that bends the shape (a fit that is a little wrong for whales that rise) adds to q, so q is an upper limit. Also within single files of five minutes.
2. Pairs: do the misfits of two whales less than 60 degrees apart go the same way? Slips would make them.
3. What q does to the score: whales turned at random, then a slip of size q added to all whales of a stretch. The mean score of these is what the clocks can make.
4. Can it see a slip? Slips planted in the misfits have to come back in q.

5. (Added after the first run, same criterion.) Slips do have a favourite side if only one hydrophone slips, and whales could stand where its misfit is blind. So for each hydrophone alone: the
   direction it pushes in is known, its q is fitted from the misfits of the whales where they stood, and its false drift goes into the score. The frame is taken as level. (Part b was added after
   part a had given +0.057 for the third hydrophone: q contains errors of the shape, which two whales do not share. The slip of a clock they do.)

Criterion, set before the run: clocks are excluded as the cause if the mean score of step 3, with the upper end of the 95% interval of q, is below +0.05, a quarter of the score found. Else the
page says that they are not."""
import collections
from multiprocessing import Pool

import numpy as np

import runs_needed as R
import together as T
from shared_clicks import HERE, PLACES, get

far = T.far


def trend(t, y, step=30.0, least=3):
    """slope per minute and its error, from the middles of half minutes"""
    k = np.floor(t / step).astype(int)
    m = [(t[k == i].mean(), np.median(y[k == i])) for i in np.unique(k) if (k == i).sum() >= least]
    if len(m) < 6:
        return None
    x, z = np.array(m).T
    x = (x - x.mean()) / 60
    s = (x * z).sum() / (x * x).sum()
    e = z - z.mean() - s * x
    lag = max(0.0, np.corrcoef(e[1:], e[:-1])[0, 1])                      # neighbours that err alike make the slope less sure
    return s, np.sqrt((e @ e) / (len(x) - 2) / (x * x).sum() * (1 + lag) / (1 - min(lag, 0.8)))


def spread(s, e):
    """size of the true slopes behind measured ones with known errors, most likely value"""
    q = np.r_[0, np.geomspace(1e-6, 0.1, 400)]
    v = q[:, None] ** 2 + e[None] ** 2
    return q[(-0.5 * np.log(v) - s[None] ** 2 / 2 / v).sum(1).argmax()]


def interval(s, e, run, reps=1000):
    rng = np.random.default_rng(1)
    where = [np.flatnonzero(run == k) for k in np.unique(run)]
    out = [spread(s[i], e[i]) for i in (np.concatenate([where[k] for k in rng.integers(len(where), size=len(where))]) for _ in range(reps))]
    return np.percentile(out, [2.5, 97.5])


def runs(keys):
    """number of the run of dates of each (place, day)"""
    days, out, n = sorted({(p, np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:8]}")) for p, d in keys}), {}, -1
    for k, (p, d) in enumerate(days):
        n += k == 0 or p != days[k - 1][0] or d > days[k - 1][1] + np.timedelta64(1, "D")
        out[p, str(d).replace("-", "")] = n
    return out


def score(files):
    g = R.pairs(files)
    return sum(q[0].sum() for q in g) / sum(abs(q[0]).sum() for q in g)


def main():
    clicks = collections.defaultdict(list)
    for place in PLACES:
        for p in sorted((HERE / "gate").glob(f"clicks-{place}-*.csv.gz")):
            for r in get(p.name):
                if r["what"] == "kept":
                    clicks[place, r["stretch"], int(r["track"])].append((float(r["second"]), float(r["bearing"]), float(r["misfit"]) / 1000))
    clicks = {k: np.array(v) for k, v in clicks.items()}
    number = runs({(p, s[:8]) for p, s, _ in clicks})
    print("1. Trend of the misfit, as degrees of false drift per minute (0.001 of length are 0.057 degrees)")
    deg, whole = np.degrees, {}
    for what, cut in (("whole tracks", None), ("within one file", 300.0)):
        rows = []
        for (p, s, i), c in clicks.items():
            for part in ([c] if cut is None else [c[c[:, 0] < cut], c[c[:, 0] >= cut]]):
                f = trend(part[:, 0], part[:, 2]) if len(part) else None
                if f:
                    rows.append((p, s, i, *f, number[p, s[:8]]))
                    if cut is None:
                        whole[p, s, i] = f
        for place in (*PLACES, "all"):
            q = [r for r in rows if place in (r[0], "all")]
            if len(q) < 10:
                continue
            s, e, run = (np.array([r[k] for r in q]) for k in (3, 4, 5))
            a, (lo, hi) = spread(s, e), interval(s, e, run)
            print(f"   {what:16s} {place:6s} {len(q):4d} tracks in {len(set(run)):2d} runs of dates: middle size {deg(np.median(abs(s))):.4f}, middle error {deg(np.median(e)):.4f}, left beyond the errors {deg(a):.4f} ({deg(lo):.4f} to {deg(hi):.4f})")
            if cut is None and place == "all":
                top, errors = hi, e
    files = T.read(HERE / "tracks-2024.csv.gz")
    z = np.array([abs(np.polyfit(w[:, 0] / 60, w[:, 1], 1)[0]) for v in files.values() if len(v) > 1 for w in v if len(w) >= 4])
    print(f"   The whales of these stretches drift by {np.median(z):.4f} degrees a minute in the middle")

    print("\n2. Do the misfits of two whales go the same way? Product of the two trends, each by its error and cut at 3")
    byst = collections.defaultdict(list)
    for (p, s, i), f in whole.items():
        byst[p, s].append((np.clip(f[0] / f[1], -3, 3), np.degrees(np.angle(np.exp(1j * np.radians(clicks[p, s, i][:, 1])).mean())), number[p, s[:8]]))
    for name, lo, hi in (("12 to 60 degrees", 12, 60), ("60 to 180 degrees", 60, 181)):
        pr = [(a[0] * b[0], a[2]) for v in byst.values() for k, a in enumerate(v) for b in v[:k] if lo <= abs(float(far.turn(a[1] - b[1]))) < hi]
        y, run = np.array(pr).T
        rng, u = np.random.default_rng(2), np.unique(run)
        N, M = np.array([y[run == k].sum() for k in u]), np.array([abs(y[run == k]).sum() for k in u])
        b = rng.integers(len(u), size=(4000, len(u)))
        l, h = np.percentile(N[b].sum(1) / M[b].sum(1), [2.5, 97.5])
        print(f"   {name}: {y.sum() / abs(y).sum():+.2f} ({l:+.2f} to {h:+.2f}), {len(y)} pairs in {len(u)} runs of dates")

    print("\n3. What such a slip does to the score. Whales turned at random, then one slip for all whales of a stretch, 300 tries each")
    rng = np.random.default_rng(3)
    two = {k: v for k, v in files.items() if len(v) > 1}
    print(f"   score of the paired stretches as they are {score(two):+.3f}")
    for name, q in (("no slip", 0.0), ("upper limit of 1", top), ("0.02 degrees a minute", np.radians(0.02)), ("0.05 degrees a minute", np.radians(0.05)), ("0.1 degrees a minute", np.radians(0.1))):
        got = []
        for _ in range(300):
            new = {}
            for k, v in two.items():
                a, b = deg(rng.normal(0, q, 2)) if q else (0.0, 0.0)
                new[k] = []
                for w in v:
                    x, mid = w.copy(), np.radians(w[:, 1].mean())
                    x[:, 1] = w[:, 1] if rng.random() < 0.5 else 2 * w[:, 1].mean() - w[:, 1]
                    x[:, 1] += (b * np.cos(mid) - a * np.sin(mid)) * (w[:, 0] - 300) / 60
                    new[k].append(x)
            got.append(score(new))
        print(f"   {name:22s} ({deg(q):.4f}): {np.mean(got):+.3f} on average, as much as found or more in {np.mean(np.array(got) >= 0.212):.1%}")

    print("\n4. Would step 1 see a slip? Planted in the misfits of all tracks, 100 tries: size found, middle of the tries")
    s = np.array([f[0] for f in whole.values()])
    for d in (0.005, 0.01, 0.02, 0.05):
        print(f"   {d:.3f} degrees a minute: {deg(np.median([spread(s + rng.normal(0, np.radians(d), len(s)), errors) for _ in range(100)])):.4f}")

    print("\n5. One hydrophone alone slips, the same one at all places. Upper limits (97.5%) in microseconds a minute, and what they do to the score")
    print("   a: from all that is left of the misfits, as in 1. b: from the part that two whales of a stretch share, as they must if clocks do it")
    global SEE
    import box
    box.use(641)
    L = box.L
    move = -L.C * 1e-6 * L.PINV @ np.array([[(j == h) - (i == h) for h in range(4)] for i, j in L.PAIRS], float)       # x, y, z for 1 microsecond at each
    SEE = view(box)
    names = list(whole)
    at = np.array([SEE[0](np.degrees(np.angle(np.exp(1j * np.radians(clicks[k][:, 1])).mean()))) for k in names])
    run = np.array([number[p, s[:8]] for p, s, _ in names])
    same = collections.defaultdict(list)
    for k, n in enumerate(names):
        same[n[:2]].append(k)
    A, B = np.array([(a, b) for v in same.values() for m, a in enumerate(v) for b in v[:m]]).T
    where, wherep = [np.flatnonzero(run == k) for k in np.unique(run)], [np.flatnonzero(run[A] == k) for k in np.unique(run[A])]
    draw = lambda w: np.concatenate([w[k] for k in rng.integers(len(w), size=len(w))])
    for h in range(4):
        push = move[:, h]
        see = at @ push

        def fit(i):
            q = np.r_[0, np.geomspace(1e-3, 30, 200)]
            v = (q[:, None] * see[i][None]) ** 2 + errors[i][None] ** 2
            return q[(-0.5 * np.log(v) - s[i][None] ** 2 / 2 / v).sum(1).argmax()]

        both, w = see[A] * see[B], 1 / ((errors[A] ** 2 + 0.0004 ** 2) * (errors[B] ** 2 + 0.0004 ** 2))

        def share(i):
            return (w[i] * s[A[i]] * s[B[i]] * both[i]).sum() / (w[i] * both[i] ** 2).sum()                          # square of the size, below 0 if they go against each other

        if abs(see).max() < 1e-6:
            print(f"   hydrophone {h + 1}: pushes straight up or down. No misfit shows it, and it moves no bearing of a whale that is heard flat")
            continue
        a = np.percentile([fit(draw(where)) for _ in range(500)], 97.5)
        b2 = np.percentile([share(draw(wherep)) for _ in range(4000)], [2.5, 97.5])
        for name, best, top in (("a", fit(np.arange(len(s))), a), ("b", np.sign(share(np.arange(len(A)))) * abs(share(np.arange(len(A)))) ** 0.5, max(b2[1], 0) ** 0.5)):
            with Pool(3) as pool:
                got = np.array(pool.starmap(pushed, [(two, push, top, 1000 * h + t) for t in range(300)], chunksize=10))
            print(f"   hydrophone {h + 1}, {name}: {best:+.2f}, upper limit {top:.2f}: score {got.mean():+.3f} on average, as much as found or more in {(got >= 0.212).mean():.1%}", flush=True)


SEE = None


def view(box):
    """direction in the frame, taken as level, of a bearing, and the bearing of a direction"""
    up = np.array([0, 0, 1.0])
    ring = np.array([[np.cos(t), np.sin(t), 0] for t in np.linspace(0, 2 * np.pi, 3601)[:-1]])
    b = far.turn(box.bearing(ring, up))
    o = np.argsort(b, kind="stable")
    return lambda x: ring[o][np.searchsorted(b[o], far.turn(x)).clip(0, 3599)], lambda u: box.bearing(u[None], up)[0]


def pushed(two, push, size, seed):
    rng, new = np.random.default_rng(seed), {}
    look, back = SEE
    for k, v in two.items():
        slip, new[k] = rng.normal(0, size), []
        for w in v:
            x, mean = w.copy(), w[:, 1].mean()
            u = look(mean)
            x[:, 1] = w[:, 1] if rng.random() < 0.5 else 2 * mean - w[:, 1]
            x[:, 1] += float(far.turn(back(u + 0.01 * push) - back(u))) * 100 * slip * (w[:, 0] - 300) / 60
            new[k].append(x)
    return score(new)

if __name__ == "__main__":
    main()
