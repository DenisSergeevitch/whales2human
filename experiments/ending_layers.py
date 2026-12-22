"""How many of S05's short links must follow W01 hits? See ending-interval-audit.md."""
import argparse
import importlib.util
from collections import Counter, defaultdict
from itertools import combinations, pairwise
from pathlib import Path

spec = importlib.util.spec_from_file_location("intervals", Path(__file__).with_name("ending_interval_audit.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
MS = 10**6


def band(t):
    return int(t >= 300*MS) + int(t >= 600*MS)


def observed(rows):
    """Map noninitial starts to their actual predecessors. Check #159 separately."""
    layers, active = defaultdict(list), []
    for r in sorted(rows.values(), key=lambda c: (c.start, c.line)):
        active = [(t, n) for t, n in active if t >= r.start]
        level = 1+max((n for t, n in active), default=0)
        if level != int(r.label) or r.end < r.start:
            raise ValueError(f"Check row {r.line} against overlap ordering")
        active.append((r.end, level))
        layers[r.label].append(r.line)
    edges = {b: a for layer in layers.values() for a, b in pairwise(layer)}
    if any(rows[a].end >= rows[b].start for b, a in edges.items()):
        raise ValueError("Released edges not feasible")
    return edges


def counts(rows, edges, cutoff):
    short = [a for b, a in edges.items() if rows[b].start-rows[a].end < cutoff]
    return len(short), sum(rows[a].state == "hit" for a in short)


def bounds(rows, edges, cutoff, fixed, weights):
    """Sweep successor starts. The only ends needing identities are recent unused ones."""
    starts = sorted(edges, key=lambda b: (rows[b].start, b))
    ends = sorted(edges.values(), key=lambda a: (rows[a].end, a))
    target, _ = counts(rows, edges, cutoff)
    horizon = 600*MS if fixed else cutoff
    # State: remaining recent ends, number of short links made. Each value holds
    # the least and greatest short-link weights and a path to each, using None for any old end.
    states = {((), 0): [(0, None, None)]*2}
    released = 0
    for used, b in enumerate(starts):
        t = rows[b].start
        begin = released
        while released < len(ends) and rows[ends[released]].end < t:
            released += 1
        new = tuple(ends[begin:released])
        required = band(t-rows[edges[b]].end)
        following = {}
        for (prev, total), paths in states.items():
            recent = tuple(a for a in prev+new if t-rows[a].end < horizon)
            # Every previous choice used exactly one end. Older free ends
            # are interchangeable and cannot be short again.
            any_old = released-used > len(recent)
            for a in recent + ((None,) if any_old else ()):
                gap = horizon if a is None else t-rows[a].end
                if fixed and band(gap) != required:
                    continue
                n = total + (gap < cutoff)
                if n > target or n+len(starts)-used-1 < target:
                    continue
                key = (tuple(k for k in recent if k != a), n)
                reward = weights[a] if gap < cutoff else 0
                best = following.setdefault(key, [None, None])
                for j, path in enumerate(paths):
                    score = path[0]+reward
                    if best[j] is None or (score < best[j][0] if j == 0 else score > best[j][0]):
                        best[j] = (score, path, a)
        states = following

    for score, path, a in states[(), target]:
        assigned = {}
        for b in reversed(starts):
            assigned[b] = a
            _, path, a = path
        # Fill placeholders chronologically with the oldest free end.
        chosen = set(assigned.values())
        free = iter(k for k in ends if k not in chosen)
        for b in starts:
            if assigned[b] is None:
                assigned[b] = next(free)
        earned = sum(weights[p] for b, p in assigned.items() if rows[b].start-rows[p].end < cutoff)
        if (set(assigned.values()) != set(ends) or counts(rows, assigned, cutoff)[0] != target
                or earned != score
                or any(rows[p].end >= rows[b].start for b, p in assigned.items())
                or fixed and any(band(rows[b].start-rows[p].end) != band(rows[b].start-rows[edges[b]].end)
                                 for b, p in assigned.items())):
            raise ValueError("Invalid extremal assignment")
        yield score, assigned


def swaps(rows, edges):
    """Try exchanging a hit's and a non-hit's successors, preserving each start's bin."""
    for b, a in edges.items():
        if rows[a].state != "hit":
            continue
        for d, c in edges.items():
            if rows[c].state == "hit":
                continue
            old = rows[b].start-rows[a].end, rows[d].start-rows[c].end
            new = rows[b].start-rows[c].end, rows[d].start-rows[a].end
            if min(new) > 0 and band(old[0]) != band(old[1]) and list(map(band, old)) == list(map(band, new)):
                yield a, b, c, d, *old, *new


def forecasts(rows):
    """Keep row numbers in closing.py's stable peer search, including repeat uses."""
    group = {i: [round(x/10**9, 7) for x in r.gaps] for i, r in rows.items() if r.state != "out"}
    pace = {i: audit.w01.opening(g) for i, g in group.items()}
    for i, g in group.items():
        k = next((j+1 for j in range(7, len(g)) if g[j] >= .1), None)
        if k is None:
            continue
        near = []
        for j, h in group.items():
            if len(h) < k or max(h[7:k]) >= .1:
                continue
            dt = abs(sum(g[:k])-sum(h[:k]))
            dp = abs(pace[i]-pace[j])
            if dt <= .1 and dp <= .01:
                near.append((dt+4*dp, j))
        yield i, k, [j for _, j in sorted(near)[:3]]


def rescore(rows, cases, links):
    """Follow all short successors, even after three extra clicks. Expectation in sixths."""
    nxt = {a: b for b, a in links.items() if rows[b].start-rows[a].end < 600*MS}

    def hit(i, k):
        left = len(rows[i].gaps)-k
        while i in nxt:
            i = nxt[i]
            left += 1+len(rows[i].gaps)
        return left <= 2

    raw = matched = expected = 0
    for i, k, peers in cases:
        raw += hit(i, k)
        if peers:
            matched += hit(i, k)
            expected += (6//len(peers))*sum(hit(j, k) for j in peers)
    return raw, matched, expected, 6*matched-expected


def three_links(rows, cases, edges):
    """Post hoc, after the two-link search: replay a compact alternative in CETI23-292."""
    # Key = successor. Change the predecessor of each of these three starts.
    before = {4236: 4231, 4232: 4230, 4234: 4233}
    after = {4232: 4231, 4234: 4230, 4236: 4233}
    if (any(edges[b] != a for b, a in before.items()) or set(before) != set(after)
            or set(before.values()) != set(after.values())
            or any(rows[i].rec != "CETI23-292" for i in [*before, *before.values()])):
        raise ValueError("Check example locators")
    old, new = [], []
    for b in sorted(before):
        old.append(rows[b].start-rows[before[b]].end)
        new.append(rows[b].start-rows[after[b]].end)
        print("relink", b, before[b], after[b], old[-1], new[-1])
    if min(new) <= 0 or sorted(map(band, old)) != sorted(map(band, new)):
        raise ValueError("Example changes a segment total")
    result = rescore(rows, cases, edges | after)
    if result != (63, 56, 198, 138):
        raise ValueError("Check three-link score")
    print("three-link score", *result)


def one_row(rows, cases, supplied, weights, worst, launch, lower):
    """Keep one original short/long decision at a time in each segment able to lower the score."""
    for name in lower:
        edges = supplied[name]
        # A bonus larger than any difference in total weight enforces the decision
        # when maximizing lost weight. The supplied assignment is feasible.
        bonus = 1+sum(abs(weights[a]) for a in edges.values())
        for b, a in sorted(edges.items()):
            if not weights[a]:
                continue
            short = rows[b].start-rows[a].end < 600*MS
            if (rows[worst[a]].start-rows[a].end < 600*MS) == short:
                links = worst
            else:
                cost = weights.copy()
                cost[a] += bonus if short else -bonus
                _, (_, local) = bounds(rows, edges, 600*MS, False, cost)
                links = worst | {p: q for q, p in local.items()}
            lost = sum(weights[p] for p, q in links.items() if rows[q].start-rows[p].end < 600*MS)
            score = rescore(rows, cases, {q: p for p, q in links.items()})[-1]
            if ((rows[links[a]].start-rows[a].end < 600*MS) != short or score != launch-lost):
                raise ValueError("Check constrained score")
            print("keep", name, a, b, int(short), weights[a], score)


def moved(segments, supplied, details):
    rows = {i: v for group in segments.values() for i, v in group.items()}
    edges = {b: a for group in supplied.values() for b, a in group.items()}
    cases = list(forecasts(rows))
    launch = rescore(rows, cases, {})
    marked = rescore(rows, cases, edges)
    if (len(cases), sum(bool(p) for _, _, p in cases), launch, marked) != (
            84, 76, (79, 72, 253, 179), (64, 57, 198, 144)):
        raise ValueError(f"Check #167 baseline: {launch} {marked}")
    print("score: raw matched expected_sixths excess_sixths")
    print("launch", *launch)
    print("marked", *marked)
    weights = Counter()
    for i, k, peers in cases:
        if details:
            print("peers", i, k, *peers)
        if peers:
            if len(rows[i].gaps)-k <= 2:
                weights[i] += 6
            for j in peers:
                if len(rows[j].gaps)-k <= 2:
                    weights[j] -= 6//len(peers)
    for name, group in segments.items():
        for b in supplied[name]:
            if len(group[b].gaps) < 2 and any(
                    r.state != "out" and 0 < group[b].start-r.end < 600*MS for r in group.values()):
                raise ValueError("A short successor may leave a success intact")
    if sum(weights.values()) != launch[-1]:
        raise ValueError("Check peer reuse")
    lower = []
    for fixed in (False, True):
        pairs = [{}, {}]
        for name, group in sorted(segments.items()):
            orig = supplied[name]
            lost = sum(weights[a] for b, a in orig.items() if group[b].start-group[a].end < 600*MS)
            changes = []
            for side, (cost, assignment) in enumerate(bounds(group, orig, 600*MS, fixed, weights)):
                pairs[side].update(assignment)
                changes.append(lost-cost)
                if details:
                    for b in sorted(assignment):
                        print("scorelink", name, int(fixed), side, assignment[b], b)
            print("change_sixths", name, int(fixed), *reversed(changes))
            if not fixed and changes[1] < 0:
                lower.append(name)
        for side, links in enumerate(pairs):
            result = rescore(rows, cases, links)
            delta = sum(weights[a] for b, a in links.items() if rows[b].start-rows[a].end < 600*MS)
            if result[-1] != launch[-1]-delta:
                raise ValueError("Mismatch with recursive joins")
            print("moved", int(fixed), "min" if side else "max", *result,
                  "retained %", f"{100*result[-1]/launch[-1]:.6f}")
        if not fixed:
            worst = {a: b for b, a in pairs[1].items()}

    # Is there a two-edge witness crossing 80% without changing any segment total?
    witnesses = []
    for name, group in sorted(segments.items()):
        for (b, a), (d, c) in combinations(supplied[name].items(), 2):
            if weights[a] == weights[c]:
                continue
            old = group[b].start-group[a].end, group[d].start-group[c].end
            new = group[b].start-group[c].end, group[d].start-group[a].end
            if min(new) <= 0 or not (min(old) < 600*MS <= max(old) and min(new) < 600*MS <= max(new)):
                continue
            if (old[0] < 600*MS) == (new[1] < 600*MS):
                continue
            result = rescore(rows, cases, {**edges, b: c, d: a})
            if 5*result[-1] < 4*launch[-1]:
                witnesses.append((name, a, b, c, d, *old, *new, *result))
    print("two-edge reversals", len(witnesses))
    if witnesses:
        print("example", *min(witnesses))
    three_links(rows, cases, edges)
    one_row(rows, cases, supplied, weights, worst, launch[-1], lower)


def reuse(segments, rule):
    """Reconstruct #226 from the current end of each layer. Return forward links."""
    links, labels = {}, {}
    for group in segments.values():
        last = {}
        for r in sorted(group.values(), key=lambda r: (r.start, r.line)):
            free = [j for j, prev in last.items() if prev.end <= r.start]
            if not free:
                layer = len(last)+1
            else:
                layer = min(free) if rule == "first" else min(free, key=lambda j: (-last[j].end, j))
                links[last[layer].line] = r.line
            labels[r.line] = layer
            last[layer] = r
    return links, labels


def policy_score(rows, cases, links, touch):
    """Rejoin from each forecast or peer; return a separate result for every use."""
    outcome = {}
    raw = matched = expected = 0
    for i, k, peers in cases:
        for p in [i]+peers:
            r = rows[p]
            decision = r.start+sum(r.gaps[:k])
            left = len(r.gaps)-k
            while r.line in links:
                nxt = rows[links[r.line]]
                gap = nxt.start-r.end
                if gap < 0 or nxt.rec != r.rec:
                    raise ValueError("Check layer overlap")
                if (gap == 0 and not touch) or gap >= 600*MS:
                    break
                if nxt.start <= decision:
                    raise ValueError("Check a start coincident with the forecast")
                left += 1+len(nxt.gaps)
                r = nxt
            hit = int(left <= 2)
            outcome[i, p] = hit
            if p == i:
                raw += hit
                if peers:
                    matched += hit
            else:
                expected += (6//len(peers))*hit
    return (raw, matched, expected, 6*matched-expected), outcome


def policies(segments, supplied, details):
    rows = {r.line: r for group in segments.values() for r in group.values()}
    recorded = {a: b for group in supplied.values() for b, a in group.items()}
    links = {"recorded": recorded}
    checks = {"recorded": (103, 0, 77, 77, 8, 15, 5546, 516, 939),
              "first": (87, 2, 78, 68, 12, 20, 5559, 664, 1170),
              "recent": (87, 3, 78, 49, 13, 21, 5558, 749, 1306)}
    for rule in checks:
        if rule == "recorded":
            labels = {i: int(r.label) for i, r in rows.items()}
        else:
            links[rule], labels = reuse(segments, rule)
        path = links[rule]
        gaps = {a: rows[b].start-rows[a].end for a, b in path.items()}
        hit = [i for i in path if gaps[i] > 0 and rows[i].state == "hit"]
        other = [i for i in path if gaps[i] > 0 and rows[i].state in ("out", "abstain")
                 and len(rows[i].gaps) >= 2]

        def short(group, ms):
            return sum(gaps[i] < ms*MS for i in group)

        check = (len(rows)-len(path), sum(t == 0 for t in gaps.values()), len(hit),
                 sum(path[i] == recorded.get(i) for i in hit), short(hit, 300),
                 short(hit, 600), len(other), short(other, 300), short(other, 600))
        if check != checks[rule] or min(gaps.values()) < 0:
            raise ValueError(f"Check #226: {rule} {check}")
        print("policy", rule, *check, "same_labels", sum(j == int(rows[i].label) for i, j in labels.items()))
        if details:
            for i in sorted(rows):
                print("track", rule, i, labels[i], path.get(i, 0))

    for omit in [None]+sorted(segments):
        subset = {i: r for i, r in rows.items() if r.rec != omit}
        cases = list(forecasts(subset))
        base = rescore(subset, cases, {})
        if not omit and (len(cases), sum(len(p) for _, _, p in cases), base) != (
                84, 211, (79, 72, 253, 179)):
            raise ValueError("Check unjoined counts")
        if omit and details:
            for i, k, peers in cases:
                print("rebuild", omit, i, k, *peers)
        reference = {}
        for rule, path in links.items():
            for touch in (True, False):
                result, outcomes = policy_score(subset, cases, path, touch)
                if rule == "recorded":
                    reference[touch] = outcomes
                    if not omit and result != (64, 57, 198, 144):
                        raise ValueError("Check #167")
                if not omit:
                    for (i, p), value in outcomes.items():
                        old = reference[touch][i, p]
                        if details or value != old:
                            print("use", rule, int(touch), i, p, old, value)
                pct = f"{100*result[-1]/base[-1]:.6f}" if base[-1] else "-"
                print("retained", omit or "all", rule, int(touch), len(cases),
                      sum(bool(p) for _, _, p in cases), *base, *result, pct)


def run(path, details, compare=False):
    segments = defaultdict(dict)
    for r in audit.read(path, "birth"):
        segments[r.rec][r.line] = r
    supplied = {name: observed(rows) for name, rows in segments.items()}
    by_cut = defaultdict(list)
    print("segment cutoff_ms hit_links other_links short short_hit min max fixed_min fixed_max")
    for name, rows in sorted(segments.items()):
        edges = supplied[name]
        indicator = {a: int(rows[a].state == "hit") for a in edges.values()}
        nh = sum(rows[a].state == "hit" for a in edges.values())
        for ms in (300, 600):
            result = [nh, len(edges)-nh, *counts(rows, edges, ms*MS)]
            for fixed in (False, True):
                for side, (score, links) in enumerate(bounds(rows, edges, ms*MS, fixed, indicator)):
                    result.append(score)
                    if details:
                        for b in sorted(links):
                            print("link", name, ms, int(fixed), side, links[b], b)
            h, other, total, obs, lo, hi, flo, fhi = result
            if not (lo <= flo <= obs <= fhi <= hi):
                raise ValueError("Non-nested bounds")
            print(name, ms, *result)
            by_cut[ms].append((name, result))
        for pair in swaps(rows, edges):
            print("swap", name, *pair)
    for ms, parts in by_cut.items():
        for omit in [None]+[name for name, _ in parts]:
            values = [sum(col) for col in zip(*(v for name, v in parts if name != omit))]
            h, other, total, *scores = values
            # Percentage points, using fixed disjoint denominators.
            diff = [100*(k/h-(total-k)/other) for k in scores]
            print("omit" if omit else "all", omit or "-", ms, *values, "pp", *(f"{v:.6f}" for v in diff))
    moved(segments, supplied, details)
    if compare:
        policies(segments, supplied, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("birth", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--policies", action="store_true", help="Also compare #226 and #167")
    args = parser.parse_args()
    run(args.birth, args.details, args.policies)
