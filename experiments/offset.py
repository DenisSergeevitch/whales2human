"""T-50. Predict an overlapping coda's final mark from the first three B clicks and A's opening.

See offset-plan.md. Inputs are the launch S01 dialogue CSV and selected S06
pressure files. No download. All event times for selection are in 0.1 µs ticks.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import accumulate
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat

T = 10_000  # ticks per ms, to keep comparisons and nearest-neighbor ties exact
TAGS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
STOPS = dict(sw106a=30655, sw114b=23390, sw119a=33470,
             sw061b=26830, sw078a=35600, sw085a=34260)
HASHES = {name: sha for sha, name in
          (line.split() for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Wrong version of {name}")
    return path


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    gap: tuple
    t: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def duration(self):
        return (self.t[-1] - self.t[0]) / T


def read(root):
    calls = []
    with checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            if r["REC"][:5] not in {tag[:5] for tag in TAGS}:
                continue
            gap = tuple(round(float(r[f"ICI{j}"]) * 1000 * T) for j in range(1, int(r["nClicks"])))
            start = round(float(r["TsTo"]) * 1000 * T)
            assert all(g > 0 for g in gap)
            calls.append(Call(i, r["REC"], int(r["Whale"]), gap, tuple(accumulate(gap, initial=start))))
    return calls


def pressure(root, tag):
    year = "14" if tag in TAGS[:3] else "15"
    mat = loadmat(checked(root, f"S06/sw{year}_{tag[2:]}prh10.mat"),
                  squeeze_me=True, variable_names=["p", "fs"])
    raw = np.asarray(mat["p"], dtype=float)
    if tag in STOPS:
        raw = raw[:10 * (STOPS[tag] - 30)]
    assert mat["fs"] == 10 and raw.ndim == 1 and np.isfinite(raw).all()
    raw[0] = raw[1]
    return raw


def context(a, b, rec, raw):
    t = min(a.t[0], b.t[0])
    earlier = [c for c in rec if t - 20_000*T <= c.t[0] < t]
    prior = [c for c in earlier if c.role == 1]
    spans = [sum(c.gap[:2])/T for c in prior if len(c.t) >= 3 and c.t[2] <= t]
    g, h = (x/T for x in b.gap[:2])
    lag = (a.t[0] - b.t[0]) / T
    base = [g, h, log(g), log(h), h/g, min(g, h) >= 220, lag, abs(lag),
            len(prior), len(earlier)-len(prior), spans[-1] if spans else 0, not spans]
    i = round(t/(100*T)) - 10
    motion = None
    if 54 <= i < len(raw):
        depth = np.median(raw[i-4:i+1])
        motion = [depth, (depth - np.median(raw[i-54:i-49])) / 5]
    return base, motion


def contested(c, marks, until, radius, times):
    return any(q != c and stamp <= until and abs(stamp-t) <= radius*T
               for q, stamp in marks for t in times)


def screen(b, other_tags):
    if len(b.gap) < 2 or not all(15*T <= g <= 600*T for g in b.gap[:2]):
        return "prefix"
    if any(len(q.gap) >= 2 and all(abs(x-y) <= 2*T for x, y in zip(b.gap[:2], q.gap[:2]))
           for q in other_tags):
        return "credit"


def issue(b, rec, other_tags, marks, used):
    bad = screen(b, other_tags)
    if bad:
        return bad
    starts = [c for c in rec if c.role != 1 and 10*T <= abs(c.t[0]-b.t[0]) <= 500*T
              and c.t[0] < b.t[2]]
    if not starts:
        return "noStart"
    options = [c for c in starts if len(c.t) >= 2 and 15*T <= c.gap[0] <= 600*T
               and b.t[0] < c.t[1] < b.t[2]]
    if not options:
        return "noA2"
    if len(options) > 1:
        return "severalA"
    a, = options
    if any(c not in (a, b) and min(a.t[0], b.t[0]) <= c.t[0] <= b.t[2] for c in rec):
        return "third"
    if (contested(b, marks, b.t[2], 2, b.t[:3]) or contested(a, marks, b.t[2], 2, a.t[:2])):
        return "conflict"
    if a.row in used:
        return "reused"
    used.add(a.row)
    return a


@dataclass
class Event:
    a: Call
    b: Call
    base: list
    motion: list | None
    y: float
    clean: bool


def collect(root, calls):
    records = defaultdict(list)
    for c in calls:
        if c.tag in TAGS:
            records[c.rec].append(c)
    events, used = [], set()
    print("Development", len(calls), "rows, selected", sum(map(len, records.values())),
          "rows in", len(records), "REC,", sum(len(c.t) for rec in records.values() for c in rec), "marks")
    total = Counter()
    for tag in TAGS:
        raw = pressure(root, tag)
        other = [c for c in calls if c.tag[:5] == tag[:5] and c.tag != tag and c.role == 1]
        counts = Counter()
        for name, rec in sorted(records.items()):
            if not name.startswith(tag):
                continue
            rec.sort(key=lambda c: (c.t[0], c.row))
            marks = [(c, t) for c in rec for t in c.t]
            for b in sorted((q for q in rec if q.role == 1), key=lambda c: c.t[min(2, len(c.t)-1)]):
                a = issue(b, rec, other, marks, used)
                if isinstance(a, str):
                    counts[a] += 1
                    continue
                base, motion = context(a, b, rec, raw)
                # Only now inspect the end of the B annotation.
                y = (b.t[-1] - b.t[2]) / T
                clean = not contested(b, marks, b.t[-1] + 8*T, 8, b.t[-1:])
                events.append(Event(a, b, base, motion, y, clean))
                counts["terminal" if y == 0 else "late" if y > 2000 else "score"] += 1
        total.update(counts)
        print(tag, counts.total(), "B rows", dict(counts))
    print("Total", total.total(), dict(total))
    return events


def projector(calls):
    """Cached projections for nested date omissions. The library contains only A-like roles."""
    donors = [c for c in calls if c.tag in TAGS and c.role != 1 and c.gap
              and 15*T <= c.gap[0] <= 600*T]

    @lru_cache(None)
    def library(excluded):
        rows = [c for c in donors if c.tag not in excluded]
        return rows, np.median([c.duration for c in rows])

    @lru_cache(None)
    def project(g, excluded):
        rows, center = library(excluded)
        assert len(rows) >= 15
        nearest = sorted(rows, key=lambda c: (abs(c.gap[0]-g), c.row))[:15]
        return np.median([c.duration for c in nearest]), center

    return project


def ridge(x, y, train, test):
    xs = x[train]
    std = xs.std(axis=0)
    z = np.zeros_like(x)
    change = np.ptp(xs, axis=0) > 0
    z[:, change] = ((x[:, change] - xs.mean(axis=0)[change]) / std[change])
    m = z[train]
    intercept = y[train].mean()
    beta = np.linalg.solve(m.T @ m + 10*np.eye(m.shape[1]), m.T @ (y[train] - intercept))
    return np.clip(intercept + z[test] @ beta, 0, 2000), beta[-1]


def folds(events, project, omit=None, motion=False, own=None):
    # Build A projections once. Each local swap stays within date, so it
    # only permutes these projections and never changes training membership.
    x = np.array([e.base + (e.motion if motion else []) for e in events], dtype=float)
    dates = np.array([e.b.tag for e in events])
    y = np.array([e.y for e in events])
    scored = (y > 0) & (y <= 2000)
    data = []
    for day in TAGS:
        test = dates == day
        if not test.any():
            continue
        train = scored & ~test
        cue, center = np.array([project(e.a.gap[0], frozenset((omit, day, e.b.tag)))
                                for e in events]).T
        design = x if own is None else np.column_stack([x, own(day)])
        base, _ = ridge(design, y, train, test)
        data.append((train, test, cue, center, base, design))

    def predict(order=None):
        output = np.zeros((len(y), 5))
        for train, test, cue, center, base, design in data:
            shifted = cue if order is None else cue[order]
            augmented, slope = ridge(np.column_stack([design, shifted]), y, train, test)
            output[test] = np.column_stack([base, augmented, shifted[test], center[test],
                                            np.full(test.sum(), slope)])
        return output

    return predict


def errors(events, p):
    target = np.array([[e.y, e.y, e.a.duration, e.a.duration] for e in events])
    return np.abs(p[:, :4] - target)


def summarize(label, events, p, mask, verbose=False):
    dates = np.array([e.b.tag for e in events])
    losses = errors(events, p)
    rows = []
    for tag in TAGS:
        keep = mask & (dates == tag)
        if keep.any():
            avg = losses[keep].mean(axis=0)
            rows.append([*avg, p[keep, 4][0]])
            if verbose:
                print(tag, keep.sum(), "base +A gain A median slope",
                      np.round([*avg[:2], avg[0]-avg[1], *avg[2:], rows[-1][-1]], 5))
    if not rows:
        print(label, "no scores")
        return np.nan
    b, c, a, med, slope = np.mean(rows, axis=0)
    print(f"{label} n={mask.sum()} days={len(rows)} base={b:.5f} +A={c:.5f} gain={b-c:.5f}"
          f" A={a:.5f} median={med:.5f} slope={slope:.5f}")
    if verbose:
        print("pooled errors", np.round(losses[mask].mean(axis=0), 5))
        diff = losses[mask, 0] - losses[mask, 1]
        print("wins ties losses", (diff > 0).sum(), (diff == 0).sum(), (diff < 0).sum())
    return b - c


def pairs(events, scored):
    def feasible(e, gap):
        t = e.a.t[0] + gap
        return e.b.t[0] < t < e.b.t[2] and all(abs(t-v) > 2*T for v in e.b.t[:3])

    remaining = set(np.flatnonzero(scored))
    swaps = []
    while remaining:
        i = min(remaining)
        remaining.remove(i)
        e = events[i]
        candidates = []
        for j in remaining:
            f = events[j]
            distance = abs(f.b.t[2] - e.b.t[2])
            if (e.a.rec == f.a.rec and e.a.role == f.a.role and distance <= 60_000*T
                    and (e.a.t[0] < e.b.t[0]) == (f.a.t[0] < f.b.t[0])
                    and feasible(e, f.a.gap[0]) and feasible(f, e.a.gap[0])):
                candidates.append((distance, j))
        if candidates:
            _, j = min(candidates)
            remaining.remove(j)
            swaps.append((i, j))
    return np.array(swaps, dtype=int).reshape(-1, 2)


def swap_test(events, scored, predict, real):
    matches = pairs(events, scored)
    dates = np.array([e.b.tag for e in events])
    counts = Counter(dates[scored])
    weight = np.array([1/(counts[d] * len(counts)) if keep else 0
                       for d, keep in zip(dates, scored)])
    rng = np.random.default_rng(20261220)
    gains = []
    for _ in range(999):
        order = np.arange(len(events))
        left, right = matches[rng.random(len(matches)) < .5].T
        order[left], order[right] = right, left
        loss = errors(events, predict(order))
        gains.append(weight @ (loss[:, 0] - loss[:, 1]))
    distinct = sum(real[i, 2] != real[j, 2] for i, j in matches)
    loss = errors(events, real)
    observed = weight @ (loss[:, 0] - loss[:, 1])
    tail = sum(g >= observed - 1e-10 for g in gains)
    print("matched", 2*len(matches), "movable projections", 2*distinct,
          "null mean", round(np.mean(gains), 5), "as high", tail, "/999, add-one", (1+tail)/1000)
    return matches


def own_check(calls, events, project):
    """Post hoc comparison frozen separately in offset-check.md."""
    donors = []
    for tag in TAGS:
        other = [c for c in calls if c.tag[:5] == tag[:5] and c.tag != tag and c.role == 1]
        donors.extend(c for c in calls if c.tag == tag and c.role == 1 and not screen(c, other)
                      and 0 < c.t[-1] - c.t[2] <= 2000*T)

    def lookup(b, day):
        candidates = [c for c in donors if c.tag not in (day, b.tag)]
        assert len(candidates) >= 15

        def distance(c):
            return ((b.gap[0]-c.gap[0])**2 + (b.gap[1]-c.gap[1])**2, c.row)

        nearest = sorted(candidates, key=distance)[:15]
        return np.median([(c.t[-1]-c.t[2])/T for c in nearest])

    def own(day):
        return np.array([lookup(e.b, day) for e in events])

    direct = [np.mean([abs(e.y-lookup(e.b, tag)) for e in events if e.b.tag == tag]) for tag in TAGS]
    print("Post hoc: B lookup alone by date", np.round(direct, 5), "equal-date", round(np.mean(direct), 5))
    summarize("B lookup added to both", events, folds(events, project, own=own)(),
              np.ones(len(events), bool))
    print("A ended by B3", sum(e.a.t[-1] <= e.b.t[2] for e in events),
          "median absolute start and end separation (ms)",
          *[np.median([abs(e.b.t[k]-e.a.t[k])/T for e in events]) for k in (0, -1)])


def main(root, details):
    calls = read(root)
    events = collect(root, calls)
    project = projector(calls)
    predict = folds(events, project)
    p = predict()
    scored = np.array([0 < e.y <= 2000 for e in events])
    summarize("primary", events, p, scored, True)
    print("Scored REC", len({e.b.rec for e, ok in zip(events, scored) if ok}),
          "A roles", Counter(e.a.role for e, ok in zip(events, scored) if ok))
    matches = swap_test(events, scored, predict, p)
    for omit in TAGS:
        kept = [e for e, ok in zip(events, scored) if ok and e.b.tag != omit]
        summarize("omit "+omit, kept, folds(kept, project, omit)(), np.ones(len(kept), bool))
    covered = [e for e, ok in zip(events, scored) if ok and e.motion is not None]
    print("No motion coverage, B rows", [e.b.row for e, ok in zip(events, scored) if ok and e.motion is None])
    for motion in (False, True):
        summarize("motion" if motion else "covered", covered, folds(covered, project, motion=motion)(),
                  np.ones(len(covered), bool))
    for label, check in [("clean", lambda e: e.clean),
                         ("lead", lambda e: e.b.t[2]-e.a.t[1] >= 100*T),
                         ("two more", lambda e: len(e.b.t) >= 5),
                         ("A starts first", lambda e: e.a.t[0] < e.b.t[0]),
                         ("B starts first", lambda e: e.a.t[0] > e.b.t[0])]:
        summarize(label, events, p, scored & [check(e) for e in events])
    selected = [e for e, ok in zip(events, scored) if ok]
    print("Scored A+B marks", sum(len(e.a.t)+len(e.b.t) for e in selected),
          "B marks after B3", sum(len(e.b.t)-3 for e in selected))
    print("B2 before A2", sum(e.b.t[1] < e.a.t[1] for e in selected),
          "A3 observed by B3", sum(len(e.a.t) >= 3 and e.a.t[2] <= e.b.t[2] for e in selected))
    own_check(calls, selected, project)
    if details:
        partners = {i: events[j].b.row for u, v in matches for i, j in ((u, v), (v, u))}
        print("tag Arow Brow lag A2lead Aprojected Aactual Bremaining base augmented gain clean swapBrow")
        for i, (e, (b, c, a, _, _)) in enumerate(zip(events, p)):
            gain = f"{abs(e.y-b)-abs(e.y-c):.6f}" if scored[i] else "unknown"
            print(e.b.tag, e.a.row, e.b.row, e.base[6], (e.b.t[2]-e.a.t[1])/T,
                  a, e.a.duration, e.y, f"{b:.6f}", f"{c:.6f}", gain, int(e.clean), partners.get(i, "-"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details)
