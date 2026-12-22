"""Change the endpoint, keeping the recorded-pause forecasts from buzz_clock_scores."""
import argparse
import csv
import hashlib
import io
import runpy
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import chain
from pathlib import Path
from typing import NamedTuple

import numpy as np

replay = runpy.run_path(str(Path(__file__).with_name("buzz_clock_scores.py")))
SEARCH = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
JOINT = {"182": (62236000, 108052000), "186": (83333000, 128792000)}
STATUS = ("early", "late", "unmatched", "quality", "tie", "other")
KNOWN = {"early": 1, "late": 0}


class Event(NamedTuple):
    start: int
    end: int
    line: str
    label: str
    clicks: int


class Link(NamedTuple):
    status: str
    empty: bool
    mark: str = "-"
    delay: int = -1
    finish: int = -1


def millis(x):
    return round(Decimal(x)*1000)


def follow(seq, start, end):
    empty = any(e.start == e.end == end and e.label == "RC" for e in seq)
    if sum(e.label == "BUZZ" and e.start == start and e.end == end for e in seq) != 1:
        return Link("unmatched", empty)
    if any(e.start < end < e.end for e in seq):
        return Link("crossing", empty)
    items = (e for e in seq if e.start >= end and e.end > e.start)
    first, second = next(items, None), next(items, None)
    if first is None:
        return Link("absent", empty)
    delay = first.start-end
    if second and second.start == first.start:
        return Link("tie", empty)
    if first.label != "RC":
        status = "other"
    elif first.clicks < 5 or 200*first.clicks > first.end-first.start:
        status = "quality"
    else:
        status = "early" if delay < 2000 else "late"
    return Link(status, empty, first.line, delay, first.end)


def audit(archive, search, details):
    data = search.read_bytes()
    if hashlib.sha256(data).hexdigest() != SEARCH:
        raise ValueError("Check S299R checksum")
    if hashlib.sha256(archive.read_bytes()).hexdigest() != replay["order"]["SHA"]:
        raise ValueError("Check S101B checksum")
    tags = defaultdict(list)
    for r in csv.DictReader(io.StringIO(data.decode())):
        s = millis(r["sfromtot"])
        tags[r["ind"]].append(Event(s, s+millis(r["duration"]), r[""], r["label"], int(r["ClickN"])))
    for seq in tags.values():
        seq.sort(key=lambda e: e.start)
    links, counts, waits = {}, Counter(), []
    with zipfile.ZipFile(archive) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f)):
            tag, key = r["ind"], r[""]
            if tag not in tags:
                continue
            start = millis(r["sfromtot"])
            end = start+millis(r["duration"])
            item = follow(tags[tag], start, end)
            if key in links:
                raise ValueError("Nonunique S101B key")
            links[key] = item
            p = millis(r["pausedurl"])
            group = "zero" if not p else "short" if p < 2000 else "long"
            counts[group, item.status] += 1
            if not p and item.status == "late":
                waits.append(item.delay)
                edge = [e for e in tags[tag] if e.start == end and e.label == "RC"]
                if not edge or any(e.end != end or e.clicks for e in edge):
                    raise ValueError("Unexpected zero-pause boundary")
            if details:
                print("link", key, p, item.status, int(item.empty), item.mark, item.delay, item.finish)
    totals = [[counts[g, s] for s in STATUS] for g in ("zero", "short", "long")]
    if (len(tags) != 15 or len(links) != 1954 or totals != [
            [313, 67, 38, 752, 3, 3], [6, 0, 1, 6, 1, 1], [0, 669, 47, 44, 3, 0]]
            or (min(waits), max(waits), sum(w > 2200 for w in waits)) != (2000, 15200, 65)):
        raise ValueError("Check #312 archive classification")
    print("archive", len(tags), len(links), *chain.from_iterable(totals))
    return links


def predict(rows, models):
    h, c = (np.clip(model(rows), 0, 1) for model in models)
    signs = np.array([r.cue for r in rows])
    return np.clip(np.column_stack([h, c, c+.05*signs, c+.05]), 0, 1)


def fmt(values):
    return " ".join(f"{n:.10f}" for n in values)


def report(label, rows, pred, target, details):
    # Unknown is -1. Give each represented wearer equal total weight.
    use = [i for i, t in enumerate(target) if t >= 0]
    sizes = Counter(rows[i].b.tag for i in use)
    if not use:
        print("empty", label)
        return
    w = replay["weights"]([rows[i] for i in use])
    loss = w @ (pred[use]-target[use, None])**2
    supported = (len(use) >= 20 and len(sizes) == 2 and min(sizes.values()) >= 5
                 and len(set(target[use])) == 2)
    print("loss", label, len(use), sum(target[use]), int(supported), fmt(loss),
          fmt(loss[[3, 1, 0]]-loss[2]))
    if details:
        for tag in sorted(sizes):
            ids = [i for i in use if rows[i].b.tag == tag]
            means = ((pred[ids]-target[ids, None])**2).mean(0)
            print("wearer", label, tag, len(ids), sum(target[ids]), fmt(means))


