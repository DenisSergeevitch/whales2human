"""Can two linked orders differ by omissions and a change of names?"""

import argparse
import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify  # noqa: E402

TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REGISTRY = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
FAULTS = ("061b", "091a", "078c")
MODES = ("order", "rename", "both", "toB", "toA", "pool", "extra")


@dataclass(frozen=True)
class Link:
    left: tuple
    right: tuple
    labels: tuple
    double: bool = False
    usual: bool = True


def table(path, expected, lf=False):
    data = path.read_bytes()
    if lf:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"CSV checksum differs from {expected}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def calendar(r):
    s = r["Date"].replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
    day, month, year = map(int, s.split("-"))
    return date(year, month, day)


def read(path):
    src = table(path, TABLE)
    registry = table(HERE.parents[1] / "tools" / "coda-pairs.csv", REGISTRY, lf=True)
    links = [r for r in registry if r["table"] == "S19A"]
    assert len(links) == 461 and len(src) == 3933
    loss = Counter()
    seen = Counter()
    candidates = []
    for r in links:
        ends = tuple(sorted((r[p+"tag"].strip(), int(r[p+"line"])) for p in ("", "other_")))
        names = tuple(t for t, _ in ends)
        assert names[0] != names[1]
        a, b = rows = [src[i-2] for _, i in ends]
        assert all(2 <= i <= len(src)+1 and src[i-2]["Tag"].strip() == t for t, i in ends)
        assert calendar(a) == calendar(b)
        if int(r["part"]):
            loss["split"] += 1
            continue
        required = ("TsTo", "Duration", "REC", "Bout", "Whale")
        if any(not x[k].strip() for x in rows for k in required):
            loss["missing"] += 1
            continue
        spans = []
        for x in rows:
            start = Decimal(x["TsTo"])
            spans.append((start, start+Decimal(x["Duration"])))
        if any(t >= e for t, e in spans):
            loss["duration"] += 1
            continue
        block = calendar(a), names, tuple((x["REC"].strip(), x["Bout"].strip()) for x in rows)
        z = Link(*spans, tuple(x["Whale"].strip() for x in rows),
                 bool(r["click_twice"].strip()), bool(int(r["usual_rule"])))
        items = [(names, i) for _, i in ends]
        seen.update(items)
        candidates.append((block, items, z))
    blocks = defaultdict(list)
    for block, items, z in candidates:
        if any(seen[item] > 1 for item in items):
            loss["endpoint"] += 1
        else:
            blocks[block].append(z)
    print("S19A links", len(links), "exclusions", *(f"{k}={loss[k]}" for k in
          ["split", "missing", "duration", "endpoint"]))
    assert sum(map(len, blocks.values())) + loss.total() == len(links)
    return blocks


def relation(s, t, rule):
    if rule == "start":
        return int(s[0] < t[0]) - int(t[0] < s[0])
    guard = Decimal("0.4") if rule == "wide" else Decimal(0)
    return int(s[1]+guard < t[0]) - int(t[1]+guard < s[0])


def edges(links, rule):
    opposite, witnesses = [], []
    for (i, p), (j, q) in combinations(enumerate(links), 2):
        a = relation(p.left, q.left, rule)
        b = relation(p.right, q.right, rule)
        if a*b < 0:
            opposite.append((i, j))
        mismatch = (p.labels[0] == q.labels[0]) != (p.labels[1] == q.labels[1])
        if mismatch and relation(p.left, q.left, "wide") * relation(p.right, q.right, "wide") > 0:
            witnesses.append((i, j))
    return opposite, witnesses


def groups(keys):
    return [len({pair[k] for pair in keys}) for k in (0, 1)]


def classes(used, sizes):
    return len(used) + max(a-b for a, b in zip(sizes, groups(used), strict=True))


def bits(m):
    while m:
        least = m & -m
        yield least.bit_length()-1
        m ^= least


def solve(links, bad):
    """Integer masks. Branch on a whole label cell or a single crossing."""
    n = len(links)
    all_links = (1 << n)-1
    cells = defaultdict(int)
    conflicts = [0]*n
    for i, z in enumerate(links):
        cells[z.labels] |= 1 << i
    for i, j in bad:
        conflicts[i] |= 1 << j
        conflicts[j] |= 1 << i
    sizes = groups(cells)

    @lru_cache(None)
    def ordered(mask):
        candidates = [i for i in bits(mask) if conflicts[i] & mask]
        if not candidates:
            return mask
        i = max(candidates, key=lambda j: (conflicts[j] & mask).bit_count())
        # Keep i and release every conflicting link, or release i.
        keep = (1 << i) | ordered(mask & ~((1 << i) | conflicts[i]))
        drop = ordered(mask & ~(1 << i))
        return max(keep, drop, key=int.bit_count)

    @lru_cache(None)
    def visit(mask, mode):
        if mode == "order":
            return ordered(mask)
        active = [p for p, members in cells.items() if mask & members]
        if mode in ("pool", "extra"):
            cap = max(sizes) + (mode == "extra")
            remove = active if classes(active, sizes) > cap else []
        else:
            remove = []
            for p, q in combinations(active, 2):
                if ((p[0] == q[0] and mode != "toA") or
                        (p[1] == q[1] and mode != "toB")):
                    remove = [p, q]
                    break
        if not remove:
            return mask if mode == "rename" else ordered(mask)
        return max((visit(mask & ~cells[p], mode) for p in remove), key=int.bit_count)

    return {mode: set(bits(visit(all_links, mode))) for mode in MODES}


