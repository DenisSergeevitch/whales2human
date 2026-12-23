"""Reproduce the depth test. See spectrum-depth-plan.md."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from caller_state_score import run, score


def timing(rows):
    import math
    paired = [r for r in rows if math.isfinite(r["lag"])]
    print("timing subset", len(paired))
    for base, add in [([], ["depth"]), ([], ["lag"]), (["lag"], ["depth"])]:
        print(base, add)
        score(paired, base, add)


run([], ["depth"], timing)
