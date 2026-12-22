"""W04. Do the gaps after click four repeat across bouts, as in one call type,
or scatter, as when calls from two voices are merged into one row?

--calibrate uses planted merges and ordinary calls only. It never reads a gap
after the third from a W04-eligible row with seven or more clicks.
"""
import argparse
import csv
import math
import random
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import median

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29",
         "sw061": "2015-03-02", "sw078": "2015-03-19", "sw085": "2015-03-26",
         "sw090": "2015-03-31"}
BOUT = 300_000      # ms between starts on one tag before two calls may be compared
NEAR = 300          # ms from the end of one call to the start of the next voice
FLOOR = 15          # ms, shortest gap allowed in a planted merge (W04's own floor)
LIMIT = math.log(1.05)
STRONG = "2015-03-02"


class Row:
    def __init__(self, line, rec, role, start, gaps):
        self.line, self.rec, self.role, self.start, self.gaps = line, rec, role, start, gaps
        self.tag, self.date = rec[:6], DATES[rec[:5]]
        self.n = len(gaps) + 1
        self.eligible, self.sharp = opening(gaps)


def opening(g):
    ok = len(g) >= 3 and g[0] >= 220 and g[1] >= 220 and 15 <= g[2] < 160
    return ok, ok and 6 * g[2] < g[0] + g[1]


