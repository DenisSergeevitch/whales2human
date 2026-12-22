"""Who reaches 30 m first? Movement-only extension on five S06/S19A dates.

Use retrospective #244 clocks. Indices refer to original zero-based S06
samples. All times are integer microseconds on the first tag's axis.
"""
import argparse
import csv
import hashlib
import math
import statistics
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

SECOND = 1_000_000
MINUTE = 60 * SECOND
STOP = {"078a": 35600, "090b": 32485, "119a": 33470, "119b": 31620}
PINS = {name: sha for sha, name in (
    row.split() for row in Path(__file__).with_name("first-down.sha256").read_text().splitlines())}


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Wrong input {name}")
    return path


def align(root):
    """Recreate #244's densest 3 s band from all same-day views."""
    tags = defaultdict(list)
    with checked(root, "S19A/retag.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            n = int(float(r["nClicks"]))
            gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, min(n, 41)))
            tags[r["Tag"][2:]].append((float(r["TsTo"]), n, gaps))
    # Ordinal days within this pinned set uniquely determine the year.
    for a, b in combinations(sorted(tags), 2):
        if a[:3] != b[:3]:
            continue
        offsets = sorted(y-x for (x, n, u), (y, m, v) in product(tags[a], tags[b])
                         if n == m and n >= 3 and all(abs(i-j) <= .002 for i, j in zip(u, v)))
        lo, best = 0, []
        for hi, t in enumerate(offsets):
            while t-offsets[lo] > 3:
                lo += 1
            if hi-lo+1 > len(best):
                best = offsets[lo:hi+1]
        offset = round(statistics.median(best)*SECOND) if len(best) >= 5 else None
        print("clock", a, b, len(best), offset)
        if offset is not None:
            yield a, b, offset


def read(root, tag):
    name, = [k for k in PINS if f"_{tag}prh" in k]
    m = loadmat(checked(root, name), variable_names=["p", "fs"], squeeze_me=True)
    fs = float(m["fs"])
    if fs != (12.5 if tag == "133b" else 10):
        raise ValueError(tag)
    p = m["p"]
    limit = min(len(p), int(STOP[tag]*fs)) if tag in STOP else len(p)
    return p[:limit-int(30*fs)], round(SECOND/fs)


class View(NamedTuple):
    time: np.ndarray
    depth: np.ndarray
    index: np.ndarray


def view(raw, offset, minute):
    p, step = raw
    if minute:
        # At t=0,60,... on A, take the last available sample on each tag.
        grid = np.arange(0, (len(p)-1)*step-offset+1, MINUTE)
        idx = (grid+offset)//step
        idx = idx[idx >= 0]
    else:
        idx = np.arange(len(p))
    return View(idx*step-offset, p[idx], idx)


def dives(v, cutoff):
    """Only complete returns. Each departure is the first sample deeper than the cutoff."""
    ok = np.isfinite(v.depth)
    shallow = ok & (v.depth <= cutoff)
    starts = np.flatnonzero(shallow & ~np.r_[False, shallow[:-1]])
    ends = np.flatnonzero(shallow & ~np.r_[shallow[1:], False])+1
    for down, up in zip(ends, starts[1:]):
        if ok[down:up].all() and (v.depth[down:up] >= 100).any():
            yield int(down), int(up)


