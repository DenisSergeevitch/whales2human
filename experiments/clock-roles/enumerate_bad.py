"""Check the group-loss recursion by selecting one concrete omission set at a time."""

from collections import Counter
from itertools import combinations
from fractions import Fraction
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from movement import assemble, objectives
from observations import raw_marks, templates, minute_data, require
from dense import records, parts, grouped
from bands import Limits, expand, lift, backtrack
from kinematic import line_witness
from certificate import verify_clock


def enumerate_sets(ev, parents, weights):
    # Reuse a transition only for exactly the same starting region at the
    # same stretch of this fixed input. The bad set is selected outside.
    frozen = parts(ev, parents, Limits())
    cache = {}

    def update(current, k, chunk, action):
        key = current, k, action
        if key in cache:
            return cache[key]
        if action == 2:
            dx = sum(x[2] for x in chunk)
            dy = sum(x[3] for x in chunk)
            if current is not None:
                current = expand(current, dx, dy)
        else:
            for i, shapes, dx, dy in chunk:
                current = lift(current, shapes[action], dx, dy)
                if current is None:
                    break
        cache[key] = current
        return current

    result = []
    for j in (0, 1, 2):
        totals = []
        for omit in combinations(range(1, 51), j):
            domains = {None: 0}
            for k, chunk in frozen:
                proposals = {}
                for cell, score in domains.items():
                    if k in omit:
                        target = update(cell, k, chunk, 2)
                        proposals[target] = min(proposals.get(target, 10**6), score)
                    else:
                        for sign, w in enumerate(weights.get(k, (0, 0))):
                            bound = update(cell, k, chunk, sign)
                            if bound is not None:
                                proposals[bound] = min(proposals.get(bound, 10**6), score + w)
                domains = proposals
            totals.append((min(domains.values()), omit))
        result.append(
            {
                "n": len(totals),
                "minimum": min(totals)[0],
                "tie_or_worse": sum(v <= 0 for v, _ in totals),
                "reversals": sum(v < 0 for v, _ in totals),
                "minimum_omissions": [list(s) for v, s in totals if v == min(totals)[0]],
                "histogram": dict(sorted(Counter(v for v, s in totals).items())),
            }
        )
    return result


def realize(ev, group, weights, skipped):
    rest = [e for e in ev if group[e.key] not in skipped]
    obj = {k: v for k, v in weights.items() if k not in skipped}
    for v in [3, Fraction(29, 10), Fraction(11, 4), Fraction(5, 2), 2]:
        for allowance in (30, 25, 20, 10):
            q = Limits(v=v, h=allowance)
            spans = grouped(rest, group, q, obj)
            if not spans or spans[0][0] > 0:
                continue
            bound, mask = spans[0]
            role = {e.key: 1 - 2 * ((mask >> group[e.key]) & 1) for e in rest}
            actual, sign, shifts = backtrack(rest, obj, -1, q, fixed=role)
            require(actual == bound, "witness sum")
            verify_clock(rest, shifts)
            if line_witness(rest, sign, shifts, 3) is not None:
                return {
                    "discarded": list(skipped),
                    "score": actual,
                    "opportunities": len(obj),
                    "pairs": len(rest),
                    "search_v": float(v),
                    "search_h": allowance,
                    "verified_v": 3,
                    "verified_h": 30,
                }
    return None


def run(root):
    raw = raw_marks(root)
    tp = templates(raw)
    events, pairs, panels = assemble(root, (raw, tp, minute_data(root)))[:3]
    weights = objectives(pairs, panels["all"])["R-S"]
    out = {}
    for key in ("first", "twelve", "whole"):
        ev, group = (
            (events, {e.key: e.key for e in events}) if key == "first" else records(raw, tp[3], key)
        )
        z = enumerate_sets(ev, group, weights)
        expected = json.loads((HERE / "expected/deletions.json").read_text())[key]["joint"]
        require(
            [x["minimum"] for x in z] == [x["lower"] for x in expected[:3]], "direct enumeration"
        )
        out[key] = z
        if key == "whole":
            example = None
            for loss in z[-1]["minimum_omissions"] + [[29, 30], [30, 32], [31, 32]]:
                example = realize(ev, group, weights, loss)
                if example is not None:
                    break
            out["two_dropped"] = example
    return out


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, sort_keys=True))
