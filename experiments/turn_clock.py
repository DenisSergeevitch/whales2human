"""#453 · Sensitivity to the April clock. See turn-clock-plan.md."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve().parent
PATH = run_path(str(HERE / "turn_path.py"))
CREDIT = run_path(str(HERE / "turn_credit.py"))
TAG = "sw091a"


def shifted(data, trace, offset_ms, expected):
    same = [a for a in data if a.tag == TAG]
    day = [a for a in data if a.tag[:5] == TAG[:5]]
    # Same-tag time differences are invariant. The other-tag screen
    # compares gap vectors regardless of time. Shift all activity too.
    delta = offset_ms * 1_000_000
    onsets = [np.array(sorted(a.t + delta for a in same if a.voice == v), dtype=np.int64)
              for v in ("1.0", "0.0")]
    out = {}
    for a in same:
        if a.voice != "0.0" or PATH["exclude"](a, day, same):
            continue
        k = (a.t + delta) // PATH["TICK"]
        windows = [PATH["forecast"](trace, u, onsets) for u in (k, k-60)]
        if None in windows:
            continue
        values = [[float(f"{x:.6f}") for x in w[:, 0]] for _, w in windows]
        (y, pred, last), (past, past_pred, _) = values
        if offset_ms == 0 and [y, pred, past, past_pred] != expected[a.line]:
            raise ValueError(f"Original forecast changed on line {a.line}")
        g = CREDIT["gain"](y, pred)
        c = g - CREDIT["gain"](past, past_pred)
        losses = [(np.log1p(y)-np.log1p(x))**2 for x in (pred, .9*pred, last)]
        out[a.line] = (g, c, *losses)
    if out.keys() != expected.keys() or len(out) != 27:
        raise ValueError("Changed support")
    return out


def report(rows, update, drop, ms):
    days = defaultdict(list)
    changed = []
    for line, tag, group, g, c in rows:
        if drop and group == "near":
            continue
        if tag == TAG:
            new = update[line]
            changed.append((abs(new[0]-g), line, g, new[0]))
            g, c = new[:2]
        days[tag].append((g, c))
    scores = {t: np.mean(xs, axis=0) for t, xs in days.items()}
    overall, contrast = np.mean(list(scores.values()), axis=0)
    later = mean(v[0] for t, v in scores.items() if t in CREDIT["LATER"])
    omit = mean(v[0] for t, v in scores.items() if t != TAG)
    losses = np.mean([update[line][2:] for _, line, _, _ in changed], axis=0)
    print(ms, "filtered" if drop else "full", sum(map(len, days.values())),
          len(days), len(changed), *(f"{v:+.9f}" for v in
          (overall, contrast, later, omit, scores[TAG][0], *losses)))
    if ms == 11270 and drop:
        print("maximum absolute gain change, line, original, shifted", *max(changed))
    return overall


def main(root, cases):
    file = root / "S19A/retag.csv"
    rows = list(CREDIT["credits"](file, cases))
    data = list(PATH["calls"](file))
    trace = PATH["sensors"](root, TAG)
    trace[:, 2] *= -1
    with cases.open() as f:
        expected = {int(r[0]): [float(r[k]) for k in (5, 6, 9, 10)]
                    for r in csv.reader(f, delimiter="\t") if r[1] == TAG}
    print("ms panel n dates n091 G C laterG omitG G091 matched091 cut091 last091")
    endpoints = []
    for ms in [1000*i for i in range(12)] + [11270]:
        update = shifted(data, trace, ms, expected)
        report(rows, update, False, ms)
        g = report(rows, update, True, ms)
        if ms in (0, 11270):
            endpoints.append(g)
    print("Filtered G positive at both endpoints:", min(endpoints) > 0)
    print("Post hoc resolution check")
    grid = [report(rows, shifted(data, trace, ms, expected), True, ms)
            for ms in range(11170, 11371, 10)]
    print("min max nonpositive n", min(grid), max(grid), sum(g <= 0 for g in grid), len(grid))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    main(args.root, args.cases)
