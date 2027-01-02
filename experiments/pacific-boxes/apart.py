"""Sets of four files that do not start together. Each hydrophone keeps its own beginning for days, so three numbers per stretch put the clocks right. They come from the clicks.

    python3 apart.py try WORK [N]                   a year whose files start together: clocks spoiled on purpose and found again, N times for each length of a stretch
    python3 apart.py cut WORK SETS JOBS             the same from the sound: SETS sets of that year with the beginnings of their files cut off by different amounts, then found again
    python3 apart.py spoil WORK HOURS OUT [LATER]   a copy of that year with the clocks spoiled anew every HOURS, found again as in `clocks`. LATER: hours by which these stretches begin
                                                    later, so that other sets are read for the clocks. Then together.py track OUT and
    python3 apart.py compare WORK OUT               do the whales drift as before? Asked by Codex: an error that stays the same moves a bearing by more or less as the whale rises and sinks
    python3 apart.py index PLACE FROM TO WORK       WORK/sets.json, only the sets that start apart, with the number of their stretch
    python3 apart.py clocks WORK SEEK.csv KNOWN JOBS   the lateness of every stretch from some of its sets -> WORK/clocks.csv. KNOWN: together.pkl of a year whose files start together
    python3 apart.py detect WORK SEEK.csv JOBS      as hear.py detect, every set within 1.5 h of a file with a whale, with the clocks put right in the sound -> WORK/clicks

Both resume where they stopped. Then together.py track WORK as for any other year. A stretch with fewer than LEAST clean clicks is left out."""
import csv
import itertools
import json
import pickle
import sys
from datetime import datetime, timezone
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import archive as A
import box
import hear
import seek

L = box.L
LEAST, CAP, MOST = 300, 200, 3000                                            # clean clicks of a stretch, at most so many of one set, at most so many in the fit
FEW, MORE = 16, 64                                                           # sets of a stretch read for its clocks, and if they have too few clicks
LATE = 1000e-6                                                               # s, how far the clocks may be apart beside what the names of the files say
MOVE = None                                                                  # set by use()


def use(place, late=LATE):
    """the array of this place, and by how much a late clock moves every slowness"""
    global MOVE
    how = dict(box.use(A.PLACES[place], late=late) if late else box.use(A.PLACES[place]), thr=hear.THR)
    MOVE = -L.C * L.PINV @ np.array([[(j == c) - (i == c) for c in (1, 2, 3)] for i, j in L.PAIRS], float)
    return how


def clean(d, seed=0):
    d = d[(d[:, 6] < 0.3) & (d[:, 7] > 0.6)]
    return d[np.random.default_rng(seed).permutation(len(d))[:CAP]][:, 2:5].astype(float)


def solve(s, T, grid=(-600, 0, 600)):
    """slownesses of clean clicks, shape of the array -> lateness of B, C, D in microseconds, share of clicks that then come with the speed of sound to 5%"""
    from scipy.optimize import least_squares
    q = s[np.random.default_rng(0).permutation(len(s))[:MOST]]

    def off(p, q=q):
        return np.linalg.norm((q - MOVE @ (p * 1e-6)) @ T.T, axis=1) - 1
    r = min((least_squares(off, o, loss="cauchy", f_scale=0.01, x_scale=[10] * 3, bounds=(-1500, 1500)) for o in itertools.product(grid, repeat=3)), key=lambda r: r.cost)
    return r.x, float((abs(off(r.x, s)) < 0.05).mean())


def load(p):
    with np.load(p) as z:
        d = z["d"]
    return d if d.ndim == 2 else np.zeros((0, 10))


def bearings(s, T, up):
    u = s @ T.T
    u /= np.linalg.norm(u, axis=1)[:, None]
    az, el = L.azel(u, up)
    return az, el


