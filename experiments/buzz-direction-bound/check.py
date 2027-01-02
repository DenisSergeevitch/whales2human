"""Recount slopes from endpoint depths on the shared nominal panel."""
import runpy
import sys
from pathlib import Path
from statistics import mean

module = runpy.run_path(str(Path(__file__).with_name("score.py")))
data = module["load"](Path(sys.argv[1]))
for tags, expected in [(("sw19_241a", "sw19_241b"), (-5.517498, -0.066667)),
                       (("sw19_244a", "sw19_245a"), (-2.212234, -0.081940))]:
    passes = {}
    for session, receiver, end, marked, _ in module["panel"](data, tags)[1]:
        a = data[next(tag for tag in tags if tag != receiver)]
        b = data[receiver]
        issue = end - 600
        cut = max(t for t in a if t <= issue)
        assert a[cut-1200][1] == marked
        own = 2*b[issue][0] - b[issue-600][0]
        other = b[issue][0] + (a[cut][0] - a[cut-600][0])
        distance = abs(other-own)
        vote = 0
        if marked and distance:
            vote = -1 if (b[end][0]-own)*(other-own) > 0 else 1
        passes.setdefault(session, []).append((vote*distance, vote))
    slopes = tuple(round(mean(mean(x[j] for x in group) for group in passes.values()), 6)
                   for j in (0, 1))
    assert slopes == expected
    print(tags[0], *slopes)
