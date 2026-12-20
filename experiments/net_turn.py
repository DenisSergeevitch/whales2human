"""T-60. Does a change inside incoming clicks predict a larger net turn?

See net-turn-plan.md for the original rule and the order of the checks.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from math import ceil, degrees
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat

# One recorder per date. Two March deployments share a named wearer.
DATES = {"sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
         "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
         "sw090a": "2015-03-31", "sw103a": "2016-04-12"}
TRANSFER = "sw103a"
RELEASE = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470,
           "sw061b": 26830, "sw078a": 35600, "sw085a": 34260}
TOL = Decimal(".002")
STEP = Decimal(".20")


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {path: h for h, path in (line.split() for line in manifest.read_text().splitlines())}
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
        raise ValueError(f"Unexpected input: {name}")
    return path


@dataclass
class Call:
    row: int
    role: int
    start: Decimal
    gaps: tuple
    pulse: tuple
    marks: tuple

    @property
    def stable(self):
        return (min(self.gaps) > 0 and 1 <= min(self.pulse)
                and max(self.pulse) <= 7 and max(self.pulse) - min(self.pulse) <= STEP)

    def similar(self, other):
        return all(abs(a - b) <= TOL for a, b in zip(self.gaps, other.gaps))


def read_calls(root, tags):
    calls = defaultdict(list)
    dates = {t[:5] for t in tags}
    path = checked(root, "retagged/dswp-2014-2016-retagged-maor-2025.csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"]
            if tag[:5] not in dates:
                continue
            role = int(r["Whale"])
            if not (role == 1 and float(r["Focal"]) == 1 and int(r["IDN"]) > 0 or
                    role > 1 and float(r["Focal"]) == 0 and int(r["IDN"]) == 0):
                raise ValueError(f"Check role on row {row}")
            start = Decimal(r["TsTo"])
            pulse = tuple(Decimal(r[f"IPI{i}"]) for i in range(1, 4))
            # Reconstruct only the positive prefix available for competing marks.
            gaps = []
            for i in range(1, 41):
                gap = Decimal(r[f"ICI{i}"])
                if gap <= 0:
                    break
                gaps.append(gap)
            marks = tuple(accumulate(gaps, initial=start))
            opening = tuple((gaps + [0, 0])[:2])
            calls[tag].append(Call(row, role, start, opening, pulse, marks))
    return calls


def conflict(call, nearby, issue):
    for other in nearby:
        if other is call:
            continue
        if (abs(call.start - other.start) <= 1 and len(other.marks) >= 3
                and other.marks[2] <= issue and call.similar(other)):
            return True
        if any(abs(x - y) <= TOL for x in call.marks[:3] for y in other.marks if y <= issue):
            return True
    return False


def sensors(root, tag):
    name = f"S06/sw{DATES[tag][2:4]}_{tag[2:]}prh10.mat"
    data = loadmat(checked(root, name), squeeze_me=True,
                   variable_names=["fs", "p", "pitch", "head"])
    if data["fs"] != 10:
        raise ValueError(f"Wrong sampling rate: {tag}")
    series = np.column_stack([data[k] for k in ("p", "pitch", "head")])
    if tag in RELEASE:
        series = series[:10 * (RELEASE[tag] - 30)]
    depth, pitch, head = series.T
    axis = np.column_stack([np.cos(pitch) * np.cos(head),
                            np.cos(pitch) * np.sin(head), np.sin(pitch)])

    def turn(i, j):
        u, v = axis[i], axis[j]
        return degrees(np.arctan2(np.linalg.norm(np.cross(u, v)), u @ v))

    return series, turn


@dataclass
class Event:
    tag: str
    old: int
    row: int
    tick: int
    changed: int
    prior: float
    suspect: bool
    features: list  # movement, counts, lag, role switch, then four opening gaps
    angle: float


def select(root, tag, calls):
    series, turn = sensors(root, tag)
    here = sorted(calls[tag], key=lambda c: (c.start, c.row))
    other_tags = [c for t in calls if t != tag and t[:5] == tag[:5] for c in calls[t]]
    incoming = [c for c in here if c.role > 1]
    rejected = Counter(first=1)
    candidates = []
    for a, b in zip(incoming, incoming[1:]):
        lag = b.start - a.start
        if not 1 <= lag <= 15:
            rejected["lag"] += 1
        elif not a.stable or not b.stable:
            rejected["triplets"] += 1
        elif a.marks[2] >= b.start:
            rejected["overlap"] += 1
        else:
            candidates.append((ceil(b.marks[2] * 10) + 1, a, b))

    events = []
    for i, a, b in sorted(candidates, key=lambda pair: (pair[0], pair[2].row)):
        issue = Decimal(i) / 10
        nearby = [c for c in here if c.start <= issue and c.marks[-1] >= a.start - 1]
        if conflict(a, nearby, issue) or conflict(b, nearby, issue):
            rejected["competing"] += 1
            continue
        j = ceil(b.start * 10) - 1
        if (min(i - 60, j - 30) < 0 or i + 30 >= len(series)
                or not np.isfinite(series[min(i - 60, j - 30):i + 31]).all()):
            rejected["coverage"] += 1
            continue
        if events and i - events[-1].tick < 30:
            rejected["spacing"] += 1
            continue
        active = [c for c in here if issue - 15 < c.start <= issue]
        depth, pitch, _ = series[i]
        features = [turn(i - k, i) for k in (10, 30, 60)] + [
            pitch, depth, depth - series[i - 30, 0],
            sum(c.role == 1 for c in active), sum(c.role > 1 for c in active),
            b.start - a.start, a.role != b.role, *a.gaps, *b.gaps]
        changed = abs(median(b.pulse) - median(a.pulse)) >= STEP
        suspect = any(a.similar(c) or b.similar(c) for c in other_tags)
        events.append(Event(tag, a.row, b.row, i, int(changed), turn(j - 30, j), suspect,
                            features, turn(i, i + 30)))
    print(DATES[tag], tag, "rows", len(here), "incoming", len(incoming),
          "excluded", dict(rejected), "scored", len(events))
    assert rejected.total() + len(events) == len(incoming)
    return events


def wearer(tag):
    return "sw078a" if tag == "sw085a" else tag


def runs_of(events):
    runs = []
    for e in events:
        if not runs or e.tag != runs[-1][-1].tag or e.tick - runs[-1][-1].tick > 600:
            runs.append([])
        runs[-1].append(e)
    return runs


def rotate(events):
    return [run[i - 1].changed for run in runs_of(events) for i in range(len(run))]


def fit(x, y, train, test):
    mu, sd = x[train].mean(axis=0), x[train].std(axis=0)
    sd[sd < 1e-12] = 1
    z = (x - mu) / sd
    bias = y[train].mean()
    w = np.linalg.solve(z[train].T @ z[train] + 10 * np.eye(x.shape[1]),
                        z[train].T @ (y[train] - bias))
    return np.clip(bias + z[test] @ w, 0, 180), w[-1] / sd[-1]


def forecast(dev, transfer=None):
    events = dev + (transfer or [])
    x = np.array([e.features for e in events], dtype=float)
    y = np.array([e.angle for e in events])
    cue = np.array([e.changed for e in events])
    models = [x, np.column_stack((x, cue)), np.column_stack((x, rotate(events)))]
    groups = np.array([wearer(e.tag) for e in events])
    train_dev = groups != TRANSFER
    _, slope = fit(models[1], y, train_dev, ~train_dev)
    print(f"Fitted development change (degrees) {slope:+.6f}")
    pred = np.empty((len(events), 3))
    for group in ([TRANSFER] if transfer is not None else sorted(set(groups))):
        test = groups == group
        for k, model in enumerate(models):
            pred[test, k], _ = fit(model, y, ~test, test)
    return pred[len(dev):] if transfer is not None else pred


def score(label, events, pred, detail=False):
    tags = np.array([e.tag for e in events])
    cue = np.array([e.changed for e in events])
    err = (pred - np.array([e.angle for e in events])[:, None]) ** 2
    by_group = defaultdict(float)
    daily = []
    for tag in dict.fromkeys(tags):
        mask = tags == tag
        loss = err[mask].mean(axis=0)
        daily.append(loss)
        by_group[wearer(tag)] += loss[0] - loss[1]
        if detail:
            print(f"{DATES[tag]} changed {cue[mask].sum()}/{mask.sum()} MSE",
                  *(f"{v:.6f}" for v in loss))
    base, pulse, shifted = np.mean(daily, axis=0)
    print(f"{label} changed {cue.sum()}/{len(cue)} MSE {base:.6f} {pulse:.6f} {shifted:.6f}"
          f" gain {100*(1-pulse/base):+.4f}% shifted {100*(1-shifted/base):+.4f}%")
    if detail and len(by_group) > 1:
        gains = list(by_group.values())
        flips = [sum(s*g for s, g in zip(signs, gains))
                 for signs in product((-1, 1), repeat=len(gains))]
        print("Whole-wearer flips at least as favorable",
              f"{sum(x >= sum(gains)-1e-10 for x in flips)}/{len(flips)}")
        print("Wearer groups with both labels",
              sum(len({e.changed for e in events if wearer(e.tag) == w}) == 2 for w in by_group))
    if detail:
        mae = np.mean([np.sqrt(err[tags == t]).mean(axis=0) for t in dict.fromkeys(tags)], axis=0)
        print("Date-mean absolute errors", *(f"{x:.6f}" for x in mae))
        print("Lower / higher / same error", (err[:, 1] < err[:, 0]).sum(),
              (err[:, 1] > err[:, 0]).sum(), (err[:, 1] == err[:, 0]).sum())
        for flag in (0, 1):
            group = [e for e in events if e.changed == flag]
            if group:
                print(f"Change={flag}, mean prior / future degrees",
                      *(f"{mean(getattr(e, k) for e in group):.4f}" for k in ("prior", "angle")))


def influence(events, pred):
    """Post-score sensitivity on the one transfer date. Never change the fitted models."""
    loss = (pred[:, :2] - np.array([e.angle for e in events])[:, None]) ** 2

    def omitted(indices):
        a, b = np.delete(loss, indices, axis=0).mean(axis=0)
        return 100 * (1 - b / a)

    start = 0
    for run in runs_of(events):
        end = start + len(run)
        gain = omitted(slice(start, end))
        print(f"Omit run {run[0].row}-{run[-1].row} ({len(run)}) gain {gain:+.4f}%")
        start = end
    gains = [omitted(i) for i in range(len(events))]
    best = int(np.argmax(gains))
    print(f"Best single omission {events[best].row} gain {gains[best]:+.4f}%")


def report(dev, transfer, show):
    events = dev if transfer is None else transfer
    pred = forecast(dev, transfer)
    print("Distinct openings", len({r for e in events for r in (e.old, e.row)}),
          "runs", len(runs_of(events)))
    score("Development" if transfer is None else "Transfer", events, pred, True)
    print("Labels altered by rotation", sum(e.changed != v for e, v in zip(events, rotate(events))))
    for label, keep in [("Quiet before onset", lambda e: e.prior <= 5),
                        ("No other-tag match", lambda e: not e.suspect),
                        ("All gaps >=20 ms", lambda e: min(e.features[-4:]) >= Decimal(".02")),
                        ("Same role number", lambda e: not e.features[-5])]:
        subset = [e for e in events if keep(e)]
        if subset:
            score(label, subset, pred[[keep(e) for e in events]])
    largest = Counter(e.tag for e in dev).most_common(1)[0][0]
    rest = [e for e in dev if e.tag != largest]
    score(f"Refit without {largest}", rest if transfer is None else events, forecast(rest, transfer))
    if transfer is not None:
        influence(events, pred)
    if show:
        print("tag old row tick change prior_deg other_tag actual base pulse rotation base_SE pulse_SE")
        for e, (base, pulse, rot) in zip(events, pred):
            print(e.tag, e.old, e.row, e.tick, e.changed, f"{e.prior:.6f}", int(e.suspect),
                  *(f"{x:.8f}" for x in (e.angle, base, pulse, rot,
                                         (base - e.angle)**2, (pulse - e.angle)**2)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--events", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    args = parser.parse_args()
    tags = [t for t in DATES if t != TRANSFER or args.transfer]
    calls = read_calls(args.root, tags)
    development = [e for tag in tags if tag != TRANSFER for e in select(args.root, tag, calls)]
    extra = select(args.root, TRANSFER, calls) if args.transfer else None
    report(development, extra, args.events)