def bounds(label, rows, target, p, q, details, old=None):
    # For each B evaluate both labels, including in the difference of two clock gains.
    # A known label contributes the same term at either extreme.
    w = replay["weights"](rows)

    def at(y):
        gain = (p-y)**2-(q-y)**2
        if old is not None:
            gain -= (old[:, 1]-y)**2-(old[:, 2]-y)**2
        return w*gain

    zero, one = (at(np.where(target < 0, y, target)) for y in (0, 1))
    span = one-zero
    # Count material changes only for the sign tally. Extrema use the full values.
    span[np.abs(span) < 1e-12] = 0
    print("bounds", label, len(rows), sum(target < 0),
          fmt([np.minimum(zero, one).sum(), np.maximum(zero, one).sum()]),
          sum(span > 0), sum(span < 0), sum(target < 0)-np.count_nonzero(span))
    if details:
        for i in np.flatnonzero(target < 0):
            print("unknown", label, rows[i].b.key, fmt([zero[i], one[i], span[i]]))


def challenge(day, rows, pred, target):
    """Keep unknowns late. Withdraw information, or omit rows and recompute weights."""
    raised, signed = pred[:, 3], pred[:, 2]
    if np.any(raised < signed):
        raise ValueError("Check clipped forecasts")
    y = (target == 1).astype(int)
    w = replay["weights"](rows)
    gain = (raised-y)**2-(signed-y)**2
    swing = 2*w*(raised-signed)*y
    for kind in ("B", "A"):
        groups = defaultdict(float)
        for r, value in zip(rows, swing):
            groups[r.b.key if kind == "B" else r.a.key] += value
        upper = float(w@gain)
        # Round only the sorting key to break numerical ties reproducibly.
        order = sorted(groups, key=lambda key: (-round(groups[key], 14), key))
        for n, key in enumerate(order, 1):
            if upper >= 0:
                break
            upper += groups[key]
            print("withdraw", day, kind, n, key, fmt([groups[key], upper]))
        if upper < 0:
            raise ValueError("Even all-late labels favor R")
    for a in sorted({r.a.key for r in rows}):
        ids = [i for i, r in enumerate(rows) if r.a.key != a]
        weights = replay["weights"]([rows[i] for i in ids])
        print("drop", day, a, len(ids), fmt([weights@gain[ids]]))


def study(day, both, models, links, origins, details):
    old, new = both
    shared = sorted(old.keys() & new.keys())
    if (len(old), len(new), len(shared)) != {"182": (60, 50, 42), "186": (71, 72, 71)}[day]:
        raise ValueError("Check #153 clock selections")
    rows = list(new.values())
    pred = predict(rows, models)
    observed = np.array([int(r.y) for r in rows])
    edges = iter(map(replay["clock"], replay["BLOCKS"][day].split()))
    blocks = list(zip(edges, edges))
    tab = Counter()
    labels, strict = [], []
    for trial, forecasts in zip(rows, pred):
        b = trial.b
        item = links[b.key]
        start, stop = JOINT[day]
        finish = origins[b.tag]+item.finish
        block_end = next(h for l, h in blocks if l <= b.start < h)
        status = item.status
        if status in KNOWN and (b.start < start or finish > stop):
            status = "coverage"
        y = KNOWN.get(status, -1)
        labels.append(y)
        strict.append(y if finish <= block_end else -1)
        group = "zero" if b.pause == 0 else "short" if b.pause < 2000 else "long"
        tab[group, status, int(item.empty)] += 1
        if details:
            print("case", b.key, trial.a.key, b.pause, status, int(item.empty),
                  item.mark, item.delay, y, strict[-1], fmt(forecasts))
    target, strict = np.array(labels), np.array(strict)
    for fields, n in sorted(tab.items()):
        print("cross", day, *fields, n)
    for label, y in (("pause", observed), ("subset", np.where(target < 0, -1, observed)),
                     ("regular", target), ("strict", strict)):
        report(day+"."+label, rows, pred, y, details)
    for label, y in (("regular", target), ("strict", strict)):
        for m, i in (("R", 3), ("C", 1), ("H", 0)):
            bounds(day+"."+label+"."+m, rows, y, pred[:, i], pred[:, 2], details)
    for donor in sorted({r.a.key for r in rows}):
        keep = np.array([r.a.key != donor for r in rows])
        report(day+".omit."+donor, [r for r in rows if r.a.key != donor], pred[keep], target[keep], False)
    challenge(day, rows, pred, target)

    idx = [i for i, r in enumerate(rows) if r.b.key in old]
    common = [rows[i] for i in idx]
    before = predict([old[r.b.key] for r in common], models)
    after = pred[idx]
    for label, y in (("pause", observed), ("subset", np.where(target < 0, -1, observed)),
                     ("regular", target), ("strict", strict)):
        report(day+".old."+label, common, before, y[idx], False)
        report(day+".new."+label, common, after, y[idx], False)
        if label in ("regular", "strict"):
            for kind, prob in (("old", before), ("new", after), ("change", after)):
                bounds(day+"."+label+"."+kind, common, y[idx], prob[:, 1], prob[:, 2],
                       details, before if kind == "change" else None)
    if details:
        for r, v in zip(common, before):
            print("prior", r.b.key, old[r.b.key].a.key, fmt(v))


def main(args):
    links = audit(args.archive, args.search, args.details)
    starts = replay["origins"](args.minutes)
    tags = [replay["marks"](args.archive, s) for s in starts]
    select = replay["select"]
    train = list(select(tags[1], "199", 153, 0, "train", False)[0].values())
    if len(train) != 251:
        raise ValueError("Check training count")
    models = [replay["fit"](train, full) for full in (False, True)]
    for d in JOINT:
        both = [select(t, d, 153, 0, d+"."+str(i), False)[0] for i, t in enumerate(tags)]
        study(d, both, models, links, starts[1], args.details)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "minutes", "search"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--details", action="store_true")
    main(cli.parse_args())
