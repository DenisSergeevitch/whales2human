"""Do whales heard at the same time drift round a box array as if they swam one way? First question of plan.md. Bearings only.

    python3 together.py track WORK [JOBS]                    WORK/clicks of hear.py -> WORK/together.pkl
    python3 together.py count WORK [WORK ...]                recordings, whales, runs of dates with pairs. Prints no drift
    python3 together.py write TABLE.csv.gz WORK [WORK ...]   one row per whale and half minute
    python3 together.py score TABLE.csv.gz                   the score, judged by turning whales, and the checks

Tracks, drift, pairs and score are those of ../adeon/far.py. Changed on the development half, because whales here are far and the bearings sharp: see BLOCK to GAP. Whales turned round as in runs_needed.py."""
import csv
import gzip
import json
import pickle
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import archive as A
import box

L = box.L
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
import far  # noqa: E402

REPS = 10000
BLOCK, HALF, LINK, GAP = 600, 1.5, 2.0, 90.0                                 # s, degrees, degrees, s. In far.py: one recording, 3, 3, 60. Clicks from 7.8 dB on, there 11.8


def begin(stem):
    return datetime.strptime(stem[:15], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp() + int(stem[16:19]) / 1e3


def blocks(work):
    """Sets that follow each other, joined into stretches that start at full ten minutes: [stamp of the block, [(path, seconds after its start)]]"""
    out = {}
    for p in sorted(q for q in (work / "clicks").glob("*.npz") if ".tmp" not in q.name):
        t = begin(p.stem)
        out.setdefault(int(t // BLOCK * BLOCK), []).append((p, t - t // BLOCK * BLOCK))
    return [(datetime.fromtimestamp(k, timezone.utc).strftime("%Y%m%dT%H%M%S"), v) for k, v in sorted(out.items())]


def rows(parts):
    got = []
    for p, late in parts:
        with np.load(p) as z:
            d = z["d"].astype(float)
        if len(d):
            d[:, 0] += late
            got.append(d)
    return np.concatenate(got) if got else np.zeros((0, 10))


def follow(d, cal):
    """as tracks() of far.py, but with its constants given here. All tracks found, the clicks (time, bearing) on them, and why some do not count: {number: "machine" or number of the track it repeats}"""
    d, u = L.directions(d, cal, box.SNR)
    keep = d[:, 8] < far.KHZ
    d, u = d[keep], u[keep]
    if len(d) < 40:
        return [], None, None, {}
    t, az = d[:, 0], far.turn(box.bearing(u, cal["up"]))
    grid, seen = np.arange(-180, 180, HALF / 3), []
    for a in np.arange(0, BLOCK - far.WINDOW + 1, far.STEP):
        m = (t >= a) & (t < a + far.WINDOW)
        if m.sum() < far.CLICKS:
            continue
        x, tt = az[m], t[m]
        count = (abs(far.turn(x[:, None] - grid)) < HALF).sum(0)
        while count.max() >= far.CLICKS:
            g = grid[count.argmax()]
            k = abs(far.turn(x - g)) < HALF
            if far.steady(tt[k]) >= far.STEADY:
                seen.append((a + far.WINDOW / 2, g + np.median(far.turn(x[k] - g))))
            count[abs(far.turn(grid - g)) < 2 * HALF] = 0
    out = []
    for s, b in seen:
        near = [w for w in out if 0 < s - w[-1][0] <= GAP and abs(far.turn(b - w[-1][1])) < LINK]
        if near:
            w = min(near, key=lambda w: abs(far.turn(b - w[-1][1])))
            w.append((s, w[-1][1] + float(far.turn(b - w[-1][1]))))
        else:
            out.append([(s, b)])
    out = [np.array(w) for w in out if len(w) >= far.LENGTH]
    own = [clicks(t, az, w) for w in out]
    twice = {i: "machine" for i, q in enumerate(own) if machine(q)}
    if len(out) > 1:
        for i in range(len(out)):
            for j in range(i):
                if echo(own[i], own[j]):
                    a, b = (i, j) if len(own[i]) < len(own[j]) else (j, i)
                    twice.setdefault(a, b)
    return out, t, az, twice


def tracks(d, cal):
    """the tracks that count, and how many do not"""
    out, _, _, twice = follow(d, cal)
    return [w for i, w in enumerate(out) if i not in twice], len(twice)


def clicks(t, az, w):
    """times of the clicks on a track, arrivals closer than 0.12 s once"""
    m = (t > w[0, 0] - far.WINDOW / 2) & (t < w[-1, 0] + far.WINDOW / 2)
    t = np.sort(t[m][abs(far.turn(az[m] - np.interp(t[m], w[:, 0], w[:, 1]))) < HALF])
    return t[np.r_[True, np.diff(t) > 0.12]] if len(t) else t


def machine(t, spread=0.01):
    """Intervals alike to 1% in at least half of the minutes: no whale clicks like that. Holes are passed over, intervals farther than a fifth from the middle one do not count"""
    yes = n = 0
    for s in np.arange(t[0], t[-1], 60.0) if len(t) else ():
        d = np.diff(t[(t >= s) & (t < s + 60)])
        d = d[abs(d / np.median(d) - 1) < 0.2] if len(d) else d
        if len(d) >= far.STEADY:
            n += 1
            yes += 1.48 * np.median(abs(d - np.median(d))) < spread * np.median(d)
    return n > 0 and yes >= n / 2


def echo(a, b, most=8.0, width=0.02, share=0.4):
    """Is one track the echo of the other, from a wall of rock? Then their clicks match at one delay, which may change slowly. Asked minute by minute."""
    yes = n = 0
    for s in np.arange(max(a[0], b[0]) if len(a) and len(b) else 0, min(a[-1], b[-1]) if len(a) and len(b) else 0, 60.0):
        p, q = a[(a >= s) & (a < s + 60)], b[(b >= s - most) & (b < s + 60 + most)]
        inside = ((b >= s) & (b < s + 60)).sum()
        if min(len(p), inside) < 12:
            continue
        d = q[None] - p[:, None]
        near, late, hits = abs(d) < most, np.broadcast_to(p[:, None] - s, d.shape), 0
        for slope in np.arange(-5, 6) * 3e-4:                                # s per s, the way to the wall gets longer or shorter by up to 2 m/s
            e = np.sort((d - slope * late)[near])
            hits = max(hits, (np.searchsorted(e, e + width) - np.arange(len(e))).max(initial=0))
        n += 1
        yes += hits >= share * min(len(p), inside)
    return n > 0 and yes >= max(1, n / 2)


def one(a):
    stamp, parts, cal = a
    d = rows(parts)
    return stamp, tracks(d, cal) if 60 <= len(d) <= 80000 else ([], 0)


def track(work, jobs):
    place = json.loads((work / "sets.json").read_text())["place"]
    box.use(A.PLACES[place])
    todo, tables = blocks(work), []
    for _, parts in todo:
        d = rows(parts)
        if len(d) <= 80000 and (d[:, 8] < 4.2).sum() >= 30:
            tables.append(d[d[:, 8] < 4.2])
    cal = box.calibrate(tables, A.PLACES[place])
    with Pool(jobs) as pool:
        r = list(pool.imap_unordered(one, [(k, parts, cal) for k, parts in todo], chunksize=8))
    got = {k: v for k, (v, _) in r if v}
    pickle.dump(dict(place=place, cal=cal, files=dict(sorted(got.items())), heard=len(todo)), open(work / "together.pkl", "wb"))
    print(place, len(todo), "stretches of ten minutes,", f"{cal['on_ellipsoid']:.1%} of {cal['clicks']} loud clicks fit the array. Shape {np.round(cal['T'], 3).tolist()}, vertical {np.round(cal['up'], 3).tolist()}, echo delays off by {cal['delay_error'] * 1e3:.0f} ms, {sum(n for _, (_, n) in r)} tracks left out as machines or as echoes of another")


def name(place, stem):
    """names as far.py and runs_needed.py want them: recorder.stamp, group and date"""
    return f"{place}.{stem[:15]}Z", f"{place}{stem[:8]}"


def together(works):
    out = {}
    for w in works:
        r = pickle.load(open(w / "together.pkl", "rb"))
        out.update({name(r["place"], k): v for k, v in r["files"].items()})
    return out


def write(path, files):
    with gzip.open(path, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recording,day,whale,second,bearing".split(","))
        for (rec, day), whales in files.items():
            for i, x in enumerate(whales):
                w.writerows([rec, day, i, f"{s:.0f}", f"{b:.2f}"] for s, b in x)


def read(path):
    out = {}
    for r in csv.DictReader(gzip.open(path, "rt")):
        out.setdefault((r["recording"], r["day"]), {}).setdefault(int(r["whale"]), []).append((float(r["second"]), float(r["bearing"])))
    return {k: [np.array(w) for w in v.values()] for k, v in out.items()}


def count(files):
    import runs_needed as R
    n = [len(v) for v in files.values()]
    g = R.pairs(files)
    print(f"{sum(n)} tracks in {len(n)} recordings with a whale, {sum(x > 1 for x in n)} with two or more")
    print(f"{len(g)} runs of dates with pairs, {sum(len(q[0]) for q in g)} pairs of {sum(q[3] for q in g)} whales. Pairs per run: {sorted((len(q[0]) for q in g), reverse=True)}")


def score(files):
    import runs_needed as R
    g = R.pairs(files)
    y, m = sum(q[0].sum() for q in g), sum(abs(q[0]).sum() for q in g)
    R.rng = np.random.default_rng(2)
    turned = sum(R.turned(q, REPS) for q in g)
    print(f"all pairs: {y / m:+.2f}, turned whales reach it in {(turned >= y - 1e-9).mean():.2%}, 95% of them below {np.percentile(turned, 95) / m:+.2f}. {sum(len(q[0]) for q in g)} pairs, {len(g)} runs of dates")
    N, M = np.array([q[0].sum() for q in g]), np.array([abs(q[0]).sum() for q in g])
    b = R.rng.integers(len(g), size=(REPS, len(g)))
    lo, hi = np.percentile(N[b].sum(1) / M[b].sum(1), [2.5, 97.5])
    s = R.rng.choice([-1.0, 1.0], (REPS, len(g)))
    print(f"without a vote: runs drawn again {lo:+.2f} to {hi:+.2f}, whole runs turned reach it in {(s @ N >= y - 1e-9).mean():.2%}, {(N > 0).sum()} of {len(g)} runs above 0")
    k = M.argmax()
    print(f"without the heaviest run ({M[k] / m:.0%} of the weight): {(y - N[k]) / (m - M[k]):+.2f}")
    _, x = far.pairs(files)
    for what, w in (("less than 90 degrees apart", x[:, 0] > 0), ("more than 90 degrees apart", x[:, 0] < 0), ("less than 60", x[:, 0] > 0.5), ("60 to 120", abs(x[:, 0]) <= 0.5), ("more than 120", x[:, 0] < -0.5)):
        if w.sum():
            p = x[w, 1] * x[w, 2]
            print(f"  {what:27s} score {(x[w, 0] * p).sum() / abs(x[w, 0] * p).sum():+.2f}, plain product {p.sum() / abs(p).sum():+.2f}, {w.sum()} pairs")


def main():
    what, *a = sys.argv[1:]
    if what == "track":
        track(Path(a[0]), int((a[1:] + ["2"])[0]))
    elif what == "count":
        count(together(map(Path, a)))
    elif what == "write":
        write(a[0], together(map(Path, a[1:])))
    else:
        score(read(a[0]))


if __name__ == "__main__":
    main()
