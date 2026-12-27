"""After the score: how many earthquake days would a fall of a third need? Made-up times only, the planned verdict.
Changes are drawn with replacement, three in four from Hawaii as in our set, against as many made-up days as we have.

    python3 -I need.py WORK"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S  # noqa: E402

w = Path(sys.argv[1])
base = S.pool(S.rows_of([b for b in S.usable(w) if b["kind"] == "made-up"], S.table(w / "after.csv")))
x = {g: np.array([r[2] for r in base if r[0] == g]) for g in ("hawaii", "marianas")}
rng = np.random.default_rng(9)
for n in (18, 40, 60, 80):
    for left in (1, S.SHIP):
        v = []
        for k in range(300):
            rows = []
            for g, share in (("hawaii", .75), ("marianas", .25)):
                m = round(n * share)
                rows += [(g, True, str(i), a + np.log(left)) for i, a in enumerate(rng.choice(x[g], m))] + [(g, False, str(i), a) for i, a in enumerate(rng.choice(x[g], len(x[g])))]
            v.append(S.verdict(S.result(rows, k, 300)))
        print(n, "days, clicks left", left, {a: round(v.count(a) / 300, 2) for a in ("fall", "halving excluded", "undecided")}, flush=True)
