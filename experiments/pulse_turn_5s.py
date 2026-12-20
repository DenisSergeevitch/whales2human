"""Does a change in inter-pulse spacing forecast a tag wearer's net turn?"""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product, takewhile
from math import ceil, degrees
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

# One tag per date. Stop 30 seconds before the release flags from dive.py.
DEVELOPMENT = {"14_106a": 30655, "14_114b": 23390, "14_119a": 33470,
               "15_061b": 26830, "15_078a": 35600, "15_085a": 34260, "15_090a": None}
TRANSFER = {"16_103a": None}
EPS = 1e-9  # seconds, to absorb decimal-to-binary rounding at tick boundaries


def checked(root, name):
    digests = {}
    for manifest in ("inputs.sha256", "pulse_turn_5s.sha256"):
        for line in Path(__file__).with_name(manifest).read_text().splitlines():
            sha, file = line.split()
            if file in digests:
                raise ValueError(f"Duplicate checksum entry for {file}")
            digests[file] = sha
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
        raise ValueError(f"Unexpected checksum for {name}")
    return path


@dataclass
class Call:
    row: int
    rec: str
    role: int
    clicks: list
    pulses: list

    @property
    def start(self):
        return self.clicks[0]

    @property
    def gaps(self):
        a, b, c = self.clicks[:3]
        return b - a, c - b

    @property
    def spread(self):
        return max(self.pulses) - min(self.pulses)

    def valid(self):
        return (len(self.clicks) >= 3 and all(1 <= p <= 7 for p in self.pulses)
                and self.spread <= .30 + EPS)


def annotations(root, tags):
    keep = {"sw" + code[3:]: code for code in tags}
    calls = defaultdict(list)
    with checked(root, "retagged/codas.csv").open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"] not in keep:
                continue
            code = keep[r["Tag"]]
            role = int(r["Whale"])
            if (role < 1 or float(r["Focal"]) != (role == 1)
                    or (int(r["IDN"]) == 0) != (role > 1)):
                raise ValueError(f"Conflicting role at row {i}")
            gaps = (float(r[f"ICI{k}"] or 0) for k in range(1, 41))
            times = list(accumulate(takewhile(lambda g: g > 0, gaps), initial=float(r["TsTo"])))
            pulses = [float(r[f"IPI{k}"] or 0) for k in range(1, 4)]
            calls[code].append(Call(i, r["REC"], role, times, pulses))
    return calls


def disputed(call, tick, marks, calls):
    # Scan only competing clicks and openings already observable at issue.
    for t in call.clicks[:3]:
        lo = bisect_left(marks, (t - .002 - EPS,))
        hi = bisect_right(marks, (min(t + .002, tick / 10) + EPS, np.inf))
        if any(row != call.row for _, row in marks[lo:hi]):
            return True
    for other in calls:
        if other is call or abs(call.start - other.start) > 1 + EPS:
            continue
        if len(other.clicks) >= 3 and other.clicks[2] <= tick / 10 + EPS:
            if all(abs(a - b) <= .002 + EPS for a, b in zip(call.gaps, other.gaps)):
                return True
    return False


def openings(calls, counts):
    calls.sort(key=lambda c: (c.start, c.row))
    starts = Counter(c.start for c in calls)
    marks = sorted((t, c.row) for c in calls for t in c.clicks)
    previous = None
    for c in calls:
        if c.role == 1:
            continue
        p, previous = previous, c  # never skip an unusable predecessor
        if starts[c.start] > 1 or (p and starts[p.start] > 1):
            counts["tie"] += 1
        elif not p or p.rec != c.rec or c.start - p.start > 15 + EPS:
            counts["history"] += 1
        elif not c.valid() or not p.valid():
            counts["triple"] += 1
        elif p.clicks[2] >= c.start - EPS:
            counts["in_progress"] += 1
        else:
            tick = ceil(10 * (c.clicks[2] + .020 - EPS))
            if any(disputed(a, tick, marks, calls) for a in (p, c)):
                counts["ambiguous"] += 1
                continue
            recent = Counter(q.role == 1 for q in calls if c.start - 15 - EPS <= q.start < c.start)
            context = [recent[True], recent[False], c.start - p.start, float(c.role != p.role),
                       *p.gaps, *c.gaps, p.spread, c.spread]
            cue = abs(median(c.pulses) - median(p.pulses))
            yield tick, p, c, context, cue


def sensors(root, code, flag):
    path = checked(root, f"S06/sw{code}prh10.mat")
    data = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch", "head"])
    if data["fs"] != 10:
        raise ValueError(f"{code} is not 10 Hz")
    values = np.column_stack([data[k] for k in ("p", "pitch", "head")])
    return values[:10 * (flag - 30)] if flag else values


