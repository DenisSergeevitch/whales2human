"""Which north do the headings use? The angle of a compass runs from -180 to +180 degrees. If a declination D was added, the heading runs from -180 + D to 180 + D.
So the lowest heading that the data report (S300F, Appendix B) draws for a tag tells D. Beside it: the declination of IGRF-14 at the place and day of the tag.

    python3 north.py PDF TABLE   needs pymupdf and ppigrf 2.2.0; TABLE is the output of drawn.py"""
import sys
from datetime import datetime, timezone

import numpy as np

import drawn
import plots


FAR = ("sw17_182a", "sw17_182b")          # more than a degree off the model


def whose(Z, depth):
    """the tag and day whose depth in the table fits the drawn depth, if it fits five times better than any other tag"""
    t, z = depth
    best = {}
    for k in sorted(set(Z["Deploy"]) - {new for new, *_ in drawn.ADD.values()}):
        i = Z["Deploy"] == k
        for day in np.unique(Z["datetime"][i] // 86400):
            u = Z["datetime"][i] - day * 86400
            ok = (u > t[0]) & (u + 60 < t[-1])
            if ok.sum() > 20:
                least = [z[a:b].min() if b - a > 2 else np.nan for a, b in zip(np.searchsorted(t, u[ok]), np.searchsorted(t, u[ok] + 60))]
                best[k] = min(best.get(k, (np.inf, 0)), (np.nanmedian(abs(np.array(least) - Z["depth_min"][i][ok])), day * 86400))
    a, b, *_ = sorted(best, key=best.get) + [None] * 2
    return (a, best[a][1]) if a and (b is None or best[a][0] * 5 < best[b][0]) else (None, None)


def less(Z, tag, zero, t, h):
    """drawn heading less that of the table, in minutes that do not touch the cut at 180 degrees"""
    i = Z["Deploy"] == tag
    s = Z["datetime"][i] - zero
    out = [np.angle(np.exp(1j * (np.radians(h[a:b]) - v)).mean()) for a, b, v in zip(np.searchsorted(t, s), np.searchsorted(t, s + 60), Z["head_mean"][i]) if b - a >= 10 and h[a:b].max() < 179.9]
    return np.degrees(out)


if __name__ == "__main__":
    import ppigrf
    import pymupdf
    pdf, table = sys.argv[1:]
    Z, book, low, none = np.load(table), pymupdf.open(pdf), {}, []
    for n in range(1, len(book) + 1):
        text = book[n - 1].get_text()
        if "Pitch" not in text or not (p := plots.page((pdf, n))) or len(p[2]) < 100:
            continue
        tag, zero = (drawn.ADD[n][0], None) if n in drawn.ADD else whose(Z, p[2].T)
        tag = {"sw19_250b": "sw19_250a"}.get(tag, tag)     # the report draws tag a of this whale
        if "Heading" not in text:
            none.append(f"{tag} (page {n})")
        elif tag:
            t, h = drawn.line(book[n - 1], -100, 100, drawn.GREY)
            low.setdefault(tag, []).append((h.min(), h.max(), n))
            if tag in FAR and zero is not None:
                d = less(Z, tag, zero, t, h)
                print(f"page {n}: drawn heading less that of the table for {tag}, {len(d)} minutes away from the cut: {np.median(d):+.1f} degrees (median)")
    print("the report draws pitch but no heading for:", ", ".join(none))
    print("tag, pages, lowest and highest heading drawn, added, IGRF-14 at the place and day, difference")
    gaps = {}
    for k, v in sorted(low.items()):
        i = Z["Deploy"] == {"sw19_241b": "sw19_241a", "sw19_250a": "sw19_250b"}.get(k, k)
        la, lo = (np.nanmedian(Z[c][i]) for c in ("Lat", "Lon"))
        east, north, _ = ppigrf.igrf(lo, la, 0, datetime.fromtimestamp(Z["datetime"][i][0], timezone.utc).replace(tzinfo=None))
        d = float(np.degrees(np.arctan2(east, north)).squeeze())
        a, b = min(x[0] for x in v), max(x[1] for x in v)
        gaps[k] = a + 180 - d
        print(k, len(v), f"{a:.1f} {b:.1f} {a + 180:+.1f} {d:+.1f} {gaps[k]:+.1f}")
    small = [k for k in gaps if abs(gaps[k]) < 1]
    print(len(gaps), "tags,", len(small), "within 1 degree, largest of these", f"{max(abs(gaps[k]) for k in small):.1f}.", "The others:", ", ".join(f"{k} {g:+.1f}" for k, g in gaps.items() if k not in small))
