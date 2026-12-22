"""T-375. Does A's feeding depth forecast less vertical progress by B?"""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np
import rdata

EARLY = ("199a 199b", "182a 182b", "186a 186b")
LATE = ("241a 241b", "244a 245a", "255b 255c", "259a 259b")
FILES = {
    False: ("Manuscript_mtab_etab.Rd",
            "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    True: ("Supplementary_data.Rdata",
           "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
}
MINUTE = 60000
# A common fractional turn u for every ordered list. A list of length n
# rotates by floor(u*n), so these intervals integrate over 0 <= u < 1.
EDGES = sorted({Fraction(k, n) for n in range(1, 21) for k in range(n + 1)})
MASS = np.array([float(b - a) for a, b in zip(EDGES, EDGES[1:])])
SHIFTS = {n: np.array([int(n * u) for u in EDGES[:-1]]) for n in range(1, 21)}


@dataclass
class Tag:
    name: str
    time: np.ndarray
    row: np.ndarray
    depth: np.ndarray
    strokes: np.ndarray
    buzz: np.ndarray
    base: np.ndarray

    def covered(self, end, length):
        i = slice(end - length, end)
        return (end >= length and self.base[end] and self.base[i].all()
                and np.isfinite(self.depth[end - length:end + 1]).all()
                and np.isfinite(self.strokes[i]).all() and np.isfinite(self.buzz[i]).all())


def read(folder, late):
    name, sha = FILES[late]
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Wrong release for {name}")
    data = rdata.read_rda(path)
    m = data["mtab"]
    base = np.asarray(data["fitBool_baseline"] if late else m.Session == "Baseline", bool)
    tags = m.ind if late else m.Tag_ID
    dates = m.datetime if late else m.Start_UTC
    cols = ["depth_first", "fluken", "BUZZ_pres"] if late else ["depth_first", "fl_rate", "nBUZZ"]
    out = {}
    for pair in LATE if late else EARLY:
        for tag in pair.split():
            year = "19" if late else ("05" if tag.startswith("199") else "17")
            ix = np.flatnonzero(tags == f"sw{year}_{tag}")
            t = np.rint(dates.iloc[ix].to_numpy() * 1000).astype(np.int64)
            if not len(ix) or not np.all(np.diff(t) == MINUTE):
                raise ValueError(f"Check minute spacing for {tag}")
            d, f, x = m.iloc[ix][cols].to_numpy(dtype=float, na_value=np.nan).T
            if late and not np.isin(x[np.isfinite(x)], [0, 1]).all():
                raise ValueError("Unexpected buzz flag")
            mark = np.where(np.isfinite(x) & (x >= 0), x > 0, np.nan)
            out[tag] = Tag(tag, t, ix + 1, d, f, mark, base[ix])
    return out


def location(edges, marks, d, v, start=False):
    """Match marks to the projected depth band within A motion class."""
    z = edges[:-1] if start else (edges[:-1] + edges[1:]) / 2
    near = (z >= min(d, d + v) - 50) & (z <= max(d, d + v) + 50)
    speed = np.diff(edges)
    counts, expected = [], Fraction()
    supported = False
    rotated = np.zeros(len(MASS), int)
    deepest = 0
    for group in (speed <= -20, abs(speed) < 20, speed >= 20):
        hits = near[group].astype(int)
        bits = marks[group].astype(int)
        n, h, k = len(bits), int(hits.sum()), int(bits.sum())
        counts.extend([n, h, k])
        if n:
            expected += Fraction(h * k, n)
            supported |= 0 < k < n and 0 < h < n
            turns = [hits @ np.roll(bits, i) for i in range(n)]
            rotated += np.array(turns)[SHIFTS[n]]
            order = np.argsort(-z[group], kind="stable")
            deepest += hits[order[:k]].sum()
    hit = int(near @ marks)
    assert hit == rotated[0] and abs(MASS @ rotated - float(expected)) < 1e-10
    scale = max(1, near.sum())
    switches = (rotated - float(expected)) / scale
    sham = (deepest - float(expected)) / scale
    return counts + [float(expected)], supported, switches, sham, int(near.sum()), hit


@dataclass
class Trial:
    pair: str
    direction: str
    end_a: int
    cut_b: int
    run: int
    lag: float
    own: list
    context: list
    y: float
    supported: bool
    turns: np.ndarray
    deepest: float
    visits: int
    hits: int
    slowing: bool
    pred: float = 0.
    solo: float = 0.


def inputs(a, i, b, j, start):
    """Only pressure through the cuts, strokes and marks strictly before."""
    d = b.depth[j]
    v = d - b.depth[j - 1]
    u = b.depth[j - 1] - b.depth[j - 2]
    sign = np.sign(v)
    own = [d, sign, abs(v), sign * u, sign * (d - b.depth[j - 5]),
           b.strokes[j - 1], b.strokes[j - 5:j].mean(),
           b.buzz[j - 1], b.buzz[j - 5:j].sum()]
    other = [a.depth[i], a.depth[i] - a.depth[i - 1], a.depth[i] - a.depth[i - 5],
             sign * (a.depth[i] - d), abs(a.depth[i] - d),
             a.strokes[i - 1], a.strokes[i - 20:i].mean(), (b.time[j] - a.time[i]) / 1000]
    counts, *cue = location(a.depth[i - 20:i + 1], a.buzz[i - 20:i], d, v, start)
    return own, own + other + counts, cue


def trials(a, b, pair, start):
    gate = Counter()
    rows = []
    direction = f"{a.name}>{b.name}"
    for j, t in enumerate(b.time):
        if not b.covered(j, 5):
            gate["B_history"] += 1
            continue
        d = b.depth[j]
        prev, v = np.diff(b.depth[j - 2:j + 1])
        if d < 100:
            gate["shallow"] += 1
            continue
        if abs(v) < 20 or np.sign(v) * prev < 20:
            gate["travel"] += 1
            continue
        i = np.searchsorted(a.time, t - MINUTE, side="right") - 1
        if i < 0 or t - a.time[i] >= 2 * MINUTE or not a.covered(i, 20):
            gate["A_history"] += 1
            continue
        own, context, cue = inputs(a, i, b, j, start)
        if j + 1 == len(b.time) or not np.isfinite(b.depth[j + 1]):
            gate["follow_up"] += 1
            continue
        y = np.sign(v) * (b.depth[j + 1] - d)
        # One run begins at the first edge of the uninterrupted movement,
        # regardless of which decisions inside the run have A coverage.
        r = j - 2
        while r > 0 and np.sign(v) * (b.depth[r] - b.depth[r - 1]) >= 20:
            r -= 1
        gate["score" if cue[0] else "abstain"] += 1
        rows.append(Trial(pair, direction, a.row[i], b.row[j], b.row[r],
                          (t - a.time[i]) / 1000, own, context, y, *cue, abs(v) < abs(prev)))
    assert sum(gate.values()) == len(b.time)
    if not start:
        print("gate", pair, direction, len(b.time), dict(gate))
    return rows


def predict(train, test, field):
    x = np.array([getattr(r, field) for r in train])
    y = np.array([r.y for r in train])
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-10] = 1
    z = (x - mu) / sd
    beta = np.linalg.solve(z.T @ z + 20 * np.eye(len(mu)), z.T @ (y - y.mean()))
    return (np.array([getattr(r, field) for r in test]) - mu) / sd @ beta + y.mean()


