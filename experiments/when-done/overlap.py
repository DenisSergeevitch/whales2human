"""Post-hoc check: can a single B be responsible for overlapping rows?"""

import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import role_grid as grid
import audit
from endpoint import Estimate, inputs


def analysis(f, x, accepted, model, params):
    values = grid.full_grid(f, x, model, params)
    ids = [r.name for i in sorted(x) for r in x[i]]
    active = set(ids)
    conflicts = set()
    # Verify for the full 20 ms box, not just the nominal intervals.
    for k in sorted(f):
        for r, z in combinations(x[k] + [w for w in f[k] if w.role == "B"], 2):
            names = tuple(sorted({r.name, z.name} & active))
            if not names:
                continue
            width = len(names) * audit.U // 50
            delta = max(r.start - z.end, z.start - r.end)
            assert abs(delta) > width
            if delta < 0:
                conflicts.add(names)

    def clean(key):
        b = {name for name, c in zip(ids, key) if c[0] == "B"}
        return not any(set(q) <= b for q in conflicts)

    failures = [k for k, v in values.items() if min(v) <= 0]
    no_cross = {k: v for k, v in values.items() if clean(k)}
    required = {r: dict(Counter(k[j][0] for k in failures)) for j, r in enumerate(ids)}
    return dict(
        failures=len(failures),
        required=required,
        conflicts=sorted(conflicts),
        clean=grid.summarize(no_cross),
        no_b_in_clip8=grid.summarize(
            {k: v for k, v in values.items() if k[ids.index("c8.1")][0] != "B"}
        ),
        failure_sizes=dict(Counter(sum(m != "." for m in k) for k in failures)),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("data", "private", "gaps", "transfer"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    model = Estimate(g for d, g, z in inputs(args.gaps)["S19A"])
    out = analysis(
        *audit.read_data(args.data, args.private),
        model,
        json.loads(args.transfer.read_text())["all"]["weights"],
    )
    print(json.dumps(out, indent=2, allow_nan=False))
