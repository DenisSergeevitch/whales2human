"""Rebuild choices and exhaust each connected set of movable rows."""

import sys
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import verify


def domains(rows, r):
    # Directly enumerate integer positions of click two, measured from click one.
    out = {}
    for i, row in rows.items():
        end = row.x + row.y
        lo = max(row.x - r, 20000, end - 600000)
        hi = min(row.x + r, 600000, end - 20000)
        options = set()
        for pos in range(lo, hi + 1):
            order = (2 * pos > end) - (2 * pos < end)
            options.add(order)
        out[i] = options
    return out


def exhaustive(part, allowed):
    components = []
    for ids, _, _ in part:
        active = {i for i in ids if len(allowed[i]) > 1}
        if active:
            for other in components.copy():
                if active & other:
                    active |= other
                    components.remove(other)
            components.append(active)
    # Score the fixed choices once. Within each remaining block enumerate
    # every joint assignment, even if it gives the same votes as another.
    blocks = defaultdict(list)
    for ids, odds, y in part:
        key = next((k for k, s in enumerate(components) if s.intersection(ids)), -1)
        p = odds / (1 + odds)
        table = {}
        for a, b, c in product(*(allowed[i] for i in ids)):
            o = odds
            if a and b * c == -1:
                o = odds * 2 if a == b else odds / 2
            table[a, b, c] = (p - y) ** 2 - (o / (1 + o) - y) ** 2
        blocks[key].append((ids, table))

    upper = lower = 0
    for block in blocks.values():
        ids = sorted({i for trio, _ in block for i in trio}, reverse=True)
        results = []
        for values in product(*(allowed[i] for i in ids)):
            config = dict(zip(ids, values))
            results.append(
                sum(t[config[a], config[b], config[c]] for (a, b, c), t in block)
            )
        upper += max(results)
        lower += min(results)
    return lower / len(part), upper / len(part)


def verify_file(path, thresholds):
    rebuilt, _, cropped = verify.rebuild_all(path)
    rows = {m.i: m for _, segment in verify.raw(path) for m in segment}
    cases, _ = audit.choose.panel(path)
    expected = defaultdict(list)
    for c in cases:
        if c.loss:
            expected[c.group].append(c)
    groups = defaultdict(list)
    for _, record in rebuilt:
        rec, ids, _, _, _, (b, c), *_, result, _, _ = record
        if result in ("B", "C"):
            tag = rec[2:6]
            group = "133+134" if tag in {"133b", "134a"} else tag
            groups[group].append((ids, Fraction(b, c), int(result == "B")))
    assert groups.keys() == expected.keys()
    used = {i: rows[i] for group in groups.values() for ids, _, _ in group for i in ids}
    print(path.name, cropped, "prefixes,", len(used), "distinct scored opening rows")
    bounds = {}
    for r in sorted({1000, *(n - d for n in thresholds for d in (0, 1))}):
        allowed = domains(used, r)
        for tag, part in groups.items():
            assert sorted(part) == sorted(
                (
                    tuple(m.i for m in case.q.marks),
                    Fraction(*case.q.weights),
                    int(case.result == "B"),
                )
                for case in expected[tag]
            )
            lo, hi = exhaustive(part, allowed)
            assert hi == audit.optimum(expected[tag], r)
            assert lo == audit.optimum(expected[tag], r, min)
            bounds[r, tag] = hi
        if r in thresholds:
            prev = domains(used, r - 1)
            print(
                "new sign at",
                r,
                "on rows",
                [i for i in used if allowed[i] != prev[i]],
            )
        for drop in (None, "061b"):
            value = mean(bounds[r, g] for g in groups if g != drop)
            print(r, "omit", drop, f"{float(value):.9f}")
            cutoff = thresholds[int(drop is not None)]
            assert (value >= Fraction(1, 200)) == (r >= cutoff)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a, b = audit.choose.inputs(sys.argv[1])
    verify_file(a, (1638, 1638))
    verify_file(b, (3825, 3901))
