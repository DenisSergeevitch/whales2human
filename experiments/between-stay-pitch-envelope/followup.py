"""Recount the post hoc gate table using the pinned gap separations."""

import math
import runpy
from pathlib import Path

MARGIN = 0.1
GATES = (5, 10, 20, 30)


def main():
    score = runpy.run_path(str(Path(__file__).with_name("score.py")))
    gaps = score["audit"]()
    separations = [2 * geometry[0] for status, geometry in gaps.values() if status == "retained"]
    if len(separations) != 18:
        raise ValueError("Unexpected retained inventory")
    print("gate_degrees,min_separation_degrees,qualifying_gaps,retained_gaps")
    for gate in GATES:
        low = math.sin(math.radians(gate - MARGIN))
        high = math.sin(math.radians(gate + MARGIN))
        threshold = math.degrees(2 * math.acos(low / high))
        count = sum(separation >= threshold for separation in separations)
        print(f"{gate},{threshold:.4f},{count},{len(separations)}")


if __name__ == "__main__":
    main()
