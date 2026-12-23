"""Print sufficient statistics for the Atlantic transfer fits. See portable.md."""

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from composition import online, reduce, sc


def moments(rows):
    y, groups, x, a, c = sc.arrays(rows)
    values = np.column_stack([x, y, a - c])
    out = []
    for key in sorted(set(groups)):
        part = values[groups == key]
        avg = part.mean(0)
        dx = part - avg
        cov = dx.T @ dx / len(part)
        out.append(
            dict(n=len(part), mean=avg.tolist(), upper=cov[np.triu_indices(15)].tolist())
        )
    return out


if __name__ == "__main__":
    path = Path(sys.argv[1])
    out = {}
    for label, build in [
        ("catalogue", lambda p: sc.win["build"](p, True)),
        ("past", online.build),
    ]:
        groups = moments(reduce(build(path)))
        out[label] = groups
    print("{")
    for i, (name, groups) in enumerate(out.items()):
        print(("," if i else "") + json.dumps(name) + ":[")
        print(",\n".join(json.dumps(g, allow_nan=False, separators=(",", ":")) for g in groups))
        print("]")
    print("}")
