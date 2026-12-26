"""Does every buzz start that the field team plotted have its mark in the 2019 minute table? Rules: plan.md.

python3 -I plots.py read PLOTS.pdf PAGES.npz              the pages of Appendix B as numbers, about 20 s
python3 -I plots.py compare PAGES.npz S160W S148M         marks against plotted starts, recording by recording
python3 -I plots.py repair PAGES.npz S160W S148M FOLDER   FOLDER/filled and FOLDER/dropped: two copies of the 2019 table

PLOTS.pdf is FFI report 21/00688 (S300F), S160W is Supplementary_data.Rdata, S148M is Manuscript_mtab_etab.Rd.
Needs NumPy, rdata and, for the first step, PyMuPDF. PAGES.npz and the two tables stay outside the repository:
the plots may only be linked, and the table has no licence of its own.
"""
import bz2
import datetime as dt
import gzip
import hashlib
import lzma
import re
import sys
import warnings
from multiprocessing import Pool
from pathlib import Path

import numpy as np

SHA = {"plots": "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19",
       "s160w": "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
       "s148m": "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"}
TWIN = {"sw19_248a": "sw19_248b", "sw19_250b": "sw19_250a"}     # two tags on one whale (S164F, Table 3.1), drawn once
LAG = .43                               # seconds the depth line runs behind the printed hours where these are exact
DAY, MINUTE = 86400, 60


def pinned(path, name):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        sys.exit(f"{path} is not the pinned release of {name}")
    return raw


# ---------------------------------------------------------------- the pages

def near(v, lines):
    """The grid line that belongs to a printed label."""
    best = min(lines, key=lambda q: abs(q - v), default=v)
    return best if abs(best - v) < 4 else v


def page(job, *, black_only=False):
    """Buzz circles and depth line of one page, seconds after midnight and metres. None without depth panel or clock."""
    import pymupdf
    path, n = job
    p = pymupdf.open(path)[n - 1]
    words = [((a + c) / 2, (b + d) / 2, t) for a, b, c, d, t, *_ in p.get_text("words")]
    clock = sorted(w for w in words if re.fullmatch(r"\d\d:\d\d", w[2]))
    if len(clock) < 2 or not any("Depth" in t for *_, t in words):
        return None
    sec = [int(t[:2]) * 3600 + int(t[3:]) * 60 for *_, t in clock]
    for i in range(1, len(sec)):
        while sec[i] < sec[i - 1]:
            sec[i] += DAY
    drawn = p.get_drawings()
    white = sorted((g["rect"] for g in drawn if g["type"] == "f" and g["fill"] == (1.0, 1.0, 1.0)
                    and g["rect"].width > p.rect.width / 2 and g["rect"].height > 40), key=lambda r: round(r.y0, 1))
    number = [(x, y, float(t)) for x, y, t in words if re.fullmatch(r"-?\d+(\.\d+)?", t)]
    panel = None
    for r in white:                     # the depth panel: 0 at the top, hundreds of metres below
        scale = sorted((y, v) for x, y, v in number if r.x0 - 40 < x < r.x0 and r.y0 - 4 <= y <= r.y1 + 4)
        deep = [v for _, v in scale]
        if len(scale) >= 2 and max(deep) >= 100 and min(deep) >= 0 and deep[0] < deep[-1]:
            panel, ticks = r, scale
    if panel is None:
        return None
    x0, y0, x1, y1 = panel
    mine = [g for g in drawn if x0 - 1 <= g["rect"].x0 and g["rect"].x1 <= x1 + 1 and y0 - 6 <= g["rect"].y0
            and g["rect"].y1 <= y1 + 6]
    pale = [g["rect"] for g in mine if g["type"] == "s" and g["color"] and min(g["color"]) > .8]
    down = [r.x0 for r in pale if r.width < .1 and r.height > (y1 - y0) * .9]
    across = [r.y0 for r in pale if r.height < .1 and r.width > (x1 - x0) * .9]
    px = np.array([near(x, down) for x, *_ in clock])
    py = np.array([near(y, across) for y, _ in ticks])
    kx, ky = np.polyfit(px, sec, 1), np.polyfit(py, [v for _, v in ticks], 1)
    buzz, line = [], []
    for g in drawn:                     # a circle counts by its centre: some reach over the edge of the panel
        r, f = g["rect"], g["fill"]
        x, y = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if g["type"] == "f" and f and f[2] > .9 and max(f[:2]) < .1 and 4 < r.width < 14 and 4 < r.height < 14:
            if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
                buzz.append((np.polyval(kx, x), np.polyval(ky, y)))
    for g in mine:
        c = g["color"]
        if g["type"] == "s" and c and (max(c) < .05 or not black_only and c[0] > .9 and c[2] > .9 and c[1] < .1):
            line += [(np.polyval(kx, q.x), np.polyval(ky, q.y)) for i in g["items"] if i[0] == "l" for q in i[1:3]]
    info = sec[0], sec[-1], np.abs(np.polyval(kx, px) - sec).max(), np.polyval(kx, x0), np.polyval(kx, x1)
    return n, np.array(sorted(buzz)).reshape(-1, 2), np.array(sorted(set(line))).reshape(-1, 2), np.array(info)


