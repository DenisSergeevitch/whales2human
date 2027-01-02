"""Post-score negative control. A pause and a missing click under the same mask."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import ident, variants


if __name__ == "__main__":
    equal = 0
    for seed in range(781300, 781364):
        cases = variants(seed)
        gap, truth = cases["gap"]
        start, stop = truth["missing"][0]
        silent = cases["natural"][0].copy()
        silent[:, start:stop] = 0
        if ident(silent) != ident(gap):
            raise ArithmeticError(f"Different input at seed {seed}")
        equal += 1
    print(equal, "identical records after masking a natural pause")
