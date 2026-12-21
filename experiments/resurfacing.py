"""Three-minute shallow-visit forecast. See resurfacing-plan.md."""
import argparse
import csv
import hashlib
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

HERE = Path(__file__).resolve().parent
# Recorder suffixes, in date order. Never combine the two views.
PRIMARY = "106a 114b 119b 061b 078a 085a 090b".split()
OTHER = "106b 114b 119a 061b 078c 085a 090a".split()
DAYS = {t[:3] for t in PRIMARY}
# W02 suspected release times in file seconds.
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
         "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
SEC = 10_000_000  # 100 ns ticks
MS = SEC // 1000
SAMPLE = SEC // 10


def checked_files(root):
    files = {}
    entries = (HERE / "inputs.sha256").read_text().splitlines()
    entries.append("17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
                   "  Assayag/roles.csv")
    for line in entries:
        digest, name = line.split()
        if (name not in ("S01/sperm-whale-dialogues.csv", "Assayag/roles.csv")
                and not name.startswith("S06/")):
            continue
        path = root / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Checksum mismatch for {name}")
        files[path.name[5:9] if name.startswith("S06/") else path.stem] = path
    return files


def ticks(s):
    return round(Decimal(s) * SEC)


@dataclass(frozen=True)
class Call:
    row: int
    role: int
    start: int
    gaps: tuple
    marks: tuple


