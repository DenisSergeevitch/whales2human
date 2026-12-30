"""Minimum missing B fives for the May 140b clip 25 comparison."""

import hashlib
import sys
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

US = 1_000_000
HZ = 60_000


@dataclass(frozen=True)
class Mark:
    row: int
    b: bool
    clicks: tuple[int, ...]

    @property
    def start(self):
        return self.clicks[0]

    @property
    def end(self):
        return self.clicks[-1]

    @property
    def issue(self):
        return self.end + 250_000

    @property
    def duration(self):
        return self.end - self.start

    @property
    def compressed(self):
        return 5 * (self.clicks[2] - self.start) >= 3 * self.duration


def peak(wave, i):
    if i < 1200 or i + 60 >= len(wave):
        return False, False
    top = max(abs(wave[i - 60 : i + 61]))
    noise = np.sqrt(np.mean(wave[i - 1200 : i - 300] ** 2))
    return top > 0 and top >= 5 * noise, top >= 0.99


def read(folder):
    stem = folder / "sw140b_Coda_25"
    for suffix, manifest in [("xls", "inputs"), ("flac", "may-audio")]:
        path = stem.with_suffix("." + suffix)
        lines = (Path(__file__).resolve().parents[1] / (manifest + ".sha256")).read_text()
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if [digest, "S04/" + path.name] not in [line.split() for line in lines.splitlines()]:
            raise ValueError(path.name)
    wave, hz = sf.read(stem.with_suffix(".flac"))
    if wave.ndim != 1 or hz != HZ:
        raise ValueError("Unexpected audio format")
    sheet = xlrd.open_workbook(str(stem.with_suffix(".xls"))).sheet_by_name("Sheet1")
    marks, peaks = [], {}
    for row in range(2, sheet.nrows + 1):
        count, role, _, _, *cells = sheet.row_values(row - 1)
        raw = [t for t in cells if t != ""]
        m = Mark(row, bool(role), tuple(round(t * US) for t in raw))
        if (
            role not in (0, 1)
            or count != len(raw)
            or count < 2
            or any(x >= y for x, y in pairwise(m.clicks))
        ):
            raise ValueError(row)
        marks.append(m)
        if not role and count == 5:
            peaks[row] = [
                tuple(sum(col) for col in zip(*(peak(wave, round(t * HZ) + offset) for t in raw)))
                for offset in (0, 1800)
            ]
    return sorted(marks, key=lambda x: x.start), len(wave), peaks


def forecast(p, marks, samples, cutoff=None):
    seen = [x for x in marks if cutoff is None or x.start <= cutoff]
    options = sorted(
        (
            x
            for x in seen
            if not x.b
            and p.start < x.start
            and (cutoff is None or x.end <= cutoff)
            and p.end < x.end <= p.end + 10 * US
        ),
        key=lambda x: x.end,
    )
    if not options:
        return "no A"
    a = options[0]
    if len(options) > 1 and options[1].end == a.end:
        return "tie"
    if len(a.clicks) != 5:
        return "count"
    if a.issue * HZ >= samples * US:
        return "clip"
    if any(x != p and x.b and p.start <= x.start <= a.issue for x in seen):
        return "B start"
    if any(x != a and not x.b and a.start <= x.start <= a.issue for x in seen):
        return "A start"
    return a


def additions(a, priors, strict):
    if not strict:
        yield Mark(-a.row, True, tuple(a.start - 1 + i * a.duration // 4 for i in range(5)))
        return
    for p in sorted(priors, key=lambda x: (x.duration, x.row)):
        if p.end < a.start:
            yield Mark(-a.row, True, tuple(t + a.start - 1 - p.end for t in p.clicks))


def repair(group, marks, samples, strict):
    priors = [x for x in marks if x.b and len(x.clicks) == 5]
    chosen = []
    floor = -1
    for a in sorted(group, key=lambda x: x.start):
        p = next(
            (x for x in priors if x.start > floor and forecast(x, marks, samples, a.issue) == a),
            None,
        )
        if p is None:
            if strict:
                floor = max([floor] + [x.end for x in marks if x.b and x.start < a.start])
            p = next(
                (
                    x
                    for x in additions(a, priors, strict)
                    if x.start > floor
                    and x.duration >= 4
                    and forecast(x, marks + [x], samples, a.issue) == a
                ),
                None,
            )
        if p is None:
            return None
        chosen.append((p, a))
        floor = a.issue
    schedule = marks + [p for p, _ in chosen if p.row < 0]
    for p, a in chosen:
        assert forecast(p, schedule, samples) == forecast(p, schedule, samples, a.issue) == a
        block = Mark(0, True, (a.issue, a.issue + US))
        assert forecast(p, schedule + [block], samples, a.issue) == "B start"
    return tuple(sorted(a.row for p, a in chosen if p.row < 0))


def main(folder):
    marks, samples, peaks = read(folder)
    calls = [x for x in marks if x.row in peaks]
    print(
        "rows, clicks, A fives, C:",
        len(marks),
        sum(len(x.clicks) for x in marks),
        len(calls),
        sum(x.compressed for x in calls),
    )
    baseline = [forecast(p, marks, samples) for p in marks if p.b and len(p.clicks) == 5]
    print("listed P:", Counter(x if isinstance(x, str) else x.row for x in baseline))
    for k in (0, 1):
        values = [v[k] for v in peaks.values()]
        print(
            "shift, peaks, near scale, full rows:",
            k * 1800,
            sum(n for n, _ in values),
            sum(h for _, h in values),
            [r for r in peaks if peaks[r][k][0] == 5],
        )
    for a in calls:
        if not a.compressed:
            print(
                "O, peaks, loose, strict:",
                a.row,
                peaks[a.row][0][0],
                *[repair([a], marks, samples, s) for s in (False, True)],
            )
    pairs = [(c, o) for c in calls if c.compressed for o in calls if not o.compressed]
    triples = [sorted(g, key=lambda a: a.duration) for g in combinations(calls, 3)]
    groups = {
        "inversion": [(c, o) for c, o in pairs if c.duration < o.duration],
        "equal": [(c, o) for c, o in pairs if c.duration == o.duration],
        "bracket": [
            (x, y, z)
            for x, y, z in triples
            if x.duration < y.duration < z.duration
            and x.compressed != y.compressed
            and y.compressed != z.compressed
        ],
    }
    print("mixed pairs:", len(pairs))
    for name, sets in groups.items():
        print(name, len(sets), "without 49", sum(all(a.row != 49 for a in g) for g in sets))
        for strict in (False, True):
            results = [(g, repair(g, marks, samples, strict)) for g in sets]
            print("strict", strict, "repairs:", Counter(r for g, r in results))
            possible = [(g, r) for g, r in results if r is not None]
            print(
                "passing peaks, decoy:",
                *[
                    sum(all(peaks[a.row][k][0] == 5 for a in g) for g, r in possible)
                    for k in (0, 1)
                ],
            )
            if possible:
                g, r = min(possible, key=lambda gr: (len(gr[1]), [a.row for a in gr[0]]))
                print("example in duration order, insert before:", [a.row for a in g], r)

    for deleted in [(47,), (48,), (47, 48)]:
        smaller = [x for x in marks if x.row not in deleted]
        valid = []
        for g in groups["bracket"]:
            if any(a.row in deleted for a in g):
                continue
            r = repair(g, smaller, samples, False)
            if r is not None:
                valid.append((len(r), [a.row for a in g], r))
        print(
            "deleted, brackets by insertions, example:",
            deleted,
            Counter(v[0] for v in valid),
            min(valid, default=None),
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
