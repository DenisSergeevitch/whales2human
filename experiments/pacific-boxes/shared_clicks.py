"""Can two whales of a pair be one, heard twice? And does the array fit? Both steps of plan.md that come before tracks-2024.csv.gz, for all to repeat without a key. Asked for by @DenisSergeevitch on #4259.

    python3 shared_clicks.py make ROOT          ROOT/PLACE of weeks.py -> gate/loud-PLACE.csv.gz, gate/clicks-PLACE-MONTH.csv.gz, gate/files-PLACE.csv.gz
    python3 shared_clicks.py check > gate.txt   from these tables and tracks-2024.csv.gz alone, two minutes

loud-PLACE: the loud clicks that the shape is fitted to. The three numbers are the click's slowness along the axes of the frame times the speed of sound, from the six time differences between the
hydrophones. If the array is what we think, they lie on one ellipsoid.
clicks-PLACE-MONTH: every click within 1.5 degrees of a track, for all stretches of ten minutes with two tracks or more: s, bearing, misfit (length of the direction less 1, in thousandths).
what: "kept", "machine", or "repeats N", the number of the track of that stretch whose clicks it repeats.
files-PLACE: the names in the archive of the four files behind each piece of five minutes."""
import csv
import gzip
import io
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PLACES = ("BACNH", "CQSH", "CBCH", "KEMFH")