def forecast(tags, transfer, start=False):
    groups = {}
    for pair in EARLY + (LATE if transfer else ()):
        a, b = [tags[k] for k in pair.split()]
        key = a.name[:3]
        groups[pair] = trials(a, b, key, start) + trials(b, a, key, start)
    scored = []
    for pair in LATE if transfer else EARLY:
        train = [r for g in EARLY if g != pair for r in groups[g]]
        test = [r for r in groups[pair] if r.supported]
        if test:
            for r, own, both in zip(test, predict(train, test, "own"),
                                    predict(train, test, "context"), strict=True):
                r.solo, r.pred = own, both
            scored.extend(test)
    return scored


def first_period(tags, rows):
    """Stop at the first break after either tag entered the 2019 baseline."""
    end = {}
    for pair in LATE:
        limits = []
        for key in pair.split():
            a = tags[key]
            began = np.flatnonzero(a.base)[0]
            breaks = np.flatnonzero(~a.base[began:])
            if breaks.size:
                limits.append(a.time[began + breaks[0]])
        end[pair[:3]] = min(limits, default=np.inf)
    keep = []
    for r in rows:
        b = tags[r.direction.split(">")[1]]
        if b.time[np.searchsorted(b.row, r.cut_b)] < end[r.pair]:
            keep.append(r)
    return keep


