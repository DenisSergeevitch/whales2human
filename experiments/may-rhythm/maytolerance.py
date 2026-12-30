"""Error, late choice and power sensitivity of a two-opening interval test."""

import sys
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import maybend as b
import maydistance as md
from common import table
from mayenergy import eligible

KEYS = ("R", "S", "common")
END = 270
POWER = [F(i) for i in (".1", ".05", ".2", ".25", ".5")]


def assess(data, e):
    return {k: b.decision(rows) for k, rows in b.outcomes(data, e, 10, 5).items()}


def precision(data, key):
    def flag(ms):
        return assess(data, ms / 1000)[key]

    lo, hi = F(0), F(5)
    assert flag(hi) == "overlap"
    if flag(lo) == "overlap":
        return "overlap at zero", "overlap at zero"
    for _ in range(38):
        mid = (lo + hi) / 2
        if flag(mid) == "overlap":
            hi = mid
        else:
            lo = mid
    assert flag(hi) == "overlap" and flag(lo) != "overlap"
    return float(lo), float(hi)


def relative(peaks, key):
    k, _l, _i = key
    return peaks[key] - peaks[k, 2, 1]


def allowed(samples, peaks, level):
    # At all requested thresholds the chosen peak itself must remain available.
    sides = {
        key: [(d, relative(peaks, key) + F(d, b.FS)) for d, p in seq if p >= level]
        for key, seq in samples.items()
    }
    assert all(any(j == 0 for j, t in seq) for seq in sides.values())

    def evaluate(stop):
        data = {}
        for (k, l, i), seq in sides.items():
            items = data.setdefault(("RS"[k], {2: 1, 6: 2}[l]), [])
            assert len(items) == i - 1
            right = next(t for d, t in reversed(seq) if d <= stop)
            items.append((seq[0][1], right))
        return data

    return evaluate


def duration_checks(folder, out):
    cases = b.read()
    rows = []
    for name, data in cases.items():
        for key in KEYS:
            low, high = precision(data, key)
            row = {"centers": name, "site": key, "error_low_ms": low, "error_high_ms": high}
            for s in ("0", ".25", ".4", ".45", ".5"):
                row["e" + s] = assess(data, F(s) / 1000)[key]
            rows.append(row)
            if key == "common":
                print("error", *row.values())
    table(out, "may-tolerance-ms.tsv", rows)
    _, marks, ap = md.read(folder)
    peaks = ap[90]
    samples = {q: eligible(folder, marks, peaks, *q, 21) for q in sorted(marks)}
    assert len(samples) == 12 and max(d for seq in samples.values() for d, _ in seq) < END
    grid = []
    for level in POWER:
        centers = allowed(samples, peaks, level**2)
        if level == F(1, 10):
            assert centers(0) == cases["through_peak"] and centers(END) == cases["extended"]
        allchecks = [assess(centers(t), b.E) for t in range(END + 1)]
        for key in KEYS:
            ok = [i for i, f in enumerate(allchecks) if f[key] == "overlap"]
            assert not ok or ok == list(range(ok[0], END + 1))
            row = {
                "rms": float(level),
                "site": key,
                "at_peak": allchecks[0][key],
                "at_end": allchecks[-1][key],
                "first_late_ticks": ok[0] if ok else "",
                "first_late_ms": round(ok[0] / 60, 9) if ok else "",
                "previous": allchecks[ok[0] - 1][key] if ok and ok[0] else "",
            }
            grid.append(row)
            if level == F(1, 10):
                print("late", *row.values())
    table(out, "may-tolerance-late.tsv", grid)
    cuts = []
    for label, end in [("through_peak", 0), ("extended", END)]:
        levels = sorted(
            {F(0), F(1)} | {p for seq in samples.values() for d, p in seq if d <= end and p <= 1}
        )

        def case(j, levels=levels, end=end):
            return assess(allowed(samples, peaks, levels[j])(end), b.E)["common"]

        left, right = -1, len(levels)
        while left + 1 < right:
            m = (left + right) // 2
            if case(m) == "overlap":
                left = m
            else:
                right = m
        assert left < 0 or case(left) == "overlap"
        assert right == len(levels) or case(right) != "overlap"
        row = {
            "centers": label,
            "at_zero": case(0),
            "at_one": case(-1),
            "max_sq": str(levels[left]) if left >= 0 else "",
            "max_rms": round(sqrt(levels[left]), 11) if left >= 0 else "",
            "next_sq": str(levels[right]) if right < len(levels) else "",
            "next_rms": round(sqrt(levels[right]), 11) if right < len(levels) else "",
            "next_decision": case(right) if right < len(levels) else "",
        }
        cuts.append(row)
        print("RMS", *row.values())
    table(out, "may-tolerance-rms.tsv", cuts)
    print("Outer intervals only. Overlap alone does not demonstrate a feasible shared trajectory.")


if __name__ == "__main__":
    duration_checks(*map(Path, sys.argv[1:]))
