"""Independently rebuild the W03 pairs, match counts and decision totals."""
import csv
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from runpy import run_path


COMMON = run_path(str(Path(__file__).with_name("w03_shared_marks.py")))
SHIFTS, WIDTHS, run = (COMMON[name] for name in ("SHIFTS", "WIDTHS", "run"))


def matching_size(xs, ys, shift, tolerance):
    used_masks = {0}
    for i, x in enumerate(xs):
        eligible = [1 << j for j, y in enumerate(ys)
                    if (i, j) != (0, 0) and -tolerance <= y + shift - x <= tolerance]
        used_masks |= {used | bit for used in used_masks for bit in eligible if not used & bit}
    return max(mask.bit_count() for mask in used_masks)


def comparisons(a, b):
    return [[matching_size(a, b, shift, width) for shift in (0, *SHIFTS)] for width in WIDTHS]


def rebuild(path, tags, original):
    marks = []
    by_line = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        start_col, rec_col, role_col, n_col, *ici = [
            header.index(key) for key in ("TsTo", "REC", "Whale", "nClicks", "ICI1", "ICI2", "ICI3", "ICI4")
        ]
        for row_number, values in enumerate(reader, 2):
            rec = values[rec_col]
            if rec[2:6] not in tags:
                continue
            t = 1000 * Fraction(values[start_col])
            times = []
            if int(values[n_col]) >= 5:
                times.append(t)
                for col in ici:
                    times.append(times[-1] + 1000 * Fraction(values[col]))
                if times != sorted(set(times)):
                    times = []
            record = (rec, t, row_number, int(values[role_col]), times)
            marks.append(record)
            by_line[row_number] = record
    marks.sort()
    chosen = []
    gates = {}
    n_recs = 0
    for rec, items in groupby(marks, key=lambda r: r[0]):
        block = list(items)
        n_recs += 1
        crowd = {t for t, same in groupby(block, key=lambda r: r[1]) if len(list(same)) > 2}
        for k in range(len(block) - 1, 0, -1):
            _, v, b, role_b, right = block[k]
            _, u, a, role_a, left = block[k - 1]
            lag = v - u
            if min(role_a, role_b) <= 0 or role_a == role_b:
                gate = "role"
            elif lag > 250:
                gate = "lag"
            elif {u, v} & crowd:
                gate = "three_way_tie"
            elif not (left and right):
                gate = "prefix"
            else:
                gate = "eligible"
                chosen.append([tags[rec[2:6]], rec, a, b, float(lag), comparisons(left, right)])
            gates[gate] = 1 + gates.get(gate, 0)
    chosen.sort(key=lambda p: (p[1], by_line[p[2]][1], p[2]))
    w03 = []
    for rec, first, second, lag, joint in original:
        ra, ta, _, _, a = by_line[first]
        rb, tb, _, _, b = by_line[second]
        assert rec == ra == rb and abs(tb - ta - Fraction(lag)) <= Fraction("0.001")
        w03.append([rec, first, second, float(lag), joint, comparisons(a, b) if a and b else None])
    return {"gates": gates, "recs": n_recs, "rows": len(marks), "pairs": chosen, "w03": w03}


def verify(panel, tags):
    """Compute the recorded two-mark contrast from a second set of tallies."""
    for index, width in enumerate(WIDTHS):
        flags = {date: [0] * 11 for date in tags.values()}
        total = dict.fromkeys(tags.values(), 0)
        for date, _, _, _, _, matrix in panel["pairs"]:
            total[date] += 1
            for j, count in enumerate(matrix[index]):
                flags[date][j] += int(count >= 2)
        gaps = []
        for date, counts in flags.items():
            date_summary = panel["summary"][str(width)]["dates"][date]
            assert date_summary["n"] == total[date]
            assert (date_summary["actual"][2], date_summary["shifted"]) == (counts[0], counts[1:])
            if total[date]:
                gaps.append(Fraction(10 * counts[0] - sum(counts[1:]), 10 * total[date]))
        if gaps:
            exact = sum(gaps) / len(gaps)
            assert abs(float(exact) - panel["summary"][str(width)]["difference"]) < 1e-12


if __name__ == "__main__":
    run(rebuild, verify)
