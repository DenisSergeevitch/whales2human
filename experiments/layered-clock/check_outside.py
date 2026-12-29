"""Independent sensor and angle decisions on the outside comparisons."""

from pathlib import Path
import json
import sys
import numpy as np
import math

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit import reparse
from check_audio import block, independent
from check_angle import estimate, usable, contradiction
from check_rival import vectors, layer_certificate, interval
from outside import evaluate, facts
from slices import centres
from study import load


def check(parent, nav, sound, expected):
    rows = load(parent, nav)
    samples = list(reparse(HERE.parents[1], nav))
    inputs = {k for r in rows if r.strict for k in centres(r)}
    direct = facts(inputs, sound)
    output, scores = evaluate(rows, direct)
    assert output == {k: v for k, v in expected.items() if k != "input"}
    cases = 0
    marks = 0
    pivots = 0
    for i, row in enumerate(rows):
        if not row.strict or row.parent:
            continue
        cases += 1
        group, _, _, _, ts = samples[i]
        file = group[0][3]
        found = {key: True for key in ("sides", "all", "strict", "early", "late")}
        found.update(measured=False, bad=False, robust=False)
        for j, letter in enumerate("ABCD"):
            both = []
            for t in ts:
                marks += 1
                center = int(group[0][4]) * 100000 + round(t[j] / 10) + 25
                trace = block(sound, file, letter, center)
                levels = independent(trace)[0]
                for delta, code in [(-13700, "early"), (13700, "late")]:
                    levels[delta] = independent(block(sound, file, letter, center + delta))[0][
                        "sides"
                    ]
                    found[code] &= levels[delta]
                assert levels == direct[(file, letter, center)][0]
                for k in ("sides", "all", "strict"):
                    found[k] &= levels[k]
                obs = estimate(trace)
                if usable(obs, True):
                    both.append((obs[-1], trace))
            if len(both) == 2:
                found["measured"] = True
                pivots += 1
                xy = np.linalg.norm(both[0][0] - both[1][0]) * 1000000
                ch = (max(0, math.floor(xy) - 464000), math.ceil(xy) + 464000)
                found["bad"] |= bool(contradiction(row, j, ch))
                xx, yy = [vectors(a, True, True) for _, a in both]
                found["robust"] |= bool(layer_certificate(row, j, interval(xx, yy, True, True)))
        assert scores[i] == found
    assert (cases, marks) == (111, 888)
    print("Outside cases", cases, "mark instances", marks, "usable pivots", pivots)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit("check_outside.py PARENT NAVIGATION AUDIO PREVIOUS_REPORT")
    p, n, w, f = map(Path, sys.argv[1:])
    check(p, n, w, json.loads(f.read_bytes()))
