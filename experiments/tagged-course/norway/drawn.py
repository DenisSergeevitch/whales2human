"""Heading, pitch and depth by minutes of two tags that are in no table with a heading, from the drawings in Appendix B of the 3S3 data report (S300F):
sw19_241b, and sw19_250a, the second tag on the whale of sw19_250b.

    python3 drawn.py PDF TABLE OUT   needs pymupdf; TABLE is the output of table.py, OUT the same table with the two tags added
PDF: SHA-256 2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19. The reading is tried on the pages of tags that are in the table, each against its own rows."""
import hashlib
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "buzz-marks"))
import plots  # noqa: E402

HASH = "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19"
PAGES = {184: ("sw19_241a", "2019-08-29"), 220: ("sw19_244a", "2019-09-02"), 242: ("sw19_248b", "2019-09-05"), 300: ("sw19_255b", "2019-09-12"),
         313: ("sw19_255c", "2019-09-12"), 320: ("sw19_255d", "2019-09-12"), 333: ("sw19_259b", "2019-09-16")}
ADD = {197: ("sw19_241b", "sw19_241a", "2019-08-29", "29-Aug-2019 09:43:14"), 258: ("sw19_250a", "sw19_250b", "2019-09-07", "07-Sep-2019 11:32:14"),
       260: ("sw19_250a", "sw19_250b", "2019-09-07", "07-Sep-2019 11:32:14"), 263: ("sw19_250a", "sw19_250b", "2019-09-07", "07-Sep-2019 11:32:14"),
       266: ("sw19_250a", "sw19_250b", "2019-09-08", "07-Sep-2019 11:32:14")}     # new tag, tag that lends its minutes and sessions, date of the first hour, tagged
GREY, BLACK = 0.6, 0.0                          # colours of heading and pitch


def line(p, low, high, colour):
    """the line of that colour in the panel whose axis has the labels low and high: seconds after midnight, value"""
    words = [((a + c) / 2, (b + d) / 2, t) for a, b, c, d, t, *_ in p.get_text("words")]
    clock = sorted(w for w in words if re.fullmatch(r"\d\d:\d\d", w[2]))
    sec = np.array([int(t[:2]) * 3600 + int(t[3:]) * 60 for *_, t in clock])
    sec += 86400 * np.r_[0, np.cumsum(np.diff(sec) < 0)]
    drawn = p.get_drawings()
    down = sorted({g["rect"].x0 for g in drawn if g["type"] == "s" and g["rect"].width < .1 and g["rect"].height > 50 and g["color"] and min(g["color"]) > .8})
    kx = np.polyfit([plots.near(x, down) for x, *_ in clock], sec, 1)     # the printed hours stand a little beside their grid lines
    line.beside = np.median(np.polyval(kx, [x for x, *_ in clock]) - sec)
    grid = sorted({g["rect"].y0 for g in drawn if g["type"] == "s" and g["rect"].height < .1 and g["rect"].width > p.rect.width / 2})
    first = next(y for x, y, t in words if t == str(low) and x < clock[0][0])
    at = [plots.near(min((y for x, y, t in words if t == str(v) and x < clock[0][0]), key=lambda y: abs(y - first)), grid) for v in (low, high)]
    room = abs(at[0] - at[1]) * .45 if colour == GREY else 1
    pts = {(q.x, q.y) for g in drawn if g["type"] == "s" and g["color"] and abs(g["color"][0] - colour) < .02 and len(g["items"]) > 1 and min(at) - room <= g["rect"].y0 and g["rect"].y1 <= max(at) + room
           for i in g["items"] if i[0] == "l" for q in i[1:3]}
    pts = np.array(sorted(pts))
    return np.polyval(kx, pts[:, 0]), low + (pts[:, 1] - at[0]) / (at[1] - at[0]) * (high - low)


def minutes(p, path, n, starts):
    """per minute from `starts` (seconds after midnight): mean heading, mean pitch, least and first depth"""
    (th, h), (tq, q), (tz, z) = line(p, -100, 100, GREY), line(p, -90, 90, BLACK), plots.page((path, n))[2].T
    out = []
    for s in starts:
        a, b, c = (th >= s) & (th < s + 60), (tq >= s) & (tq < s + 60), (tz >= s) & (tz < s + 60)
        out.append([np.angle(np.exp(1j * np.radians(h[a])).mean()), np.angle(np.exp(2j * np.radians(q[b])).mean()) / 2, z[c].min(), z[c][0]] if min(a.sum(), b.sum()) >= 10 and c.sum() >= 3 else [np.nan] * 4)
    return np.array(out)


if __name__ == "__main__":
    import pymupdf
    pdf, table, out = sys.argv[1:]
    assert hashlib.sha256(open(pdf, "rb").read()).hexdigest() == HASH, "another version of the file"
    Z, book = dict(np.load(table)), pymupdf.open(pdf)
    for n, (tag, day) in PAGES.items():
        i, zero = Z["Deploy"] == tag, np.datetime64(day, "s").astype(float)
        m = minutes(book[n - 1], pdf, n, Z["datetime"][i] - zero)
        ok = np.isfinite(m[:, 0])
        turn = np.degrees(abs(np.angle(np.exp(1j * (m[ok, 0] - Z["head_mean"][i][ok])))))
        print(f"page {n} {tag}: printed hours {line.beside:+.1f} s beside the grid. {ok.sum()} minutes. Heading off by {np.median(turn):.1f} degrees (median), {np.quantile(turn, .9):.1f} (90%), pitch by "
              f"{np.median(np.degrees(abs(m[ok, 1] - Z['pitch_mean'][i][ok]))):.1f}, least depth by {np.median(abs(m[ok, 2] - Z['depth_min'][i][ok])):.1f} m")
    for n, (tag, lender, day, tagged) in ADD.items():
        i, zero = Z["Deploy"] == lender, np.datetime64(day, "s").astype(float)
        m = minutes(book[n - 1], pdf, n, Z["datetime"][i] - zero)
        ok = np.isfinite(m[:, 0]) & ~np.isin(Z["datetime"][i], Z["datetime"][Z["Deploy"] == tag])
        k = ok.sum()
        new = {c: v[i][ok] for c, v in Z.items()}
        new |= dict(Deploy=np.full(k, tag), head_mean=m[ok, 0], pitch_mean=m[ok, 1], depth_min=m[ok, 2], tagstart_str=np.full(k, tagged), tagon=np.zeros(k))
        new |= {c: np.full(k, np.nan) for c in ("sfromtot", "depth_mean", "depth_max", "Lat", "Lon", "Vis_lat", "Vis_lon")}
        for c in Z:
            Z[c] = np.concatenate([Z[c], new[c]])
        print(f"page {n} {tag}: printed hours {line.beside:+.1f} s beside the grid. {k} minutes added, {np.mean([np.isin(180, np.round(h[(t >= s) & (t < s + 60)], 1)) for t, h in [line(book[n - 1], -100, 100, GREY)] for s in Z['datetime'][:len(i)][i][ok] - zero]):.0%} of them touch the cut at 180 degrees. Least depth against {lender} in the table: {np.median(abs(m[ok, 2] - Z['depth_min'][:len(i)][i][ok])):.1f} m apart (median)")
    np.savez(out, **Z)
