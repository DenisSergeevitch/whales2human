"""Adversarial clock and acoustic assumptions. All ranges use the same 50 starts."""

import sys
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kinematic import Fit, line_witness, weights_for
from movement import assemble
from bands import Limits, extrema
from observations import require

SCENARIOS = {
    "slow": (1450, 30, 50, 3),
    "fast": (1550, 30, 50, 3),
    "slack60": (1500, 60, 50, 3),
    "rate100": (1500, 30, 100, 3),
    "motion5": (1500, 30, 50, 5),
    "joint": (1550, 60, 100, 5),
    "variable": ((1450, 1550), 30, 50, 3),
}


def compare(data):
    obs = data[0]
    metric = {k: v for k, v in weights_for(data).items() if k.startswith("all_") or k == "retained"}
    out = {}
    for key, (c, h, ppm, speed) in SCENARIOS.items():
        for linear in (False, True):
            name = key + ("_affine" if linear else "_free")
            fit = Fit(obs, speed, linear, c, h, Fraction(ppm, 10**6))
            if not fit.possible():
                out[name] = None
                print(name, "infeasible", file=sys.stderr, flush=True)
                continue
            record = {}
            for key2, obj in metric.items():
                span = fit.span(obj)
                record[key2] = [v for v, _, _ in span]
                record[key2 + "_tracks"] = [
                    line_witness(obs, s, e, speed, c, h) is not None for v, s, e in span
                ]
            if not linear and type(c) is int:
                independent = extrema(obs, metric, Limits(c, h, speed, ppm), include_roles=False)
                require(
                    independent and all(record[k] == v for k, v in independent.items()),
                    "velocity set and exact solver disagree",
                )
            out[name] = record
            print(
                name,
                {k: v for k, v in record.items() if not k.endswith("_tracks")},
                file=sys.stderr,
                flush=True,
            )
    return out


if __name__ == "__main__":
    print(json.dumps(compare(assemble(Path(sys.argv[1]))), indent=2, sort_keys=True))
