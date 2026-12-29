"""Recount from CSV and MAT with decimal clocks, scalar projections and subset tests."""

import csv
import math
import sys
from collections import Counter
from decimal import Decimal
from itertools import combinations, pairwise, product
from pathlib import Path
from statistics import fmean

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay
import s06


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def numeric(x):
    try:
        if math.isfinite(float(x)):
            return Decimal(x)
    except ValueError:
        pass
    return Decimal(-1)


def independent(files, tag, shift):
    table = dict(enumerate(rows(files["csv"]), 2))
    wearer = {i for i, d in table.items() if numeric(d["Focal"]) == 1}
    bad = set()
    for pair in rows(replay.EXP.parent / "tools/coda-pairs.csv"):
        ids = {int(pair["line"]), int(pair["other_line"])}
        if pair["table"] == "S19A" and ids <= wearer:
            bad.update(ids)
    spans, labels = {}, {}
    for i, d in table.items():
        s = numeric(d["TsTo"])
        if d["Tag"][2:] != tag[-4:] or s < 0:
            continue
        n = numeric(d["nClicks"])
        gaps = (
            [numeric(d[f"ICI{k}"]) for k in range(1, int(n))]
            if n in range(2, 42)
            else []
        )
        if not gaps or min(gaps) <= 0:
            spans[i] = s, s + max(0, numeric(d["Duration"]))
            continue
        spans[i] = s, s + sum(gaps)
        w, b = numeric(d["Whale"]), numeric(d["Bout"])
        kind = d["guy_coda_type"].strip()
        if (
            n == 5
            and numeric(d["Focal"]) == 0
            and w >= 2
            and b >= 0
            and w == int(w)
            and b == int(b)
            and kind.lower() not in ("", "unknown", "nan", "na", "unclassified")
        ):
            labels[i] = (kind == "1+1+3", b, w)
    bounds = next(
        d
        for d in rows(replay.EXP / "behaviour-labels/deployments.csv")
        if d["tag"] == tag
    )
    on, off = (int(bounds[k]) * 10 for k in ("on_whale_s", "off_whale_s"))
    raw = loadmat(files[tag], squeeze_me=True)
    data = s06.fix(
        loadmat(files[tag]),
        tag,
        repair=("end", "faults", "posture", "compass"),
        blame="acc",
    )
    pitch, roll, p = (data[k].ravel() for k in ("pitch", "roll", "p"))
    jumps = [int(j * 10) for j in s06.jumps(tag)]
    records = {}
    for i, (target, b, w) in labels.items():
        s, e = spans[i]
        if any(
            j != i and max(s, t) - min(e, u) <= Decimal(".01")
            for j, (t, u) in spans.items()
        ):
            continue
        pre = math.ceil(10 * s) - 52
        post = math.ceil(10 * e) + 2
        early = pre - (post - pre)
        if (
            early < on
            or post + 50 > off
            or not all(
                np.isfinite(raw[k][early : post + 50]).all() for k in ("pitch", "roll")
            )
        ):
            continue
        start, stop = early + shift, post + shift + 50
        if start - 300 < on or stop > off or any(start - 300 < j < stop for j in jumps):
            continue
        if any(
            len(data[k]) < stop or not np.isfinite(data[k][start - 300 : stop]).all()
            for k in ("head", "pitch", "roll", "M", "p")
        ):
            continue
        own = {j for j in wearer.intersection(spans) if 0 < s - spans[j][1] <= 5}
        if own & bad:
            continue

        def projection(index, n):
            return fmean(
                math.cos(pitch[j]) * math.cos(roll[j]) for j in range(index, index + n)
            )

        u = projection(start - 300, 300)
        x, y, z = (projection(k, 50) for k in (start, pre + shift, post + shift))
        key = (
            b,
            w,
            bool(own),
            fmean(p[pre + shift : pre + shift + 50]) >= 2,
            x >= y,
            y >= u,
        )
        records[i] = (
            target,
            key,
            start,
            stop,
            z - y + (y - u) / 2 * bool(own),
            y - x + (x - u) / 2 * bool(own),
        )
    pairs = {}
    for i, j in combinations(records, 2):
        if records[i][0] == records[j][0] or records[i][1] != records[j][1]:
            continue
        t, c = (i, j) if records[i][0] else (j, i)
        pairs[t, c] = tuple(records[t][k] - records[c][k] for k in (4, 5))
    return records, pairs


def brute(records, pairs, padding):
    spans = {i: (r[2] - padding, r[3]) for i, r in records.items()}
    eligible = [
        pair
        for pair in pairs
        if min(spans[i][1] for i in pair) <= max(spans[i][0] for i in pair)
    ]
    # Enumerate sizes upwards. If size n is impossible, no larger set can exist.
    best = set()
    for n in range(1, len(eligible) + 1):
        solutions = set()
        for subset in combinations(eligible, n):
            windows = sorted(spans[i] for pair in subset for i in pair)
            if all(right[0] >= left[1] for left, right in pairwise(windows)):
                solutions.add(tuple(sorted(subset)))
        if not solutions:
            break
        best = solutions
    return best


def main(root):
    files = replay.inputs(root)
    panels = replay.reconstruct(root)
    for shift, days in panels.items():
        contrasts = []
        for tag in replay.TAGS:
            records, pairs = independent(files, tag, shift)
            group = days.get(tag, [])
            assert set(pairs) == {(t.line, c.line) for t, c in group}, (
                shift,
                tag,
                set(pairs),
            )
            for t, c in group:
                np.testing.assert_allclose(
                    pairs[t.line, c.line],
                    (t.residual - c.residual, t.earlier - c.earlier),
                    atol=1e-10,
                    rtol=0,
                )
            for mode, padding in (("measured", 0), ("full", 300)):
                sets = brute(records, pairs, padding)
                computed = replay.largest(group, mode)
                assert sets == {tuple((t.line, c.line) for t, c in g) for g in computed}
                assert len(sets) == len(computed)
                if not sets:
                    continue

                def saving(x):
                    return abs(x) - abs(x - 0.024)

                values = []
                for solution in sets:
                    g, l = [
                        fmean(saving(pairs[k][i]) for k in solution) for i in (0, 1)
                    ]
                    values.append((g, g - l))
                check = [f(col) for col in zip(*values) for f in (min, max)]
                np.testing.assert_allclose(
                    check, replay.limits(computed), atol=1e-10, rtol=0
                )
                if mode == "measured":
                    contrasts.append([delta for _, delta in values])
                print("verified", shift, tag, len(group), mode, len(sets))
        if shift == 0:
            signs = Counter(
                int(np.sign(round(fmean(combo), 10))) for combo in product(*contrasts)
            )
            assert signs == {1: 10, 0: 6, -1: 2}, signs
            print("verified signs", signs)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
