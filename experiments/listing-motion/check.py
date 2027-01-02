"""T-3737. Compare a projected A mark with B's table and B's pressure separately."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import ceil, floor
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments/listing-share"), str(ROOT / "tools")]
import measure
import s06

DATES = ("119", "078", "090", "091", "133")
GROUPS = ("119", "078", "090+091", "133")


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


class Pressure:
    """One-second grid, with the time since a break and the next sustained crossing."""

    def __init__(self, path, deployment):
        tag = path.name[5:9]
        mat = s06.loadmat(path, variable_names=["p", "fs"], repair=("faults", "end"))
        raw, rate = mat["p"].ravel(), float(mat["fs"].item())
        self.start = max(float(deployment["on_whale_s"]), 6433 if tag == "091a" else 0)
        self.stop = min(
            float(deployment["off_whale_s"]),
            len(raw) / rate,
            16346 if tag == "078c" else np.inf,
        )
        ticks = np.arange(ceil(self.stop))
        p = raw[(ticks * rate).astype(int)].astype(float)
        p[ticks < self.start] = np.nan
        self.p = p
        valid = np.isfinite(p)
        self.last_gap = np.maximum.accumulate(np.where(valid, -1, ticks))
        asc = np.r_[False, (p[:-1] >= 30) & (p[1:] < 30)]
        self.ascent = np.maximum.accumulate(np.where(asc, ticks, -1))
        self.dives = np.array(
            [
                i
                for i in np.flatnonzero(np.r_[False, (p[:-1] < 30) & (p[1:] >= 30)])
                if i + 30 < len(p)
                and p[i : i + 31].min() >= 30
                and p[i + 30] - p[i] >= 10
            ],
            int,
        )
        print(tag, f"[{self.start:g},{self.stop:g})", rate, "Hz", *s06.notes(mat))

    def covers(self, a, b):
        return 0 <= a <= b < len(self.p) and self.last_gap[b] < a

    def screen(self, s, t):
        if not self.covers(floor(s) - 300, t):
            return "history"
        if self.ascent[t] <= self.last_gap[t]:
            return "no ascent"
        if self.p[t - 30 : t + 1].max() >= 30:
            return "depth"
        if self.p[t] - self.p[t - 30] >= 3:
            return "deepening"
        return "eligible"

    def crossing(self, t):
        if not self.covers(t, t + 150):
            return None
        i = self.dives.searchsorted(t, side="right")
        return (
            int(self.dives[i])
            if i < len(self.dives) and self.dives[i] <= t + 120
            else 0
        )


def load(folder):
    deployments = {
        r["tag"][5:]: r
        for r in read(ROOT / "experiments/behaviour-labels/deployments.csv")
    }
    depth, grids = {}, {}
    for digest, name in measure.manifest():
        tag = name[5:9]
        if name.endswith(".mat") and tag[:3] not in DATES:
            continue
        path = folder / "S06" / name if name.endswith(".mat") else folder / "S19A.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"input mismatch: {name}")
        if name.endswith(".mat"):
            mat = loadmat(path, variable_names=["p", "fs"])
            depth[tag] = (
                np.nan_to_num(mat["p"].ravel().astype(float)),
                float(mat["fs"].item()),
            )
            grids[tag] = Pressure(path, deployments[tag])

    calls = defaultdict(list)
    for line, r in enumerate(read(folder / "S19A.csv"), 2):
        tag = r["Tag"][2:]
        if tag in grids:
            calls[tag].append(
                (
                    float(r["TsTo"]),
                    float(r["Duration"]),
                    int(float(r["nClicks"])),
                    [float(r[f"ICI{k}"] or 0) for k in range(1, 41)],
                    line,
                )
            )
    codas = {
        tag: tuple(map(np.array, zip(*sorted(rows)))) for tag, rows in calls.items()
    }
    offsets = measure.clocks(codas, 4)
    print(
        "B,A, B minus A",
        " ".join(f"{b},{a} {v:.6f}" for (b, a), v in sorted(offsets.items())),
    )
    pairs = measure.rows(codas, depth, offsets)
    roster = measure.once(pairs)
    counts = measure.summary(roster)
    print("pairs, roster, hits/total by depth", len(pairs), len(roster), counts)
    if counts != [(23, 263), (777, 840), (38, 63), (0, 199)]:
        raise ValueError("T-1653 mismatch")
    links = set()
    for r in read(ROOT / "tools/coda-pairs.csv"):
        if r["table"] == "S19A":
            links.add((int(r["line"]), r["other_tag"][2:]))
            links.add((int(r["other_line"]), r["tag"][2:]))
    return grids, codas, offsets, roster, links


@dataclass
class Event:
    b: str
    exchange: int
    first: bool
    shallow: bool
    moving: bool
    band: int
    hit: bool
    screen: str
    dive: int | None
    long: bool

    @property
    def group(self):
        return next(g for g in GROUPS if self.b[:3] in g)


def events(inputs, shift=0, match=0):
    grids, codas, offsets, roster, links = inputs
    previous = {}
    occurrence = Counter()
    exchange = 0
    excluded = Counter()
    rows = []
    for b, a, s, hit, z, _ in roster:
        first = s - previous.get(b, -np.inf) > 120
        exchange += first
        previous[b] = s
        starts, durations, counts, _, lines = codas[a]
        # Equal starts occur in file order after sorting on duration, count and gaps.
        i = np.flatnonzero(starts + offsets[b, a] == s)[occurrence[b, a, s]]
        occurrence[b, a, s] += 1
        if match == "links":
            hit = (lines[i], b) in links
        elif match:
            hit = (
                (abs(codas[b][0] + match - s) <= 1) & (codas[b][2] == counts[i])
            ).any()
        p, q = grids[b], grids[a]
        if not q.start <= starts[i] <= starts[i] + durations[i] < q.stop:
            excluded["A coverage", bool(z < 2)] += 1
            continue
        s += shift
        u, t = ceil(s) - 1, ceil(s + durations[i])
        if not p.covers(u - 30, t):
            excluded["B coverage", bool(z < 2)] += 1
            continue
        rows.append(
            Event(
                b,
                exchange,
                first,
                bool(z < 2),
                bool(p.p[u] > p.p[u - 30]),
                int(np.searchsorted([0.5, 1, 2], p.p[u], side="right")),
                bool(hit),
                p.screen(s, t),
                p.crossing(t),
                p.covers(t, t + 330),
            )
        )
    return rows, excluded


def split(rows, key):
    out = defaultdict(list)
    for r in rows:
        out[key(r)].append(r)
    return out


def loss(rows):
    by = split(rows, lambda r: r.moving)
    return [(sum(not r.hit for r in by[k]), len(by[k])) for k in (True, False)]


def contrast(rows, fine):
    cells = split(rows, lambda r: (r.exchange, r.band if fine else None))
    groups = defaultdict(list)
    for cell in cells.values():
        (a, n), (b, m) = loss(cell)
        if n and m:
            groups[cell[0].group].append(a / n - b / m)
    rates = {g: mean(v) for g, v in groups.items()}
    print(
        "depth" if fine else "exchange",
        {g: (len(groups[g]), round(x, 5)) for g, x in rates.items()},
        "equal",
        round(mean(rates.values()), 5) if rates else "-",
        "omit",
        {
            g: round(mean(v for k, v in rates.items() if k != g), 5)
            for g in GROUPS
            if rates.keys() - {g}
        },
    )


def outcome(rows):
    return sum(bool(r.dive) for r in rows), sum(r.dive is None for r in rows), len(rows)


def bias(rows):
    (a, i, h), (b, j, m) = [
        outcome([r for r in rows if r.hit == side]) for side in (True, False)
    ]
    if not h:
        return None
    return np.array(
        [m * a / h - b - j, m * (a + i) / h - b, m * a / h - m, m * (a + i) / h]
    ) / (h + m)


def fmt(v):
    return "-" if v is None else " ".join(f"{x:.5f}" for x in v)


def report(name, rows):
    hits, misses = ([r for r in rows if r.hit == side] for side in (True, False))
    a, i, h = outcome(hits)
    dives = {(r.b, r.dive) for r in rows if r.dive}
    risk = (
        [w * a / (w * a + 0.95 * (h - i - a)) for w in (0.95, 0.75, 0.40)]
        if h > i
        else None
    )
    print(
        name,
        "hit",
        outcome(hits),
        "miss",
        outcome(misses),
        "dives",
        len(dives),
        "+330 hit/miss",
        sum(r.long for r in hits),
        sum(r.long for r in misses),
        "bias",
        fmt(bias(rows)),
        "risks",
        fmt(risk),
    )


def spaced(ticks):
    last, n = -330, 0
    for t in ticks:
        if t - last >= 330:
            last, n = t, n + 1
    return n


def hidden(grids, rows):
    print("date positives/n, ticks Y0/Y1, K0/K1, outer risk, one extra")
    for date in DATES:
        ticks = Counter()
        k = Counter()
        for b, p in grids.items():
            if b[:3] != date:
                continue
            eligible = [
                t
                for t in range(301, len(p.p) - 330)
                if p.screen(t - 1, t) == "eligible" and p.covers(t, t + 330)
            ]
            for side, values in split(
                eligible, lambda t, grid=p: bool(grid.crossing(t))
            ).items():
                ticks[side] += len(values)
                k[side] += spaced(values)
        y, _, n = outcome([r for r in rows if r.b.startswith(date) and r.long])
        bounds = []
        if n:
            for cap in (np.inf, 1):
                a, b = min(cap, k[0]), min(cap, k[1])
                bounds.extend([y / (n + a), (y + b) / (n + b)])
        print(date, y, n, ticks[0], ticks[1], k[0], k[1], fmt(bounds) if n else "-")


def main(folder):
    inputs = load(folder)
    for shift, match in [(0, 0), (0, "links"), (0, -20), (0, 20), (-1, 0), (1, 0)]:
        rows, ex = events(inputs, shift, match)
        shallow = [r for r in rows if r.shallow]
        print("\nshift", shift, "match", match, "excluded (reason, shallow)", dict(ex))
        print("shallow misses/total (deepening, other)", loss(shallow))
        contrast(shallow, False)
        contrast(shallow, True)
        if match in (-20, 20):
            continue
        qualified = [r for r in rows if r.screen == "eligible"]
        print("flow", dict(Counter(r.screen for r in rows)))
        report("all", qualified)
        report("shallow", [r for r in qualified if r.shallow])
        report("first", [r for r in qualified if r.first])
        if shift or match:
            continue
        for b in sorted(inputs[0]):
            print(b, loss([r for r in shallow if r.b == b]))
        for date in DATES:
            print(date, loss([r for r in shallow if r.b.startswith(date)]))
            report(date, [r for r in qualified if r.b.startswith(date)])
        effects = {
            g: bias(v)
            for g, v in split(qualified, lambda r: r.group).items()
            if bias(v) is not None
        }
        for omit in ("none", *GROUPS):
            kept = [v for g, v in effects.items() if g != omit]
            print(
                "omit",
                omit,
                "pooled",
                fmt(bias([r for r in qualified if r.group != omit])),
                "equal",
                len(kept),
                fmt(np.mean(kept, axis=0) if kept else None),
            )
        hidden(inputs[0], qualified)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