def read(pdf, out):
    import pymupdf
    pinned(pdf, "plots")
    found = {}
    with Pool(4) as pool:
        for r in pool.imap_unordered(page, [(pdf, n) for n in range(1, len(pymupdf.open(pdf)) + 1)], chunksize=6):
            if r:
                found |= {f"{r[0]}_buzz": r[1], f"{r[0]}_line": r[2], f"{r[0]}_info": r[3]}
    np.savez_compressed(out, **found)
    n = sorted(int(k[:-5]) for k in found if k.endswith("_info"))
    print(len(n), "pages with a depth panel and a clock,", sum(len(found[f"{k}_buzz"]) for k in n), "buzz circles")


# ---------------------------------------------------------------- the tables

def tables(new, old):
    """Every recording of the two minute tables: start of the minute, depth, mark, baseline."""
    import rdata
    warnings.filterwarnings("ignore")
    pinned(new, "s160w"), pinned(old, "s148m")
    out, num = {}, lambda g, c: g[c].to_numpy(dtype=float, na_value=np.nan)
    d = rdata.read_rda(new)
    m = d["mtab"]
    m["base"] = d["fitBool_baseline"]
    for k, g in m.groupby(m["ind"].astype(str)):
        out[k] = num(g, "datetime"), num(g, "depth_first"), num(g, "BUZZ_pres"), g["base"].to_numpy(bool)
    m = rdata.read_rda(old)["mtab"]
    for k, g in m.groupby(m["Tag_ID"].astype(str)):
        base = (g["Session"].astype(str) == "Baseline").to_numpy()
        out[k] = num(g, "Start_UTC"), num(g, "depth_first"), num(g, "nBUZZ"), base
    return out


def set_clock(x, depth, t, d):
    """Where the table's minutes t lie on a page: at t + shift + drift * (t - middle). Found by laying the depth line on
    the minute depths d: the best shift in each of ten stretches, a straight line through them, then ever finer steps.
    Returns shift, drift, middle and the median depth error left."""
    middle, half = t.mean(), np.ptp(t) / 2
    error = lambda s, m=slice(None): np.median(abs(np.interp(t[m] + s, x, depth) - d[m]))
    part = [i for i in np.array_split(np.arange(len(t)), 10) if len(i) >= 5 and np.ptp(d[i]) > 100]
    tries = np.arange(-90, 91.)
    best = np.array([tries[np.argmin([error(s, i) for s in tries])] for i in part])
    at = np.array([t[i].mean() - middle for i in part])
    drift = np.median([(best[j] - best[i]) / (at[j] - at[i]) for i in range(len(at)) for j in range(i)] or [0.])
    shift = np.median(best - drift * at) if len(at) else 0.
    for step in (1, .3, .1, .03):
        grid = [(shift + i * step, drift + j * step / half) for i in range(-4, 5) for j in range(-4, 5)]
        shift, drift = min(grid, key=lambda g: error(g[0] + g[1] * (t - middle)))
    return shift, drift, middle, error(shift + drift * (t - middle))


