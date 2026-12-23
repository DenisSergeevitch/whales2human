"""Rebuild #469's warning ticks from S19A; compare fixed and fitted arrival times."""
import argparse
import csv
import hashlib
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, pairwise, product
from pathlib import Path
from statistics import median

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MS = 10**6
S = 1000*MS
Q = S//4
PAIRS = [("119a", "119b", -1870161), ("078a", "078c", -2466838),
         ("090a", "090b", -1449715), ("091a", "091b", -2000202)]


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    rec: str
    focal: bool
    gap: tuple
    times: tuple


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S19A aab40e2")
    tags = {t: [] for x, y, _ in PAIRS for t in (x, y)}
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            tag = row["Tag"][2:]
            if tag not in tags:
                continue
            n = int(row["nClicks"])
            start = round(Decimal(row["TsTo"])*S)
            gap = tuple(round(Decimal(row[f"ICI{k}"])*S) for k in range(1, n))
            if min(gap) <= 0:
                print("omit", tag, i)
                continue
            times = tuple(accumulate(gap, initial=start))
            tags[tag].append(Call(i, tag, row["REC"], row["Focal"] == "1.0", gap, times))
    return tags


def distance(a, b):
    if len(a.gap) != len(b.gap):
        return float("inf")
    return max(abs(u-v) for u, v in zip(a.gap, b.gap))


def stream(calls, focal):
    # A row first becomes visible at click two. Prefer smaller line numbers at ties.
    return sorted((t, -c.line) for c in calls if c.focal == focal for t in c.times[1:])


def cue(events, now):
    k = bisect_right(events, (now, 0))
    if not k:
        return 0, None, False
    t, line = events[k-1]
    age = now-t
    return -line, age, Q <= age < 2*S


@dataclass
class Tick:
    origin: Call
    target: Call
    number: int
    hit: bool
    local: tuple
    sign: int

    @property
    def time(self):
        return self.origin.times[-1]+self.number*Q


def population(left, right, offset):
    def limits(rows):
        return min(c.times[0] for c in rows), max(c.times[-1] for c in rows)

    for own, remote, sign in ((left, right, 1), (right, left, -1)):
        lo, hi = limits(own)
        a, b = limits(remote)
        local = stream(own, False)
        calls = sorted((c for c in own if c.focal), key=lambda c: c.times[0])
        flow = Counter(terminal=1)
        for c, target in pairwise(calls):
            stop = target.times[0]
            gap = stop-c.times[-1]
            if c.rec != target.rec or not Q < gap <= 60*S:
                flow["boundary" if c.rec != target.rec else "gap"] += 1
                continue
            issued = 0
            for h in range(1, 21):
                t = c.times[-1]+h*Q
                if t >= stop:
                    break
                if lo <= t <= hi and a <= t+sign*offset <= b:
                    yield Tick(c, target, h, stop <= t+Q, cue(local, t), sign)
                    issued += 1
                else:
                    flow["outside"] += 1
            flow["used" if issued else "unused"] += 1
        print("flow", own[0].tag, len(calls), *(flow[k] for k in
              ("terminal", "boundary", "gap", "unused", "used", "outside")))


def exclusive(tick, remote, disputed):
    return (remote[2] and not tick.local[2] and
            not disputed.intersection((tick.origin.line, tick.target.line, remote[0])))


