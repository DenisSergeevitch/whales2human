"""Cross-release portability of a warning and its annotated target."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median

DIGESTS = (
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
)
TAGS = {
    "sw106a": ("2014-04-16", 9925, 30598),
    "sw114b": ("2014-04-24", 0, 23339),
    "sw119b": ("2014-04-29", 0, 31572),
    "sw061b": ("2015-03-02", 0, 26738),
    "sw078a": ("2015-03-19", 0, 35538),
    "sw085a": ("2015-03-26", 0, 34153),
    "sw090b": ("2015-03-31", 0, 32423),
}
BAD = {
    106, 110, 156, 161, 166, 169, 175, 176, 182, 269, 293, 396, 465, 550, 552, 555,
    558, 644, 779, 781, 859, 860, 883, 892, 896, 1013, 1038, 1072, 1194, 1198, 1206, 1237,
    1238, 1340, 1347, 1376, 1379, 1391, 1432, 1458, 1473, 1637, 1644, 1645, 1650, 1657, 1695, 1699,
    1753, 1802, 1843, 1882, 1883, 2197, 2238, 2254, 2420, 2452, 2459, 2555, 2571, 2605, 2708, 2773,
    2774, 2838, 2860, 3137, 3165, 3228, 3313, 3367, 3368, 3415, 3462, 3641
}
DIALOGUE_BAD = {52, 129, 3514}
MS = D(".001")
MIN_GAP = D(".015")
WARN_GAP = D(".100")


@dataclass(frozen=True)
class Call:
    line: int
    tag: str
    rec: str
    bout: str
    role: str
    marks: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def group(self):
        return self.tag, self.rec, self.bout

    @property
    def gaps(self):
        return tuple(right - left for left, right in pairwise(self.marks))


def read(path, archive):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGESTS[archive]:
        raise ValueError(f"Wrong input digest for {path.name}")
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            rec = row["REC"]
            tag = rec[:6] if archive else row["Tag"]
            bout = "" if archive else row["Bout"]
            role = row["Whale"]
            if tag not in TAGS or not rec or not role or (not archive and not bout):
                continue
            _, on, off = TAGS[tag]
            start = D(row["TsTo"] or "NaN")
            if not start.is_finite() or not on <= start < off:
                continue
            gaps = []
            for index in range(1, int(D(row["nClicks"] or "1"))):
                gap = D(row.get(f"ICI{index}") or "NaN")
                if not gap.is_finite() or gap <= 0:
                    break
                gaps.append(gap)
            marks = tuple(accumulate(gaps, initial=start))
            calls.append(Call(line, tag, rec, bout, role, marks))
    return calls


def group(calls, key):
    output = defaultdict(list)
    for call in calls:
        output[key(call)].append(call)
    return output


def link(retag, dialogues, shift):
    anchored = group((b for b in dialogues if len(b.marks) >= 3), lambda b: b.tag)
    candidates = defaultdict(list)
    incoming = Counter()
    for a in retag:
        if len(a.marks) < 3:
            continue
        first_two = a.gaps[:2]
        for b in anchored[a.tag]:
            if abs(a.start - b.start - shift) <= MS and all(
                abs(left - right) <= MS for left, right in zip(first_two, b.gaps[:2])
            ):
                candidates[a.line].append(b)
                incoming[b.line] += 1
    return {
        line: rows[0] for line, rows in candidates.items()
        if len(rows) == 1 and incoming[rows[0].line] == 1
    }


def opening(a):
    gaps = a.gaps[:8]
    if len(gaps) != 8 or min(gaps) < MIN_GAP or max(gaps[:2]) > D(".230"):
        return False
    skip = 0
    if max(gaps[:2]) >= WARN_GAP:
        skip = 1 if gaps[0] >= gaps[1] else 2
    return D(".030") <= median(gaps[skip:skip + 6]) <= D(".060")


def history(a, calls):
    tick = a.marks[8]
    other = [b for b in calls if b.start < tick and b.role != a.role]
    latest = min(other, key=lambda b: (-b.start, b.line), default=None)
    if latest is None or tick - latest.start > 10 or latest.start >= a.start:
        return None
    background = [b for b in other if b.role == latest.role]
    earlier = min(
        (b for b in background if b.start < latest.start),
        key=lambda b: (-b.start, b.line),
        default=None,
    )
    if earlier is None or latest.start - earlier.start > 30:
        return None
    if any(a.start <= time < tick for b in background for time in b.marks):
        return None
    return earlier, latest


def decision(a, calls):
    anchors = history(a, calls)
    if anchors is None:
        return None, None
    tick = a.marks[8]
    target = min(
        (b for b in calls if b.role == anchors[1].role and tick <= b.start <= tick + 10),
        key=lambda b: (b.start, b.line),
        default=None,
    )
    return anchors, target


def warning(a):
    tick = a.marks[8]
    return next(
        (right for left, right in pairwise(a.marks[7:])
         if right - left >= WARN_GAP and right <= tick + 10),
        None,
    )


def hit(alarm, target):
    return int(alarm is not None and alarm < target.start <= alarm + 2)


def tainted(calls, listed, members, tick):
    return bool(listed.intersection(b.line for b in members if b is not None)) or any(
        b.line in listed and any(tick - 40 <= time <= tick + 10 for time in b.marks)
        for b in calls
    )


def noisy(a, others):
    others = [b for b in others if b is not None]
    return any(gap < MIN_GAP for b in [a, *others] for gap in b.gaps) or any(
        abs(left - right) <= MS for b in others for left in a.marks for right in b.marks
    )


def assess(retag, dialogues):
    links = link(retag, dialogues, 0)
    if any(link(retag, dialogues, shift) for shift in (-30, 30)):
        raise ValueError("Shifted linkage control failed")
    reverse = {b.line: line for line, b in links.items()}
    recs = group(dialogues, lambda b: b.rec)
    totals = defaultdict(Counter)
    strict = defaultdict(Counter)
    for calls in group(retag, lambda a: a.group).values():
        seen = set()
        for a in sorted((a for a in calls if opening(a)), key=lambda a: (a.marks[8], a.line)):
            tick = a.marks[8]
            date, _, off = TAGS[a.tag]
            if tick + 10 >= off:
                continue
            anchors, target = decision(a, calls)
            if anchors is None:
                continue
            key = anchors[1].role, anchors[1].start
            if key in seen:
                continue
            seen.add(key)
            counts = totals[date]
            counts["roster"] += 1
            recipient_rows = (*anchors, target)
            if tainted(calls, BAD, (a, *recipient_rows), tick):
                counts["retag_excluded"] += 1
                continue
            b = links.get(a.line)
            if b is None:
                counts.update(("cue_unknown", "joint_unknown"))
                continue
            b_rec = recs[b.rec]
            mapped = [links[c.line] for c in calls if c.line in links and links[c.line].rec == b.rec]
            b_open = opening(b) and b.marks[8] + 10 < off
            other, alternate = decision(b, mapped) if b_open else (None, None)
            other = other or ()
            if tainted(b_rec, DIALOGUE_BAD, (b, *other, alternate), tick):
                counts["dialogue_excluded"] += 1
                continue
            if BAD.intersection(reverse[c.line] for c in (*other, alternate) if c is not None):
                counts["retag_excluded"] += 1
                continue

            report = Counter()
            first = warning(a)
            second = warning(b) if b_open else None
            cue_same = b_open and (
                first is second is None
                or first is not None and second is not None and abs(first - second) <= MS
            )
            report["cue_same" if cue_same else "cue_changed"] += 1
            warning_same = cue_same and first is not None
            if warning_same:
                report["warning_same"] += 1

            if any(c.line not in reverse and tick - 40 <= c.start <= tick + 10 for c in b_rec):
                report["unmapped_s01"] += 1
                report["joint_unknown"] += 1
            else:
                known_anchors = all(c.line in links for c in anchors)
                anchor_same = known_anchors and tuple(links[c.line] for c in anchors) == other
                anchor_changed = known_anchors and other and not anchor_same
                known_target = target is not None and target.line in links and alternate is not None
                target_same = known_target and alternate == links[target.line]
                target_changed = known_target and not target_same
                report["anchor_same" if anchor_same else "anchor_changed" if anchor_changed else "anchor_unknown"] += 1
                report["target_same" if target_same else "target_changed" if target_changed else "target_unknown"] += 1
                if anchor_changed or target_changed:
                    report["joint_changed"] += 1
                    report["warning_joint_changed"] += int(warning_same)
                elif anchor_same and target_same:
                    report["joint_same"] += 1
                else:
                    report["joint_unknown"] += 1
                if target_same:
                    report["score_pairs"] += 1
                    report["retag_warning"] += hit(first, target)
                    report["retag_nine"] += hit(tick, target)
                    report["dialogue_warning"] += hit(second, alternate)
                    report["dialogue_nine"] += hit(b.marks[8], alternate)
            counts.update(report)
            if not noisy(a, recipient_rows) and not noisy(b, (*other, alternate)):
                strict[date].update(report)
    return links, totals, strict


def combine(rows):
    combined = Counter()
    for row in rows:
        combined.update(row)
    return dict(combined)


def summary(retag, dialogues):
    links, totals, strict = assess(retag, dialogues)
    return {
        "links": len(links),
        "by_date": totals,
        "pooled": combine(totals.values()),
        "strict": combine(strict.values()),
        "omit": {date: combine(row for key, row in totals.items() if key != date) for date in totals},
    }


if __name__ == "__main__":
    report = summary(read(Path(sys.argv[1]), 0), read(Path(sys.argv[2]), 1))
    print(json.dumps(report, indent=2, sort_keys=True))