def summary(label, rows):
    if not rows:
        print(label, "no support")
        return
    n = Counter(r.pair for r in rows)
    w = np.array([1 / (len(n) * n[r.pair]) for r in rows])
    y = np.array([r.y for r in rows])
    base = np.array([r.pred for r in rows])
    turns = np.vstack([r.turns for r in rows])
    s = turns[:, 0]
    preds = np.array([[r.own[2] for r in rows], [r.solo for r in rows], base,
                      base - 10 * s, base - 10 * np.array([r.deepest for r in rows])])
    losses = (preds - y) ** 2
    cont, solo, ctx, cue, deep = losses @ w
    gains = losses[2] - losses[3]
    rotated = w @ (base[:, None] - 10 * turns - y[:, None]) ** 2
    tail = MASS[rotated <= cue + 1e-9].sum()
    # Saving at weight a is 2*a*C - a*a*V. Optimize only as a diagnostic.
    c, var = w @ (s * (base - y)), w @ (s ** 2)
    best = max(c, 0) / var if var else 0
    runs = len({(r.direction, r.run) for r in rows})
    print(label, "n runs +/-/0 win/tie/loss", len(y), runs,
          (s > 0).sum(), (s < 0).sum(), (s == 0).sum(),
          (gains > 1e-9).sum(), (abs(gains) <= 1e-9).sum(), (gains < -1e-9).sum(),
          f"continue {cont:.6f} B {solo:.6f} context {ctx:.6f} cue {cue:.6f}",
          f"gain {ctx-cue:.6f} deep {deep:.6f} shifted {MASS @ rotated:.6f} tail {tail:.6f}",
          f"C {c:.8f} V {var:.8f} best {best:.6f} cap {best*c:.6f}")
    enough = (len(rows) >= 30 and runs >= 10 and sum(m >= 5 for m in n.values()) >= 2
              and min((s > 0).sum(), (s < 0).sum()) >= 5)
    return enough, ctx, cue, best * c, tail, min(cont, solo)


def run(folder, transfer, details):
    tags = read(folder, False)
    if transfer:
        tags.update(read(folder, True))
    rows = forecast(tags, transfer)
    if not rows:
        print("No supported forecasts")
        return
    first = {}
    if details:
        print("fields pair A>B A_cut B_cut B_run lag_s near marked expected s",
              "previous last observed B context cue error_context error_cue")
    for r in rows:
        first.setdefault((r.direction, r.run), r)
        if details:
            p = r.pred - 10 * r.turns[0]
            print("case", r.pair, r.direction, r.end_a, r.cut_b, r.run, r.lag,
                  r.visits, r.hits, *(f"{v:.10f}" for v in
                  (r.context[-1], r.turns[0], r.own[3], r.own[2], r.y,
                   r.solo, r.pred, p, r.pred - r.y, p - r.y)))
    for k in sorted({r.direction for r in rows}):
        summary(k, [r for r in rows if r.direction == k])
    wins = 0
    omissions = []
    for key in sorted({r.pair for r in rows}):
        result = summary(key, [r for r in rows if r.pair == key])
        wins += int(result[2] < result[1])
        rest = summary("without-" + key, [r for r in rows if r.pair != key])
        if rest:
            omissions.append(rest[1] - rest[2])
    enough, ctx, cue, cap, tail, rival = summary("all", rows)
    active = summary("not-slowing", [r for r in rows if not r.slowing])
    summary("first", list(first.values()))
    summary("start-depth", forecast(tags, transfer, start=True))
    if transfer:
        summary("first-period", first_period(tags, rows))
        if not enough:
            print("Insufficient support")
        elif cue >= ctx or cap < .01 * ctx:
            print("Retire the rule")
        elif (cue <= .99 * ctx and wins >= 3 and cue < rival and min(omissions) > 0
              and active and active[2] < active[1] and tail < .05):
            print("Candidate on reused dates")
        else:
            print("Inconclusive")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--transfer", action="store_true", help="Fit on all early pairs and test 2019")
    parser.add_argument("--details", action="store_true", help="Show every supported forecast")
    args = parser.parse_args()
    run(args.folder, args.transfer, args.details)
