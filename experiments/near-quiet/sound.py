"""Made after the score, asked for by the review of #2859. Are slow clicks lost in the sound when other whales are near? See plan-sound.md.

    python3 sound.py rows WORK OUT [PLACE]     loudness of the real steady rows, in dB above the usual noise of their day, to OUT/rows.csv
    python3 sound.py waves WORK OUT [PLACE]    wave forms of real slow clicks, from the audio, to OUT/waves.npy
    python3 sound.py run WORK OUT [PLACE]      made-up rows added to the sound of the days that carry the result, OUT/found.csv
    python3 sound.py score OUT [PLACE]         what the loss alone would give, and the result with the loss taken out. OUT may be `.`, where the published tables lie

    python3 sound.py company OUT               exploratory: does the loss move the main number of T-2803, the growth g of calls with the whales in a recording?

PLACE is `gulf` (13 recorders, the test) or `entrance` (the three seasons where the lead was found).
WORK holds RECORDER/clicks/*.npz as made by near.py clicks, or by slow.py clicks of ../slow-listeners for the entrance."""
import csv
import gzip
import json
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import near as N

slow = N.modules()
L = slow.lander
KEEP = 0.045                                    # s of sound on either side of the top of a slow click
FAINT = (0, 0, 0, 0, -5, -5)                    # dB: four rows for each whale as loud as the real ones, and two fainter ones
HIT = 0.045                                     # s between an added click and the one that is found
ENTRANCE = ["2022", "2023", "2024"]


def setting(place):
    """recorders, calibration of each, address of a recording"""
    if place == "gulf":
        q = json.loads((N.HERE / "arrays.json").read_text())
        return N.GULF, {k: {a: np.array(v[a]) for a in ("T", "up")} for k, v in q.items()}, lambda s, n: f"{q[s]['folder']}/{n}.{q[s]['kind']}"
    cal = {k: {a: np.array(b) for a, b in v.items()} for k, v in json.loads((N.HERE.parent / "slow-listeners" / "array.json").read_text()).items()}
    return ENTRANCE, cal, lambda s, n: f"aeon/audio/{slow.FOLDER[n.split('.')[0]]}.1-2-3-4.16000/audio/{n}.{'wav' if n.startswith('AMAR511') else 'flac'}"


def lists(place):
    """Recordings as in N.read, with their names"""
    known = ENTRANCE if place == "entrance" else False
    R = N.read(known=known)
    if known:
        names = [r["recording"] for s in ENTRANCE for r in csv.DictReader(open(N.HERE.parent / "slow-audience" / f"{s}-around.csv"))]
    else:
        names = [r["recording"] for r in csv.DictReader(gzip.open(N.HERE / "whales.csv.gz", "rt"))]
    assert len(names) == len(R)
    return R, names


