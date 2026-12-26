"""T-3047 exploratory. Rebuild entry with fixed start times and rotating slots."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Archive, FORK, S, num, score


def outcome(rr, t):
    follow = False
    for r in rr:
        if t < r.start <= t+4*S and r.focal is None:
            return -1
        if t < r.start <= t+4*S and r.focal == 1:
            return 1
        follow |= t+4*S < r.start <= t+34*S
    return 0 if follow else -1


def offsets(data, block):
    rr = data.blocks[block]
    times = Counter(x.start for x in data.tags[block[0]])
    aa = [x for x in rr if x.focal == 0]
    labels = [data.slot(r) for r in aa]
    y = [outcome(rr, r.start) for r in aa]
    overlap = [(i, j) for i, j in combinations(range(len(aa)), 2)
               if aa[i].complete and aa[j].complete and aa[j].start <= aa[i].end]
    result = []
    for k in range(len(labels)):
        slots = labels[k:]+labels[:k]
        nbad = sum(slots[i] == slots[j] for i, j in overlap)
        for x, v in zip(aa, slots):
            data.slots[x.line] = v
        n = Counter()
        hits = Counter()
        for r, reply in zip(aa, y):
            p = data.prefix(r, rr, times, 7, 4, False, False, False)
            if isinstance(p, tuple) and reply >= 0:
                n[p[0]] += 1
                hits[p[0]] += reply
        a, b = n["first"], n["repeat"]
        if not a*b:
            result.append((nbad, (0, 0, 0)))
        else:
            result.append((nbad, (Q(b*hits["first"]-a*hits["repeat"], a+b), Q(a*b, a+b), a)))
    for x, v in zip(aa, labels):
        data.slots[x.line] = v
    return result


def exact(space):
    freq = [list(Counter(g).items()) for g in space]
    for chosen in product(*freq):
        values, counts = zip(*chosen)
        yield tuple(map(sum, zip(*values))), prod(counts)


def sample(space):
    rng = Random(3047)
    draws = [[(float(a), float(w), n) for a, w, n in group] for group in space]
    for _ in range(50000):
        yield tuple(map(sum, zip(*(rng.choice(g) for g in draws)))), 1


def diagnostics(options, cases, fork, screen):
    cohort = [c for c in cases if not fork or c.who == FORK]
    actual, matched = score(cohort)
    need = sum(c.arm == "first" for c in matched)
    space = [[v for cost, v in g if not screen or cost <= g[0][0]] for g in options]
    a, b, n = map(sum, zip(*(g[0] for g in space)))
    assert n == need and a/b == actual
    total = missing = tail = supported = both = 0
    acc = 0.
    for (value, weight, n), count in (exact(space) if fork else sample(space)):
        total += count
        if not weight:
            missing += count
            continue
        delta = float(value/weight)
        acc += delta*count
        low = delta <= float(actual)+1e-12
        tail += count*low
        supported += count*(n >= need)
        both += count*(low and n >= need)
    if fork:
        assert total == prod(map(len, space))
    print("FORK" if fork else "all", "screen" if screen else "all-offsets",
          len(space), need, num(actual), total, missing, num(acc/(total-missing)),
          tail, supported, both, num(tail/(total-missing)), num(both/supported))


def next_role(d, c):
    t = c.now.start
    nexts = [r for r in d.blocks[c.block] if t < r.start <= t+4*S]
    if not nexts:
        return "none"
    r = nexts[0]
    if r.focal is None or (len(nexts) > 1 and r.start == nexts[1].start):
        return "unclear"
    if r.focal == 1:
        return "B"
    if d.slot(r) == d.slot(c.now):
        return "current"
    return "previous" if d.slot(r) == d.slot(c.a) else "other"


def later(d, c):
    t = c.now.start
    rr = d.blocks[c.block]
    window = [r for r in rr if t+4*S < r.start <= t+8*S]
    for r in window:
        if r.focal is None:
            return "unknown"
        if r.focal == 1:
            return "by8"
    return "no-mark" if any(t+8*S < r.start <= t+38*S for r in rr) else "unknown"


def turns(d, rows):
    used = score(rows)[1]
    for arm in ("first", "repeat"):
        group = [c for c in used if c.arm == arm]
        print(arm, "next", sorted(Counter(next_role(d,c) for c in group).items()))
    updated = [replace(c, y=int(next_role(d,c) == "B")) for c in used]
    print("B next vs B by 4s", num(score(updated)[0]), num(score(used)[0]))
    print("first without prompt B", sorted(Counter(
        later(d,c) for c in used if c.arm == "first" and not c.y).items()))
    for c in used:
        if c.arm != "first" or c.who != FORK:
            continue
        before = [r for r in d.blocks[c.block] if r.start < c.now.start]
        if len({d.slot(r) for r in before if r.focal == 0}) != 1:
            continue
        print(c.date, "overlaps B, next, by4, later", c.b.end > c.now.start,
              next_role(d,c), c.y, "-" if c.y else later(d,c))


def run(root):
    data = Archive(root)
    rows = data.cases()
    choices = {k: offsets(data, k) for k, rr in sorted(data.blocks.items())
               if any(r.focal == 1 for r in rr)
               and len({data.slot(r) for r in rr if r.focal == 0}) > 1}
    assert data.cases() == rows
    for fork in (False, True):
        opts = [g for k, g in choices.items() if not fork or data.ids[k[0]] == FORK]
        print("panel variant blocks matched-first observed total undefined mean",
              "low enough both low/defined both/enough")
        for screen in (False, True):
            diagnostics(opts, rows, fork, screen)
        turns(data, [c for c in rows if not fork or c.who == FORK])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
