"""Exact sums for complete clip reconstructions and their two-role changes."""

import csv
from collections import Counter, defaultdict
from itertools import combinations, chain
from typing import NamedTuple

from score import B, CUT, DAYS, T, day, predict, windows

ENDS = ("listed", "file")


class Score(NamedTuple):
    n: int = 0
    positive: int = 0
    gain: int = 0

    @property
    def margin(self):
        return self.gain - self.n * CUT

    def report(self):
        return dict(
            n=self.n,
            returns=self.positive,
            numerator=self.gain,
            gain=round(self.gain / (B * B * self.n), 10) if self.n else None,
        )


def total(scores):
    z = list(scores)
    return Score(*(sum(r[i] for r in z) for i in range(3)))


def edits(ids):
    ids = sorted(ids)
    return chain.from_iterable(combinations(ids, n) for n in range(3))


def classify(clips, ends, fits, *, base_only=False, private=None):
    """Refit nothing in May. Recompute all windows affected by the role changes."""
    lookup = {}
    cases = {}
    counts = {d: Counter() for d in DAYS}
    for rec, rows in clips.items():
        for flips in [()] if base_only else edits(c.index for c in rows):
            trials = []
            for _, u, x, y, covered in windows(
                rows, flips, None if flips else counts[day(rec)]
            ):
                code = lookup.setdefault(x, len(lookup))
                trials.append((code, y, covered, ends[rec] >= u + 3 * T))
            cases[rec, flips] = trials
    probs = predict(fits, list(lookup))
    if private is not None:
        # R sees individual windows, along with empty-case headers. It aggregates
        # and joins edits across files without using the Python scores.
        with (private / "cases.csv").open("x") as cf, (private / "windows.csv").open("x") as wf:
            cw = csv.writer(cf)
            ww = csv.writer(wf)
            cw.writerow(["file", "day", "a", "b"])
            ww.writerow(["case_id", "feature", "y", "listed", "file_end"])
            for index, ((rec, flips), trials) in enumerate(cases.items(), 1):
                a, b = (*flips, *([-1] * (2 - len(flips))))
                cw.writerow([rec, day(rec), a, b])
                ww.writerows(
                    (index, k + 1, y, int(listed), int(file)) for k, y, listed, file in trials
                )
    result = {}
    for key, trials in cases.items():
        scores = [[], []]
        for code, y, a, b in trials:
            p, q = map(int, probs[code])
            row = Score(1, y, (p - q) * (p + q - 2 * B * y))
            for j, ok in enumerate((a, b)):
                if ok:
                    scores[j].append(row)
        result[key] = tuple(map(total, scores))
    return result, counts, list(lookup), probs


def breakdown(clips, scores):
    return {
        d: {
            end: total(scores[rec, ()][j] for rec in clips if day(rec) == d).report()
            for j, end in enumerate(ENDS)
        }
        for d in DAYS
    }


def face(clips, scores):
    """Partition by day and file. A two-edit set can touch at most two files."""
    idx = {row.index: k for k, rows in clips.items() for row in rows}
    groups = {
        row.index: DAYS.index(day(k)) * 2 + int(not row.wearer)
        for k, rows in clips.items()
        for row in rows
    }
    sums = {
        (d, j): total(scores[rec, ()][j] for rec in clips if day(rec) == d)
        for d in DAYS
        for j in (0, 1)
    }
    families = [set(), set()]
    for flips in edits(idx):
        touched = defaultdict(list)
        for i in flips:
            touched[idx[i]].append(i)
        for j, fail in enumerate(families):
            margins = [sums[d, j].margin for d in DAYS]
            covered = [sums[d, j].n for d in DAYS]
            for rec, part in touched.items():
                i = groups[part[0]] // 2
                before, after = scores[rec, ()][j], scores[rec, tuple(part)][j]
                margins[i] += after.margin - before.margin
                covered[i] += after.n - before.n
            # Zero margin passes only when the day's mean gain is defined.
            if min(covered) == 0 or min(margins) < 0:
                fail.add(flips)
    return groups, [*families, families[0] | families[1]]


def check_coverage(clips, guaranteed):
    """At most two files can change their original roles. Keep a third nonempty file.

    guaranteed[rec] is true only if every permitted insertion pattern without
    original flips leaves a covered window for both end conventions in that file.
    """
    for d in DAYS:
        if sum(bool(guaranteed[r]) for r in clips if day(r) == d) < 3:
            raise ValueError("need a separate empty-day check")
