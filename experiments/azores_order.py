"""T-630. Separate proximity from order in published Azores coda marks."""
import argparse
from collections import defaultdict
from hashlib import sha256

import numpy as np
import pymupdf

SHA = "83556d9418abdf0b3c5431d445e738b218ee4833469c8e45480ccfa697406d1b"
FRAMES = {"211b": (88, 688, 33, 193), "222a": (797, 1401, 33, 198),
          "222b": (88, 687, 262, 422), "226a": (797, 1402, 262, 426),
          "228a": (88, 687, 490, 650)}


def read(path):
    with pymupdf.open(path) as doc:
        ref, = [r[0] for r in doc[5].get_images() if r[2:4] == (1403, 733)]
        if sha256(doc.xref_stream_raw(ref)).hexdigest() != SHA:
            raise ValueError("Unexpected Figure 1 JPEG")
        pix = pymupdf.Pixmap(doc, ref)
        return np.frombuffer(pix.samples, np.uint8).reshape(733, 1403, 3).astype(int)


def groups(columns, left):
    x = np.flatnonzero(columns)+left
    return np.array([(v[0], v[-1]) for v in np.split(x, np.flatnonzero(np.diff(x)>3)+1)
                     if len(v)]).reshape(-1, 2)


def extract(rgb, dark, mask=False):
    for tag, (x, end, y, bottom) in FRAMES.items():
        left = x+9
        crop = rgb[y+9:bottom-8, left:end-8]
        r, g, b = crop.transpose(2, 0, 1)
        orange = (r-b > 100) & (r-g > 45)
        black = crop.max(2) < dark
        if mask:
            windows = np.lib.stride_tricks.sliding_window_view(np.pad(orange, 2), (5, 5))
            black &= ~windows.any((2, 3))
        a = groups(black.any(0), left)
        w = groups(orange.sum(0) >= 3, left)
        yield tag, left, crop.shape[1], a, w


def pairs(a, b, radius):
    if not len(a) or not len(b):
        return []
    d = abs(a[:, None]-b)
    near_a = d == d.min(0)
    near_b = d == d.min(1)[:, None]
    both = near_a & near_b & (near_a.sum(0) == 1) & (near_b.sum(1)[:, None] == 1)
    return list(zip(*np.where(both & (d <= radius))))


def exact(rgb, mask):
    local, global_counts = [], []
    total = 0
    for tag, left, width, A, B in extract(rgb, 130, mask):
        a, b = A.mean(1), B.mean(1)
        counts = np.array([len(pairs((a-left+k) % width+left, b, 20))
                           for k in range(width)])
        total += counts[0]
        local.append(counts[np.r_[-60:-20, 21:61]])
        global_counts.append(counts[1:])
    coupled = [local[0], local[1]+local[2], *local[3:]]
    for name, arrays in [("global", global_counts), ("local", local), ("coupled", coupled)]:
        ways = np.array([1], dtype=np.int64)
        for counts in arrays:
            ways = np.convolve(ways, np.bincount(counts))
        print("exact", mask, name, total, ways[total:].sum(), ways.sum(),
              ways[total:].sum()/ways.sum())


def audit(rgb, radius=20, dark=130, pad=0, rows=False):
    daily = defaultdict(list)
    rng = np.random.default_rng(365)
    null = np.zeros(999, int)
    total = 0
    print("radius dark padding", radius, dark, pad)
    for tag, left, width, A, B in extract(rgb, dark):
        a, b = A.mean(1), B.mean(1)
        links = pairs(a, b, radius)
        total += len(links)
        print(tag, "A B pairs unmatched A B", len(a), len(b), len(links),
              len(a)-len(links), len(b)-len(links))
        for i, j in links:
            sign = int(np.sign(b[j]-a[i]))
            clear = A[i, 1]+2*pad < B[j, 0] or B[j, 1]+2*pad < A[i, 0]
            daily[tag[:3]].append((sign, sign if clear else -1, sign if clear else 1))
            if rows:
                print("pair", tag, *A[i], *B[j], sign, int(clear))
        for k, step in enumerate(rng.integers(1, width, len(null))):
            shifted = (a-left+step) % width + left
            null[k] += len(pairs(shifted, b, radius))
    for day, scores in daily.items():
        s, low, high = np.array(scores).T
        print(day, "lead tie trail clear+ clear-", sum(s > 0), sum(s == 0),
              sum(s < 0), sum(low > 0), sum(high < 0))
    means = np.array([np.mean(v, 0) for v in daily.values()])
    print("center low high", means.mean(0), "reverse", -means.mean(0)[0])
    if len(means) > 1:
        print("drop dates", (means.sum(0)-means)/(len(means)-1))
    print("pairs null median p95 >=observed", total, *np.quantile(null, [.5, .95]),
          sum(null >= total))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    rgb = read(args.pdf)
    audit(rgb, rows=args.rows)
    for options in [dict(radius=10), dict(radius=30), dict(dark=90), dict(pad=1)]:
        audit(rgb, **options)
    exact(rgb, False)
    exact(rgb, True)
    for tag, _, _, A, B in extract(rgb, 130):
        if tag == "222a":
            j, = np.flatnonzero(B[:, 0] == 1292)
            a, b = A.mean(1), B.mean(1)
            for x in range(B[j, 0], B[j, 1]+1):
                b[j] = x
                partner = [A[i].tolist() for i, k in pairs(a, b, 20) if k == j]
                dist = abs(a-x)
                print("neighbor", x, partner, "nearest ties", sum(dist == min(dist))-1)
