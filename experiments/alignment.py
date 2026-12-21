"""Do two wearers point more nearly the same way after a paired opening?

See alignment-plan.md. Each paired opening is ONE forecast, on local tag clocks.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, combinations, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
         "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
         "090": "2015-03-31"}
STRESS = {"091": "2015-04-01"}
RELEASE = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}
TOL = Decimal(".002")


def checked(root, name, inventory="inputs.sha256"):
    path = root / name
    manifest = Path(__file__).with_name(inventory).read_text()
    hashes = {f: h for h, f in map(str.split, manifest.splitlines())}
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected version of {name}")
    return path


@dataclass
class Opening:
    tag: str
    row: int
    focal: bool
    gaps: list
    clicks: list

    @property
    def fifth(self):
        return self.clicks[4]


def links(root, dates):
    calls, marks = defaultdict(list), defaultdict(list)
    with checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in dates:
                continue
            gaps = [Decimal(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            clicks = list(accumulate(gaps, initial=Decimal(r["TsTo"])))
            c = Opening(tag, row, r["Whale"] == "1", gaps[:4], clicks[:5])
            calls[tag].append(c)
            marks[tag].extend((t, row) for t in clicks)

    eligible = {tag: [c for c in group if len(c.gaps) == 4
                      and min(c.gaps) >= Decimal(".015") and sum(c.gaps) <= 2]
                for tag, group in calls.items()}
    print("Series, clicks, eligible:", sum(map(len, calls.values())),
          sum(map(len, marks.values())), sum(map(len, eligible.values())))
    anchored = []
    for a, b in combinations(sorted(calls), 2):
        if a[:3] != b[:3]:
            continue
        bins = defaultdict(list)
        for x, y in product(eligible[a], eligible[b]):
            if all(abs(i-j) < TOL for i, j in zip(x.gaps, y.gaps)):
                bins[round(y.clicks[0] - x.clicks[0])].append((x, y))
        modes = sorted(bins, key=lambda k: -len(bins[k]))
        count = sum(map(len, bins.values()))
        if not modes or len(bins[modes[0]]) < 5 or (
                len(modes) > 1 and len(bins[modes[0]]) == len(bins[modes[1]])):
            print(a, b, count, "no anchor")
            continue
        mode = modes[0]
        decoys = sum(len(bins.get(mode+k, [])) for k in range(-10, 11) if k)
        print(a, b, count, "offset", mode, "anchored", len(bins[mode]), "decoys", decoys)
        anchored.extend(bins[mode])

    def conflict(c):
        return any(row != c.row and t <= c.fifth and any(abs(t-u) <= TOL for u in c.clicks)
                   for t, row in marks[c.tag])

    repeats = Counter(c.row for pair in anchored for c in pair)
    audit, pairs = Counter(), []
    for x, y in anchored:
        if repeats[x.row] > 1 or repeats[y.row] > 1:
            audit["ambiguous"] += 1
        elif x.focal == y.focal:
            audit["both" if x.focal else "neither"] += 1
        elif conflict(x) or conflict(y):
            audit["collision"] += 1
        else:
            pairs.append((x, y) if x.focal else (y, x))
    print("Link exclusions:", dict(audit), "directed:", len(pairs))
    return calls, pairs


def sensors(root, tag, day):
    name = f"S06/sw{day[2:4]}_{tag}prh10.mat"
    inventory = "recipient-pace.sha256" if tag[:3] in STRESS else "inputs.sha256"
    m = loadmat(checked(root, name, inventory),
                variable_names=["fs", "pitch", "head", "p"], squeeze_me=True)
    end = (RELEASE[tag]-30)*10 if tag in RELEASE else None
    p, h, d = (m[k][:end] for k in ("pitch", "head", "p"))
    if m["fs"] != 10 or d.ndim != 1 or not np.isfinite([p, h, d]).all():
        raise ValueError(f"Check trace on {tag}")
    v = np.column_stack((np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)))
    # A normalized trailing sum avoids the heading discontinuity at +/- pi.
    total = v.cumsum(axis=0)
    total[10:] -= total[:-10].copy()
    return total / np.linalg.norm(total, axis=1)[:, None], np.degrees(p), d


def angle(a, b):
    return np.degrees(np.arccos(np.clip((a*b).sum(axis=-1), -1, 1)))


def forecast(a, b, data, calls, shift=0, skew=0, bias=0):
    # First element is now. Each historical outcome ends at least 5 s earlier.
    lags = np.r_[0, 100:1801:50] + 10*shift
    features, axes = [], []
    for c, offset, yaw in ((a, 0, 0), (b, skew, bias)):
        v, p, d = data[c.tag]
        i = int(10*c.fifth) - lags + offset
        old, now, new = v[i-50], v[i], v[i+50]
        starts = np.array([float(r.clicks[0]) for r in calls[c.tag] if r.row != c.row])
        counts = ((starts > i[:, None]/10-10) & (starts <= i[:, None]/10)).sum(axis=1)
        features.extend([d[i]/20, p[i]/15, (d[i]-d[i-50])/2.5, angle(old, now)/10, counts/3])
        vectors = np.array([old, now, new])
        if yaw:
            co, si = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
            vectors = vectors @ [[co, si, 0], [-si, co, 0], [0, 0, 1]]
        axes.append(vectors)

    (a0, a1, a2), (b0, b1, b2) = axes
    gap = angle(a1, b1)
    features.extend([gap/20, (gap-angle(a0, b0))/10])
    x = np.column_stack(features)
    neighbors = 1 + np.argsort(((x[1:] - x[0])**2).sum(axis=1), kind="stable")[:5]
    # Joint closure, listener toward the frozen caller, caller toward frozen listener.
    change = gap[:, None] - np.column_stack([angle(a2, b2), angle(a1, b2), angle(a2, b1)])
    raw = np.median(change[neighbors], axis=0)
    history = np.clip(raw, gap[0]-180, gap[0])
    cue = np.clip(raw + min(5, gap[0]/10), gap[0]-180, gap[0])
    return gap[0], change[0], history, cue


def prior_gap_change(a, b, data):
    # Last 10 Hz tick strictly before click one.
    v, w = [data[c.tag][0] for c in (a, b)]
    i, j = [int(np.ceil(float(10*c.clicks[0]))) - 1 for c in (a, b)]
    return angle(v[i-50], w[j-50]) - angle(v[i], w[j])


def report(label, scores, days, full=False):
    if not scores:
        print(label, "no cases")
        return
    y, base, cue = (np.array([s[k] for s in scores]) for k in (1, 2, 3))
    error = np.array([abs(y), abs(y-base), abs(y-cue)])
    by_day = []
    for day in sorted(set(days)):
        mask = np.array(days) == day
        means = error[:, mask].mean(axis=1)
        by_day.append(means)
        if full:
            print(day, sum(mask), "closer joint/B/A", (y[mask] > 0).sum(axis=0),
                  "joint hold/history/cue", np.round(means[:, 0], 5),
                  "saving joint/B/A", np.round(means[1]-means[2], 5))
    hold, old, new = np.mean(by_day, axis=0)
    print(label, len(y), "history", np.round(old, 5), "cue", np.round(new, 5),
          "saving", np.round(old-new, 5))
    if full:
        gain = error[1] - error[2]
        print("Hold", np.round(hold, 5), "better/worse", (gain > 0).sum(0), (gain < 0).sum(0))
        if len(by_day) > 1:
            g = np.array([m[1, 0]-m[2, 0] for m in by_day])
            flips = [np.mean(g*s) for s in product([-1, 1], repeat=len(g))]
            print("Joint leave-date-out in order", np.round((g.sum()-g)/(len(g)-1), 5),
                  "flips at least as favorable", sum(f >= g.mean()-1e-10 for f in flips), "/", len(flips))


def pulse_check(root, chosen):
    """Retrospective audit. No pulse, focal template or outcome changes the sample."""
    tags = {c.tag for pair in chosen for c in pair}
    marks = defaultdict(list)
    path = checked(root, "dswp-2014-2016-retagged-maor-2025.csv", "paired-opening.sha256")
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"].removeprefix("sw")
            if tag not in tags or int(r["nClicks"]) < 5:
                continue
            gaps = [Decimal(r[f"ICI{k}"] or 0) for k in range(1, 5)]
            pulses = [float(r[f"IPI{k}"] or 0) for k in range(1, 6)]
            valid = [p for p in pulses if 1 <= p <= 7]
            median = np.median(valid) if len(valid) >= 3 else None
            marks[tag].append((row, Decimal(r["TsTo"]), gaps, int(float(r["Focal"])), median))

    def view(c):
        matches = [(n, focal, pulse) for n, t, gaps, focal, pulse in marks[c.tag]
                   if abs(t-c.clicks[0]) <= TOL and all(abs(g-h) <= TOL for g, h in zip(c.gaps, gaps))]
        if len(matches) != 1 or matches[0][1] != c.focal:
            return None
        row, _, pulse = matches[0]
        refs = [p for n, _, _, focal, p in marks[c.tag] if n != row and focal and p is not None]
        return row, pulse, np.median(refs) if len(refs) >= 10 else None

    for a, b in chosen:
        left, right = view(a), view(b)
        if not left or not right:
            yield "unmatched", ()
            continue
        i, x, ca = left
        j, y, cb = right
        if None in (x, y, ca, cb):
            state = "missing"
        elif abs(ca-cb) <= .20:
            state = "indistinct"
        elif max(abs(x-ca), abs(y-ca)) <= .10:
            state = "support"
        else:
            state = "outside"
        yield state, (i, j, x, y, ca, cb)


def diagnostics(root, chosen, days, scores, data, calls, details):
    # Fixed start and fixed end give two ways of measuring B's part.
    # Relative to A's final axis, B's closure equals joint minus A-only.
    changes = []
    for skew, bias in product((-2, 0, 2), (-10, 0, 10)):
        trial = [forecast(a, b, data, calls, skew=skew, bias=bias) for a, b in chosen]
        changes.append([s[1] for s in trial])
        if not skew and bias == 10:
            report("B heading +10", trial, days, full=True)
    joint, listener, caller = np.array(changes).T
    bounds = np.column_stack((joint.min(1), joint.max(1), listener.min(1),
                              listener.max(1), (joint-caller).min(1), (joint-caller).max(1)))
    robust = (bounds[:, 0] > 0) & (bounds[:, 3] < 0) & (bounds[:, 5] < 0)
    labels = list(pulse_check(root, chosen))
    print("Pulse audit:", dict(Counter(s for s, _ in labels)))
    supported = np.array([s == "support" for s, _ in labels])
    for day in sorted(set(days)):
        idx = np.array(days) == day
        closer = idx & (joint[:, 4] > 0)
        print(day, "closer / B away / robust / also pulse support",
              sum(closer), sum(closer & (listener[:, 4] < 0)), sum(idx & robust),
              sum(idx & robust & supported))
    if details:
        print("audit A B robust joint_min/max B_start_min/max B_end_min/max status S19A_rows pulses refs")
        for (a, b), ok, values, (label, info) in zip(chosen, robust, bounds, labels):
            print("audit", a.row, b.row, int(ok), *(f"{v:.6f}" for v in values), label,
                  *info[:2], *("NA" if v is None else f"{v:.6f}" for v in info[2:]))
    hold = [(g, y, np.zeros(3), np.full(3, min(5, g/10))) for g, y, _, _ in scores]
    report("Adjusting persistence", hold, days)


def main(root, dates, details, audit_roles):
    calls, pairs = links(root, dates)
    tags = {c.tag for pair in pairs for c in pair}
    data = {tag: sensors(root, tag, dates[tag[:3]]) for tag in tags}
    chosen, resume, audit = [], defaultdict(int), Counter()
    # Process each dyad in the clock order of its alphabetically first tag.
    for pair in sorted(pairs, key=lambda p: min(p, key=lambda c: c.tag).fifth):
        if any(int(10*c.fifth) < 2220 for c in pair):
            audit["history"] += 1
        elif any(int(10*c.fifth)+60 >= len(data[c.tag][0]) for c in pair):
            audit["followup"] += 1
        elif any(c.fifth < resume[c.tag] for c in pair):
            audit["overlap"] += 1
        else:
            chosen.append(pair)
            for c in pair:
                resume[c.tag] = c.fifth + 5
    print("Window exclusions:", dict(audit))
    days = [dates[a.tag[:3]] for a, b in chosen]
    scores = [forecast(a, b, data, calls) for a, b in chosen]
    prior = [prior_gap_change(a, b, data) for a, b in chosen]
    if details:
        print("date A row B row gap prior | joint,B,A: actual history cue abs_history abs_cue")
        for day, (a, b), (gap, y, base, cue), early in zip(days, chosen, scores, prior):
            values = np.r_[gap, early, y, base, cue, abs(y-base), abs(y-cue)]
            print(day, a.tag, a.row, b.tag, b.row, *(f"{v:.6f}" for v in values))
    report("Original", scores, days, full=True)
    report("No previous closure", [s for s, p in zip(scores, prior) if p <= 0],
           [d for d, p in zip(days, prior) if p <= 0])
    for shift in (10, 15, 20, 25, 30):
        report(f"Earlier {shift}s", [forecast(a, b, data, calls, shift) for a, b in chosen], days)
    for k in (-1, 1):
        for options in (dict(skew=k*2), dict(bias=k*10)):
            report(str(options), [forecast(a, b, data, calls, **options) for a, b in chosen], days)
    if audit_roles:
        closer = np.array([y[0] > 0 for _, y, _, _ in scores])
        print("Closer / already closing / B away", sum(closer),
              sum(closer & (np.array(prior) > 0)),
              sum(closer & np.array([y[1] < 0 for _, y, _, _ in scores])))
        diagnostics(root, chosen, days, scores, data, calls, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--details", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stress", action="store_true", help="only the spent 1 April 2015 date")
    mode.add_argument("--audit", action="store_true", help="extra checks on development dates")
    args = parser.parse_args()
    main(args.inputs, STRESS if args.stress else DATES, args.details, args.audit)
