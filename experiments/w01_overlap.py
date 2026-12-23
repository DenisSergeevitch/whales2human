"""Compare W01 forecasts and their peers between two pinned Dominica tables."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median

SHA = ("1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
DAYS = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
        "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31"}
TAGS = "sw106a sw106b sw114a sw114b sw119a sw119b sw061b sw078a sw078b sw078c sw085a sw090a sw090b".split()
MS = D("0.001")


@dataclass(frozen=True)
class Call:
    tag: str
    start: D
    n: int
    gaps: tuple
    track: tuple
    duration: str

    @property
    def day(self):
        return DAYS[self.tag[2:5]]

    def valid(self, k):
        return len(self.gaps) >= k and all(x is not None and x > 0 for x in self.gaps[:k])

    def clicks(self):
        times = [self.start]
        for interval in self.gaps:
            if interval is None or interval <= 0:
                break
            times.append(times[-1]+interval)
        return times


def read(path, source):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[source]:
        raise ValueError(f"{path.name}: check the release in SOURCES.md")
    data = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            tag = row["REC"][:6]
            if tag in TAGS:
                n = int(row["nClicks"])
                gaps = tuple(D(v) if (v := row.get(f"ICI{k}")) else None for k in range(1, n))
                data[i] = Call(tag, D(row["TsTo"]), n, gaps, (row["REC"], row["Whale"]),
                               row["Duration"])
    return data


def link(left, right, shift=0, onset_only=False):
    """Only onset and the first two intervals enter. Require reciprocal uniqueness."""
    starts = defaultdict(list)
    for j, b in right.items():
        if b.valid(2):
            starts[b.tag].append((b.start + shift, j))
    for group in starts.values():
        group.sort()
    candidates = []
    for i, a in left.items():
        if not a.valid(2):
            continue
        group = starts[a.tag]
        lo = bisect_left(group, (a.start-MS,))
        hi = bisect_right(group, (a.start+MS, float("inf")))
        for _, j in group[lo:hi]:
            if onset_only or all(abs(a.gaps[k]-right[j].gaps[k]) <= MS for k in (0, 1)):
                candidates.append((i, j))
    fwd = Counter(i for i, _ in candidates)
    rev = Counter(j for _, j in candidates)
    pairs = {i: j for i, j in candidates if fwd[i] == rev[j] == 1}
    print("links", shift, "onset" if onset_only else "prefix", "pairs", len(pairs))
    for name, data, degree in (("S01", left, fwd), ("S19A", right, rev)):
        n = sum(c.valid(2) for c in data.values())
        print(name, "rows/unusable/no-candidate/ambiguous", len(data), len(data)-n,
              n-len(degree), len(degree)-len(pairs))
    return pairs


def agreement(a, b):
    if not a.valid(a.n-1) or not b.valid(b.n-1):
        return "invalid"
    if a.n != b.n:
        return "length"
    x = accumulate(a.gaps, initial=a.start)
    y = accumulate(b.gaps, initial=b.start)
    delta = max(abs(t-u) for t, u in zip(x, y))
    return "exact" if not delta else "near" if delta <= MS else "timing"


def rhythm(g):
    if min(g[:8]) < .015-1e-8 or max(g[:2]) > .23+1e-10:
        return None
    first = (1 if g[0] >= g[1] else 2) if max(g[:2]) >= .1-1e-10 else 0
    pace = median(g[first:first+6])
    return pace if .030 <= pace <= .060 else None


@dataclass(frozen=True)
class Test:
    k: int
    left: int
    controls: tuple
    remaining: tuple

    @property
    def hit(self):
        return int(self.left <= 2)

    @property
    def expected(self):
        return Fraction(sum(v <= 2 for v in self.remaining), len(self.remaining)) if self.controls else 0


def score(data, source, keep_views=False):
    """Reconstruct the respective published extraction and W01 scoring conventions."""
    stage, tests = {}, {}
    previous, pool = defaultdict(list), defaultdict(list)
    for i, a in data.items():
        if a.n < 9:
            stage[i] = "short"
            continue
        if None in a.gaps or (source and not a.valid(a.n-1)):
            stage[i] = "missing" if None in a.gaps else "nonpositive"
            continue
        g = tuple(map(float, a.gaps))
        if source == 0:
            # S01 extracts intervals from onset plus cumulative float seconds.
            times = (float(a.start)+t for t in accumulate(g, initial=0))
            g = tuple(y-x for x, y in pairwise(times))
        seen = previous[a.day, a.n]
        if not keep_views and any(tag != a.tag and all(abs(x-y) < .002 for x, y in zip(g, old))
                                  for tag, old in seen):
            stage[i] = "duplicate"
            continue
        seen.append((a.tag, g))
        rounded = tuple(round(v, 7) for v in g)
        p = rhythm(rounded)
        if rhythm(g) is None or p is None:
            stage[i] = "opening"
            continue
        k = next((idx for idx in range(8, a.n) if rounded[idx-1] >= .1), None)
        pool[a.day].append((i, rounded, p, k))
    for group in pool.values():
        for i, g, p, k in group:
            if k is None:
                stage[i] = "no-trigger"
                continue
            options = []
            for j, h, q, first in group:
                if len(h) < k or (first is not None and first <= k):
                    continue
                dt, dp = abs(sum(g[:k])-sum(h[:k])), abs(p-q)
                if dt <= .100 and dp <= .010:
                    options.append((dt+4*dp, j, len(h)-k))
            near = sorted(options)[:3]
            tests[i] = Test(k, len(g)-k, tuple(j for _, j, _ in near), tuple(v for _, _, v in near))
            stage[i] = "matched" if near else "unmatched"
    return tests, stage


def totals(rows):
    peers = [j for t in rows for j in t.controls]
    o, e = sum(t.hit for t in rows), sum((t.expected for t in rows), Fraction())
    return len(rows), o, e, o-e, len(peers), len(set(peers))


def classify(i, test, pairs, same, other, stage):
    if i not in pairs:
        return "unlinked"
    j = pairs[i]
    if j not in other:
        return "other-"+stage[j]
    b = other[j]
    if i not in same or test.k != b.k or test.left != b.left:
        return "target"
    mapped = [pairs.get(k) for k in test.controls]
    if set(mapped) != set(b.controls):
        return "peers"
    if not all(k in same for k in test.controls):
        return "peer-clicks"
    return "same" if tuple(mapped) == b.controls else "reordered"


def report(label, data, tests, stage, other, other_stage, pairs, times, details):
    exact = {i for i in pairs if times[i] == "exact"}
    same = {i for i in pairs if times[i] in ("exact", "near")}
    matched = {i: t for i, t in tests.items() if t.controls}
    print(label, "flow", sorted(Counter(stage.values()).items()))
    print(label, "issued/hits", len(tests), sum(t.hit for t in tests.values()))
    print(label, "matched/hits/expected/excess/peer uses/distinct", *totals(matched.values()))
    groups = defaultdict(list)
    for i, t in tests.items():
        category = classify(i, t, pairs, same, other, other_stage)
        groups[category, bool(t.controls)].append(i)
        if details:
            print("case", label, i, data[i].day, data[i].tag, t.k, t.left,
                  ",".join(map(str, t.controls)) or "-", ",".join(map(str, t.remaining)) or "-",
                  t.expected, pairs.get(i, "-"), times.get(i, "-"), category)
    shared = set(groups["same", True]+groups["reordered", True])
    for (category, has_peers), ids in sorted(groups.items()):
        if ids:
            print(label, "matched" if has_peers else "unmatched", category, len(ids),
                  "" if category == "same" else sorted(ids))
    peers = [j for t in matched.values() for j in t.controls]
    for name, subset in (("issued", tests), ("targets", matched), ("peers", peers),
                         ("distinct-peers", set(peers))):
        print(label, name, "agreement", sorted(Counter(times.get(i, "none") for i in subset).items()))
    print(label, "exact whole comparisons", sum(i in exact and set(t.controls) <= exact
                                                for i, t in matched.items() if i in shared))
    for name, ids in (("shared", shared), ("other", matched.keys()-shared)):
        print(label, name, *totals([matched[i] for i in ids]))
        for day in sorted({data[i].day for i in matched}):
            current = [matched[i] for i in ids if data[i].day == day]
            others = [matched[i] for i in ids if data[i].day != day]
            print(label, name, day, *totals(current), "omit", totals(others)[3])
    print(label, "shared fraction", len(shared), "/", len(matched))
    return shared


def joins(left, right, pairs):
    for i, j in ((400, 401), (401, 402), (1362, 1363)):
        for label, src, a, b in (("S01", left, i, j), ("S19A", right, pairs.get(i), pairs.get(j))):
            if a is None or b is None or not src[a].valid(src[a].n-1):
                print("join", label, i, j, a, b, "unresolved")
                continue
            x, y = src[a], src[b]
            end = x.start+sum(x.gaps)
            between = [k for k, c in src.items() if c.tag == x.tag and end < c.start < y.start]
            print("join", label, i, j, a, b, "seconds", y.start-end, "intervening", between)


def compare_at(seq, start, wanted, shift=0):
    return (0 <= start and start+len(wanted) <= len(seq) and
            all(abs(seq[start+i]+shift-t) <= MS for i, t in enumerate(wanted)))


def boundaries(left, right, tests, details):
    # Index the first click after a possible division of each S19A row.
    by_tag, groups = defaultdict(list), defaultdict(list)
    prefixes = {j: c.clicks() for j, c in right.items()}
    for j, times in prefixes.items():
        for pos in range(2, len(times)-1):
            by_tag[right[j].tag].append((times[pos], j, pos))
    for index in by_tag.values():
        index.sort()
    for i, c in left.items():
        groups[c.track].append((c.start, i))
    stats = defaultdict(Counter)
    for group in groups.values():
        for (_, i), (_, k) in pairwise(sorted(group)):
            a, b = left[i], left[k]
            x, y = a.clicks(), b.clicks()
            if len(x) != a.n or len(y) != b.n:
                raise ValueError(f"Check S01 {i} and {k}")
            gap = y[0]-x[-1]
            band = sum(gap >= edge for edge in (0, D(".6"), D("1.2")))
            hit = i in tests and tests[i].hit == 1
            row = stats[band, hit]
            row["all"] += 1
            if min(a.n, b.n) < 2:
                row["short"] += 1
                if details:
                    print("edge", i, k, band, int(hit), "short")
                continue
            index = by_tag[a.tag]
            for shift, field in ((-30, "minus"), (30, "plus"), (0, "observed")):
                t = y[0]-shift
                start = bisect_left(index, (t-MS,))
                end = bisect_right(index, (t+MS, float("inf")))
                fits = [(j, pos) for _, j, pos in index[start:end]
                        if compare_at(prefixes[j], pos-2, x[-2:]+y[:2], shift)]
                if shift:
                    row[field] += bool(fits)
            row[("absent", "unique", "multiple")[min(2, len(fits))]] += 1
            if details:
                print("edge", i, k, band, int(hit), len(fits))
            for j, pos in fits:
                seq = prefixes[j]
                offset = pos-a.n
                full = compare_at(seq, offset, x+y)
                row["full"] += int(full and len(fits) == 1)
                # Count only a verified prefix, including the complete first call.
                after = "-"
                if hit and compare_at(seq, offset, x):
                    after = len(seq)-offset-tests[i].k-1
                if details or hit:
                    error = (max(abs(seq[offset+l]-t) for l, t in enumerate(x+y)) if full else "-")
                    print("cross", i, k, j, "counts", a.n, b.n, right[j].n, len(seq),
                          "split", pos, "gap", gap, seq[pos]-seq[pos-1],
                          "full", int(full), "after-trigger", after, "max-delta", error)
    fields = "all short absent unique multiple full minus plus".split()
    print("boundary columns", *fields)
    for (band, hit), row in sorted(stats.items()):
        print("boundary", band, "hit" if hit else "other", *(row[k] for k in fields))
    stretch = sum((left[i].clicks() for i in (400, 401, 402)), [])
    for j, c in right.items():
        if c.tag == left[400].tag and abs(c.start-stretch[0]) <= MS:
            seq = prefixes[j]
            n = min(len(seq), len(stretch))
            print("stretch 400-402", j, "S01/S19A/available", len(stretch), c.n, len(seq),
                  "common prefix agrees", compare_at(seq, 0, stretch[:n]))


def inspect_rows(left, right):
    """Keep row-internal continuations separate from the two published scores."""
    for i, j in ((400, 401), (401, 402), (1362, 1363)):
        end = left[i].clicks()[-1]
        starts = [k for k, c in right.items()
                  if c.tag == left[i].tag and end < c.start < left[j].start]
        print("S19A starts inside S01 interval", i, j, starts)
    for j in (396, 3228):
        c = right[j]
        times = c.clicks()
        print("duration", j, "declared/usable clicks", c.n, len(times),
              "prefix span minus Duration", times[-1]-times[0]-D(c.duration))

    # Post hoc: do the two seven-click rhythms occur elsewhere at another time?
    ref = left[3134].clicks()+left[3135].clicks()
    for name, pattern in (("forward", [t-ref[0] for t in ref]),
                          ("reverse", [ref[-1]-t for t in reversed(ref)])):
        count = local = 0
        matches = []
        for j, c in right.items():
            seq = c.clicks()
            for start in range(len(seq)-len(ref)+1):
                count += 1
                local += c.tag == left[3134].tag
                if compare_at(seq, start, pattern, -seq[start]):
                    offsets = [seq[start+k]-(ref[0]+t) for k, t in enumerate(pattern)]
                    matches.append(j)
                    print("pattern", name, c.tag, j, "first click", start+1,
                          "offset range", min(offsets), max(offsets))
        print("pattern", name, "blocks on tag/all", local, count, "matches", matches)


def check_manifest(path, data, tests):
    """Compare by CSV line number; the external file never enters case selection."""
    digest = "ee783a379d4b8877cd6f3abce9f791b6db8666daa8a461b964eb21d571e71e3e"
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Check the #78 manifest at a92a3d9")
    pending = set(tests)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            i = int(row["source_row"])
            if i not in pending:
                raise ValueError(f"Unexpected or repeated manifest row {i}")
            pending.remove(i)
            t = tests[i]
            expected = Fraction(int(row["expected_numerator"]), int(row["expected_denominator"]))
            if (row["date"] != data[i].day or row["tag"] != data[i].tag or
                    (int(row["k"]), int(row["remaining"]), int(row["hit"])) != (t.k, t.left, t.hit) or
                    row["control_rows"] != ";".join(map(str, t.controls)) or
                    row["control_remaining"] != ";".join(map(str, t.remaining)) or expected != t.expected):
                raise ValueError(f"Manifest disagrees on S19A row {i}")
    if pending:
        raise ValueError(f"Missing cases: {sorted(pending)}")
    print("S19A manifest: all", len(tests), "cases agree")


def main(args):
    a, b = read(args.dialogues, 0), read(args.retagged, 1)
    pairs = link(a, b)
    x, sx = score(a, 0)
    y, sy = score(b, 1)
    for label, tests, expected in (("S01", x, (74, 71, 54, 52, Fraction(98, 3))),
                                   ("S19A", y, (70, 65, 51, 49, Fraction(187, 6)))):
        rows = [t for t in tests.values() if t.controls]
        if (len(tests), sum(t.hit for t in tests.values()), *totals(rows)[:3]) != expected:
            raise ValueError(f"{label}: benchmark mismatch")
    times = {i: agreement(a[i], b[j]) for i, j in pairs.items()}
    print("all links", sorted(Counter(times.values()).items()))
    if args.details:
        for i, j in pairs.items():
            print("pair", i, j, times[i], sx[i], sy[j])
    for name, mapping in (("prefix", pairs), ("onset", link(a, b, onset_only=True))):
        print("method", name)
        reverse = {j: i for i, j in mapping.items()}
        state = {i: agreement(a[i], b[j]) for i, j in mapping.items()}
        details = args.details and name == "prefix"
        u = report("S01", a, x, sx, y, sy, mapping, state, details)
        v = report("S19A", b, y, sy, x, sx, reverse, {j: state[i] for i, j in mapping.items()}, details)
        if {mapping[i] for i in u} != v:
            raise ValueError("Shared comparisons disagree")
    for shift in (-30, 30):
        decoy = link(a, b, shift)
        print("decoy", shift, [(i, j) for i, j in decoy.items()
                              if (i in x and x[i].controls) or (j in y and y[j].controls)])
    joins(a, b, pairs)
    all_tests, _ = score(a, 0, keep_views=True)
    print("S01 all views before duplicate screen: issued/hits", len(all_tests),
          sum(t.hit for t in all_tests.values()))
    boundaries(a, b, all_tests, args.details)
    inspect_rows(a, b)
    if args.manifest:
        check_manifest(args.manifest, b, y)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--manifest", type=Path, help="check the optional #78 case list after scoring")
    parser.add_argument("--details", action="store_true")
    main(parser.parse_args())
