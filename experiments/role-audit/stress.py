"""Try to destroy the inference by changing the roster, the training or the error cap."""

from collections import defaultdict
from fractions import Fraction as F

from graph import minimal
from score import DAYS, T, day, predict, windows, B
from stream import ENDS, Score, total


def probes(clips, scores, listed, order, proof):
    singles, _ = minimal(listed)
    silent = [r for r in clips if scores[r, ()][0].n == 0]
    gains = []
    added = []
    for rec in silent:
        for w in clips[rec]:
            if w.index in singles:
                added.append(rec)
                gains.append(
                    total(
                        scores[c, (w.index,) if c == rec else ()][0]
                        for c in clips
                        if day(c) == day(rec)
                    )
                )
    out = {}
    for d in DAYS:
        recs = [r for r in clips if day(r) == d]
        removed = []
        for rec in recs:
            if scores[rec, ()][0].n:
                rem = total(scores[c, ()][0] for c in recs if c != rec)
                removed.append((F(rem.gain, rem.n), rec, rem))
        _, clip, bottom = min(removed)
        out[d] = dict(omissions=len(removed), lowest_without=clip, lowest=bottom.report())
    out["previously_unscored"] = dict(
        clips=len(silent),
        rows=sum(len(clips[r]) for r in silent),
        critical=len(gains),
        files=sorted(set(added)),
        worst=min(gains, key=lambda s: F(s.gain, s.n)).report(),
    )
    core = {order[i] for i in proof["balanced"]}
    out["balanced_core"] = [
        sum(
            day(r) == d and row.wearer == w and row.index in core
            for r, rows in clips.items()
            for row in rows
        )
        for d in DAYS
        for w in (True, False)
    ]
    return out


def direct(rows, end, fits, edits, j):
    """Score one whole file again, without reusing the table of single-edit deltas."""
    selected = [
        (x, y)
        for _, u, x, y, last in windows(rows, edits)
        if (last if j == 0 else end >= u + 3 * T)
    ]
    if not selected:
        return Score()
    probs = predict(fits, [x for x, _ in selected])
    return Score(
        len(selected),
        sum(y for _, y in selected),
        sum(
            (int(a) - int(b)) * (int(a) + int(b) - 2 * B * y)
            for (a, b), (_, y) in zip(probs, selected)
        ),
    )


def triples(clips, ends, fits, scores, order, proof):
    """Extend the tight packing by disjoint triples. Check each from scratch."""
    occupied = set(proof["ten"]).union(*proof["blocks"])
    unavailable = {order[i] for i in occupied}
    result = {}
    count = 0
    for d in DAYS:
        recs = [r for r in clips if day(r) == d]
        per_end = []
        for j, name in enumerate(ENDS):
            base = total(scores[r, ()][j] for r in recs)
            changes = defaultdict(list)
            for rec in recs:
                for w in clips[rec]:
                    if w.index not in unavailable:
                        delta = scores[rec, (w.index,)][j].margin - scores[rec, ()][j].margin
                        changes[rec].append((delta, rec, w.index))
            found = []
            while sum(bool(v) for v in changes.values()) >= 3:
                take = sorted(min(v) for v in changes.values() if v)[:3]
                margin = base.margin + sum(t[0] for t in take)
                if margin >= 0:
                    break
                flips = tuple(t[2] for t in take)
                new = total(direct(clips[r], ends[r], fits, flips, j) for r in recs)
                if new.margin != margin or not new.n:
                    raise ValueError("triple cross-check")
                found.append(new)
                for t in take:
                    changes[t[1]].remove(t)
            per_end.append(
                {
                    "end": name,
                    "blocks": len(found),
                    "first": found[0].report() if found else None,
                }
            )
        count += max(row["blocks"] for row in per_end)
        result[d] = per_end
    result["extra_blocks"] = count
    result["lower_zero"] = 51 + count
    result["lower_5pct"] = 51 + count - (53 + count) // 20
    return result
