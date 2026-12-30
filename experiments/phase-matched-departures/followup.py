"""Recount the post hoc March support and horizon checks in PR #4636."""
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
import runpy


def report(gaps, start, end, band_hours):
    """Enumerate control lags from the recipient's intervals first."""
    tags = sorted(gaps)
    output = []
    for b in tags:
        for back, leave, row in gaps[b]:
            anchors = [
                (cue, a)
                for a in tags if a != b
                for a_back, cue, _ in gaps[a]
                if start <= cue <= end - 120 and back < cue < leave
                and abs(a_back - back) > 300
            ]
            if not anchors:
                continue
            cue, a = min(anchors)
            age = cue - back
            controls = []
            for other_back, other_leave, other_row in gaps[b]:
                moment = other_back + age
                if other_row == row or not start <= moment <= end - 120:
                    continue
                if moment >= other_leave or abs(moment - cue) > 86400:
                    continue
                if band_hours and moment % 86400 // (3600 * band_hours) != cue % 86400 // (3600 * band_hours):
                    continue
                if any(
                    a_back < moment < a_leave and abs(a_back - other_back) > 300
                    for a_back, a_leave, _ in gaps[a]
                ):
                    controls.append(other_leave - moment)
            if controls:
                output.append((cue, leave - cue, controls))
    return output


def counts(cases, lo, hi):
    """Retain the same opportunities as the frozen 120 s roster."""
    seen = sum(lo < observed <= hi for _, observed, _ in cases)
    expected = sum(
        Fraction(sum(lo < lag <= hi for lag in controls), len(controls))
        for _, _, controls in cases
    )
    return seen, len(cases), expected


def main():
    checker = runpy.run_path(str(Path(__file__).with_name("check.py")))
    read = checker["read"]
    stamp = checker["timestamp"]
    pinned = read()
    tags = ("4400837", "4405841", "4405843", "4405963")
    gaps = {tag: pinned[tag] for tag in tags}
    start = stamp("2007-03-27T21:50:00Z")
    end = stamp("2007-03-30T00:00:00Z")
    march = report(gaps, start, end, 6)
    frequencies = Counter(len(controls) for _, _, controls in march)
    positive_support = sum(any(lag <= 120 for lag in controls) for _, _, controls in march)
    hits_without_support = sum(
        observed <= 120 and all(lag > 120 for lag in controls)
        for _, observed, controls in march
    )
    hit_dates = Counter(
        datetime.fromtimestamp(cue, timezone.utc).date().isoformat()
        for cue, observed, _ in march if observed <= 120
    )
    assert frequencies == {1: 14, 2: 3, 3: 8, 6: 1}
    assert positive_support == 3 and hits_without_support == 3
    assert hit_dates == {"2007-03-28": 4, "2007-03-29": 2}
    print("March control set sizes:", dict(sorted(frequencies.items())))
    print(f"Positive controls in {positive_support}/26 sets; {hits_without_support}/6 hits without positive controls")
    print("Observed hit dates (UTC index):", dict(sorted(hit_dates.items())))

    comparisons = [
        ("(0,60]", march, 0, 60, (1, 26, Fraction(1))),
        ("(0,120]", march, 0, 120, (6, 26, Fraction(5, 3))),
        ("(0,180]", march, 0, 180, (6, 26, Fraction(10, 3))),
        ("(0,300]", march, 0, 300, (13, 26, Fraction(23, 3))),
        ("(120,240]", march, 120, 240, (1, 26, Fraction(9, 2))),
        ("no UTC band", report(gaps, start, end, None), 0, 120, (10, 43, Fraction(61, 21))),
        ("three-hour UTC bands", report(gaps, start, end, 3), 0, 120, (5, 17, Fraction(3, 2))),
    ]
    for label, cases, lo, hi, expected in comparisons:
        seen, n, control = counts(cases, lo, hi)
        assert (seen, n, control) == expected
        print(f"{label}: {seen}/{n} vs {control} ({float(control):.2f})")
    print("FOLLOW-UP CHECK PASS")


if __name__ == "__main__":
    main()
