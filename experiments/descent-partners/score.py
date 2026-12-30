"""Exact conditional calibration on #3380's published margins. No raw tracks."""
from collections import defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import product
from math import comb
from pathlib import Path
import re

SOURCE = Path(__file__).resolve().parents[1] / "descent-click-forecast/output.txt"
DIGEST = "d297c804d39ca7e93aab8a299db50e08d1d9be8d2f0d2b7ced1237de0991c4f0"
RULES = ("history", "depth", "group")


def margins(label):
    data = SOURCE.read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected version of #3380")
    text = data.decode()
    table = text.split(label + " active zero", 1)[1].split("means", 1)[0]
    rows = re.findall(r"^([0-9-]+) (\d+)/(\d+) (\d+)/(\d+)", table, re.M)
    assert len(rows) == 7
    for date, *fractions in rows:
        hit, active, empty_hit, empty = map(int, fractions)
        line = text.split(date + " [", 1)[1].splitlines()[0]
        shallow, other, deep, a, changed = map(int, re.findall(r"\d+", line))
        assert other == 0 and a == active and shallow + deep == empty
        yield date, (hit, active, empty_hit, shallow, deep, changed)


def completions(hit, active, empty_hit, shallow, deep, changed):
    """Return blocks as (number of rows, active, successes)."""
    group = (shallow + deep + active, active, hit + empty_hit)
    for z in range(max(0, empty_hit - shallow), min(deep, empty_hit) + 1):
        pool = (active + deep, active, hit + z)
        cells = (hit, active - hit, z, deep - z)
        for flips in product(*(range(min(c, changed) + 1) for c in cells)):
            if not 0 <= changed - sum(flips) <= shallow:
                continue
            u, v, w, x = flips
            old = (active - u - v + w + x, active - u - v, hit - u + w)
            quiet = tuple(p - o for p, o in zip(pool, old))
            # All shallow blocks have a=0, so they contribute exactly zero.
            yield ((old, quiet), (pool,), (group,)), (z, *flips)


@cache
def law(blocks):
    counts = {0: 1}
    for n, a, h in blocks:
        out = defaultdict(int)
        for k in range(max(0, a + h - n), min(a, h) + 1):
            ways = comb(h, k) * comb(n - h, a - k)
            for t, count in counts.items():
                out[t + k] += ways * count
        counts = out
    return tuple(sorted(counts.items(), reverse=True))


def support(blocks):
    moving = sum(n for n, a, h in blocks if 0 < a < n)
    scoring = sum(n for n, a, h in blocks if 0 < a < n and 0 < h < n)
    return moving, scoring


@cache
def evaluate(reference, world, observed):
    total = sum(v for t, v in reference)
    tail = sum(v for t, v in reference if t >= observed)
    assert tail > 0
    cutoff = reference[0][0] + 1
    mass = 0
    for t, count in reference:
        if 20 * (mass + count) > total:
            break
        cutoff = t
        mass += count
    rates = []
    for r in (1, 2, 4):
        den = sum(count * r**t for t, count in world)
        num = sum(count * r**t for t, count in world if t >= cutoff)
        rates.append(Fraction(num, den))
    # For the matched rule, fill the remaining size at the first missed score.
    if reference == world:
        assert rates[0] <= Fraction(1, 20)
        for r in (2, 4):
            den = sum(count * r**t for t, count in world)
            num = sum(count * r**t for t, count in world if t >= cutoff)
            rates.append(Fraction(20 * num + (total - 20 * mass) * r**(cutoff - 1), 20 * den))
    return (Fraction(tail, total), *rates)


def span(values):
    lo, hi = min(values), max(values)
    if isinstance(lo, int):
        return f"{lo}:{hi}"
    return f"{float(lo):.6f}:{float(hi):.6f}"


def run(label, omit):
    groups = {date: row for date, row in margins(label) if date != omit}
    observed = sum(row[0] for row in groups.values())
    choices = [list(completions(*row)) for row in groups.values()]
    print(label, "omit", omit, "observed", observed)
    if omit is None:
        print("day   rows   differences   history movable   history scoring")
        for (date, (_, a, _, s, d, m)), options in zip(groups.items(), choices):
            counts = [support(rules[0]) for rules, key in options]
            print(date, a + s + d, m, *map(span, zip(*counts)))
    scores = defaultdict(list)
    best = {}
    for case in product(*choices):
        rules, keys = zip(*case)
        for i, by_group in enumerate(zip(*rules)):
            blocks = tuple(b for part in by_group for b in part)
            ref = law(blocks)
            if i == 0:
                world = ref
            metrics = evaluate(ref, world, observed)
            moving, scoring = zip(*(support(part) for part in by_group))
            row = (sum(moving), sum(map(bool, moving)), sum(scoring), sum(map(bool, scoring)))
            scores[i].append(row + metrics[:6 if i == 0 else 4])
            target = metrics[-1] if i == 0 else metrics[1]
            if i not in best or target > best[i][0]:
                best[i] = target, keys, world
    print(len(scores[0]), "completions | movable rows/groups, scoring rows/groups, p, size, x2, x4, [best x2, x4]")
    for i, name in enumerate(RULES):
        print(name, *map(span, zip(*scores[i])))
        if omit is None:
            print("  witness", *best[i])


if __name__ == "__main__":
    for label in ("raw", "deleted"):
        for omit in (None, "2015-03-31", "2015-03-02"):
            run(label, omit)
