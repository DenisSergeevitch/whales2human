"""Digitize the vertical panel of Skarsoulis et al. (2022), Fig. 14B."""
import argparse
from itertools import permutations
from statistics import mean, median
from pathlib import Path
from hashlib import sha256

import numpy as np
import pypdfium2 as pdf
from PIL import Image
from scipy.ndimage import label, find_objects


def figure(path):
    if sha256(Path(path).read_bytes()).hexdigest() != "4deb327aa27727d80584de6dfe2c3b75503c95c53bbf29cae8b7b91c9d5ecfea":
        raise ValueError("unexpected article version")
    # Join the eight original 300 dpi tiles without resampling.
    doc = pdf.PdfDocument(path)
    page = doc[14]
    img = np.zeros((900, 1418, 3), dtype=np.int16)
    for obj in page.get_objects():
        if obj.type != pdf.raw.FPDF_PAGEOBJ_IMAGE:
            continue
        x, _, _, top = obj.get_bounds()
        col = round((x - 129.972) * 300 / 72)
        row = round((327.648 - top) * 300 / 72)
        tile = np.asarray(obj.get_bitmap().to_pil().convert("RGB"))
        h, w = tile.shape[:2]
        img[row:row+h, col:col+w] = tile
    return img


# Pixel origins in the reassembled raster. Axis endpoints (7,11 h), (0,1200 m).
M_PER_PX = 1200 / (582.5 - 204)
S_PER_PX = 4 * 3600 / (1397.5 - 898)


def centers(rgb, threshold=160):
    """Group red marker cores at each distinguishable plotted time."""
    r, g, b = rgb.transpose(2, 0, 1)
    redness = r - np.maximum(b, g)
    mask = np.zeros_like(r, dtype=bool)
    mask[205:582, 899:1397] = True
    lab, _ = label(mask & (redness > threshold), structure=np.ones((3, 3)))
    cores = []
    for i, area in enumerate(find_objects(lab), 1):
        yy, xx = np.where(lab[area] == i)
        if len(xx) >= 4:
            cores.append((float(xx.mean() + area[1].start),
                          float(yy.mean() + area[0].start), int(np.ptp(yy))))
    groups = []
    for item in sorted(cores):
        if not groups or item[0] - groups[-1][0][0] > 2:
            groups.append([])
        groups[-1].append(item)
    xx = [int(median([c[0] for c in group]) + .5) for group in groups]
    splits = sorted(np.argsort(np.diff(xx))[-2:] + 1)
    for i, group in enumerate(groups):
        station = 1 + sum(i >= k for k in splits)
        x = xx[i]
        y = median([c[1] for c in group])
        # One connected tall core could conceal multiple centers.
        spread = max((span / 2 + .5 if span > 10 else 0) for _, _, span in group)
        stem = np.where(mask[:, x] & (redness[:, x-1:x+2].max(axis=1) > 35))[0]
        bar = (int(stem[0]), int(stem[-1])) if len(group) == 1 and not spread else None
        yield int(station), x, y, spread, bar, len(group)


# Return pixel ordinates in PDF coordinates for either encoding.
def columns(rgb, kind, t, web):
    x0, y0, height = (915.5, 234.5, 378) if web else (898, 204, 378.5)
    r, g, b = rgb.transpose(2, 0, 1)
    if kind == "blue":
        good = (r < 200) & (g-r >= t) & (b-r >= t) & (b >= g-10)
    else:
        good = r < t
    good[:int(y0)+2] = good[int(y0+height)-1:] = False
    good[:, :int(x0)+2] = good[:, int(x0)+498:] = False
    if kind == "ink":
        lab, n = label(good, structure=np.ones((3, 3)))
        sizes = np.bincount(lab.ravel())
        keep = np.zeros(n+1, dtype=bool)
        for i, (_, sl) in enumerate(find_objects(lab), 1):
            keep[i] = sizes[i] >= 4 and sl.stop-sl.start >= 3
        good = keep[lab]
    # Same frame width (499.5 px). Round half columns up.
    return {x: 204 + (np.flatnonzero(good[:, int(x + x0 - 898 + .5)]) - y0)
            * 378.5 / height for x in range(900, 1396)}


def read(cols, x, explain=False):
    l = next((i for i in range(x, x-11, -1) if cols[i].size), None)
    r = next((i for i in range(x, x+11) if cols[i].size), None)
    if l is None or r is None:
        return "no bracket" if explain else None
    # A run with two absent native rows has separation 3, even if the
    # rescaled WebP ordinates differ by slightly more than 3.
    if any(np.any(np.rint(np.diff(cols[i])) > 3) for i in (l, r)):
        return "split trace" if explain else None
    # Median at the chosen column, or linear between observed bracketing columns.
    u, v = (float(median(cols[i])) for i in (l, r))
    y = u if l == r else u + (v-u)*(x-l)/(r-l)
    ink = np.r_[cols[l], cols[r]]
    return y, float(ink.min()), float(ink.max()), l, r


def case(cols, mark, tol):
    s, x, y, spread, bar, count = mark
    a = (y-tol-spread, y+tol+spread)
    reads = [read(cols, i) for i in range(x-tol, x+tol+1)]
    ref = reads[tol]
    if None in reads:
        limits = (204., 582.5)
    elif not tol:
        limits = (ref[0], ref[0])
    else:
        limits = (min(q[1] for q in reads)-tol, max(q[2] for q in reads)+tol)
    relation = "unresolved"
    if bar and ref:
        lo, hi = bar
        if hi+tol < limits[0] or lo-tol > limits[1]:
            relation = "disjoint"
        elif lo+tol <= limits[0] and hi-tol >= limits[1]:
            relation = "inside"
    return s, x, y, a, limits, ref, relation


