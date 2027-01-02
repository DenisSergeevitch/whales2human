"""Reconstruct the same pairs from literal time tests and scalar pressure fits."""
import argparse
import math
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import Coda, GROUP, Recording, np, recordings
from score import Timeline, run


def reference(recording, shift):
    p, valid, rate = recording.pressure, recording.good, recording.rate
    codas = sorted(recording.codas, key=lambda row: (row.start, row.line))
    used = []
    selected = []

    def tick(time):
        return math.floor(time * rate) + shift

    def valid_span(first, last):
        return first >= 0 and last < len(p) and all(valid[first:last + 1])

    def climb(lo, hi):
        first, last = tick(lo), tick(hi)
        denom = sum((2 * i - first - last) ** 2 for i in range(first, last + 1))
        weighted = math.fsum((2 * i - first - last) * (float(p[i]) - float(p[first]))
                             for i in range(first, last + 1))
        return 2 * weighted / denom * float(rate)

    def model(anchor, rec, prefix=None):
        if prefix is None:
            prefix = [row for row in codas if row.start <= anchor + 1]
        point, end = tick(anchor), tick(anchor + 1)
        if not valid_span(tick(anchor - 6), end) or p[point] < 3 or p[end] < 3:
            return None
        near = end
        while near >= 0 and end - near <= 120 * rate and valid[near]:
            if p[near] <= 2:
                break
            near -= 1
        else:
            return None
        earlier = climb(anchor - D("4.1"), anchor - D("2.1"))
        recent = climb(anchor - D("2.1"), anchor - D(".1"))
        current = climb(anchor, anchor + 1)
        if min(earlier, recent, current) < .2 or recent < earlier - .05 or current < recent - .05:
            return None
        local = [row for row in prefix if row.rec == rec and anchor - 10 <= row.start < anchor]
        return near, (float(p[end]), (end - near) / float(rate), current, recent - earlier,
                      sum(row.wearer for row in local), sum(row.outside for row in local))

    def result(time, features):
        q = time + 1
        if features is None or not valid_span(tick(q), tick(q + 5)):
            return None
        start = features[1][2]
        first = climb(q + 1, q + 2)
        second = climb(q + 2, q + 3)
        recovered = climb(q + 3, q + 5)
        return int(first <= .5 * start and second <= .5 * start and recovered >= .8 * start)

    def blocked(anchor):
        return any(max(anchor + 2, prior + 2) <= min(anchor + 6, prior + 6) for prior in used)

    def prefix_rows(t):
        return [row for row in codas if row.start <= t + 1]

    def declared_other(anchor, prefix, ignore=None):
        for row in prefix:
            if row.line == ignore:
                continue
            left = anchor - (1 if row.wearer else D(".1"))
            if any(left <= moment <= anchor + 1 for moment in row.marks):
                return True
        return False

    # Explicitly restrict the prefix and all competing marks to each issue time.
    # A mark at the cutoff can enter competition, while it cannot enter [a-10,a).
    for row in codas:
        t, rec = row.start, row.rec
        if not row.outside or len(row.marks) < 3:
            continue
        prefix = prefix_rows(t)
        prefix_marks = tuple(mark for mark in row.marks if mark <= t + 1)
        if (len(prefix_marks) < 3 or prefix_marks[1] - t < D(".015")
                or prefix_marks[2] - prefix_marks[1] < D(".015")):
            continue
        if declared_other(t, prefix, row.line) or blocked(t):
            continue
        real = model(t, rec, prefix)
        if real is None:
            continue
        offers = []
        for lag in range(8, 33):
            u = t - lag
            pseudo_prefix = prefix_rows(u)
            if not any(other.start <= u - 6 and other.rec == rec for other in pseudo_prefix):
                continue
            if any(other.rec != rec and u - 6 <= other.start <= u + 1 for other in pseudo_prefix):
                continue
            if blocked(u) or declared_other(u, pseudo_prefix):
                continue
            control = model(u, rec, pseudo_prefix)
            if control is None or control[0] != real[0]:
                continue
            calipers = (15, 20, .15, .10, 2, 2)
            delta = [abs(right - left) for right, left in zip(real[1], control[1])]
            if not any(diff > bound for diff, bound in zip(delta, calipers)):
                offers.append((sum(diff / bound for diff, bound in zip(delta, calipers)), lag, control))
        if offers:
            _, lag, control = min(offers)
            u = t - lag
            used += [t, u]
            selected.append((row, u, real, control))
    answer = []
    for row, u, real, control in selected:
        t = row.start
        answer.append((recording.tag, row.line, str(u), real[0], result(t, real), result(u, control),
                       result(t - 7, model(t - 7, row.rec)), result(u - 7, model(u - 7, row.rec))))
    return answer