def motion(values, tick, before, pre=False):
    if pre:
        # Translate every movement feature by the same amount. The placebo
        # outcome ends at the last sample strictly before the incoming call.
        lag = tick - before
        tick = before - 50
        before = tick - lag

    def vector(i):
        _, pitch, head = values[i]
        return [np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head), np.sin(pitch)]

    def angle(i, j):
        return degrees(np.arccos(np.clip(np.dot(vector(i), vector(j)), -1, 1)))

    depth, pitch, _ = values[tick]
    x = [angle(tick - 10, tick), angle(tick - 50, tick),
         angle(before - 50, before), angle(before - 100, before - 50),
         depth, pitch, (depth - values[tick - 50, 0]) / 5]
    return x, np.log1p(angle(tick, tick + 50))


@dataclass
class Event:
    tag: str
    prev: int
    row: int
    rec: str
    tick: int
    same: bool
    cue: float
    views: dict


def select(root, tags):
    groups = annotations(root, tags)
    events = []
    for code, flag in tags.items():
        calls = groups[code]
        values = sensors(root, code, flag)
        counts = Counter()
        last = -50
        for tick, p, c, context, cue in sorted(openings(calls, counts), key=lambda o: o[0]):
            before = ceil(10 * (c.start - EPS)) - 1
            views = {}
            for label, shift in (("main", 0), ("pre", 0), ("-1s", -10), ("+1s", 10)):
                start, stop = before - 199 + shift, tick + 51 + shift
                if start < 0 or stop > len(values) or not np.isfinite(values[start:stop]).all():
                    continue
                x, y = motion(values, tick + shift, before + shift, label == "pre")
                views[label] = (x + context, y)
            if "main" not in views:
                counts["coverage"] += 1
            elif tick - last < 50:
                counts["overlap"] += 1
            else:
                last = tick
                counts["scored"] += 1
                events.append(Event(code, p.row, c.row, c.rec, tick, p.role == c.role, cue, views))
        n = sum(c.role > 1 for c in calls)
        assert n == counts.total()
        print(code, f"{len(calls)} marks, {n} incoming", dict(sorted(counts.items())))
    return events


def predict(x, y, train, test):
    center = x[train].mean(axis=0)
    sd = x[train].std(axis=0)
    z = (x - center) / np.where(sd > 1e-12, sd, 1)
    mu = y[train].mean()
    a = z[train]
    coef = np.linalg.solve(a.T @ a + 10 * np.eye(a.shape[1]), a.T @ (y[train] - mu))
    return mu + z[test] @ coef, coef[-1]


def exact_transfer(rows, y, target, cue, slope, pred, gain):
    # One held-out date. Changing a test cue changes just its fitted linear term.
    ids = np.flatnonzero(target)
    same = np.array([e.same for e in rows])
    for label, mask in (("same", same), ("switch", ~same)):
        selected = target & mask
        print(f"fixed {label}: n={selected.sum()}, gain sum={gain[selected].sum():+.8f}")
    for conditioned in (False, True):
        groups = defaultdict(list)
        for i in ids:
            e = rows[i]
            groups[e.rec, conditioned and e.same].append(i)
        totals = []
        for group in groups.values():
            if not conditioned:
                kept = target.copy()
                kept[group] = False
                print(f"REC from row {rows[group[0]].row}, n={len(group)}, "
                      f"gain without={gain[kept].mean():+.8f}")
            options = []
            for k in range(len(group)):
                delta = np.roll(cue[group], k) - cue[group]
                new_pred = pred[group] + delta * slope / cue[~target].std()
                options.append(np.square(y[group] - new_pred).sum())
            totals.append(options)
        losses = list(map(sum, product(*totals)))
        wins = sum(v <= losses[0] + 1e-12 for v in losses)
        print(f"exact rotations, preserve switch={conditioned}: {wins}/{len(losses)}")


