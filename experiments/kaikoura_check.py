"""Recount horizontal strokes from raw PDF commands, and compare Figure 4.7."""
import re
import sys
import numpy as np
from pypdf import PdfReader
import pymupdf


def horizontal(path):
    stream = PdfReader(path).pages[84].get_contents().get_data()
    segments = re.findall(rb'([.\d]+) ([.\d]+) m\s+([.\d]+) ([.\d]+) l\s+S', stream)
    stamps, values = [], []
    for line in segments:
        x, y, u, v = map(float, line)
        if 15.20 < (u-x) < 15.28 and 2308 <= y <= 4269 and y == v:
            stamps.append(1800 + ((u+x)/2-2088.08)*1800/(4394.96-2088.08))
            values.append(100*(y-3288.29)/(3833.25-2743.96))
    assert len(stamps) == 6846
    print("horizontal centers", len(stamps), "min dx seconds",
          min(np.diff(np.unique(stamps))), "below -5", sum(v < -5 for v in values))
    return np.array(stamps), np.array(values)


def peaks(values):
    z = values[values < -5]
    result = []
    while len(z) >= 6:
        centers = np.arange(-85, -5)
        incl = abs(z-centers[:, None]) <= 4
        n = incl.sum(1)
        if max(n) < 6:
            break
        ties = [(abs(c-np.median(z[r])), c, np.median(z[r]))
                for c, r in zip(centers[n == max(n)], incl[n == max(n)])]
        center = min(ties)[2]
        result.append(center)
        z = z[abs(z-center) > 8]
    return np.sort(result)


def find(a, b):
    x, y = peaks(a), peaks(b)
    if min(len(x), len(y)) < 2:
        return
    ok = abs(x[:, None]-y) <= 5
    i, j = np.nonzero(ok & (ok.sum(1)[:, None] == 1) & (ok.sum(0) == 1))
    candidates = []
    for u in range(len(i)):
        for v in range(u+1, len(i)):
            if x[i[v]]-x[i[u]] >= 15 and y[j[v]]-y[j[u]] >= 15:
                candidates.append((x[i[[u, v]]], y[j[[u, v]]]))
    # No ranking needed if the count check below validates both paths.
    assert len(candidates) <= 1
    return candidates[0] if candidates else None


def recount(t, z, strict):
    times, losses, records = [], [], []
    for issue in range(1380, 3961, 20):
        windows = [z[(t >= issue+i) & (t < issue+i+20)] for i in (-60, -40, -20, 0)]
        p = find(*windows[:2])
        if p is None:
            continue
        def count(values, centers):
            in_band = abs(values-centers[:, None]) <= 4
            if strict:
                in_band &= values < -5
            return in_band.sum(1)
        a, b = [count(v, c) for v, c in zip(windows[:2], p)]
        if min(*a, *b) < 6:
            continue
        times.append(issue)
        g, o = [count(v, p[1]) for v in windows[2:]]
        background = [10+(abs(v-np.r_[p[0], p[1]][:, None]).min(axis=0) > 4).sum()
                      for v in windows[:2]]
        shared = np.maximum(0, (3*b-a)/2)*max(.75, min(1.25, background[1]/background[0]))
        pred = shared*(1+np.minimum(b/a, 1)[::-1])/2
        losses.extend(np.abs(np.stack((b, shared, pred), axis=-1)-o[:, None]))
        for k in (0, 1):
            records.append([issue, k, a[k], b[k], o[k], g[k], shared[k], pred[k]])
        print("recount", issue, a, b, g, o, shared, pred.round(5))
    print("strict", strict, "times", times, "MAE", np.mean(losses, axis=0).round(6))
    return records


def target(path):
    with pymupdf.open(path) as doc:
        page = doc[93]
        assert "Figure 4.7:" in page.get_text()
        plots = page.get_drawings()
    # Six legend markers in increasing tau subscript order on PDF page 94.
    out = [[] for _ in range(6)]
    for mark in plots:
        r = mark['rect']
        n = len(mark['items'])
        w, h = round(r.width, 1), round(r.height, 1)
        k = {(4, 1.5, 1.5): 0, (4, 4.6, 4.6): 1, (1, 3.7, 3.7): 3,
             (1, 0, 4.6): 4}.get((n, w, h))
        if (n, w, h) == (3, 5.2, 4.5):
            k = 2 if sum(seg[1].y for seg in mark['items']) > 1.5*(r.y0+r.y1) else 5
        if k is not None:
            out[k].append((r.x0+r.x1)/2)
    assert all(abs(q[-1]-163.776) < .01 for q in out)
    print("Fig 4.7 series sizes", [len(q)-1 for q in out])
    return [1800+(np.sort(q[:-1])-210.904)*1200/(434.034-210.904) for q in out]


def match(a, b, tol):
    i = hits = 0
    for v in sorted(a):
        while i < len(b) and b[i] < v-tol:
            i += 1
        if i < len(b) and b[i] <= v+tol:
            i += 1
            hits += 1
    return hits


def compare(t, z, series):
    # Union of qualifying history, gap and outcome windows.
    steep, shallow = (np.sort(t[(2680 <= t) & (t < 2780) & (z < -5) & (abs(z-c) <= 4)])
                      for c in (-22, -5.2))
    print("overlap", len(steep), len(shallow), "same x", match(steep, shallow, .01),
          "within .5", match(steep, shallow, .5))
    for k, s in enumerate(series, 2):
        print("target counts", k, [int(((s >= t0) & (s < t0+20)).sum())
                                   for t0 in range(2680, 2780, 20)])
    for j, a in enumerate((steep, shallow)):
        for k, s in enumerate(series, 2):
            print("target", j, k, [match(a+d, s, .5) for d in (0, -30, -20, -10, 10, 20, 30)])
        # Descriptive, after the fixed controls. Can a nearby offset tie the match?
        local = [match(a+d, series[0], .5) for d in range(-30, 31)]
        print("local tau12", j, local[30], "at least as many",
              [i-30 for i, n in enumerate(local) if n >= local[30]])


if __name__ == "__main__":
    path, log = sys.argv[1:]
    t, z = horizontal(path)
    lines = [list(map(float, s.split()[1:])) for s in open(log) if s.startswith('trial ')]
    expected = []
    for mode in (True, False):
        expected.extend(recount(t, z, mode))
    np.testing.assert_allclose(np.array(lines)[:, [0, 1, 4, 5, 6, 14, 8, 16]], expected, atol=1e-6)
    compare(t, z, target(path))