def load(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Expected the pinned S01 dialogue CSV")
    rows = []
    with path.open(newline="", encoding="utf-8") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            if r["REC"][:5] not in DATES or r["REC"][:6] == "sw119c":
                continue
            # microsecond rounding keeps the published 160 ms boundary exact
            gaps = [round(float(r[f"ICI{i}"]) * 1000, 4) for i in range(1, int(r["nClicks"]))]
            if gaps and min(gaps) > 0:
                rows.append(Row(line, r["REC"], r["Whale"], float(r["TsTo"]) * 1000, gaps))
    return rows


def unique(rows):
    """Keep the first view of a call seen on several tags (the W01/W04 rule)."""
    seen, kept = defaultdict(list), []
    for r in rows:
        if r.n < 4:
            continue
        same = seen[r.date, r.n]
        if any(k.tag != r.tag and all(abs(a - b) < 2 for a, b in zip(k.gaps, r.gaps))
               for k in same):
            continue
        same.append(r)
        kept.append(r)
    return kept


def comparable(a, b):
    """Another date, or the same tag at least BOUT apart. Two tags on one date never."""
    return a.date != b.date or (a.tag == b.tag and abs(a.start - b.start) >= BOUT)


def masks(layout):
    return [[j for j, b in enumerate(layout) if j != i and comparable(a, b)]
            for i, a in enumerate(layout)]


def distance(a, b):
    return max(abs(math.log(x / y)) for x, y in zip(a, b))


def nearest(tails, mask):
    return [min((distance(t, tails[j]) for j in m), default=None) for t, m in zip(tails, mask)]


def merge(a, b, offset):
    marks = sorted(list(accumulate(a, initial=0)) + list(accumulate(b, initial=offset)))
    return [y - x for x, y in zip(marks, marks[1:])]


def usable(g):
    return len(g) >= 6 and min(g[:6]) >= FLOOR and opening(g)[1]


def merges(rows):
    """Natural merges at their real offsets, and the material for shuffled ones."""
    parts = [r for r in rows if not (r.eligible and r.n >= 7)]
    by = defaultdict(list)
    for r in parts:
        by[r.rec].append(r)
    natural, pairs = [], 0
    offsets = []
    for group in by.values():
        group.sort(key=lambda r: (r.start, r.line))
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                offset = b.start - a.start
                if offset - sum(a.gaps) >= NEAR:
                    break
                if a.role == b.role:
                    continue
                pairs += 1
                offsets.append(offset)
                g = merge(a.gaps, b.gaps, offset)
                if usable(g) and not any(d == a.date and all(abs(x - y) < 2 for x, y in zip(g, h))
                                         for d, h in natural):
                    natural.append((a.date, g))
    return [g for _, g in natural], parts, offsets, pairs


def shuffled(parts, offsets, rng, count):
    out = []
    while len(out) < count:
        g = merge(rng.choice(parts).gaps, rng.choice(parts).gaps, rng.choice(offsets))
        if usable(g):
            out.append(g)
    return out


def quantile(values, p):
    return sorted(values)[min(len(values) - 1, int(p * len(values)))]


def draws(pool, mask, rng, reps, other=None, share=0):
    """Median nearest distance for random sets placed in the real rows' layout."""
    out, k = [], round(share * len(mask))
    for _ in range(reps):
        tails = [g[3:6] for g in rng.sample(pool, len(mask) - k)]
        if k:
            tails += [g[3:6] for g in rng.sample(other, k)]
        rng.shuffle(tails)
        out.append(median(d for d in nearest(tails, mask) if d is not None))
    return out


def controls(rows, kept, layout, reps, seed):
    rng = random.Random(seed)
    natural, parts, offsets, pairs = merges(rows)
    shuffle = shuffled(parts, offsets, rng, 3000)
    intact = [r.gaps for r in kept if not r.eligible and r.n in (7, 8)]
    print(f"near pairs {pairs}, natural sharp merges {len(natural)}, ordinary 7-8 click calls {len(intact)}")
    result = {}
    for name, use in (("all dates", layout),
                      ("without " + STRONG, [r for r in layout if r.date != STRONG])):
        mask = masks(use)
        print(f"{name}: {len(use)} rows, {sum(bool(m) for m in mask)} with a comparable row")
        sets = {"natural": draws(natural, mask, rng, reps),
                "shuffled": draws(shuffle, mask, rng, reps),
                "ordinary": draws(intact, mask, rng, reps)}
        for key, v in sets.items():
            print(f"  {key:9s} 1/5/50/95/99%:", *(f"{quantile(v, p):.3f}" for p in (.01, .05, .5, .95, .99)))
        result[name] = {"one": min(quantile(sets[k], .01) for k in ("natural", "shuffled")),
                        "five": min(quantile(sets[k], .05) for k in ("natural", "shuffled")),
                        "sets": sets}
        for share in (0, .25, .5, .75):
            v = draws(intact, mask, rng, reps, natural, share)
            print(f"  {share:.0%} natural merges among ordinary: below 1% point {sum(x < result[name]['one'] for x in v) / reps:.3f},"
                  f" below 5% point {sum(x < result[name]['five'] for x in v) / reps:.3f}")
    return result, natural, shuffle, intact


def support(layout, natural, shuffle, intact, reps, seed):
    """How often a planted row finds a match by chance, for several tolerances."""
    rng = random.Random(seed + 1)
    mask = masks(layout)
    grid = (1.02, 1.03, 1.04, 1.05, 1.06, 1.08, 1.10, 1.15)
    print("  tolerance", *(f"{f:.2f}" for f in grid))
    for name, pool in (("natural", natural), ("shuffled", shuffle), ("ordinary", intact)):
        found = [d for _ in range(reps)
                 for d in nearest([g[3:6] for g in rng.sample(pool, len(mask))], mask)
                 if d is not None]
        print(f"  {name:9s}", *(f"{sum(d <= math.log(f) for d in found) / len(found):.3f}" for f in grid))


def rescore(kept, reached):
    """The published W04 comparison with a given set of rows counted as sevens."""
    eligible = [r for r in kept if r.eligible]
    mild = [r for r in eligible if not r.sharp]
    out = defaultdict(lambda: [0, 0, 0.0])
    for s in (r for r in eligible if r.sharp):
        peers = []
        for p in mild:
            if p.date == s.date and all(max(x, y) / min(x, y) <= 1.15
                                        for x, y in zip(s.gaps[:2], p.gaps[:2])):
                peers.append((sum(math.log(x / y) ** 2 for x, y in zip(s.gaps[:2], p.gaps[:2])),
                              p.line, p))
        if peers:
            top = [p for *_, p in sorted(peers, key=lambda x: x[:2])[:3]]
            cell = out[s.date]
            cell[0] += s.line in reached
            cell[1] += 1
            cell[2] += sum(p.line in reached for p in top) / len(top)
    return out


def show(label, cells):
    o, n, e = (sum(c[i] for c in cells.values()) for i in range(3))
    print(f"{label}: {o}/{n} vs {e:.4f}")
    for date in sorted(cells):
        print(f"  {date} {cells[date][0]}/{cells[date][1]} vs {cells[date][2]:.4f}")
    return o, n, e


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--calibrate", action="store_true")
    p.add_argument("--reps", type=int, default=1000)
    p.add_argument("--seed", type=int, default=20261222)
    a = p.parse_args()
    rows = load(a.csv)
    kept = unique(rows)
    sevens = [r for r in kept if r.eligible and r.n >= 7]
    sharp = [r for r in sevens if r.sharp]
    count = Counter((r.sharp, r.n >= 7) for r in kept if r.eligible)
    base = (count[True, True], count[True, True] + count[True, False],
            count[False, True], count[False, True] + count[False, False])
    print("sharp {}/{}, mild {}/{}".format(*base))
    if base != (30, 63, 18, 368):
        raise SystemExit("Baseline differs from W04. Stop.")
    ref, natural, shuffle, intact = controls(rows, kept, sharp, a.reps, a.seed)
    print("chance support, layout of all", len(sevens), "sevens")
    support(sevens, natural, shuffle, intact, 200, a.seed)
    if a.calibrate:
        return

    print("\nRESULT")
    near = nearest([r.gaps[3:6] for r in sharp], masks(sharp))
    for r, d in sorted(zip(sharp, near), key=lambda x: x[0].line):
        print(f"  row {r.line} {r.date} n={r.n} gaps4-6", *(f"{g:.0f}" for g in r.gaps[3:6]),
              "nearest", "none" if d is None else f"{d:.3f}")
    stats = {}
    for name in ref:
        use = [r for r in sharp if name == "all dates" or r.date != STRONG]
        s = median(d for d in nearest([r.gaps[3:6] for r in use], masks(use)) if d is not None)
        stats[name] = s
        tail = {k: sum(x <= s for x in v) / a.reps for k, v in ref[name]["sets"].items()}
        print(f"{name}: S = {s:.4f}; share of sets at or below:", tail)
    both = list(ref)
    if stats[both[0]] < ref[both[0]]["one"] and stats[both[1]] < ref[both[1]]["five"]:
        verdict = "REPEATS"
    elif stats[both[0]] >= ref[both[0]]["five"]:
        verdict = "SCATTERS"
    else:
        verdict = "UNRESOLVED"
    print("verdict", verdict)

    print("\nRESCORE")
    show("as annotated", rescore(kept, {r.line for r in sevens}))
    near = nearest([r.gaps[3:6] for r in sevens], masks(sevens))
    ok = {r.line for r, d in zip(sevens, near) if d is not None and d <= LIMIT}
    print("supported sharp {}/{}, mild {}/{}".format(
        sum(r.line in ok for r in sharp), len(sharp),
        sum(r.line in ok for r in sevens if not r.sharp), len(sevens) - len(sharp)))
    cells = rescore(kept, ok)
    o, _, e = show("only supported sevens count", cells)
    best = max(cells.values(), key=lambda c: c[0] - c[2])
    holds = o >= 2 * e and o - e >= 3 and (o - best[0]) > (e - best[2])
    print("rescore", "HOLDS" if holds else "FAILS" if o - e <= 1 or o <= 1.25 * e else "INCONCLUSIVE")


if __name__ == "__main__":
    main()
