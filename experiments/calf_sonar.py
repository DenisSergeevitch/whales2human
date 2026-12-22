"""T-291. Minute-ahead depth after loud adult echolocation on a calf tag."""

import argparse
import csv
import hashlib
import math
from bisect import bisect_right
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median

import pymupdf

HASH = "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf"
# S-T18, Fig. 1. Depth stroke through last sound stroke (zero-based),
# x ticks 0 and 6 hours, y ticks surface and bottom labelled depth in points.
# The same horizontal scale extends across all three panels.
X0, X6 = 217.894, 523.694
PANELS = {
    "R": (154, 247, 131.482, 185.276, 400, 16),
    "A": (332, 419, 200.497, 248.912, 800, 19),
    "J": (13, 31, 61.794, 115.588, 400, 2),
}


@dataclass
class Record:
    time: list[float]
    depth: list[float]
    adult: list[float]
    calf: list[tuple[float, float]]
    codas: list[tuple[float, float]]

    def interpolate(self, t, limit=math.inf):
        i = bisect_right(self.time, t) - 1
        if i < 0 or t > self.time[-1]:
            return None
        if self.time[i] == t:
            return self.depth[i]
        width = self.time[i + 1] - self.time[i]
        if width > limit:
            return None
        w = (t - self.time[i]) / width
        return self.depth[i] + w * (self.depth[i + 1] - self.depth[i])

    def history(self, t):
        i = bisect_right(self.time, t) - 1
        if i < 0 or t - self.time[i] > 30:
            return None
        earlier = self.interpolate(self.time[i] - 60)
        if earlier is not None:
            return self.depth[i], t - self.time[i], (self.depth[i] - earlier) / 60


def read(pdf, name):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != HASH:
        raise ValueError("Expected the author-hosted S-T18 PDF")
    with pymupdf.open(pdf) as doc:
        paths = doc[3].get_drawings()
    first, last, surface, bottom, metres, count = PANELS[name]

    def seconds(x):
        return (round(x, 3) - X0) * 21600 / (X6 - X0)

    black = paths[first]
    if black["color"] != (0, 0, 0) or len(black["items"]) < 1000:
        raise ValueError("Missing depth profile")
    points = [black["items"][0][1]] + [v[-1] for v in black["items"]]
    series = {seconds(p.x): (round(p.y, 3) - surface) * metres / (bottom - surface)
              for p in points}
    if list(series) != sorted(series):
        raise ValueError("Unexpected vertex order")
    adult, calf, codas = [], [], []
    for path in paths[first + 1:last + 1]:
        rgb = tuple(round(c, 2) for c in path["color"] or ())
        marks = {(0.30, 0.75, 0.93): adult, (1, 0, 0): calf,
                 (0.75, 0, 0.75): codas}.get(rgb)
        if marks is not None:
            marks.append((seconds(path["rect"].x0), seconds(path["rect"].x1)))
    if len(adult) != count or (len(calf), len(codas)) != {
            "A": (49, 17), "J": (2, 14), "R": (1, 76)}[name]:
        raise ValueError("Check mark extraction and PyMuPDF version")
    return Record(list(series), list(series.values()), sorted(a for a, b in adult),
                  sorted(calf), sorted(codas))


@dataclass
class Trial:
    onset: float
    status: str = "ok"
    depth: float | None = None
    age: float | None = None  # seconds from the last depth vertex to the decision
    speed: float | None = None
    prior: float | None = None
    repeat: float | None = None
    history: float | None = None
    cue: float | None = None
    target: float | None = None
    overlap: bool = False
    decoy: float | None = None
    decoy_gain: float | None = None

    def gain(self, step=10):
        residual = self.target - self.history
        return abs(residual) - abs(residual - step)


def forecast(rec, starts):
    unlock = -math.inf
    for onset in sorted(starts):
        t = onset + 15
        row = Trial(onset)
        state = rec.history(t)
        if t < unlock:
            row.status = "locked"
        elif state is None:
            row.status = "no-history"
        else:
            unlock = t + 60
            row.depth, row.age, row.speed = state
            pre = rec.history(onset)
            row.prior = pre[2] if pre else None
            row.overlap = any(a <= onset <= b for a, b in rec.calf)
            row.repeat = max(0, row.depth)
            row.history = max(0, row.depth + (60 + row.age) * row.speed)
            row.cue = row.history + 10
            row.target = rec.interpolate(t + 60, 60)
            if row.target is None:
                row.status = "no-follow-up"
        yield row


def scored(rows):
    return [r for r in rows if r.status == "ok"]


def saving(rows):
    return mean(r.gain() for r in rows) if rows else math.nan