def agree_with_dialogues(events, root):
    # Overlapping annotations, not a second sample. Both openings must agree.
    source = defaultdict(list)
    with checked(root, "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            source[r["REC"][:6]].append(r)
    agree = set()
    for code, calls in annotations(root, DEVELOPMENT).items():
        for c in calls:
            matches = [r for r in source["sw" + code[3:]]
                       if abs(float(r["TsTo"]) - c.start) <= .002 + EPS]
            if len(matches) != 1 or len(c.clicks) < 3:
                continue
            m = matches[0]
            if int(m["Whale"]) == c.role and all(abs(float(m[k]) - gap) <= .002 + EPS
                                               for k, gap in zip(("ICI1", "ICI2"), c.gaps)):
                agree.add(c.row)
    return [e for e in events if e.prev in agree and e.row in agree]


def evaluate(events, transfer, view="main", details=False, by_wearer=False):
    rows = [e for e in events if view in e.views]
    x, y = zip(*(e.views[view] for e in rows))
    x, y = np.array(x), np.array(y)
    cue = np.array([e.cue for e in rows])
    tags = np.array([e.tag for e in rows])
    target = np.isin(tags, list(TRANSFER)) if transfer else np.ones(len(y), dtype=bool)
    dates = sorted(set(tags[target]))
    folds = []
    for d in dates:
        train = tags != d
        if by_wearer and d in ("15_078a", "15_085a"):
            train = ~np.isin(tags, ["15_078a", "15_085a"])
        folds.append((train, tags == d))
    if not dates or any(not train.any() for train, _ in folds):
        print("insufficient dates")
        return
    base = np.zeros_like(y)
    for train, test in folds:
        base[test] = predict(x, y, train, test)[0]
    err = (y - base) ** 2

    def score(changes):
        full = np.column_stack((x, changes))
        pred = np.zeros_like(y)
        for train, test in folds:
            pred[test] = predict(full, y, train, test)[0]
        gain = err - (y - pred) ** 2
        return pred, gain, np.array([gain[test].mean() for _, test in folds])

    pred, gain, daily = score(cue)
    mse = np.mean([err[test].mean() for _, test in folds])
    print(f"n={target.sum()} dates={len(dates)} baseline={mse:.8f} cue={mse-daily.mean():.8f}"
          f" gain={daily.mean():+.8f} ({100*daily.mean()/mse:+.3f}%)")
    if view != "main" or not details:
        return
    fit = ~target if transfer else target
    slope = predict(np.column_stack((x, cue)), y, fit, target)[1]
    print(f"full training slope per SD={slope:+.8f}")
    used = {n for i in np.flatnonzero(target) for n in (rows[i].prev, rows[i].row)}
    print(f"distinct openings={len(used)}")
    for d, (train, test), g in zip(dates, folds, daily):
        print(d, f"n={test.sum()} wins={(gain[test] > 0).sum()} losses={(gain[test] < 0).sum()}"
              f" base={err[test].mean():.8f} cue={err[test].mean()-g:.8f} gain={g:+.8f}")
    if not transfer:
        flips = [np.dot(s, daily) for s in product([-1, 1], repeat=len(dates))]
        print(f"sign flips >= observed: {sum(v >= daily.sum()-1e-12 for v in flips)}/{len(flips)}")
    groups = defaultdict(list)
    for i, e in enumerate(rows):
        if target[i]:
            groups[e.tag, e.rec].append(i)
    blocks = [ids for ids in groups.values() if len(ids) > 1]
    print(f"recordings={len(groups)} movable={sum(map(len, blocks))}")
    rng = np.random.default_rng(17)
    null = []
    for _ in range(999):
        rotated = cue.copy()
        for ids in blocks:
            rotated[ids] = np.roll(cue[ids], rng.integers(len(ids)))
        null.append(score(rotated)[2].mean())
    tail = 1 + sum(g >= daily.mean() - 1e-12 for g in null)
    print(f"rotation mean gain={np.mean(null):+.8f} add-one tail={tail}/1000")
    if transfer:
        exact_transfer(rows, y, target, cue, slope, pred, gain)
    if details == "all":
        print("tag,prev,row,tick,angle_deg,baseline_log,cue_log,baseline_loss,cue_loss,gain,"
              "role_switch,change_ms,prior5_deg,prior1_deg")
        for i in np.flatnonzero(target):
            e = rows[i]
            print(f"{e.tag},{e.prev},{e.row},{e.tick},{np.expm1(y[i]):.6f},{base[i]:.8f},"
                  f"{pred[i]:.8f},{err[i]:.8f},{err[i]-gain[i]:.8f},{gain[i]:+.8f},"
                  f"{int(not e.same)},{e.cue:.7f},{x[i,2]:.6f},{x[i,0]:.6f}")


def score_pairs(development, pairs, view):
    """Hold the whole recording date out, including both wearers."""
    daily = []
    for date in sorted({a.tag[:-1] for a, b in pairs}):
        train = [e for e in development if e.tag[:-1] != date and view in e.views]
        test = [e for a, b in pairs if a.tag[:-1] == date for e in (a, b)]
        rows = train + test
        x, y = zip(*(e.views[view] for e in rows))
        x, y = np.array(x), np.array(y)
        cue = np.array([e.cue for e in rows])
        fit = np.arange(len(rows)) < len(train)
        base = predict(x, y, fit, ~fit)[0]
        own = predict(np.column_stack((x, cue)), y, fit, ~fit)[0]
        cue[~fit] = cue[~fit].reshape(-1, 2)[:, ::-1].ravel()
        swap = predict(np.column_stack((x, cue)), y, fit, ~fit)[0]
        # Subtract tag B's residual from A's for the very same calls.
        errors = (y[~fit] - np.stack([base, own, swap])).reshape(3, -1, 2)
        gap = errors[:, :, 0] - errors[:, :, 1]
        daily.append((gap**2).mean(axis=1))
        contrast = np.array([round(e.cue, 7) for e in test]).reshape(-1, 2)
        signs = (contrast[:, 0]-contrast[:, 1]) * gap[0]
        print(view, date, len(test)//2, "baseline / own / swapped", daily[-1].round(8),
              "larger residual / tie / smaller", *(int((np.sign(signs) == s).sum())
                                                       for s in (1, 0, -1)))
        for i, e in enumerate(test[::2]):
            print(view, e.row, test[2*i+1].row, "residual differences", gap[:, i].round(8))
    if daily:
        print(view, "date mean", np.mean(daily, axis=0).round(8))
        if len(daily) > 1:
            for i in range(len(daily)):
                print("omit date", i+1, np.delete(daily, i, axis=0).mean(axis=0).round(8))


def paired(root, path):
    """Retrospective subset of separately issued decisions, from pulse_views.py."""
    extra = {"14_119b": 31620, "15_078b": None, "15_078c": None, "15_090b": 32485}
    development = select(root, DEVELOPMENT)
    issued = {(e.prev, e.row): e for e in development + select(root, extra)}
    tags = DEVELOPMENT | extra
    calls = {c.row: (tag, c) for tag, group in annotations(root, tags).items() for c in group}
    values = {}

    def angles(row):
        tag, call = calls[row]
        if tag not in values:
            values[tag] = sensors(root, tag, tags[tag])
        t = ceil(10 * (call.clicks[2] + .020 - EPS))
        b = ceil(10 * (call.start - EPS)) - 1
        if b < 199 or t+50 >= len(values[tag]) or not np.isfinite(values[tag][b-199:t+51]).all():
            return "missing"
        x, y = motion(values[tag], t, b)
        return f"{tag} {row} {x[2]:.4f} {np.expm1(y):.4f}"

    pairs, counts = [], Counter()
    with path.open() as stream:
        for r in csv.reader(stream):
            if len(r) != 10 or r[0] == "tag1" or "1" in r[6].split("/"):
                continue
            u, w, v, z = map(int, r[2:6])
            a, b = issued.get((u, w)), issued.get((v, z))
            counts[(bool(a), bool(b))] += 1
            if a and b:
                assert a.tag[:-1] == b.tag[:-1] and a.tag != b.tag
                pairs.append((a, b))
            lo, hi = sorted(abs(float(d)) for d in r[7:9])
            if lo <= .15 and hi >= .25:
                print("buffered, row before after", angles(w), angles(z), "scored", bool(a and b))
    print("Eligible (first, second)", dict(counts))
    if counts.total() != 68:
        raise ValueError("Supply complete output of pulse_views.py on the pinned inputs")
    for view in ("main", "pre"):
        score_pairs(development, pairs, view)


def run(root, transfer, details, audit):
    tags = DEVELOPMENT | TRANSFER if transfer else DEVELOPMENT
    events = select(root, tags)
    print("Transfer" if transfer else "Development")
    evaluate(events, transfer, details="all" if details else "summary")
    for view in ("pre", "-1s", "+1s"):
        print(view, end=" ")
        evaluate(events, transfer, view)
    print("same role", end=" ")
    evaluate([e for e in events if e.same], transfer)
    if not transfer:
        if audit:
            print("hold out repeated wearer", end=" ")
            evaluate(events, False, by_wearer=True)
            print("S01 agreement", end=" ")
            evaluate(agree_with_dialogues(events, root), False)
        for code in DEVELOPMENT:
            print("omit", code, end=" ")
            evaluate([e for e in events if e.tag != code], False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="external input directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--transfer", action="store_true", help="score 12 April 2016")
    mode.add_argument("--paired", type=Path, help="check two wearers using pulse_views.py output")
    parser.add_argument("--details", action="store_true", help="print all primary forecasts")
    parser.add_argument("--audit", action="store_true", help="development checks requiring S01")
    args = parser.parse_args()
    if args.paired:
        paired(args.root, args.paired)
    else:
        run(args.root, args.transfer, args.details, args.audit)
