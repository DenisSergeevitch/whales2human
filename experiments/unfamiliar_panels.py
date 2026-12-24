"""Read isolated 8-click examples from two published Mauritius plots. No audio."""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader
from scipy import ndimage


# Locator, attributed caller (H for Chesna), panel, horizontal search window.
# D3 is the third Delphine label in GX011645. H5 has only seven clicks.
BOXES = [
    ("D3", "D", 0, 1250, 1450), ("H3", "H", 0, 1550, 1700),
    ("D4", "D", 0, 1750, 1930), ("D5", "D", 0, 2230, 2410),
    ("H4", "H", 0, 2460, 2610), ("D6", "D", 0, 2730, 2910),
    ("H5", "H", 0, 3230, 3370),
    (710, "D", 1, 900, 1010), (713, "D", 1, 1390, 1490),
    (718, "D", 2, 210, 310), (719, "D", 2, 530, 635),
    (723, "C", 2, 1620, 1730), (724, "C", 2, 1850, 1970)]


def panels(png, pdf):
    for f, expected in (
            (png, "687263032e6a105ff29f65b7568542c4eb32cfa366eb3513b79850667e5c2d62"),
            (pdf, "d7d72431665fa01f52a395cb43787cb6db12732157dc3e6286a035a2f331a9ee")):
        if sha256(f.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Check edition of {f.name}")
    with Image.open(png) as img:
        plots = [np.asarray(img.convert("RGB"))]
    book = PdfReader(pdf)
    for page, num in ((14, 128), (15, 138)):
        xo = book.pages[page]["/Resources"]["/XObject"][f"/Im{num}"]
        plots.append(np.frombuffer(xo.get_data(), dtype=np.uint8).reshape(500, 2000, 3))
    return plots


def markers(mask):
    # Circular dot centers. Reward filled interiors and penalize the outer ring.
    y, x = np.ogrid[-6:7, -6:7]
    r = np.hypot(x, y)
    template = 1.*(r <= 4.2) - .50*((r >= 5.2) & (r < 6.3))
    fit = ndimage.correlate(mask.astype(float), template)
    yy, xx = np.where((fit == ndimage.maximum_filter(fit, (5, 5))) & (fit >= 33))
    found = []
    for a, b in sorted(zip(xx, yy), key=lambda k: -fit[k[1], k[0]]):
        if all((a-i)**2+(b-j)**2 >= 9 for i, j in found):
            found.append((a, b))
    return sorted(found)


def measure(image, panel, key, who, x1, x2):
    if not panel:
        color = (0, 0, 255) if who == "D" else (255, 0, 0)
        top, zero, scale, width = slice(254, 680), 1800, 1400, 3800
    else:
        color = (31, 119, 180) if who == "D" else (214, 39, 40)
        top, zero, scale, width = slice(40, 170), 450, 350, 1900
    mask = np.all(image[:, x1:x2] == color, axis=-1)
    # Use pixel centers. Sum the vertical intervals and cross-check against
    # the horizontal span of the click markers (subtract full-color diameter).
    start = 1300 if not panel else 311
    dots = markers(mask[start:zero])
    assert len(dots) == (6 if key == "H5" else 7)
    gaps = np.array([(zero-start-y-.5)/scale for x, y in dots])
    span = (np.ptp(np.nonzero(mask[top])[1])-8)*31/width
    assert abs(span-gaps.sum()) <= 2*31/width
    print("locator, clicks, span discrepancy in ms", key, 1+len(dots), round(1000*(span-gaps.sum()), 2))
    return gaps


def limits(query, refs, pixels):
    """Outer interval for distance. Allow every marker to move independently."""
    def logs(x):
        return np.log(np.append(x, x.sum()))

    d = pixels/350
    lo = logs(query-d) - np.mean([logs(x+d/4) for x in refs], axis=0)
    hi = logs(query+d) - np.mean([logs(x-d/4) for x in refs], axis=0)
    # Spacing error is the population SD of the seven log differences.
    # Its maximum on this box occurs at a corner by convexity. For a lower
    # bound, project onto a fixed centered vector, minimizing one term at
    # a time. Cauchy-Schwarz bounds this projection by the SD.
    corners = np.array(list(product(*zip(lo[:-1], hi[:-1]))))
    upper = corners.std(axis=1).max()
    mid = (lo[:-1]+hi[:-1])/2
    v = mid-mid.mean()
    lower = np.mean(np.where(v < 0, hi[:-1], lo[:-1])*v)/mid.std() if mid.std() else 0
    return np.hypot(max(0, lower), max(0, lo[-1], -hi[-1])), np.hypot(upper, max(-lo[-1], hi[-1]))


def distance(query, refs):
    def profile(x):
        return np.append(np.log(x)-np.log(x).mean(), np.log(x.sum()))

    e = profile(query) - np.mean([profile(x) for x in refs], axis=0)
    a, b = np.mean(e[:-1]**2)**.5, abs(e[-1])
    return a, b, np.hypot(a, b)


def run(png, pdf):
    plots = panels(png, pdf)
    samples = {k: measure(plots[p], p, k, who, x1, x2) for k, who, p, x1, x2 in BOXES}
    d = [samples[k] for k in ("D3", "D4", "D5", "D6")]
    h = [samples[k] for k in ("H3", "H4")]
    keys = [k for k, who, p, x1, x2 in BOXES if p]
    print("query, spacing, duration, both, +Chesna nearest, D only bounds (+/-1,2), min/max dropping one")
    for k in keys:
        q = samples[k]
        a, b, total = distance(q, d)
        assert np.allclose(limits(q, d, 0), total)
        lows = [distance(q, d[:i]+d[i+1:])[2] for i in range(len(d))]
        print(k, *np.round([a, b, total, min(total, distance(q, h)[2]),
                            *limits(q, d, 1), *limits(q, d, 2), min(lows), max(lows)], 5))
        print("Chesna +/-2", k, *np.round(limits(q, h, 2), 5))
    for gallery in ([d], [d, h]):
        scores = np.array([[min(distance(samples[k], refs)[m] for refs in gallery)
                            for k in keys] for m in range(3)])
        print("profiles", len(gallery), "always accept, D accepted /4, C rejected /2", 4, 0)
        for name, row in zip(("spacing", "duration", "both"), scores):
            print(name, "D accepted, C rejected", sum(row[:4] <= .10), sum(row[4:] > .10),
                  "separable", max(row[:4]) < min(row[4:]),
                  "D closer /8", sum(x < y for x, y in product(row[:4], row[4:])))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("png", type=Path)
    p.add_argument("pdf", type=Path)
    a = p.parse_args()
    run(a.png, a.pdf)
