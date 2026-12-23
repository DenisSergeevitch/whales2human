"""All-seven fit: separation on training inputs only. No performance estimate."""
import argparse
from pathlib import Path

import numpy as np
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from replay import o, units, tab


def main(root, out):
    meta = units(root)
    calls = o.read(root)
    o.pressure = lambda root, tag: ()
    events = o.collect(root, calls)
    project = o.projector(calls)
    # Fit on all development data. For each training example drop its date
    # from donor lookup. At application the donor library is fixed and complete.
    x = np.array([e.base for e in events], dtype=float)
    y = np.array([e.y for e in events])
    tags = np.array([e.b.tag for e in events])
    n = len(y)
    train_proj = [project(e.a.gap[0], frozenset([e.b.tag]))[0] for e in events]
    frozen_proj = [project(e.a.gap[0], frozenset())[0] for e in events]
    train = np.arange(n)
    test = train + n
    base, _ = o.ridge(np.vstack((x,x)), np.r_[y, np.zeros(n)], train, test)
    aug, _ = o.ridge(np.column_stack((np.vstack((x,x)), train_proj+frozen_proj)),
                     np.r_[y, np.zeros(n)], train, test)
    gap = abs(aug-base)
    rows = [dict(tag=t, unit=meta[t][0], n=int(sum(tags == t)),
                 separation_ms=gap[tags == t].mean()) for t in o.TAGS]
    tab(out/"geometry.csv", rows)
    groups = sorted({r["unit"] for r in rows})
    print("All training, old inputs. Equal dates, equal groups, pooled (ms):",
          np.mean([r["separation_ms"] for r in rows]),
          np.mean([np.mean([r["separation_ms"] for r in rows if r["unit"] == u])
                   for u in groups]), gap.mean())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    arg = p.parse_args()
    main(arg.root, arg.out)
