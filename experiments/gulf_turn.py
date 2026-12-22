"""Compare the Gulf echolocation chart against a clock fixed by the depth plots."""
from collections import Counter
import hashlib
from io import BytesIO
from itertools import permutations
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image
from pypdf import PdfReader

STEP = 23*3600/708
ORIGIN = 40182
GRID = (np.arange(680, 925, 2), np.arange(950, 1295, 2))
INTERVALS = ((675, 930), (945, 1300))
SHIFTS = [0, -2, 2, -30, 30, -60]
ORDERS = list(permutations(range(3)))


def name(order):
    return "".join("ABC"[x] for x in order)


def load(path):
    def pdf(file, expected):
        p = path/file
        assert hashlib.sha256(p.read_bytes()).hexdigest() == expected
        return PdfReader(p)
    doc = pdf("latte.pdf", "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963")
    raw = doc.pages[378]["/Resources"]["/XObject"]["/Fm0"].get_data()
    series = []
    for block in re.findall(rb"(?:(?:[\d.]+ ){4}re\nf\n)+", raw)[:3]:
        points = {}
        for op in block.splitlines()[::2]:
            x, y, w, h = map(float, op.split()[:4])
            points[x] = (1829.88-y-h/2)*800/(1829.88-1029.55)
        series.append(points)
    assert list(map(len, series)) == [13739, 13749, 13743]
    z = np.array([[s.get(x, np.nan) for x in sorted(series[1])] for s in series])
    doc = pdf("hildebrand.pdf", "2ac583b3daf12801f219753bdebdc572f39524a7354894a5c5e0f49c2aa64669")
    obj = doc.pages[9]["/Resources"]["/XObject"]["/Im9"]
    im = Image.open(BytesIO(obj.get_data()))
    r, g, b = np.array(im, int).transpose(2, 0, 1)
    green = (g-r > 80) & (g-b > 80)
    ink = np.asarray(im.convert("L")) < 80
    ys = np.where(green[:, 175:925].sum(axis=1) > 5)[0]
    rows = np.split(ys, np.where(np.diff(ys) > 1)[0]+1)
    assert len(rows) == 32
    lines = []
    for stripe in rows[16:13:-1]:  # 254a, b, c from bottom to top
        xx = np.where(green[stripe, 175:925])[1]+175
        lo, hi = min(xx), max(xx)
        j = stripe[ink[stripe, lo:hi+1].sum(axis=1).argmax()]
        on = ink[j] & (np.arange(im.width) >= lo) & (np.arange(im.width) <= hi)
        lines.append((lo, hi, on))
        print("stripe", min(stripe), max(stripe), j, lo, hi, on.sum())
    return z, lines


