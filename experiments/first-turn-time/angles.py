"""Replay the posture sensitivity under turned.py without first.py's raw-count assertions."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first import ACT, interval, verified_source
from all_calls import flags


def main(codas, folder):
    files, parent = verified_source(codas, folder)
    import after_review as ar

    L = parent.L
    tags = L.load(codas, [folder])
    assert {t["tag"] for t in tags} == set(files)
    for act, width in [(ACT, 11), ("swims harder", 15)]:
        masks = {t["tag"]: flags(t, width) for t in tags}
        for row in ("full", "only after"):
            cells = ar.cells(tags, act, lambda t: masks[t["tag"]][0][row],
                             lambda t: masks[t["tag"]][1])
            print(act, row, L.show(L.ratio(cells)))

    print(parent.around(tags, ACT, 30))
    days = defaultdict(lambda: np.zeros(2, int))
    used = 0
    for t in tags:
        risk, event, _ = t["acts"][ACT]
        marks = risk & event
        last = -np.inf
        for start, end, own in sorted((a, a+d, o) for a, d, o, *_ in t["codas"]):
            isolated = start >= last + 120
            last = max(last, end)
            left, right = int(np.floor(start)), int(np.floor(end)) + 1
            if own or not isolated or left-30 < t["start"]+10 or right+30 >= t["n"]:
                continue
            # Each 10 s turn must finish inside the same 30 s window.
            days[t["date"]] += (marks[right:right+20].sum(), marks[left-30:left-10].sum())
            used += 1
    assert (used, len(days)) == (57, 11)
    counts = np.array(list(days.values()))
    print("contained after/before", *counts.sum(0),
          "ratio %.5f [%.5f, %.5f]" % interval(counts)[:3])


if __name__ == "__main__":
    main(*sys.argv[1:])