def equal_group_contrast(rows, real, pseudo):
    by_dives = defaultdict(dict)
    for tag, _, _, dive, *hits in rows:
        # Multiple case rows in one excursion receive equal weight before the date vote.
        by_dives[tag].setdefault(dive, []).append(hits[real] - hits[pseudo])
    grouped = defaultdict(list)
    for tag, dives in by_dives.items():
        date = math.fsum(sum(votes) / len(votes) for votes in dives.values()) / len(dives)
        grouped[GROUP.get(tag, tag)].append(date)
    groups = {group: math.fsum(dates) / len(dates) for group, dates in grouped.items()}
    return groups, math.fsum(groups.values()) / len(groups) if groups else None


def test_cutoff():
    target = Coda(2, "R", D(40), False, True, (D(40), D("40.2"), D("40.4")))
    amended = Coda(2, "R", D(40), False, True, (*target.marks, D("41.001")))
    at_issue = Coda(3, "R", D(41), False, True, (D(41),))
    after = Coda(3, "R", D("41.001"), False, True, (D("41.001"),))
    p = np.zeros(1000)
    valid = np.ones_like(p, dtype=bool)
    for rows, expected in (((target,), None), ((amended, after), None),
                           ((target, at_issue), "competing_mark")):
        timeline = Timeline(Recording("synthetic", D(10), p, valid, rows), 0)
        assert timeline.initial_reason(rows[0]) == expected

def main():
    test_cutoff()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s06", type=Path)
    args = parser.parse_args()
    reference_panels = {shift: [] for shift in (-1, 0, 1)}
    for recording in recordings(args.retag, args.s06):
        for shift in reference_panels:
            reference_panels[shift].extend(reference(recording, shift))
    summary, observed, _ = run(args.retag, args.s06)
    for shift, rows in reference_panels.items():
        actual = [key for key, _ in observed[shift]]
        if rows != actual:
            difference = next((pair for pair in zip(rows, actual) if pair[0] != pair[1]), None)
            raise AssertionError(f"{shift=}: {len(rows)} vs {len(actual)}; first mismatch {difference}")
        scored = [row for row in rows if row[4] is not None and row[5] is not None]
        common = [row for row in scored if row[6] is not None and row[7] is not None]
        expected = summary["panels"][shift]
        assert len(scored) == expected["scored"] and len(common) == expected["placebo_pairs"]
        assert sum(row[4] for row in scored) == expected["real_hits"]
        assert sum(row[5] for row in scored) == expected["pseudo_hits"]
        groups, delta = equal_group_contrast(scored, 0, 1)
        assert groups.keys() == expected["groups"].keys()
        for key, value in groups.items():
            assert math.isclose(value, expected["groups"][key], abs_tol=1e-12)
        for vote, name in ((delta, "delta"),
                           (equal_group_contrast(common, 0, 1)[1], "common_forward_delta"),
                           (equal_group_contrast(common, 2, 3)[1], "common_before_delta")):
            if vote is None:
                assert expected[name] is None
            else:
                assert math.isclose(vote, expected[name], abs_tol=1e-12)
        print(f"{shift:+} samples: {len(rows)} locked, {len(scored)} scored, "
              f"{len(common)} placebo pairs, {expected['real_hits']} vs {expected['pseudo_hits']}, "
              f"group contrast {delta}")
    print("Independent pressure fit, locked keys and outcome counts agree.")


if __name__ == "__main__":
    main()