def hide(work, n=40):
    r = pickle.load(open(work / "together.pkl", "rb"))
    use(r["place"])
    T, up, rng = np.asarray(r["cal"]["T"]), np.asarray(r["cal"]["up"]), np.random.default_rng(1)
    files = sorted((work / "clicks").glob("*.npz"))
    t = np.array([hear.when(p.stem).timestamp() for p in files])
    c = {}
    print("length, stretches with enough clicks: error of the bearing in degrees, middle over the stretches (nine tenths of them below, worst), its change between directions, error of the height, clicks that fit")
    for hours in (8, 24, 72, 144):
        got = []
        while len(got) < n:
            a = rng.uniform(t[0], t[-1] - hours * 3600)
            for i in np.flatnonzero((t >= a) & (t < a + hours * 3600)):
                if i not in c:
                    c[i] = clean(load(files[i]))
            s = [c[i] for i in np.flatnonzero((t >= a) & (t < a + hours * 3600))]
            if sum(map(len, s)) < LEAST:
                continue
            s, hid = np.concatenate(s), rng.uniform(-700, 700, 3)
            x, share = solve(s + MOVE @ (hid * 1e-6), T)
            (a0, e0), (a1, e1) = bearings(s, T, up), bearings(s + MOVE @ ((hid - x) * 1e-6), T, up)
            low = e0 < 60                                                    # straight above a bearing means nothing
            d = (a1 - a0 + 180)[low] % 360 - 180
            got.append((np.median(abs(d)), np.subtract(*np.percentile(d, [84, 16])) / 2, np.median(abs(e1 - e0)), share))
        g = np.array(got)
        print(f"{hours:4d} h, {len(g)}: {np.median(g[:, 0]):.2f} ({np.percentile(g[:, 0], 90):.2f}, {g[:, 0].max():.2f}), {np.median(g[:, 1]):.2f} ({np.percentile(g[:, 1], 90):.2f}, {g[:, 1].max():.2f}),"
              f" {np.median(g[:, 2]):.2f} ({np.percentile(g[:, 2], 90):.2f}, {g[:, 2].max():.2f}), {np.median(g[:, 3]):.1%} (least {g[:, 3].min():.1%})", flush=True)


def align(x, start, late=(0, 0, 0)):
    """Four signals at 64 kHz, the seconds at which their files begin and the lateness of B, C, D in microseconds -> the same moment first in all four, to a sample,
    and what is left of the lateness, in seconds"""
    want = ((max(start) - np.array(start)) + np.r_[0, late] * 1e-6) * 64000
    skip = np.round(want).astype(int)
    left = (want - skip) / 64000
    skip -= min(0, skip.min())
    n = min(len(q) - k for q, k in zip(x, skip))
    return [q[k:k + n] for q, k in zip(x, skip)], left[1:] - left[0]


def spread(files):
    """at most MORE of them, evenly over the whole stretch, and FEW of these, evenly again"""
    many = [files[i] for i in np.unique(np.linspace(0, len(files) - 1, min(MORE, len(files))).round().astype(int))]
    return [many[i] for i in np.unique(np.linspace(0, len(many) - 1, min(FEW, len(many))).round().astype(int))], many