def pairs(views, cutoff, minute=False):
    active, used = [], set()
    for left, right in product(*(list(dives(v, cutoff)) for v in views)):
        now = max(v.time[up] for v, (_, up) in zip(views, (left, right)))
        if minute:
            now = -(-now//MINUTE)*MINUTE  # Both latest samples at a common grid decision.
        active.append((now, left, right))
    for now, left, right in sorted(active):
        latest = [int(np.searchsorted(v.time, now, side="right"))-1 for v in views]
        if minute and views[0].time[latest[0]] != now:
            continue
        key = {(0, left[1]), (1, right[1])}
        if all(now-v.time[j] < MINUTE and np.isfinite(v.depth[up:j+1]).all()
               and (v.depth[up:j+1] <= cutoff).all()
               for v, (_, up), j in zip(views, (left, right), latest)):
            if key & used:
                print("skipped reuse", now, [int(v.index[i]) for v, (_, i) in zip(views, (left, right))])
                continue
            used.update(key)
            yield now, [(down, up, j) for (down, up), j in zip((left, right), latest)]


def utility(v, now, i):
    down, up, last = i
    return ((now-v.time[up])/(5*MINUTE) - (v.time[up]-v.time[down])/(40*MINUTE)
            + v.depth[last]/10)


def hit(v, now, i):
    j = i[2]+1
    stop = np.searchsorted(v.time, now+15*MINUTE, side="right")
    block = v.depth[j:stop]
    event = np.flatnonzero((block >= 30) | ~np.isfinite(block))
    if not len(event):
        return -1, "short" if v.time[-1] < now+15*MINUTE else "no-hit"
    k = int(j+event[0])
    if not np.isfinite(v.depth[k]):
        return -1, "gap"
    return k, "early-left" if v.time[k-1] < now else "ok"


def case(views, now, indices):
    a, b = [utility(v, now, i) for v, i in zip(views, indices)]
    p = 1/(1+math.exp(b-a))
    age = max(now-v.time[i[2]] for v, i in zip(views, indices))
    hits = [hit(v, now, i) for v, i in zip(views, indices)]
    verdict = "/".join(flag for _, flag in hits)
    loss = None
    if verdict == "ok/ok":
        (la, ra), (lb, rb) = [v.time[k-1:k+1] for v, (k, _) in zip(views, hits)]
        verdict = "A" if ra <= lb else "B" if rb <= la else "overlap"
        if verdict != "overlap":
            loss = (p-int(verdict == "A"))**2
    result = [now, age, f"{p:.10f}", verdict, "-" if loss is None else f"{loss:.10f}"]
    for v, idx, (k, _) in zip(views, indices, hits):
        result.extend(v.index[j] for j in idx)
        result.extend((v.index[k-1], v.index[k]) if k >= 0 else ("-", "-"))
    return result, loss


def show(label, losses):
    if not losses:
        print("score", label, 0)
        return
    mean = statistics.mean(losses)
    deleted = [statistics.mean(losses[:i]+losses[i+1:]) for i in range(len(losses))] if len(losses)>1 else []
    limits = f"{min(deleted):.8f} {max(deleted):.8f}" if deleted else "- -"
    print("score", label, len(losses), f"{mean:.8f} chance=0.25", limits)


def run(root, writer):
    cohorts = defaultdict(list)
    retained, delays = [], []
    for a, b, offset in align(root):
        raw = read(root, a), read(root, b)
        for tag, (p, step) in zip((a, b), raw):
            print("samples", tag, 0, len(p)-1, step)
        matches = defaultdict(dict)
        for shift, minute in [(0, False), (-1, False), (1, False), (0, True)]:
            views = view(raw[0], 0, minute), view(raw[1], offset+shift*SECOND, minute)
            for cutoff in (10, 5, 20):
                mode = "grid" if minute else f"native{shift:+d}"
                label = f"{a}/{b} {mode} {cutoff}"
                losses, flags = [], Counter()
                kept = []
                for now, idx in pairs(views, cutoff, minute):
                    result, loss = case(views, now, idx)
                    flags[result[3]] += 1
                    if shift == 0:
                        # Same pair of dives if both had the same last deep sample
                        # before the respective first shallow reading.
                        key = tuple(int(np.flatnonzero(p[:v.index[j[1]]] >= 100)[-1])
                                    for v, (p, _), j in zip(views, raw, idx))
                        if minute:
                            old, then, prev_loss = matches[cutoff].get(key, ("-", None, None))
                            print("matched", label, old, result[3])
                            # Follow-up on exactly those dives with two determined orders.
                            if cutoff == 10 and then is not None:
                                delays.append(int(now-then))
                                if loss is not None and prev_loss is not None:
                                    kept.append(prev_loss)
                        else:
                            matches[cutoff][key] = result[3], now, loss
                    if loss is not None:
                        losses.append(loss)
                    if result[1] > 30*SECOND:
                        raise ValueError("Age guard needs a separate summary")
                    if writer:
                        writer.writerow([a, b, mode, cutoff, *result])
                print("orders", label, dict(flags))
                show(label, losses)
                if kept:
                    retained.append(statistics.mean(kept))
                if losses:
                    cohorts[mode, cutoff].append(statistics.mean(losses))
    if delays:
        print("matched decisions (10 m), grid delay range in us", len(delays), min(delays), max(delays))
    show("native on grid-retained, equal-days 10", retained)
    for (mode, cutoff), scores in sorted(cohorts.items()):
        show(f"equal-days {mode} {cutoff}", scores)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    ap.add_argument("--details", type=Path, help="Write every prediction and zero-based indices")
    args = ap.parse_args()
    if args.details:
        with args.details.open("x", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow("A B mode m t_us age_us prob_A order loss downA upA lastA leftA rightA downB upB lastB leftB rightB".split())
            run(args.data, writer)
    else:
        run(args.data, None)
