"""T-1000. Can a call recorded twice restore a check on who returned?"""
import argparse
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from statistics import fmean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from join_pulse import (
    DEV,
    LATER,
    MS,
    S,
    assignments,
    blocks,
    extreme,
    inventory,
    read,
    score,
)


def counterparts(matches):
    """Anchor on shapes without wearer labels. Keep all conflicting credits unsafe."""
    flags, pairs = Counter(), defaultdict(list)
    for a, b in matches:
        if "1.0" in (a.focal, b.focal):
            flags.update([a.line, b.line])
        if a.complete and b.complete and a.count >= 3:
            pairs[a.tag, b.tag].append((a, b, b.start - a.start))
    candidates = []
    for tags, rows in sorted(pairs.items()):
        modes = Counter(round(d/S) for a, b, d in rows).most_common(2)
        sec, support = modes[0]
        if support < 5 or (len(modes) == 2 and modes[1][1] == support):
            print(*tags, "no anchor", modes)
            continue
        near = [(a, b) for a, b, d in rows if abs(d-sec*S) <= 1500*MS]
        decoys = sum(abs(d-(sec+j)*S) <= 1500*MS for _, _, d in rows for j in (-30, 30))
        print(*tags, "offset s, matches, decoys", sec, len(near), decoys)
        candidates.extend(near)
    degree = Counter(c.line for pair in candidates for c in pair)
    linked = {}
    for a, b in candidates:
        if ({a.focal, b.focal} == {"1.0", "0.0"} and a.role and b.role and
                degree[a.line] == degree[b.line] == flags[a.line] == flags[b.line] == 1):
            linked[a.line], linked[b.line] = b, a
    print("Single-credit links", len(linked)//2, "by day",
          Counter(c.tag[:3] for c in linked.values() if c.focal == "1.0"))
    return linked


def wearer_pauses(tags, blocked):
    # Reuse precisely the same pause rules for the wearer of each potential B tag.
    out = {}
    for rows in tags.values():
        flipped = [replace(c, focal={"0.0": "1.0", "1.0": "0.0"}.get(c.focal, ""))
                   for c in rows]
        for left, _, starts, voices in blocks(flipped, blocked, Counter()):
            for group in voices:
                for p in group:
                    out[p.previous, p.line] = left, set(starts), p
    return out


def paired(tag, group, starts, linked, own, totals, tags):
    """Keep the same marked pauses for both clocks. Do not select for A's presence."""
    by_block = defaultdict(list)
    for p in group:
        if p.previous in linked and p.line in linked:
            pair = linked[p.previous].line, linked[p.line].line
            if pair in own:
                left, other_starts, q = own[pair]
                b = linked[p.line]
                by_block[b.tag, b.rec, left].append((p, q, other_starts))
    for (other, rec, _), rows in by_block.items():
        x, y, masks = zip(*rows)
        local_rec = linked[y[0].line].rec
        a_starts = [c for c in tags[tag] if c.rec == local_rec and c.focal == "1.0"
                    and c.start in starts]
        b_heard = {c.line: c for c in tags[other] if c.rec == rec and c.focal == "0.0"
                   and c.start in masks[0]}
        if len(a_starts) != len(starts) or len(b_heard) != len(masks[0]):
            raise ValueError("Ambiguous cue times on paired recordings")
        cues = [(a, linked[a.line]) for a in a_starts
                if a.line in linked and linked[a.line].line in b_heard]
        print("paired", tag, other, "B lines on both clocks",
              [(p.previous, p.line, q.previous, q.line) for p, q in zip(x, y)])
        for p, q in zip(x, y):
            for a in a_starts:
                lead = p.origin + p.first - a.start
                if a.start > p.origin and 0 < lead <= S and (a, linked.get(a.line)) not in cues:
                    nearby = [(c.line, c.count, (q.origin+q.first-c.start)/MS)
                              for c in b_heard.values()
                              if abs(q.origin+q.first-c.start-lead) <= 50*MS]
                    print("Unlinked cue before", p.line, "line, clicks, ms",
                          (a.line, a.count, lead/MS), "nearby on B", nearby)
        for mode in ("past", "lead"):
            for clock, pauses in enumerate((x, y)):
                times = sorted(c[clock].start for c in cues)
                cases = []
                score(pauses, times, mode=mode, cases=cases)
                totals[tag, clock, mode].extend(cases)
                print(mode, "AB"[clock], "(B, [(A, lead ms)], cued, risk, gain)", [
                    (p.line, [(c[clock].line, round((p.origin+p.first-c[clock].start)/MS, 3))
                              for c in cues
                              if c[clock].start > p.origin and
                              (200*MS if mode == "lead" else 1)
                              <= p.origin+p.first-c[clock].start <= S],
                     h, k, round(g, 6)) for p, _, h, k, g in cases])


