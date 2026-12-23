"""Two conditional forecasts on annotated returns. See plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, takewhile
from pathlib import Path
from statistics import mean
from typing import NamedTuple

S = 10**9
MS = S // 1000
DEV = "106a 114b 119b 061b 078a 085a 090b".split()
FLAGS = dict(zip(DEV, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S05 = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"


class Call(NamedTuple):
    row: int
    day: str
    tag: str
    rec: str
    role: int
    focal: int
    start: int
    n: int
    gaps: tuple

    @property
    def duration(self):
        return sum(self.gaps)

    @property
    def end(self):
        return self.start + self.duration

    @property
    def complete(self):
        return len(self.gaps) + 1 == self.n and self.n >= 3


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check file version: {path}")

    def ns(x):
        return round(Decimal(x or 0) * S)

    with path.open(newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            if digest == S05:
                tag = rec = r["Recording"]
                day, role, focal = "2023-07-08", int(r["SegmentWhale"]), -1
                start = ns(r["TfS"])
                gaps = [ns(r[f"ICI{k}"]) for k in range(1, 40)]
                while gaps and gaps[-1] == 0:
                    gaps.pop()
                n = len(gaps) + 1
            else:
                tag, rec, role = r["Tag"][2:], r["REC"], int(r["Whale"])
                day = str(date(int(r["Date"][-4:]), 1, 1) + timedelta(days=int(tag[:3])-1))
                focal = int(float(r["Focal"] or -1))
                start, n = ns(r["TsTo"]), int(r["nClicks"])
                gaps = [ns(r.get(f"ICI{k}")) for k in range(1, n)]
            # Keep even partial marks for collision and adjacency checks.
            yield Call(i, day, tag, rec, role, focal, start, n,
                       tuple(takewhile(lambda g: g > 0, gaps)))


def copy(x, y):
    return x.n == y.n and all(abs(a-b) <= 2*MS for a, b in zip(x.gaps, y.gaps))


def screens(raw, sample):
    pulses, focal = defaultdict(list), defaultdict(list)
    for x in raw:
        if x.complete and x.role == x.focal == 1:
            focal[x.day, x.n].append(x)
    collision, proxy = set(), set()
    for x in sample:
        # Clock is shared across REC for S19A and local to Recording for S05.
        for t in accumulate(x.gaps, initial=x.start):
            bucket = t // (2*MS)
            for k in (bucket-1, bucket, bucket+1):
                for u, row in pulses[x.tag, k]:
                    if x.row != row and abs(t-u) <= 2*MS:
                        collision.update((x.row, row))
            pulses[x.tag, bucket].append((t, x.row))
        if x.complete and any(y.tag != x.tag and copy(x, y) for y in focal[x.day, x.n]):
            proxy.add(x.row)
    return collision, proxy


def variation(x, y):
    # Return an exact numerator and denominator for equal-count calls.
    a, b = x.duration, y.duration
    return sum(abs(i*b-j*a) for i, j in zip(x.gaps, y.gaps)), 2*a*b


def repeat(x, y):
    if x.n != y.n:
        return False
    p, q = variation(x, y)
    return 10*p <= q


class Case(NamedTuple):
    window: tuple
    cue: str
    outcome: str

    @property
    def rows(self):
        return tuple(v.row for v in self.window)

    @property
    def block(self):
        a = self.window[-3]
        return a.rec, a.role, a.n

    @property
    def lead(self):
        w = self.window
        return min(w[i].start - w[i-1].end for i in range(2, len(w), 2))

    def score(self, target):
        return int(self.outcome == target or (target == "repeat" and self.outcome != "switch"))


def classify(w):
    a, b, c = w[-3:]
    if len(w) == 5:
        return Case(w, "match" if repeat(a, b) else "other",
                    "continue" if repeat(a, c) else "switch")
    cue = "short" if b.n < a.n else "long" if b.n > a.n else "equal"
    outcome = "switch"
    if repeat(a, c):
        outcome = "ordinary"
        if 10*c.duration >= 11*a.duration and min(c.gaps) >= min(a.gaps):
            outcome = "slow"
        if 10*c.duration <= 9*a.duration and min(c.gaps) <= min(a.gaps):
            outcome = "fast"
    return Case(w, cue, outcome)


def select(sample, birth, collision, proxy, details, *, quiet=False):
    def reject(w, i):
        if len(w) <= i:
            return "missing"
        x = w[i]
        if (i == 1 and x.role == w[0].role) or (i >= 2 and x.role != w[i % 2].role):
            return "role"
        if not birth and (x.focal != 1-i % 2 or (x.role == 1) != (i % 2 == 0)):
            return "assignment"
        if not x.complete:
            return "incomplete"
        if i and not 100*MS <= x.start - w[i-1].end <= 10*S:
            return "pause"
        if x.tag in FLAGS and x.end >= (FLAGS[x.tag]-30)*S:
            return "release"
        if i % 2 == 0 and x.row in proxy:
            return "credit"
        if x.row in collision:
            return "collision"
        if any(copy(x, y) for y in w[:i] if x.role != y.role):
            return "copy"

    blocks, counts = defaultdict(list), defaultdict(Counter)
    triples, fives = [], []
    for x in sample:
        blocks[x.rec].append(x)
    for rec, block in sorted(blocks.items()):
        assert len({(x.day, x.tag) for x in block}) == 1
        block.sort(key=lambda x: (x.start, x.row))
        for j in range(len(block)):
            w = tuple(block[j:j+5])
            for i, slot in enumerate(("A0", "B0", "A1", "B1", "A2")):
                reason = reject(w, i)
                key = slot + "." + (reason or "pass")
                if i < 3:
                    counts["all"][key] += 1
                else:
                    counts["slow"][key] += 1
                    counts["slow_" + first.cue][key] += 1
                if reason:
                    if details:
                        print("DROP", rec, key, *(x.row for x in w[:i+1]))
                    break
                if i == 2:
                    first = classify(w[:3])
                    triples.append(first)
                    if first.outcome != "slow":
                        break
                if i == 4:
                    fives.append(classify(w))
    assert counts["all"]["A1.pass"] == len(triples)
    assert counts["slow"]["A2.pass"] == len(fives)
    if not quiet:
        for group, n in counts.items():
            if n:
                print("funnel", group, dict(sorted(n.items())))
    order = lambda t: (t.window[0].day, t.window[0].tag, t.window[0].start, t.rows[0])
    return sorted(triples, key=order), sorted(fives, key=order)


def match(cases, exposed, trace=False):
    # Count exposed decisions with any control at each gate before re-use checks.
    controls = [u for u in cases if u.cue != exposed]
    gates = [0] * 6
    used, pairs = set(), []
    for t in cases:
        if t.cue != exposed:
            continue
        a, b = t.window[-3:-1]
        pool = controls
        for i, keep in enumerate((
                lambda u: u.block[0] == a.rec,
                lambda u: u.block[1] == a.role,
                lambda u: u.block[2] == a.n,
                lambda u: 5*max(a.duration, u.window[-3].duration)
                          <= 6*min(a.duration, u.window[-3].duration),
                lambda u: abs(b.end - u.window[-2].end) <= 60*S,
                lambda u: set(t.rows).isdisjoint(u.rows))):
            pool = [u for u in pool if keep(u)]
            gates[i] += bool(pool)
        available = [u for u in pool if u.rows not in used]
        if available:
            u = min(available, key=lambda v: (abs(b.end - v.window[-2].end), v.rows[-2]))
            pairs.append((t, u))
            used.add(u.rows)
    if trace:
        print("any control by segment role count duration time disjoint", *gates)
    return pairs


def disjoint(cases):
    used = set()
    for t in cases:
        if used.isdisjoint(t.rows):
            yield t
            used.update(t.rows)


def rotate(cases):
    last = {t.block: t.cue for t in cases}
    for t in cases:
        yield t._replace(cue=last[t.block])
        last[t.block] = t.cue


def estimate(pairs, target):
    days = defaultdict(list)
    hits = controls = discord = 0
    for t, u in pairs:
        a, b = t.score(target), u.score(target)
        hits += a
        controls += b
        discord += a != b
        days[t.window[0].day].append(a-b)
    rd = round(mean(map(mean, days.values())), 6) if days else "NA"
    return len(pairs), len(days), hits, controls, discord, rd


def compare(cases, exposed, target, groups, birth, details):
    reference = "other" if exposed == "match" else "equal"
    pool = [t for t in cases if t.cue in (exposed, reference)]
    shifted = list(rotate(pool))
    print("contrast", exposed, reference, target,
          "changed cues", sum(t.cue != u.cue for t, u in zip(pool, shifted)))
    print("label exposed reference pairs dates hits controls discordant RD")
    for label, rows in (("primary", pool), ("lead250", [t for t in pool if t.lead >= 250*MS]),
                        ("disjoint", list(disjoint(pool))), ("rotation", shifted)):
        pairs = match(rows, exposed, trace=(label == "primary"))
        n = sum(t.cue == exposed for t in rows)
        print(label, n, len(rows)-n, *estimate(pairs, target))
        if details:
            for i, (t, u) in enumerate(pairs, 1):
                print("PAIR", exposed, label, i, *t.rows, "/", *u.rows,
                      t.score(target), u.score(target))
        if label == "primary":
            if exposed == "short":
                for outcome in ("fast", "repeat"):
                    print(outcome, n, len(rows)-n, *estimate(pairs, outcome))
            for group in groups:
                def member(t):
                    a = t.window[0]
                    return (a.rec if birth else a.day) == group
                sub = [t for t in rows if member(t)]
                m = sum(t.cue == exposed for t in sub)
                print(group, m, len(sub)-m, *estimate([p for p in pairs if member(p[0])], target))
                print("omit", group, *estimate([p for p in pairs if not member(p[0])], target))


def report(panel, raw, tags, details):
    sample = [x for x in raw if x.tag in tags]
    birth = panel == "birth"
    groups = sorted({x.rec if birth else x.day for x in sample})
    print(panel, sorted(tags), "segments, codas, annotated clicks",
          len({x.rec for x in sample}), len(sample), sum(x.n for x in sample))
    collision, proxy = screens(raw, sample)
    triples, fives = select(sample, birth, collision, proxy, details)
    second = [t for t in fives if t.window[1].n < t.window[0].n]
    for stage, cases in (("first", triples), ("all_slow", fives), ("second", second)):
        print(stage, len(cases))
        for cue in sorted({t.cue for t in cases}):
            sub = [t for t in cases if t.cue == cue]
            positions = range(1, len(sub[0].rows), 2)
            matches = [sum(t.rows[i] in proxy for t in sub) for i in positions]
            print(cue, len(sub), dict(Counter(t.outcome for t in sub)),
                  "B proxy by turn", *(["NA"] if birth else matches))
            if stage == "first":
                print("slow fast repeat", *(sum(t.score(y) for t in sub)
                                            for y in ("slow", "fast", "repeat")))
        if details:
            for t in cases:
                w = t.window
                a, b, c = w[-3:]
                p, q = variation(a, c) if a.n == c.n else (0, 0)
                print("CASE", stage, w[0].day, w[0].rec, w[0].role, w[1].role, *t.rows,
                      t.cue, t.outcome, "clicks", *(v.n for v in w), "ns", *(v.duration for v in w),
                      "A_min_gaps_ns", min(a.gaps), min(c.gaps), "A_TV", round(p/q, 6) if q else "NA",
                      "min_lead_ns", t.lead, "proxy_rows", *(v.row for v in w[1::2] if v.row in proxy))
    compare(triples, "short", "slow", groups, birth, details)
    compare(second, "match", "switch", groups, birth, details)
    compare(triples, "long", "slow", groups, birth, details)


def sanity():
    # Synthetic positive controls only. Never include these in a data panel.
    def turns(start, gaps):
        return [Call(start+j, "demo", "demo", "demo", 1+j%2, 1-j%2, (start+j)*S,
                     len(g)+1, tuple(v*MS for v in g))
                for j, g in enumerate(gaps)]

    a, short, slow = (100, 100, 100), (85, 85), (110, 110, 110)
    yes = turns(1, [a, short, slow, (120, 120, 120), (90, 90)])
    no = turns(20, [a, short, slow, (81, 81), a])
    control = turns(40, [a, (80, 80, 80), a])
    first, second = select(yes+no+control, False, set(), set(), False, quiet=True)
    second_pool = [t for t in second if t.window[1].n < t.window[0].n]
    # The last three turns of yes supply another equal-count control.
    assert estimate(match(first, "short"), "slow") == (2, 1, 2, 0, 2, 1)
    assert estimate(match(second_pool, "match"), "switch") == (1, 1, 1, 0, 1, 1)
    assert [t.outcome for t in second] == ["switch", "continue"]


if __name__ == "__main__":
    sanity()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("s19a", type=Path)
    cli.add_argument("s05", type=Path)
    cli.add_argument("--details", action="store_true")
    args = cli.parse_args()
    calls = list(read(args.s19a, S19A))
    dev_days = {x.day for x in calls if x.tag in DEV}
    later = {min(x.tag for x in calls if x.day == day) for day in {x.day for x in calls}-dev_days}
    report("development", calls, DEV, args.details)
    report("replay", calls, later, args.details)
    birth_calls = list(read(args.s05, S05))
    report("birth", birth_calls, {x.tag for x in birth_calls}, args.details)