def align(z, lines):
    clock = ORIGIN+3*np.arange(z.shape[1])
    print("first depths", z[:, 0].round(1))
    for delta in (-2, 0, 2):
        late = clock+60*delta > 1305*60
        print("after 21:45", delta, "peaks", np.nanmax(z[:, late], axis=1).round(1),
              "minutes >300", (z[:, late] > 300).sum(axis=1)/20)
    for k, (start, end) in enumerate(INTERVALS):
        t = np.arange(start*60, end*60+1, 30)
        d = z[:, (t-ORIGIN)//3]
        for shift in SHIFTS:
            offsets = np.array([shift, 0, 0] if shift == -60 else [shift]*3)
            def observed(move):
                cols = np.rint(201+(t-540*60-move[:, None]*60)/STEP).astype(int)
                valid = np.array([(lo <= c) & (c <= hi)
                                  for c, (lo, hi, _) in zip(cols, lines)]).all(axis=0)
                return valid, np.stack([line[c] for c, (_, _, line) in zip(cols, lines)])
            ok, ink = observed(offsets)
            common, literal = observed(np.zeros(3))
            use = ok & common & np.isfinite(d).all(axis=0)
            def errors(v):
                e = (d[:, use, None] > 100) != v[:, use].T[None, :, :]
                a = e.mean(axis=1)
                return np.array([a[p, range(3)].mean() for p in ORDERS])
            vals = errors(ink)
            print("alignment", k, shift, use.sum(), vals.round(5), "common literal",
                  errors(literal).min().round(5), "within .02",
                  [name(p) for p, q in zip(ORDERS, vals) if q <= vals.min()+.02])


def study(z, lines, order, shift, later):
    # Return the length of the current ink run and the last qualified ending.
    def history(line):
        age = np.zeros(len(line), int)
        for j in np.flatnonzero(line):
            age[j] = age[j-1]+1
        return age, np.flatnonzero((~line) & (np.roll(age, 1) >= 3))
    runs = [history(lines[order.index(i)][2]) for i in range(3)]
    depth = z > 50
    starts = depth.copy()
    starts[:, 1:] &= ~depth[:, :-1]
    dives = np.cumsum(starts, axis=1)
    trials = []
    exclusion = Counter()
    warnings = {}
    for block in range(int(later)+1):
        for m in GRID[block]:
            col = int(np.floor(201+(60*(m-540-shift)-60)/STEP-.5))
            for b in range(3):
                pos = (m*60-ORIGIN)//3
                on, _ = runs[b]
                ends = [(a, int(j)) for a, (_, off) in enumerate(runs) if a != b for j in off
                        if j <= col and (j+.5-201)*STEP+60*(541+shift) > 60*(m-4)]
                warnings[m, b] = ends
                if not on[col]:
                    exclusion[block, "no ink"] += 1
                    continue
                now, prev = z[:, pos], z[:, pos-40]
                old, future = z[b, pos-80], z[b, pos+120]
                if not np.isfinite([*now, *prev, old, future]).all():
                    exclusion[block, "missing"] += 1
                    continue
                if now[b] < 300 or prev[b]-now[b] >= 30:
                    exclusion[block, "shallow/rising"] += 1
                    continue
                features = [now[b]/200, (now[b]-prev[b])/100, (now[b]-old)/200, on[col]/10]
                for a in sorted(set(range(3))-{b}, key=lambda a: (now[a], a)):
                    features.extend([now[a]/200, (now[a]-prev[a])/100])
                trials.append((block, m, b, dives[b, pos], bool(ends), int(now[b]-future >= 100), features))
    train, time, whale, dive, warn, y, features = map(np.array, zip(*trials))
    base = train == 0
    use = train == later
    x, ref, fit = features[use], features[base], y[base]
    t, b, r, w, y = [a[use] for a in (time, whale, dive, warn, y)]
    def forecast(n):
        dist = ((x[:, None, :n]-ref[None, :, :n])**2).sum(axis=2)
        dist[abs(t[:, None]-time[base]) < 10] = np.inf
        pick = np.argsort(dist, axis=1, kind="stable")[:, :10]
        assert np.isfinite(np.take_along_axis(dist, pick, axis=1)).all()
        return (1+fit[pick].sum(axis=1))/12
    own, p = forecast(4), forecast(8)
    def sq(estimate):
        return (y-np.clip(estimate, 0, 1))**2
    benefit = sq(p)-sq(p+.15*w)
    seen, keep = set(), []
    for m, i in zip(t, b):
        keys = {(i, *e) for e in warnings[m, i]}
        keep.append(not keys or bool(keys-seen))
        seen |= keys
    distinct = len(set(zip(b[w & (y == 1)], r[w & (y == 1)])))
    matrix = np.array([[bool(warnings[m, i]) for i in range(3)] for m in GRID[later]])
    rot = np.arange(len(matrix))[:, None]
    fake = matrix[((t-GRID[later][0])//2-rot) % len(matrix), b]
    alt = (sq(p)-sq(p+.15*fake)).mean(1)
    print("score", name(order), shift, later, "n, warned, rises, hits, ends x B, dives hit",
          len(y), w.sum(), y.sum(), y[w].sum(), len(seen), distinct, "errors",
          np.round([sq(q).mean() for q in (own, p, p+.15*w, p-.15*w, own+.15*w)], 6),
          "gain, first, tail", np.round([benefit.mean(), benefit[keep].mean(),
                                          (alt >= benefit.mean()-1e-12).mean()], 6))
    if shift == 0:
        print("excluded", {q: n for (j, q), n in exclusion.items() if j == later})
        for i in range(3):
            use = b == i
            print("recipient", i, use.sum(), w[use].sum(), y[use & w].sum(),
                  round(benefit[use].mean(), 7))
        for j in range(len(t)):
            print("trial", name(order), later, t[j], b[j], int(w[j]), y[j], round(12*p[j]),
                  round(12*own[j]), r[j], int(keep[j]))


if __name__ == "__main__":
    depth, bars = load(Path(sys.argv[1]))
    align(depth, bars)
    if "--align" not in sys.argv:
        for perm in ORDERS:
            for delta in (0, -2, 2):
                study(depth, bars, perm, delta, int("--later" in sys.argv))
