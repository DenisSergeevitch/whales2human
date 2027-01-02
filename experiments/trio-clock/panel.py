"""Measure printed display columns, without extracting or writing a recording."""
from pathlib import Path
from statistics import median
import hashlib
import sys
import numpy as np
import pymupdf

HASH = "4b8d12eae09b0be836691af8e34000b7db79871c0efce575f491691fb43db461"
RATE = 2035/27


def read(path):
    with open(path, "rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != HASH:
            raise ValueError("unexpected report")
    with pymupdf.open(path) as doc:
        assert len(doc) == 23
        image, = [v for v in doc[14].get_images() if v[2:4] == (2187, 925)]
        pix = pymupdf.Pixmap(doc, image[0])
        assert pix.n == 3 and not pix.alpha
        return np.frombuffer(pix.samples, dtype=np.uint8).reshape(925, 2187, 3).astype(int)


def clusters(cols):
    groups = []
    for c in cols:
        if not groups or c > groups[-1][1]+3:
            groups.append([c, c])
        else:
            groups[-1][1] = c
    return [(lo+hi)/2 for lo, hi in groups]


def anchor(power, a, b):
    line = power[a:b+1]
    x = np.flatnonzero(line == max(line))
    return float(a+(x[0]+x[-1])/2)


def wave(im):
    red, green, blue = im.transpose(2, 0, 1)
    ink = (blue-red >= 24) & (blue-green >= 12)
    return np.minimum(ink[68:224].sum(0), ink[340:500].sum(0))


def spectrum(im):
    line = im[550:760, :, 1].mean(axis=0)
    return {i: line[i]-np.median(line[i-10:i+11]) for i in range(186, 2141)
            if line[i] == max(line[i-2:i+3])}


def match(predicted, candidates):
    # Tolerance windows are disjoint for all admitted periods.
    assert all(t-s >= .30*RATE for s, t in zip(predicted, predicted[1:]))
    left = set(candidates)
    errors = []
    for u in predicted:
        if not left:
            break
        v = min(left, key=lambda x: (abs(u-x), x))
        if abs(u-v) <= .15*RATE:
            errors.append(abs(u-v)/RATE)
            left.remove(v)
    return errors


def measure(label, peaks, end):
    before = [x for x in peaks if 395 <= x <= 890]
    later = [x for x in peaks if x > 1020]
    visible = [x for x in later if x <= end+4*RATE]
    edges = [end, *visible, end+4*RATE]
    longest = max(np.diff(edges))/RATE
    print(label, "fit centers", len(before), "next 4s", len(visible),
          "max empty s", f"{longest:.3f}")
    ten = [end, *[x for x in later if x <= end+10*RATE], end+10*RATE]
    print("  next 10s", len(ten)-2, "max empty with 2px each s",
          f"{(max(np.diff(ten))+4)/RATE:.3f}")
    if later:
        print("  after bracket", len(later), "to last s", f"{(later[-1]-end)/RATE:.3f}",
              "tail to x2140 s", f"{(2140-later[-1])/RATE:.3f}",
              "upper to x2186 with 2px each s", f"{(2186-later[-1]+4)/RATE:.3f}")
    gaps = np.diff(before[-9:])
    if len(gaps) != 8 or min(gaps) < .30*RATE or max(gaps) > .70*RATE:
        print("  phase ineligible")
        return False
    period = float(median(gaps))
    print("  period s", f"{period/RATE:.4f}")
    def predictions(shift):
        times = []
        u = before[-1]+(1+shift)*period
        while u <= end+4*RATE:
            if u > end:
                times.append(u)
            u += period
        return times

    scores = []
    for shift in (0, .5):
        times = predictions(shift)
        diff = match(times, visible)
        print("  phase", shift, "predicted", len(times), "hits", len(diff),
              "absolute residual s", *(f"{v:.3f}" for v in (min(diff), max(diff))) if diff else ["-"])
        scores.append((len(diff), len(times)))
    (hits, n), (alt, _) = scores
    sweep = [predictions(i/1000) for i in range(1000)]
    good = sum(len(match(train, visible)) >= hits for train in sweep)
    print("  shifts with at least as many hits / 1000", good,
          "slot range", min(map(len, sweep)), max(map(len, sweep)))
    return n >= 6 and 4*hits >= 3*n and hits > alt


def main(path):
    im = read(path)
    ruler = (im[34:39].mean(axis=2) < 100).sum(0)
    ticks = clusters([i for i in range(60, 2120) if ruler[i] >= 4])
    assert len(ticks) == 28 and max(abs(x-ticks[0]-i*RATE) for i, x in enumerate(ticks)) < 2
    print("25 to 52, ticks", len(ticks), "span", ticks[-1]-ticks[0],
          "nominal ms per pixel", f"{1000/RATE:.3f}")
    power = wave(im)
    a, b = anchor(power, 350, 365), anchor(power, 996, 1014)
    print("last burst columns", a, b, "difference s", f"{(b-a)/RATE:.3f}")
    ok = []
    for depth in (6, 12, 24):
        peaks = clusters([i for i in range(186, 2141) if power[i] >= depth])
        ok.append(measure(f"wave {depth}", peaks, b))
    print("planned phase decision", "passes" if all(ok) else "not established")
    print("secondary readout, same picture")
    contrast = spectrum(im)
    for level in (15, 25, 35):
        peaks = clusters([i for i in contrast if contrast[i] >= level])
        measure(f"spectrum {level}", peaks, b)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
