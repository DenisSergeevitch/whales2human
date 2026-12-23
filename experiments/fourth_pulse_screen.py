"""T-1271. Can three early IPIs warn of disagreement on a separate fourth?"""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

sys.path.append(str(Path(__file__).resolve().parent))  # sibling under python -I
from pulse_portability import MS, PIN, SEC, Row, candidates, ticks, unique


class Flag(NamedTuple):
    warn: bool
    band: int


def ipi(value: str) -> D | None:
    x = D(value or "0")
    return x if x.is_finite() and x > 0 and x != 65535 else None


def prefix(r: dict[str, str]) -> Flag | None:
    """Called once a third click is marked. No linkage, labels or later marks."""
    x = [ipi(r[k]) for k in ("IPI1", "IPI2", "IPI3")]
    if None in x:
        return None
    m = median(x)
    return Flag(max(x) - min(x) > D("0.09"), int(m > D("1.69")) + int(m > D("2.72")))


def load(path: Path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected S19A at aab40e2 (see SOURCES.md)")
    tags, flags, fourth = defaultdict(list), {}, {}
    counts, coverage = Counter(), Counter()
    with path.open(encoding="utf-8", newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            n = int(r["nClicks"])
            flag = prefix(r) if n >= 3 else None
            flags[i] = flag
            if flag is None:
                counts["short" if n < 3 else "missing"] += 1
            else:
                counts["warn" if flag.warn else "pass"] += 1
            fourth[i] = ipi(r["IPI4"]) if n >= 4 else None
            tag = r["Tag"]
            day = datetime.strptime(r["Date"][-4:] + tag[2:5], "%Y%j").date().isoformat()
            gaps = tuple(ticks(r[f"ICI{j}"]) for j in range(1, min(n, 41)))
            good = len(gaps) == n - 1 and all(g > 0 for g in gaps)
            coverage.update(clicks=n, short_of_four=int(n < 4),
                            broken_gaps=int(n >= 4 and not good))
            tags[tag].append(Row(i, day, tag, ticks(r["TsTo"]), gaps if good else (),
                                 r["REC"], r["Focal"]))
    print("prefixes", len(flags), dict(counts), "tags", len(tags), dict(coverage))
    return tags, flags, fourth


def support(pair, peer, prior: bool) -> bool:
    a, b = pair
    x, y = peer
    u, v = a.start - x.start, b.start - y.start
    return (a != x and (not prior or min(u, v) > 0)
            and max(abs(u), abs(v)) <= 60 * SEC and abs(u - v) <= 100 * MS)


def links(tags):
    """Only inter-click gaps and start times establish links. No pulses."""
    starts = Counter((r.tag, r.start) for rows in tags.values() for r in rows)
    edges, degree = [], Counter()
    for a, b in combinations(sorted(tags), 2):
        if tags[a][0].day != tags[b][0].day:
            continue
        possible = candidates(tags[a], tags[b])
        degree.update(r.line for pair in possible for r in pair)
        edges.append(unique(possible))
    kept = []
    counts = Counter()
    for group in edges:
        clean = []
        for pair in group:
            if any(starts[r.tag, r.start] > 1 for r in pair):
                counts["tied"] += 1
            elif any(degree[r.line] > 1 for r in pair):
                counts["ambiguous"] += 1
            else:
                clean.append(pair)
        for pair in clean:
            if any(support(pair, p, False) for p in clean):
                kept.append((*pair, any(support(pair, p, True) for p in clean)))
            else:
                counts["unsupported"] += 1
    assert len({r.line for a, b, _ in kept for r in (a, b)}) == 2 * len(kept)
    print("candidate edges", sum(degree.values()) // 2, "reciprocal", sum(map(len, edges)),
          "excluded", dict(counts), "links", len(kept))
    print("links by date", dict(sorted(Counter(a.day for a, b, _ in kept).items())))
    return kept


def trials(pairs, flags, fourth, swap=False, prior=False, early=False, details=False):
    cells = defaultdict(list)
    excluded = Counter()
    audit = Counter()
    scopes = set()
    for a, b, before in pairs:
        if (prior and not before) or (early and a.day >= "2015-04-01"):
            excluded["sensitivity"] += 1
            continue
        if {a.credit, b.credit} - {"0.0", "1.0"}:
            excluded["missing credit"] += 1
            continue
        if a.credit == b.credit == "1.0":
            excluded["both focal"] += 1
            continue
        if a.credit == "1.0" or (swap and b.credit == "0.0"):
            a, b = b, a
        flag = flags[a.line]
        if flag is None:
            excluded["no prefix"] += 1
            continue
        x, y = fourth[a.line], fourth[b.line]
        if x is None or y is None:
            excluded["no fourth, warn" if flag.warn else "no fourth, pass"] += 1
            continue
        disagree = abs(x - y) > D("0.10")
        key = (a.day, a.tag, b.tag, a.rec, b.rec, b.credit, flag.band)
        cells[key].append((flag.warn, disagree))
        # Descriptive audit added after scoring. Neither flag nor eligibility changes.
        both = not flag.warn and flags[b.line] is not None and not flags[b.line].warn
        audit.update(calls=1, clicks=1+len(a.gaps), both_steady=int(both),
                     missed_on_both=int(both and disagree), boundary=int(abs(x-y) == D("0.10")))
        scopes.add(key[1:5])
        if details:
            print("pair", a.line, b.line, int(flag.warn), int(disagree), flag.band)
    print("exclusions", dict(excluded))
    print("scored", dict(audit), "ordered tag/REC pairs", len(scopes))
    return cells


def summarize(cells):
    daily = defaultdict(Counter)
    for key, rows in cells.items():
        d = daily[key[0]]
        n = len(rows)
        w = sum(a for a, b in rows)
        y = sum(b for a, b in rows)
        h = sum(a and b for a, b in rows)
        mixed = 0 < w < n and 0 < y < n
        d.update(hits=h, false=w-h, misses=y-h, clear=n-w-y+h, cells=1,
                 variable=int(mixed), both_flags=int(0 < w < n), positive=int(y > 0),
                 expected=F(w*y, n), best=min(w, y), mixed=w if mixed else 0)
    return daily


def report(daily):
    print("groups with both flags, any disagreement, both flags and both outcomes",
          *(sum(d[k] for d in daily.values()) for k in ("both_flags", "positive", "variable")))
    print("date hit false miss clear cells expected best mixed-warnings")
    scores = []
    for day, d in sorted(daily.items()):
        print(day, *(d[k] for k in ("hits", "false", "misses", "clear", "cells")),
              f"{float(d['expected']):.5f}", d["best"], d["mixed"])
        w = d["hits"] + d["false"]
        if w:
            scores.append(tuple(F(d[k], w) for k in ("hits", "expected", "best")))
    if not scores:
        print("inconclusive: no warnings")
        return
    actual, null, ceiling = map(mean, zip(*scores))
    gain = [a - b for a, b, _ in scores]
    omit = [mean(gain[:i] + gain[i+1:]) for i in range(len(gain))] if len(gain) > 1 else []
    enough = (len(scores) >= 3 and sum(d["hits"] + d["false"] for d in daily.values()) >= 20
              and sum(d["mixed"] for d in daily.values()) >= 10
              and sum(d["mixed"] > 0 for d in daily.values()) >= 2)
    verdict = "inconclusive"
    if enough:
        verdict = "lead" if actual - null >= F(1, 10) and min(omit) > 0 else "retire"
    limits = [f"{float(x)*100:.4f}" for x in (min(omit), max(omit))] if omit else ["NA"]
    print("actual expected ceiling gain, % or pp",
          *(f"{float(v)*100:.4f}" for v in (actual, null, ceiling, actual-null)),
          "omit range (pp)", *limits, verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true", help="print primary row IDs and flags")
    args = parser.parse_args()
    data, flags, fourth = load(args.csv)
    pairs = links(data)
    linked = [flags[r.line] for a, b, _ in pairs for r in (a, b)]
    print("linked views warned, passed, unrated", sum(f.warn for f in linked if f),
          sum(not f.warn for f in linked if f), linked.count(None))
    for label, options in [("primary", dict(details=args.details)), ("earlier", dict(prior=True)),
                           ("swap", dict(swap=True)), ("pre-April", dict(early=True))]:
        print(label)
        report(summarize(trials(pairs, flags, fourth, **options)))
