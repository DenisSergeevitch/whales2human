#!/usr/bin/env python3
"""A judge of echo lines for places with one microphone. A whale's click is now louder, now fainter than its neighbours. Its echo must follow: a louder click has a louder echo.

    python3 louder_too.py LIST LINES OUT [PROCESSES] [islands]      LINES: a table with recording, finder, piece, mid, ms, way, score

For one line and the 60 s around its middle:
 1. Take every sound of 6 dB or more over the noise, and its loudness.
 2. Take the loudest level within 2 ms of the place where the line puts its echo.
 3. From both take away the mean of the 9 neighbours, so that only "louder or fainter than the neighbours" is left.
 4. follow = the correlation of the two, less the mean of the same correlation at eight wrong delays (17, 31, 47 and 61 ms to each side). The wrong delays take out what every delay after a loud click has, its tail.
 5. twice (no_beat.py) = what stands at twice the delay, as a share of what stands at the delay. An echo gives about 0, the beat of a ship about 1.
 The line is confirmed if follow is .15 or more and twice at most .5. wrong, wrong_twice = the same for a delay 73 ms later, where the line claims nothing.
Fewer than 12 sounds: no answer. No finder and no remover uses "follow". The mended finder uses "twice", so the count is also shown without it.
"""
import collections, csv, gzip, sys
import numpy as np

ASIDE, FAR, LEAST, WIDE, FEW, SURE, BEAT = (-61, -47, -31, -17, 17, 31, 47, 61), 73, 6., 9, 12, .15, .5


def confirmed(follow, twice): return follow is not None and follow >= SURE and twice <= BEAT


def rest(x): return x - np.convolve(np.pad(x, WIDE // 2, "edge"), np.ones(WIDE) / WIDE, "valid")
def same(u, v): return float((u * v).mean() / (u.std() * v.std() + 1e-9))


def follow(t, s, L, rate, mid, ms, way):
    """t, s: the sounds (s; dB). L: the loudness over the noise, rate times a second."""
    i = np.flatnonzero((np.abs(t - mid) < 30) & (s >= LEAST))
    if len(i) < FEW: return len(i), None
    h = int(.002 * rate); u = rest(s[i])
    def at(d): g = np.clip(((t[i] + (ms + d + way * (t[i] - mid)) / 1e3) * rate).astype(int), h, len(L) - h - 1); return same(u, rest(np.max([L[g + q] for q in range(-h, h + 1)], 0)))
    return len(i), at(0) - float(np.mean([at(d) for d in ASIDE if ms + d > 18]))


def one(q):
    import places_here, read4 as r, finder4, no_beat
    from read_islands import runs
    w, rh, rs = r.w, r.rh, r.rs; o, name, size = [], q["file"], int(q["bytes"]); w.HEAD.clear(); w.LINE.clear(); B = LINES.get(f"p_{q['deployment']}_{w.stamp(name)}", {})
    if not B: return o
    data, got, sha = rh.fetch(name, size); view = memoryview(data); far = w.fetch; w.fetch = lambda n, a, b: bytes(view[a:b]); k = -1
    try:
        n = w.length(name)
        for a, b, late in runs(name):
            for s0 in np.arange(a, min(b, n) - 20, rs.PIECE):
                k += 1
                if k not in B: continue
                x, t0 = rh.cut(name, size, s0, min(s0 + rs.PIECE, b, n)); t0 += late; z = w.clicks(x); y = SOUNDS(z)
                for u in B[k]: v = [follow(y["t"], y["s"], z["L"], r.l.FB, float(u["mid"]) - t0, float(u["ms"]) + d, float(u["way"])) for d in (0, FAR)]; at2 = [no_beat.twice(y["t"], y["s"], z["L"], r.l.FB, float(u["mid"]) - t0, float(u["ms"]) + d, float(u["way"])) for d in (0, FAR)]; o.append([*u.values(), v[0][0], *("" if e is None else round(e, 3) for _, e in v), *(round(e, 3) for e in at2)])
    finally: w.fetch = far; view.release()
    return o


if __name__ == "__main__":
    import places_here, read4 as r, finder4, csv
    from multiprocessing import get_context
    a = sys.argv[1:]; SOUNDS = finder4.sounds; r.w.PREFIX, r.w.BUCKET = places_here.ISLANDS if "islands" in a else places_here.HERE_; LINES = collections.defaultdict(lambda: collections.defaultdict(list)); head = None
    for u in csv.DictReader((gzip.open if a[1].endswith("gz") else open)(a[1], "rt")): head = list(u); LINES[u["recording"]][int(u["piece"])].append(u)
    LINES = {k: dict(v) for k, v in LINES.items()}; J = list(csv.DictReader(open(a[0])))
    with get_context("fork").Pool(int(a[3]) if a[3:] else 4, maxtasksperchild=8) as p, open(a[2], "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n"); W.writerow([*head, "sounds", "follow", "wrong", "twice", "wrong_twice"])
        for v in p.imap(one, J, 1): W.writerows(v); f.flush()
