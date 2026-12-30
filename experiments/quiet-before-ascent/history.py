"""Distinct signal support by tag. What does B itself look like before the signal?"""

import json
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tags import days, US


def record(root):
    by = {a.name: a for _, _, _, g in days(root) for a in g}
    with np.load(root / "grid/grid.npz", allow_pickle=False) as archive:
        grid = dict(archive)
    a, b, t, u = (grid[k] for k in ("a", "b", "t", "u"))

    def describe(v, k):
        if k < 121 or k >= len(v.z) or not v.follow(k - 121, 121):
            return None
        return (
            bool(v.up[k]),
            bool(v.z[k - 60] - v.z[k] >= 30),
            bool(all(v.z[q] - v.z[q + 10] >= 5 for q in range(k - 60, k - 9))),
        )

    output = defaultdict(lambda: defaultdict(list))
    for i in np.flatnonzero(grid["age"] >= 30 * US):
        x = by[a[i]]
        y = by[b[i]]
        when = u[i] * US - grid["age"][i]
        target = int((when + x.offset - y.offset) // US)
        for label, p, k in [
            ("A_at_cutoff", x, u[i]),
            ("A_at_mark", x, when // US),
            ("B_at_issue", y, t[i]),
            ("B_at_mark", y, target),
        ]:
            flags = describe(p, k)
            for j, n in enumerate(("rise", "thirty", "full")):
                flag = "missing" if flags is None else str(int(flags[j]))
                for name in [p.name, "total"]:
                    output[label + "_" + n + "_" + flag][name].append((i, when))

    def summarize(vals):
        pos = [i for i, w in vals if grid["valid"][i] and grid["base"][i] >= 0]
        ok = [(i, w) for i, w in vals if grid["valid"][i]]
        return dict(
            graded=len(ok),
            missing=len(vals) - len(ok),
            hit=len(pos),
            first=len({(b[i], int(grid["base"][i])) for i in pos}),
            pauses=len({(a[i], b[i], w) for i, w in ok}),
        )

    answer = {k: {name: summarize(pl) for name, pl in v.items()} for k, v in output.items()}
    assert answer["B_at_issue_rise_0"]["total"]["graded"] == 371
    assert answer["A_at_mark_rise_0"]["total"]["missing"] == 0
    for label in ("B_at_mark_rise", "A_at_mark_rise", "A_at_cutoff_full"):
        print(label, {k: r["total"] for k, r in answer.items() if k.startswith(label)})
    (root / "history.json").write_text(json.dumps(answer, indent=1) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    record(Path(sys.argv[1]))