def counts(cases):
    wins = sum(y and h < k for _, y, h, k, _ in cases)
    losses = sum(not y and h > 0 for _, y, h, k, _ in cases)
    return (len(cases), sum(y for _, y, *_ in cases),
            round(sum(h/k for _, _, h, k, _ in cases), 5), wins, losses)


def report(panel, tags, unsafe, linked, own, show):
    relaxed = unsafe - linked.keys()
    totals, by_date = defaultdict(list), {}
    kept, added = [], []
    for tag in panel:
        old = {}
        for _, _, starts, voices in blocks(tags[tag], unsafe, Counter()):
            for group in voices:
                cases = []
                score(group, starts, cases=cases)
                old.update({p.line: (y, h, k) for p, y, h, k, _ in cases})
        cases, bounds, activity = [], Counter(), 0.
        for _, _, starts, voices in blocks(tags[tag], relaxed, Counter()):
            for group in voices:
                score(group, starts, cases=cases)
                for width in (15, 30):
                    lo, hi = extreme(group, starts, width)
                    bounds[width, 0] += lo[0]
                    bounds[width, 1] += hi[0]
                strata = defaultdict(list)
                for b in group:
                    strata[b.activity].append(b)
                activity += sum(score(g, starts) for g in strata.values())
                paired(tag, group, starts, linked, own, totals, tags)
        n = len(cases)
        original = [r for r in cases if r[0].line in old]
        new = [r for r in cases if r[0].line not in old]
        if len(original) != len(old):
            raise ValueError("Lost an original pause")
        changes = sum((y, h, k) != old[p.line] for p, y, h, k, _ in original)
        kept.extend(original)
        added.extend(new)
        # Old and added contributions use the same, enlarged per-date denominator.
        a = sum(r[-1] for r in original)/n
        b = sum(r[-1] for r in new)/n
        ranges = [bounds[w, j]/n for w in (15, 30) for j in (0, 1)]
        by_date[tag] = a+b, *ranges, activity/n, a, b
        print(tag, "n O E win loss", *counts(cases), "added", len(new),
              "old terms recomputed differently", changes, "gain min/max15 min/max30 activity kept added",
              *(round(x, 7) for x in by_date[tag]))
        if show:
            for p, y, h, k, g in cases:
                print("case", tag, p.previous, p.line, p.first/MS, p.second/MS, p.distance/MS,
                      y, h, k, f"{g:.10f}")
    print("Equal dates gain min/max15 min/max30 activity kept added",
          *(round(fmean(v), 7) for v in zip(*by_date.values())))
    for name, cases in [("kept", kept), ("added", added), ("all", kept + added)]:
        print(name, "n O E win loss", *counts(cases))
    print("Omit date: nominal, minimum 15 ms")
    for t in panel:
        print(t, *(round(fmean(by_date[u][i] for u in panel if u != t), 7) for i in (0, 1)))
    for clock in (0, 1):
        for mode in ("past", "lead"):
            dates = [totals[tag, clock, mode] for tag in panel if totals[tag, clock, mode]]
            cases = [r for date in dates for r in date]
            print("Paired", "AB"[clock], mode, "n O E win loss", *counts(cases),
                  "dates varying", sum(any(0 < r[2] < r[3] for r in d) for d in dates),
                  "gain", round(fmean(fmean(r[-1] for r in d) for d in dates), 7)
                  if dates else "NA")


def residual(left, right, target):
    """Predicted minus observed time on B, in ms, given two matched clicks."""
    x0, y0 = left
    x1, y1 = right
    x, y = target
    return ((y0-y) + (y1-y0)*(x-x0)/(x1-x0))/MS


