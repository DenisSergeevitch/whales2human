"""Numerical and boundary controls for the changing risk sets."""

from __future__ import annotations
import argparse
import itertools as it
import json
import random
import sys
from fractions import Fraction
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import envelope as en
from check import Reference


def control_ratio(rng):
    # Both attainable signs, optional risk terms and ties.
    for _ in range(500):
        common = [rng.randint(1, 10), rng.randint(1, 10)]
        groups = [
            [(rng.randint(1, 10), rng.randint(1, 10)) for _ in range(rng.randint(1, 4))]
            for _ in range(rng.randint(0, 5))
        ]
        for g in groups:
            if rng.random() < 0.5:
                g.append((0, 0))
        got = Fraction(*en.ratio_bound(*common, groups))
        expected = max(
            Fraction(common[0] + sum(x for x, _ in v), common[1] + sum(y for _, y in v))
            for v in it.product(*groups)
        )
        assert got == expected
    # A single added competitor can flip the conditional score.
    a = Fraction(*en.ratio_bound(2, 2, [[(1, 5)]]))
    b = Fraction(*en.ratio_bound(2, 2, [[(1, 5)], [(8, 1)]]))
    assert a < 1 < b


def controls():
    u = audit.U
    sample = (0, u // 4, u, 2 * u + 1)
    rows = [audit.Row("c1", "A", sample), audit.Row("b", "B", (-u - 1, -u))]
    tested = 0
    for x in sample:
        for target in [0, u // 4, u, 2 * u, 4 * u, 8 * u, 60 * u]:
            for offset in [-2, -1, 0, 1, 2]:
                t = x + target + offset
                for origin in [-u, x - 1, x, x + 1]:
                    if t <= origin:
                        continue
                    for i, m in enumerate(["published", "strict", "both"]):
                        direct = audit.features(rows, origin, t - origin)[i]
                        k = next((i for i, v in enumerate(direct[:4]) if v), 4)
                        v = (
                            k,
                            direct[4],
                            int(direct[5] > 0),
                            int(direct[6] > 0),
                            *direct[7:],
                        )
                        s = en.vector_set(
                            rows, (origin, None), (t - origin, None, None), (), m
                        )
                        assert s == {v}, (s, v)
                        wider = en.vector_set(
                            rows,
                            (origin, None),
                            (t - origin, None, None),
                            (("c1", 3),),
                            m,
                        )
                        assert v in wider
                        tested += 1
    for step in [-1, 0, 1]:
        # Exactly 30 seconds joins the cluster, one tick later breaks it.
        sample = [
            audit.Row("w", "B", (0, u)),
            audit.Row("v", "B", (31 * u + step, 32 * u + step)),
        ]
        assert len(audit.waits(sample)) == int(step <= 0)
    return tested


def validate(args):
    rng = random.Random(33881647)
    control_ratio(rng)
    checks = controls()
    f, x, _ = audit.read_data(args.data, args.private)
    weights = json.loads(args.weights.read_text())
    grid = audit.evaluate(f, x, weights)
    cert = json.loads(args.envelope.read_text())
    assert cert["jitter_ticks"] == en.MAX_JITTER and cert["scale"] == en.Q
    assert tuple(map(tuple, cert["specifications"])) == en.SPECS
    boxes = {v["code"]: v for v in cert["boxes"]}
    exact = en.run(f, x, weights, 0)
    tiny = {v["code"]: v for v in exact["boxes"]}
    worst = 0
    checked = 0

    def encloses(roles, n, vector, tab):
        nonlocal worst, checked
        box = tab[roles]
        assert box["n"] == n
        for i, (m, arm) in enumerate(en.SPECS):
            gain = vector[audit.MODELS.index(m), audit.LABELS.index(arm)]
            lo, hi = [z / (en.Q * n) for z in box["bounds"][i]]
            assert lo - 1e-12 <= gain <= hi + 1e-12
            if tab is tiny:
                assert hi - lo < 1e-12
                worst = max(worst, abs(float(gain) - (lo + hi) / 2))
            checked += 1

    for key, (n, g) in grid.items():
        roles = "".join(code[0] for code in key)
        encloses(roles, n, g, boxes)
        if all(len(c) == 1 for c in key):
            encloses(roles, n, g, tiny)
    ref = Reference(args.bench.resolve(), args.data, args.private, weights)
    # One non-grid timestamp per candidate in every role configuration.
    for roles in sorted(boxes):
        delta = [rng.randint(-en.MAX_JITTER + 1, en.MAX_JITTER - 1) for _ in roles]
        n, g = ref.score(roles, delta)
        encloses(roles, n, g, boxes)
    # A diagnostic that can reverse on the real data despite the main fail.
    vs = [v[1][0, 2] - v[1][0, 3] for v in grid.values()]
    assert min(vs) < 0 < max(vs)
    return dict(
        boundary_checks=checks,
        ratio_checks=500,
        grid=len(grid),
        zero_boxes=len(tiny),
        random_interior=len(boxes),
        comparisons=checked,
        max_midpoint_error=worst,
        synthetic_flip=True,
        over_shift_flip=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("bench", "data", "private", "weights", "envelope"):
        p.add_argument(k, type=Path)
    print(json.dumps(validate(p.parse_args()), indent=2))
