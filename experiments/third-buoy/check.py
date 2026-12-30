"""Independent enumeration and arithmetic. Share only the verified samples and base detector."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from itertools import combinations, groupby
from math import cos, pi
from pathlib import Path
import sys

import numpy as np
from scipy.signal import sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
from pulse import FS, detect, lander


def neighborhoods(m):
    times = m.t.tolist()
    out = {}
    for j, t in enumerate(times):
        if 8*FS <= t < 232*FS:
            a, b = bisect_left(times, t-21000), bisect_right(times, t+60000)
            same = (m.u[a:b]*m.u[j]).sum(1) >= cos(pi/30)
            out[t] = m.t[a:b][same].tolist()
    return out


def families(cones):
    for a, cone in cones.items():
        p = [t for t in cone if t <= a-2400]
        if not p:
            continue
        s = [p[-1], a]
        for t in cone:
            if t >= s[-1]+2400:
                s.append(t)
            if len(s) == 5:
                break
        if len(s) == 5:
            x, y, z, w = sorted(j-i for i, j in zip(s, s[1:]))
            if x >= 5600 and w <= 19200 and 5*x >= 2*(y+z) and 5*w <= 3*(y+z):
                yield tuple(s)


def between(cone, a, b):
    return [t for t in cone if a+2400 <= t <= b-2400]


def rebuild(seqs, cones, shift=0):
    anchors = sorted(cones)
    trials = []
    for s in seqs:
        P, A, _, B, N = s
        t = A + shift*FS
        for a in anchors[bisect_left(anchors, t-32000):bisect_right(anchors, t+32000)]:
            v = cones[a]
            options = [[x for x in v if abs(x-a-y+A) <= 96] for y in (P, B, N)]
            if any(len(op) != 1 for op in options):
                continue
            (p,), (b,), (n,) = options
            if not between(v, p, a) and not between(v, b, n):
                trials.append((s, (p, a, b, n)))
    first = Counter(w[2] for w, t in trials)
    second = Counter(t[1:3] for w, t in trials)
    return first, [(w, t) for w, t in trials if first[w[2]] + second[t[1:3]] == 2]


def times(r):
    a, b, p, n, A, B, M = [int(r[k]) for k in ("a", "b", "p", "n", "wA", "wB", "wM")]
    q = Fraction((B-M)*a + (M-A)*b, B-A)
    half = Fraction(a+b, 2)
    return dict(q=q, half=half, linear=half+Fraction(a-p-n+b, 6),
                mirror=a+b-q, early=q-1920, late=q+1920, reverse=q)


def cosine(a, b):
    den = np.sqrt((a @ a)*(b @ b))
    return (a @ b)/den if den else -1


def inspect(raw, y, center, shifts):
    # Interpolate in a small local coordinate system. Evaluate 129 windows directly.
    start = center // FS * FS - 4
    ref = y[:3, start:start+FS].reshape(3, -1, 8)
    floor = np.median((ref**2).mean(axis=(0, 2)))
    grid = np.arange(-112, 113)
    z = np.array([np.interp(np.arange(-76, 84) + delay, grid, channel[center+grid])
                  for channel, delay in zip(y, shifts)])
    beam = z[:3].sum(0)
    power = (beam[np.arange(129)[:, None] + np.arange(8, 16)]**2).mean(1)/3
    i = int(np.argmax(power))
    ch = z[:, i:i+32]
    peak = center + i - 64
    agree = min(cosine(u, v) for u, v in combinations(ch[:3], 2))
    verify = cosine(ch[3], ch[:3].sum(0))
    clean = np.max(abs(raw[:, peak-32:peak+32])) < .999
    hit = floor > 0 and power[i] >= 4*floor and agree >= .35 and verify >= .5 and clean
    return int(hit), peak-center


def check_pair(rows, counts, waves):
    marks = {k: detect(x) for k, x in waves.items()}
    cones = {k: neighborhoods(m) for k, m in marks.items()}
    seqs = {k: list(families(c)) for k, c in cones.items()}
    checked = 0
    for dst, m in marks.items():
        seen = set()
        x = waves[dst]
        y = sosfilt(lander.SOS, x, axis=1).astype("f4").astype(float)
        for src in sorted(set(waves) - {dst}):
            c, = [r for r in counts if r["target"] == dst and r["witness"] == src]
            first, links = rebuild(seqs[src], cones[dst])
            assert (len(seqs[src]), sum(first.values()), len(links)) == tuple(
                int(c[k]) for k in ("trains", "trials", "unique"))
            for shift, k in [(-5, "minus5"), (5, "plus5")]:
                assert len(rebuild(seqs[src], cones[dst], shift)[1]) == int(c[k])
            actual = {(int(r["a"]), int(r["b"])): r for r in rows
                      if r["target"] == dst and r["witness"] == src}
            totals = Counter()
            for w, (p, a, b, n) in links:
                mid = between(cones[dst][a], a, b)
                keep = (a, b) not in seen
                seen.add((a, b))
                kind = ("gaps", "visible", "crowded")[min(len(mid), 2)]
                totals[kind if keep else "duplicate"] += 1
                if mid:
                    continue
                row = actual.pop((a, b))
                assert tuple(int(row["w"+k]) for k in "PAMBN") == w
                assert (int(row["p"]), int(row["n"]), int(row["keep"])) == (p, n, keep)
                i, j = [np.flatnonzero(m.t == t).item() for t in (a, b)]
                lag = [sum(-(m.v[i]+m.v[j])*FS/3000*v) for v in lander.VERT]
                for k, when in times(row).items():
                    z = round(when)
                    assert z == int(row["at_"+("q" if k == "reverse" else k)])
                    hit, offset = inspect(x, y, z, np.array(lag)*(-1 if k == "reverse" else 1))
                    assert int(row[k]) == hit, (row["date"], src, dst, a, k)
                    if k == "q":
                        assert int(row["offset"]) == offset
                checked += 1
            assert not actual
            for k in ("gaps", "visible", "crowded", "duplicate"):
                assert totals[k] == int(c[k])
        del y
    assert checked == len(rows)
    return checked


def check_d(rows, counts, matches, d):
    cones = neighborhoods(d)
    checked = 0
    for dst in "ABC":
        actual = {(int(r["a"]), int(r["b"])): r for r in matches if r["target"] == dst}
        seqs = [(p, a, (a, b), b, n) for p, a, b, n in
                (tuple(int(r[k]) for k in "pabn") for r in rows
                 if r["target"] == dst and int(r["keep"]))]
        first, links = rebuild(seqs, cones)
        lookup = {w[2]: t for w, t in links}
        c, = [r for r in counts if r["target"] == dst]
        assert int(c["unique"]) == len(lookup)
        for shift, k in [(-5, "minus5"), (5, "plus5")]:
            assert int(c[k]) == len(rebuild(seqs, cones, shift)[1])
        for _, a, key, b, _ in seqs:
            r = actual.pop(key)
            assert first[key] == int(r["offers"])
            state = "ambiguous" if first[key] else "missing"
            if key in lookup:
                p, u, v, n = lookup[key]
                assert tuple(int(r["d"+k]) for k in "pabn") == (p, u, v, n)
                mid = between(cones[u], u, v)
                state = ("zero", "single", "crowded")[min(2, len(mid))]
                if len(mid) == 1:
                    m = mid[0]
                    when = round(Fraction((v-m)*a+(m-u)*b, v-u))
                    assert (int(r["m"]), int(r["r"])) == (m, when)
            assert r["state"] == state
            checked += 1
        assert not actual
    return checked


def main(cache, folder, mode):
    rows = audio.rows(folder / "gaps.csv")
    counts = audio.rows(folder / "pairs.csv")
    if mode == "third":
        third = audio.rows(folder / "third.csv")
        matches = audio.rows(folder / "matches.csv")
    total = 0
    for day, group in groupby(audio.manifest(folder), lambda r: r["date"]):
        def today(items):
            return [r for r in items if r["date"] == day]

        data = {r["device"]: r for r in group}
        if mode == "pairs":
            waves = {d: audio.read(cache, data[d]) for d in "ABC"}
            total += check_pair(today(rows), today(counts), waves)
        else:
            d = detect(audio.read(cache, data["D"]))
            total += check_d(today(rows), today(third), today(matches), d)
        print(mode, day, total, "checked", flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else HERE,
         sys.argv[2])