def annotations(files):
    tags = defaultdict(list)
    credits = defaultdict(list)
    with files["sperm-whale-dialogues"].open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in DAYS:
                continue
            start = ticks(r["TsTo"])
            gaps = tuple(ticks(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            if min(gaps, default=1) <= 0 or int(r["Whale"]) < 1:
                raise ValueError(f"Check gaps and role at S01 row {i}")
            marks = tuple(accumulate(gaps, initial=start))
            tags[tag].append(Call(i, int(r["Whale"]), start, gaps, marks))
    with files["roles"].open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            tag = r["Tag"][2:]
            if tag in tags:
                gaps = tuple(ticks(r[f"ICI{k}"]) for k in range(1, 5))
                credits[tag].append((ticks(r["TsTo"]), gaps, float(r["Focal"])))
    return tags, credits


def qualify(c, calls, credits):
    """Source audit. Of other S01 clicks consider only those arrived by click five."""
    if len(c.marks) < 5:
        return "short", False
    t = c.marks[4]
    nearby = [a for a in calls if a.row != c.row and a.start <= t and a.marks[-1] >= c.start - SEC]
    if any(abs(a.start - c.start) <= 100 * MS for a in nearby):
        return "start", False
    if any(abs(a.start - c.start) <= SEC and len(a.marks) >= 5 and a.marks[4] <= t
           and max(abs(x-y) for x, y in zip(a.gaps[:4], c.gaps)) <= 2*MS for a in nearby):
        return "echo", False
    marks = [x for a in nearby for x in a.marks if c.start - 2*MS <= x <= t]
    if min(c.gaps[:4]) <= 2*MS or any(abs(x-y) <= 2*MS for x in marks for y in c.marks[:5]):
        return "collision", False
    # Secondary table on overlapping recordings. No credit is used to tune the model.
    focal = [f for start, gaps, f in credits if abs(start-c.start) <= MS
             and all(abs(x-y) <= MS for x, y in zip(gaps, c.gaps))]
    if focal != [0.0]:
        return "credit", False
    return None, bool(marks)


@dataclass(frozen=True)
class Event:
    tag: str
    call: Call
    mixed: bool
    rising: bool
    early: bool
    features: tuple
    latency: int  # samples until visit, 0 for no visit by +180 s

    @property
    def time(self):
        return self.call.marks[4]

    @property
    def slow(self):
        return self.time - self.call.start >= SEC // 2


def second_views(tags):
    """Conservative diagnostic. Even matching prefixes far apart are suspect."""
    duplicates = set()
    for tag, calls in tags.items():
        other = [a for t in tags if t != tag and t[:3] == tag[:3] for a in tags[t]
                 if len(a.gaps) >= 4]
        for c in calls:
            if len(c.gaps) >= 4 and any(all(abs(x-y) <= 2*MS for x, y in zip(c.gaps[:4], a.gaps))
                                        for a in other):
                duplicates.add(c.row)
    return duplicates


def sample(tag, path, calls, credits, shift, omit=frozenset()):
    raw = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    if raw["fs"] != 10 or raw["p"].ndim != 1 or raw["p"].shape != raw["pitch"].shape:
        raise ValueError(f"{tag}: unexpected format")
    stop = 10*(FLAGS[tag]-30) if tag in FLAGS else len(raw["p"])
    p, angle = raw["p"][:stop], np.degrees(raw["pitch"][:stop])
    if not np.isfinite(p).all() or not np.isfinite(angle).all():
        raise ValueError(f"{tag}: check finite coverage")
    p[0] = p[1]
    depth = np.roll(median_filter(p, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    pitch = np.convolve(angle, np.ones(10)/10)[:len(angle)]
    rising = (np.roll(depth, 50) - depth >= 1) | (pitch >= 5)
    # Count time deep from the last shallow sample, including short visits.
    # The trailing depth feature never uses future data.
    shallow = depth <= 10
    index = np.arange(len(depth))
    deep = index - np.maximum.accumulate(np.where(shallow, index, 3))
    visits = np.flatnonzero(np.convolve(shallow.astype(int), np.ones(50, int), "valid") == 50)
    starts = [sorted(c.start for c in calls if c.row not in omit and (c.role == 1) == own)
              for own in (True, False)]

    def record(i, onset):
        counts = [bisect_left(s, onset) - bisect_left(s, onset-60*SEC) for s in starts]
        x = (np.log(depth[i]), (depth[i]-depth[i-50])/2.5, (depth[i]-depth[i-300])/15,
             pitch[i]/15, (pitch[i]-pitch[i-50])/15, min(deep[i], 600)/300,
             np.log1p(counts[0]), np.log1p(counts[1]))
        j = np.searchsorted(visits, i+1)
        wait = int(visits[j]-i) if j < len(visits) and visits[j] <= i+1800 else 0
        return x, wait

    # Grid points are on the S01 clock. Shift the sensors also in training.
    grid = []
    for k in range(700, len(depth)-1850-shift, 100):
        if deep[k+shift] > 50:
            x, wait = record(k+shift, k*SAMPLE)
            grid.append((*x, k, int(wait > 0)))
    events, reasons = [], Counter()
    for c in calls:
        if c.role == 1:
            continue
        reason, mixed = qualify(c, calls, credits)
        if reason or c.row in omit:
            reasons[reason or "copy"] += 1
            continue
        first, i = c.start // SAMPLE + shift, c.marks[4] // SAMPLE + shift
        if first < 604 or i+1850 >= len(depth):
            reasons["coverage"] += 1
        elif deep[i] <= i-first+50:
            reasons["depth"] += 1
        else:
            x, wait = record(i, c.start)
            events.append(Event(tag, c, mixed, rising[first-50:i+1].any(),
                                rising[first-50:first+1].any(), x, wait))
    events.sort(key=lambda e: (e.time, e.call.row))
    return events, reasons, np.array(grid)


def select(data, tags, calls, veto, verbose):
    total, broad, chosen = Counter(), [], []
    columns = "short start echo collision credit copy coverage depth veto spacing kept".split()
    if verbose:
        print("tag starts clicks wearer incoming", *columns, "grid visits")
    for tag in tags:
        events, reasons, grid = data[tag]
        counts = reasons.copy()
        last = -185*SEC
        for e in events:
            if veto(e):
                counts["veto"] += 1
                continue
            broad.append(e)
            if e.time - last < 185*SEC:
                counts["spacing"] += 1
            else:
                chosen.append(e)
                last = e.time
                counts["kept"] += 1
        n = sum(c.role == 1 for c in calls[tag])
        assert counts.total() == len(calls[tag])-n
        if verbose:
            print(tag, len(calls[tag]), sum(len(c.marks) for c in calls[tag]), n, counts.total(),
                  *(counts[k] for k in columns),
                  len(grid), int(grid[:, -1].sum()))
        total.update(counts)
    print("incoming", total.total(), dict(total))
    return broad, chosen


def forecast(data, tags, cases, spaced=False):
    baseline = []
    for e in cases:
        # First three characters identify the date. Stable ties in date then time order.
        grids = [data[t][2] for t in tags if t[:3] != e.tag[:3]]
        train = np.vstack(grids)
        distance = ((train[:, :-2] - e.features)**2).sum(axis=1)
        order = np.argsort(distance, kind="stable")
        best = order[:30]
        if spaced:
            day = np.repeat(np.arange(len(grids)), [len(g) for g in grids])
            best = []
            for j in order:
                if all(day[k] != day[j] or abs(train[k, -2]-train[j, -2]) >= 1850 for k in best):
                    best.append(j)
                    if len(best) == 30:
                        break
        if len(best) != 30:
            raise ValueError("Fewer than 30 grid neighbors")
        baseline.append((train[best, -1].sum()+1)/32)
    return np.array(baseline)


def update(p, slow):
    return np.where(slow, 2*p/(1+p), p/(2-p))


def scores(cases, p, verbose=False):
    y = np.array([int(e.latency > 0) for e in cases])
    slow = np.array([e.slow for e in cases])
    q = update(p, slow)
    by_date = np.array([e.tag for e in cases])
    groups = [by_date == tag for tag in sorted(set(by_date))]
    weights = np.mean([m/m.sum() for m in groups], axis=0)
    losses = np.column_stack(((p-y)**2, (q-y)**2))
    avg = weights @ losses
    delta = np.array([losses[m, 0].mean() - losses[m, 1].mean() for m in groups])
    if verbose:
        print("tag fast_returns/n slow_returns/n history updated gain")
        for m, gain in zip(groups, delta):
            print(by_date[m][0], *(f"{y[m & a].sum()}/{(m & a).sum()}" for a in (~slow, slow)),
                  *(f"{v:.8f}" for v in losses[m].mean(axis=0)), f"{gain:+.8f}")
        flips = np.array([np.mean(s*delta) for s in product([-1, 1], repeat=len(groups))])
        print("whole-date flips >= gain", (flips >= delta.mean()-1e-12).sum(), "/", len(flips))
    print(f"dates {len(groups)} history {avg[0]:.8f} updated {avg[1]:.8f} gain {avg[0]-avg[1]:+.8f}",
          "errors at 0.5", sum((p >= .5) != y), sum((q >= .5) != y))
    return y, q, weights


def rotate(broad, cases, p, y, q, weights):
    bins = defaultdict(list)
    positions = {e.call.row: i for i, e in enumerate(cases)}
    for e in broad:
        bins[e.tag, e.time // (600*SEC)].append(e)
    rng = np.random.default_rng(20261220)
    labels = np.empty((999, len(cases)), dtype=bool)
    movable = 0
    for group in bins.values():
        bits = np.array([e.slow for e in group])
        shift = rng.integers(len(group), size=999)
        for j, e in enumerate(group):
            if e.call.row in positions:
                labels[:, positions[e.call.row]] = bits[(j-shift) % len(group)]
                movable += int(bits.min() != bits.max())
    observed = weights @ (q-y)**2
    decoys = ((update(p, labels)-y)**2) @ weights
    favorable = np.sum(decoys <= observed+1e-12)
    print("rotations: movable", movable, "of", len(cases), "at least as good", favorable,
          "of 999, plus-one tail", (1+favorable)/1000, f"mean updated {decoys.mean():.8f}")


def rates(name, cases):
    print(name, "visits/decisions fast slow", end=" ")
    for slow in (False, True):
        portion = [e for e in cases if e.slow == slow]
        print(f"{sum(e.latency > 0 for e in portion)}/{len(portion)}", end=" ")
    print("rise by first/fifth", sum(e.early for e in cases), sum(e.rising for e in cases),
          "interleaved", sum(e.mixed for e in cases))


def checks(data, broad, cases, p, q, y, weights):
    print("Checks planned after initial score")
    pairs = [(a, b) for a in cases if not a.slow for b in cases if b.slow and b.tag == a.tag]
    close = 0
    for a, b in pairs:
        x, z = a.features, b.features
        if (abs(np.exp(x[0])-np.exp(z[0])) <= 10 and abs(x[1]-z[1]) <= .5
                and abs(x[3]-z[3])*15 <= 10):
            close += 1
    print("comparable motion pairs", close, "of", len(pairs))
    rates("history minimum", [e for e, a in zip(cases, p) if a == 1/32])
    print(f"always double {weights @ (update(p, True)-y)**2:.8f}")
    diff = (p-y)**2 - (q-y)**2
    mixed = sorted({a.tag for a, b in pairs})
    gains = [np.mean([g for g, e in zip(diff, cases) if e.tag == t]) for t in mixed]
    print(f"per-decision gain {diff.mean():+.8f} | both tempos {mixed} gain {np.mean(gains):+.8f}")
    positive = [e for e in broad if not e.slow and e.latency]
    visits = {(e.tag, e.time//SAMPLE + e.latency) for e in positive}
    print("fast visits before spacing", len(visits), "unique starts | row, preceding selection")
    for e in positive:
        prior = max((a for a in cases if a.tag == e.tag and a.time <= e.time), key=lambda a: a.time)
        print(e.call.row, prior.call.row, "prior slow", int(prior.slow))
    print("space training neighbors", end=" ")
    scores(cases, forecast(data, PRIMARY, cases, spaced=True))


def run(name, data, calls, details, tags=PRIMARY, veto=lambda e: False):
    print("\n" + name)
    primary = name == "Primary"
    broad, cases = select(data, tags, calls, veto, primary or details)
    rates("before spacing", broad)
    rates("scored", cases)
    if not cases:
        print("No forecasts")
        return
    p = forecast(data, tags, cases)
    y, q, weights = scores(cases, p, primary or details)
    if primary:
        print("rows where updated Brier is lower", ((q-y)**2 < (p-y)**2).sum())
        print("visits with rise by first/fifth", sum(e.early for e in cases if e.latency),
              sum(e.rising for e in cases if e.latency))
        rotate(broad, cases, p, y, q, weights)
        for omitted in tags:
            subset = [e for e in cases if e.tag != omitted]
            print("drop", omitted, end=" ")
            scores(subset, forecast(data, [t for t in tags if t != omitted], subset))
        checks(data, broad, cases, p, q, y, weights)
    if details:
        print("row tag slow mixed rise1 rise5 visit_delay_s(- if none) "
              "history updated history_miss updated_miss")
        for e, a, b, actual in zip(cases, p, q, y):
            print(e.call.row, e.tag, int(e.slow), int(e.mixed), int(e.early), int(e.rising),
                  e.latency/10 if e.latency else "-", f"{a:.8f}", f"{b:.8f}",
                  int((a >= .5) != actual), int((b >= .5) != actual))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    files = checked_files(args.root)
    calls, credits = annotations(files)
    standard = {t: sample(t, files[t], calls[t], credits[t], 0)
                for t in dict.fromkeys(PRIMARY + OTHER)}
    run("Primary", standard, calls, args.details)
    run("Exclude underway", standard, calls, args.details, veto=lambda e: e.rising)
    run("Exclude interleaving", standard, calls, args.details, veto=lambda e: e.mixed)
    run("Alternate tags", standard, calls, args.details, tags=OTHER)
    earlier = {t: sample(t, files[t], calls[t], credits[t], -1) for t in PRIMARY}
    run("Sensors 0.1 s earlier", earlier, calls, args.details)
    omit = second_views(calls)
    filtered = {t: sample(t, files[t], calls[t], credits[t], 0, omit) for t in PRIMARY}
    run("Omit possible second views", filtered, calls, args.details)