def match(rec, rows):
    def recent(r, marks):
        return any(r.onset + 15 - 120 < a <= r.onset + 15 for a, b in marks)

    def distance(a, b):
        return (abs(a.depth - b.depth) / 50 + abs(a.speed - b.speed) / .2
                + abs(a.onset - b.onset) / 1800
                + sum(recent(a, m) != recent(b, m) for m in (rec.calf, rec.codas)))

    grid = range(0, int(rec.time[-1]), 60)
    controls = [r for r in scored(forecast(rec, grid))
                if all(abs(r.onset - a) > 60 for a in rec.adult)]
    for r in rows:
        options = [c for c in controls if abs(c.onset - r.onset) >= 120]
        if options:
            c = min(options, key=lambda b: (distance(r, b), b.onset))
            r.decoy, r.decoy_gain = c.onset, c.gain()


def summary(rows):
    if not rows:
        return "0 scored"
    errors = [mean(abs(getattr(r, key) - r.target) for r in rows)
              for key in ("repeat", "history", "cue")]
    gains = [r.gain() for r in rows]
    wins = [sum(g > 0 for g in gains), sum(g < 0 for g in gains), gains.count(0)]
    return (f"n={len(rows)} hold/history/cue=" + "/".join(f"{v:.4f}" for v in errors)
            + f" gain={saving(rows):+.4f} W/L/T={wins}")


def challenges(rec, rows):
    """Post hoc. Vary the reference motion and thin clustered starts."""
    print("already descending", summary([r for r in rows if r.prior is not None and r.prior > .2]))
    held = [r.target - r.repeat for r in rows]
    print(f"hold plus 10 m={mean(abs(x - 10) for x in held):.4f}"
          f" improved={sum(x > 5 for x in held)}")
    first = {s for i, s in enumerate(rec.adult) if i == 0 or s - rec.adult[i-1] >= 600}
    print(len(first), "clusters, first only", summary([r for r in rows if r.onset in first]))
    print("latest depth range", min(r.depth for r in rows), max(r.depth for r in rows))


def dives(pdf, original):
    """Post hoc. Fig. 3a–h. Each panel has a different horizontal scale."""
    with pymupdf.open(pdf) as doc:
        paths = doc[5].get_drawings()
    # Depth path, last mark, 0–30 min ticks, IPI frame, final time tick (x, s),
    # left connector. The preceding path is its corresponding right connector.
    specs = [
        (13, 15, 121.879, 203.905, 121, 184.999, 100, 29526),
        (28, 48, 220.880, 298.354, 430, 289.842, 1000, 29524),
        (61, 99, 319.884, 379.100, 2702, 405.253, 2000, 29522),
        (112, 120, 418.886, 493.807, 6961, 503.257, 600, 29520),
    ]
    main = list(forecast(original, original.adult))
    reread, same, supported = [], [], []
    start = 0
    for i, (k, end, x0, x30, frame, xlast, sec, left) in enumerate(specs, 1):
        def seconds(x):
            return (round(x, 3) - x0) * 1800 / (x30 - x0)

        lines = paths[k]["items"]
        points = [lines[0][1]] + [v[-1] for v in lines]
        trace = {seconds(p.x): (round(p.y, 3) - 382.999) * 600 / 46.915 for p in points}
        blue = sorted((seconds(x["rect"].x0), seconds(x["rect"].x1))
                      for x in paths[k+1:end+1] if x["color"][2] > .9)
        if len(blue) != (2, 5, 4, 8)[i-1]:
            raise ValueError("Unexpected number of strokes on a dive")
        print("  shortest gap between strokes", min(b[0] - a[1] for a, b in zip(blue, blue[1:])))
        rec = Record(list(trace), list(trace.values()), [a for a, b in blue], [], [])
        trials = list(forecast(rec, rec.adult))
        other = main[start:start + len(blue)]
        start += len(blue)
        drift = [r.onset - o.onset for r, o in zip(trials, other, strict=True)]
        print(f"dive {i} offset range {max(drift) - min(drift):.3f}s", summary(scored(trials)))

        # Circle centers in the IPI panel. The 2 ms tick is at y=499.31.
        origin = paths[frame]["rect"].x0
        factor = sec / (xlast - origin)
        clocks = []
        for link in (left, left - 1):
            _, top, base = paths[link]["items"][0]
            clocks.append(seconds(top.x) - (base.x - origin) * factor)
        print(f"  connector difference {abs(clocks[0] - clocks[1]):.2f}s")
        dots = []
        for x in paths[frame+1:]:
            if x["fill"] == (1, 1, 1):
                break
            if x["fill"] == (0, 0, 0) and x["items"][0][0] == "c":
                rect = x["rect"]
                dots.append(((rect.x0 + rect.x1) / 2, (rect.y0 + rect.y1) / 2))
        for r, o in zip(trials, other, strict=True):
            votes = []
            for clock in clocks:
                above = [y < 499.31 for x, y in dots
                         if r.onset <= clock + (x - origin) * factor <= r.onset + 15]
                votes.append((sum(above), len(above)))
            ok = all(a >= 3 and 2 * a > b for a, b in votes)
            print(f"  {o.onset:.2f} -> {r.onset:.2f}s IPI {votes} supported={ok} {r.status}")
            if r.status == o.status == "ok":
                same.append(o)
                reread.append(r)
                if ok:
                    supported.append(r)
    if start != len(main):
        raise ValueError("Different number of starts in Fig. 3")
    print("common Fig. 1", summary(same))
    print("common Fig. 3", summary(reread))
    print("common, IPI supported Fig. 3", summary(supported))


