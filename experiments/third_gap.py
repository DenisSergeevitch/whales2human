"""T-384. A third interval forecast using only the receiver tag clock."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from fractions import Fraction as F
from itertools import accumulate, groupby
from pathlib import Path
from statistics import fmean, median
from typing import NamedTuple

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = "106a 114b 119b 061b 078a 085a 090a".split()
MS = 1000000


class Call(NamedTuple):
    key: int
    rec: str
    focal: bool
    clicks: tuple
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]


class Example(NamedTuple):
    b: Call
    a: Call
    lead: int | None
    ratio: float | None
    clash: bool


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S19A retagged table")
    recs = defaultdict(list)
    with path.open(encoding="utf8", newline="") as f:
        for k, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"][2:5] not in {t[:3] for t in TAGS}:
                continue
            focal = int(r["Whale"]) == 1
            assert focal == (float(r["Focal"]) == 1) and r["Tag"] == r["REC"][:6]
            gaps = []
            for i in range(1, min(int(float(r["nClicks"])), 41)):
                g = round(float(r[f"ICI{i}"])*10**9)
                if g <= 0:
                    break
                gaps.append(g)
            t = round(float(r["TsTo"])*10**9)
            times = tuple(accumulate(gaps, initial=t))
            recs[r["REC"]].append(Call(k, r["REC"], focal, times, tuple(gaps)))
    return recs


def screen(recs):
    focal = defaultdict(list)
    for calls in recs.values():
        for c in calls:
            if c.focal and len(c.gaps) >= 2:
                focal[c.tag[:3]].append(c)
    training, trials = [], []
    for tag in TAGS:
        rivals = [c for c in focal[tag[:3]] if c.tag != tag]
        counts = Counter()
        for rec, calls in recs.items():
            if rec[2:6] != tag:
                continue
            marks = sorted((t, c.key) for c in calls for t in c.clicks)
            times = [t for t, k in marks]

            def clash(c, t, limit):
                left = bisect_left(times, t-2*MS)
                right = bisect_right(times, min(t+2*MS, limit))
                return any(k != c.key for u, k in marks[left:right])

            for b in calls:
                if not b.focal:
                    continue
                counts["B"] += 1
                if len(b.gaps) < 2:
                    counts["short"] += 1
                    continue
                decision = b.clicks[2]
                if any(max(abs(b.gaps[i]-v.gaps[i]) for i in (0, 1)) <= 2*MS
                       for v in rivals):
                    counts["dispute"] += 1
                    continue
                if any(clash(b, t, decision) for t in b.clicks[:3]):
                    counts["collision"] += 1
                    continue
                if len(b.gaps) >= 3:
                    training.append(b)
                    counts["pool"] += 1
                candidates = [c for c in calls if not c.focal
                              and 0 < b.clicks[0]-c.clicks[0] <= 3000*MS]
                if not candidates:
                    counts["no A"] += 1
                    continue
                a = max(candidates, key=lambda c: c.clicks[0])
                if (b.clicks[0]-a.clicks[0] <= 2*MS or
                        sum(c.clicks[0] == a.clicks[0] for c in candidates) > 1):
                    counts["ambiguous"] += 1
                    continue
                if len(b.gaps) < 3:
                    counts["missing target"] += 1
                    continue
                ratio = lead = None
                if len(a.gaps) < 3:
                    counts["no A4"] += 1
                else:
                    lead = decision-a.clicks[3]
                    if lead < 0:
                        counts["after B4" if a.clicks[3] > b.clicks[3] else "during"] += 1
                    elif any(clash(a, t, decision) for t in a.clicks[:4]):
                        counts["A collision"] += 1
                    else:
                        ratio = min(2, max(.25, 2*a.gaps[2]/sum(a.gaps[:2])))
                        counts["eligible" if lead >= 20*MS else "guard"] += 1
                t = b.clicks[3]
                trials.append(Example(b, a, lead, ratio, clash(b, t, t+2*MS)))
        print("screen", tag, dict(counts))
    return training, trials


def baseline(pool, tests, drop=None):
    out = {}
    for r in tests:
        b = r.b

        def distance(c):
            return abs(b.gaps[0]-c.gaps[0])+abs(b.gaps[1]-c.gaps[1]), c.key

        peers = sorted((c for c in pool if c.tag not in (drop, b.tag)), key=distance)[:25]
        assert len(peers) == 25
        out[b.key] = min(500, median(c.gaps[2] for c in peers)/MS)
    return out


def evaluate(tests, base, guard=20, details=False):
    usable = [r for r in tests if r.ratio is not None and r.lead >= guard*MS]
    ratios = defaultdict(list)
    for r in usable:
        ratios[r.b.rec].append(r.ratio)
    scores = defaultdict(list)
    for r in tests:
        b = r.b
        p = base[b.key]
        y = min(500, b.gaps[2]/MS)

        def move(ratio):
            return min(500, .75*p+.25*sum(b.gaps[:2])/(2*MS)*ratio)

        use = r.ratio is not None and r.lead >= guard*MS
        pred = move(r.ratio) if use else p
        rot = abs(pred-y)
        if use and len(ratios[b.rec]) > 1:
            group = ratios[b.rec]
            # Each other usable event occupies this slot exactly once.
            rot = (sum(abs(move(v)-y) for v in group)-rot)/(len(group)-1)
        errors = (abs(p-y), abs(pred-y), rot, abs(min(500, b.gaps[1]/MS)-y))
        scores[b.tag].append(errors)
        if details:
            print("trial", b.tag, b.key, r.a.key, r.lead/MS if r.lead is not None else "-",
                  int(use), int(r.clash), y, p, pred, rot)
    means = []
    for tag, values in sorted(scores.items()):
        avg = tuple(map(fmean, zip(*values)))
        means.append(avg)
        if details:
            changed = [r for r in usable if r.b.tag == tag]
            print("date", tag, len(values), len(changed), len({r.a.key for r in changed}),
                  sum(x > y for x, y, *_ in values), sum(x < y for x, y, *_ in values), *avg)
    overall = tuple(map(fmean, zip(*means)))
    return len(tests), len(usable), len({r.b.tag for r in usable}), *overall


def ceiling(tests, base):
    """Each guard selects a prefix in descending order of available lead."""
    counts = Counter(r.b.tag for r in tests)
    lines = []
    knots = {F(0), F(1)}
    cap = 500*MS
    for r in tests:
        if r.ratio is None:
            continue
        b, a = r.b, r.a
        p = round(base[b.key]*MS)
        y = min(cap, b.gaps[2])
        ratio = min(F(2), max(F(1, 4), F(2*a.gaps[2], sum(a.gaps[:2]))))
        slope = F(sum(b.gaps[:2]), 2)*ratio-p
        if slope:
            for target in (y, cap):
                w = (target-p)/slope
                if 0 < w < 1:
                    knots.add(w)
        lines.append((r.lead, p, y, slope, counts[b.tag]))
    groups = [(lead, list(g)) for lead, g in groupby(sorted(lines, reverse=True),
                                                     key=lambda line: line[0])]
    best = fixed = (F(0), F(0), 0)
    for w in sorted(knots):
        total = at_guard = F(0)
        for lead, group in groups:
            for _, p, y, slope, n in group:
                loss = abs(min(cap, p+w*slope)-y)
                total += F(abs(p-y)-loss)/(n*len(counts)*MS)
            best = max(best, (total, w, lead))
            if lead >= 20*MS:
                at_guard = total
        fixed = max(fixed, (at_guard, w, 20*MS))
    print("ceiling", len(tests), len(groups)+1, len(knots),
          *(float(x) for x in best[:2]), best[2]/MS, *(float(x) for x in fixed[:2]))


def pulse_check(path, tests, base):
    updates = [r for r in tests if r.ratio is not None and r.lead >= 20*MS]
    keys = {c.key for r in updates for c in (r.a, r.b)}
    pulses = {}
    with path.open(encoding="utf8", newline="") as f:
        for k, row in enumerate(csv.DictReader(f), 2):
            if k not in keys:
                continue
            v = [float(row[f"IPI{i}"] or 0) for i in (1, 2, 3)]
            if all(1 <= x <= 7 for x in v) and max(v)-min(v) <= .30+1e-12:
                pulses[k] = median(v)
    measured = [r for r in updates if r.b.key in pulses and r.a.key in pulses]
    subset = [r for r in measured if abs(pulses[r.b.key]-pulses[r.a.key]) > .10+1e-12]
    print("pulse", len(measured), len(subset), Counter(r.b.tag for r in subset),
          *evaluate(subset, base)[3:5])
    print("pulse example", pulses[3310], pulses[3311])
    print("pulse without example", *evaluate([r for r in subset if r.b.key != 3311], base)[3:5])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("table", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    pool, tests = screen(read(args.table))
    base = baseline(pool, tests)
    print("primary", *evaluate(tests, base, details=args.details))
    for guard in (0, 50, 100, 200):
        print("guard", guard, *evaluate(tests, base, guard))
    print("clear target", *evaluate([r for r in tests if not r.clash], base))
    for tag in TAGS:
        subset = [r for r in tests if r.b.tag != tag]
        print("omit", tag, *evaluate(subset, base))
        print("refit", tag, *evaluate(subset, baseline(pool, subset, tag)))
    ceiling(tests, base)
    ceiling([r for r in tests if r.b.key != 3311], base)
    pulse_check(args.table, tests, base)
