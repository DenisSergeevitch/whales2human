"""T-416 sequential-source comparison. Python 3.11 standard library."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
from statistics import mean, median


DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = dict(zip(
    ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a",
     "sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"),
    ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
     "2015-03-26", "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10",
     "2016-04-12", "2016-04-24", "2016-05-12", "2016-05-13"),
))
LIMITS = tuple(map(Fraction, ("1.5", "2", "1", ".75", ".35", ".35", ".35",
                              "2", "2", "1", "1")))


def fraction(value):
    try:
        return Fraction(value)
    except (ValueError, TypeError, ZeroDivisionError):
        return None


@dataclass(frozen=True)
class Mark:
    row: int
    start: Fraction
    focal: Fraction | None
    label: Fraction | None
    count: Fraction | None
    gaps: tuple
    pulse: Fraction | None

    @property
    def end(self):
        return self.start + sum(self.gaps) if self.gaps else None

    @property
    def upper(self):
        return self.end if self.end is not None else self.start + 10


@dataclass(frozen=True)
class Cue:
    row: int
    time: Fraction
    last_label: Fraction
    switch: bool
    pulse: str
    features: tuple


def parse(mark, row):
    count = fraction(mark["nClicks"])
    gaps = ()
    if count is not None and count.denominator == 1 and 2 <= count <= 41:
        stored = [fraction(mark[f"ICI{i}"]) for i in range(1, 41)]
        needed = int(count) - 1
        first = stored[:needed]
        if all(gap is not None and gap > 0 for gap in first):
            gaps = tuple(first)
        elif 0 in first:
            recovered = [gap for gap in stored if gap is not None and gap > 0][:needed]
            duration = fraction(mark["Duration"])
            if (len(recovered) == needed and duration is not None
                    and abs(sum(recovered) - duration) <= Fraction(1, 10**7)):
                gaps = tuple(recovered)
    pulses = [fraction(mark[f"IPI{i}"]) for i in range(1, 5)]
    pulses = [value for value in pulses if value is not None and 1 <= value <= 10]
    return Mark(row, Fraction(mark["TsTo"]), fraction(mark["Focal"]),
                fraction(mark["Whale"]), count, gaps,
                median(pulses) if len(pulses) >= 3 else None)


def read_segments(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S19A checksum mismatch")
    views = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row, mark in enumerate(csv.DictReader(source), 2):
            if mark["Tag"] in DATES:
                views[mark["Tag"], mark["REC"]].append(parse(mark, row))
    segments = defaultdict(list)
    for (tag, _rec), view in sorted(views.items()):
        segment = []
        for mark in sorted(view, key=lambda m: (m.start, m.row)):
            if segment and mark.start - segment[-1].start > 30:
                segments[DATES[tag]].append(segment)
                segment = []
            segment.append(mark)
        segments[DATES[tag]].append(segment)
    return segments


def echo(first, second):
    return (second.start - first.start <= Fraction(1, 2)
            and first.count == second.count
            and all(abs(a - b) <= Fraction(1, 500)
                    for a, b in zip(first.gaps, second.gaps)))


def pulse_mark(a, c, switch):
    if a.pulse is None or c.pulse is None:
        return "unknown"
    distance = abs(a.pulse - c.pulse)
    if (switch and distance > Fraction(3, 10)) or (
            not switch and distance <= Fraction(15, 100)):
        return "corroborating"
    return "conflicting"


def make_cue(segment, index, previous, ties, margin):
    history = segment[:index]
    w, *next_marks = segment[index:index + 4]
    if len(next_marks) < 2 or any(mark.focal != 0 for mark in next_marks[:2]):
        return None, "next two marks"
    a, c = next_marks[:2]
    if any(m.label is None or m.label.denominator != 1 or m.label <= 0 for m in (a, c)):
        return None, "unknown label"
    if previous is None:
        return None, "no preceding wearer"
    if any(ties[m.start] != 1 for m in (previous, w, a, c)):
        return None, "tied onset"
    if any(m.end is None for m in (previous, w, a, c)):
        return None, "incomplete coda"
    prior_gap = w.start - previous.end
    first_gap = a.start - w.end
    pair_gap = c.start - a.end
    t = c.end + margin
    if not (0 < prior_gap <= 30 and margin <= first_gap <= 6
            and margin <= pair_gap <= 4 and c.end - w.end <= 12):
        return None, "gap limits"
    if any(m.upper > w.start or m.upper >= a.start for m in history):
        return None, "pre-wearer mark running"
    if any(echo(m, n) for m, n in combinations((w, a, c), 2)):
        return None, "possible echo"
    if len(next_marks) == 3 and next_marks[2].start <= t:
        return None, "extra mark before decision"
    recent = Counter(m.focal for m in (*history, w) if a.start - 10 <= m.start < a.start)
    if set(recent) - {0, 1}:
        return None, "unknown recent role"
    switch = a.label != c.label
    features = (t - w.end, prior_gap, first_gap, pair_gap, w.end - w.start,
                a.end - a.start, c.end - c.start, a.count, c.count, recent[1], recent[0])
    return Cue(c.row, t, c.label, switch, pulse_mark(a, c, switch), features), None


def candidates(segment, margin):
    previous = None
    ties = Counter(m.start for m in segment)
    counts = Counter()
    cues = []
    for index, mark in enumerate(segment):
        if mark.focal == 1:
            cue, exclusion = make_cue(segment, index, previous, ties, margin)
            previous = mark
            if exclusion:
                counts[exclusion] += 1
            else:
                cues.append(cue)
    return cues, counts


def match(cues):
    switch = [cue for cue in cues if cue.switch]
    repeat = [cue for cue in cues if not cue.switch]
    edges = []
    for s in switch:
        for r in repeat:
            if s.last_label != r.last_label or abs(s.time - r.time) > 60:
                continue
            distance = tuple(abs(x - y) / limit for x, y, limit
                             in zip(s.features, r.features, LIMITS))
            if max(distance) <= 1:
                edges.append((sum(distance), s.row, r.row, s, r))
    used = set()
    pairs = []
    for _, srow, rrow, switch_cue, repeat_cue in sorted(edges):
        if srow in used or rrow in used:
            continue
        used.update((srow, rrow))
        pairs.append((switch_cue, repeat_cue))
    return pairs


def outcome(segment, cue, ties):
    next_wearer = next((m for m in segment if m.focal == 1 and m.start > cue.time), None)
    if next_wearer is None or ties[next_wearer.start] != 1 or next_wearer.start - cue.time > 10:
        return None
    return int(next_wearer.start - cue.time <= 2)


def bootstrap(values):
    rand = Random(416)
    draws = sorted(mean(rand.choices(values, k=len(values))) for _ in range(9999))
    return draws[249], draws[9749]


def show(value):
    return "NA" if value is None else f"{float(value):+.4f}"


def analyse(segments, title, margin, corroborating_only=False):
    print(f"\n{title}")
    dated = {}
    bounds = []
    pooled = Counter()
    print("date segments switch repeat pulse_C/pulse_X/pulse_U each unknown_S unknown_R matched known S_prompt R_prompt difference")
    for date, groups in sorted(segments.items()):
        known = []
        by_role = Counter()
        pairs = []
        disposition = Counter()
        for segment in groups:
            cues, exclusions = candidates(segment, margin)
            disposition.update(exclusions)
            for cue in cues:
                by_role[cue.switch, cue.pulse] += 1
            if corroborating_only:
                cues = [cue for cue in cues if cue.pulse == "corroborating"]
            matches = match(cues)
            ties = Counter(m.start for m in segment)
            scores = {cue.row: outcome(segment, cue, ties) for cue in cues}
            for cue in cues:
                print(f"cue {date} {cue.row} {int(cue.switch)} {scores[cue.row]}")
                by_role[cue.switch, "eligible"] += 1
                if scores[cue.row] is None:
                    by_role[cue.switch, "unknown return"] += 1
            for switch, repeat in matches:
                s, r = scores[switch.row], scores[repeat.row]
                pairs.append((s, r))
                pooled[s, r] += 1
                print(f"pair {date} {switch.row} {repeat.row} {s} {r}")
                if s is not None and r is not None:
                    known.append((s, r))
        if pairs:
            bounds.append(tuple(mean((fill if s is None else s) -
                                     (1 - fill if r is None else r) for s, r in pairs)
                                for fill in (0, 1)))
        numerator = sum(s - r for s, r in known)
        difference = Fraction(numerator, len(known)) if known else None
        if known:
            dated[date] = (len(known), difference)
        labels = "/".join(str(by_role[role, status])
                          for role in (True, False)
                          for status in ("corroborating", "conflicting", "unknown"))
        print(date, len(groups), by_role[True, "eligible"], by_role[False, "eligible"],
              labels, by_role[True, "unknown return"], by_role[False, "unknown return"],
              len(pairs), len(known), sum(s for s, _ in known), sum(r for _, r in known),
              show(difference))
        print("exclusions", date, dict(sorted(disposition.items())))
    print("joint outcomes", dict(pooled))
    if bounds:
        print("coverage bounds", *(show(mean(direction)) for direction in zip(*bounds)))
    if not dated:
        print("Inconclusive, no known pairs")
        return
    values = [difference for _, difference in dated.values()]
    estimate = mean(values)
    lower, upper = bootstrap(values)
    dominant = max(dated, key=lambda date: dated[date][0])
    reduced = [difference for date, (_, difference) in dated.items() if date != dominant]
    without = mean(reduced) if reduced else None
    print("date-balanced estimate, lower, upper, without", dominant,
          *(show(value) for value in (estimate, lower, upper, without)))
    support = sum(n for n, _ in dated.values()) >= 15 and sum(n >= 3 for n, _ in dated.values()) >= 3
    if not support:
        print("Inconclusive, below support floor")
    elif estimate >= Fraction(1, 10) and lower > 0 and without is not None and without > 0:
        print("Passed the exploratory comparison")
    elif estimate <= 0 or upper < Fraction(1, 10):
        print("Failed the proposed gain")
    else:
        print("Inconclusive, uncertainty or sensitivity")


def check_future_invariance():
    def mark(row, start, focal, label):
        return Mark(row, Fraction(start), focal, label, 2, (Fraction(1, 5),), None)
    prefix = [mark(2, 1, 1, 1), mark(3, 3, 1, 1), mark(4, 4, 0, 2), mark(5, 5, 0, 3)]
    early = prefix + [mark(6, 6, 1, 1)]
    late = prefix + [mark(6, 8, 1, 1)]
    original = candidates(early, Fraction(1, 20))[0]
    assert len(original) == 1 and original == candidates(late, Fraction(1, 20))[0]
    assert outcome(early, original[0], Counter(m.start for m in early)) == 1
    assert outcome(late, original[0], Counter(m.start for m in late)) == 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    args = parser.parse_args()
    check_future_invariance()
    recordings = read_segments(args.retag)
    analyse(recordings, "PRIMARY", Fraction(1, 20))
    analyse(recordings, "PULSE SCREEN", Fraction(1, 20), corroborating_only=True)
    analyse(recordings, "100 MS BUFFER", Fraction(1, 10))