def spoil(work, hours, out, later=0):
    r, rng = pickle.load(open(work / "together.pkl", "rb")), np.random.default_rng(4)
    use(r["place"])
    T, part, n = np.asarray(r["cal"]["T"]), {}, [0, 0, 0]
    for p in sorted((work / "clicks").glob("*.npz")):
        part.setdefault(int((hear.when(p.stem).timestamp() - later * 3600) // (hours * 3600)), []).append(p)
    (out / "clicks").mkdir(parents=True)
    (out / "sets.json").write_text((work / "sets.json").read_text())
    for files in part.values():
        hid = rng.uniform(-700, 700, 3)
        for some in spread(files):
            s = np.concatenate([clean(load(p)) for p in some])
            if len(s) >= LEAST:
                break
        if len(s) < LEAST:
            n[2] += len(files)
            continue
        x, _ = solve(s + MOVE @ (hid * 1e-6), T)
        n[0], n[1] = n[0] + 1, n[1] + len(files)
        for p in files:
            d = load(p).astype(float)
            d[:, 2:5] += MOVE @ ((hid - x) * 1e-6)
            np.savez(out / "clicks" / p.name, d=d.astype("f4"))
    print(f"clocks spoiled anew every {hours} h, from hour {later} on: {n[0]} stretches with {n[1]} sets set right, {n[2]} sets left out for too few clicks")


def compare(work, out):
    import together as W
    from runs_needed import pairs
    a, b = (pickle.load(open(w / "together.pkl", "rb"))["files"] for w in (work, out))
    old, new, both, same, tracks = [], [], [], {}, 0
    for k, whales in b.items():
        tracks += len(whales)
        for i, w in enumerate(whales):
            for v in a.get(k, []):                                           # the same whale in the year as it is: the same half minutes, within 5 degrees
                t = np.intersect1d(w[:, 0], v[:, 0])
                if len(t) >= 0.8 * max(len(w), len(v)) and abs(np.median((w[np.isin(w[:, 0], t), 1] - v[np.isin(v[:, 0], t), 1] + 180) % 360 - 180)) < 5:
                    p, q = (np.polyfit(x[np.isin(x[:, 0], t), 0] / 60, x[np.isin(x[:, 0], t), 1], 1)[0] for x in (v, w))
                    old, new = old + [p], new + [q]
                    same.setdefault(k, []).append((q - p, np.median(v[:, 1]), p))
                    break
    old, new = np.array(old), np.array(new)
    e = new - old
    print(f"{len(e)} of {tracks} tracks are found in the year as it is. Drift there {np.median(abs(old)):.3f} degrees a minute in the middle. It changes by {np.median(abs(e)):.4f} in the middle,"
          f" nine tenths below {np.percentile(abs(e), 90):.4f}. Correlation of the two {np.corrcoef(old, new)[0, 1]:.4f}, slope {np.polyfit(old, new, 1)[0]:.3f}")
    made = real = 0
    for v in same.values():
        for i in range(len(v)):
            for j in range(i):
                c = np.cos(np.radians(v[i][1] - v[j][1]))
                made, real = made + c * v[i][0] * v[j][0], real + abs(c * v[i][2] * v[j][2])
    print(f"the errors of two whales at once, by themselves, add {made / real:+.5f} to the score")
    for name, f in (("as it is", work), ("spoiled and set right", out)):
        g = pairs(W.together([f]))
        y, m = sum(q[0].sum() for q in g), sum(abs(q[0]).sum() for q in g)
        print(f"score of the year {name}: {y / m:+.3f}, {sum(len(q[0]) for q in g)} pairs in {len(g)} runs of dates")


def begins(names):
    return [hear.when(hear.STAMP.search(n)[1]).timestamp() for n in names]


def detect(a):
    """as hear.detect: first H2 alone, the others only if it has a row of clicks. start: None for the names of the files. drop: only for the trial, samples cut off"""
    from concurrent.futures import ThreadPoolExecutor
    names, target, how, late, start, drop = a
    if target.exists():
        return 0
    try:
        second = hear.read(names[1])
        s = seek.look(second, 64000)
        d, heard = np.zeros((0, 10)), s[5] >= 10 and s[5] > s[6]
        if heard:
            with ThreadPoolExecutor(4) as ex:
                x = list(ex.map(lambda k: second if k == 1 else hear.read(names[k]), range(4)))
            if max(map(len, x)) - min(map(len, x)) > 32000:                  # half a second
                raise ValueError(f"lengths differ {[len(q) for q in x]}")
            x, left = align([q[k:] for q, k in zip(x, drop or [0] * 4)], start or begins(names), late)
            d, _ = L.detect(np.stack([hear.slow(q) for q in x]), **how)
            d = L.usable(d).astype(float)
            if len(d):
                d[:, 2:5] -= MOVE @ left
        tmp = target.with_suffix(".tmp.npz")
        np.savez(tmp, d=d.astype("f4"), heard=heard)
        tmp.rename(target)
        return 1 + heard
    except Exception as e:                                                   # recorded and counted
        with open(target.parent.parent / "errors.txt", "a") as f:
            f.write(f"{names[0]} {e!r}\n")
        return -1


def cut(work, sets, jobs):
    """From the sound: beginnings cut off by up to a quarter of a second and told only to a millisecond, as in the names of files. Both passes, then the clicks beside those of the uncut files"""
    q, r = json.loads((work / "sets.json").read_text()), pickle.load(open(work / "together.pkl", "rb"))
    T, up, rng, out = np.asarray(r["cal"]["T"]), np.asarray(r["cal"]["up"]), np.random.default_rng(3), work / "cut"
    full = [p.stem for p in sorted((work / "clicks").glob("*.npz")) if len(clean(load(p))) >= 100]
    keep = sorted(rng.permutation(full)[:sets])
    drop = list(map(int, rng.integers(0, 16000, 4)))                         # the same for all, as in a stretch
    told = [round(k / 64000, 3) for k in drop]
    x = np.zeros(3)
    for name, late in (("raw", LATE), ("clicks", None)):
        how = use(r["place"], late)
        (out / name).mkdir(parents=True, exist_ok=True)
        with Pool(jobs) as pool:
            got = pool.map(detect, [(q["sets"][k], out / name / f"{k}.npz", how, tuple(x), told, drop) for k in keep], chunksize=1)
        d = {k: load(out / name / f"{k}.npz").astype(float) for k, v in zip(keep, got) if v >= 0}
        if name == "raw":
            x, share = solve(np.concatenate([clean(v) for v in d.values()]), T)
            hid = (np.array(told) - np.array(drop) / 64000) * 1e6
            print(f"first pass, {len(d)} sets: lateness found {x.round(1)} microseconds, hidden {(hid[1:] - hid[0]).round(1)}. {share:.1%} of the clicks fit")
            continue
        n0, n1, err = 0, 0, []
        for k, v in d.items():
            v, e = L.directions(v, dict(T=T), box.SNR), L.directions(load(work / "clicks" / f"{k}.npz").astype(float), dict(T=T), box.SNR)
            n0, n1 = n0 + len(e[0]), n1 + len(v[0])
            if len(v[0]) and len(e[0]):
                (a, _), (b, h), t, s = L.azel(v[1], up), L.azel(e[1], up), v[0][:, 0] + max(told), e[0][:, 0]
                i = np.searchsorted(s, t).clip(1, len(s) - 1)
                i -= abs(s[i - 1] - t) < abs(s[i] - t)
                ok = (abs(s[i] - t) < 0.003) & (h[i] < 60)
                err += list((a - b[i] + 180)[ok] % 360 - 180)
        err = np.array(err)
        print(f"second pass: clicks on the array {n0} in the files as they are, {n1} here, {len(err)} in both. Bearings differ by {np.median(abs(err)):.2f} degrees in the middle, nine tenths below {np.percentile(abs(err), 90):.2f}, their middle by {np.median(err):+.2f}")


def index(place, start, end, work):
    f = []
    for h in "1234":
        got, day = {}, np.datetime64(start)
        while day < np.datetime64(end):
            to = min(day + np.timedelta64(10, "D"), np.datetime64(end))
            try:
                for x in A.files(f"{place}.H{h}", f"{day}T00:00:00.000Z", f"{to}T00:00:00.000Z", ext="flac"):
                    if m := hear.STAMP.search(x["filename"]):
                        got[m[1][:13]] = x["filename"]
            except RuntimeError as e:
                print(place, h, day, str(e)[-120:], flush=True)
            day = to
        f.append(got)
    sets, last, n = {}, None, 0
    for k in sorted(set.intersection(*map(set, f))):
        names = [g[k] for g in f]
        stamps = [hear.STAMP.search(x)[1] for x in names]
        own = tuple(s[13:] for s in stamps)
        n, last = n + (own != last), own
        if len(set(own)) > 1:
            sets[max(stamps)] = [names, n]
    work.mkdir(parents=True)
    (work / "sets.json").write_text(json.dumps(dict(place=place, start=start, end=end, sets=sets)))
    print(place, start, end, len(sets), "sets that start apart, in", len({v[1] for v in sets.values()}), "stretches")


def chosen(work, table):
    """sets.json and the stamps of the sets within 1.5 h of a file with a whale"""
    q = json.loads((work / "sets.json").read_text())
    heard = [hear.when(hear.STAMP.search(r["file"])[1]) for r in csv.DictReader(open(table)) if hear.has_whale(r)]
    return q, hear.choose(sorted(q["sets"]), heard)


def read(todo, jobs, tell=False):
    r = []
    with Pool(jobs) as pool:
        for v in pool.imap_unordered(detect, todo):
            r.append(v)
            if tell and len(r) % 100 == 0:
                print(len(r), datetime.now(timezone.utc).strftime("%H:%M"), flush=True)
    return r


def clocks(work, q, todo, known, jobs):
    if q["place"] != known["place"]:
        sys.exit("the known shape is that of another place")
    how, T, part, out = use(q["place"]), np.asarray(known["cal"]["T"]), {}, []
    for k in todo:
        part.setdefault(q["sets"][k][1], []).append(k)
    (work / "raw").mkdir(exist_ok=True)
    take = {n: [] for n in part}
    for step in (0, 1):                                                      # more of them only where the clicks are too few
        want = {n: spread(part[n])[step] for n in part if sum(len(clean(load(work / "raw" / f"{k}.npz"))) for k in take[n]) < LEAST}
        read([(q["sets"][k][0], work / "raw" / f"{k}.npz", how, (0, 0, 0), None, None) for v in want.values() for k in v], jobs)
        for n, v in want.items():
            take[n] = [k for k in v if (work / "raw" / f"{k}.npz").exists()]     # the first ones are among them
    for n, v in take.items():
        s = np.concatenate([clean(load(work / "raw" / f"{k}.npz")) for k in v] or [np.zeros((0, 3))])
        x, share = solve(s, T) if len(s) >= LEAST else (np.full(3, np.nan), None)
        out.append([n, part[n][0], part[n][-1], len(part[n]), len(v), len(s), *(x.round(1) if share else [""] * 3), round(share, 3) if share else ""])
    with open(work / "clocks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("stretch,first,last,sets,read,clicks,late_b_us,late_c_us,late_d_us,fit".split(","))
        w.writerows(out)
    good = [o for o in out if o[-1] != ""]
    fit = np.array([o[-1] for o in good])
    print(q["place"], f"{len(good)} of {len(out)} stretches have a clock, {sum(o[3] for o in good)} of {len(todo)} sets. Clicks that fit: {np.median(fit):.1%} in the middle, least {fit.min():.1%}", flush=True)


def main():
    what, *a = sys.argv[1:]
    if what == "try":
        hide(Path(a[0]), *map(int, a[1:]))
    elif what == "cut":
        cut(Path(a[0]), int(a[1]), int(a[2]))
    elif what == "spoil":
        spoil(Path(a[0]), int(a[1]), Path(a[2]), *map(int, a[3:]))
    elif what == "compare":
        compare(Path(a[0]), Path(a[1]))
    elif what == "index":
        index(*a[:3], Path(a[3]))
    elif what == "clocks":
        clocks(Path(a[0]), *chosen(Path(a[0]), a[1]), pickle.load(open(a[2], "rb")), int(a[3]))
    elif what == "detect":
        work, (q, todo), jobs = Path(a[0]), chosen(Path(a[0]), a[1]), int(a[2])
        late = {int(r["stretch"]): tuple(float(r[f"late_{c}_us"]) for c in "bcd") for r in csv.DictReader(open(work / "clocks.csv")) if r["fit"]}
        how, use_ = use(q["place"], None), [k for k in todo if q["sets"][k][1] in late]
        (work / "clicks").mkdir(exist_ok=True)
        print(q["place"], len(use_), "of", len(todo), "sets have a clock, on", len({k[:8] for k in use_}), "dates", flush=True)
        r = read([(q["sets"][k][0], work / "clicks" / f"{k}.npz", how, late[q["sets"][k][1]], None, None) for k in use_], jobs, True)
        print("done,", r.count(-1), "errors,", r.count(2), "with a whale-like row,", r.count(1), "without", flush=True)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