day = lambda r: (r[0], r[1] // 1440, r[2] > 400)


def carrying(R):
    """Recordings of the days on which a hunting whale called: the other days do not move the result"""
    Y, I = defaultdict(float), defaultdict(list)
    for i, r in enumerate(R):
        I[day(r)].append(i)
        Y[day(r)] += N.calls(r[3], r[4]).sum() if len(r[3]) else 0
    return {k: v for k, v in I.items() if Y[k] > 0.5}


def noise(a):
    work, s, n = a
    return np.load(Path(work) / s / "clicks" / f"{n}.npz")["noise"]


def usual(work, R, names, I):
    """Middle noise of the recordings of one day, dB"""
    return float(np.median([np.median(noise((work, R[i][0], names[i]))) for i in I]))


def rows(work, out, place):
    R, names = lists(place)
    where, I = {(R[i][0], n): i for i, n in enumerate(names)}, defaultdict(list)
    for i, r in enumerate(R):
        I[day(r)].append(i)
    if place == "gulf":
        all_ = list(csv.DictReader(open(N.HERE / "rows.csv")))
    else:
        all_ = [dict(r, recorder=s) for s in ENTRANCE for r in csv.DictReader(open(N.HERE.parent / "slow-listeners" / f"{s}-bouts.csv"))]
    with open(Path(out) / "rows.csv", "w") as f:
        f.write("recorder,recording,begin,end,clicks,gap,scatter,bearing,snr,low,above\n")
        for r in all_:
            if float(r["scatter"]) < N.STEADY and (r["recorder"], r["recording"]) in where:
                i = where[r["recorder"], r["recording"]]
                x = noise((work, r["recorder"], r["recording"]))[int(float(r["begin"])):int(float(r["end"])) + 1]
                above = float(r["snr"]) + float(np.median(x)) - usual(work, R, names, I[day(R[i])])
                f.write(",".join(r[k] for k in "recorder recording begin end clicks gap scatter bearing snr low".split()) + f",{above:.1f}\n")


def wave(a):
    """The loudest click of a real row on hydrophone 1, faded in and out, its band-passed top set to 0 dB"""
    path, address, cal, r = a
    d = np.load(path)["d"]
    d, u = L.directions(d, cal, 11.8)
    az = L.azel(u, cal["up"])[0]
    k = np.flatnonzero((abs(N.turn(az - float(r["bearing"]))) < N.OWN) & (d[:, 0] >= float(r["begin"]) - 0.01) & (d[:, 0] <= float(r["end"]) + 0.6) & (d[:, 9] > 0.55))
    if not len(k):
        return None
    k = k[d[k, 1].argmax()]
    x, p, h = L.load(address)[0], int(round(float(d[k, 0]) * L.FS)), int(KEEP * L.FS)
    if d[k, 1] < 24 or p < 2 * h or p > len(x) - 2 * h:
        return None
    y = np.fft.rfft(x[p - 2 * h:p + 2 * h].astype(float))
    y[np.fft.rfftfreq(4 * h, 1 / L.FS) < 1000] = 0                             # the sea below 1 kHz is not part of the click
    y = np.fft.irfft(y, 4 * h)[h:3 * h] * np.minimum(1, 5 * np.hanning(2 * h))
    p = np.abs(np.fft.rfft(y * np.hanning(2 * h))) ** 2
    q = np.fft.rfftfreq(2 * h, 1 / L.FS)
    if p[(q >= 2000) & (q < 4000)].sum() < 0.6 * p[(q >= 2000) & (q <= 7600)].sum():   # the search asks for 0.55 of a slow click
        return None
    return y / np.sqrt((y**2).max())


def waves(work, out, place):
    _, cal, address = setting(place)
    R = [r for r in csv.DictReader(open(Path(out) / "rows.csv")) if float(r["snr"]) > 22]
    jobs = [(Path(work) / r["recorder"] / "clicks" / f"{r['recording']}.npz", address(r["recorder"], r["recording"]), cal[r["recorder"]], r) for r in R]
    with Pool(4) as p:
        w = [x for x in p.map(wave, jobs, chunksize=1) if x is not None]
    np.save(Path(out) / "waves.npy", np.array(w, "f4"))
    print(len(jobs), "loud rows,", len(w), "wave forms")


def add(x, t, level, u, cal, w):
    """Adds one click that reaches the middle of the array at t s from the direction u. Its top is `level` dB in the energy that the detector
    takes over the four hydrophones, the scale of the loudness and the noise in the tables."""
    s = np.linalg.solve(cal["T"], u) / L.C                                      # slowness, s per m, as the detector would read it
    n, f = x.shape[1], np.fft.rfftfreq(2 * len(w), 1 / L.FS)
    W = np.fft.rfft(np.r_[np.zeros(32), w, np.zeros(len(w) - 32)])
    at = t * L.FS - len(w) / 2 - 32
    k = int(np.floor(at))
    y = np.stack([np.fft.irfft(W * np.exp(-2j * np.pi * f * (at - k - s @ L.VERT[c] * L.FS) / L.FS), 2 * len(w)) for c in range(4)]).astype("f4")
    y *= 10 ** (level / 20) / np.sqrt(L._energy(np.stack([L._band(v, L.SOS) for v in y]), 8).max())
    a, b = max(k, 0), min(k + y.shape[1], n)
    x[:, a:b] += y[:, a - k:b - k]


def table(d, cal):
    if len(d) >= 5:
        d, u = L.directions(d, cal, 11.8)
        if len(d):
            return np.stack([d[:, 0].astype(float), L.azel(u, cal["up"])[0], d[:, 1], d[:, 9]], 1), u
    return np.zeros((0, 4)), np.zeros((0, 3))


def one(a):
    path, address, cal, whales, usual_noise, R, waveform, seed = a
    old, u = table(np.load(path)["d"], cal)
    x = L.load(address).copy()
    seconds, rng, out = x.shape[1] / L.FS, np.random.default_rng(seed), []
    near = N.others(whales)
    for go, faint in enumerate(FAINT):
        y, put = x.copy(), []
        for i, c in enumerate(whales):
            own = abs(N.turn(old[:, 1] - c)) < N.OWN
            v = u[own].sum(0)
            for _ in range(50):
                r = R[rng.integers(len(R))]
                n = int(r["clicks"])
                t = np.r_[0, np.cumsum(float(r["gap"]) * np.exp(rng.normal(0, float(r["scatter"]) / 1.4, n - 1)))]
                if t[-1] < seconds - 6:
                    break
            else:
                continue
            t += rng.uniform(2, seconds - t[-1] - 3)
            level = usual_noise + float(r["above"]) + faint
            w = waveform[rng.integers(len(waveform))]
            for q in t:
                add(y, q, level + rng.normal(0, 1), v / np.linalg.norm(v), cal, w)
            put.append((i, c, t, level))
        d, nf = L.detect(y)
        new, _ = table(L.usable(d), cal)
        mine = [np.array([(abs(new[:, 0] - q) < HIT) & (abs(N.turn(new[:, 1] - c)) < N.OWN) for q in t]) for _, c, t, _ in put]
        for j, (i, c, t, level) in enumerate(put):
            keep = np.ones(len(new), bool)
            for k, m in enumerate(mine):                                       # the rows of the others are taken out again
                if k != j:
                    keep &= ~m.any(0)
            z = (abs(N.turn(new[:, 1] - c)) < N.OWN) & (new[:, 0] > t[0] - 3) & (new[:, 0] < t[-1] + 3) & ~mine[j].any(0)
            Z = new[keep & ~z & (abs(N.turn(new[:, 1] - c)) < 40)]              # and this whale stops its usual clicks for the row
            b = [v for v in slow.bouts(*Z.T) if v[0] < t[-1] and v[1] > t[0] and abs(N.turn(v[5] - c)) < N.OWN] if len(Z) else []
            out.append((go, faint, i, f"{c:.0f}", near[i], len(whales) - 1 - near[i], len(t), int(mine[j].any(1).sum()), int(mine[j].any(1).sum() >= 5 and any(v[4] < N.STEADY for v in b)), f"{level - usual_noise:.1f}", f"{np.median(10 * np.log10(nf + 1e-20)) - usual_noise:.1f}", len(old)))
    return path.stem, out


def run(work, out, place):
    _, cal, address = setting(place)
    R, names = lists(place)
    rows_, W, jobs = list(csv.DictReader(open(Path(out) / "rows.csv"))), np.load(Path(out) / "waves.npy"), []
    for k, I in carrying(R).items():
        level = usual(work, R, names, I)
        jobs += [(Path(work) / k[0] / "clicks" / f"{names[i]}.npz", address(k[0], names[i]), cal[k[0]], R[i][3], level, rows_, W, i) for i in I if len(R[i][3])]
    where = {a[0].stem: (a[0].parents[1].name, a[7]) for a in jobs}
    with open(Path(out) / "found.csv", "w") as f, Pool(4) as p:
        f.write("recorder,recording,index,go,fainter,whale,bearing,near,farther,clicks,heard,found,above,noise,usual_clicks\n")
        for q, (n, v) in enumerate(p.imap_unordered(one, jobs, chunksize=1)):
            for r in v:
                f.write(f"{where[n][0]},{n},{where[n][1]}," + ",".join(map(str, r)) + "\n")
            f.flush()
            if q % 50 == 0:
                print(q, "of", len(jobs), flush=True)


# ------------------------------------------------------------------ the score
def curve(level, found, at):
    """Share found among rows as loud: middle of the rows within 2 dB, at least 30 of them"""
    k = np.argsort(level)
    level, found = level[k], found[k]
    out = np.zeros(len(at))
    for i, x in enumerate(at):
        a, b = np.searchsorted(level, [x - 2, x + 2])
        if b - a < 30:
            a = int(np.clip(np.searchsorted(level, x) - 15, 0, max(len(level) - 30, 0)))
            b = a + 30
        out[i] = found[a:b].mean()
    return out


def score(out, place="gulf", draws=2000):
    R, names = lists(place)
    packed = Path(out) / f"found-{place}.csv.gz"
    V = list(csv.DictReader(gzip.open(packed, "rt") if packed.exists() else open(Path(out) / "found.csv")))
    col = lambda k, T=float: np.array([T(v[k]) for v in V])
    index, whale, near, far, found, above, faint, heard, clicks = (col(k) for k in "index whale near farther found above fainter heard clicks".split())
    index, whale, loud = index.astype(int), whale.astype(int), faint == 0
    print(f"{place}: {len(V)} rows put into the sound of {len(set(index))} recordings")
    for name, m in (("as loud as the real rows", loud), ("5 dB fainter", ~loud)):
        for k in range(4):
            g = m & (np.minimum(near, 3) == k)
            print(f"   {name}, {k}{' or more' if k == 3 else ''} near: {g.sum()} rows, {np.sum(heard[g]) / np.sum(clicks[g]):.0%} of the clicks heard, {found[g].mean():.0%} found as a steady row")
    for a, b in ((-99, 14), (14, 17), (17, 20), (20, 25), (25, 99)):
        print(f"   {a if a > -99 else '':>3} to {b if b < 99 else '':<3} dB above the usual noise of the day: " + ", ".join(f"{n} {found[g].mean():.0%} of {g.sum()}" for n, g in (("none near", (near == 0) & (above >= a) & (above < b)), ("one near", (near == 1) & (above >= a) & (above < b)), ("two or more near", (near > 1) & (above >= a) & (above < b)))))
    days = carrying(R)
    I = [i for v in days.values() for i in v if len(R[i][3])]
    Q = [R[i] for i in I]
    block, week, _, y, X = N.whales(Q)
    at = {i: n for n, i in enumerate(I)}
    start = np.r_[0, np.cumsum([len(q[3]) for q in Q])]
    where = np.array([start[at[i]] for i in index]) + whale
    alone = (near == 0) & (far == 0) if ((near == 0) & (far == 0) & loud).sum() >= 300 else near == 0
    part = {"with the loss that the real rows have": (loud, 1 / np.maximum(curve(above[alone], found[alone], above), 0.1)), "with the loss of rows 5 dB fainter": (~loud, np.ones(len(V)))}
    f = N.Fit(block, week, y, X)
    day_of, total = f.b, f.Y
    print(f"   calls of the days that carry the result: {y.sum():.0f}, of {len(y)} whales")
    for name, (m, w) in part.items():
        share = np.bincount(where[m], (found * w)[m], len(y)) / np.maximum(np.bincount(where[m], minlength=len(y)), 1)
        t = np.bincount(day_of, share, f.n)
        z = np.where(t[day_of] > 0, share * total[day_of] / np.where(t[day_of] > 0, t[day_of], 1), 0)
        g = N.Fit(block, week, z, X)
        r = np.random.default_rng(0)
        D = []
        for n in range(draws):
            v = r.multinomial(f.m, np.full(f.m, 1 / f.m)).astype(float)
            D.append((g.solve(v)[0], f.solve(v)[0]))
        D, s, q = np.array(D), g.solve()[0], f.solve()[0]
        lo, hi = np.percentile(D[:, 0], [2.5, 97.5])
        a, b = np.percentile(D[:, 1] - D[:, 0], [2.5, 97.5])
        say = lambda *v: " ".join(f"{np.exp(x):.2f}" for x in v[:1]) + f" ({np.exp(v[1]):.2f} to {np.exp(v[2]):.2f})"
        print(f"   {name}: the loss alone would give x{say(s, lo, hi)} for each whale near; measured x{np.exp(q):.2f}; without the loss x{say(q - s, a, b)}")
        print("      -> " + ("THE LOSS DOES NOT EXPLAIN IT" if b < 0 else "THE LOSS MAY EXPLAIN IT"))


def company(out, draws=1000):
    """If every whale called at its own pace, calls would grow as N ** g with g = 1. What does g become when rows are lost as in found-entrance.csv.gz?"""
    from scipy.optimize import brentq
    R, _ = lists("entrance")
    V = [v for v in csv.DictReader(gzip.open(Path(out) / "found-entrance.csv.gz", "rt")) if float(v["fainter"]) == 0]
    index, near, far, found, above = (np.array([float(v[k]) for v in V]) for k in "index near farther found above".split())
    alone = (near == 0) & (far == 0)
    found = found / np.maximum(curve(above[alone], found[alone], above), 0.1)       # as in score: real rows are those that were found
    rec, at = np.unique(index.astype(int), return_inverse=True)
    size = np.array([len(R[i][3]) for i in rec], float)
    calls, x = np.bincount(at, found) / np.bincount(at) * size, np.log(size)
    days = np.unique([str(day(R[i])) for i in rec], return_inverse=True)[1]
    weeks = np.unique([f"{R[i][0]} {R[i][1] // 10080}" for i in rec], return_inverse=True)[1]

    def fit(v):
        q = v[weeks]
        y = np.bincount(days, q * calls)

        def slope(g):
            e, m = np.bincount(days, q * size ** g), np.bincount(days, q * x * size ** g)
            return (q * calls * x).sum() - (y[e > 0] * m[e > 0] / e[e > 0]).sum()
        return brentq(slope, -3, 4)
    n, r = weeks.max() + 1, np.random.default_rng(0)
    B = [fit(r.multinomial(n, np.full(n, 1 / n)).astype(float)) for _ in range(draws)]
    print(f"entrance, {len(rec)} recordings: if every whale called at its own pace, the loss would give g = {fit(np.ones(n)):.2f} ({np.percentile(B, 2.5):.2f} to {np.percentile(B, 97.5):.2f}) instead of 1")


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "score":
        score(*a)
    elif what == "company":
        company(*a)
    else:
        place = a[2] if len(a) > 2 else "gulf"
        Path(a[1]).mkdir(parents=True, exist_ok=True)
        {"rows": rows, "waves": waves, "run": run}[what](a[0], a[1], place)
