"""A one-sided check on a proposed acoustic response, given measured angle boxes.

Example: python -ISB arrival.py example.txt
See proof.md for the physical conditions and README.md for the schema.
A positive interval on a hydrophone alone never counts as a response.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import evaluate, bound

STANDARD = {"depth_min_m", "delay_ceiling_ms", "A100", "B100", "Z100"}


def value(x, name, lo, hi):
    v = x[name]
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError(f"{name} must be an integer in [{lo}, {hi}]")
    return v


def evaluate_case(x, *, stress=False, late=False):
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    if not isinstance(x, dict) or not STANDARD.issubset(x):
        raise ValueError("missing angle, depth or delay")
    height = value(x, "depth_min_m", 1, 12000)
    delta = value(x, "delay_ceiling_ms", 0, 60000)
    A, B = (value(x, k, 0, 9000) for k in ("A100", "B100"))
    Z = value(x, "Z100", 0, 18000)
    err = 800 if stress else 500
    allowance = 100 if stress else 52
    available = delta + allowance
    if set(x) == STANDARD | {"E100"}:
        if late:
            raise ValueError("late mode uses earlier anchors only")
        value(x, "E100", 0, 9000)
        response = evaluate(x, height, error=err, budget_ms=allowance)
        floors = [response["floor_ms"]]
        valid = 1
        mode = "same-pulse"
    elif set(x) == STANDARD | {"anchors", "min_valid", "speed_m_s"}:
        velocity = value(x, "speed_m_s", 0, 1449)
        rows = x["anchors"]
        if not isinstance(rows, list) or not 1 <= len(rows) <= 500:
            raise ValueError("supply 1 to 500 earlier pairs")
        valid = value(x, "min_valid", 0, len(rows))
        floors = []
        for obs in rows:
            if not isinstance(obs, dict) or set(obs) != {"direct100", "image100", "gap_ms"}:
                raise ValueError("invalid earlier pair")
            direct = value(obs, "direct100", 0, 9000)
            image = value(obs, "image100", 0, 9000)
            gap = value(obs, "gap_ms", 1000, 120000)
            # Both gaps are observed on X. Even after the timing errors and
            # 20 m allowance, an earlier direct must precede the cue.
            if gap - allowance - 2 <= available + 14:
                raise ValueError("earlier direct is not separated from the cue")
            v, _, _ = bound(
                A, B, Z, direct, image, gap, height, V=velocity, error=err, late=late
            )
            floors.append(v)
        mode = "earlier-pairs"
    else:
        raise ValueError("use either the same-pulse E100 or earlier anchors, never both")
    floor = sorted(floors)[valid - 1] if valid else 0
    return dict(
        model=mode,
        angle_budget_deg=err // 100,
        late_target=late,
        maximum_observed_ms=available,
        conditional_minimum_ms=floor,
        margin_ms=floor - available,
        anchors=len(floors),
        minimum_assumed_valid=valid,
        individual_exclusions=sum(v > available for v in floors),
        verdict="excluded_under_assumptions" if floor > available else "undetermined",
        floors_ms=floors,
    )


def unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate key {k}")
        out[k] = v
    return out


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("observations", type=Path)
    p.add_argument(
        "--stress",
        action="store_true",
        help="8 degrees and 100 ms instead of 5 degrees and 52 ms",
    )
    p.add_argument(
        "--late",
        action="store_true",
        help="earlier anchors, azimuth-only range constraint on target B",
    )
    arg = p.parse_args()
    try:
        if arg.observations.stat().st_size > 300000:
            raise ValueError("observation file too large")
        data = json.loads(
            arg.observations.read_text(encoding="utf-8"), object_pairs_hook=unique
        )
        print(json.dumps(evaluate_case(data, stress=arg.stress, late=arg.late), indent=2))
    except (ValueError, OSError, RecursionError) as exc:
        p.error(str(exc))