def distance(y, a):
    return max(0, a[0]-y, y-a[1])


def bounds(A, Y):
    """Sharp gain range for independent intervals. All inputs in common pixels."""
    # At any constant c the worst recorder value minimizes |y-c|-|y-a|
    # at the point of Y closest to c. Use the farther acoustic endpoint.
    # The resulting piecewise concave sum takes a minimum at a knot.
    def worst(c, a, interval):
        y = min(interval[1], max(interval[0], c))
        return abs(y-c) - max(abs(y-v) for v in a)

    low = min(mean(worst(c, a, box) for a, box in zip(A, Y))
              for pair in Y for c in pair)
    # Absolute deviations from a median sum to top-half sum minus bottom-half
    # sum. Maximize over sign permutations, then over coordinates separately.
    def best(sign, a, box):
        if sign:
            y = box[int(sign > 0)]
            return sign*y - distance(y, a)
        return -max(0, box[0]-a[1], a[0]-box[1])

    half = len(Y)//2
    signs = [-1, 1]*half + [0]*(len(Y) % 2)
    high = max(mean(best(k, a, box) for k, a, box in zip(p, A, Y))
               for p in set(permutations(signs)))
    return low*M_PER_PX, high*M_PER_PX


def scores(group):
    a = [q[2] for q in group if q[5]]
    y = [q[5][0] for q in group if q[5]]
    n = len(a)
    if n < 2:
        return None

    def err(series):
        return mean(abs(i-j) for i, j in zip(series, y)) * M_PER_PX

    return (err(a), err([median(y)]*n), err([median(a)]*n), err(a[::-1]),
            mean(err(a[i:]+a[:i]) for i in range(1, n)))


def fmt(values):
    return " ".join(f"{v:.2f}" for v in values)


def run(cols, marks, detail=False):
    panels = {}
    for tol in (0, 2, 4):
        panel = [case(cols, m, tol) for m in marks]
        panels[tol] = [[q for q in panel if q[0] == s] for s in (1, 2, 3)]
    for row in zip(*[sum(v, []) for v in panels.values()]):
        if detail or row[0][5] is None:
            s, x, y, _, _, ref, _ = row[0]
            trace = f"{ref[0]:.2f} {ref[3]}-{ref[4]}" if ref else read(cols, x, explain=True)
            print("point", s, x, f"{y:.2f}", trace, *(q[-1] for q in row))
    primary = panels[0]
    support = [sum(q[5] is not None for q in g) for g in primary]
    print("support", *support, "of", *map(len, primary))
    per = [scores(g) for g in primary]
    robust = min(support) >= 3
    win = robust
    for ids in ((0,), (1,), (2,), (0, 1, 2), (1, 2), (0, 2), (0, 1)):
        groups = [per[i] for i in ids]
        metrics = "unavailable"
        if all(groups):
            values = list(map(mean, zip(*groups)))
            metrics = fmt(values)
            if len(ids) >= 2:
                win &= values[0] < min(values[1:])
        ranges = []
        for tol, units in panels.items():
            pair = [bounds([q[3] for q in units[i]], [q[4] for q in units[i]]) for i in ids]
            lo, hi = map(mean, zip(*pair))
            if tol and len(ids) >= 2:
                robust &= lo > 0
            ranges.append(f"[{lo:.2f},{hi:.2f}]")
        print("".join(str(i+1) for i in ids), metrics, *ranges)
    verdict = "inconclusive" if min(support) < 3 else (
        "failed" if not win else "robust" if robust else "uncertain")
    print("decision", verdict)


def main(path, webp):
    rgb = figure(path)
    marks = list(centers(rgb))
    print(f"seconds per pixel {S_PER_PX:.2f}, metres per pixel {M_PER_PX:.3f}")
    print("station x center cores extra_px bar")
    for s, x, y, spread, bar, count in marks:
        print(s, x, f"{y:.2f}", count, spread, bar)
    print("m: matched recorder_constant acoustic_constant reversed shifts",
          "gain_bounds_all_times_px_tolerance=0,2,4")
    sources = [("PDF", rgb)]
    if webp:
        if sha256(webp.read_bytes()).hexdigest() != "529497afe2086097c3b4a0eab18f7ff66248a035297fdd992b15fb7de3496b31":
            raise ValueError("unexpected WebP")
        sources.append(("WebP", np.asarray(Image.open(webp).convert("RGB"), dtype=np.int16)))
    for name, data in sources:
        modes = [("ink", [175, 150, 195])]
        if name == "PDF":
            modes.insert(0, ("blue", [10, 20, 35]))
        for kind, thresholds in modes:
            for t in thresholds:
                print(name, kind, t)
                cols = columns(data, kind, t, name == "WebP")
                run(cols, marks, detail=t in (10, 175))
                if t in (10, 175):
                    print("without joined core")
                    run(cols, [m for m in marks if not m[3]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("article", type=Path)
    parser.add_argument("--webp", type=Path)
    args = parser.parse_args()
    main(args.article, args.webp)