def inspect_example(rows, linked):
    """Post hoc. Does a single linear timing relation fit interleaved clicks?"""
    prior, a, b = 3602, 3604, 3605
    lines = prior, a, b
    marks = {c.line: list(zip(c.clicks, linked[c.line].clicks))
             for c in linked.values() if c.tag == "119b"}
    reference = [max(abs(residual(x, z, y)) for x, y, z in zip(t, t[1:], t[2:]))
                 for i, t in marks.items() if i not in lines]
    errors = [residual(x, z, y) for y in marks[b] for x, z in zip(marks[a], marks[a][1:])
              if x[0] < y[0] < z[0]]
    print("3605 relative to 3604, predicted minus observed ms", [round(e, 6) for e in errors])
    print("Other codas, median and max absolute errors by coda (ms)",
          len(reference), round(median(reference), 6), round(max(reference), 6))

    def ipi(i):
        # Both 119 tags have 120 samples per ms. Use the same grid as join_pulse.
        ticks = [round(120*x) for j in range(1, 41)
                 if 0 < (x := float(rows[i-2][f"IPI{j}"] or 0)) < 65535]
        if len(ticks) < 3:
            raise ValueError("Missing pulse spacings in 119 example")
        return median(ticks)

    for ids in (lines, tuple(linked[i].line for i in lines)):
        old, cue, new = map(ipi, ids)
        print("IPI (prior B, A, next B) ms", ids, [round(v/120, 5) for v in (old, cue, new)],
              "B within .05", abs(old-new) <= 6, "both >.10 from A",
              min(abs(old-cue), abs(new-cue)) > 12)


def timing_bounds(tags, relaxed):
    """Development only. Maximize mean gain for each exact number of changed marks."""
    offsets = {}
    for earlier in (False, True):
        best = {0: (0., [])}
        for tag in DEV:
            marks = [t for c in tags[tag] if c.focal == "1.0" for t in c.clicks]
            groups = [(v, a) for _, _, a, vs in blocks(tags[tag], relaxed, Counter()) for v in vs]
            weight = 1 / (len(DEV) * sum(len(v) for v, _ in groups))
            for group, starts in groups:
                for p in group:
                    if p.distance <= 30*MS and p.line not in offsets:
                        offsets[p.line] = [(t-p.origin-p.first)/MS for t in marks
                                           if abs(t-p.origin-p.first) <= 30*MS]
                update = {}
                for moved in assignments(group, 30):
                    if earlier and any(min(offsets[i]) >= 0 for i in moved):
                        continue
                    gain = score(group, starts, moved)*weight
                    # Groups share no score terms. Only the best partial sum per
                    # count can improve when we append this group's assignment.
                    for n, (g, ids) in best.items():
                        k = n + len(moved)
                        if k not in update or g+gain > update[k][0]:
                            update[k] = g+gain, ids+sorted(moved)
                best = update
        print("30 ms", "earlier A only" if earlier else "either side",
              "eligible", max(best), "all moved", round(best[max(best)][0], 8),
              "ceiling", round(max(best.values())[0], 8))
        k = min((k for k in best if best[k][0] >= .005), default=None)
        if k is None:
            print("Target unreachable")
        elif k == 0:
            print("Target reached without moving marks")
        else:
            print("Minimum moves", k, "best with fewer", round(max(best[j][0] for j in range(k)), 8),
                  "gain", round(best[k][0], 8), "line and A minus B1 (ms)",
                  [(i, offsets[i]) for i in best[k][1]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", action="store_true", help="show every rescored pause and link")
    args = parser.parse_args()
    matches = []
    rows = read(args.root)
    calls, unsafe = inventory(rows, matches)
    tags = defaultdict(list)
    for c in calls:
        tags[c.tag].append(c)
    linked = counterparts(matches)
    if args.cases:
        for i, c in sorted(linked.items()):
            if i < c.line:
                print("link", i, c.line)
    own = wearer_pauses(tags, unsafe - linked.keys())
    for panel in (DEV, LATER):
        print("Panel", panel)
        report(panel, tags, unsafe, linked, own, args.cases)
    inspect_example(rows, linked)
    timing_bounds(tags, unsafe - linked.keys())


if __name__ == "__main__":
    main()
