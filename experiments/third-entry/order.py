"""Post-score checks of order, overlap and matched support, T-3047."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Archive, FORK, S, score, report, summary, num, groups


def rotations(items):
    # Convolve exact weighted numerators. Identity is included.
    hist = Counter({Q(0): 1})
    total = 0
    for block in groups(items, lambda c: c.block).values():
        n = len(block)
        ix = [i for i, c in enumerate(block) if c.arm == "first"]
        total += Q(len(ix)*(n-len(ix)), n)
        center = Q(len(ix)*sum(c.y for c in block), n)
        offsets = [sum(block[(i+k) % n].y for i in ix)-center for k in range(n)]
        new = Counter()
        for v, count in hist.items():
            for q in offsets:
                new[v+q] += count
        hist = new
    assert sum(k*n for k, n in hist.items()) == 0
    threshold = score(items)[0]*total
    low = sum(n for k, n in hist.items() if k <= threshold)
    print("cyclic at or below, total, share", low, hist.total(), num(Q(low, hist.total())))


def changes(items):
    for mode in ("drop-first", "flip-first", "flip-repeat"):
        vals = []
        for i, x in enumerate(items):
            if not mode.endswith(x.arm):
                continue
            patch = [] if mode.startswith("drop") else [replace(x, y=1-x.y)]
            vals.append(score(items[:i]+patch+items[i+1:])[0])
        print(mode, len(vals), num(min(vals)), num(max(vals)))


def compare_times(rows, used):
    first = [c for c in used if c.arm == "first"]
    for direction in (-1, 1):
        repeats = [c for c in rows if c.arm == "repeat" and any(
            c.block == x.block and direction*(c.now.start-x.now.start) > 0 for x in first)]
        # For block comparisons keep all matched firsts. In blocks with
        # multiple firsts a repeat must be on that side of at least one.
        report("prior" if direction < 0 else "later", first+repeats)
        for threshold in (0, 11):
            freq = Counter()
            for c in first:
                pool = [r for r in repeats if r.block == c.block and
                        direction*(r.now.start-c.now.start) > threshold*S]
                if not pool:
                    freq["none"] += 1
                else:
                    j = min(pool, key=lambda r: (abs(r.now.start-c.now.start), r.now.line))
                    freq["unknown" if j.y < 0 else str(c.y-j.y)] += 1
            print("nearest direction threshold counts", direction, threshold, sorted(freq.items()))


def common(rows):
    shared = []
    totals, weights = [0, 0, 0], 0
    for rr in groups([c for c in rows if c.y >= 0], lambda c: c.block).values():
        arms = groups(rr, lambda c: c.arm)
        if len(arms) != 3:
            continue
        shared.extend(rr)
        print("common", rr[0].now.tag, rr[0].block[-1], summary(rr))
        means = {k: Q(sum(c.y for c in v), len(v)) for k, v in arms.items()}
        w = 1/sum(Q(1, len(v)) for v in arms.values())
        weights += w
        a, b, r = (means[k] for k in ("first", "back", "repeat"))
        totals = [t+w*u for t, u in zip(totals, (a-r, b-r, a-b))]
    if weights:
        print("common weights first-repeat back-repeat first-back", *[num(t/weights) for t in totals])
        fb = [replace(x, arm="repeat") if x.arm == "back" else x
              for x in shared if x.arm != "repeat"]
        print("two-arm weights", *(num(d) for d in
              (score(shared)[0], score(shared, ("back",))[0], score(fb)[0])))
    else:
        print("no three-arm support")


def run(root):
    d = Archive(root)
    rows = d.cases()
    third, later, full = [], [], []
    for c in rows:
        rr = d.blocks[c.block]
        earlier = [r for r in rr if r.start < c.now.start]
        slots = {d.slot(r) for r in earlier if r.focal == 0}
        unk = any(r.focal is None for r in earlier)
        if len(slots) == 1 and not unk:
            third.append(c)
        elif len(slots) >= 2:
            later.append(c)
        if rr[0].start <= c.now.start-7*S:
            full.append(c)
        if c.arm == "first":
            print("first tag bout earlier slots unknown Y", c.now.tag, c.block[-1], len(slots), unk, c.y)
    print("comparison strata dates IDs treated N delta lower upper")
    for label, filt in [("all", lambda c: True), ("FORK", lambda c: c.who == FORK),
                        ("others", lambda c: c.who != FORK)]:
        print(label)
        panel = list(filter(filt, rows))
        selected = list(filter(filt, third))
        print("third raw", summary(selected))
        used3 = report("third", selected)
        print("third matched", summary(used3))
        report("later-number", list(filter(filt, later)))
        report("third-twice", [c for c in selected if min(c.counts) >= 2])
        used = score(panel)[1]
        print("original matched", summary(used))
        print("at least 7 seconds", summary([c for c in used if c in full]))
        print("overlapping target with another matched case", summary([c for c in used if any(
            r.block == c.block and 0 < abs(r.now.start-c.now.start) < 4*S for r in used)]))
        rotations(used)
        changes(used)
        compare_times(panel, used)
        common(panel)
    for day in sorted({c.date for c in rows if c.who == FORK}):
        sub = [c for c in third if c.date == day and c.who == FORK]
        print("FORK", day, "raw", summary(sub))
        print("matched", summary(report("third-"+day, sub)))
    for day in sorted({c.date for c in rows if c.arm in ("back", "first")}):
        print("three arms omit", day)
        common([c for c in rows if c.date != day])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
