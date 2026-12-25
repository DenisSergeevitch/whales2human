"""Post hoc archive check. Preserve each reused class, stronger than preserving its sum."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import fit, read, src


def check(root):
    records, rows = read(root)
    p = fit(rows)
    index = {r.b.row: i for i, r in enumerate(rows)}
    recent = np.zeros(len(rows), bool)
    used = recent.copy()
    for r in rows:
        past = [c for c in reversed(records[r.day, r.rec])
                if c.role == 1 and 0 < r.a.t-c.t <= 16*src.SEC]
        for slot, c in enumerate(past):
            # A scored B already passed dispute and competing-mark validation.
            if c.row not in index or r.a.t-c.t < max(src.FAST, c.gap):
                continue
            i = index[c.row]
            assert c.gap > 0 and not c.disputed
            used[i] = True
            if slot < 2:
                assert r.indicators[2*slot] == bool(p.y[i]) and not r.indicators[2*slot+1]
                recent[i] = True
    assert (recent.sum(), used.sum()) == (92, 102)
    for label, b, a in (("full", p.b, p.a), ("held", p.hist, p.aug)):
        for mix in ("equal", "pooled"):
            def upper(mask):
                y = np.where(mask, p.y, a > b)
                return p.weights(mix) @ ((b-y)**2-(a-y)**2)
            print(label, mix, "free, recent B copies, all reused B classes",
                  upper(False), upper(recent), upper(used))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