def put(name, head, rows):
    (HERE / "gate").mkdir(exist_ok=True)
    with gzip.GzipFile(HERE / "gate" / name, "wb", mtime=0) as g:
        g.write((head + "\n" + "\n".join(rows) + "\n").encode())
    print(name, len(rows), "rows,", (HERE / "gate" / name).stat().st_size // 1024, "KB")


def get(name):
    return csv.DictReader(io.TextIOWrapper(gzip.open(HERE / "gate" / name)))


def followed(a):
    import together as G
    stamp, parts, cal = a
    d = G.rows(parts)
    if not 60 <= len(d) <= 80000:
        return stamp, [], 0
    out, t, az, twice = G.follow(d, cal)
    if len(out) < 2:
        return stamp, [], len(out) - len(twice)
    u = G.L.directions(d, cal, G.box.SNR)[0]
    u = u[u[:, 8] < G.far.KHZ]
    miss, rows = np.linalg.norm(u[:, 2:5] @ cal["T"].T, axis=1) - 1, []
    for i, w in enumerate(out):
        m = (t > w[0, 0] - G.far.WINDOW / 2) & (t < w[-1, 0] + G.far.WINDOW / 2)
        m[m] = abs(G.far.turn(az[m] - np.interp(t[m], w[:, 0], w[:, 1]))) < G.HALF
        what = "kept" if i not in twice else "machine" if twice[i] == "machine" else f"repeats {twice[i]}"
        o = np.flatnonzero(m)[np.argsort(t[m], kind="stable")]
        rows += [f"{stamp},{i},{what},{t[k]:.3f},{az[k]:.1f},{1000 * miss[k]:.0f}" for k in o]
    return stamp, rows, len(out) - len(twice)


def make(root):
    import together as G
    for place in PLACES:
        work = Path(root) / place
        r, names = pickle.load(open(work / "together.pkl", "rb")), json.loads((work / "sets.json").read_text())["sets"]
        todo, loud, rng, used = G.blocks(work), [], np.random.default_rng(0), {}
        for stamp, parts in todo:                                            # as in calibrate() of box.py and fit_array() of ../adeon/lander.py, same draw
            d = G.rows(parts)
            if len(d) > 80000 or (d[:, 8] < 4.2).sum() < 30:
                continue
            d = d[d[:, 8] < 4.2]
            d = d[(d[:, 6] < 0.2) & (d[:, 7] > 0.65) & (d[:, 1] > 18)]
            if len(d) >= 15:
                loud += [f"{stamp},{x[0]:.3f},{x[2]:.4f},{x[3]:.4f},{x[4]:.4f}" for x in d[rng.permutation(len(d))[:150]]]
        put(f"loud-{place}.csv.gz", "stretch,second,x,y,z", loud)
        with Pool(3) as pool:
            got = pool.map(followed, [(k, parts, r["cal"]) for k, parts in todo], chunksize=8)
        assert {k: n for k, _, n in got if n} == {k: len(v) for k, v in r["files"].items()}
        for month in sorted({k[4:6] for k, rows, _ in got if rows}):
            put(f"clicks-{place}-{month}.csv.gz", "stretch,track,what,second,bearing,misfit", [x for k, rows, _ in got if k[4:6] == month for x in rows])
        with_two = {k for k, rows, _ in got if rows}
        put(f"files-{place}.csv.gz", "stretch,starts,h1,h2,h3,h4", [f"{k},{late:.3f},{','.join(names[p.stem])}" for k, parts in todo if k in with_two for p, late in parts])


def ellipsoid(s):
    """share of the clicks within 8% of the best ellipsoid round 0, and its three half axes"""
    a = np.column_stack([s[:, 0] ** 2, s[:, 1] ** 2, s[:, 2] ** 2, 2 * s[:, 0] * s[:, 1], 2 * s[:, 0] * s[:, 2], 2 * s[:, 1] * s[:, 2]])
    w = np.ones(len(s))
    for _ in range(60):
        c = np.linalg.lstsq(a * w[:, None], w, rcond=None)[0]
        w = 1 / (1 + ((a @ c - 1) / 0.04) ** 2)
    n = np.sqrt(np.maximum(a @ c, 0))
    e = np.linalg.eigvalsh([[c[0], c[3], c[4]], [c[3], c[1], c[5]], [c[4], c[5], c[2]]])
    return (abs(n - 1) < 0.08).mean(), abs(n - 1), 1 / np.sqrt(np.maximum(e, 1e-9))[::-1]


def one_delay(a, b, most=8.0, width=0.02):
    """for every minute of both: share of the clicks of the poorer track that match the other one within 20 ms at one delay up to 8 s, which may change by 1.5 ms a second, and that delay"""
    out = []
    for s in np.arange(max(a[0], b[0]), min(a[-1], b[-1]), 60.0) if len(a) and len(b) else ():
        p, q = a[(a >= s) & (a < s + 60)], b[(b >= s - most) & (b < s + 60 + most)]
        inside = ((b >= s) & (b < s + 60)).sum()
        if min(len(p), inside) < 12:
            continue
        d = q[None] - p[:, None]
        near, late, best = abs(d) < most, np.broadcast_to(p[:, None] - s, d.shape), (0, 0.0)
        for slope in np.arange(-5, 6) * 3e-4:
            e = np.sort((d - slope * late)[near])
            n = np.searchsorted(e, e + width) - np.arange(len(e))
            if len(e) and n.max() > best[0]:
                best = int(n.max()), float(e[n.argmax()])
        out.append((best[0] / min(len(p), inside), best[1]))
    return np.array(out).reshape(-1, 2)


def repeats(m):
    return len(m) > 0 and (m[:, 0] >= 0.4).sum() >= max(1, len(m) / 2)


def once(t):
    """arrivals closer than 0.12 s once, as in together.py"""
    t = np.sort(t)
    return t[np.r_[True, np.diff(t) > 0.12]] if len(t) else t


def check():
    import runs_needed as R
    import together as G
    rng = np.random.default_rng(0)
    G.box.use(641)
    move = -G.L.C * 1e-3 * G.L.PINV @ np.array([[(j == h) - (i == h) for h in range(4)] for i, j in G.L.PAIRS], float)      # what 1 ms of delay at each hydrophone does to x, y, z
    print("1. Does the array fit? Clicks within 8% of one ellipsoid, 95% asked for")
    print("   place   clicks  stretches   fit     middle misfit   half axes            directions mixed   0.1 ms late: hydrophone 1, 2, 3, 4      0.2 ms late: 1, 2, 3, 4")
    for place in PLACES:
        q = [(r["stretch"], float(r["x"]), float(r["y"]), float(r["z"])) for r in get(f"loud-{place}.csv.gz")]
        s = np.array([r[1:] for r in q])
        good, miss, half = ellipsoid(s)
        mixed = ellipsoid(np.column_stack([rng.permutation(x) for x in s.T]))[0]
        late = []
        for ms in (0.1, 0.2):                                                # H1 late: the best plane wave through the six differences moves by a constant vector
            late.append(", ".join(f"{ellipsoid(s + move[:, h] * ms)[0]:.0%}" for h in range(4)))
        print(f"   {place:6s} {len(s):7d} {len({r[0] for r in q}):8d}   {good:6.1%}   {np.median(miss):8.1%}        {np.round(half, 3).tolist()}   {mixed:8.1%}           " + "                      ".join(late))

    tracks, kept, gone = {}, {}, []
    for place in PLACES:
        for r in (r for p in sorted((HERE / "gate").glob(f"clicks-{place}-*.csv.gz")) for r in get(p.name)):
            tracks.setdefault((place, r["stretch"], int(r["track"]), r["what"]), []).append(float(r["second"]))
    tracks = {k: once(np.array(v)) for k, v in tracks.items()}
    for (place, stretch, i, what), t in tracks.items():
        if what == "kept":
            kept.setdefault(G.name(place, stretch), []).append(t)
        else:
            gone.append((place, stretch, i, what, t))
    files = G.read(HERE / "tracks-2024.csv.gz")
    group, rows = R.pairs(files), []
    run_of = {}
    days = sorted({(d[:-8], np.datetime64(f"{d[-8:-4]}-{d[-4:-2]}-{d[-2:]}")) for (_, d), w in files.items() if any(len(G.far.pairs({(0, 0): [w[i], w[j]]})[1]) for i in range(len(w)) for j in range(i))})
    n = -1
    for k, (p, d) in enumerate(days):
        n += k == 0 or p != days[k - 1][0] or d > days[k - 1][1] + np.timedelta64(1, "D")
        run_of[p + str(d).replace("-", "")] = n
    assert n + 1 == len(group) == 46
    for key, whales in files.items():
        for i in range(len(whales)):
            for j in range(i):
                _, x = G.far.pairs({key: [whales[i], whales[j]]})
                if len(x):
                    a, b = kept[key][i], kept[key][j]
                    m = one_delay(a, b)
                    chance = [np.median(c[:, 0]) for h in (-60, -40, -20, 20, 40, 60) for c in [one_delay(a, b + h)] if len(c)]
                    rows.append((*key, run_of[key[1]], i, j, abs(float(G.far.turn(x[0, 3] - x[0, 4]))), x[0, 0] * x[0, 1] * x[0, 2], len(a), len(b), len(m), int((m[:, 0] >= 0.4).sum()), m[:, 0].max() if len(m) else np.nan,
                                 np.median(m[:, 0]) if len(m) else np.nan, np.median(chance) if chance else np.nan, repeats(m), repeats(m) != G.echo(a, b)))
    y = np.array([r[6] for r in rows])
    print(f"\n2. Is one track of a pair the echo of the other? Both then click together at one delay. Out if 40% of the clicks do in half of the minutes")
    print(f"   score of the pairs {y.sum() / abs(y).sum():+.3f}, {len(rows)} pairs in {n + 1} runs of dates, {sum(r[-1] for r in rows)} judged otherwise by together.py")
    weight = {k: sum(abs(r[6]) for r in rows if r[2] == k) for k in range(n + 1)}
    heavy = max(weight, key=weight.get)
    for name, some in (("all pairs", rows), (f"heaviest run, {weight[heavy] / sum(weight.values()):.0%} of the weight, {min(r[1] for r in rows if r[2] == heavy)} to {max(r[1] for r in rows if r[2] == heavy)}", [r for r in rows if r[2] == heavy])):
        mid = np.array([r[12] for r in some])
        ask = np.array([r[9] for r in some])
        print(f"   {name}: {len(some)} pairs, {sum(r[14] for r in some)} caught by the test, {(ask == 0).sum()} with no minute of 12 clicks each. Minutes asked {ask.sum()}, at 40% or more {sum(r[10] for r in some)}")
        print(f"      share that match, middle of the minutes: {np.nanmedian(mid):.0%} in the middle pair, highest {np.nanmax(mid):.0%}. The same pairs moved by 20 to 60 s: {np.nanmedian([r[13] for r in some]):.0%}, highest {np.nanmax([r[13] for r in some]):.0%}")
    print("   three pairs of the heaviest run minute by minute, those with the lowest, the middle and the highest share:")
    some = sorted((r for r in rows if r[2] == heavy), key=lambda r: r[12])
    for r in (some[0], some[len(some) // 2], some[-1]):
        m = one_delay(kept[r[0], r[1]][r[3]], kept[r[0], r[1]][r[4]])
        print(f"      {r[0]} whales {r[3]} and {r[4]}, {r[5]:.0f} degrees apart, {r[7]} and {r[8]} clicks: " + ", ".join(f"{a:.0%} at {d:+.2f} s" for a, d in m))
    with open(HERE / "gate" / "pairs.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recording,day,run,whale,other,degrees_apart,product_of_drifts,clicks,clicks_other,minutes,minutes_at_40,highest_share,middle_share,middle_share_moved,caught".split(","))
        w.writerows([*r[:5], f"{r[5]:.1f}", f"{r[6]:.4f}", *r[7:11], *(f"{z:.3f}" for z in r[11:14]), int(r[14])] for r in rows)

    print("\n3. The tracks that were left out in stretches with two or more")
    for place, stretch, i, what, t in gone:
        other = next((v for k, v in tracks.items() if k[:2] == (place, stretch) and k[2] == int(what.split()[-1])), None) if what != "machine" else None
        m = one_delay(t, other) if other is not None else np.zeros((0, 2))
        print(f"   {place} {stretch} track {i}, {len(t)} clicks, {what}: " + ", ".join(f"{a:.0%} at {d:+.2f} s" for a, d in m))

    print("\n4. Would an echo be caught? One track of every pair again, late by 0.3 to 7.5 s, the delay growing or shrinking by up to 1.3 ms a second, 5 ms of jitter,")
    print("   only a part of its clicks and as many others from the other track of the pair as make up the number")
    for part in (1.0, 0.8, 0.6, 0.5, 0.4, 0.3):
        hit = asked = 0
        for r in rows:
            a, b = kept[r[0], r[1]][r[3]], kept[r[0], r[1]][r[4]]
            k = rng.random(len(a)) < part
            e = a[k] + rng.uniform(0.3, 7.5) + rng.uniform(-1.3e-3, 1.3e-3) * (a[k] - a[0]) + rng.normal(0, 5e-3, k.sum())
            more = min(len(b), len(a) - k.sum())
            e = once(np.r_[e, rng.choice(b, more, replace=False)])
            m = one_delay(a, e)
            asked += len(m) > 0
            hit += repeats(m)
        print(f"   {part:4.0%} of its clicks: caught in {hit} of {asked}")


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(sys.argv[2])
    else:
        check()
