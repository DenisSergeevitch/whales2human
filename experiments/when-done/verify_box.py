"""Check the soft-clock enclosure against exact shifts and raw feature calls."""

import argparse
from itertools import product
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import check
import probability_box as box
import role_grid
from endpoint import Estimate, inputs, U
import witness

ORDER = ("c2.1", "c2.1", "c2.2", "c2.3", "c8.1")


def test(bench, data, private, gapfile, parameters, computed):
    rng = random.Random(231647)
    model = Estimate(g for d, g, z in inputs(gapfile)["S19A"])
    params = parameters["all"]["weights"]
    f, x, accepted = audit.read_data(data, private)
    center = box.run(f, x, accepted, model, params, 0)
    grid = role_grid.full_grid(f, x, model, params)
    cases = 0
    diffs = []
    ref = check.Reference(bench, data, private, {})
    names = [r.name for i in sorted(x) for r in x[i]]
    assert names[:4] == sorted(accepted)
    assert len(computed["boxes"]) == 16
    for key, v in grid.items():
        roles = "".join(c[0] for c in key)
        if roles not in computed["boxes"]:
            continue
        cases += 1
        for i, item in enumerate(box.KEYS):
            assert computed["boxes"][roles][item] <= v[i] + 1e-12
            if all(len(c) == 1 for c in key):
                b = center["boxes"][roles][item]
                assert -1e-12 <= v[i] - b < 1e-8
                diffs.append(v[i] - b)
    assert cases == 6**4 and len(diffs) == 64
    checks = 0
    for code, b in computed["boxes"].items():
        leaves = computed["refinement"].get(code, [{"steps": []}])
        # Disjoint interiors and total volume guarantee full coverage.
        paths = [tuple(r["steps"]) for r in leaves]
        assert all(i in (-3, -1, 1, 3) for path in paths for i in path)
        assert len(set(paths)) == len(paths)
        assert not any(x != y and x == y[: len(x)] for x, y in product(paths, repeat=2))
        assert sum(4 ** (len(ORDER) - len(x)) for x in paths) == 4 ** len(ORDER)
        for row in leaves:
            point = [0] * 5
            widths = [U // 50] * 4 + [0]
            for k, step in enumerate(row["steps"]):
                i = names.index(ORDER[k])
                widths[i] //= 4
                point[i] += widths[i] * step
            for delta in (
                point,
                [v + rng.randint(-h, h) for v, h in zip(point, widths)],
            ):
                direct = witness.direct(ref, params, code, delta, {None: model})
                assert direct["n"] == b["returns"]
                for key, value in direct["comparisons"].items():
                    assert value + 1e-12 >= max(b[key], row.get(key, b[key]))
                    checks += 1
    return dict(
        grid_cases=cases,
        central_differences=len(diffs),
        largest_pad=float(max(diffs)),
        direct_checks=checks,
        all_intervals_covered=True,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for name in ("bench", "data", "private", "gaps", "transfer", "box"):
        cli.add_argument(name, type=Path)
    a = cli.parse_args()
    print(
        json.dumps(
            test(
                a.bench.resolve(),
                a.data,
                a.private,
                a.gaps,
                json.loads(a.transfer.read_text()),
                json.loads(a.box.read_text()),
            ),
            indent=2,
        )
    )
