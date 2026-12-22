"""Rebuild the two dated tests at both origins. See buzz-clock-score-plan.md."""
import argparse
import csv
import hashlib
import io
import math
import runpy
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import numpy as np
import rdata

order = runpy.run_path(str(Path(__file__).with_name("buzz_clock_order.py")))
ms, clock = order["ms"], order["clock"]
ON = {**order["ON"], "199a": "13:05:47", "199b": "14:43:15", "199c": "16:57:12"}
BLOCKS = {**order["BLOCKS"], "199": "00:00:00 48:00:00"}
ORIGINAL = {
    (127, "182"): (58, 2.64554, 2.55307, 2.75834, 76, 168),
    (127, "186"): (84, 2.02586, 1.94858, 1.96324, 47, 306),
    (153, "182"): (60, .51920, .49743, .48676, 9, 196),
    (153, "186"): (71, .54921, .56897, .54754, 141, 240),
}


@dataclass(frozen=True)
class Mark:
    key: str
    tag: str
    start: int
    end: int
    pause: int
    peak: float
    depth: float
    speed: float
    effort: float

    def movement(self):
        return math.log((self.end-self.start)/1000), self.depth, self.speed


def origins(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"):
        raise ValueError("Check S148M checksum")
    frame = rdata.read_rda(path)["mtab"]
    printed = {k: clock(v) for k, v in ON.items()}
    measured = {}
    for tag in ON:
        year = "2005" if tag.startswith("199") else "2017"
        day = datetime.strptime(year+tag[:3], "%Y%j").replace(tzinfo=timezone.utc)
        group = frame[frame.Tag_ID == "sw"+year[-2:]+"_"+tag]
        times = {ms(t)-ms(s)-ms(day.timestamp()) for t, s in zip(group.Start_UTC, group.sfromtot)}
        expected = printed[tag]+order["DELTA"].get(tag, -7200000)
        if times != {expected}:
            raise ValueError(f"Check minute origins: {tag}")
        measured[tag] = expected
        print("origin", tag, len(group), printed[tag], expected)
    return printed, measured


def marks(path, starts):
    tags = defaultdict(list)
    with zipfile.ZipFile(path) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for r in csv.DictReader(io.TextIOWrapper(f)):
            tag = r["ind"][-4:]
            if tag not in ON or r["ind"] != ("sw05_" if tag[:3] == "199" else "sw17_")+tag:
                continue
            start = starts[tag]+ms(r["sfromtot"])
            end = start+ms(r["duration"])
            pause = -1 if r["pausedurl"] == "NA" else ms(r["pausedurl"])
            rate = 0 if r["rMax"] == "NA" else float(r["rMax"])
            fields = [float(r[k]) for k in ("depth_mean", "vspeed_mean", "odba_rms")]
            if end <= start or not all(map(math.isfinite, [rate, *fields])):
                raise ValueError(r[""])
            tags[tag].append(Mark(r[""], tag, start, end, pause, rate, *fields))
    for tag in ON:
        if not tags[tag] or any(a.start >= b.start for a, b in zip(tags[tag], tags[tag][1:])):
            raise ValueError(tag)
    return tags


@dataclass(frozen=True)
class Trial:
    b: Mark
    a: Mark
    earlier: bool
    hour: int
    age: int
    history: tuple
    extra: tuple
    cue: float
    observed: int
    y: float
    keys: tuple


def assess(pr, b, donors, previous, following, windows, shift):
    search = pr == 127
    period = next(((l, h) for l, h in windows if l <= b.start < h and
                   (not search or b.end < h)), None)
    if not period:
        return "outside"
    lo, hi = period
    p = previous.get(b)
    if not p or not 0 < b.start-p.end <= 600000 or (search and p.start < lo):
        return "B_history"
    a = next((r for r in donors if 30000 <= b.start-r.end-shift <= 600000), None)
    if not a:
        return "no_A"
    q = previous.get(a)
    if not q or not 0 < a.start-q.end <= 600000 or (search and q.start+shift < lo):
        return "A_history"
    nxt = following.get(b)
    age = b.start-a.end-shift
    gap = math.log1p((b.start-p.end)/1000)
    if search:
        if not nxt or nxt.start >= hi or nxt.start <= b.end:
            return "last" if not nxt else "boundary" if nxt.start >= hi else "overlap"
        observed = nxt.start-b.end
        y = math.log1p(min(600, observed/1000))
        history = (gap, *b.movement(), b.depth**2)
        extra = (*a.movement(), abs(a.depth-b.depth), math.log1p(age/1000))
        cue = math.log1p((a.start-q.end)/1000)
        prior, decision = p.end, b.end
    else:
        if min(p.start, q.start+shift) < lo or b.end+2000 >= hi:
            return "boundary"
        if any(max(abs(x.start+shift-z.start), abs(x.end+shift-z.end)) <= 1000
               for x, z in product((a, q), (b, p))):
            return "copy"
        if min(b.pause, p.pause) < 0:
            return "missing_pause"
        if p.end+p.pause > b.start or (nxt and b.end+b.pause > nxt.start):
            return "overlap"
        if min(a.peak, q.peak, p.peak) <= 0:
            return "rate"
        observed, y = b.pause, float(b.pause < 2000)
        history = (int(p.pause < 2000), math.log1p(p.pause/1000), p.peak, *p.movement(),
                   p.depth**2, p.effort, gap)
        extra = (*a.movement(), a.effort, abs(a.depth-p.depth), math.log1p(age/1000))
        cue = (a.peak > q.peak)-(a.peak < q.peak)
        prior, decision = p.end+p.pause, b.start
    return Trial(b, a, prior < a.start+shift, decision//3600000, age, history, extra, cue,
                 observed, y, (p.key, q.key, nxt.key if search else "-"))


def select(tags, day, pr, shift, label, details):
    group = [v for k, v in tags.items() if k[:3] == day]
    previous = {b: a for seq in group for a, b in zip(seq, seq[1:])}
    following = {v: k for k, v in previous.items()}
    edges = iter(map(clock, BLOCKS[day].split()))
    windows = list(zip(edges, edges))
    rows, skipped = {}, {}
    for seq in group:
        donors = sorted((a for other in group if other is not seq for a in other),
                        key=lambda r: (-r.end, r.tag))
        for b in seq:
            result = assess(pr, b, donors, previous, following, windows, shift)
            if isinstance(result, Trial):
                rows[b.key] = result
            else:
                skipped[b.key] = result
                if details:
                    print("skip", label, b.key, result)
    print("screen", label, len(rows), len(skipped), *sorted(Counter(skipped.values()).items()))
    return rows, skipped


def matrix(rows, full):
    return np.array([r.history+(r.extra if full else ()) for r in rows], dtype=float)


def fit(train, full):
    x = matrix(train, full)
    y = np.array([r.y for r in train])
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    n = len(sd)
    design = np.vstack(((x-center)/sd, np.sqrt(10)*np.eye(n)))
    coef = np.linalg.lstsq(design, np.r_[y-y.mean(), np.zeros(n)], rcond=None)[0]
    return lambda rows: y.mean()+((matrix(rows, full)-center)/sd)@coef


def weights(rows):
    sizes = Counter(r.b.tag for r in rows)
    return np.array([1/(len(sizes)*sizes[r.b.tag]) for r in rows])


def rotations(rows, predict, y, w):
    """Enumerate the two independent circular offsets; all reuses move together."""
    senders = defaultdict(dict)
    for r in rows:
        senders[r.a.tag][r.a] = r.cue
    if len(senders) != 2:
        raise ValueError("Need both directions")
    shifts = []
    for lookup in senders.values():
        ids = sorted(lookup, key=lambda a: a.start)
        shifts.append([{a: lookup[ids[i-k]] for i, a in enumerate(ids)} for k in range(len(ids))])
    losses = []
    for x, z in product(*shifts):
        cue = x | z
        losses.append(w @ (predict(np.array([cue[r.a] for r in rows]))-y)**2)
    return sum(v <= losses[0]+1e-12 for v in losses), len(losses)


def show(*numbers):
    return " ".join(f"{n:.10f}" for n in numbers)


def score(pr, label, cases, models, details, primary):
    rows = list(cases.values())
    w = weights(rows)
    y = np.array([r.y for r in rows])
    h, c = (model(rows) for model in models)
    cue = np.array([r.cue for r in rows])
    limit = math.log1p(600) if pr == 127 else 1
    if pr == 127:
        own = np.array([r.history[0] for r in rows])
        predict = lambda v: np.clip(c+.1*(v-own), 0, limit)
        forecasts = [h, c, predict(cue), predict(2*own-cue)]
    else:
        c = np.clip(c, 0, 1)
        predict = lambda v: np.clip(c+.05*v, 0, 1)
        forecasts = [h, c, predict(cue), predict(-cue), predict(1)]
    pred = np.clip(np.column_stack(forecasts), 0, limit)
    loss = (pred-y[:, None])**2
    totals = w@loss
    gain = loss[:, 1]-loss[:, 2]
    print("loss", label, len(rows), show(*totals, w@gain), "wins losses",
          sum(gain > 1e-12), sum(gain < -1e-12))
    if details:
        for r, v, e in zip(rows, pred, loss):
            print("trial", label, r.b.key, r.a.key, *r.keys, r.age, r.observed, r.hour,
                  int(r.earlier), show(r.cue, r.y, *v, *e))
    if not primary:
        return
    for tag in sorted({r.b.tag for r in rows}):
        mask = [r.b.tag == tag for r in rows]
        print("B", label, tag, sum(mask), show(*loss[mask].mean(axis=0)))
    if pr == 153:
        changed = (pred[:, 1] >= .5) != (pred[:, 2] >= .5)
        print("pause", label, int(sum(y)), sum(r.observed == 0 for r in rows),
              *np.sum((pred[:, 1:3] >= .5) != y[:, None], axis=0),
              *(r.b.key for r, flag in zip(rows, changed) if flag))
    else:
        print("capped", label, sum(r.observed > 600000 for r in rows))
    idx = [i for i, r in enumerate(rows) if r.earlier]

    def subset(keep):
        return weights([rows[i] for i in keep])@gain[keep]

    print("earlier", label, len(idx), show(subset(idx)) if idx else "-")
    for kind, groups in (("donor", [r.a.key for r in rows]), ("hour", [r.hour for r in rows])):
        counts = Counter(groups)
        for key in sorted(counts):
            keep = [i for i, v in enumerate(groups) if v != key]
            print("omit", label, kind, key, counts[key], show(subset(keep)) if keep else "-")
    tail = rotations(rows, predict, y, w)
    print("tail", label, *tail)
    return (len(rows), *np.round(totals[:3], 5), *tail), dict(zip(cases, loss))


def compare(pr, day, old, new, errors, details):
    (x, xs), (z, zs) = old, new
    common = sorted(x.keys() & z.keys())
    shared = weights([x[k] for k in common])
    # Absolute times change, so use source IDs for equality.
    same = np.array([x[k].a.key == z[k].a.key for k in common])
    print("links", pr, day, sum(same), sum(~same), len(x)-len(common), len(z)-len(common))
    if details:
        for k in sorted(x.keys() | z.keys()):
            print("pair", pr, k, x[k].a.key if k in x else xs[k], z[k].a.key if k in z else zs[k])
    for col in ([1] if pr == 127 else [1, 4]):
        def gains(loss, keys):
            return np.array([loss[k][col]-loss[k][2] for k in keys])

        before, after = [weights(list(rows.values()))@gains(loss, rows)
                         for rows, loss in zip((x, z), errors)]
        u, v = [gains(loss, common) for loss in errors]
        steps = (shared@u-before, shared@((v-u)*same), shared@((v-u)*~same), after-shared@v)
        if abs(before+sum(steps)-after) > 1e-10:
            raise ValueError("Check decomposition")
        print("change", pr, day, col, show(before, shared@u, shared@v, after, *steps))


def run(archive, minutes, details):
    earlier = order["load"](archive)  # checks the archive digest
    sources = [marks(archive, t) for t in origins(minutes)]
    for pr in (127, 153):
        training = [select(tags, "199", pr, 0, f"{pr}.199.{i}.0", details)
                    for i, tags in enumerate(sources)]

        def signature(sample):
            cases, skipped = sample
            return {k: (r.a.key, r.keys, r.history, r.extra, r.cue, r.y) for k, r in cases.items()}, skipped

        if signature(training[0]) != signature(training[1]) or len(training[1][0]) != 251:
            raise ValueError("Check training membership")
        models = [fit(list(training[1][0].values()), full) for full in (False, True)]
        score(pr, f"{pr}.199.1.0", training[1][0], models, details, False)
        for day in ("182", "186"):
            versions, errors = [], []
            for i, tags in enumerate(sources):
                for shift in (0, -10000, 10000):
                    label = f"{pr}.{day}.{i}.{shift}"
                    sample = select(tags, day, pr, shift, label, details)
                    rows = sample[0]
                    if not shift:
                        reference = order["select"](pr, day, earlier, bool(i))
                        if {b.key: a.key for b, a in reference.items()} != {k: r.a.key for k, r in rows.items()}:
                            raise ValueError(f"Check chronology at {label}")
                    result = score(pr, label, rows, models, details, not shift)
                    if not shift:
                        if i == 0 and result[0] != ORIGINAL[pr, day]:
                            raise ValueError(f"Check published scores: {label} {result[0]}")
                        versions.append(sample)
                        errors.append(result[1])
            compare(pr, day, *versions, errors, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("minutes", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(args.archive, args.minutes, args.details)
