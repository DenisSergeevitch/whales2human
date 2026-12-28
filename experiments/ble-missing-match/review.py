"""Post hoc angular scales. Reuse the original folds and calibrate separately."""

import runpy
from pathlib import Path

m = runpy.run_path(str(Path(__file__).with_name("run.py")))
g = m["score"].__wrapped__.__globals__
orig = g["distance"]
for scale in (2.5, 5, 7.5):

    def variant(f, q, r, mode):
        u, v, _ = f
        pred = u * q.a + v
        return m["math"].hypot(
            m["math"].degrees(m["cmath"].phase(r.b / pred)) / scale,
            m["math"].log(abs(r.b) / abs(pred)) / 0.12,
            (q.za - r.zb) / 100,
        )

    g["distance"] = variant
    m["score"].cache_clear()
    rows = []
    for late in (False, True):
        rows += m["evaluate"]([d for d in m["days"] if m["split"](d) == late], "full")
    failures = [
        d
        for d in sorted(m["queries"])
        if not m["ok"]([v for v in rows if v[0][0] != d])
    ]
    print(
        "degrees, n, correct, wrong, held, substitutes, failed omissions",
        scale,
        *m["counts"](rows),
        failures,
    )
