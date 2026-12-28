"""W01 single-use audit. Read two original CSVs and the official view list."""
import argparse
import csv
import hashlib
import io
import os
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from functools import cache
from itertools import accumulate, pairwise, product
from math import comb
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "S01": ("S01/sperm-whale-dialogues.csv",
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
    "S19A": ("S19A/dswp-2014-2016-retagged-maor-2025.csv",
             "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
}
LEDGER = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
DAYS = {
    "2014-04-16": "106a 106b", "2014-04-24": "114a 114b",
    "2014-04-29": "119a 119b", "2015-03-02": "061b",
    "2015-03-19": "078a 078b 078c", "2015-03-26": "085a",
    "2015-03-31": "090a 090b",
}
DAY = {"sw" + tag: day for day, tags in DAYS.items() for tag in tags.split()}
MS = Decimal(".001")


def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Wrong SHA-256 for {path.name}")
    return csv.DictReader(io.StringIO(data.decode("utf-8-sig")))


@dataclass(frozen=True)
class Row:
    tag: str
    start: Decimal
    n: int
    intervals: tuple
    missing: bool

    @property
    def day(self):
        return DAY.get(self.tag)


def source(path, digest):
    rows = {}
    for i, r in enumerate(read(path, digest), 2):
        n = int(r["nClicks"])
        values = [r.get(f"ICI{j}") for j in range(1, n)]
        gaps = tuple(Decimal(v or 0) for v in values)
        rows[i] = Row(r["REC"][:6], Decimal(r["TsTo"]), n, gaps, not all(values))
    return rows


def link(left, right, shift):
    """Reciprocal uniqueness is assessed before view or opening filters."""
    index = defaultdict(list)
    for j, r in right.items():
        if r.day and r.n >= 3 and min(r.intervals[:2]) > 0:
            index[r.tag, int(r.start) + shift].append((j, r))
    hits, back = defaultdict(list), Counter()
    for i, a in left.items():
        if not a.day or a.n < 3 or min(a.intervals[:2]) <= 0:
            continue
        for t in range(int(a.start) - 1, int(a.start) + 2):
            for j, b in index[a.tag, t]:
                if abs(a.start - b.start - shift) <= MS and all(
                    abs(x - y) <= MS for x, y in zip(a.intervals[:2], b.intervals[:2])
                ):
                    hits[i].append(j)
                    back[j] += 1
    pairs = {i: js[0] for i, js in hits.items() if len(js) == back[js[0]] == 1}
    print("link", shift, len(pairs), sum(bool(r.day) for r in left.values()) - len(hits),
          len(hits) - len(pairs), sum(bool(r.day) for r in right.values()) - len(back),
          len(back) - len(pairs))
    return pairs


def ledger(records, name, rows):
    pairs, parts, remove = {}, set(), set()
    for r in records:
        if r["table"] != ("dialogues" if name == "S01" else "S19A"):
            continue
        i, j = int(r["line"]), int(r["other_line"])
        if (rows[i].tag, rows[j].tag) != (r["tag"], r["other_tag"]):
            raise ValueError("Ledger tag mismatch")
        pairs[i, j] = int(r["usual_rule"] == "0")
        remove.add(int(r["click_twice"] or max(i, j)))
        if r["part"] == "1":
            parts.update((i, j))
    return pairs, remove, parts


def strict_mask(rows, parts, suspect):
    bad = parts | suspect
    marks = []
    for i, r in rows.items():
        if not r.day:
            continue
        if (r.tag == "sw078c" and r.start >= 16346) or any(x < 15 * MS for x in r.intervals):
            bad.add(i)
        t = r.start
        marks.append((r.tag, t, i))
        for gap in r.intervals:
            if gap <= 0:
                break
            t += gap
            marks.append((r.tag, t, i))
    for (tag, t, i), (other, u, j) in pairwise(sorted(marks)):
        if tag == other and i != j and u - t <= MS:
            bad.update((i, j))
    return bad


def opening(g):
    if min(g[:8]) < .015 - 1e-8 or max(g[:2]) > .23 + 1e-7:
        return None
    k = int(g[1] > g[0])
    start = k + 1 if g[k] >= .1 - 1e-10 else 0
    p = median(g[start:start+6])
    return p if .030 <= p <= .060 else None


def select(rows, name, remove):
    eligible = {}
    history = defaultdict(list)
    counts = Counter()
    for i, r in rows.items():
        if not r.day or r.n < 9:
            continue
        counts["nine"] += 1
        if name == "S19A" and (r.missing or min(r.intervals) <= 0):
            counts["missing" if r.missing else "nonpositive"] += 1
            continue
        g = list(map(float, r.intervals))
        if name == "S01":
            times = [float(r.start) + s for s in accumulate(g, initial=0)]
            g = [b - a for a, b in pairwise(times)]
        prev = history[r.day, r.n]
        if remove is None:
            drop = any(tag != r.tag and all(abs(a - b) < .002 for a, b in zip(g, h))
                       for tag, h in prev)
        else:
            drop = i in remove
        if drop:
            counts["view"] += 1
            continue
        prev.append((r.tag, g))
        counts["kept"] += 1
        if opening(g) is None or max(g[:2]) > .23 + 1e-10:
            continue
        q = [round(x, 7) for x in g]
        p = opening(q)
        if p is not None:
            eligible[i] = (q, p)
    print("screen", name, "old" if remove is None else "list", len(rows),
          sum(bool(r.day) for r in rows.values()), counts["nine"], counts["missing"],
          counts["nonpositive"], counts["view"], counts["kept"] - len(eligible), len(eligible))
    return eligible


def prepare(name, rows, records, lost, suspect):
    pairs, remove, parts = ledger(records, name, rows)
    old, new = select(rows, name, None), select(rows, name, remove)
    dev = {i for i, r in rows.items() if r.day}
    for stage, ids in (("all", rows), ("dev", dev), ("nine", {i for i in dev if rows[i].n >= 9}),
                       ("old", old), ("list", new)):
        flags = [miss for (i, j), miss in pairs.items() if i in ids and j in ids]
        print("pairs", name, stage, len(flags), sum(flags), len(remove.intersection(ids)))
        if stage == "list" and flags:
            raise ValueError("Both views retained")
    print("lost", name, *sorted(lost))
    masks = {"base": set(), "lost": lost, "strict": lost | strict_mask(rows, parts, suspect)}
    return {"old": old, "list": new}, masks


def forecasts(group):
    out = {}
    for i, (g, pace) in group.items():
        k = next((j for j in range(8, len(g) + 1) if g[j-1] >= .1), None)
        if k is None:
            out[i] = (0, -1, ())
            continue
        options = []
        for j, (h, p) in group.items():
            if len(h) < k or max(h[7:k]) >= .1:
                continue
            dt, dp = abs(sum(g[:k]) - sum(h[:k])), abs(pace - p)
            if dt <= .1 and dp <= .01:
                options.append((dt + 4 * dp, j, len(h) - k))
        out[i] = (k, len(g) - k, tuple((j, m) for _, j, m in sorted(options)[:3]))
    return out


@cache
def bounds(edge_items):
    """Exact general-graph matching. Branch on the fate of a high-degree vertex."""
    edges = dict(edge_items)
    nodes = sorted({i for edge in edges for i in edge})
    bit = {i: 1 << n for n, i in enumerate(nodes)}
    adjacent = {v: {} for v in bit.values()}
    for (i, j), score in edges.items():
        a, b = bit[i], bit[j]
        adjacent[a][b] = adjacent[b][a] = score
    neighbors = {v: sum(adjacent[v]) for v in adjacent}

    @cache
    def solve(mask):
        active = [(v, near & mask) for v, near in neighbors.items() if v & mask and near & mask]
        if not active:
            return 0, 0, 0
        v, options = max(active, key=lambda item: item[1].bit_count())
        rest = sum(a for a, _ in active) ^ v
        best, low, high = solve(rest)
        while options:
            w = options & -options
            options ^= w
            n, lo, hi = solve(rest ^ w)
            weight = adjacent[v][w]
            if n + 1 > best:
                best, low, high = n + 1, lo + weight, hi + weight
            elif n + 1 == best:
                low, high = min(low, lo + weight), max(high, hi + weight)
        return best, low, high

    result = solve(sum(adjacent))
    solve.cache_clear()
    return result


def t78(m, daily):
    gain = sum(daily)
    if m < 30 or len(daily) < 4:
        return "INCONCLUSIVE"
    if gain <= 0:
        return "FAIL"
    if (gain >= 5 and gain * 10 >= m and gain > max(daily)
            and sum(x > 0 for x in daily) > sum(x < 0 for x in daily)):
        return "PASS"
    return "INCONCLUSIVE"


def evaluate(label, rows, calls, peer_scores=None, disagreements=0):
    daily, effects = [], []
    hits = issued = observed = matched = used = 0
    expected = Fraction()
    graph = {}
    for day in DAYS:
        edges = {}
        n = raw = m = o = 0
        e = Fraction()
        for i, (k, left, peers) in calls.items():
            if rows[i].day != day or not k:
                continue
            n += 1
            raw += left <= 2
            if peers:
                m += 1
                o += left <= 2
                e += Fraction(sum(b <= 2 for _, b in peers), len(peers))
                for j, b in peers:
                    edges[i, j] = (left <= 2) - (b <= 2)
        if peer_scores is not None:
            edges = {key: v for key, v in peer_scores.items() if rows[key[0]].day == day}
        graph.update(edges)
        size, low, high = bounds(tuple(sorted(edges.items())))
        daily.append((size, low, high))
        if m:
            effects.append(o - e)
        hits, issued = hits + raw, issued + n
        observed, matched, expected = observed + o, matched + m, expected + e
        used += len(edges)
        print("day", *label, day, *( (raw, n, o, m, e) if peer_scores is None else ("-",) * 5),
              len(edges), size, low, high)
    sizes, lows, highs = zip(*daily)
    count, lower, upper = sum(sizes), sum(lows), sum(highs)
    verdict = ("INCONCLUSIVE" if count == max(sizes) else
               "PASS" if lower > max(0, max(lows)) else "FAIL")
    ordinary = (len(calls), hits, issued, observed, matched, expected,
                t78(matched, effects)) if peer_scores is None else ("-",) * 7
    print("total", *label, *ordinary, used, disagreements, count, lower, upper,
          lower - max(lows), lower - min(lows), verdict)
    legacy = {"S01": (71, 74, 52, 54, Fraction(98, 3)), "S19A": (65, 70, 49, 51, Fraction(187, 6))}
    if label[1:] == ("base", "old") and label[0] in legacy and ordinary[1:6] != legacy[label[0]]:
        raise ValueError("Legacy benchmark disagreement")
    if label == ("S01", "base", "old") and (count, lower, upper) != (28, 4, 11):
        raise ValueError("T-843 matching disagreement")
    return daily, graph


def calibration(name, mask, old, new):
    keep = [(a[1], b[1]) for a, b in zip(old, new) if a[0] or b[0]]
    d = len(keep)
    if not d:
        return
    for policy, values in zip(("old", "list"), zip(*keep)):
        pos, neg = sum(x > 0 for x in values), sum(x < 0 for x in values)
        n = pos + neg
        tail = Fraction(sum(comb(n, i) for i in range(pos, n+1)), 2**n)
        print("sign", name, mask, policy, pos, d-pos-neg, neg, tail)

    def interval(values):
        seq = sorted(values)
        return seq[(len(seq)-1)//40], seq[(39*len(seq)-1)//40]

    samples = [tuple(map(sum, zip(*draw))) for draw in product(keep, repeat=d)]
    a, b = zip(*samples)
    print("boot", name, mask, len(samples), *interval(a), *interval(b),
          *interval(y - x for x, y in samples))


def main(folder):
    tables = {s: source(folder / path, sha) for s, (path, sha) in FILES.items()}
    a, b = tables.values()
    records = list(read(ROOT / "tools/coda-pairs.csv", LEDGER))
    print("link shift unique unmatched01 ambiguous01 unmatched19 ambiguous19")
    cross = link(a, b, 0)
    decoys = [link(a, b, delta) for delta in (-30, 30)]
    if any(decoys):
        raise ValueError("Common support inconclusive: shifted link")
    lost, suspect = {52, 129}, {901, 902, 903, 904, 2188, 2475}
    print("screen table policy all dev nine missing nonpositive view opening eligible")
    print("pairs table stage links missed listed_removals")
    data = {"S01": prepare("S01", a, records, lost, {i for i in cross if cross[i] in suspect}),
            "S19A": prepare("S19A", b, records, {cross[i] for i in lost}, suspect)}
    print("day table mask policy date raw_hits issued O matched E edges size L U")
    print("total table mask policy eligible raw_hits issued O matched E T78 edges disagree size L U minLOO maxLOO T843")
    print("sign table mask policy positive tied negative tail")
    print("boot table mask draws old_low old_high list_low list_high change_low change_high")
    cases = defaultdict(list)
    for mask in ("base", "lost", "strict"):
        results = defaultdict(list)
        for policy in ("old", "list"):
            panels, graphs = {}, {}
            for s, rows in tables.items():
                pool, masks = data[s]
                chosen = {i: x for i, x in pool[policy].items() if i not in masks[mask]}
                calls = {}
                for day in DAYS:
                    calls.update(forecasts({i: x for i, x in chosen.items() if rows[i].day == day}))
                for i, call in calls.items():
                    cases[s, i, *call].append(mask[0] + str(int(policy == "list")))
                daily, graphs[s] = evaluate((s, mask, policy), rows, calls)
                panels[s] = calls
                results[s].append(daily)
            common, conflicts = {}, 0
            for (i, j), score in graphs["S01"].items():
                twin = (cross.get(i), cross.get(j))
                if twin in graphs["S19A"] and panels["S01"][i][0] == panels["S19A"][twin[0]][0]:
                    other = graphs["S19A"][twin]
                    common[i, j] = min(score, other)
                    conflicts += score != other
            joint, _ = evaluate(("common", mask, policy), a, {}, common, conflicts)
            results["common"].append(joint)
        for s, values in results.items():
            calibration(s, mask, *values)
    print("cases table line tag S19A_link k left peer/left arms")
    for (s, i, k, left, peers), arms in sorted(cases.items()):
        print("case", s, i, tables[s][i].tag, cross.get(i, "-") if s == "S01" else "-",
              k, left, ",".join(f"{j}/{m}" for j, m in peers) or "-", ",".join(arms))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=os.getenv("D", "~/whales2human-inputs"),
                        help="Input root with S01 and S19A subfolders (default $D or ~/whales2human-inputs)")
    main(parser.parse_args().folder.expanduser())
