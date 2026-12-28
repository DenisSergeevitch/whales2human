"""Vectorize candidate extraction, then match the flanks of each candidate."""
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PAIRS, SHIFTS, np, run, stretch_labels


def candidates(times, plant):
    width = 9 if plant else 8
    if len(times) < width:
        return
    windows = np.lib.stride_tricks.sliding_window_view(times, width)
    gaps = np.diff(windows, axis=1)
    side = gaps[:, [0, 1, 2, -3, -2, -1]]
    pace = np.median(side, axis=1)
    right = 5 if plant else 4
    centre_gap = windows[:, right] - windows[:, 3]
    valid = ((pace >= .4) & (pace <= 1)
             & (np.abs(side - pace[:, None]) <= .1 * pace[:, None]).all(axis=1)
             & (centre_gap >= 1.9 * pace) & (centre_gap <= 2.1 * pace))
    if plant:
        valid &= ((gaps[:, 3:5] >= .9 * pace[:, None])
                  & (gaps[:, 3:5] <= 1.1 * pace[:, None])).all(axis=1)
    for rank in np.flatnonzero(valid):
        yield int(rank), windows[rank], float(pace[rank]), right


def links(a, b, r):
    def matches(flank):
        start = flank[0]
        lo = b.searchsorted(start - 3, side="right")
        hi = min(b.searchsorted(start + 3), len(b) - 3)
        for idx in range(lo, hi):
            block = b[idx:idx + 4]
            if np.all(np.abs(np.diff(block) - np.diff(flank)) < .002):
                yield idx, block - flank

    result = []
    for left, left_delays in matches(a[:4]):
        for right, right_delays in matches(a[r:]):
            if right < left + 4:
                continue
            delays = np.r_[left_delays, right_delays]
            if np.all(np.abs(delays) < 3) and np.ptp(delays) < .020:
                result.append((left, right, delays))
    return result


def classify(interior, left, right, h, low, high, a0, a1):
    if len(interior) == 0:
        return "no_middle"
    if len(interior) != 1:
        return "multiple_middle"
    center = float(interior[0])
    midpoint = (a0 + a1) / 2
    if not (.9 * h <= center - left <= 1.1 * h and .9 * h <= right - center <= 1.1 * h):
        return "irregular_middle"
    if not (a0 < center - high and center - low < a1
            and midpoint - .1 * h <= center - high and center - low <= midpoint + .1 * h):
        return "outside_envelope"
    return "bridge"


def observed(a, b, r, h, left, right, delays, sensor):
    lo, hi = b[left + 3], b[right]
    interior = b[left + 4:right]
    bounds = float(min(delays)) - .020, float(max(delays)) + .020

    def grade(values):
        return classify(values, lo, hi, h, *bounds, a[3], a[r])

    def placebo(shift):
        if not sensor.covers(min(a[0] - 8, lo + shift), max(a[-1] + 8, hi + shift)):
            return None
        l = b.searchsorted(lo + shift, side="right")
        u = b.searchsorted(hi + shift)
        return grade(b[l:u] - shift) == "bridge"

    return interior, grade, placebo


def analyze(clicks, sensors):
    real, calibration = [], []
    seen_flanks = set()
    for date, first, second, _ in PAIRS:
        for first_tag, second_tag in ((first, second), (second, first)):
            a, b = clicks[first_tag], clicks[second_tag]
            sa, sb = sensors[first_tag], sensors[second_tag]
            for plant, records in ((False, real), (True, calibration)):
                for rank, window, h, r in candidates(a, plant):
                    row = {"date": date, "tag": first_tag, "rank": rank,
                           "midpoint": float((window[3] + window[r]) / 2)}
                    records.append(row)
                    if not sa.covers(window[0] - 5, window[-1] + 5):
                        row["status"] = "a_uncovered"
                        continue
                    if not sb.covers(window[0] - 8, window[-1] + 8):
                        row["status"] = "b_uncovered"
                        continue
                    linked = links(window, b, r)
                    if len(linked) != 1:
                        row["status"] = "no_link" if not linked else "multiple_links"
                        continue
                    left, right, delays = linked[0]
                    row["flanks"] = [left, right]
                    interior, grade, placebo = observed(window, b, r, h, left, right, delays, sb)
                    if not plant:
                        key = tuple(sorted(((first_tag, rank + 3, rank + r),
                                            (second_tag, left + 3, right))))
                        if key in seen_flanks:
                            row["status"] = "duplicate"
                            continue
                        seen_flanks.add(key)
                        row["status"] = grade(interior)
                    else:
                        if (len(interior) != 1
                                or not .9 * h <= interior[0] - b[left + 3] <= 1.1 * h
                                or not .9 * h <= b[right] - interior[0] <= 1.1 * h
                                or abs(window[4] - (interior[0] - median(delays))) > .1 * h):
                            row["status"] = "centre_unlabelled"
                            continue
                        # A's absent centre leaves the flanks and their link unchanged.
                        # B's deleted interior cannot change either four-mark flank.
                        edited = np.delete(b, left + 4)
                        double = links(window, edited, r)
                        same = (len(double) == 1 and double[0][:2] == (left, right - 1)
                                and np.array_equal(delays, double[0][2]))
                        row["status"] = "centre_labelled" if same else "changed_link_after_deletion"
                        row["one"] = grade(interior) == "bridge"
                        row["two"] = grade([]) == "bridge" if same else False
                    row["shifts"] = [placebo(shift) for shift in SHIFTS]
    stretch_labels([row for row in real if row["status"] != "duplicate"])
    return {"real": real, "calibration": calibration}


if __name__ == "__main__":
    run(analyze)