def score(links, rule, exhaustive=False):
    bad, witnesses = edges(links, rule)
    sets = solve(links, bad)
    verify.check(links, rule, bad, sets, exhaustive)
    n = len(links)
    values = {k: n-len(s) for k, s in sets.items()}
    matching = verify.disjoint(n, witnesses)
    labels = {z.labels for z in links}
    counts = groups(labels)
    extra = classes(labels, counts)-max(counts)
    values.update(n=n, blocks=1, eligible=int(n >= 2 and max(counts) > 1),
                  richer=int(extra > 0), added=extra, pairs=len(witnesses), disjoint=matching)
    assert matching <= values["rename"] <= values["both"]
    assert values["order"] <= values["extra"] <= values["pool"] <= values["both"]
    assert all(values["order"] <= values[k] <= values["both"] for k in ("toB", "toA"))
    return values, (n, len(labels), *counts, extra)


def example():
    return [
        Link((0, 1), (0, 1), (0, 1)),
        Link((3, 4), (3, 4), (0, 0)),
        Link((6, 7), (6, 7), (1, 0)),
    ]


def tests():
    from random import Random
    rng = Random(3074)
    out, _ = score(example(), "main", True)
    assert (out["order"], out["both"], out["pool"], out["extra"]) == (0, 1, 1, 0)
    for i in range(60):
        def span():
            t = rng.randrange(8)
            return t, t + rng.randrange(1, 5)
        test = [Link(span(), span(), (rng.randrange(3), rng.randrange(3)))
                for _ in range(1+i % 7)]
        score(test, ("main", "wide", "start")[i % 3], True)
    # Different extra positions never alter a common subsequence of events.
    a = [0, 1, 2, 4, 6]
    b = [0, 3, 4, 5, 6]
    linked = [Link((a.index(k), a.index(k)+1), (b.index(k), b.index(k)+1),
                   (k % 3, 9-k % 3)) for k in sorted(set(a) & set(b))]
    assert score(linked, "start", True)[0]["both"] == 0
    print("62 artificial blocks passed, including every subset in each")


def report(blocks, rule, title):
    totals = Counter()
    days = defaultdict(Counter)
    details = []
    for key, block in sorted(blocks.items()):
        if not block:
            continue
        scores, detail = score(block, rule)
        totals.update(scores)
        days[key[0]].update(scores)
        details.append(detail)
    columns = ["n", "blocks", "order", "rename", "both", "toB", "toA", "pool", "extra",
               "eligible", "richer", "added", "pairs", "disjoint"]
    print(title, "date", *columns)
    for j, v in enumerate(days.values(), 1):
        print(j, *(v[k] for k in columns))
    print("total", *(totals[k] for k in columns))
    effect = [int(v["both"] > v["order"]) for v in days.values()]
    certified = sum(v["disjoint"] > v["order"] for v in days.values())
    support = sum(v["n"] >= 10 for v in days.values()) >= 4 and sum(
        v["eligible"] > 0 for v in days.values()) >= 3
    print("dates with excess, dates certified by disjoint pairs, support",
          sum(effect), certified, support)
    print("pooled / date-average release fractions")
    for mode in MODES:
        print(mode, f"{totals[mode]/totals['n']:.6f}",
              f"{mean(v[mode]/v['n'] for v in days.values()):.6f}")
    if title == "primary":
        print("decision", ("held on linked dates" if sum(effect) >= 3 else "retire")
              if support else "inconclusive")
        print("largest by links", 1+max(range(len(days)), key=lambda j: list(days.values())[j]["n"]))
        print("omit date, dates with excess, pooled excess, date-average excess")
        values = list(days.values())
        for j in range(len(values)):
            left = values[:j] + values[j+1:]
            gap = [v["both"]-v["order"] for v in left]
            print(j+1, sum(effect)-effect[j], f"{sum(gap)/sum(v['n'] for v in left):.6f}",
                  f"{mean(x/v['n'] for x, v in zip(gap, left, strict=True)):.6f}")
        print("per block count of extra fine labels", sorted(Counter(d[-1] for d in details).items()))
        print("sum per-block roster, with pooling", sum(max(d[2:4]) for d in details),
              sum(d[1] for d in details))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    tests()
    blocks = read(args.s19a)
    counts = defaultdict(Counter)
    for (day, pair, _), v in blocks.items():
        counts[day][pair] += len(v)
    print("eligible tag pairs, dates", sum(map(len, counts.values())), len(counts))
    best = {d: min(row, key=lambda k: (-row[k], k)) for d, row in counts.items()}
    report(blocks, "main", "primary")
    report(blocks, "start", "start")
    report(blocks, "wide", "wide")
    report({k: v for k, v in blocks.items() if k[1] == best[k[0]]}, "main", "one pair")
    report({k: [z for z in v if not z.double] for k, v in blocks.items()}, "main", "no double")
    report({k: [z for z in v if z.usual] for k, v in blocks.items()}, "main", "usual")
    report({k: v for k, v in blocks.items() if not any(t.endswith(FAULTS) for t in k[1])},
           "main", "drop faults")


if __name__ == "__main__":
    main()
