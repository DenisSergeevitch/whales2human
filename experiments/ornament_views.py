"""Post hoc replay of every one-recorder selection on contributing S01 tags."""
from itertools import product
from pathlib import Path
from types import SimpleNamespace
import json
import runpy
import sys

m = SimpleNamespace(**runpy.run_path(str(Path(__file__).with_name("ornament_choices.py"))))


def views(blocks, distinct, lock):
    tags = sorted({v[0][0] for v in blocks})
    days = sorted({tag[:3] for tag in tags})
    choices = [[t for t in tags if t[:3] == d] for d in days]
    parts = {tag: m.prepare([v for v in blocks if v[0][0] == tag], distinct, lock) for tag in tags}
    for selection in product(*choices):
        base, mean, groups = m.ZERO, m.ZERO, []
        for tag in selection:
            v, g, expected, _ = parts[tag]
            base = m.plus(base, v)
            mean = m.plus(mean, expected[tag[:3]])
            groups.extend(g)
        lo = m.optimize(base, groups, 1)
        hi = -m.optimize(base, groups, -1)
        observed = m.objective(base)
        assert lo <= observed <= hi
        yield dict(tags=selection, distinct=distinct, lock=lock, minimum=float(lo),
                   maximum=float(hi), original=float(observed), mean_table=float(m.objective(mean)))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    data = m.study.read(*map(Path, sys.argv[1:3]))
    for distinct, lock in product((False, True), repeat=2):
        for row in views(data, distinct, lock):
            print(json.dumps(row), flush=True)
