"""Recount annotated follow-up for issue #173. Inputs stay outside the checkout."""
import argparse
import csv
import importlib.util
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median

spec = importlib.util.spec_from_file_location("closing", Path(__file__).with_name("closing.py"))
w01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w01)
NS = 10**9


@dataclass(frozen=True)
class Call:
    line: int
    day: str
    tag: str
    rec: str
    label: str
    start: int
    gaps: tuple
    state: str

    @property
    def end(self):
        return self.start + sum(self.gaps)


def classify(gaps, start):
    """Match the two opening passes and seven-place export in closing.py."""
    g = [v / NS for v in gaps]
    if start is not None:
        g = [y-x for x, y in pairwise(start+t for t in accumulate(g, initial=0))]
    if w01.opening(g) is None or max(g[:2]) > .23 + 1e-10:
        return "out"
    g = [round(x, 7) for x in g]
    if w01.opening(g) is None:
        return "out"
    trigger = next((i for i in range(7, len(g)) if g[i] >= .1), None)
    if trigger is None:
        return "abstain"
    return "hit" if len(g)-1-trigger <= 2 else "miss"


def read(path, src):
    w01.verify(w01.CSV_FILES[src], path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            if src == "dominica":
                rec, who, t = r["REC"], r["Whale"], r["TsTo"]
                tag = rec[:6]
                if tag not in w01.DATES:
                    continue
                day, n = w01.DATES[tag], int(r["nClicks"])-1
            else:
                rec, who, t = r["Recording"], r["SegmentWhale"], r["TfS"]
                day, tag, n = "2023-07-08", "birth", 39
            gaps = [round(Decimal(r[f"ICI{i}"])*NS) for i in range(1, n+1)]
            if tag == "birth":
                while gaps and gaps[-1] == 0:
                    gaps.pop()
            state = classify(gaps, None if tag == "birth" else float(t))
            yield Call(line, day, tag, rec, who, round(Decimal(t)*NS), tuple(gaps), state)


def shapes(rows, across, empty=False, greedy=True):
    """CSV-order shape diagnostic. No time test here; examine separation below."""
    seen = defaultdict(list)
    pairs, kept = [], []
    for r in rows:
        key = (r.day if across else r.tag, len(r.gaps))
        found = False
        if r.gaps or empty:
            for p in seen[key]:
                if (p.tag == r.tag if across else p.rec == r.rec):
                    continue
                if all(abs(a-b) < 2_000_000 for a, b in zip(p.gaps, r.gaps)):
                    pairs.append((p, r))
                    found = True
                    if greedy:
                        break
        if not found or not greedy:
            seen[key].append(r)
            kept.append(r)
    return kept, pairs


def fmt(values):
    return f"{median(values):.6f}" if values else "-"


def check_counts(step, expected, *selections):
    """Regression checks on the two pinned CSVs, after the first recount."""
    actual = tuple(map(len, selections))
    if actual != expected:
        raise ValueError(f"{step}: got {actual}, expected {expected}")


def intervals(name, rows, details, original=None):
    groups = defaultdict(list)
    for r in rows:
        groups[r.rec, r.label].append(r)
    states = Counter(r.state for r in rows)
    print(name, "rows/groups/eligible/issued/hits", len(rows), len(groups), len(rows)-states["out"],
          states["miss"]+states["hit"], states["hit"])
    transitions = Counter()
    lags, by_day = defaultdict(list), defaultdict(list)
    ratios, group_medians = [], []
    skips, comparison, observed = Counter(), Counter(), {}
    longest = 0
    for _, group in sorted(groups.items()):
        group.sort(key=lambda r: (r.start, r.line))
        local = defaultdict(list)
        run = int(group[0].state == "hit")
        longest = max(longest, run)
        for a, b in pairwise(group):
            adjacent = original is None or original[a.line] == b.line
            if not adjacent:
                run = 0
            run = run+1 if b.state == "hit" else 0
            longest = max(longest, run)
            hit = a.state == "hit"
            if not adjacent:
                skips[hit, b.state == "hit"] += 1
                if details:
                    print("skip", name, a.line, original[a.line], b.line)
                continue
            observed[a.line] = b.line
            transitions[hit, b.state == "hit"] += 1
            gap = b.start-a.end
            if details:
                print("edge", name, a.line, b.line, a.state, b.state, gap)
            if gap >= 0:
                local[hit].append(gap)
                lags[hit].append(gap)
                if not hit and name in ("birth", "empty-both"):
                    status = "miss" if a.state == "miss" else "short" if len(a.gaps) < 2 else "kept"
                    comparison[status] += 1
                    if status == "kept":
                        comparison["<300"] += gap < 300_000_000
                        comparison["<600"] += gap < 600_000_000
                if hit and gap < 600_000_000 and a.tag != "birth":
                    print("review", name, a.line, b.line, gap)
        if local[True] and local[False] and (base := median(local[False])) > 0:
            values = [x/base for x in local[True]]
            by_day[group[0].day].extend(values)
            ratios.extend(values)
            group_medians.append(median(values))
    for flag in (True, False):
        n = transitions[flag, True]+transitions[flag, False]
        v = lags[flag]
        print(name, "hit" if flag else "other", "next_hit/all/overlap/valid/<300/<600",
              transitions[flag, True], n, n-len(v), len(v),
              sum(x < 300_000_000 for x in v), sum(x < 600_000_000 for x in v))
    print(name, "longest_run/ratios/groups/pooled/group/day", longest, len(ratios),
          len(group_medians), fmt(ratios), fmt(group_medians), fmt([median(v) for v in by_day.values()]))
    if original is not None:
        print(name, "skipped/either_hit/both_hits", sum(skips.values()),
              sum(skips.values())-skips[False, False], skips[True, True])
    if name in ("birth", "empty-both"):
        print(name, "posthoc miss/short/kept/<300/<600",
              *(comparison[k] for k in ("miss", "short", "kept", "<300", "<600")))
    for day in sorted({r.day for r in rows}):
        leave = [x for d, v in by_day.items() if d != day for x in v]
        print(name, day, "n/ratio/omit", len(by_day[day]), fmt(by_day[day]), fmt(leave))
    return observed


def package_fields(name, rows):
    """Recount the eight EXPECT quantities using the package's narrower controls."""
    groups = defaultdict(list)
    for r in rows:
        groups[r.rec, r.label].append(r)
    ratios, lags, next_hits = [], [], []
    for group in groups.values():
        pairs = [(p, q, q.start-p.end) for p, q in pairwise(
            sorted(group, key=lambda r: (r.start, r.line))) if q.start > p.end]
        base = [t for p, q, t in pairs if p.state in ("out", "abstain") and len(p.gaps) >= 2]
        comparison = median(base) if base else None
        for p, q, t in pairs:
            if p.state == "hit":
                next_hits.append(q.state == "hit")
                if comparison:
                    lags.append(t)
                    ratios.append(t/comparison)
    print("package", name, "scored/above/ratio/lag_s/<300/<600/next_hit/next_total",
          len(lags), sum(r > 1 for r in ratios), fmt(ratios), f"{median(lags)/NS:.7f}",
          sum(t < 300_000_000 for t in lags), sum(t < 600_000_000 for t in lags),
          sum(next_hits), len(next_hits))


def funnel(name, rows, expected):
    """#222: apply the three-click rule to the predecessor only."""
    following = {}
    april = Counter()
    enough = missing = nonpositive = short_next = 0
    for r in sorted(rows, key=lambda x: (x.start, x.line), reverse=True):
        key = r.rec, r.label
        if len(r.gaps) >= 2:
            enough += 1
            if key not in following:
                missing += 1
            else:
                nxt = following[key]
                nonpositive += nxt.start <= r.end
                short_next += len(nxt.gaps) < 2
                if r.day == "2014-04-29":
                    april[r.state, nxt.start > r.end] += 1
        following[key] = r
    n = enough - missing
    counts = len(rows), enough, missing, n, n - nonpositive, short_next
    if counts != expected:
        raise ValueError(f"{name} follow-up: {counts} != {expected}")
    print("funnel", name, "rows/3+/censored/followed/positive/short_successor", *counts)
    if name.startswith("S01"):
        # Post hoc check of @abarsegov's specific example, not a selection rule.
        if april != {("out", True): 92, ("out", False): 1}:
            raise ValueError(f"Check April 29 controls: {april}")
        print("omit", name, "2014-04-29 followed/remaining", april.total(), n - april.total())


def audit(dominica, birth, details, package=False, followup=False):
    s01, s05 = list(read(dominica, "dominica")), list(read(birth, "birth"))
    counts = Counter(r.tag for r in s01)
    views = defaultdict(list)
    for tag in sorted(counts):
        views[w01.DATES[tag]].append(tag)
    for d, tags in sorted(views.items()):
        print(d, "rows", sum(counts[t] for t in tags), *(f"{t}:{counts[t]}" for t in tags))
    largest = {max(tags, key=counts.get) for tags in views.values()}
    first = {tags[0] for tags in views.values()}
    primary = [r for r in s01 if r.tag in largest]
    alternate = [r for r in s01 if r.tag in first]
    check_counts("source views", (3030, 7, 13, 2491, 2442, 5731),
                 s01, views, counts, primary, alternate, s05)
    intervals("primary", primary, details)
    intervals("first", alternate, details)
    original = intervals("all", s01, details)
    intervals("birth", s05, details)

    # A separate W01 benchmark using its floating-point cross-recorder filter.
    for src, path, expected in (("dominica", dominica, (115, 74, 71)),
                                ("birth", birth, (96, 84, 79))):
        eligible = list(w01.calls(src, path))
        issued = [len(g)-1-next(i for i in range(7, len(g)) if g[i] >= .1)
                  for _, g, _ in eligible if max(g[7:]) >= .1]
        result = len(eligible), len(issued), sum(i <= 2 for i in issued)
        if result != expected:
            raise ValueError(f"Check {src} W01 benchmark: {result}")
        print("W01", src, *result)
    _, pairs = shapes(s01, False, greedy=False)
    print("different windows: pairs/later rows", len(pairs), len({b.line for _, b in pairs}))
    for a, b in pairs:
        print("shape", a.line, b.line, len(a.gaps)+1, "start separation ns", abs(a.start-b.start),
              "clearance ns", max(a.start, b.start)-min(a.end, b.end))
    for empty in (False, True):
        key = "empty" if empty else "gaps"
        cross, lost = shapes(s01, True, empty)
        both, dropped = shapes(cross, False, empty)
        expected = (271, 2759, 11, 2748) if empty else (270, 2760, 9, 2751)
        check_counts(key, expected, lost, cross, dropped, both)
        print(key, "cross-tag/cross-window removals", len(lost), len(dropped))
        if details:
            for stage, group in (("tag", lost), ("window", dropped)):
                for a, b in group:
                    print("drop", key, stage, a.line, b.line)
        intervals(key+"-cross", cross, details)
        reconstructed = intervals(key+"-both", both, details)
        if empty:
            if followup:
                funnel("S01-restored", cross, (2759, 2747, 273, 2474, 2473, 6))
                funnel("S01", both, (2748, 2738, 273, 2465, 2464, 4))
                funnel("S05", s05, (5731, 5730, 102, 5628, 5628, 1))
            if package:
                package_fields("S01", both)
                package_fields("S01-restored", cross)
                package_fields("S05", s05)
            for a, b in dropped:
                print("window", a.line, b.line, len(a.gaps)+1,
                      "clearance ns", max(a.start, b.start)-min(a.end, b.end))
            direct_cross = intervals("direct-cross", cross, details, original)
            direct_both = intervals("direct-both", both, details, original)
            check_counts("transitions", (2473, 2465, 2443), reconstructed, direct_cross, direct_both)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dominica", type=Path)
    parser.add_argument("birth", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--package", action="store_true", help="Also print the #173 verifier fields")
    parser.add_argument("--funnel", action="store_true", help="Check rows versus eligible intervals for #222")
    args = parser.parse_args()
    audit(args.dominica, args.birth, args.details, args.package, args.funnel)
