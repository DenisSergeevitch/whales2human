"""Exercise the original T-737 covariates directly. No field files required."""
from hashlib import sha256
from pathlib import Path
import sys

EXP = Path(__file__).resolve().parents[1]
pin = "072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804"
assert sha256((EXP/"wearer_join.py").read_bytes()).hexdigest() == pin
sys.path.insert(0, str(EXP))
import wearer_join as study


def compare():
    at = study.ticks("10.5")
    rows = [study.synth_row(2, "A", 10., gaps, 0)
            for gaps in ([.2,.2], [.2,.2,.3], [.2,.2,.5])]
    prefixes = [tuple(s for s in row["clicks"] if s <= at) for row in rows]
    assert prefixes[0] == prefixes[1] == prefixes[2]
    for cutoff in (at, at-1):
        values = [study.covariates(cutoff, study.tag_lists([row], set())) for row in rows]
        assert values[0] == (1,1,0,0,0)
        assert values[1] == values[2] == (1,0,0,0,0)
        print("through t" if cutoff == at else "before t", "onset and end",
              [v[:2] for v in values])
    assert all(at - prefix[-1] <= study.U//4 for prefix in prefixes)
    print("250 ms provisional ending absent in all three")


if __name__ == "__main__":
    compare()