def evaluate(rec, name, writer):
    print(name, "vertices/blue/red/magenta", len(rec.time), len(rec.adult),
          len(rec.calf), len(rec.codas))
    trials = list(forecast(rec, rec.adult))
    rows = scored(trials)
    match(rec, rows)
    for r in trials:
        if writer:
            writer.writerow([name, *vars(r).values()])
        if r.status != "ok":
            print(f"  {r.onset:9.2f}s {r.status}")
        else:
            print(f"  {r.onset:9.2f}s history {r.history:7.2f} cue {r.cue:7.2f}"
                  f" actual {r.target:7.2f} gain {r.gain():+7.2f}")
    print("primary", summary(rows))
    if not rows:
        return rows
    print("prior >0.2, unknown", sum(r.prior is not None and r.prior > .2 for r in rows),
          sum(r.prior is None for r in rows))
    print("without descent", summary([r for r in rows if r.prior is not None and r.prior <= .2]))
    print("without calf overlap", summary([r for r in rows if not r.overlap]))
    # Absolute error is minimized at a median of the residuals.
    best = max(0, median(r.target - r.history for r in rows))
    print(f"hindsight step={best:.4f} best gain={mean(r.gain(best) for r in rows):.4f}")
    pairs = [r for r in rows if r.decoy is not None]
    if pairs:
        print(f"pairs={len(pairs)} distinct decoys={len(set(r.decoy for r in pairs))}"
              f" gain={saving(pairs):+.4f} decoy={mean(r.decoy_gain for r in pairs):+.4f}")
    for b in sorted(set(int(r.onset // 600) for r in rows)):
        print(f"omit block {b}", summary([r for r in rows if r.onset // 600 != b]))
    for dt in (-60, -15, 15):
        shifted = [s + dt for s in rec.adult if 0 <= s + dt <= rec.time[-1]]
        print("shift", dt, summary(scored(forecast(rec, shifted))))
    null = []
    for dt in range(60, math.ceil(rec.time[-1]), 60):
        rotated = [(s + dt) % rec.time[-1] for s in rec.adult]
        cases = scored(forecast(rec, rotated))
        if len(cases) >= .8 * len(rows):
            null.append(saving(cases))
    ge = sum(g >= saving(rows) - 1e-9 for g in null)
    print(f"rotations >= observed {ge}/{len(null)} tail={(ge+1)/(len(null)+1):.4f}")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--later", action="store_true", help="include the two 2016 profiles")
    ap.add_argument("--csv", type=Path, help="new local audit file outside checkout")
    ap.add_argument("--audit", action="store_true", help="also run post hoc checks")
    args = ap.parse_args()
    out = args.csv.open("x", newline="", encoding="utf8") if args.csv else None
    try:
        writer = csv.writer(out) if out else None
        if writer:
            writer.writerow(["calf", *Trial.__annotations__])
        results = {}
        for name in ("RAJ" if args.later else "R"):
            rec = read(args.pdf, name)
            results[name] = evaluate(rec, name, writer)
            if args.audit:
                challenges(rec, results[name])
                if name == "A":
                    dives(args.pdf, rec)
        if args.later and all(results.values()):
            for key in ("history", "cue"):
                print("equal calf", key, round(mean(
                    mean(abs(r.target - getattr(r, key)) for r in rows)
                    for rows in results.values()), 4))
            for omit in ("none", *results):
                groups = [rs for name, rs in results.items() if name != omit]
                print("omit", omit, "equal calf gain", round(mean(map(saving, groups)), 4))
    finally:
        if out:
            out.close()


if __name__ == "__main__":
    main()