class Plots:
    """The pages, each with the recording and day whose minute depths it draws."""

    def __init__(self, npz, tab):
        z, self.tab, self.pages = np.load(npz), tab, []
        for n in sorted(int(k[:-5]) for k in z.files if k.endswith("_info")):
            line, best = z[f"{n}_line"], []
            if len(line) < 50:
                continue
            x, depth = line.T
            for k, (t, d, *_) in tab.items():
                for day in np.unique(t // DAY):
                    s = t - day * DAY
                    j = np.clip(np.searchsorted(x, s), 1, len(x) - 1)
                    ok = (np.minimum(abs(x[j] - s), abs(x[j - 1] - s)) < 4) & np.isfinite(d)
                    if ok.sum() > 25 and np.ptp(d[ok]) > 100:
                        best.append((np.median(abs(np.interp(s[ok], x, depth) - d[ok])), k, day))
            if not best:
                continue
            sets = []
            for _, k, day in sorted(best)[:1 if min(best)[0] < 1 else 6]:
                t, d = tab[k][:2]
                ok = np.isfinite(d) & (t > x[0] + day * DAY) & (t < x[-1] + day * DAY)
                sets.append((set_clock(x + day * DAY, depth, t[ok], d[ok]), k, day))
            (shift, drift, middle, error), k, day = min(sets, key=lambda q: q[0][3])
            _, _, off, left, right = z[f"{n}_info"]
            how, clock = "hours", lambda q: q
            if off >= 1 or abs(shift - LAG) >= .3:  # the printed hours are rounded, or not those of the table
                how, clock = "depth", lambda q: q - (shift - LAG) - drift * (q - middle)
            if error < 1:
                self.pages.append(dict(n=n, tag=k, how=how, error=error, buzz=clock(z[f"{n}_buzz"][:, 0] + day * DAY),
                                       left=clock(left + day * DAY), right=clock(right + day * DAY)))

    def of(self, tag):
        """The pages of a whale, the finest first."""
        mine = (p for p in self.pages if p["tag"] == TWIN.get(tag, tag))
        return sorted(mine, key=lambda p: p["right"] - p["left"])

    def minutes(self, tag):
        """Plotted starts in each minute of the table, and whether a page covers the whole minute."""
        t = self.tab[tag][0]
        n, covered = np.zeros(len(t), int), np.zeros(len(t), bool)
        for p in self.of(tag):
            new = ~covered & (t >= p["left"]) & (t + MINUTE <= p["right"])
            b = np.sort(p["buzz"])
            n[new] = (np.searchsorted(b, t + MINUTE) - np.searchsorted(b, t))[new]
            covered |= new
        return n, covered

    def lost(self, tag):
        """Minutes with a plotted start that the table calls empty."""
        n, covered = self.minutes(tag)
        return covered & (n > 0) & (self.tab[tag][2] == 0)

    def starts(self, tag):
        """All plotted starts of a whale and the stretches its pages cover. Of two pages the finer one counts."""
        got, seen = [], []
        for p in self.of(tag):
            b = p["buzz"][(p["buzz"] >= p["left"]) & (p["buzz"] <= p["right"])]
            for a, z in seen:
                b = b[(b < a) | (b > z)]
            got.append(b)
            seen.append((p["left"], p["right"]))
        return np.sort(np.concatenate(got)) if got else np.array([]), seen


def dives(depth):
    """First and last minute of each dive: from the first depth of 15 m or more to the next one above it."""
    down = np.r_[False, ~(depth < 15), False].astype(int)
    e = np.diff(down)
    return zip(np.flatnonzero(e == 1), np.flatnonzero(e == -1))


def compare(npz, new, old):
    plots = Plots(npz, tables(new, old))
    say = lambda x: f"{dt.datetime.fromtimestamp(x, dt.UTC):%d %b %H:%M}"
    own = [p for p in plots.pages if p["how"] == "hours"]
    apart = [p["error"] for p in plots.pages]
    print(len(plots.pages), "pages on the table, depth line and minute depths",
          f"{min(apart):.2f} to {max(apart):.2f} m apart (medians);",
          len(own), "keep their printed hours, the others are set by the depth line")
    print("recording    minutes with a value, on a page | with a mark and a plotted start | mark only | plotted only")
    total, alone = {}, []
    for k in sorted(plots.tab):
        t, z, y, base = plots.tab[k]
        n, covered = plots.minutes(k)
        q = covered & np.isfinite(y)
        if not q.any():
            continue
        row = [int(v.sum()) for v in (np.isfinite(y), q, q & (y > 0) & (n > 0), q & (y > 0) & (n == 0),
                                      q & (y == 0) & (n > 0))]
        print(f"{k:12s}", *(f"{v:6d}" for v in row))
        if row[-1] == 0:
            total.setdefault("20" + k[2:4], []).append(row)
        for i in np.flatnonzero(q & (y > 0) & (n == 0)):
            gap = min(max(t[i] - b, b - t[i] - MINUTE) for p in plots.of(k) for b in p["buzz"])
            alone.append(f"{k} {say(t[i])}, nearest start {gap:.2f} s outside the minute")
    for name, rows in total.items():
        print(f"{name}, {len(rows)} recordings that lost nothing:", *np.sum(rows, 0))
    print("marks only:", "; ".join(alone) or "none")
    for k in ("sw19_244a", "sw19_255b"):
        t, z, y, base = plots.tab[k]
        q, n = plots.lost(k), plots.minutes(k)[0]
        print(f"\n{k}: {q.sum()} minutes lost their mark, {(q & base).sum()} of them baseline, "
              f"with {n[q].sum()} plotted starts "
              f"at depths of {z[q].min():.0f} to {z[q].max():.0f} m. The table marks {int((y > 0).sum())} minutes")
        for a, b in dives(z):
            if q[a:b].any():
                i = np.flatnonzero(q[a:b]) + a
                print(f"  dive from {say(t[a])}: {len(i):3d} lost from {say(t[i[0]])} to {say(t[i[-1]])}, "
                      f"{int((y[a:b] > 0).sum())} marks left")


# ---------------------------------------------------------------- the repair

def patch(data, old, new):
    """Write new over the vector old inside an opened R file, in place."""
    for kind in (">f8", ">i4"):
        ok = np.isfinite(old)
        o = np.where(ok, old, 0).astype(kind)
        head = len(o) if ok.all() else np.flatnonzero(~ok)[0]
        probe, at, hits = np.array([len(old)], ">i4").tobytes() + o[:min(head, 200)].tobytes(), -1, []
        while (at := data.find(probe, at + 1)) >= 0:
            v = np.frombuffer(data, kind, len(o), at + 4)
            if (v[ok] == o[ok]).all():
                hits.append(at + 4)
        if len(hits) == 1:
            v = np.frombuffer(data, kind, len(o), hits[0]).copy()
            c = np.flatnonzero(np.nan_to_num(old, nan=-9) != np.nan_to_num(new, nan=-9))
            v[c] = new[c]
            return data[:hits[0]] + v.tobytes() + data[hits[0] + v.nbytes:], len(c)
    sys.exit("the vector stands nowhere or twice in the file")


def save(new, folder, copies):
    """Write FOLDER/NAME for each copy of the 2019 table. A copy is a pair: for each recording the rows that get a mark,
    and the rows that leave the baseline."""
    import rdata
    raw = pinned(new, "s160w")
    form = "gzip" if raw[:2] == b"\x1f\x8b" else "bz2" if raw[:3] == b"BZh" else "xz"
    opened = dict(gzip=gzip.decompress, bz2=bz2.decompress, xz=lzma.decompress)[form](raw)
    pack = dict(gzip=lambda b: gzip.compress(b, 6, mtime=0), bz2=bz2.compress, xz=lzma.compress)[form]
    d = rdata.read_rda(new)
    m, base = d["mtab"], np.asarray(d["fitBool_baseline"]).astype(float)
    y, ind = m["BUZZ_pres"].to_numpy(dtype=float, na_value=np.nan), m["ind"].astype(str).to_numpy()
    for name, (marks, leave) in copies.items():
        data, n = opened, 0
        for before, value, rows in ((y, 1, marks), (base, 0, leave)):
            after = before.copy()
            for k, q in rows.items():
                after[np.flatnonzero(ind == k)[q]] = value
            if rows:
                data, more = patch(data, before, after)
                n += more
        to = Path(folder) / name
        to.mkdir(parents=True, exist_ok=True)
        (to / "Supplementary_data.Rdata").write_bytes(pack(data))
        again = rdata.read_rda(to / "Supplementary_data.Rdata")
        other = [str(c) for c in m if not m[c].astype(str).equals(again["mtab"][c].astype(str))]
        print(f"{name}: {n} values changed; columns that differ now: {other or 'none'}; baseline minutes "
              f"{int(base.sum())} -> {int(np.asarray(again['fitBool_baseline']).sum())}")


def hit_dives(plots, k):
    """The minutes of all dives that lost five marks or more."""
    q, out = plots.lost(k), np.zeros(len(plots.tab[k][0]), bool)
    for a, b in dives(plots.tab[k][1]):
        out[a:b] |= q[a:b].sum() >= 5
    return out


def repair(npz, new, old, folder):
    plots, two = Plots(npz, tables(new, old)), ("sw19_244a", "sw19_255b")
    save(new, folder, dict(filled=({k: plots.lost(k) for k in two}, {}),
                           dropped=({}, {k: hit_dives(plots, k) for k in two})))


if __name__ == "__main__":
    todo = dict(read=(read, 2), compare=(compare, 3), repair=(repair, 4))
    if "--help" in sys.argv:
        print(__doc__)
        sys.exit()
    if len(sys.argv) < 2 or sys.argv[1] not in todo or len(sys.argv) - 2 != todo[sys.argv[1]][1]:
        sys.exit(__doc__)
    todo[sys.argv[1]][0](*sys.argv[2:])
