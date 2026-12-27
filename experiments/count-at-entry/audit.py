"""T-3378. Hide marks at and after each annotated return."""

import argparse
import runpy
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from math import log2
from pathlib import Path
from statistics import mean

# Reuse T-3092's pinned reader, date map and retrospective screens.
parent = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "count-roles/audit.py")
)
day = parent["DAY"]


@dataclass(frozen=True)
class Mark:
    start: float
    row: int
    focal: bool
    time: float
    label: int


def marks(call):
    yield Mark(call.start, call.row, call.focal, call.start, 3)
    for i, gap in enumerate(call.gaps, 1):
        if gap <= 0:
            break
        yield Mark(
            call.start,
            call.row,
            call.focal,
            call.start + sum(call.gaps[:i]),
            min(8, max(3, i + 1)),
        )


def cue(rows, end, stop):
    return max(
        (r for r in rows if not r.focal and end < r.time < stop),
        key=lambda r: (r.time, r.row),
        default=None,
    )


def label(mark):
    return mark.label if mark else None


def line(mark):
    return mark.row if mark else None


def contrast(own, rows, stream, cases):
    whole = [Mark(r.start, r.row, r.focal, r.end, r.label) for r in rows]
    tails = {r.row: r.end for r in rows if r.complete}
    for p, q in pairwise(own):
        if not 0 < q.start - p.end <= 30:
            continue
        a = cue(whole, p.end, q.start)
        b = cue(stream, p.end, q.start)
        complete = (
            p.complete
            and q.complete
            and all(r.complete for r in rows if not r.focal and r.start < q.start)
        )
        c = Counter(
            gaps=1,
            lines=int(line(a) != line(b)),
            switches=int(label(a) != label(b)),
            gained=int(label(a) != q.label == label(b)),
            lost=int(label(b) != q.label == label(a)),
        )
        if label(a) != label(b):
            c["added" if not a else "removed" if not b else "replaced"] += 1
            # Post-score diagnostic: does the new choice have an observed tail?
            if b and tails.get(b.row, -float("inf")) >= q.start:
                c["spanning"] += 1
                size = sum(m.row == b.row and m.time < q.start for m in stream)
                c["three_visible"] += int(size >= 3)
        for key, guess in (("full", a), ("prefix", b)):
            if guess:
                c[key] += 1
                if guess.label != p.label:
                    result = (
                        "P"
                        if p.label == q.label
                        else "A"
                        if guess.label == q.label
                        else "miss"
                    )
                    c[key + result] += 1
        if cases:
            print(
                "audit P Q whole visible classes(P Q whole visible) complete",
                p.row,
                q.row,
                line(a),
                line(b),
                p.label,
                q.label,
                label(a),
                label(b),
                complete,
            )
        yield day[q.tag], c, complete


def inputs(stream, t, lag):
    visible = {}
    for mark in stream:
        if mark.time < t - lag:
            visible[mark.row] = mark
    own = [r for r in visible.values() if r.focal]
    if not own:
        return "first", None
    p = max(own, key=lambda r: (r.start, r.row))
    if t - p.time > 30:
        return "long", None
    a = cue(visible.values(), p.time, t)
    history = Counter(r.label for r in own if r.start >= t - 60)
    return "used", (p, a, history)


@dataclass
class Bet:
    tag: str
    section: str
    p: Mark
    a: Mark | None
    q: int
    target: int
    base: float

    def gain(self, guess):
        return log2(0.9 + 0.1 * (guess == self.target) / self.base) if guess else 0.0


def forecast(own, stream, lag, stats):
    counts = Counter(q.start for q in own)
    for q in own:
        if counts[q.start] > 1:
            stats["tie"] += 1
            continue
        t = q.start
        status, features = inputs(stream, t, lag)
        prior = [m for m in stream if m.time < t]
        inserted = prior + [Mark(t, -1, True, t, 3)]
        if any(inputs(s, t, lag) != (status, features) for s in (prior, inserted)):
            raise ValueError(f"History leak on line {q.row}")
        stats[status] += 1
        if features:
            p, a, h = features
            base = 0.5 * ((p.label == q.label) + (h[q.label] + 1) / (h.total() + 6))
            yield Bet(q.tag, q.section, p, a, q.row, q.label, base)


