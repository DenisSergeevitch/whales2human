"""T-174. Hold out entire Norwegian pairs and transfer to the plotted SWSS trio."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader
import rdata
from scipy.optimize import minimize
from scipy.special import expit

NOR = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
GULF = "d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3"
FIG = "9502e0911167d043dd2e4a719bbc9123f0108d2c0b50a43028877f582d7ba528"
PAIRS = ["241a 241b", "244a 245a", "255b 255c", "259a 259b"]
MIN = 60000


@dataclass
class Tag:
    tag: str
    time: np.ndarray  # ms from epoch or local midnight on the plot
    source: np.ndarray
    depth: np.ndarray
    buzz: np.ndarray
    exposure: np.ndarray
    ok: np.ndarray


def check(data, sha):
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Expected {sha}")


def norway(path):
    check(path.read_bytes(), NOR)
    raw = rdata.read_rda(path)
    m = raw["mtab"]
    m["row"] = np.arange(1, len(m)+1)
    m["exp"] = raw["fitBool_exposures"] & ~raw["fitBool_baseline"]
    m["ok"] = raw["fitBool_baseline"] | raw["fitBool_exposures"]
    out = {}
    for pair in PAIRS:
        group = []
        for name in pair.split():
            f = m[m.ind == "sw19_"+name].sort_values("datetime")
            t = np.rint(f.datetime.to_numpy()*1000).astype(np.int64)
            assert len(t) and np.all(np.diff(t) == MIN)
            d, y = f[["depth_first", "BUZZ_pres"]].to_numpy(dtype=float, na_value=np.nan).T
            group.append(Tag(name, t, f.row.to_numpy(), d, y, f.exp.to_numpy(bool),
                             f.ok.to_numpy(bool)))
        out[pair[:3]] = group
    return out


def triangles(gray, threshold):
    # Black outline from the isolated symbol centered at x=254, y=170.
    # Exact positions in a 15 x 12 box. Luminance rejects chromatic JPEG fringes.
    ink = gray < 45
    score = np.zeros(ink.shape, dtype=np.uint8)
    for dy, radius in enumerate([0, 1, 1, 2, 3, 3, 4, 4, 5, 6, 6, 7], -6):
        columns = range(-7, 8) if dy == 5 else {-radius, radius}
        for dx in columns:
            score += np.roll(ink, (-dy, -dx), (0, 1))
    score += np.roll(ink, (-3, 5), (0, 1))
    return score >= threshold  # 31 / 37 outline pixels. No search near the image edges.


def gulf(path, manual=None, offset=0, verbose=False, threshold=31):
    check(path.read_bytes(), GULF)
    page = PdfReader(path).pages[127]
    data = page["/Resources"]["/XObject"]["/Im12"].get_data()
    check(data, FIG)
    im = Image.open(BytesIO(data))
    dots = triangles(np.asarray(im.convert("L")), threshold)
    rgb = np.asarray(im, dtype=int)
    r, g, b = rgb.transpose(2, 0, 1)
    # Colored trajectory, suppress green exposure lines and grey grid.
    trace = (np.ptp(rgb, axis=2) > 55) & ~((g > r+55) & (g > b+55))
    hand = manual.read_text().splitlines() if manual else None
    tags = []
    for k, (name, zero, first, last) in enumerate([
            ("top", 68, 156, 1085), ("middle", 334, 174, 1085),
            ("bottom", 600, 278, 1082)]):
        # 11:00 and 15:00 ticks, inclusive full minutes only.
        scale = (966-249)/240
        t = np.arange(600, 960)
        x = np.rint(249+(t-660)*scale).astype(int)
        use = (x >= first) & (x <= last)
        t, x = t[use], x[use]
        depth = []
        for col in x:
            y = np.flatnonzero(trace[zero-2:zero+185, col])-2
            depth.append(4*np.median(y) if len(y) else np.nan)
        _, centers = np.nonzero(dots[zero+20:zero+185, first:last+1])
        centers = np.unique(centers+first)
        if hand:
            read = np.fromstring(hand[k], dtype=int, sep=" ")
            diff = abs(centers[:, None]-read)
            print(name, "hand nearby / total", (diff.min(0) <= 3).sum(), len(read),
                  "machine nearby / total", (diff.min(1) <= 3).sum(), len(centers))
            centers = read
        marks = 660+(centers-249)/scale+offset
        y = np.isin(t, np.floor(marks)).astype(float)
        if verbose:
            print(name, "plot span, columns with symbols, marked min, gaps",
                  t[0], t[-1], len(centers), int(y.sum()), np.isnan(depth).sum())
        tags.append(Tag(name, t*MIN, t, np.array(depth), y, (t >= 736) & (t < 860),
                        np.ones(len(t), dtype=bool)))
    return tags


@dataclass
class Case:
    a: str
    b: str
    id: int
    x: list
    mark: bool
    y: int
    clean: bool


def movement(d):
    return [d[-1]/500] + [(d[-1]-d[-1-k])/100 for k in (1, 2, 5)] + [
        abs(d[-1]-d[-2])/100]


def cases(tags, verbose=False):
    out = []
    for b in tags:
        counts = Counter()
        for i, t in enumerate(b.time):
            if i < 5 or i+4 >= len(b.time):
                counts["edge"] += 1
                continue
            window = slice(i-5, i+5)
            if not (b.ok[window].all() and np.isfinite(b.depth[window]).all()
                    and np.isin(b.buzz[i-5:i], [0, 1]).all()):
                counts["coverage"] += 1
                continue
            db = b.depth[i-5:i+1]
            if db[-1] < 300 or min(db) < 200:
                counts["depth"] += 1
                continue
            if db[-2]-db[-1] > 40 or db[-3]-db[-1] > 60:
                counts["rising"] += 1
                continue
            n = 0
            for a in tags:
                if a is b:
                    continue
                j = np.searchsorted(a.time, t, side="right")-1
                if j < 5 or t-a.time[j] >= MIN:
                    continue
                past = slice(j-5, j+1)
                da, cue = a.depth[past], a.buzz[j-5:j-2]
                if not (a.ok[past].all() and np.isfinite(da).all()
                        and min(da) >= 200 and np.isin(cue, [0, 1]).all()):
                    continue
                x = [1, *movement(db), *movement(da), abs(db[-1]-da[-1])/200,
                     b.buzz[i-5:i-2].any(), b.buzz[i-2:i].any(), b.exposure[i]]
                clean = not (b.exposure[window].any() or a.exposure[past].any())
                out.append(Case(a.tag, b.tag, int(b.source[i]), x, cue.any(),
                                int(db[-1]-b.depth[i+4] >= 150), clean))
                n += 1
            counts[f"{n}_donors"] += 1
        if verbose:
            print(b.tag, "of", len(b.time), dict(counts))
    return out


def fit(rows):
    x = np.array([c.x for c in rows])
    y = np.array([c.y for c in rows])

    def cost(w):
        s = x@w
        return (np.sum(np.logaddexp(0, s)-s*y) + w[1:]@w[1:]/2,
                x.T@(expit(s)-y)+np.r_[0, w[1:]])

    result = minimize(cost, np.zeros(x.shape[1]), method="L-BFGS-B", jac=True,
                      options={"ftol": 1e-14, "gtol": 1e-8, "maxiter": 1000})
    assert np.max(abs(result.jac)) < .0001, result.message
    return result.x


def score(rows, w, rng=None, details=False, verbose=False):
    # Score one row per recipient time even if two donors qualify.
    recipients = defaultdict(list)
    directions = defaultdict(list)
    for i, c in enumerate(rows):
        recipients[c.b, c.id].append(i)
        directions[c.a, c.b].append(i)
    a = np.array([c.mark for c in rows], dtype=float)
    s = np.array([c.x for c in rows])@w
    base = expit(s)
    effect = expit(s-.4)-base
    b = np.array([key[0] for key in recipients])
    y = np.array([rows[lst[0]].y for lst in recipients.values()])
    index = np.empty(len(rows), dtype=int)
    for j, (key, lst) in enumerate(recipients.items()):
        index[lst] = j
    n = np.bincount(index)

    def pool(v):
        return np.bincount(index, weights=v)/n

    p = pool(base)
    q = p+pool(effect*a)
    marked = pool(a) > 0
    values = []
    weight = np.zeros(len(y))
    for name in sorted(set(b)):
        use = b == name
        weight[use] = 1/use.sum()
        u = np.mean((y[use]-p[use])**2)
        v = np.mean((y[use]-q[use])**2)
        if verbose:
            print(name, "n pos marked marked_pos errors0 errors1 Brier0 Brier1 gain",
                  use.sum(), y[use].sum(), marked[use].sum(), y[use & marked].sum(),
                  ((p[use] >= .5) != y[use]).sum(), ((q[use] >= .5) != y[use]).sum(),
                  *np.round([u, v, u-v], 8))
        values.append([u, v])
    if details:
        for j, ((name, loc), lst) in enumerate(recipients.items()):
            donors = ",".join(rows[i].a+"="+str(int(a[i])) for i in lst)
            print("case", name, loc, donors, y[j], f"{p[j]:.9f}", f"{q[j]:.9f}")
    loss = np.mean(values, axis=0)
    if rng is None:
        return loss
    shifts = []
    weight /= weight.sum()
    mean_mark = np.empty_like(a)
    for lst in directions.values():
        mean_mark[lst] = a[lst].mean()
    print("always / average prediction across offsets",
          *np.round([weight@((y-p-pool(effect*flag))**2)
                     for flag in (1, mean_mark)], 9))
    rotated = np.empty_like(a)
    for _ in range(999):
        for lst in directions.values():
            k = rng.integers(1, len(lst)) if len(lst) > 1 else 0
            rotated[lst] = np.roll(a[lst], k)
        shifts.append(weight@((y-p)**2-(y-p-pool(effect*rotated))**2))
    return loss, shifts


def show(label, loss):
    print(label, "baseline updated gain", *np.round([*loss, loss[0]-loss[1]], 9))


def compare(groups, details):
    rng = np.random.default_rng(254)
    losses, nulls = [], []
    for key, (rows, w) in groups.items():
        loss, shifts = score(rows, w, rng, details, True)
        show(key, loss)
        losses.append(loss)
        nulls.append(shifts)
    pooled = np.mean(losses, axis=0)
    show("overall", pooled)
    tail = (1+np.sum(np.mean(nulls, axis=0) >= pooled[0]-pooled[1]-1e-14))/1000
    print("shift tail", tail)
    if len(losses) > 1:
        for i, key in enumerate(groups):
            show("omit "+key, np.delete(losses, i, axis=0).mean(axis=0))
    else:
        for tag in sorted({c.b for c in rows}):
            show("without recipient "+tag, score([c for c in rows if c.b != tag], w))
            show("without whale "+tag, score([c for c in rows if tag not in (c.b, c.a)], w))
    for label, keep in [("unexposed windows", lambda c: c.clean),
                        ("small prior rise", lambda c: c.x[2] >= -.10)]:
        subset = [score([c for c in rows if keep(c)], w) for rows, w in groups.values()]
        show(label, np.mean(subset, axis=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("norway", type=Path)
    parser.add_argument("--gulf", type=Path)
    parser.add_argument("--manual", type=Path, help="three lines of space-separated x pixels")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    train = {k: cases(v, True) for k, v in norway(args.norway).items()}
    test = {k: (v, fit([r for j, g in train.items() if j != k for r in g]))
            for k, v in train.items()}
    compare(test, args.details)
    if args.gulf:
        w = fit([c for g in train.values() for c in g])
        print("transfer coefficients", *np.round(w, 8))
        rows = cases(gulf(args.gulf, verbose=True), True)
        compare({"SWSS": (rows, w)}, args.details)
        for minutes in (-1, 1):
            show(f"shift marks {minutes}", score(cases(gulf(args.gulf, offset=minutes)), w))
        show("strict marks", score(cases(gulf(args.gulf, threshold=36)), w))
        if args.manual:
            show("visual reading", score(cases(gulf(args.gulf, manual=args.manual)), w))


if __name__ == "__main__":
    main()
