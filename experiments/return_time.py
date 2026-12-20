"""T02: conditional time to the next annotated wearer start. See return-plan.md."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, groupby
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
         "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
         "090": "2015-03-31"}
PRIMARY = "106a 114b 119a 061b 078a 085a 090a".split()
ALTERNATE = "106b 114a 119b 061b 078c 085a 090b".split()
# Seconds, as in dive.py. Leave a 30 s buffer.
FLAGS = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
         "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
MANIFEST = {name: digest for digest, name in
            (line.split() for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}


def check(path, name):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != MANIFEST[name]:
            raise ValueError(f"Wrong release for {name}")


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    t: float
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]


def alike(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x-y) < .002 for x, y in zip(a.gaps, b.gaps))


def read_calls(path):
    check(path, "S01/sperm-whale-dialogues.csv")
    calls = defaultdict(list)
    wearers = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day = r["REC"][2:5]
            if day not in DATES:
                continue
            gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            c = Call(i, r["REC"], int(r["Whale"]), float(r["TsTo"]), gaps)
            calls[c.tag].append(c)
            if c.role == 1:
                wearers[day].append(c)
    disputed = {c.row for group in wearers.values() for a, b in combinations(group, 2)
                if a.tag != b.tag and alike(a, b) for c in (a, b)}
    return calls, disputed


def sensors(folder, tag):
    name = f"sw{DATES[tag[:3]][2:4]}_{tag}prh10.mat"
    check(folder/name, "S06/" + name)
    data = loadmat(folder/name, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    if data["fs"] != 10:
        raise ValueError(name)
    end = (FLAGS[tag]-30)*10 if tag in FLAGS else None
    return data["p"][:end], data["pitch"][:end]


@dataclass
class Event:
    cue: Call
    target: Call
    history: tuple
    fast: bool
    wait: float
    pair: bool
    ambiguous: bool
    x: tuple
    disputed_count: bool


def marks(group):
    """Retrospective sensitivity only. Flag shared clicks and possible delayed copies."""
    marked, echoes = set(), set()
    times = [(t, c.row) for c in group for t in accumulate(c.gaps, initial=c.t)]
    times.sort()
    for (t, i), (u, j) in zip(times, times[1:]):
        if j != i and u-t <= .002:
            marked.update((i, j))
    for a, b in combinations(group, 2):
        if b.t <= a.t + sum(a.gaps) and alike(a, b):
            echoes.update((a.row, b.row))
    return marked, echoes


def extract(calls, disputed, folder, tags, prefix=False):
    events = []
    counts = Counter()
    for tag in tags:
        rows = sorted(calls[tag], key=lambda c: (c.rec, c.t, c.row))
        counts.update(calls=len(rows), clicks=sum(len(c.gaps)+1 for c in rows),
                      disputed=sum(c.row in disputed for c in rows))
        if any(c.role != 1 for c in rows):
            p, pitch = sensors(folder, tag)
        for rec, group in groupby(rows, lambda c: c.rec):
            counts["excerpts"] += 1
            group = list(group)
            shared, echo = marks(group)
            counts.update(shared_marks=len(shared), echo_marks=len(echo))
            used = set()
            own = [c for c in group if c.role == 1]
            for c in group:
                if c.role == 1:
                    continue
                counts["incoming"] += 1
                f = c.t + .5
                before = [a for a in own if a.t < c.t]
                if not c.gaps or c.gaps[0] > .5:
                    counts["no_second"] += 1
                    continue
                if any(c.t <= a.t <= f for a in own):
                    counts["started"] += 1
                    continue
                if len(before) < 2 or c.t-before[-1].t > 16 or before[-1].t-before[-2].t > 16:
                    counts["history"] += 1
                    continue
                a, b = before[-2:]
                if a.row in disputed or b.row in disputed:
                    counts["disputed_history"] += 1
                    continue
                gaps = b.gaps
                if prefix:
                    while gaps and b.t+sum(gaps) > f:
                        gaps = gaps[:-1]
                if b.t+sum(gaps) >= c.t:
                    counts["overlap"] += 1
                    continue
                k = math.floor(10*c.t)
                if k < 50 or k >= len(p) or not np.isfinite([p[k], p[k-50], pitch[k]]).all():
                    counts["sensor"] += 1
                    continue
                if b.row in used:
                    counts["repeat"] += 1
                    continue
                used.add(b.row)
                recent = [r for r in group if c.t-16 <= r.t < c.t]
                n = sum(r.role == 1 for r in recent)
                x = (math.log(b.t-a.t), math.log(f-b.t), sum(gaps), len(gaps)+1,
                     n, len(recent)-n, p[k], (p[k]-p[k-50])/5, pitch[k])
                fast = len(c.gaps) >= 4 and sum(c.gaps[:4]) <= .5
                pair = c.role == 2 and all(r.role <= 2 for r in group if c.t-16 <= r.t <= f)
                # Open the outcome only after issuing the forecast.
                y = next((r for r in own if r.t > f), None)
                if y is None or y.t-f > 16:
                    counts["missing"] += 1
                    print("unscored", c.row, "none" if y is None else "late")
                elif y.row in disputed:
                    counts["disputed_return"] += 1
                    print("unscored", c.row, "disputed", y.row)
                else:
                    bad = any(r.row in shared | echo for r in (a, b, c, y))
                    if y.t*10 >= len(p):
                        counts["beyond_sensor"] += 1
                    suspect = any(r.row in disputed for r in recent)
                    events.append(Event(c, y, (a.row, b.row), fast, y.t-f, pair, bad, x, suspect))
                    counts["scored"] += 1
    print(dict(counts), "beyond sensor:", counts["beyond_sensor"])
    reasons = ("no_second", "started", "history", "disputed_history", "overlap", "sensor",
               "repeat", "missing", "disputed_return", "scored")
    assert sum(counts[key] for key in reasons) == counts["incoming"]
    assert len({e.target.row for e in events}) == len(events)
    return events


def predict(x, y, days):
    pred = np.empty_like(y)
    slopes = []
    for day in np.unique(days):
        test = days == day
        train = x[~test]
        mu, sd = train.mean(axis=0), train.std(axis=0)
        z = (x-mu)/np.where(sd > 1e-12, sd, 1.)
        u, v = z[~test], y[~test]
        beta = np.linalg.solve(u.T @ u + 10*np.eye(x.shape[1]), u.T @ (v-v.mean()))
        pred[test] = v.mean() + z[test] @ beta
        slopes.append(float(beta[-1]))
    return pred, slopes


def score(events, label, full=False):
    days = np.array([DATES[e.cue.tag[:3]] for e in events])
    unique = np.unique(days)
    if len(unique) < 2:
        print(label, len(events), "too few dates")
        return
    x = np.array([e.x for e in events])
    bit = np.array([int(e.fast) for e in events])
    y = np.log([e.wait for e in events])
    masks = [days == d for d in unique]
    weights = sum(m/m.sum() for m in masks)/len(masks)
    base, _ = predict(x, y, days)
    plus, slopes = predict(np.column_stack((x, bit)), y, days)
    b, a = abs(y-base), abs(y-plus)
    gain = weights @ (b-a)
    mixed = sum(0 < bit[m].sum() < m.sum() for m in masks)
    print(f"{label} n={len(y)} fast={bit.sum()} days={len(masks)} mixed={mixed} "
          f"base={weights@b:.6f} plus={weights@a:.6f} gain={gain:+.6f} "
          f"slopes={min(slopes):+.5f}..{max(slopes):+.5f}")
    if not full:
        return
    print("date n fast base plus gain slope")
    for d, m, slope in zip(unique, masks, slopes):
        print(d, m.sum(), bit[m].sum(), f"{b[m].mean():.6f} {a[m].mean():.6f} "
              f"{(b[m]-a[m]).mean():+.6f} {slope:+.5f}")
    for value in (1, 0):
        waits = [e.wait for e in events if e.fast == value]
        if waits:
            print(f"fast={value} n={len(waits)} median seconds={np.median(waits):.5f}")
    print("seconds MAE", *(round(weights @ abs(np.exp(y)-np.exp(p)), 6) for p in (base, plus)))
    print("plus better/worse/tied", (a<b).sum(), (a>b).sum(), (a==b).sum())
    print("cue target previous last fast wait_s base_s plus_s base_loss plus_loss pair ambiguous")
    for i, e in enumerate(events):
        print(e.cue.row, e.target.row, *e.history, bit[i], f"{e.wait:.6f} "
              f"{math.exp(base[i]):.6f} {math.exp(plus[i]):.6f} {b[i]:.6f} {a[i]:.6f}",
              int(e.pair), int(e.ambiguous))
    for d in unique:
        score([e for e, day in zip(events, days) if day != d], "omit "+d)
    blocks = defaultdict(list)
    for i, e in enumerate(events):
        blocks[e.cue.rec].append(i)
    rng = random.Random(0)
    null = []
    for _ in range(1999):
        shifted = bit.copy()
        for ids in blocks.values():
            shifted[ids] = np.roll(bit[ids], rng.randrange(len(ids)))
        alt, _ = predict(np.column_stack((x, shifted)), y, days)
        null.append(weights @ (b-abs(y-alt)))
    movable = [ids for ids in blocks.values() if len(set(bit[ids])) > 1]
    tail = sum(g >= gain-1e-12 for g in null)
    print("REC", len(blocks), "mixed", len(movable), "movable", sum(map(len, movable)),
          f"null gain={np.mean(null):+.6f} tail=({tail}+1)/2000={(tail+1)/2000:.4f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("tags", type=Path)
    args = parser.parse_args()
    calls, disputed = read_calls(args.dialogues)
    primary = extract(calls, disputed, args.tags, PRIMARY)
    score(primary, "primary", True)
    score([e for e in primary if e.wait > .2], "later")
    score([e for e in primary if e.pair], "two roles")
    score([e for e in primary if not e.ambiguous], "clean marks")
    print("Retrospective checks")
    score([e for e in primary if not e.disputed_count], "undisputed counts")
    audit = extract(calls, disputed, args.tags, PRIMARY, prefix=True)
    print("identical events and features:", audit == primary)
    score(audit, "prefix")
    print("Alternate panel")
    score(extract(calls, disputed, args.tags, ALTERNATE), "alternate")
