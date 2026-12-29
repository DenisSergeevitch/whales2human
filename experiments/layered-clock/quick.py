"""Offline example or evaluate an externally supplied pair. No files written."""

from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from layer import bound, Model, veto


# Two simulated sources 1700 m apart. All four recorders receive pulse X first.
def example():
    from test_layer import A, B, CROSS, pair

    return {"stations_mm": CROSS, "drift_mm": [0] * 4, "times_us": pair(A, B, CROSS, 435000)}


def evaluate(obj):
    if not isinstance(obj, dict) or set(obj) != {"stations_mm", "drift_mm", "times_us"}:
        raise ValueError("Expected stations_mm, drift_mm and times_us only")
    a, x, t = obj["stations_mm"], obj["drift_mm"], obj["times_us"]
    if not all(isinstance(v, (list, tuple)) for v in (a, x, t)):
        raise ValueError("Use arrays")
    if not all(isinstance(v, (list, tuple)) for v in (*a, *t)):
        raise ValueError("Use nested arrays for positions and marks")
    results = {}
    for label, model in [
        ("base", Model()),
        ("extra_25ms", Model(late_us=25000)),
        ("near_coincidence", Model(horizon_us=15000, ear_mm=20000)),
        (
            "combined",
            Model(position=5000, pick=3000, late_us=25000, horizon_us=15000, ear_mm=20000),
        ),
    ]:
        flags = bound(a, x, t, model)
        results[label] = {"X_to_Y": flags[0], "Y_to_X": flags[1], "both_vetoed": veto(flags)}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pair", nargs="?", type=Path, help="Input JSON. Omit to use a simulated example."
    )
    args = parser.parse_args()
    try:
        case = json.loads(args.pair.read_text()) if args.pair else example()
        answer = evaluate(case)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print("User-supplied pair" if args.pair else "Synthetic pair")
    print(json.dumps(answer, indent=2))
    print("Conditional only. Check joint fit, source assignment and earliest arrivals separately.")
