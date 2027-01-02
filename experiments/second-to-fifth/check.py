"""Rebuild rows by scanning each clock. Check fits by augmented least squares."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from decimal import Decimal as D
from itertools import accumulate, product
from math import log
from pathlib import Path
import runpy
import sys

import numpy as np

transfer = runpy.run_path(str(Path(__file__).with_name("transfer.py")))
early, f = transfer["early"], transfer["f"]
root = Path(sys.argv[1])
calls, flags = f["inputs"](root)
catalogue = f["catalogue"](root)[0]
reader = f["Reader"](catalogue)
types = f["TYPES"]
train = np.array([list(map(log, g)) for _, g in catalogue])
labels = np.array([k for k, _ in catalogue])
train = (train-train.mean(0))/train.std(0)
centers = [train[labels == k].mean(0) for k in types]
raw = np.log([v for _, v in catalogue])
mu, sd = raw.mean(0), raw.std(0)


def encode(g):
    g = list(map(float, g))
    pace = [log(x) if x >= .015 else 0 for x in g]+[0]*(4-len(g))
    hits = [0]*4
    if g and min(g) >= .015:
        z = (np.log(g)-mu[:len(g)])/sd[:len(g)]
        d = [np.linalg.norm(z-c[:len(g)]) for c in centers]
        if d.count(min(d)) == 1:
            hits[d.index(min(d))] = 1
    return pace, hits


def gaps(c, deadline):
    elapsed = deadline-c.onset
    seen = []
    for gap in c.gaps[:4]:
        elapsed -= gap
        if elapsed <= 0:
            break
        seen.append(gap)
    return seen


def rebuild(y, a, earlier, guard, inside):
    delay = y.onset-a.onset
    if a.role == y.role or delay <= 0 or delay > 5:
        return
    first = y.gaps[0] if y.gaps else D("Infinity")
    if inside:
        if first <= D(".15") or a.before(y.onset):
            return
        clock = y.onset+D(".15")
        target = min(.5, float(first))
    else:
        if not y.gaps or first < D(".015"):
            return
        clock = y.onset + first
        target = min(1., float(sum(y.gaps[1:4]))) if len(y.gaps) >= 4 else 1.
    start = gaps(a, y.onset)
    now = gaps(a, clock-D(guard)/1000)
    if len(now) <= len(start) or min(now) < D(".015"):
        return
    x = [] if inside else [float(first), log(first), log(first)**2, *encode([first])[1]]
    x += [log(delay), int(a.role == 1), int(y.role == 1), len(earlier),
          sum(c.role == y.role for c in earlier)]
    for role in (a.role, y.role):
        h = [c for c in earlier if c.role == role]
        old = gaps(h[-1], y.onset) if h else []
        speed, kind = encode(old)
        x += [int(bool(h)), float(y.onset-h[-1].onset) if h else 0, len(old), *speed, *kind]
    if inside:
        x += [0, len(now), float(delay), float(delay)**2, log(now[0]), *encode(now[:1])[1]]
    else:
        speed, kind = encode(start)
        x += [*speed, *kind, len(start), len(now), *encode(now)[1], *encode(now)[0]]
    return x, target


def check_rows(panel, guard, inside):
    records = {r.line: r for r in panel}
    for seq in files.values():
        for j in range(1, len(seq)):
            y, a = seq[j], seq[j-1]
            earlier = [c for c in seq[:j-1] if y.onset-20 <= c.onset < a.onset]
            out = rebuild(y, a, earlier, guard, inside)
            if out is not None:
                t = records.pop(y.line)
                np.testing.assert_allclose(t.features, out[0], atol=1e-12, rtol=0)
                if t.answer != out[1]:
                    raise ValueError(y.line)
    if records:
        raise ValueError("unreproduced decisions")
    # Change every eligible target by replacing only future Y gaps.
    for t in panel:
        y, a = calls[t.line], calls[t.a]
        earlier = [h for h in files[y.file] if y.onset-20 <= h.onset < a.onset]
        new = (D(".49") if t.answer < .3 else D(".16"),) if inside else (
            (y.gaps[0],) + (D(".25") if t.answer < .6 else D(".05"),)*3)
        vec, changed = rebuild(y._replace(gaps=new), a, earlier, guard, inside)
        np.testing.assert_allclose(vec, t.features, atol=1e-12, rtol=0)
        # Exercise the original selector too. Truncate earlier rows at
        # their actual cutoffs and rebuild the entrant's future marks.
        short = {}
        for call in [*earlier, a, y]:
            if call == y:
                gs = new
            else:
                at = y.onset
                if call == a:
                    at += (D(".15") if inside else y.gaps[0]) - D(guard)/1000
                gs = tuple(gaps(call, at))
            short[call.line] = call._replace(
                gaps=gs, times=tuple(accumulate(gs, initial=call.onset)))
        with redirect_stdout(StringIO()):
            found = select(short, flags, reader, guard)
        entry, = [r for r in found if r.line == y.line]
        if entry.features != t.features or entry.answer != changed:
            raise ValueError("unseen marks affected an issued forecast")
        if changed == t.answer:
            raise ValueError("future intervention")
    print("verified features, targets and altered targets", "early" if inside else "fifth", guard, len(panel))


def alternate(panel, inside):
    x = np.asarray([t.features for t in panel])
    y = np.array([t.answer for t in panel])
    days = np.array([t.day for t in panel])
    models = (x[:, :-5], x[:, :-4], np.c_[x[:, :-5], x[:, -4:]]) if inside else (
        x[:, :-8], x[:, :-4], np.c_[x[:, :-8], x[:, -4:]])
    output = np.empty((len(x), 3))
    for day in sorted(set(days)):
        train = days != day
        for k, xx in enumerate(models):
            sd = xx[train].std(axis=0)
            sd[sd < 1e-10] = 1
            X = np.c_[np.ones(len(xx)), (xx-xx[train].mean(axis=0))/sd]
            pen = np.eye(X.shape[1])[1:]*np.sqrt(20)
            coef = np.linalg.lstsq(np.vstack([X[train], pen]),
                                    np.r_[y[train], np.zeros(len(pen))], rcond=None)[0]
            limits = (.15, .5) if inside else (0, 1)
            output[~train, k] = np.clip(X[~train]@coef, *limits)
    other = early["fit"](panel)[0] if inside else f["fit"](panel)
    np.testing.assert_allclose(output, other, atol=1e-10, rtol=0)
    return len(set(days))*3


def ordered(panel):
    tagrows = list(f["rows"](root / "retag.csv"))
    paired = {int(row[k]) for row in f["rows"](f["ROOT"] / "tools/coda-pairs.csv")
              if row["table"] == "dialogues" for k in ("line", "other_line")}
    mismatches = []
    for t in panel:
        a, y = calls[t.a], calls[t.line]
        mid = encode([y.onset-a.onset+D(".025")])[1]
        if mid == t.features[-4:]:
            continue
        mismatches.append(t.line)
        tag = a.file[:6]
        shift = D("7446.3355") if tag == "sw133a" else 0
        near = [[r for r in tagrows if r["Tag"] == tag
                 and abs(D(r["TsTo"])+shift-c.onset) < D(".05")] for c in (a, y)]
        matches = [(u, v) for u, v in product(*near) if D(u["TsTo"]) < D(v["TsTo"])]
        print("A Y", a.line, y.line, tag, "paired", a.line in paired, y.line in paired,
              "ordered links", len(matches))
        if len(matches) == 1:
            u, v = matches[0]
            print("A Y focal", u["Focal"] or "?", v["Focal"] or "?",
                  "same gaps and lag", D(u["ICI1"]) == a.gaps[0], D(v["ICI1"]) == y.gaps[0],
                  D(v["TsTo"])-D(u["TsTo"]) == y.onset-a.onset)
    # On a single disagreement date train once on the rest.
    day, = {calls[k].day for k in mismatches}
    test = [t for t in panel if t.day == day]
    train = [t for t in panel if t.day != day]
    def features(t):
        return t.features[:-5]+t.features[-4:]
    x = np.array([features(t) for t in train])
    y = np.array([t.answer for t in train])
    sd = x.std(0)
    sd[sd < 1e-10] = 1
    z = (x-x.mean(0))/sd
    slope = np.linalg.lstsq(np.vstack([z, np.sqrt(20)*np.eye(z.shape[1])]),
                            np.r_[y-y.mean(), np.zeros(z.shape[1])], rcond=None)[0]
    gains = []
    for t in test:
        a, c = calls[t.a], calls[t.line]
        mid = encode([c.onset-a.onset+D(".025")])[1]
        candidates = np.array([features(t)[:-4]+mid, features(t)])
        m, r = np.clip(y.mean()+((candidates-x.mean(0))/sd)@slope, .15, .5)
        gain = 1000*(abs(t.answer-m)-abs(t.answer-r))
        gains.append(gain)
        if t.line in mismatches:
            print("Y line, prediction change ms, gain ms", t.line, f"{1000*(r-m):.5f}", f"{gain:.5f}")
    print("direct gain, equal dates", f"{np.mean(gains)/len({t.day for t in panel}):.6f}")


files = defaultdict(list)
for c in calls.values():
    files[c.file].append(c)
for seq in files.values():
    seq.sort(key=lambda c: (c.onset, c.line))
count = 0
for inside, guards in ((False, [0, 25, 100]), (True, [25, 100])):
    select = early["select"] if inside else f["trials"]
    for guard in guards:
        panel = select(calls, flags, reader, guard)
        check_rows(panel, guard, inside)
        count += alternate(panel, inside)
        if guard == 25:
            count += alternate([t for t in panel if t.clean], inside)
            if inside:
                count += alternate([t for t in panel if t.changed], inside)
            for day in sorted({r.day for r in panel}):
                count += alternate([t for t in panel if t.day != day], inside)
        elif guard == 100 and inside:
            ordered(panel)
print("matched held-date fits", count)

# Compare every selected timing reading by subtracting the lag to each
# deadline, independently of the stored arrays of click times.
cases = [r for r in f["rows"](f["ROOT"] / "experiments/own-last-type/cases.csv")
         if r["took_or_left"] == "took"]
for guard in [0, 25, 100]:
    hits = np.zeros(4, int)
    for r in cases:
        h, a, y = [calls[int(r[k])] for k in ("own_last", "first", "second")]
        if not (a.file == h.file == y.file and h.role == y.role and h.onset < a.onset):
            raise ValueError(r["second"])
        for j in range(3):
            cutoff = y.onset+sum(y.gaps[:j])-D(guard)/1000
            k = sum(sum(a.gaps[:n]) < cutoff-a.onset for n in range(1, 5))
            hits[j] += encode(a.gaps[:k])[1][types.index(r["first_type"])]
        hits[3] += encode(y.gaps[:1])[1][types.index(r["second_type"])]
    print("selected", guard, *hits)