def baseline(tags, details):
    days = {}
    total, original, jitter = Counter(), set(), {-5: set(), 5: set()}
    for x, y, ms in PAIRS:
        left, right, offset = tags[x], tags[y], ms*MS
        index = {c.line: c for c in left+right}
        disputed = set()
        for a, b in product(left, right):
            if a.focal and b.focal and distance(a, b) <= 2*MS:
                disputed.update((a.line, b.line))
        events = {1: stream(right, True), -1: stream(left, True)}
        ticks = list(population(left, right, offset))
        counts = Counter(ticks=len(ticks), waits=len({t.origin.line for t in ticks}),
                         starts=sum(t.hit for t in ticks))
        for t in ticks:
            at = t.time+t.sign*offset
            remote = cue(events[t.sign], at)
            i = t.origin.line
            if details:
                print("tick", i, t.target.line, t.number, int(t.hit), t.local[0],
                      int(t.local[2]), remote[0], int(remote[2]), int(exclusive(t, remote, disputed)))
            counts["warned"] += remote[2]
            if remote[2] and not t.local[2]:
                counts["only"] += 1
                r = index[remote[0]]
                error = abs(r.times[0]-t.origin.times[0]-t.sign*offset)
                if distance(t.origin, r) <= 2*MS:
                    counts["linked"] += error <= Q
                    counts["near"] += error <= 20*MS
                if exclusive(t, remote, disputed):
                    original.add((i, t.number, r.line))
                    print("original", x[:3], i, t.number, r.line, remote[1], int(t.hit))
            for delta, keys in jitter.items():
                shifted = cue(events[t.sign], at+t.sign*delta*MS)
                if exclusive(t, shifted, disputed):
                    keys.add((i, t.number, shifted[0]))
        days[x[:3]] = left, right, offset, disputed, events, ticks
        total.update(counts)
        print("base", x[:3], *(counts[k] for k in
              ("ticks", "waits", "starts", "warned", "only", "linked", "near")))
    print("baseline", *sorted(total.items()), "clean", len(original))
    print("jitter", *(len(jitter[k]) for k in (-5, 5)))
    if (total != dict(ticks=4844, waits=337, starts=301, warned=966, only=552, linked=549, near=448)
            or original != {(2076, 2, 2362), (2078, 4, 2364), (2362, 7, 2076)}
            or jitter[-5] or jitter[5] != original):
        raise ValueError("Reconcile #469 before fitting")
    return days, original


def links(day, left, right, offset, details):
    shapes = [(a, b) for a, b in product(left, right) if len(a.gap) >= 2
              and distance(a, b) < 2*MS]
    for delta in (-3, 3, 0):
        hits = [(a, b) for a, b in shapes
                if abs(b.times[0]-a.times[0]-offset-delta*S) <= 1500*MS]
        degree = Counter(c.line for pair in hits for c in pair)
        keep = [(a, b) for a, b in hits if degree[a.line] == degree[b.line] == 1]
        roles = Counter((a.focal, b.focal) for a, b in keep)
        print("links", day, delta, len(hits), len(hits)-len(keep), len(keep),
              *(roles[k] for k in [(1, 0), (0, 1), (1, 1), (0, 0)]))
        if delta == 0:
            if details:
                for a, b in keep:
                    print("match", day, a.line, b.line)
            return keep


def fit(rows, method):
    if method == "neither":
        rows = [(a, b) for a, b in rows if not a.focal and not b.focal]
    n = len(rows)
    if n < 5:
        return None
    xs, ys = zip(*[(a.times[0], b.times[0]) for a, b in rows])
    sx, sy = sum(xs), sum(ys)
    denom = n*sum(x*x for x in xs)-sx*sx
    if not denom:
        return None
    if method == "median":
        slope = Fraction(1)
        intercept = median([Fraction(y-x) for x, y in zip(xs, ys)])
    else:
        slope = Fraction(n*sum(x*y for x, y in zip(xs, ys))-sx*sy, denom)
        if slope <= 0:
            return None
        intercept = (sy-slope*sx)/n
    return slope, intercept, xs, ys


def on_clock(pair, sign):
    return pair if sign == 1 else pair[::-1]


def nearby(t, line, pairs, withheld, offset):
    neighbors = [on_clock(pair, t.sign) for pair in withheld]
    for side in (-1, 1):
        candidates = [(abs(b.times[0]-t.time), b.line, a.line,
                       a.times[0]-b.times[0]-t.sign*offset)
                      for b, a in neighbors if (b.times[0]-t.time)*side > 0]
        print("neighbor", t.origin.line, t.number, side, *min(candidates, default=("-",)))
    mates = [b.line for b, a in (on_clock(pair, t.sign) for pair in pairs) if a.line == line]
    print("witness", t.origin.line, t.number, line, mates[0] if mates else 0,
          t.local[0], t.local[1], int(t.local[2]))