def report(name, bets, cases):
    cells = defaultdict(list)
    for x in bets:
        if x.a:
            cells[x.tag, x.section, x.p.label].append(x.a.label)
    days = defaultdict(list)
    for x in bets:
        # Across all cyclic shifts each recipient sees every class in its cell once.
        options = cells[x.tag, x.section, x.p.label] if x.a else [None]
        gain = x.gain(label(x.a))
        shifted = mean(x.gain(k) for k in options)
        days[day[x.tag]].append(
            (int(bool(x.a)), int(len(set(options)) > 1), -log2(x.base), gain, shifted)
        )
        if cases:
            print(
                name,
                "P A Q classes(P A Q) base gain shifted",
                x.p.row,
                line(x.a),
                x.q,
                x.p.label,
                label(x.a),
                x.target,
                x.base,
                gain,
                shifted,
            )
    print(name, "n cues movable loss gain rotated")
    daily = {}
    for d, records in sorted(days.items()):
        cues, movable, loss, gain, shifted = zip(*records)
        daily[d] = mean(loss), mean(gain), mean(shifted)
        print(d, len(records), sum(cues), sum(movable), *(f"{v:.7f}" for v in daily[d]))
    for omit in [None, *sorted(days)]:
        keep = [r for d, r in daily.items() if d != omit]
        if keep:
            print("omit", omit, *(f"{mean(col):.7f}" for col in zip(*keep)))


def main(root, cases):
    calls, linked = parent["read"](root)
    raw, totals = parent["reconstruct"](calls, True)
    if (totals["gaps"], totals["cues"], Counter(t.margin for t in raw)) != (
        991,
        406,
        {1: 101, -1: 21, 0: 34},
    ):
        raise ValueError("Check literal inputs against T-896")
    by_line = {r.row: r for r in calls}
    sections = defaultdict(list)
    for r in calls:
        sections[r.tag, r.section].append(r)
    print(len(calls), "rows", len(sections), "sections")
    audit = defaultdict(Counter)
    bets, stats = defaultdict(list), defaultdict(Counter)
    for rows in sections.values():
        own = sorted((r for r in rows if r.focal), key=lambda r: (r.start, r.row))
        stream = [m for r in rows for m in marks(r)]
        for d, counts, complete in contrast(own, rows, stream, cases):
            for key in [d, "all"] + (["complete"] if complete else []):
                audit[key].update(counts)
        for key, lag in (("normal", 0), ("early", 0.010)):
            bets[key].extend(forecast(own, stream, lag, stats[key]))
    for key, counts in sorted(audit.items()):
        print(key, dict(counts))
    for field in ("row", "label"):
        changed = [
            x.q
            for x, y in zip(bets["normal"], bets["early"], strict=True)
            if x.q != y.q or getattr(x.a, field, None) != getattr(y.a, field, None)
        ]
        print("10 ms changed A", field, len(changed), changed)
    disputed = parent["disputes"](calls)
    for x in bets["normal"]:
        why = "no_cue"
        if x.a:
            triple = parent["Trial"](by_line[x.p.row], by_line[x.a.row], by_line[x.q])
            why = parent["exclusion"](triple, linked, disputed)
            if why == "keep" and triple.a.end >= triple.q.start:
                why = "unfinished"
        stats["strict"][why] += 1
        if why == "keep":
            bets["strict"].append(x)
        if cases:
            print("screen", x.q, label(x.a), why)
    for key in ("normal", "early", "strict"):
        print(key, stats[key])
        report(key, bets[key], cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    main(args.root, args.cases)