def estimate(day, rows, original, details, audit):
    left, right, offset, disputed, events, ticks = rows
    pairs = links(day, left, right, offset, details)
    fits = {}
    summary = {}
    for t in ticks:
        i, sign = t.origin.line, t.sign
        if i not in fits:
            train, withheld = [], []
            for pair in pairs:
                b, a = on_clock(pair, sign)
                end = t.origin.times[-1]
                dist = min(abs(b.times[0]-end), abs(a.times[0]-end-sign*offset))
                (train if dist > 120*S else withheld).append(pair)
            fits[i] = withheld, {m: fit(train, m) for m in ("linear", "median", "neither")}
        withheld, models = fits[i]
        old = next((k[2] for k in original if k[:2] == (i, t.number)), None)
        if old:
            nearby(t, old, pairs, withheld, offset)
            audit.append((t, old, t.time+sign*offset))
        for method, model in models.items():
            count, waits = summary.setdefault(method, (Counter(), set()))
            if model is None:
                count["missing"] += 1
                count["unknown"] += int(old is not None)
                continue
            slope, intercept, xs, ys = model
            ref = xs if sign == 1 else ys
            extrap = not min(ref) <= t.time <= max(ref)
            at = slope*t.time+intercept if sign == 1 else (t.time-intercept)/slope
            delta = at-t.time-sign*offset
            r = cue(events[sign], at)
            keep = exclusive(t, r, disputed)
            same = keep and r[0] == old
            count["supported"] += 1
            count["extrap"] += extrap
            count["retained"] += same
            count["lost"] += old is not None and not same
            count["new"] += keep and not same
            if keep:
                waits.add(i)
                count["hit"] += t.hit
                count["outside"] += extrap
                if method == "linear" and not same:
                    audit.append((t, r[0], at))
            if details or old or keep:
                print("case", day, method, i, t.number, len(ref), int(extrap), round(delta),
                      r[0], round(r[1]) if r[1] is not None else "-", int(keep), int(t.hit))
    for count, waits in summary.values():
        count["waits"] = len(waits)
    return {m: c for m, (c, _) in summary.items()}


def evaluate(days, original, details):
    audit = []
    result = {d: estimate(d, rows, original, details, audit) for d, rows in days.items()}
    fields = "supported missing extrap retained lost unknown new waits hit outside".split()
    print("fields", *fields)
    for method in ("linear", "median", "neither"):
        total = sum((x[method] for x in result.values()), Counter())
        print("score", method, "all", *(total[k] for k in fields))
        for day, by_method in result.items():
            row = by_method[method]
            print("score", method, day, *(row[k] for k in fields))
            print("score", method, "omit-"+day, *(total[k]-row[k] for k in fields))
    return audit


def local_times(tags, audit):
    """Conditional onset-rank correspondence, separate from the strict calibration links."""
    calls = {r.line: r for rows in tags.values() for r in rows}
    mate, qualified = {}, {}
    for rec1, rec2 in [("090a001_5869", "090b001_4418"), ("091a003_15105", "091b002_13101"),
                       ("091a003_15145", "091b002_13142")]:
        a, b = [sorted((r for r in calls.values() if r.rec == "sw"+rec),
                       key=lambda r: (r.times[0], r.line)) for rec in (rec1, rec2)]
        if not a or len(a) != len(b):
            print("unequal", rec1, rec2, len(a), len(b))
            continue
        different = sum(len(x.times) != len(y.times) for x, y in zip(a, b))
        same_role = sum(x.focal == y.focal for x, y in zip(a, b))
        spans = []
        for k in (0, -1):
            delays = [y.times[k]-x.times[k] for x, y in zip(a, b)]
            spans.append(max(delays)-min(delays))
        ok = not (different or same_role) and max(spans) <= 20*MS
        print("block", rec1, rec2, len(a), different, same_role, *spans, int(ok))
        for x, y in zip(a, b):
            mate[x], mate[y] = y, x
            qualified[x] = qualified[y] = ok

    for t, line, at in audit:
        b, a = t.origin, calls[line]
        k = bisect_right(a.times, at)
        if b not in mate or a not in mate or mate[b].rec != a.rec or len(mate[a].times) < k:
            print("unpaired", b.line, t.number, line, k)
            continue
        gaps = [distance(r, mate[r]) for r in (b, a)]
        ages, latest = [], []
        for origin, source, focal in ((b, mate[a], False), (mate[b], a, True)):
            when = origin.times[-1]+t.number*Q
            age = when-source.times[k-1]
            row, lag, _ = cue(stream(tags[origin.tag], focal), when)
            ages.append(age)
            latest.append(int(row == source.line and age == lag))
        safe = all(Q+6*MS <= age < 2*S-6*MS for age in ages)
        print("local", b.line, t.number, a.line, k, mate[b].line, mate[a].line, *gaps,
              *(int(g < 2*MS) for g in gaps), *ages, *latest, int(qualified[b]), int(safe),
              int(qualified[b] and safe and all(latest)), int(t.hit))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--local", action="store_true", help="Compare the seven ages on each recorder")
    args = parser.parse_args()
    tags = load(args.csv)
    days, original = baseline(tags, args.details)
    audit = evaluate(days, original, args.details)
    if args.local:
        local_times(tags, audit)
